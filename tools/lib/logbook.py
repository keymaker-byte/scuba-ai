"""The logbook tool's sources: every dive log the tool reads, each turned into one common Dive, so the
tool lists, shows and profiles a dive the same way whatever logged it. Every source is read-only: the
app that keeps a log owns its file, and nothing here writes it.

A dive is named by its source's own dive number, or as <key>:<number> where two sources hold the same
number; a selector that is no number matches the date, the site's name and region, and the tags.

A source is a class listed in `sources()` with:
  key, name                 its short name and its full name
  configured()              None when the source is set up on this machine, else why it is not; a source
                            that is not set up is left out unless named with --source
  dives()                   every dive in the log, each a Dive, in any order; a log that cannot be read
                            raises Failed with what failed and the file
plus a section for it under Sources in tools/logbook.md, and its settings under logbook.<key> in
tool-config.jsonc.

Every value a source hands over is metric: metres, bar, litres, kilograms, celsius, seconds. A dive's
start is the local clock time the dive computer logged, with no zone, and a sample's time is seconds
into the dive. The condition ratings are on one scale of 1 to 5, the worst first: visibility 1 poor to
5 excellent, current 1 strong to 5 slack, wavesize, surge and chill 1 severe to 5 calm or none, and
the diver's own rating 1 to 5."""
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from lib import config

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

RATINGS = ("visibility", "current", "wavesize", "surge", "chill", "rating")
GLOSS = {
    "visibility": {1: "very poor", 2: "poor", 3: "moderate", 4: "good", 5: "excellent"},
    "current": {1: "strong", 2: "notable", 3: "moderate", 4: "mild", 5: "slack/none"},
    "wavesize": {1: "severe", 2: "notable", 3: "moderate", 4: "mild", 5: "calm/none"},
}
GLOSS["surge"] = GLOSS["chill"] = GLOSS["wavesize"]


class Failed(Exception):
    """A log that could not be read: missing, unreadable, or caught mid-save."""


class Refused(Exception):
    """A selector that matches no dive, or several."""


@dataclass
class Site:
    name: str = ""
    lat: float = None
    lon: float = None
    region: str = ""            # the location, state and country, joined, the ocean in parentheses


@dataclass
class Cylinder:
    o2_pct: float = None        # None for air
    he_pct: float = None
    size_l: float = None
    workpressure_bar: float = None
    start_bar: float = None
    end_bar: float = None
    description: str = ""

    def gas(self):
        o2 = self.o2_pct
        if self.he_pct:
            return f"TX{round(o2 or 21)}/{round(self.he_pct)}"
        return "air" if o2 is None or round(o2) == 21 else f"EAN{round(o2)}"


@dataclass
class Sample:
    t_s: int
    depth_m: float = None
    temp_c: float = None
    pressure_bar: float = None


@dataclass
class Dive:
    source: str                 # the source's key
    number: str                 # the source's own dive number
    start: datetime = None      # local clock time, no zone
    duration_s: int = None
    max_depth_m: float = None
    mean_depth_m: float = None
    water_c: float = None
    air_c: float = None
    weight_kg: float = None
    site: Site = field(default_factory=Site)
    computer: str = ""
    buddy: str = ""
    divemaster: str = ""
    ratings: dict = field(default_factory=dict)        # {name in RATINGS: 1 to 5}
    tags: list = field(default_factory=list)
    cylinders: list = field(default_factory=list)      # [Cylinder]
    gas_changes: list = field(default_factory=list)    # [(t_s, cylinder index, o2_pct or None)]
    marks: list = field(default_factory=list)          # [(t_s, label)]
    samples: list = field(default_factory=list)        # [Sample]
    sac_lpm: float = None
    otu: float = None
    cns_pct: float = None
    salinity_gl: float = None
    computer_info: dict = field(default_factory=dict)  # whatever else the computer logged, {label: text}
    notes: str = ""

    @property
    def ref(self):
        return f"{self.source}:{self.number}"

    def clock(self, t_s):
        """The local clock time t_s seconds into the dive, or None."""
        if self.start is None or t_s is None:
            return None
        return self.start + timedelta(seconds=t_s)

    def text(self):
        """What a selector that is no number is matched against."""
        when = self.start.strftime("%Y-%m-%d %H:%M:%S") if self.start else ""
        return f"{when} {self.site.name} {self.site.region} {', '.join(self.tags)}".lower()


# ---------------------------------------------------------------- configuration

def cfg(source, key, default=None):
    """A source's setting: logbook.<source>.<key> in tool-config.jsonc, or the default."""
    own = config.load().get("logbook", {}).get(source, {})
    return own.get(key, default) if isinstance(own, dict) else default


def path_setting(raw):
    """A configured file: ~ expanded, a relative path read against the workspace root."""
    p = os.path.expanduser(raw)
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


# ---------------------------------------------------------------- sources

def sources(only=None):
    """The sources to read: the one named, set up or not, or every one set up on this machine.
    Raises Refused when there are none."""
    from lib import subsurface
    every = [subsurface.Subsurface()]
    if only:
        hit = [s for s in every if s.key == only]
        if not hit:
            raise Refused(f"no logbook source '{only}': the sources are {', '.join(s.key for s in every)}")
        why = hit[0].configured()
        if why:
            raise Refused(f"{hit[0].name}: {why}")
        return hit
    ready = [s for s in every if not s.configured()]
    if not ready:
        raise Refused("no logbook source is set up on this machine:\n"
                      + "\n".join(f"  {s.key}: {s.configured()}" for s in every))
    return ready


def dives(only=None):
    """Every dive from every source read, newest first."""
    out = []
    for s in sources(only):
        out.extend(s.dives())
    out.sort(key=lambda d: d.start or datetime.min, reverse=True)
    return out


def find(selector, only=None):
    """The one dive a selector names: a dive number, <key>:<number>, or text matched against the date,
    the site and the tags. Raises Refused on no match or several, listing them."""
    key, _, rest = selector.partition(":")
    if rest and rest.isdigit() and key.isalpha():
        only, selector = key, rest
    every = dives(only)
    hits = [d for d in every if d.number == selector] if selector.isdigit() else []
    if not hits:
        hits = [d for d in every if selector.lower() in d.text()]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise Refused(f"No dive matches {selector!r}.")
    lines = [f"{selector!r} matches {len(hits)} dives:"]
    for d in hits[:20]:
        when = d.start.strftime("%Y-%m-%d %H:%M:%S") if d.start else "?"
        lines.append(f"  {d.ref:>16}  {when}  {d.site.name or '?'}")
    raise Refused("\n".join(lines))
