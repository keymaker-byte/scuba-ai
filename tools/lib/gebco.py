"""The GEBCO global bathymetric grid, for the depth tool: the newest grid GEBCO publishes, at 15
arc-seconds (about 460 m), its elevations in metres above mean sea level, with its Type
Identifier (TID) grid saying what each cell's depth was made from. It is read in cells of one
degree by one degree, each cut out of the global grid by GEBCO's own download service the first
time a point inside it is asked for, kept on this machine as two ESRI ASCII grids, and read
locally after that.

GEBCO Compilation Group (2026) GEBCO 2026 Grid (doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa).
Public domain; not for navigation."""
import io
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from lib import config, ncei

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DB = os.path.join(ROOT, "tools", "db", "depth", "gebco")

API = "https://download.gebco.net/api"   # the download service's own API, the one its page calls

PAGE_URL = "https://www.gebco.net/data-products/gridded-bathymetry-data"

NAME = "GEBCO global grid"

DATUM = "mean sea level"

CELLS = 240   # grid cells per degree: 15 arc-seconds

POLL_S = 3          # between status requests while the service cuts a cell
WAIT_S = 600        # the longest a cell is waited for

UA = config.user_agent()

# GEBCO's Type Identifier codes, from the grid's documentation (Table 2).
TID = {
    0: "land",
    10: "single beam soundings", 11: "multibeam soundings", 12: "seismic soundings",
    13: "an isolated sounding", 14: "an ENC sounding", 15: "bathymetric lidar",
    16: "an optical light sensor", 17: "a combination of direct measurements",
    40: "predicted from satellite gravity", 41: "interpolated by a computer algorithm",
    42: "contours from charts", 43: "contours from ENCs",
    44: "a gridded set from several sources, guided by satellite gravity",
    45: "predicted from airborne gravity", 46: "a grounded iceberg's draft", 47: "a grounded Argo float",
    48: "animal-borne data loggers",
    70: "a pre-generated grid of mixed sources", 71: "an unknown source", 72: "steering points",
}


def kind(tid):
    """'measured', 'indirect' or 'unknown' for a TID code."""
    return "measured" if 10 <= tid < 40 else "indirect" if 40 <= tid < 70 else "unknown"


def credit(grid):
    """The acknowledgement GEBCO asks for, for the grid in hand."""
    year = re.search(r"\d{4}", grid["label"]).group(0)
    doi = f" (doi:{grid['doi']})" if grid.get("doi") else ""
    return f"GEBCO Compilation Group ({year}) GEBCO {year} Grid{doi}"


DOIS = {"2026": "10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa"}   # the DOI GEBCO's documentation gives each grid


# --- The service --------------------------------------------------------------------------------

def _request(url, what, data=None, timeout=60, tries=2):
    """The body of a GET, or a POST of JSON; stops the run naming what failed and the URL. A
    dropped connection or a 5xx is tried once more after a few seconds."""
    body = None if data is None else json.dumps(data).encode()
    headers = {"User-Agent": UA}
    if body is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code >= 500 and attempt + 1 < tries:
                time.sleep(5)
                continue
            sys.exit(f"{NAME}: {what}: HTTP {e.code} for {url}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt + 1 < tries:
                time.sleep(5)
                continue
            sys.exit(f"{NAME}: {what}: unreachable ({getattr(e, 'reason', e)}) for {url}")


def _json(url, what, data=None):
    raw = _request(url, what, data)
    try:
        return json.loads(raw)
    except ValueError:
        sys.exit(f"{NAME}: {what}: an answer that is not JSON for {url}")


GRID_FILE = os.path.join(DB, "grid.json")


def _newest_grid():
    """{id, name, label, elevation, tid, doi}: the newest global grid the service lists, with the ids
    of its bathymetry and TID data sources."""
    url = f"{API}/grids"
    best = None
    for g in _json(url, "the list of grids"):
        m = re.fullmatch(r"gebco_(\d{4})_global", g.get("name", ""))
        if not m:
            continue
        srcs = {s.get("z_name"): s for s in g.get("data_sources", [])
                if s.get("name") in (f"gebco_{m.group(1)}", f"gebco_{m.group(1)}_tid")}
        if "elevation" not in srcs or "tid" not in srcs:
            continue
        if best is None or m.group(1) > best[0]:
            best = (m.group(1), g, srcs)
    if best is None:
        sys.exit(f"{NAME}: the service's list of grids holds no global grid with bathymetry and TID "
                 f"layers; its layout may have moved ({url})")
    year, g, srcs = best
    return {"id": g["id"], "name": g["name"], "label": f"GEBCO_{year} Grid", "elevation": srcs["elevation"]["id"],
            "tid": srcs["tid"]["id"], "doi": DOIS.get(year)}


def grid():
    """The grid the cells on this machine are cut from: read from grid.json, and asked of the
    service the first time, when no cell is here yet. Deleting the folder takes the newest grid."""
    if os.path.exists(GRID_FILE):
        with open(GRID_FILE) as f:
            return json.load(f)
    g = {**_newest_grid(), "fetched": datetime.now(timezone.utc).date().isoformat()}
    os.makedirs(DB, exist_ok=True)
    with open(GRID_FILE + ".part", "w") as f:
        json.dump(g, f, indent=1)
    os.replace(GRID_FILE + ".part", GRID_FILE)
    return g


def _ascii_format():
    """The service's id for the ESRI ASCII format."""
    url = f"{API}/formats"
    for f in _json(url, "the list of formats"):
        if f.get("name") == "ascii":
            return f["id"]
    sys.exit(f"{NAME}: the service lists no ascii format; its layout may have moved ({url})")


def _cut(g, s, w, n, e):
    """The zip the service cuts for the box: queued, waited for, downloaded."""
    basket = {"id": "0", "email": None, "submission_date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "processing_status": "new",
              "items": [{"id": 0, "grid_id": g["id"], "data_source_ids": [g["elevation"], g["tid"]],
                         "formats": [_ascii_format()], "left": w, "right": e, "top": n, "bottom": s}]}
    url = f"{API}/queue"
    got = _json(url, f"queuing the cell {s} {w} {n} {e}", basket)
    bid = got.get("basketId")
    if not bid or not re.fullmatch(r"[A-Za-z0-9_]+", bid):
        sys.exit(f"{NAME}: queuing the cell {s} {w} {n} {e}: no basket id in the answer ({got}) from {url}")
    status_url = f"{API}/queue/status/{bid}"
    start = time.time()
    while True:
        st = _json(status_url, f"the status of basket {bid}").get("status")
        if st == "finished":
            break
        if st not in ("new", "processing"):
            sys.exit(f"{NAME}: basket {bid} for the cell {s} {w} {n} {e} ended as {st!r} ({status_url})")
        if time.time() - start > WAIT_S:
            sys.exit(f"{NAME}: basket {bid} for the cell {s} {w} {n} {e} still {st!r} after {WAIT_S} s ({status_url})")
        time.sleep(POLL_S)
    url = f"{API}/queue/download/{bid}"
    raw = _request(url, f"downloading basket {bid}", timeout=300)
    try:
        return zipfile.ZipFile(io.BytesIO(raw)), url
    except zipfile.BadZipFile:
        sys.exit(f"{NAME}: basket {bid} is not a zip ({len(raw)} bytes) from {url}")


# --- Cells ----------------------------------------------------------------------------------------

def _cell_of(lat, lon):
    """(south, west) of the one-degree cell holding a point."""
    return math.floor(lat), math.floor(lon)


def _cell_dir(s, w):
    return os.path.join(DB, f"n{s + 1}_s{s}_w{w}_e{w + 1}")


def parse_asc(text, what):
    """(header, rows) of an ESRI ASCII grid, rows north first, values as numbers."""
    lines = text.split("\n")
    head, i = {}, 0
    while i < len(lines) and lines[i].split() and lines[i].split()[0].lower() in (
            "ncols", "nrows", "xllcorner", "yllcorner", "cellsize", "nodata_value"):
        k, v = lines[i].split()
        head[k.lower()] = float(v)
        i += 1
    rows = [[float(v) for v in ln.split()] for ln in lines[i:] if ln.strip()]
    if any(k not in head for k in ("ncols", "nrows", "xllcorner", "yllcorner", "cellsize")) \
            or len(rows) != int(head["nrows"]) or any(len(r) != int(head["ncols"]) for r in rows):
        raise ValueError(f"{what}: not a whole ESRI ASCII grid")
    return head, rows


def _check_head(head, s, w, what):
    size = 1 / CELLS
    if (int(head["ncols"]), int(head["nrows"])) != (CELLS, CELLS) or abs(head["cellsize"] - size) > 1e-9 \
            or abs(head["xllcorner"] - w) > size / 10 or abs(head["yllcorner"] - s) > size / 10:
        raise ValueError(f"{what}: the grid is {int(head['ncols'])} by {int(head['nrows'])} at "
                         f"{head['xllcorner']}, {head['yllcorner']} every {head['cellsize']}°, where the cell "
                         f"{s}, {w} is {CELLS} by {CELLS} every {size}°")


def download_cell(s, w):
    """Cut the cell from the service and keep it: elevation.asc and tid.asc, with meta.json. Nothing
    partial is left behind."""
    g = grid()
    z, url = _cut(g, s, w, s + 1, w + 1)
    found = {}
    for m in z.namelist():
        if m.endswith("_ascii.asc"):
            found["tid" if "_tid_" in m else "elevation"] = m
    if set(found) != {"elevation", "tid"}:
        sys.exit(f"{NAME}: the cell {s}, {w} came without both grids ({', '.join(z.namelist())}) from {url}")
    texts = {}
    for k, m in found.items():
        texts[k] = z.read(m).decode("ascii")
        try:
            head, _ = parse_asc(texts[k], f"{m} from {url}")
            _check_head(head, s, w, f"{m} from {url}")
        except ValueError as e:
            sys.exit(f"{NAME}: {e}")
    d = _cell_dir(s, w)
    part = d + ".part"
    os.makedirs(part, exist_ok=True)
    for k, t in texts.items():
        with open(os.path.join(part, f"{k}.asc"), "w") as f:
            f.write(t)
    with open(os.path.join(part, "meta.json"), "w") as f:
        json.dump({"grid": g["name"], "label": g["label"], "box": [s, w, s + 1, w + 1],
                   "members": found, "fetched": datetime.now(timezone.utc).isoformat(timespec="seconds")}, f, indent=1)
    if os.path.isdir(d):
        import shutil
        shutil.rmtree(d)
    os.replace(part, d)


class Cell:
    """One degree of the grid: elevation and TID by row (north first) and column."""

    def __init__(self, s, w):
        d = _cell_dir(s, w)
        self.s, self.w = s, w
        with open(os.path.join(d, "meta.json")) as f:
            self.meta = json.load(f)
        heads = {}
        for k in ("elevation", "tid"):
            with open(os.path.join(d, f"{k}.asc")) as f:
                head, rows = parse_asc(f.read(), os.path.join(d, f"{k}.asc"))
            _check_head(head, s, w, os.path.join(d, f"{k}.asc"))
            heads[k] = head
            setattr(self, k, rows)
        self.nodata = heads["elevation"].get("nodata_value")


_cells = {}


def cell(lat, lon):
    """The cell holding a point, downloaded the first time a point inside it is asked for."""
    s, w = _cell_of(lat, lon)
    c = _cells.get((s, w))
    if c is None:
        if not os.path.exists(os.path.join(_cell_dir(s, w), "meta.json")):
            if sys.stderr.isatty():
                print(f"cutting GEBCO's cell {s}° to {s + 1}°, {w}° to {w + 1}° from {API}, once ...",
                      file=sys.stderr, flush=True)
            download_cell(s, w)
        c = _cells[(s, w)] = Cell(s, w)
    return c


def _at(lat, lon):
    """(cell, row, col) of the grid cell a point falls in."""
    c = cell(lat, lon)
    row = min(CELLS - 1, int((c.s + 1 - lat) * CELLS))
    col = min(CELLS - 1, int((lon - c.w) * CELLS))
    return c, row, col


def _value(lat, lon, layer="elevation"):
    """The grid's value at the cell holding (lat, lon), or None where it holds none."""
    c, row, col = _at(lat, lon)
    v = getattr(c, layer)[row][col]
    return None if layer == "elevation" and c.nodata is not None and v == c.nodata else v


def centre(row, col, s, w):
    """(lat, lon) of a grid cell's centre: GEBCO's values are pixel-centre registered."""
    return s + 1 - (row + 0.5) / CELLS, w + (col + 0.5) / CELLS


def elevation(lat, lon):
    """(elevation in metres above mean sea level, TID of the cell it falls in, how it was read).
    Between the centres of four cells all under water the elevation is read bilinearly, so the
    depth runs smoothly from one 460 m cell to the next; where any of the four is at or above
    the surface, or missing, it is the value of the cell the point falls in."""
    size = 1 / CELLS
    c, row, col = _at(lat, lon)
    tid = int(c.tid[row][col])
    # the four centres around the point, which may reach into the neighbouring degree
    fy = (lat - size / 2) * CELLS
    fx = (lon - size / 2) * CELLS
    y0, x0 = math.floor(fy), math.floor(fx)
    ty, tx = fy - y0, fx - x0
    vals = []
    for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1)):
        clat, clon = (y0 + dy + 0.5) * size, (x0 + dx + 0.5) * size
        vals.append(_value(clat, clon))
    if all(v is not None and v < 0 for v in vals):
        v00, v01, v10, v11 = vals
        z = (v00 * (1 - tx) * (1 - ty) + v01 * tx * (1 - ty) + v10 * (1 - tx) * ty + v11 * tx * ty)
        return z, tid, "between the four cell centres around the point"
    v = _value(lat, lon)
    return v, tid, "the cell the point falls in"


def answer(lat, lon):
    """{water, depth, datum, detail, why, nodata, dem}: the depth below mean sea level, or no depth
    inland of OpenStreetMap's coastline or where the cell reads at or above the surface."""
    g = grid()
    out = {"dem": {"source": f"{g['label']}, 15 arc-second", "res_m": 463.0 * math.cos(math.radians(lat))},
           "depth": None, "datum": None, "detail": None, "why": None}
    if ncei.inland(lat, lon):
        return {**out, "water": "none", "why": "on land, inland of OpenStreetMap's coastline"}
    z, tid, how = elevation(lat, lon)
    what = TID.get(tid, f"TID {tid}")
    out["dem"].update({"elev": z, "tid": tid})
    if z is None:
        return {**out, "water": "none", "nodata": True, "why": f"the {g['label']} holds no value here"}
    if z >= 0:
        return {**out, "water": "none", "why": f"the {g['label']}'s 460 m cell reads {z:.0f} m above mean sea level here"}
    return {**out, "water": "sea", "depth": -z, "datum": DATUM,
            "detail": f"{how}; GEBCO's source for the cell: {what} ({kind(tid)}, TID {tid}); a 460 m grid, "
                      f"a rough depth beyond diving limits, and not for navigation"}


# --- Ahead of time, the live check, the self-test --------------------------------------------------

def fetch(boxes, workers):
    """Every one-degree cell touching the boxes; the number that failed. A few at a time, since
    the service queues each one."""
    want = sorted({(s, w) for bs, bw, bn, be in boxes
                   for s in range(math.floor(bs), math.ceil(bn)) for w in range(math.floor(bw), math.ceil(be))})
    todo = [k for k in want if not os.path.exists(os.path.join(_cell_dir(*k), "meta.json"))]
    print(f"{len(want)} one-degree cells touch the boxes, {len(want) - len(todo)} already here")
    if not todo:
        return 0
    grid()

    def one(k):
        try:
            download_cell(*k)
            return None
        except SystemExit as e:
            return f"{k}: {e}"
    failed = 0
    with ThreadPoolExecutor(max(1, min(workers, 3))) as ex:
        for k, err in zip(todo, ex.map(one, todo)):
            if err:
                failed += 1
                print(f"  {err}")
            else:
                print(f"  cell {k[0]}, {k[1]} downloaded")
    return failed


def verify(lat, lon, r):
    """The cell on this machine against the service now: a small box around the point cut again,
    and every grid cell in it compared, passing when each elevation and TID is the same; and the
    grid on this machine against the newest the service lists."""
    g = grid()
    newest = _newest_grid()
    ok = True
    if newest["name"] != g["name"]:
        print(f"  the service now serves {newest['label']}; the cells here are cut from {g['label']}. "
              f"Delete {DB} to take the new grid.")
        ok = False
    size = 1 / CELLS
    c, row, col = _at(lat, lon)
    clat, clon = centre(row, col, c.s, c.w)
    s, n = round((clat - 2 * size) * CELLS) / CELLS, round((clat + 2 * size) * CELLS) / CELLS
    w, e = round((clon - 2 * size) * CELLS) / CELLS, round((clon + 2 * size) * CELLS) / CELLS
    z, url = _cut(newest, s, w, n, e)
    live = {}
    for m in z.namelist():
        if m.endswith("_ascii.asc"):
            head, rows = parse_asc(z.read(m).decode("ascii"), f"{m} from {url}")
            k = "tid" if "_tid_" in m else "elevation"
            for i, rr in enumerate(rows):
                for j, v in enumerate(rr):
                    plat = head["yllcorner"] + (head["nrows"] - i - 0.5) * head["cellsize"]
                    plon = head["xllcorner"] + (j + 0.5) * head["cellsize"]
                    live[(k, round(plat * CELLS * 2), round(plon * CELLS * 2))] = v
    diff, n_cells = [], 0
    for (k, a, b), v in live.items():
        plat, plon = a / (CELLS * 2), b / (CELLS * 2)
        if _cell_of(plat, plon) != (c.s, c.w):
            continue
        n_cells += 1
        mine = _value(plat, plon, k)
        if mine != v and not (k == "elevation" and mine is None and v == c.nodata):
            diff.append(f"{k} at {plat:.5f}, {plon:.5f}: here {mine}, the service {v}")
    if not n_cells:
        print(f"  the service cut no grid cell inside this cell ({url})")
        ok = False
    elif diff:
        print(f"  {len(diff)} of {n_cells} values differ from the service ({url}):")
        for d in diff[:5]:
            print(f"    {d}")
        print(f"  Delete {_cell_dir(c.s, c.w)} to cut it again.")
        ok = False
    else:
        print(f"  {n_cells // 2} grid cells around the point match the service's {newest['label']}, "
              f"elevation and TID")
    print("  PASS" if ok else "  FAIL")
    return ok


def selftest():
    """On every cell here: the values read back at each grid cell's centre equal the cell's own,
    which proves the pixel-centre registration, and every TID code is one GEBCO documents."""
    have = [d for d in sorted(os.listdir(DB)) if os.path.exists(os.path.join(DB, d, "meta.json"))] \
        if os.path.isdir(DB) else []
    if not have:
        print("  no cell on this machine yet; nothing to check")
        return True
    ok = True
    for d in have:
        m = re.fullmatch(r"n(-?\d+)_s(-?\d+)_w(-?\d+)_e(-?\d+)", d)
        s, w = int(m.group(2)), int(m.group(3))
        c = cell(s + 0.5, w + 0.5)
        bad, unknown = 0, set()
        for row in range(1, CELLS - 1, 7):
            for col in range(1, CELLS - 1, 7):
                lat, lon = centre(row, col, s, w)
                v = c.elevation[row][col]
                if v < 0 and abs(elevation(lat, lon)[0] - v) > 1e-6:
                    bad += 1
        for rr in c.tid:
            for t in rr:
                if int(t) not in TID:
                    unknown.add(int(t))
        ok = ok and not bad and not unknown
        print(f"  cell {s}, {w}: {bad} centres read back differently"
              + (f"; undocumented TID codes {sorted(unknown)}" if unknown else ""))
    print("  PASS" if ok else "  FAIL")
    return ok
