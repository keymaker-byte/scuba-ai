"""PNW Diving (pnwdiving.com), a regional community dive site: a page per dive site with
its pin, its facing, a guidebook write-up and the latest diver report, and on the home page a table of
every site's latest visibility report over the last week or so.

What is read, and what is not, follows the line the operator draws in robots.txt: the sitemap, the home
page and each site's own page (`/<slug>`) are allowed and read as served, the data the server renders
into the page. The full report bodies under `/*/reports` are disallowed and never read, nor the reports
API the page's map calls from the browser.

Kept under tools/db/site_info/pnwdiving/: `catalogue.json`, every dive site's slug from the sitemap (a
site is a slug with a `/visibility` page beside it); one file per site page read, `<slug>.json`, the
page's own site document; and `feed.json`, the home page table."""
import html as H
import json
import re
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


class PnwDiving:
    """PNW Diving: about 240 sites, each with a write-up
    and its latest diver report, and the home page's feed of recent visibility."""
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
            url = f"{HOME}/{slug}"
            page = site_info.http(url, f"PNW Diving page {slug}").decode("utf-8", errors="replace")
            v = _state(page, f"page {slug}", url).get("visibilityData") or {}
            doc = v.get("siteDocument")
            if not isinstance(doc, dict):
                raise Failed(f"PNW Diving page {slug}: no site document in the page; its layout moved ({url})")
            keep = ("Lat", "Long", "DrivingLat", "DrivingLong", "City", "Regions", "Facing", "Resources",
                    "AuthoritativeReviewContent", "LatestVisibility", "LatestDiveDate", "LatestDescription",
                    "internalLinks")
            return {"name": v.get("diveSiteDisplayName") or doc.get("id") or slug,
                    "history": v.get("visHistorySummaryText") or "",
                    **{k: doc.get(k) for k in keep}}
        return site_info.cached(self.key, slug, max_hours, fetch, refresh)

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
        if d.get("LatestVisibility") or d.get("LatestDescription"):
            sec = (d.get("LatestDiveDate") or {}).get("seconds")
            date = datetime.fromtimestamp(int(sec), timezone.utc).astimezone(tz).date() if sec else None
            out.append(Report(d["name"], date, site_info.metric(H.unescape(d.get("LatestVisibility") or "")),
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
