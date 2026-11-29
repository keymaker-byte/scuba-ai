#!/usr/bin/env python3
"""The dive logbook, read-only, from every dive log source set up on this machine: Subsurface.

  logbook.py list [--site S] [--since D] [--limit N]   recent dives, one line each
  logbook.py show SELECTOR                             one dive: aggregates, ratings, marks, notes
  logbook.py profile SELECTOR [--csv]                  one dive: the per-sample series

A SELECTOR is a dive number, <source>:<number>, or text matched against the date, the site's name and
region, and the tags. Every command takes --source KEY to read one source alone.
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import logbook as L  # noqa: E402


def when(d):
    return d.start.strftime("%Y-%m-%d %H:%M:%S") if d.start else "?"


def clock(d, t_s):
    c = d.clock(t_s)
    return c.strftime("%H:%M:%S") if c else ""


def mmss(t_s):
    return f"{t_s // 60}:{t_s % 60:02d}" if t_s is not None else "?"



def cmd_list(args):
    srcs = L.sources(args.source)
    rows = []
    for d in L.dives(args.source):
        if args.site and args.site.lower() not in f"{d.site.name} {d.site.region}".lower():
            continue
        if args.since and (d.start is None or d.start.strftime("%Y-%m-%d") < args.since):
            continue
        rows.append(d)
    if args.limit:
        rows = rows[: args.limit]
    many = len(srcs) > 1
    w = 16 if many else 4
    print(f"{'#':>{w}}  {'date':<19}  {'site':<26}  {'max':>6}  {'min':>4}  {'temp':>5}  {'vis':>3}  gas")
    for d in rows:
        mins = f"{d.duration_s // 60}m" if d.duration_s else ""
        md = f"{d.max_depth_m:.1f}m" if d.max_depth_m is not None else ""
        wt = f"{d.water_c:.0f} °C" if d.water_c is not None else ""
        vis = d.ratings.get("visibility", "")
        gas = d.cylinders[0].gas() if d.cylinders else ""
        num = d.ref if many else d.number
        print(f"{num:>{w}}  {when(d):<19}  {(d.site.name or '?')[:26]:<26}  {md:>6}  {mins:>4}  "
              f"{wt:>5}  {vis:>3}  {gas}")


def cmd_show(args):
    d = L.find(args.selector, args.source)
    print(f"Dive {d.ref}  {when(d)}  {d.site.name or '?'}")
    if d.site.name:
        gps = f"  ({d.site.lat:.6f}, {d.site.lon:.6f})" if d.site.lat is not None else ""
        print(f"  location     {d.site.name}{gps}")
        if d.site.region:
            print(f"  region       {d.site.region}")
    if d.computer:
        print(f"  computer     {d.computer}")
    if d.duration_s:
        print(f"  duration     {d.duration_s // 60} min ({d.duration_s} s)")
    if d.max_depth_m is not None:
        avg = f"   avg {d.mean_depth_m:.1f} m" if d.mean_depth_m is not None else ""
        print(f"  max depth    {d.max_depth_m:.1f} m{avg}")
    else:
        print("  max depth    (none)")
    if d.water_c is not None:
        print(f"  temperature  water {d.water_c:.1f} °C" + (f", air {d.air_c:.1f} °C" if d.air_c is not None else ""))
    if d.weight_kg is not None:
        print(f"  weight       {d.weight_kg:.1f} kg")
    for lbl in ("buddy", "divemaster"):
        if getattr(d, lbl):
            print(f"  {lbl:<12} {getattr(d, lbl)}")
    for k in L.RATINGS:
        v = d.ratings.get(k)
        if v is not None:
            gloss = L.GLOSS.get(k, {}).get(v)
            print(f"  {k:<12} {v}/5" + (f" ({gloss})" if gloss else ""))
    for k, v in d.computer_info.items():
        print(f"  {k:<12} {v}")
    if d.tags:
        print(f"  tags         {', '.join(d.tags)}")
    for c in d.cylinders:
        if c.start_bar is not None and c.end_bar is not None:
            rng = f"  {c.start_bar:.0f}->{c.end_bar:.0f} bar"
        elif c.end_bar is not None:
            rng = f"  end {c.end_bar:.0f} bar"
        else:
            rng = ""
        size = f"  {c.size_l:.1f} L" if c.size_l is not None else ""
        wp = f" @ {c.workpressure_bar:.0f} bar" if c.workpressure_bar is not None else ""
        desc = f" ({c.description})" if c.description else ""
        print(f"  gas          {c.gas()}{size}{wp}{desc}{rng}")
    if len(d.cylinders) > 1:
        for t_s, cyl, o2 in sorted(d.gas_changes, key=lambda g: g[0] or 0):
            print(f"  gas change   {mmss(t_s)}  cylinder {cyl}" + (f" ({o2:.0f}% O2)" if o2 is not None else ""))
    if d.sac_lpm is not None:
        print(f"  SAC          {d.sac_lpm:.1f} l/min")
    if d.otu is not None:
        print(f"  OTU          {d.otu:.0f}")
    if d.cns_pct is not None:
        print(f"  CNS          {d.cns_pct:.0f}%")
    if d.salinity_gl is not None:
        print(f"  salinity     {d.salinity_gl:.0f} g/l")

    s = d.samples
    if s:
        deep = max(s, key=lambda x: x.depth_m or 0)
        at = f"  ({clock(d, deep.t_s)})" if d.clock(deep.t_s) else ""
        print(f"  deepest      {deep.depth_m:.1f} m at {deep.t_s / 60:.1f} min into the dive{at}")
        temps = [x.temp_c for x in s if x.temp_c is not None]
        if temps:
            print(f"  temp range   {min(temps):.0f} to {max(temps):.0f} °C across {len(s)} samples")
    if d.marks:
        print("  marks:")
        for t_s, lbl in sorted(d.marks, key=lambda m: m[0] or 0):
            at = f"  ({clock(d, t_s)})" if d.clock(t_s) else ""
            print(f"    {mmss(t_s)}  {lbl}{at}")
    if d.notes:
        print("  notes:")
        for line in d.notes.splitlines():
            print(f"    {line}")


def cmd_profile(args):
    d = L.find(args.selector, args.source)
    if not d.samples:
        sys.exit(f"Dive {d.ref} has no samples.")
    cols = ["clock", "t_min", "depth_m", "temp_c", "pressure_bar"]
    fmt = lambda v, f: f.format(v) if v is not None else ""  # noqa: E731
    rows = [[clock(d, x.t_s), fmt(x.t_s / 60 if x.t_s is not None else None, "{:.2f}"),
             fmt(x.depth_m, "{:.1f}"), fmt(x.temp_c, "{:.1f}"), fmt(x.pressure_bar, "{:.1f}")]
            for x in d.samples]
    if args.csv:
        w = csv.writer(sys.stdout)
        w.writerow(cols)
        w.writerows(rows)
        return
    print(f"Dive {d.ref}  {when(d)}  {d.site.name or '?'}  ({len(d.samples)} samples)")
    print(f"  {'clock':<9} {'min':>6} {'depth':>7} {'temp':>5} {'press':>7}")
    for r in rows:
        print(f"  {r[0]:<9} {r[1]:>6} {r[2]:>7} {r[3]:>5} {r[4]:>7}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--source", help="read one source alone, by its key (subsurface)")
    pl = sub.add_parser("list", parents=[common], help="recent dives, one line each")
    pl.add_argument("--site", help="text matched against the site's name and region")
    pl.add_argument("--since", help="dives on or after YYYY-MM-DD")
    pl.add_argument("--limit", type=int, default=25)
    pl.set_defaults(func=cmd_list)
    ps = sub.add_parser("show", parents=[common], help="full detail for one dive")
    ps.add_argument("selector")
    ps.set_defaults(func=cmd_show)
    pp = sub.add_parser("profile", parents=[common], help="the per-sample time series")
    pp.add_argument("selector")
    pp.add_argument("--csv", action="store_true")
    pp.set_defaults(func=cmd_profile)
    args = p.parse_args()
    try:
        args.func(args)
    except (L.Failed, L.Refused) as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
