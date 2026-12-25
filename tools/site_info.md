# Site info (what community sources say about a dive site)

<https://diversatlas.org>, <https://pnwdiving.com>

What divers have written about a site, from every community source the tool reads. The historical side is what a source knows of the site: its pin, entry, parking, landmarks, life and hazards (`record`). The recent side is what divers have reported there lately: visibility and conditions (`recent`, `feed`). Every source keeps its data locally, refreshed once its copy is older than its freshness.

- **The site JSON is read, never written.** `--file` reads its `name`, dive area coordinate and `tz`; records are found afresh on every run.
- **Behaviour, never numbers.** A record's depths sit at an unrecorded tide, often in round feet, and its times carry no station. Take its entry, landmarks, parking, hazards and life as described behaviour, checked against the other sources. A pin is a cross-check on a coordinate, never a replacement.
- **Recent reports.** The one thing prediction can't give. Weight them by recency (past `stale_days` a report is marked stale) and prefer one from the same tide phase. A visibility report sets expectations and gear (torch, reel), never the go / no go call.
- **Metric.** Every length in feet prints in metres, the words around it kept: "a hazy 10-15 feet" reads "a hazy 3 to 4.6 m".
- **Times.** Every report is dated in the site's `tz`, or `--tz` for named records and `feed`.
- **A failed download stops the run,** as does a page whose layout has moved, naming what failed and the URL, with no partial file kept and no older copy read in its place. A missing record or a malformed reference stops the run naming how to find the right one.

## How a site's records are found

`record --file` and `recent --file` find the site's record in each source and print which they took and how. A name in parentheses is a second name, and both are tried: `<name> (<other name>)`. Names compare on their distinctive words: a leading guide number ("27.", "J.") and words such as reef, beach, park, state and county are dropped, and numbers are kept, so site 3 never reads as site 2.

- **By pin, where the catalogue has pins.** The record named like the site within `match_m` (300 m) of the dive area; with no name fitting, the nearest pin alone, when within `match_unnamed_m` (100 m) and the next twice as far. Two named like the site within reach stop the run, naming both.
- **By name, where it has none.** Up to `match_candidates` (8) sites whose names hold the site's words or are held by them, each placed by its own page's pin: the nearest, within `radius_km` (2 km) for an exact name and `match_m` for a partial one, with the next twice as far. Two at about the same distance stop the run; a name more general than that reads as no record.
- **No record.** Said with the reason, and the run goes on with the next source.
- **Named by hand.** `SOURCE:ID` beside `--file` replaces the record found in that source.

## Finding records by hand

For a site the matching cannot settle, a wrong match, or a record under another name.

- **`near --file`** lists every pinned record within `radius_km`, nearest first, with distances, neighbours included.
- **`search`** matches every term against each record's name and ID in every source; the only way into a catalogue without pins. Search every name variant: contributors misspell names, name sites differently, or reuse a name from elsewhere.
- **Confirm before using.** Read each candidate with `record <source>:<id> --file`, which prints its pin's distance, and take it only where its description is this site: two records 100 m apart can be two different dives.

## Sources

A record is named `<source>:<id>`, the source's own slug.

### Divers Atlas

A nonprofit, user-contributed database of about 8,000 dive sites worldwide. Historical and recent.

- **The catalogue.** Every record's slug, name, pin, type and place, 1,000 rows a request from the database the site's own pages read.
- **A record.** Pin, address and description, each free-text topic (points of interest, notable life, safety, recent conditions, access, facilities) with dated contributor tips merged in, then every other non-empty field under "details" (access, fees, ownership, depth and visibility in metres). Internal IDs and feet duplicates are dropped.
- **Recent.** The record's dated tips on recent conditions.
- **Key.** `site_info.diversatlas.api_key` in `tool-config.jsonc`, required. A `401` means the key is no longer valid: stop and report it.
- **Undocumented schema.** A failing query or empty catalogue means the schema moved: stop and report it.
- **The data.** `tools/db/site_info/diversatlas/`: `catalogue.json` and one file per record. Code: `tools/lib/diversatlas.py`.

### PNW Diving

A regional community site of about 240 dive sites: a page per site with its pin, facing, a guidebook write-up and its newest reports, and a home page table of every site's latest visibility report. Historical and recent.

- **Pages as served.** The sitemap, the home page and each site's `pnwdiving.com/<slug>/visibility`, all allowed by robots.txt, are read as the server writes them. That page holds the write-up and the site's newest reports, four at most. The older ones load in a browser alone, from the operator's own database, which is never read.
- **The catalogue.** Every slug with a `/visibility` page beside it, from the sitemap. No pins: found with `search`.
- **A record.** The page's pin, place, facing, driving destination, linked resources (a parking pass), nearby sites, and write-up split at its headings and dated.
- **Recent.** Every report kept for the site: visibility, dive date and the diver's words, then where the diver filled them in the maximum depth, bottom time, temperatures, splash time, observed slack, the current station planned on and a note on the current. A time marked "about" is the diver's estimate, or carries no word on its accuracy. A depth logged in metres is left out, since the page doesn't say which unit it is stored in. With them come the home page table's reports from its nearby sites, dated by their age reckoned from the fetch.
- **Feed.** `feed` prints the home page table, freshest first: the water around a site with no report of its own.
- **Kept reports.** Each download adds the page's reports to `reports/<slug>.json`, an edited report taking its new words, so a site's history builds from the first run. Reports that come and go between two runs are missed. `recent --days 3650` prints everything kept. No diver's name, photo or comment is saved.
- **The data.** `tools/db/site_info/pnwdiving/`: `catalogue.json`, one file per site page, `feed.json`, and `reports/`. Code: `tools/lib/pnwdiving.py`.

## The cache

One JSON file per download under `tools/db/site_info/<source>/`, with its fetch time, and every answer prints its age. A copy is reread after `catalogue_hours` (24) for a catalogue, `record_hours` (24) for a record, `recent_hours` (3) for reports; a source's own subsection overrides any of them (`site_info.pnwdiving.recent_hours`). `--refresh` downloads again; deleting a source's folder refetches everything except PNW Diving's kept reports, which no download brings back: keep its `reports/` folder.

## Configuration

The `site_info` section of `tool-config.jsonc`: the cache hours above, `radius_km` (2), `recent_days` (14), `stale_days` (7), `match_m` (300), `match_unnamed_m` (100) and `match_candidates` (8), and one subsection per source.

## Adding a source

A class in `tools/lib/<name>.py`, joined to `_classes()` in `tools/lib/site_info.py`, implementing the interface at the top of that file: key, name and home page, whether its catalogue has pins, the catalogue, a record by ID, and where it keeps reports, `recent` and `feed`. Every download goes through `site_info.cached` and `site_info.http`. It takes a section above, and its settings a subsection of `site_info` in `tool-config.jsonc` and `tool-config_template.jsonc`.

## `tools/site_info.py`

Standard library only.

```sh
# historical
python3 tools/site_info.py record --file <path/to/slug.json>                     # the site's record in every source, in full
python3 tools/site_info.py record --file <path/to/slug.json> <source>:<id>      # one source's record named by hand
python3 tools/site_info.py record --file <path/to/slug.json> --raw               # the records as the sources gave them
python3 tools/site_info.py near --file <path/to/slug.json>                       # pinned records near the dive area
python3 tools/site_info.py near <lat> <lon> --radius 2                           # the same at any coordinate
python3 tools/site_info.py search <word> [<word> ...]                            # by name, in every source
python3 tools/site_info.py record <source>:<id> --file <path/to/slug.json>      # one record, its pin's distance from the dive area

# recent
python3 tools/site_info.py recent --file <path/to/slug.json> [--days 30]         # the site's reports, last 14 days by default
python3 tools/site_info.py recent --file <path/to/slug.json> <source>:<id>      # one source's record named by hand
python3 tools/site_info.py recent <source>:<id> --tz <IANA_ZONE>                 # named records alone
python3 tools/site_info.py feed --tz <IANA_ZONE> [--match <text>]                # every site's latest report, freshest first
```

Every command takes `--source <key>` and `--refresh`. `recent` prints each source's reports within `--days`, newest first, dated and marked stale past `stale_days`; with none in range, the latest with its date; then the reports from the record's nearby sites. Naming a source with no recent side stops the run.
