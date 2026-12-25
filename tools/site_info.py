#!/usr/bin/env python3
"""What community sources say about a dive site, from every source the tool reads, kept on this machine.

Historical, for writing a site file:
  site_info.py near --file F [--radius KM]          every source's records with a pin near the dive area
  site_info.py near LAT LON [--radius KM]           the same at any coordinate
  site_info.py search TERMS                         every source's records whose name matches every term
  site_info.py record --file F [SOURCE:ID ...]      the site's record in every source, found afresh
  site_info.py record SOURCE:ID ...                 records named by hand

Recent, for planning a dive:
  site_info.py recent --file F [--days N]           the latest reports on the site's records, found afresh
  site_info.py recent SOURCE:ID ... --tz Z          the same on records named by hand
  site_info.py feed --tz Z [--match TEXT]           every site's latest report, from the sources with a feed

Every command takes --source KEY to read one source alone, and --refresh to download again whatever it
reads. A record is named as SOURCE:ID, the source's key and its own ID for the record.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import site_info  # noqa: E402
from lib.site_info import Failed, Refused, distance_text, km  # noqa: E402

RADIUS_KM = float(site_info.cfg(None, "radius_km", 2))
RECENT_DAYS = int(site_info.cfg(None, "recent_days", 14))
STALE_DAYS = int(site_info.cfg(None, "stale_days", 7))


def zone_of(name):
    try:
        return ZoneInfo(name)
    except Exception:
        sys.exit(f"{name} is not an IANA time zone name. Pass the site's `tz` from its JSON.")


def read_site(path):
    try:
        with open(path) as f:
            doc = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"{path}: cannot read the site JSON ({e})")
    for k in ("name", "lat", "lon", "tz"):
        if k not in doc:
            sys.exit(f"{path}: the site JSON has no `{k}`")
    return doc


def age_text(epoch):
    h = (time.time() - epoch) / 3600
    return "just now" if h < 1 / 60 else f"{h * 60:.0f} min ago" if h < 1 else f"{h:.0f} h ago" if h < 48 else f"{h / 24:.0f} days ago"


def chosen(a):
    """The sources a command reads."""
    return site_info.sources(a.source)


def print_entries(rows):
    for e, d in rows:
        print(f"  {e['source']}:{e['id']}")
        line = "  ·  ".join(x for x in (e["name"], e.get("where")) if x)
        print(f"    {line}")
        if e.get("lat") is not None:
            print(f"    pin {e['lat']}, {e['lon']}" + (f"  {distance_text(d)} away" if d is not None else ""))


# ---------------------------------------------------------------- historical

def cmd_near(a):
    if a.file:
        doc = read_site(a.file)
        lat, lon = doc["lat"], doc["lon"]
    elif a.lat is not None and a.lon is not None:
        lat, lon = a.lat, a.lon
    else:
        sys.exit("near takes a coordinate, LAT LON, or a site JSON, --file")
    print(f"Records within {a.radius:g} km of {lat}, {lon}, nearest first\n")
    for s in chosen(a):
        if not s.pins:
            print(f"{s.name}: its catalogue carries no pins; find the site with search\n")
            continue
        entries, fetched = s.catalogue(a.refresh)
        rows = sorted(((dict(e, source=s.key), km(lat, lon, e["lat"], e["lon"]))
                       for e in entries if e.get("lat") is not None), key=lambda r: r[1])
        rows = [r for r in rows if r[1] <= a.radius]
        print(f"{s.name} ({len(entries)} sites, catalogue fetched {age_text(fetched)})")
        print_entries(rows) if rows else print("  none within reach")
        print()


def cmd_search(a):
    terms = [t.lower() for t in a.terms]
    for s in chosen(a):
        entries, fetched = s.catalogue(a.refresh)
        rows = [(dict(e, source=s.key), None) for e in sorted(entries, key=lambda e: e["name"].lower())
                if all(t in f"{e['name']} {e['id']}".lower().replace("-", " ") for t in terms)]
        print(f"{s.name} ({len(entries)} sites, catalogue fetched {age_text(fetched)})")
        print_entries(rows) if rows else print("  no matching sites")
        print()


def print_record(s, r, fetched, site=None):
    print(f"{r['name']}  [{s.key}:{r['id']}]")
    print(f"  {s.name}, {r['url']}, fetched {age_text(fetched)}")
    if r.get("lat") is not None:
        away = f"  {distance_text(km(site['lat'], site['lon'], r['lat'], r['lon']))} from the dive area" if site else ""
        print(f"  pin {r['lat']}, {r['lon']}{away}")
    else:
        print("  no pin")
    for k, v in r["facts"]:
        print(f"  {k}: {v}")
    for heading, lines in r["sections"]:
        print(f"\n  {heading}")
        for line in lines:
            print(f"    {line}" if line else "")


def named_refs(refs, side=None):
    """{source key: (source, id)} for the records named by hand, one a source."""
    named = {}
    for ref in refs:
        s, rid = site_info.split(ref)
        if side and not hasattr(s, side):
            sys.exit(f"{s.name} keeps no reports: it has a historical side alone")
        if s.key in named:
            sys.exit(f"{s.name} is named twice: name the one record of the site in each source")
        named[s.key] = (s, rid)
    return named


def site_records(a, doc, named, side=None):
    """(source, record, how) for each source the command reads, side being the method it needs: the
    record named by hand, or the one found for the site; record None, how the reason, where it holds none."""
    for s in site_info.sources(a.source):
        if side and not hasattr(s, side):
            continue
        if s.key in named:
            yield s, s.record(named[s.key][1], a.refresh)[0], "by hand"
        else:
            yield (s, *site_info.match(s, doc["lat"], doc["lon"], doc["name"], a.refresh))


def cmd_record(a):
    named = named_refs(a.refs)
    if not a.file:
        if not named:
            sys.exit("record takes a site JSON, --file, or records, SOURCE:ID ...")
        found = [(s, s.record(rid, a.refresh)[0], None) for s, rid in named.values()]
        doc = None
    else:
        doc = read_site(a.file)
        found = list(site_records(a, doc, named))
    if a.raw:
        print(json.dumps({s.key: r["raw"] if r else None for s, r, _ in found}, indent=2, ensure_ascii=False))
        return
    if doc:
        print(f"Records of {doc['name']}\n")
    for i, (s, r, how) in enumerate(found):
        if i:
            print("\n" + "-" * 72 + "\n")
        if r is None:
            print(f"{s.name}: no record of the site, {how}")
            continue
        if how:
            print(f"{s.name}: matched {how}")
        print_record(s, r, s.record(r["id"])[1], doc)


# ---------------------------------------------------------------- recent

def report_line(r, today):
    when = r["date"].isoformat() if r["date"] else "undated"
    age = (today - r["date"]).days if r["date"] else None
    stale = "  (stale)" if age is not None and age > STALE_DAYS else ""
    head = f"{when}{stale}" if not r["nearby"] else f"{r['site']}, {when}{stale}"
    out = [f"    {head}"]
    if r["viz"]:
        out.append(f"      viz: {r['viz']}")
    out += [f"      {line}" for line in r["details"]]
    if r["text"]:
        out.append(f"      {r['text']}")
    return out


def cmd_recent(a):
    named = named_refs(a.refs, "recent")
    if a.file:
        doc = read_site(a.file)
        if a.tz and a.tz != doc["tz"]:
            sys.exit(f"--tz {a.tz} differs from the site's own zone, {doc['tz']}")
        tz_name = doc["tz"]
        found = site_records(a, doc, named, "recent")
        head = f" at {doc['name']}"
    elif named and a.tz:
        tz_name, head = a.tz, ""
        found = ((s, s.record(rid, a.refresh)[0], "by hand") for s, rid in named.values())
    else:
        sys.exit("recent takes a site JSON, --file, or the site's records, SOURCE:ID ..., with --tz")
    tz = zone_of(tz_name)
    today = datetime.now(tz).date()
    print(f"Recent reports{head}, the last {a.days} days to {today} ({tz_name})\n")
    for s, rec, how in found:
        if rec is None:
            print(f"{s.name}: no record of the site, {how}\n")
            continue
        rid = rec["id"]
        print(f"{s.name}, {s.key}:{rid} \"{rec['name']}\", matched {how}")
        reports, fetched = s.recent(rid, tz, a.refresh)
        print(f"  fetched {site_info.fetched_text(fetched, tz)}")
        own = sorted((r for r in reports if not r["nearby"]), key=lambda r: r["date"] or today, reverse=True)
        within = [r for r in own if r["date"] and (today - r["date"]).days <= a.days]
        if within:
            for r in within:
                print("\n".join(report_line(r, today)))
        elif own and own[0]["date"]:
            print(f"    none in the last {a.days} days; the latest:")
            print("\n".join(report_line(own[0], today)))
        else:
            print("    no reports")
        near = sorted((r for r in reports if r["nearby"] and r["date"] and (today - r["date"]).days <= a.days),
                      key=lambda r: r["date"], reverse=True)
        if near:
            print("  nearby sites")
            for r in near:
                print("\n".join(report_line(r, today)))
        print()


def cmd_feed(a):
    tz = zone_of(a.tz)
    today = datetime.now(tz).date()
    any_feed = False
    for s in chosen(a):
        if not hasattr(s, "feed"):
            continue
        any_feed = True
        reports, fetched = s.feed(tz, a.refresh)
        rows = [r for r in reports if r["date"] is None or (today - r["date"]).days <= a.days]
        if a.match:
            rows = [r for r in rows if a.match.lower() in f"{r['site']} {r.get('id') or ''}".lower().replace("-", " ")]
        print(f"{s.name}, every site's latest report, fetched {site_info.fetched_text(fetched, tz)}")
        if not rows:
            print("  no matching reports")
        for r in sorted(rows, key=lambda r: r["date"] or today, reverse=True):
            when = r["date"].isoformat() if r["date"] else "undated"
            stale = "  (stale)" if r["date"] and (today - r["date"]).days > STALE_DAYS else ""
            print(f"  {r['site']}  [{s.key}:{r.get('id')}]  {when}{stale}")
            print(f"    viz: {r['viz']}")
        print()
    if not any_feed:
        print("no source read here keeps a feed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--source", help="read one source alone, by its key")
        p.add_argument("--refresh", action="store_true", help="download again whatever the command reads")
        return p

    n = common(sub.add_parser("near", help="historical: every source's records with a pin near a point"))
    n.add_argument("lat", type=float, nargs="?")
    n.add_argument("lon", type=float, nargs="?")
    n.add_argument("--file", help="a site JSON: its dive area coordinate")
    n.add_argument("--radius", type=float, default=RADIUS_KM, help=f"km (default {RADIUS_KM:g})")
    n.set_defaults(func=cmd_near)

    s = common(sub.add_parser("search", help="historical: records whose name matches every term"))
    s.add_argument("terms", nargs="+")
    s.set_defaults(func=cmd_search)

    r = common(sub.add_parser("record", help="historical: the site's records in full"))
    r.add_argument("refs", nargs="*", help="SOURCE:ID, a record named by hand, over the one found")
    r.add_argument("--file", help="the site JSON: its records found by pin and by name, each pin's distance printed")
    r.add_argument("--raw", action="store_true", help="the record as the source gave it, as JSON")
    r.set_defaults(func=cmd_record)

    c = common(sub.add_parser("recent", help="recent: the latest reports on the site's records"))
    c.add_argument("refs", nargs="*", help="SOURCE:ID, a site's record named by hand, over the one found")
    c.add_argument("--file", help="the site JSON: its records found by pin and by name, its tz read")
    c.add_argument("--tz", help="the zone the reports are dated in; with --file, must match the site's")
    c.add_argument("--days", type=int, default=RECENT_DAYS, help=f"default {RECENT_DAYS}")
    c.set_defaults(func=cmd_recent)

    f = common(sub.add_parser("feed", help="recent: every site's latest report, from the sources with a feed"))
    f.add_argument("--tz", required=True, help="the IANA zone the reports are dated in")
    f.add_argument("--match", help="only sites whose name holds this text")
    f.add_argument("--days", type=int, default=RECENT_DAYS, help=f"default {RECENT_DAYS}")
    f.set_defaults(func=cmd_feed)

    a = ap.parse_args()
    try:
        a.func(a)
    except Refused as e:
        sys.exit(str(e))
    except Failed as e:
        sys.exit(f"{e}\nStop and report it: what failed, and what it was meant to provide.")


if __name__ == "__main__":
    main()
