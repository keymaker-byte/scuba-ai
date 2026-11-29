# Site info (what community sources say about a dive site)

<https://diversatlas.org>, <https://pnwdiving.com>

What divers have written about a site, from every community source the tool reads, through one set of commands. It answers on two sides. The historical side is what a source knows of the site, its pin, entry, parking, landmarks, life and hazards, read when the site file is written. The recent side is what divers have reported there lately, its visibility and conditions, read when a dive is planned. Every source keeps its data on this machine, downloaded the first time it is asked for and again once its copy is older than the source's freshness.

- **Use it for.** Writing a site: `record --file`, which finds the site's record in every source and prints each in full. Planning a dive: `recent --file`, which finds them the same way and prints their latest reports, with `feed` for what neighbouring sites have been reporting. `near` and `search` find records by hand where the matching cannot settle one.
- **The site JSON is read, never written.** `near --file`, `record --file` and `recent --file` read its dive area coordinate and `tz`; nothing the tool finds is kept in it, so a site's records are found afresh on every run.
- **Behaviour, never numbers.** A record's depths sit at an unrecorded tide, often in round feet, and its times carry no station. Re-derive depth against bathymetry and current timing against a current prediction; take the record's entry, landmarks, parking, hazards and life as described behaviour, checked against the other sources. A pin is a cross-check on the workspace's own coordinate, never a replacement for it.
- **Recent reports are the one thing prediction can't give you.** Weight them by recency: a report older than about a week through a bloom is stale, and the tool marks it so. Prefer a report from the same tide phase. A visibility report sets expectations and gear (torch, reel); the go / no go call comes from the current, the wind and the waves.
- **Metric.** Every length in feet in what a source wrote is printed in metres, the words around it kept: "a hazy 10-15 feet" reads "a hazy 3 to 4.6 m".
- **Times.** `recent --file` reads the site's `tz` from its JSON, and `recent` on named records and `feed` take `--tz`: every report is dated in that zone.
- **A failed download stops the run.** A refusal, an unreachable service, or a page or answer whose layout has moved ends the run with what failed and the URL asked for, and keeps no partial file. A source's older copy is never read in place of a failed download. A missing record or a reference in the wrong form stops the run naming how to find the right one.

## How the site's records are found

`record --file` and `recent --file` read the site from its JSON alone: its `name` and its dive area. They find its record in each source, `recent` in each source with a recent side, and print which record they took and how before reading it. A name in parentheses is a second name the site is known by, and both are tried: `<name> (<other name>)` finds a record under either. Names are compared on their distinctive words: a guide number leading the name ("27.", "J.") and words such as reef, beach, park, state and county are dropped, and numbers are kept, so a site numbered 3 never reads as its neighbour numbered 2.

- **By pin, where the catalogue carries pins.** The record named like the site whose pin lies within `match_m` (300 m) of the dive area; where no name fits, the nearest pin alone, when it lies within `match_unnamed_m` (100 m) and the next twice as far. Two records named like the site within reach stop the run, naming both.
- **By name, where it carries none.** Every site whose name holds the site's words, or whose words the site's name holds, up to `match_candidates` (8), each placed by the pin on its own page: the one nearest the dive area, within `radius_km` (2 km) for an exact name and `match_m` for a partial one, with the next twice as far. Two at about the same distance stop the run, naming both; a name more general than that reads as no record.
- **No record.** A source whose catalogue holds no record of the site says so with the reason, and the run goes on with the next source.
- **Named by hand.** A record given as `SOURCE:ID` beside `--file` replaces the one found in that source: for a site the matching refuses, or a match the header shows to be another site.

## Finding a site's records by hand

For a site the matching cannot settle, a match the header shows to be another site, or a source that finds no record where one may sit under another name: the records around the site, to read and name by hand.

- **By pin first.** `near --file` reads the site JSON's dive area coordinate and lists every record within `radius_km` in each source whose catalogue carries pins, nearest first, with each pin's distance. It also turns up neighbouring records worth reading.
- **By name for the rest.** `search` matches every term against each record's name and ID, in every source. A source whose catalogue carries no pins, PNW Diving's, is found this way alone, and a contributor's pin at the town or the parking lot can sit out of `near`'s reach. Search every name variant: a contributor misspells a site, names it differently from us, or reuses a name from elsewhere in the world.
- **Confirm before using.** Read each candidate with `record <source>:<id> --file`, which prints its pin's distance from the dive area, and take it only where its description is this site: two records 100 m apart can be two different dives, a jetty and the pilings beside it.

## Sources

A record is named `<source>:<id>` in every command, the ID being the source's own: a slug at both sources here.

### Divers Atlas

A nonprofit, user-contributed database of dive sites worldwide, about 8,000 records: a pin, a site type, a description and whatever fields contributors have filled in. Historical and recent.

- **The catalogue.** Every record's ID (its slug), name, pin, type and place, read 1,000 rows a request from the database the site's own pages read.
- **A record.** The pin, the address and description, then each free-text topic (points of interest, notable life, safety, recent conditions, access, facilities) with its contributor tips merged in and dated, then every remaining non-empty field under "details": access status, fees and passes, ownership, and depth and visibility in metres. Internal IDs and the feet duplicates of the metre fields are dropped. A well-documented record carries depth, visibility, parking, an entry heading and points of interest with their depths; a thin one carries only the pin.
- **Recent.** The record's dated tips on recent conditions.
- **Configuration.** `site_info.diversatlas.api_key` in `tool-config.jsonc`. It is required, with no default, and the source stops without it. A `401` means the key is no longer valid; stop and report it.
- **Undocumented, and can change.** The table and column names are the site's internal schema. A query that starts failing, or a catalogue that comes back empty, means the schema moved; stop and report it.
- **The data.** `tools/db/site_info/diversatlas/`: `catalogue.json`, and one file per record read. The code is `tools/lib/diversatlas.py`.

### PNW Diving

A regional community dive site of about 240 sites: a page per site with its pin, its facing, a guidebook write-up and its latest diver report, and on the home page a table of every site's latest visibility report over the last week or so. Historical and recent.

- **What we may take, and what we may not.** The operator draws the line in robots.txt, and we hold to it. The sitemap, the home page and each site's own page, `pnwdiving.com/<slug>`, are allowed and sitemapped, and are read as the server sends them, with the data it renders into the page. The full report bodies under `/*/reports` are disallowed, alongside `Google-Extended: Disallow: /`, and are never read; nor is the reports API the page's visibility map calls from the browser, which would mean driving a headless browser or calling that API, circumvention either way.
- **The catalogue.** Every dive site's slug, from the sitemap: a site is a slug with a `/visibility` page beside it. It carries no pins, so a site is found with `search`.
- **A record.** The site page's pin, place, facing, driving destination, the resources it links (a parking pass), its nearby sites, and its write-up, split at its own headings and dated by its publication.
- **Recent.** The site page's latest report, its visibility, the date it was dived and what the diver wrote, with the home page table's reports from the site's nearby sites. The table dates a report by its age ("today", "3 days"), reckoned from when the page was fetched.
- **Feed.** `feed` prints the home page table, every site's latest report, freshest first: the water around a site with no recent report of its own.
- **The data.** `tools/db/site_info/pnwdiving/`: `catalogue.json`, one file per site page read, its own site document, and `feed.json`, the home page table. The code is `tools/lib/pnwdiving.py`.

## The cache

Each source keeps one JSON file per thing it downloads under `tools/db/site_info/<source>/`, with the moment it was fetched inside it, and every answer prints how old its copy is. A copy is read while it is younger than its kind's freshness and downloaded again after: `catalogue_hours` (24) for a source's list of sites, `record_hours` (24) for a record read at site creation, `recent_hours` (3) for the reports read at planning. A source's own subsection overrides any of them for that source alone, `site_info.pnwdiving.recent_hours`, say. `--refresh` downloads again whatever the command reads. Deleting a source's folder fetches everything afresh on the next run.

## Adding a source

A source is a class in `tools/lib/<name>.py`, joined to `_classes()` in `tools/lib/site_info.py`, whose interface is written out at the top of that file: its key, name and home page, whether its catalogue carries pins, its catalogue, a record by ID, and, where it keeps reports, `recent` on one record and `feed` over all of them. Every download goes through `site_info.cached` and `site_info.http`, so it is kept and fails the same way as every other source's. It also takes a section above, and any setting of its own a subsection of `site_info` in both `tool-config.jsonc` and `tool-config_template.jsonc`.

## Configuration

The `site_info` section of `tool-config.jsonc`, each key falling back to the default shown: `catalogue_hours` (24), `record_hours` (24), `recent_hours` (3), `radius_km` (2), the reach of `near`, `recent_days` (14), the days of reports `recent` and `feed` show, and `stale_days` (7), past which a report is marked stale, `match_m` (300), `match_unnamed_m` (100) and `match_candidates` (8), how `recent --file` finds a site's records; and one subsection per source for its own settings, `diversatlas.api_key` among them.

## `tools/site_info.py`

Standard library only.

```sh
# historical: writing a site file
python3 tools/site_info.py record --file <path/to/slug.json>                     # the site's record in every source, in full
python3 tools/site_info.py record --file <path/to/slug.json> <source>:<id>      # one source's record named by hand
python3 tools/site_info.py near --file <path/to/slug.json>                       # by hand: records with a pin near the dive area
python3 tools/site_info.py near <lat> <lon> --radius 2                           # the same at any coordinate
python3 tools/site_info.py search <word> [<word> ...]                            # by name, in every source
python3 tools/site_info.py record <source>:<id> --file <path/to/slug.json>      # one record named, its pin's distance from the dive area
python3 tools/site_info.py record --file <path/to/slug.json> --raw               # the records as the sources gave them

# recent: planning a dive
python3 tools/site_info.py recent --file <path/to/slug.json>                     # the site's records found, their reports, last 14 days
python3 tools/site_info.py recent --file <path/to/slug.json> --days 30
python3 tools/site_info.py recent --file <path/to/slug.json> <source>:<id>      # one source's record named by hand
python3 tools/site_info.py recent <source>:<id> --tz <IANA_ZONE>                 # named records alone
python3 tools/site_info.py feed --tz <IANA_ZONE>                                 # every site's latest report, freshest first
python3 tools/site_info.py feed --tz <IANA_ZONE> --match <text>                  # some sites
```

Every command takes `--source <key>` to read one source alone and `--refresh` to download again what it reads. `recent` finds or takes the site's record in each source with a recent side, one a source, and prints its reports within `--days`, newest first, each dated and marked stale past `stale_days`; where none falls within the days, the latest with its date; then the reports from the record's nearby sites. A source with a historical side alone stops the run when named.
