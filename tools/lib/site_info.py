"""The site info tool's sources: community dive site catalogues and report feeds, each kept on this
machine under tools/db/site_info/<key>/ and downloaded as it is first needed, then again once its copy
is older than the freshness the caller asks for. A record is named by its source's own ID, always as
<key>:<id>.

Every source answers on two sides. The historical side is what the source knows of a site, for writing
its site file: its catalogue, found by pin or by name, and one record read in full. The recent side is
what divers have reported there lately, for planning a dive: the reports on one record, and a feed
of every site's latest report where the source keeps one.

A source is a class in SOURCES with:
  key, name, home               its short name, full name and home page
  pins                          whether its catalogue carries a pin for each site, which `near` reads
  catalogue(refresh)            (entries, fetched): every site it lists, each {id, name, lat, lon, where},
                                lat and lon None where it carries no pin
  record(id, refresh)           (record, fetched): {id, name, url, lat, lon, facts: [(label, text)],
                                sections: [(heading, [line])], raw}; a missing ID raises Refused
  recent(id, tz, refresh)       optional: (reports, fetched) on one record, each a Report
  feed(tz, refresh)             optional: (reports, fetched), every site's latest report the source lists
plus a section for it under Sources in tools/site_info.md. A source without a recent side leaves both
methods out.

Every download goes through `cached`, which keeps one JSON file per thing downloaded, its fetch time
inside it, and through `http`, which raises Failed with what failed and the URL asked for: a failed
download stops the run, with no older copy put in its place."""
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from lib import config

ROOT = Path(__file__).resolve().parent.parent.parent
DB = ROOT / "tools" / "db" / "site_info"
FT = 0.3048


class Failed(Exception):
    """A source that could not answer: unreachable, refused, unreadable, or its layout moved."""


class Refused(Exception):
    """A record no source holds, or a reference in the wrong form."""


# ---------------------------------------------------------------- configuration

def cfg(source, key, default):
    """A source's setting: site_info.<source>.<key> in tool-config.jsonc, then site_info.<key>, then
    the default."""
    section = config.load().get("site_info", {})
    own = section.get(source, {}) if source else {}
    if isinstance(own, dict) and key in own:
        return own[key]
    return section.get(key, default)


def hours(source, kind):
    """How old a source's copy of a catalogue, a record or the recent reports may be before it is
    downloaded again."""
    return float(cfg(source, f"{kind}_hours", {"catalogue": 24, "record": 24, "recent": 3}[kind]))


# ---------------------------------------------------------------- downloads and the cache

def http(url, what, headers=None, timeout=30):
    """The body of a GET, or Failed naming `what` and the URL."""
    req = urllib.request.Request(url, headers={"User-Agent": "dive-planning", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:300]
        raise Failed(f"{what}: HTTP {e.code} {body} ({url})".rstrip())
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Failed(f"{what}: unreachable, {getattr(e, 'reason', e)} ({url})")


def http_json(url, what, headers=None):
    body = http(url, what, headers)
    try:
        return json.loads(body)
    except ValueError:
        # An HTML answer where JSON was asked for is an anti-bot challenge or an outage page, never data.
        raise Failed(f"{what}: a page came back where data was asked for, a challenge or an outage ({url})")


def _file(source, name):
    return DB / source / (urllib.parse.quote(name, safe="") + ".json")


def cached(source, name, max_hours, fetch, refresh=False):
    """(data, fetched epoch): the source's copy of `name` under tools/db/site_info/<source>/ when it is
    younger than max_hours, otherwise fetch() downloaded and kept. A failed fetch raises and leaves the
    older copy where it was, unread."""
    path = _file(source, name)
    if not refresh and path.exists():
        try:
            doc = json.loads(path.read_text())
            if time.time() - doc["fetched"] < max_hours * 3600:
                return doc["data"], doc["fetched"]
        except (ValueError, KeyError):
            pass
    data = fetch()
    now = time.time()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"fetched": now, "data": data}, ensure_ascii=False))
    tmp.replace(path)
    return data, now


def fetched_text(epoch, tz):
    """A fetch time in the site's own zone."""
    return datetime.fromtimestamp(epoch, timezone.utc).astimezone(tz).strftime("%Y-%m-%d %H:%M %Z")


# ---------------------------------------------------------------- reports

class Report(dict):
    """One report: `site` (the site's name at the source), `date` (a local date, or None where the
    source gives none), `viz` (the visibility in metres, as reported), `text` (what the diver wrote),
    `details` (lines of the dive's own figures, where the source keeps them), and `nearby`, True for a neighbouring site's report shown beside the site's own."""

    def __init__(self, site, date, viz="", text="", nearby=False, details=()):
        super().__init__(site=site, date=date, viz=viz or "", text=text or "", nearby=nearby,
                         details=list(details))


# ---------------------------------------------------------------- units and geometry

def _num(x):
    return f"{round(x, 1):g}"


def metric(text):
    """Every length in feet in the text, in metres, the words around it kept: '10-15 feet' to
    '3 to 4.6 m', '30ft' to '9.1 m', '20+ ft' to '6.1+ m'."""
    unit = r"\s*(?:feet|foot|ft\b|fsw\b|')"
    t = re.sub(r"(\d+(?:\.\d+)?)\s*(?:-|to|–)\s*(\d+(?:\.\d+)?)" + unit,
               lambda m: f"{_num(float(m[1]) * FT)} to {_num(float(m[2]) * FT)} m", text, flags=re.I)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*\+" + unit, lambda m: f"{_num(float(m[1]) * FT)}+ m", t, flags=re.I)
    t = re.sub(r"(\d+(?:\.\d+)?)" + unit, lambda m: f"{_num(float(m[1]) * FT)} m", t, flags=re.I)
    return t


def km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def distance_text(d):
    return f"{d * 1000:.0f} m" if d < 1 else f"{d:.1f} km"


# ---------------------------------------------------------------- the sources

def _classes():
    from lib import diversatlas, pnwdiving
    return (diversatlas.DiversAtlas, pnwdiving.PnwDiving)


def sources(key=None):
    """Every source in order, or the one named."""
    every = [c() for c in _classes()]
    if key:
        hit = [s for s in every if s.key == key]
        if not hit:
            raise Refused(f"no source '{key}': one of {', '.join(s.key for s in every)}")
        return hit
    return every


def split(ref):
    """'<key>:<id>' to (source, '<id>')."""
    key, sep, rid = ref.partition(":")
    if not sep or not rid:
        raise Refused(f"'{ref}' names no source: give a record as <source>:<id>, "
                      f"one of {', '.join(s.key for s in sources())}")
    return sources(key)[0], rid


# ---------------------------------------------------------------- a site's own record, found afresh

GENERIC = {"the", "of", "and", "a", "reef", "beach", "park", "state", "county", "site", "dive"}


def _key(text):
    """A name's distinctive words: its guide number ('27.', 'J.'), single letters and generic words
    dropped, digits kept, so a site numbered 3 never reads as its neighbour numbered 2."""
    text = re.sub(r"^\s*(?:\d+[a-z]?|[A-Z])\.\s+", "", text or "")
    return {w for w in re.sub(r"[^a-z0-9]+", " ", text.lower()).split()
            if w not in GENERIC and (len(w) > 1 or w.isdigit())}


def names(name):
    """The site's name and each name in parentheses beside it, as distinctive words:
    '<name> (<other name>)' to the words of each."""
    parts = [re.sub(r"\([^)]*\)", " ", name)] + re.findall(r"\(([^)]*)\)", name)
    return [k for k in (_key(p) for p in parts) if k]


def _keys(entry):
    return [k for k in (_key(entry["name"]), _key(entry["id"].replace("-", " "))) if k]


def _exact(entry, ours):
    return any(k in ours for k in _keys(entry))


def _named(entry, ours):
    """Whether a record's name or ID and one of the site's names hold the same distinctive words, one
    set inside the other."""
    return any(k <= w or w <= k for k in _keys(entry) for w in ours)


def match(source, lat, lon, name, refresh=False):
    """(record, how) for the source's record of the site named `name`, read in full, or (None, why)
    where it holds none. Where the catalogue carries pins: the record named like the site within match_m
    of the dive area, or one alone within match_unnamed_m. Where it carries none: the record named like
    the site whose pin lies nearest the dive area, within radius_km for an exact name and match_m for a
    partial one, the next twice as far. Two records that fit alike raise Refused, naming them, so the
    record is named by hand."""
    entries, _ = source.catalogue(refresh)
    ours = names(name)
    reach_m = float(cfg(source.key, "match_m", 300))
    if source.pins:
        near = sorted(((e, km(lat, lon, e["lat"], e["lon"]) * 1000) for e in entries if e.get("lat") is not None),
                      key=lambda r: r[1])
        near = [r for r in near if r[1] <= reach_m]
        named = [r for r in near if _named(r[0], ours)]
        if len(named) > 1:
            exact = [r for r in named if _exact(r[0], ours)]
            named = exact if len(exact) == 1 else named
        if len(named) > 1:
            raise Refused(f"{source.name}: {len(named)} records named like '{name}' within {reach_m:.0f} m, "
                          + ", ".join(f"{source.key}:{e['id']} ({d:.0f} m)" for e, d in named)
                          + "; name the site's record by hand")
        close_m = float(cfg(source.key, "match_unnamed_m", 100))
        if named:
            e, d = named[0]
        elif near and near[0][1] <= close_m and (len(near) == 1 or near[1][1] >= 2 * near[0][1]):
            e, d = near[0]
        else:
            return None, f"no record named like '{name}' within {reach_m:.0f} m, nor one alone within {close_m:.0f} m"
        return source.record(e["id"], refresh)[0], f"by pin, {d:.0f} m from the dive area"

    exact = [e for e in entries if _exact(e, ours)]
    hits = exact or [e for e in entries if _named(e, ours)]
    if not hits:
        return None, f"no site named like '{name}'"
    most = int(cfg(source.key, "match_candidates", 8))
    if len(hits) > most:
        return None, f"'{name}' is too general a name: {len(hits)} sites hold its words"
    limit = float(cfg(source.key, "radius_km", 2)) if exact else reach_m / 1000
    placed = []
    for e in hits:
        rec, _ = source.record(e["id"], refresh)
        placed.append((rec, None if rec.get("lat") is None else km(lat, lon, rec["lat"], rec["lon"])))
    within = sorted(((r, d) for r, d in placed if d is not None and d <= limit), key=lambda x: x[1])
    if not within:
        return None, f"no site named like '{name}' with its pin within {distance_text(limit)} of the dive area"
    if len(within) > 1 and within[1][1] < 2 * within[0][1]:
        raise Refused(f"{source.name}: {len(within)} sites named like '{name}' within {distance_text(limit)}, "
                      + ", ".join(f"{source.key}:{r['id']} ({distance_text(d)})" for r, d in within)
                      + "; name the site's record by hand")
    rec, d = within[0]
    return rec, f"by name, pin {distance_text(d)} from the dive area"
