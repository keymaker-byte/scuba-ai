"""Divers Atlas (diversatlas.org), a nonprofit, user-contributed database of dive sites worldwide, read
through the Supabase REST API its own site reads, with the key in tool-config.jsonc's
site_info.diversatlas.api_key. The table and column names are the site's internal schema: a query that
starts failing or comes back empty means the schema moved.

Kept under tools/db/site_info/diversatlas/: `catalogue.json`, every site's ID, name, pin and place, read
1,000 rows a request; and one file per record read, `<slug>.json`."""
import json
import urllib.parse
from datetime import datetime

from lib import site_info
from lib.site_info import Failed, Refused, Report

DATABASE_URL = "https://loefamhnvuxtegojrcgr.supabase.co"
LIST_COLUMNS = "site_id,slug,name,latitude,longitude,site_type,country,region_state"
PAGE = 1000

# Bookkeeping columns with nothing to say about the dive, and the ones printed elsewhere in the record.
INTERNAL = {
    "site_id", "slug", "name", "region_id", "site_alt_id", "thumbnail_url", "cover_photo",
    "created_at", "qr_code_url", "qr_code_generated_at", "qr_code_target_url", "country_code",
    "contributor_name", "latitude", "longitude", "street_address", "city", "county",
    "zip_code", "region_state", "country", "island", "site_type", "site_subtype",
    "site_material", "description",
}
# Feet columns, each shadowed by a *_meters twin; the metre one is printed instead.
IMPERIAL = {"max_depth": "max_depth_meters", "avg_depth": "avg_depth_meters", "visibility": "visibility_meters"}
# Free-text topics: a contributor-curated notes field plus its *_tips list, merged and deduplicated
# (the notes field usually repeats the first tip verbatim).
TOPICS = [
    ("points of interest", "points_of_interest", "points_of_interest_tips"),
    ("notable life", "notable_life", None),
    ("safety", "safety_notes", "safety_tips"),
    ("recent conditions", "recent_conditions", "recent_conditions_tips"),
    ("access", "accessibility_notes", "accessibility_tips"),
    ("facilities", "facilities_notes", "facilities_tips"),
    ("adaptive divers", "adaptive_divers", "adaptive_divers_tips"),
]
RECENT = "recent_conditions_tips"


def _empty(v):
    return v in (None, "", [], {})


def _tips(r, field):
    rows = r.get(field) or []
    if any(isinstance(t, dict) and t and "tip" not in t for t in rows):
        raise Failed(f"Divers Atlas: {field} entries no longer carry a 'tip' field; the schema moved, see --raw")
    return [t for t in rows if isinstance(t, dict) and t.get("approved", True)]


class DiversAtlas:
    """Divers Atlas: about 8,000 contributor records worldwide, each with a pin, a site type and
    whatever fields contributors have filled in, with dated tips on recent conditions."""
    key = "diversatlas"
    name = "Divers Atlas"
    home = "https://diversatlas.org"
    pins = True

    def _query(self, params, what):
        api_key = site_info.cfg(self.key, "api_key", None)
        if not api_key or str(api_key).startswith("<"):
            raise Failed("Divers Atlas: site_info.diversatlas.api_key is not set in tool-config.jsonc")
        url = f"{DATABASE_URL}/rest/v1/dive_sites?{urllib.parse.urlencode(params)}"
        try:
            return site_info.http_json(url, f"Divers Atlas {what}",
                                       {"apikey": api_key, "Authorization": f"Bearer {api_key}"})
        except Failed as e:
            if "HTTP 401" in str(e):
                raise Failed("Divers Atlas: the API key in site_info.diversatlas.api_key is no longer valid (HTTP 401)")
            raise

    def catalogue(self, refresh=False):
        def fetch():
            rows, offset = [], 0
            while True:
                page = self._query([("select", LIST_COLUMNS), ("order", "site_id"),
                                    ("limit", str(PAGE)), ("offset", str(offset))], "catalogue")
                rows += page
                if len(page) < PAGE:
                    break
                offset += PAGE
            if not rows:
                raise Failed("Divers Atlas catalogue: no sites came back; the schema may have moved")
            return [{"id": r["slug"], "name": r.get("name") or r["slug"],
                     "lat": None if r.get("latitude") is None else float(r["latitude"]),
                     "lon": None if r.get("longitude") is None else float(r["longitude"]),
                     "where": " · ".join(x for x in (r.get("site_type"), ", ".join(
                         y for y in (r.get("region_state"), r.get("country")) if y)) if x)}
                    for r in rows if r.get("slug") and "(Pending Review)" not in (r.get("name") or "")]
        return site_info.cached(self.key, "catalogue", site_info.hours(self.key, "catalogue"), fetch, refresh)

    def _row(self, rid, max_hours, refresh):
        def fetch():
            rows = self._query([("select", "*"), ("slug", f"eq.{rid}")], f"record {rid}")
            if not rows:
                raise Refused(f"Divers Atlas holds no site '{rid}'; find it with near or search")
            return rows[0]
        return site_info.cached(self.key, rid, max_hours, fetch, refresh)

    def record(self, rid, refresh=False):
        r, fetched = self._row(rid, site_info.hours(self.key, "record"), refresh)
        facts = []
        kind = " / ".join(x for x in (r.get("site_type"), r.get("site_subtype"), r.get("site_material")) if x)
        if kind:
            facts.append(("type", kind))
        addr = ", ".join(str(r[k]) for k in ("street_address", "city", "county", "region_state", "zip_code", "country")
                         if not _empty(r.get(k)))
        if addr:
            facts.append(("address", addr))

        sections = []
        if not _empty(r.get("description")):
            sections.append(("description", r["description"].strip().splitlines()))
        shown = set(INTERNAL) | set(IMPERIAL)
        for label, notes, tips in TOPICS:
            shown.update(x for x in (notes, tips) if x)
            seen, lines = set(), []
            pairs = [(r.get(notes), None)] + [(t.get("tip"), t.get("date_added")) for t in (_tips(r, tips) if tips else [])]
            for text, date in pairs:
                text = (text or "").strip()
                if text and text.lower() not in seen:
                    seen.add(text.lower())
                    lines.append(f"- {site_info.metric(text)}  ({str(date)[:10]})" if date else f"- {site_info.metric(text)}")
            if lines:
                sections.append((label, lines))

        rest = []
        for k, v in r.items():
            if k in shown:
                continue
            if _empty(v):
                twin = next((ft for ft, m in IMPERIAL.items() if m == k), None)
                if twin is None or _empty(r.get(twin)):
                    continue
                v, k = site_info.metric(f"{r[twin]} ft"), twin
            elif k.endswith("_meters"):
                v = f"{float(v):.1f} m"
            elif isinstance(v, (dict, list)):
                v = json.dumps(v, ensure_ascii=False)
            rest.append(f"{k}: {v}")
        if rest:
            sections.append(("details", rest))

        lat, lon = r.get("latitude"), r.get("longitude")
        return {"id": rid, "name": r.get("name") or rid, "url": f"{self.home}/site/{rid}",
                "lat": None if lat is None else float(lat), "lon": None if lon is None else float(lon),
                "facts": facts, "sections": sections, "raw": r}, fetched

    def recent(self, rid, tz, refresh=False):
        r, fetched = self._row(rid, site_info.hours(self.key, "recent"), refresh)
        out = []
        for t in _tips(r, RECENT):
            text = (t.get("tip") or "").strip()
            if not text:
                continue
            out.append(Report(r.get("name") or rid, _local_date(t.get("date_added"), tz), text=site_info.metric(text)))
        return out, fetched


def _local_date(s, tz):
    """A tip's date_added, an ISO date or timestamp, as a date in the site's zone."""
    if not s:
        return None
    try:
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d.astimezone(tz).date() if d.tzinfo else d.date()
