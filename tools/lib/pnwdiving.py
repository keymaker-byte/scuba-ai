"""PNW Diving (pnwdiving.com), a regional community dive site: a page per dive site with
its pin, its facing, a guidebook write-up and its divers' reports, and on the home page a table of
every site's latest visibility report over the last week or so.

What is read is what the server writes into an ordinary page that robots.txt allows: the sitemap, the
home page and each site's `/<slug>/visibility`, which holds the same site document as `/<slug>` and the
site's newest reports, four of them. The older ones reach a browser alone, from the operator's own
database; that database is never read here.

Kept under tools/db/site_info/pnwdiving/: `catalogue.json`, every dive site's slug from the sitemap (a
site is a slug with a `/visibility` page beside it); one file per site page read, `<slug>.json`, the
page's own site document and its reports; `feed.json`, the home page table; and `reports/<slug>.json`,
every report ever read there, by its ID, added to on each download and never expired: the one file here
that a new download cannot bring back."""
import html as H
import json
import re
import urllib.parse
from datetime import datetime, timedelta, timezone

from lib import site_info
from lib.site_info import Failed, Refused, Report

HOME = "https://pnwdiving.com"


def _state(page, what, url):
    """The data the server rendered into the page, Angular's transfer state."""
    m = re.search(r'<script id="ng-state"[^>]*>(.*?)</script>', page, re.S)
    if not m:
        raise Failed(f"PNW Diving {what}: the page carries no server-rendered state; its layout moved ({url})")
    try:
        return json.loads(m.group(1))
    except ValueError:
        raise Failed(f"PNW Diving {what}: the page's state does not parse; its layout moved ({url})")


def _bbcode(text):
    """The write-up's markup as plain text, split at its [h3] headings: [(heading, [line])]."""
    t = re.sub(r"\[img=[^\]]*\].*?\[/img\]", "", text, flags=re.S)
    t = re.sub(r"\[(?:depth|length|distance|height|width)=~?([\d.]+\s*[a-z]*)[^\]]*\]", lambda m: site_info.metric(m[1]), t)
    t = re.sub(r"^\s*\[\*\]\s*", "- ", t, flags=re.M)
    t = re.sub(r"\[url=[^\]]*\](.*?)\[/url\]", r"\1", t, flags=re.S)
    t = re.sub(r"\[h3\](.*?)\[/h3\]", "\n\x00\\1\x00\n", t)
    t = re.sub(r"\[/?\w+(?:=[^\]]*)?\]", "", t)
    t = site_info.metric(t)
    out, heading, lines = [], "write-up", []
    for line in t.splitlines():
        if line.startswith("\x00") and line.endswith("\x00"):
            out.append((heading, lines))
            heading, lines = line.strip("\x00").strip().lower(), []
        else:
            lines.append(line.rstrip())
    out.append((heading, lines))
    cleaned = []
    for h, ls in out:
        body = re.sub(r"\n{3,}", "\n\n", "\n".join(ls)).strip()
        if body:
            cleaned.append((h, body.splitlines()))
    return cleaned


def _one_line(text):
    """A diver's report as one line of plain text, its markup dropped and its lengths in metres."""
    t = re.sub(r"\[(\w+)\]\[/\1\]|\[/?\w+(?:=[^\]]*)?\]", " ", H.unescape(text))
    return site_info.metric(" ".join(t.split()))


def _age_days(s):
    s = s.lower().strip()
    if "today" in s or "hour" in s or "minute" in s or "just" in s:
        return 0
    if "yesterday" in s:
        return 1
    m = re.search(r"(\d+)\s*day", s)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)\s*week", s)
    if m:
        return int(m.group(1)) * 7
    return None


# What is kept of a report: the dive and its conditions, no diver's name, account, photo or comment.
REPORT_KEYS = ("DiveDate", "InsertDate", "Visibility", "Description", "DayOrNight", "SplashTime",
               "SplashTimeAccurate", "ObservedSlackTime", "ObservedSlackTimeAccurate", "TideCurrentStation",
               "TideCurrentNote", "MaxDepth", "OriginalDepthUnits", "BottomTime", "DepthTemp", "ShallowTemp")


def _is_report(r):
    """A diver's report, not one of the maps or photo sets listed among them, nor one marked private."""
    return (isinstance(r, dict) and bool(r.get("id")) and r.get("ReportType") != "Map" and not r.get("Secret")
            and bool(r.get("Visibility") or r.get("Description")))


def _number(x):
    try:
        n = float(x)
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def _celsius(x):
    """A water temperature in celsius. The record's unit field names what the diver typed, not what is
    stored, so the figure itself tells: no dive is in water over 35 °C, nor under 35 °F."""
    n = _number(x)
    return None if n is None else n if n < 35 else (n - 32) / 1.8


def _details(r):
    """The dive's own figures as lines: the dive, then the current as the diver met it."""
    dive, current = [], []
    if r.get("DayOrNight"):
        dive.append(r["DayOrNight"].lower())
    depth = _number(r.get("MaxDepth"))
    if depth and r.get("OriginalDepthUnits", "ft") in ("ft", ""):
        dive.append(f"max {depth * site_info.FT:.1f} m")
    if _number(r.get("BottomTime")):
        dive.append(f"{_number(r['BottomTime']):g} min")
    for key, where in (("DepthTemp", "at depth"), ("ShallowTemp", "in the shallows")):
        c = _celsius(r.get(key))
        if c is not None:
            dive.append(f"{c:.1f} °C {where}")

    def clock(key):
        return ("" if r.get(f"{key}Accurate") == "Yes" else "about ") + r[key]
    if r.get("SplashTime"):
        current.append(f"splash {clock('SplashTime')}")
    if r.get("ObservedSlackTime"):
        current.append(f"slack observed {clock('ObservedSlackTime')}")
    if r.get("TideCurrentStation"):
        current.append(f"planned on {site_info.metric(r['TideCurrentStation'])}")
    if r.get("TideCurrentNote"):
        current.append(f"note: {_one_line(r['TideCurrentNote'])}")
    return [f"{k}: {', '.join(v)}" for k, v in (("dive", dive), ("current", current)) if v]


def _saved_path(slug):
    return site_info.DB / PnwDiving.key / "reports" / (urllib.parse.quote(slug, safe="") + ".json")


def _saved(slug):
    """{id: report}, every report kept for the site."""
    path = _saved_path(slug)
    if not path.exists():
        return {}
    try:
        doc = json.loads(path.read_text())
        if not isinstance(doc, dict):
            raise ValueError("not a set of reports")
        return doc
    except (OSError, ValueError) as e:
        raise Failed(f"PNW Diving saved reports of {slug}: {path} does not read ({e}); "
                     "it holds reports the site no longer serves, so it is left as it is")


def _save(slug, reports):
    """Adds the page's reports to those kept, a report edited since taking its new words."""
    kept = _saved(slug)
    merged = {**kept, **reports}
    if merged != kept:
        path = _saved_path(slug)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(merged, ensure_ascii=False, indent=1))
        tmp.replace(path)


class PnwDiving:
    """PNW Diving: about 240 sites, each with a write-up
    and its divers' reports, and the home page's feed of recent visibility."""
    key = "pnwdiving"
    name = "PNW Diving"
    home = HOME
    pins = False

    def catalogue(self, refresh=False):
        def fetch():
            url = f"{HOME}/sitemap.xml"
            xml = site_info.http(url, "PNW Diving sitemap").decode("utf-8", errors="replace")
            paths = {p.rstrip("/") for p in re.findall(r"<loc>https://pnwdiving\.com(/[^<]*)</loc>", xml)}
            slugs = sorted(p.split("/")[1] for p in paths if re.fullmatch(r"/[^/]+/visibility", p))
            if not slugs:
                raise Failed(f"PNW Diving sitemap: no dive sites in it; its layout moved ({url})")
            return [{"id": s, "name": s.replace("-", " "), "lat": None, "lon": None, "where": ""} for s in slugs]
        return site_info.cached(self.key, "catalogue", site_info.hours(self.key, "catalogue"), fetch, refresh)

    def _page(self, slug, max_hours, refresh):
        if slug not in {e["id"] for e in self.catalogue()[0]}:
            raise Refused(f"PNW Diving lists no dive site '{slug}'; find it with search")

        def fetch():
            url = f"{HOME}/{slug}/visibility"
            page = site_info.http(url, f"PNW Diving page {slug}").decode("utf-8", errors="replace")
            v = _state(page, f"page {slug}", url).get("visibilityData") or {}
            doc = v.get("siteDocument")
            if not isinstance(doc, dict):
                raise Failed(f"PNW Diving page {slug}: no site document in the page; its layout moved ({url})")
            if not isinstance(v.get("siteRecords"), list):
                raise Failed(f"PNW Diving page {slug}: no reports in the page; its layout moved ({url})")
            reports = {r["id"]: {k: r[k] for k in REPORT_KEYS if r.get(k) not in (None, "")}
                       for r in v["siteRecords"] if _is_report(r)}
            _save(slug, reports)
            keep = ("Lat", "Long", "DrivingLat", "DrivingLong", "City", "Regions", "Facing", "Resources",
                    "AuthoritativeReviewContent", "LatestVisibility", "LatestDiveDate", "LatestDescription",
                    "internalLinks")
            return {"name": v.get("diveSiteDisplayName") or doc.get("id") or slug,
                    "history": v.get("visHistorySummaryText") or "",
                    "reports": reports,
                    **{k: doc.get(k) for k in keep}}
        data, fetched = site_info.cached(self.key, slug, max_hours, fetch, refresh)
        if "reports" not in data:  # a copy from before the reports were kept
            data, fetched = site_info.cached(self.key, slug, max_hours, fetch, True)
        return data, fetched

    def record(self, slug, refresh=False):
        d, fetched = self._page(slug, site_info.hours(self.key, "record"), refresh)
        facts = []
        city = d.get("City") or ""
        where = ", ".join(x for x in [city] + [r for r in d.get("Regions") or [] if r and r not in city] if x)
        if where:
            facts.append(("place", where))
        if d.get("Facing"):
            facts.append(("faces", d["Facing"]))
        if d.get("DrivingLat") and d.get("DrivingLong"):
            facts.append(("driving to", f"{float(d['DrivingLat']):.5f}, {float(d['DrivingLong']):.5f}"))
        for r in d.get("Resources") or []:
            facts.append(("resource", f"{r.get('Name', '').strip()} <{r.get('Url', '')}>".strip()))
        nearby = [n.get("name") for n in ((d.get("internalLinks") or {}).get("nearbySites") or []) if n.get("name")]
        if nearby:
            facts.append(("nearby sites", ", ".join(nearby)))

        sections = []
        review = d.get("AuthoritativeReviewContent") or {}
        if review.get("Text"):
            parts = _bbcode(review["Text"])
            if parts and review.get("PublishedAt"):
                h, lines = parts[0]
                parts[0] = (f"{h} (published {review['PublishedAt']})", lines)
            sections += parts
        if d.get("history"):
            sections.append(("visibility history", site_info.metric(d["history"]).splitlines()))

        lat, lon = d.get("Lat"), d.get("Long")
        return {"id": slug, "name": d["name"], "url": f"{HOME}/{slug}",
                "lat": float(lat) if lat else None, "lon": float(lon) if lon else None,
                "facts": facts, "sections": sections, "raw": d}, fetched

    def recent(self, slug, tz, refresh=False):
        d, fetched = self._page(slug, site_info.hours(self.key, "recent"), refresh)
        out = []

        def day(stamp):
            sec = (stamp or {}).get("seconds")
            return datetime.fromtimestamp(int(sec), timezone.utc).astimezone(tz).date() if sec else None
        reports = {**_saved(slug), **d["reports"]}
        for r in sorted(reports.values(), key=lambda r: r.get("InsertDate") or 0, reverse=True):
            out.append(Report(d["name"], day(r.get("DiveDate")),
                              site_info.metric(H.unescape(r.get("Visibility") or "")),
                              _one_line(r.get("Description") or ""), details=_details(r)))
        if not out and (d.get("LatestVisibility") or d.get("LatestDescription")):
            out.append(Report(d["name"], day(d.get("LatestDiveDate")), site_info.metric(H.unescape(d.get("LatestVisibility") or "")),
                              _one_line(d.get("LatestDescription") or "")))
        nearby = {n.get("name") for n in ((d.get("internalLinks") or {}).get("nearbySites") or []) if n.get("name")}
        nearby |= {n.get("id") for n in ((d.get("internalLinks") or {}).get("nearbySites") or []) if n.get("id")}
        feed, _ = self.feed(tz, refresh)
        out += [Report(r["site"], r["date"], r["viz"], nearby=True) for r in feed if r["site"] in nearby]
        return out, fetched

    def feed(self, tz, refresh=False):
        def fetch():
            url = f"{HOME}/"
            h = site_info.http(url, "PNW Diving home page").decode("utf-8", errors="replace")
            i = h.lower().find("recent dive report")
            if i < 0:
                raise Failed(f"PNW Diving home page: no Recent Dive Reports table; its layout moved ({url})")
            seg = h[i:]
            end = seg.lower().find("</table>")
            seg = seg[:end if end > 0 else 12000]
            rows = []
            for tr in re.findall(r"<tr[^>]*mat-row.*?</tr>", seg, re.S | re.I):
                cells = [re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "", c))).strip()
                         for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)]
                href = re.search(r'href="/([^"/]+)"', tr)
                if len(cells) >= 3:
                    rows.append({"slug": href.group(1) if href else None, "site": cells[0],
                                 "viz": cells[1], "age": cells[2]})
            if not rows:
                raise Failed(f"PNW Diving home page: the Recent Dive Reports table holds no rows; its layout moved ({url})")
            return rows
        rows, fetched = site_info.cached(self.key, "feed", site_info.hours(self.key, "recent"), fetch, refresh)
        day = datetime.fromtimestamp(fetched, timezone.utc).astimezone(tz).date()
        out = []
        for r in rows:
            age = _age_days(r["age"])
            rep = Report(r["site"], None if age is None else day - timedelta(days=age), site_info.metric(r["viz"]))
            rep["id"] = r["slug"]
            out.append(rep)
        return out, fetched
