#!/usr/bin/env python3
"""Satellite water clarity off a dive site, with the rain at the entry before the dive.

  satellite_viz.py extract --site <slug.json> [<slug.json> ...]   site file: the pixels, limits and history
  satellite_viz.py at --file <slug.json> [--date D] [--days N]    planning: the recent days against the history
  satellite_viz.py at --near LAT LON --tz ZONE [--entry LAT LON]  any coordinate, extracted on the fly
  satellite_viz.py pixels --file <slug.json>                      the pixels a site reads

Kd490, the diffuse attenuation of blue-green light, from NOAA CoastWatch's VIIRS ocean colour on NOAA-20
and NOAA-21 (750 m pixels, one pass a day each), read at the nearest pixels clear of the shore. `extract`
chooses a site's pixels by its water type and writes them into the site JSON's `viz` section with
the site's daily history; `at` downloads only the recent days over those pixels and ranks them against it.
"""
import argparse
import csv
import gzip
import http.client
import io
import json
import math
import os
import ssl
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import config, shapes  # noqa: E402


def _cfg(key, default):
    return config.get("satellite_viz", key, default)


# The limits a kind of water sets, measured in it; tools/satellite_viz.md tells how. The evidence for
# each sits beside it. A site's water type is chosen for that site, from what its research says of it.
WATER_TYPES = {
    # Clear blue water over bright sand and reef, measured off Bonaire. Over 22 days in November 2026,
    # pixels within 0.5 km of the coast read a median Kd490 of 0.089 /m, from 0.5 to 1 km 0.060 /m, from 1
    # to 1.5 km 0.050 /m, and from 1.5 km on 0.044 to 0.048 /m, the open water's own figure. Lee's
    # transparency holds in this water. Open water around a small island reaches 6 km.
    "clear-blue": {"min_shore_km": 1.5, "radius_km": 6.0, "transparency": True},
    # Green coastal water, measured in the Salish Sea. From July to September 2026 the reading reaches the
    # mid-channel figure by 0.75 to 1.25 km from the shore: off Edmonds 0.46 /m within 0.25 km and 0.29 /m
    # from 1 km on, in the San Juans 0.37 /m and 0.21 /m, off Port Angeles 0.31 /m and 0.18 to 0.21 /m.
    # The 4 km reach keeps a site in its own basin. On trial against the PNW Diving reports, judged dive by
    # dive on the light left for natural-light photography.
    "green-coastal": {"min_shore_km": 1.0, "radius_km": 4.0, "transparency": False},
    # A lake. The datasets are ocean colour products whose land mask leaves inland water out, so a lake
    # site's extract skips the satellite and holds no pixels, and a plan reads the rain alone.
    "lake": None,
}

# How rain reaches the water at a site, chosen for that site, from what its research says of the land
# around it.
RUNOFF_TYPES = {
    # Rain runs straight off dry land into the sea, down gullies, dry stream beds and streets, and clouds
    # the shallows for a day or two. Set on Bonaire, an arid island whose rooien (dry stream beds) run
    # after heavy rain, where 20 mm in a day is a heavy rain; to be revised as dives show.
    "direct": {"days": 3, "note_mm": 5, "runoff_mm": 20},
    # A river mouth or stream outfall near the site: rain reaches the water through it over days, set by
    # the river's flow, so the rain over a week prints with no call.
    "river": {"days": 7, "note_mm": None, "runoff_mm": None},
    # No runoff reaches the site: an islet with no streams of its own, an open channel far from any
    # outfall. The rain prints with no call.
    "none": {"days": 3, "note_mm": None, "runoff_mm": None},
}
OVERRIDABLE = ("min_shore_km", "radius_km")

# A site's extract status, written into its JSON as the code alone; the tool says what each means.
STATUS = ("ok", "too_narrow", "skipped")


def limits_of(water_type, overrides):
    """The margin off the shore and the reach a site's water type and overrides give it."""
    wt = WATER_TYPES[water_type]
    return {k: overrides.get(k, wt[k]) for k in OVERRIDABLE}


def status_text(viz):
    ep = viz["extract_point"]
    if viz["status"] == "skipped":
        return f"skipped: the satellite datasets hold no {viz['water_type']} water"
    if viz["status"] == "too_narrow":
        return (f"too narrow: {len(viz['pixels'])} pixel(s) lie {ep['min_shore_km']} km or more off the shore within "
                f"{ep['radius_km']} km, and a reading takes {MIN_PIXELS}")
    return "ok"

DATASETS = _cfg("datasets", [
    {"name": "NOAA-20 VIIRS", "server": "https://coastwatch.noaa.gov/erddap", "id": "noaacwN20VIIRSkd490SectorUSDaily"},
    {"name": "NOAA-21 VIIRS", "server": "https://coastwatch.noaa.gov/erddap", "id": "noaacwN21VIIRSkd490SectorUSDaily"},
])
PIXELS = _cfg("pixels", 12)
MIN_PIXELS = _cfg("min_pixels", 3)
MIN_HISTORY_DAYS = _cfg("min_history_days", 30)
HISTORY_STALE_DAYS = _cfg("history_stale_days", 60)
CLEARER_BELOW_PCT = _cfg("clearer_below_pct", 25)
HAZIER_ABOVE_PCT = _cfg("hazier_above_pct", 75)
HAZY_ABOVE_PCT = _cfg("hazy_above_pct", 90)
STALE_DAYS = _cfg("stale_days", 3)
RAIN_MODEL = _cfg("rain_model", "ecmwf_ifs")
RAIN_FORECAST_DAYS = 15
RAIN_API = "https://api.open-meteo.com/v1/forecast"

# Lee et al. (2015): Z_SD = ln(|0.14 - Rrs_tr| / 0.013) / (2.5 Kd_tr). In clear blue water the
# transparent window sits at 440 to 490 nm with Rrs near 0.005 /sr, so with Kd490 for Kd_tr the depth is
# about 0.94 / Kd490. In green coastal water the window moves to 550 nm and this figure means nothing,
# so it prints only where the water type sets "transparency".
SECCHI_K = math.log((0.14 - 0.005) / 0.013) / 2.5


class Failed(Exception):
    pass


# ---------------------------------------------------------------- downloads

RETRY_WAITS_S = (5, 20, 60, 120)  # a dropped connection is tried again after each wait, then stops the run
NO_DATA = ("Your query produced no matching results", "is greater than the axis maximum",
           "is less than the axis minimum")


def _get(url, what):
    """The body of a GET, None where ERDDAP answers that the request holds no data. A dropped or reset
    connection, which coastwatch.noaa.gov gives now and then, is tried again twice; anything else stops."""
    req = urllib.request.Request(url, headers={"User-Agent": config.user_agent(), "Accept-Encoding": "gzip"})
    for attempt in range(len(RETRY_WAITS_S) + 1):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                body = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
                return body.decode("utf-8")
        except urllib.error.HTTPError as e:
            raw = e.read()
            if e.headers.get("Content-Encoding") == "gzip":
                try:
                    raw = gzip.decompress(raw)
                except OSError:
                    pass
            msg = raw.decode("utf-8", "replace")
            if e.code in (400, 404) and any(s in msg for s in NO_DATA):
                return None
            if e.code in (502, 503, 504) and attempt < len(RETRY_WAITS_S):
                time.sleep(RETRY_WAITS_S[attempt])
                continue
            raise Failed(f"{what}: HTTP {e.code} {msg.strip()[:300]} ({url})")
        except (urllib.error.URLError, http.client.HTTPException, ConnectionError, ssl.SSLError, TimeoutError) as e:
            if attempt < len(RETRY_WAITS_S):
                time.sleep(RETRY_WAITS_S[attempt])
                continue
            raise Failed(f"{what}: unreachable after {attempt + 1} tries, {getattr(e, 'reason', e)} ({url})")
        except (OSError, ValueError) as e:
            raise Failed(f"{what}: read failed, {e} ({url})")


def _iso(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_t(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


_GRID = {}


def grid(ds):
    """(north edge centre, west edge centre, step) of the dataset's latitude and longitude axes."""
    if ds["id"] not in _GRID:
        body = _get(f"{ds['server']}/info/{ds['id']}/index.csv", f"{ds['name']} metadata")
        attrs = {r[2]: r[4] for r in csv.reader(io.StringIO(body or "")) if len(r) >= 5 and r[1] == "NC_GLOBAL"}
        try:
            _GRID[ds["id"]] = (float(attrs["geospatial_lat_max"]), float(attrs["geospatial_lon_min"]),
                               float(attrs["geospatial_lat_resolution"]))
        except (KeyError, ValueError):
            raise Failed(f"{ds['name']}: its metadata names no grid ({ds['server']}/info/{ds['id']}/index.csv)")
    return _GRID[ds["id"]]


def _box_of(keys):
    lats = [float(k.split(",")[0]) for k in keys]
    lons = [float(k.split(",")[1]) for k in keys]
    return min(lats), min(lons), max(lats), max(lons)


def _request(ds, box, lo, hi, what):
    """{UTC pass time: {key: kd}} over the box between two time bounds in ERDDAP's syntax."""
    S, W, N, E = box
    q = urllib.parse.quote(f"kd_490[{lo}:1:{hi}][(0.0)][({N}):1:({S})][({W}):1:({E})]", safe="")
    url = f"{ds['server']}/griddap/{ds['id']}.csv?{q}"
    body = _get(url, what)
    out = {}
    if body is None:
        return out
    rd = csv.reader(io.StringIO(body))
    head = next(rd)
    next(rd)
    if head[:5] != ["time", "altitude", "latitude", "longitude", "kd_490"]:
        raise Failed(f"{ds['name']}: unexpected columns {head} ({url})")
    for t, _, la, ln, k in rd:
        if k not in ("NaN", "") and float(k) > 0:
            out.setdefault(t, {})[f"{float(la):.5f},{float(ln):.5f}"] = float(k)
    return out


def recent(ds, keys, t0):
    """{UTC pass time: {key: kd}} over the named pixels from t0 to the newest pass: one small request."""
    want = set(keys)
    got = _request(ds, _box_of(keys), f"({_iso(t0)})", "(last)", f"{ds['name']} Kd490 from {t0:%Y-%m-%d}")
    return {t: {k: v for k, v in px.items() if k in want} for t, px in got.items()}


_TIMES = {}


def _times(ds):
    if ds["id"] not in _TIMES:
        q = urllib.parse.quote("time[0:1:(last)]", safe="")
        body = _get(f"{ds['server']}/griddap/{ds['id']}.csv?{q}", f"{ds['name']} time axis")
        _TIMES[ds["id"]] = [_parse_t(r[0]) for r in list(csv.reader(io.StringIO(body or "")))[2:] if r]
    return _TIMES[ds["id"]]


CHUNK_DAYS = 31  # ERDDAP's time is spent opening one file per pass, so the history comes a month at a time


def history(ds, keys, progress=None):
    """{UTC pass time: {key: kd}} over the named pixels, the dataset's whole history, a month per request.
    progress, a dict saved after every month (see Progress), keeps each month already read."""
    times = _times(ds)
    box, want = _box_of(keys), set(keys)
    out, i = {}, 0
    while i < len(times):
        j = i
        while j + 1 < len(times) and times[j + 1] - times[i] < timedelta(days=CHUNK_DAYS):
            j += 1
        name = f"{ds['id']}|{_iso(times[i])}|{_iso(times[j])}"
        if progress is not None and name in progress.chunks:
            got = progress.chunks[name]
        else:
            got = _request(ds, box, f"({_iso(times[i])})", f"({_iso(times[j])})",
                           f"{ds['name']} Kd490 {times[i]:%Y-%m-%d} to {times[j]:%Y-%m-%d}")
            got = {t: {k: v for k, v in px.items() if k in want} for t, px in got.items()}
            if progress is not None:
                progress.add(name, got)
        out.update(got)
        i = j + 1
    return out


PROGRESS = Path(__file__).resolve().parent / "db" / "satellite_viz_progress"


class Progress:
    """A tile's months already read during an extract, kept on disk so a dropped connection costs one
    month: a run that stops keeps them, the next run over the same pixels or fewer reads them again, and
    a run that writes every site deletes them all."""

    def __init__(self, tile, keys):
        self.path = PROGRESS / f"{tile[0]}_{tile[1]}.json"
        self.keys = sorted(keys)
        self.chunks = {}
        if self.path.exists():
            doc = json.loads(self.path.read_text())
            if set(self.keys) <= set(doc.get("keys", [])):
                want = set(self.keys)
                self.keys = doc["keys"]
                self.chunks = {n: {t: {k: v for k, v in px.items() if k in want} for t, px in c.items()}
                               for n, c in doc["chunks"].items()}

    def add(self, name, passes):
        self.chunks[name] = passes
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".part")
        tmp.write_text(json.dumps({"keys": self.keys, "chunks": self.chunks}, separators=(",", ":")))
        tmp.replace(self.path)

    @staticmethod
    def clear():
        for f in PROGRESS.glob("*.json"):
            f.unlink()
        if PROGRESS.exists() and not any(PROGRESS.iterdir()):
            PROGRESS.rmdir()


# ---------------------------------------------------------------- choosing the pixels

def _km(lat1, lon1, lat2, lon2):
    kx = 111.32 * math.cos(math.radians((lat1 + lat2) / 2))
    return math.hypot((lon2 - lon1) * kx, (lat2 - lat1) * 110.57)



def shore_km(lat0, lon0, cells, reach_km):
    """Each cell's distance to OpenStreetMap's coastline in km, negative on land."""
    shapes.USER_AGENT = config.user_agent()
    shapes.ensure("land")
    land = shapes.polygons("land", lat0, lon0, reach_km + 30)
    kx, ky = 111.32 * math.cos(math.radians(lat0)), 110.57
    segs = []
    for _, rings in land:
        for r in rings:
            pts = [((x - lon0) * kx, (y - lat0) * ky) for x, y in r]
            segs += list(zip(pts, pts[1:] + pts[:1]))
    out = {}
    for la, lo in cells:
        px, py = (lo - lon0) * kx, (la - lat0) * ky
        best = 50.0
        for (x1, y1), (x2, y2) in segs:
            if (min(x1, x2) - best > px or max(x1, x2) + best < px
                    or min(y1, y2) - best > py or max(y1, y2) + best < py):
                continue
            dx, dy = x2 - x1, y2 - y1
            L = dx * dx + dy * dy
            t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L))
            best = min(best, math.hypot(px - x1 - t * dx, py - y1 - t * dy))
        on_land = any(shapes.contains(rings, lo, la) for _, rings in land)
        out[(la, lo)] = round(-best if on_land else best, 3)
    return out


def choose(lat, lon, min_shore, radius):
    """The nearest PIXELS grid cells within radius km lying min_shore km or more off the coastline, as
    [{"key", "km", "shore_km"}], nearest first."""
    n0, w0, step = grid(DATASETS[0])
    for ds in DATASETS[1:]:
        if grid(ds) != (n0, w0, step):
            raise Failed(f"{ds['name']} lies on another grid than {DATASETS[0]['name']}; the datasets must share one")
    dlat = radius / 110.57
    dlon = radius / (111.32 * math.cos(math.radians(lat)))
    rows = range(math.floor((n0 - (lat + dlat)) / step), math.ceil((n0 - (lat - dlat)) / step) + 1)
    cols = range(math.floor((lon - dlon - w0) / step), math.ceil((lon + dlon - w0) / step) + 1)
    cells = [(round(n0 - i * step, 5), round(w0 + j * step, 5)) for i in rows for j in cols]
    cells = [c for c in cells if _km(lat, lon, *c) <= radius]
    shore = shore_km(lat, lon, cells, radius)
    ok = sorted((c for c in cells if shore[c] >= min_shore), key=lambda c: _km(lat, lon, *c))
    return [{"key": f"{c[0]:.5f},{c[1]:.5f}", "km": round(_km(lat, lon, *c), 2), "shore_km": shore[c]}
            for c in ok[:PIXELS]]


# ---------------------------------------------------------------- daily readings

def per_day(passes_by_ds, tz):
    """{local date: {"sats": {name: (median kd, n pixels, local time)}, "kd": combined}}."""
    out = {}
    for name, passes in passes_by_ds:
        for t, px in passes.items():
            if len(px) < MIN_PIXELS:
                continue
            lt = _parse_t(t).astimezone(tz)
            out.setdefault(lt.date(), {"sats": {}})["sats"][name] = (statistics.median(px.values()), len(px), lt)
    for day in out.values():
        day["kd"] = statistics.median(v[0] for v in day["sats"].values())
    return out


def plan_viz(lat, lon, water_type, runoff, overrides):
    """The site's `viz` section with its pixels chosen and its history still empty."""
    if water_type not in WATER_TYPES:
        raise Failed(f"no water type {water_type}; the water types are {', '.join(WATER_TYPES)}")
    if runoff not in RUNOFF_TYPES:
        raise Failed(f"no runoff type {runoff}; the runoff types are {', '.join(RUNOFF_TYPES)}")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    viz = {"water_type": water_type, "runoff": runoff, "overrides": overrides,
           "extract_point": {"lat": lat, "lon": lon, "extracted": now}, "status": "skipped", "pixels": [], "history": {}}
    if WATER_TYPES[water_type] is None:
        return viz
    lim = limits_of(water_type, overrides)
    viz["extract_point"].update(lim, max_pixels=PIXELS, datasets=[ds["id"] for ds in DATASETS])
    viz["pixels"] = choose(lat, lon, lim["min_shore_km"], lim["radius_km"])
    viz["status"] = "ok" if len(viz["pixels"]) >= MIN_PIXELS else "too_narrow"
    return viz


def fill_history(viz, passes, tz):
    """The site's daily history from {dataset name: {UTC pass time: {key: kd}}}, its own pixels alone."""
    want = {p["key"] for p in viz["pixels"]}
    days = per_day([(n, {t: {k: v for k, v in px.items() if k in want} for t, px in ps.items()})
                    for n, ps in passes.items()], tz)
    viz["history"] = {d.isoformat(): round(days[d]["kd"], 4) for d in sorted(days)}


def _tile(key):
    la, lo = map(float, key.split(","))
    return math.floor(la / 0.25), math.floor(lo / 0.25)


# ---------------------------------------------------------------- site files


def read_site(path):
    try:
        doc = json.loads(Path(path).read_text())
    except OSError as e:
        raise Failed(f"could not read {path}: {e}")
    except json.JSONDecodeError as e:
        raise Failed(f"could not parse JSON in {path}: {e}")
    if not all(isinstance(doc.get(k), (int, float)) for k in ("lat", "lon")) or "tz" not in doc:
        raise Failed(f"{path} has no lat, lon and tz")
    return doc


def write_site(path, doc):
    with open(str(path) + ".part", "w") as f:
        f.write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    os.replace(str(path) + ".part", path)


def cmd_extract(a):
    """Every site's pixels are chosen first; the history is then downloaded a 0.25 degree tile at a time
    over the pixels the sites share there, and each site is written as soon as every tile it reads is in,
    so a stopped run keeps the sites it finished and --missing picks up the rest."""
    given = {k: v for k, v in (("min_shore_km", a.min_shore_km), ("radius_km", a.radius_km)) if v is not None}
    if (given or a.no_override) and len(a.site) > 1:
        raise Failed("--min-shore-km, --radius-km and --no-override describe one site: give one --site with them")
    todo, untyped = [], []
    for path in a.site:
        doc = read_site(path)
        prev = doc.get("viz") or {}
        old = prev.get("extract_point", {})
        water_type = a.water_type or prev.get("water_type")
        runoff = a.runoff or prev.get("runoff")
        if water_type is None or runoff is None:
            untyped.append(path)
            continue
        overrides = {} if a.no_override else {**prev.get("overrides", {}), **given}
        sound = prev.get("status") in ("too_narrow", "skipped") or len(prev.get("pixels", [])) >= MIN_PIXELS
        same = ((old.get("lat"), old.get("lon"), prev.get("water_type"), prev.get("runoff")) ==
                (doc["lat"], doc["lon"], water_type, runoff)
                and (WATER_TYPES.get(water_type) is None or all(
                    old.get(k) == v for k, v in limits_of(water_type, overrides).items())))
        if a.missing and sound and same:
            continue
        try:
            viz = plan_viz(doc["lat"], doc["lon"], water_type, runoff, overrides)
        except Failed as e:
            raise Failed(f"{path}: {e}")
        ok = viz["status"] == "ok"
        todo.append({"path": path, "doc": doc, "viz": viz,
                     "tiles": {_tile(p["key"]) for p in viz["pixels"]} if ok else set()})
    tiles = {}
    for site in todo:
        if site["viz"]["status"] == "ok":
            for p in site["viz"]["pixels"]:
                tiles.setdefault(_tile(p["key"]), set()).add(p["key"])
    if untyped:
        raise Failed("a first extract names the site's --water-type and --runoff, chosen from its research; "
                     "these have none recorded: " + ", ".join(untyped))
    print(f"{len(todo)} sites to extract, reading {len(tiles)} tiles of 0.25 degrees")
    passes, done, written = {ds["name"]: {} for ds in DATASETS}, set(), 0

    def write_ready():
        nonlocal written
        for site in todo:
            if site.get("written") or not site["tiles"] <= done:
                continue
            viz = site["viz"]
            if viz["status"] == "ok":
                fill_history(viz, passes, ZoneInfo(site["doc"]["tz"]))
            site["doc"]["viz"] = viz
            write_site(site["path"], site["doc"])
            site["written"] = True
            written += 1
            what = status_text(viz) if viz["status"] != "ok" else (
                f"{len(viz['pixels'])} pixels {viz['pixels'][0]['km']:.1f} to {viz['pixels'][-1]['km']:.1f} km out, "
                f"{len(viz['history'])} days of history")
            print(f"  {Path(site['path']).stem}: {what}")

    write_ready()
    for n, (tile, keys) in enumerate(sorted(tiles.items()), 1):
        print(f"[{n}/{len(tiles)}] tile {tile[0] * 0.25:.2f}, {tile[1] * 0.25:.2f}: {len(keys)} pixels")
        progress = Progress(tile, keys)
        try:
            for ds in DATASETS:
                for t, px in history(ds, sorted(keys), progress).items():
                    passes[ds["name"]].setdefault(t, {}).update(px)
        except Failed as e:
            raise Failed(f"{e}\n  {written} of {len(todo)} sites written before it; run again with --missing "
                         f"to extract the rest, reusing the months already read")
        done.add(tile)
        write_ready()
    Progress.clear()


# ---------------------------------------------------------------- planning

def percentile(sorted_vals, v):
    lo = sum(1 for x in sorted_vals if x < v)
    eq = sum(1 for x in sorted_vals if x == v)
    return 100.0 * (lo + 0.5 * eq) / len(sorted_vals)


def _ordinal(pct):
    n = int(round(pct))
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def band(pct):
    if pct is None:
        return "no band (history too short)"
    if pct < CLEARER_BELOW_PCT:
        return "clearer than usual"
    if pct <= HAZIER_ABOVE_PCT:
        return "usual"
    if pct <= HAZY_ABOVE_PCT:
        return "hazier than usual"
    return "hazy, among the murkiest days on record here"


def rain(lat, lon, tz, d0, d1):
    q = {"latitude": lat, "longitude": lon, "daily": "precipitation_sum", "models": RAIN_MODEL,
         "timezone": tz, "start_date": d0.isoformat(), "end_date": d1.isoformat()}
    url = RAIN_API + "?" + urllib.parse.urlencode(q)
    doc = json.loads(_get(url, "Open-Meteo rainfall"))
    if "daily" not in doc:
        raise Failed(f"Open-Meteo rainfall: {doc.get('reason', 'no daily series')} ({url})")
    days = [(date.fromisoformat(t), v) for t, v in zip(doc["daily"]["time"], doc["daily"]["precipitation_sum"])]
    if any(v is None for _, v in days):
        raise Failed(f"Open-Meteo rainfall: {RAIN_MODEL} holds no rainfall for part of {d0} to {d1} ({url})")
    return days, (doc["latitude"], doc["longitude"])


def _site(a):
    """(name, site doc with its viz, land point for the rain, zone)."""
    if a.file:
        doc = read_site(a.file)
        if a.tz and a.tz != doc["tz"]:
            raise Failed(f"--tz {a.tz} differs from the site's zone {doc['tz']}")
        if not doc.get("viz"):
            raise Failed(f"{a.file} has no viz section: run `satellite_viz.py extract --site {a.file}`")
        entry = ((doc.get("wind") or {}).get("extract_point") or {}).get("entry")
        land = (entry["lat"], entry["lon"]) if entry else (doc["lat"], doc["lon"])
        return Path(a.file).stem, doc, land, doc["tz"]
    if not a.near or not a.tz:
        raise Failed("Name the site with --file, or a coordinate with --near and its zone with --tz")
    lat, lon = a.near
    if not a.water_type or not a.runoff:
        raise Failed("--near takes the point's --water-type and --runoff")
    viz = plan_viz(lat, lon, a.water_type, a.runoff, {})
    if viz["status"] == "ok":
        keys = [p["key"] for p in viz["pixels"]]
        fill_history(viz, {ds["name"]: history(ds, keys) for ds in DATASETS}, ZoneInfo(a.tz))
    doc = {"lat": lat, "lon": lon, "tz": a.tz, "viz": viz}
    return f"{lat:.5f}, {lon:.5f}", doc, tuple(a.entry) if a.entry else (lat, lon), a.tz


def cmd_pixels(a):
    name, doc, _, _ = _site(a)
    viz = doc["viz"]
    ep = viz["extract_point"]
    print(f"{name} [water {viz['water_type']}, runoff {viz['runoff']}]: {status_text(viz)}")
    if viz["pixels"]:
        print(f"  {len(viz['pixels'])} pixels, nearest first (min {ep['min_shore_km']} km off the shore, within "
              f"{ep['radius_km']} km" + (f", overridden {viz['overrides']}" if viz["overrides"] else "") + ")")
    for p in viz["pixels"]:
        print(f"  {p['key']}   {p['km']:4.1f} km from the dive area, {p['shore_km']:4.1f} km off the shore")


def cmd_at(a):
    name, doc, land, tz_name = _site(a)
    viz = doc["viz"]
    ep = viz["extract_point"]
    tz = ZoneInfo(tz_name)
    today = datetime.now(tz).date()
    on = date.fromisoformat(a.date) if a.date else today
    print(f"Satellite water clarity: {name}  [water {viz['water_type']}, runoff {viz['runoff']}, {tz_name}]")
    if (ep["lat"], ep["lon"]) != (doc["lat"], doc["lon"]):
        print(f"  extract taken at {ep['lat']}, {ep['lon']}, the site now at {doc['lat']}, {doc['lon']}: "
              f"run extract --site again  <--")
    if WATER_TYPES.get(viz["water_type"]) and any(
            ep.get(k) != v for k, v in limits_of(viz["water_type"], viz["overrides"]).items()):
        print(f"  extract taken with {ep['min_shore_km']} km off the shore within {ep['radius_km']} km; its water type "
              f"now gives other limits: run extract --site again  <--")
    if viz["status"] != "ok":
        print(f"  {status_text(viz)}")
    else:
        if ep["datasets"] != [ds["id"] for ds in DATASETS]:
            raise Failed(f"the history was read from {ep['datasets']}, and satellite_viz.datasets now names "
                         f"{[ds['id'] for ds in DATASETS]}: run extract --site again")
        show_t = WATER_TYPES[viz["water_type"]]["transparency"]
        hist = sorted(viz["history"].values())
        hdays = sorted(viz["history"])
        enough = len(hist) >= MIN_HISTORY_DAYS
        age = (datetime.now(timezone.utc) - _parse_t(ep["extracted"])).days
        print(f"  water read: {len(viz['pixels'])} VIIRS pixels of 750 m, {viz['pixels'][0]['km']:.1f} to "
              f"{viz['pixels'][-1]['km']:.1f} km from the dive area, "
              f"{min(p['shore_km'] for p in viz['pixels']):.1f} km or more off the shore")
        if hist:
            med = statistics.median(hist)
            print(f"  history: {len(hist)} days from {hdays[0]} to {hdays[-1]}, Kd490 median "
                  f"{med:.3f} /m, light depth {1 / med:.1f} m" + (f", transparency {SECCHI_K / med:.0f} m" if show_t else ""))
        print(f"  extracted {ep['extracted'][:10]}" + (f", {age} days ago: run extract --site again to bring the "
                                                       f"history up to date  <--" if age > HISTORY_STALE_DAYS else ""))
        start = on - timedelta(days=a.days - 1)
        t0 = datetime.combine(min(start, today) - timedelta(days=1), datetime.min.time(), tz)
        keys = [p["key"] for p in viz["pixels"]]
        recent_days = per_day([(ds["name"], recent(ds, keys, t0)) for ds in DATASETS], tz)
        for d in DATASETS:
            print(f"  {d['name']}: {d['server']}/griddap/{d['id']}")
        print()
        pct_of = (lambda kd: percentile(hist, kd)) if enough else (lambda kd: None)
        print(f"{'date':10}  {'Kd490':>6}  {'light':>6}" + (f"  {'transp.':>7}" if show_t else "")
              + f"  {'pct':>4}  {'band':27}  passes")
        shown = [d for d in sorted(recent_days) if start <= d <= on]
        for d in shown:
            v = recent_days[d]
            pct = pct_of(v["kd"])
            sats = ", ".join(f"{n.split()[0]} {k:.3f} ({c} px, {lt:%H:%M})" for n, (k, c, lt) in sorted(v["sats"].items()))
            print(f"{d.isoformat():10}  {v['kd']:6.3f}  {1 / v['kd']:4.1f} m"
                  + (f"  {SECCHI_K / v['kd']:5.0f} m" if show_t else "")
                  + f"  {'' if pct is None else f'{pct:3.0f}%':>4}  {band(pct):27}  {sats}")
        if not shown:
            print(f"  no clear pass over this water from {start} to {on}: cloud, sun glint or no data")
        print()
        past = [d for d in sorted(recent_days) if d <= on]
        if past:
            last = past[-1]
            v = recent_days[last]
            gap = (on - last).days
            pct = pct_of(v["kd"])
            when = (f", {gap} days before {on}" + (": stale" if gap > STALE_DAYS else "")) if gap else ""
            print(f"Latest: {last}{when}. Kd490 {v['kd']:.3f} /m, light depth {1 / v['kd']:.1f} m"
                  + (f", transparency about {SECCHI_K / v['kd']:.0f} m" if show_t else "")
                  + f", {band(pct)}" + (f" ({_ordinal(pct)} percentile)" if pct is not None else ""))
        else:
            print(f"Latest: no clear pass over this water from {start} to {on}")

    rc = RUNOFF_TYPES[viz["runoff"]]
    r0, r1 = on - timedelta(days=rc["days"]), on
    print()
    if r1 > today + timedelta(days=RAIN_FORECAST_DAYS - 1):
        print(f"Rain: {r1} lies past the rain forecast's {RAIN_FORECAST_DAYS} days; read it again nearer the dive")
        return
    days, g = rain(land[0], land[1], tz_name, r0, r1)
    total, wettest = sum(v for _, v in days), max(v for _, v in days)
    print(f"Rain at the entry, Open-Meteo {RAIN_MODEL}, grid point {g[0]:.4f}, {g[1]:.4f} "
          f"({_km(land[0], land[1], *g):.1f} km away); {r1} itself {'a forecast' if r1 >= today else 'modelled'}")
    print("  " + "   ".join(f"{d:%a %d %b} {v:.1f} mm" + (" (forecast)" if d >= today else "") for d, v in days))
    if rc["runoff_mm"] is not None and wettest >= rc["runoff_mm"]:
        print(f"Rain: runoff likely, a day of {wettest:.0f} mm")
    elif rc["note_mm"] is not None and total >= rc["note_mm"]:
        print(f"Rain: some runoff possible, {total:.0f} mm over {len(days)} days")
    elif rc["note_mm"] is not None:
        print(f"Rain: dry, {total:.1f} mm over {len(days)} days")
    else:
        why = {"river": "it reaches the site through a river over days", "none": "no runoff reaches the site"}
        print(f"Rain: {total:.1f} mm over {len(days)} days; runoff {viz['runoff']}, {why.get(viz['runoff'], 'no call')}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("extract", help="write each site JSON's viz section: its pixels, limits and history")
    q.add_argument("--site", nargs="+", required=True)
    q.add_argument("--water-type", choices=list(WATER_TYPES), help="the sites' water type, kept for later extracts")
    q.add_argument("--runoff", choices=list(RUNOFF_TYPES), help="how rain reaches the sites' water, kept for later extracts")
    q.add_argument("--min-shore-km", type=float, help="this site's own margin off the shore, kept for later extracts")
    q.add_argument("--radius-km", type=float, help="this site's own reach, kept for later extracts")
    q.add_argument("--no-override", action="store_true", help="drop the site's recorded overrides")
    q.add_argument("--missing", action="store_true", help="skip sites whose viz section matches their coordinate")
    q.set_defaults(fn=cmd_extract)

    def site_args(q):
        q.add_argument("--file", help="site JSON with its viz section")
        q.add_argument("--near", nargs=2, type=float, metavar=("LAT", "LON"))
        q.add_argument("--entry", nargs=2, type=float, metavar=("LAT", "LON"), help="land point for the rain")
        q.add_argument("--tz", help="IANA zone, the site's own")
        q.add_argument("--water-type", choices=list(WATER_TYPES), help="with --near: the point's water type")
        q.add_argument("--runoff", choices=list(RUNOFF_TYPES), help="with --near: how rain reaches the point's water")

    q = sub.add_parser("at", help="the site's recent water against its history, and the rain before the dive")
    site_args(q)
    q.add_argument("--date", help="YYYY-MM-DD, the dive date; default today")
    q.add_argument("--days", type=int, default=10, help="days of readings shown, ending on --date; default 10")
    q.set_defaults(fn=cmd_at)
    q = sub.add_parser("pixels", help="the pixels a site reads")
    site_args(q)
    q.set_defaults(fn=cmd_pixels)
    a = p.parse_args()
    try:
        a.fn(a)
    except Failed as e:
        sys.exit(f"satellite_viz: {e}")


if __name__ == "__main__":
    main()
