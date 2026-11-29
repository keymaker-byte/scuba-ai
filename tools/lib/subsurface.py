"""Subsurface's saved logbook, read for the logbook tool, never written: Subsurface owns the file and
rewrites it on every save.

The file is Subsurface's native XML (program='subsurface', also saved as .ssrf). Every value carries its
unit inline (depth='23.1 m', pressure0='219.67 bar', size='9.67 l', temp='52.0 F'), so each is converted
off its suffix to metric, whatever units the app displays. The site table comes before the dives, so
one pass through the file reads both. A site's name is the site alone; its location (e.g. "Howe Sound")
is in the site's notes, and its ocean, country and state are in its georeference entries (taxonomy
categories 1, 2 and 3). Subsurface's condition ratings already run 1 to 5, the worst first, the scale
lib/logbook.py holds them on."""
import os
import re
from datetime import datetime
from xml.etree.ElementTree import ParseError, iterparse

from lib.logbook import Cylinder, Dive, Failed, RATINGS, Sample, Site, cfg, path_setting

ENV = "SUBSURFACE_XML"
_SCALE = {"m": 1.0, "ft": 0.3048, "bar": 1.0, "psi": 0.0689476, "l": 1.0, "cuft": 28.3168,
          "ft3": 28.3168, "kg": 1.0, "lbs": 0.453592, "lb": 0.453592, "g/l": 1.0, "%": 1.0,
          "l/min": 1.0}
EVENT_BOOKMARK = "8"


def metric(s):
    """'23.1 m' -> 23.1; '70.0 F' -> 21.1; the unit read off the suffix, the result metric."""
    if not s:
        return None
    m = re.match(r"\s*(-?[\d.]+)\s*([a-zA-Z/%0-9]*)", s)
    if not m:
        return None
    v, u = float(m.group(1)), m.group(2)
    if u == "F":
        return (v - 32.0) * 5.0 / 9.0
    if u in ("C", ""):
        return v
    return v * _SCALE.get(u, 1.0)


def mmss(s):
    """'75:00 min' or '3:00 min' -> seconds."""
    if not s:
        return None
    m = re.match(r"\s*(\d+):(\d+)", s)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _float(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


class Subsurface:
    """Subsurface's saved logbook, its path set in logbook.subsurface.file in tool-config.jsonc, or by
    the SUBSURFACE_XML environment variable."""
    key = "subsurface"
    name = "Subsurface"

    def path(self):
        raw = os.environ.get(ENV) or cfg(self.key, "file")
        return path_setting(raw) if raw else None

    def configured(self):
        p = self.path()
        if p is None:
            return (f"no logbook file set: set logbook.subsurface.file in tool-config.jsonc (or the {ENV} "
                    f"environment variable) to the logbook Subsurface saves")
        if not os.path.exists(p):
            return f"logbook not found: {p}; save it from Subsurface (File > Save), or fix logbook.subsurface.file"
        return None

    def dives(self):
        p = self.path()
        sites, out = {}, []
        try:
            for _, el in iterparse(p, events=("end",)):
                if el.tag == "site":
                    sites[el.get("uuid")] = self._site(el)
                    el.clear()
                elif el.tag == "dive":
                    out.append(self._dive(el, sites))
                    el.clear()
        except ParseError as e:
            raise Failed(f"Subsurface: could not parse {p}: {e}\n"
                         f"If Subsurface is open and mid-save, close it and try again.")
        except OSError as e:
            raise Failed(f"Subsurface: could not read {p}: {e}")
        return out

    @staticmethod
    def _site(el):
        gps = (el.get("gps") or "").split()
        geo = {g.get("cat"): g.get("value") for g in el.findall("geo")}
        location = (el.findtext("notes") or "").strip()
        region = ", ".join(x for x in (location, geo.get("3"), geo.get("2")) if x)
        if geo.get("1"):
            region += f" ({geo['1']})"
        return Site(name=el.get("name") or "",
                    lat=_float(gps[0]) if len(gps) == 2 else None,
                    lon=_float(gps[1]) if len(gps) == 2 else None,
                    region=region)

    def _dive(self, el, sites):
        a = el.attrib
        try:
            start = datetime.strptime(f"{a.get('date')} {a.get('time')}", "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            start = None
        dc = el.find("divecomputer")
        depth = dc.find("depth") if dc is not None else None
        temp = dc.find("temperature") if dc is not None else None
        events = dc.findall("event") if dc is not None else []
        ws = el.find("weightsystem")
        return Dive(
            source=self.key,
            number=a.get("number") or "",
            start=start,
            duration_s=mmss(a.get("duration")),
            max_depth_m=metric(depth.get("max")) if depth is not None else None,
            mean_depth_m=metric(depth.get("mean")) if depth is not None else None,
            water_c=metric(temp.get("water")) if temp is not None else None,
            air_c=metric(temp.get("air")) if temp is not None else None,
            weight_kg=metric(ws.get("weight")) if ws is not None else None,
            site=sites.get(a.get("divesiteid"), Site()),
            computer=(dc.get("model") if dc is not None else "") or "",
            buddy=(el.findtext("buddy") or "").strip(),
            divemaster=(el.findtext("divemaster") or "").strip(),
            ratings={k: int(a[k]) for k in RATINGS if (a.get(k) or "").isdigit()},
            tags=[t.strip() for t in (a.get("tags") or "").split(",") if t.strip()],
            cylinders=[Cylinder(o2_pct=metric(c.get("o2")), he_pct=metric(c.get("he")),
                                size_l=metric(c.get("size")), workpressure_bar=metric(c.get("workpressure")),
                                start_bar=metric(c.get("start")), end_bar=metric(c.get("end")),
                                description=c.get("description") or "")
                       for c in el.findall("cylinder")],
            gas_changes=[(mmss(e.get("time")), _int(e.get("cylinder")), metric(e.get("o2")))
                         for e in events if e.get("name") == "gaschange"],
            marks=[(mmss(e.get("time")), e.get("name") or "bookmark")
                   for e in events if e.get("type") == EVENT_BOOKMARK],
            samples=[Sample(mmss(s.get("time")), metric(s.get("depth")), metric(s.get("temp")),
                            metric(s.get("pressure0")))
                     for s in (dc.findall("sample") if dc is not None else [])],
            sac_lpm=metric(a.get("sac")),
            otu=metric(a.get("otu")),
            cns_pct=metric(a.get("cns")),
            salinity_gl=metric(a.get("watersalinity")),
            computer_info={e.get("key"): e.get("value")
                           for e in (dc.findall("extradata") if dc is not None else [])},
            notes=(el.findtext("notes") or "").strip(),
        )


def _int(s):
    try:
        return int(s)
    except (TypeError, ValueError):
        return None
