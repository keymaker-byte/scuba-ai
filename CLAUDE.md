# Scuba Diving

This workspace is for scuba diving planning. Regions, sites, plans and the map are each created through a skill that holds the canonical template and workflow: invoke it rather than freehanding.

## Regions

A region is one bounded body of water under one set of conventions, kept under `regions/<slug>/` as three steering files plus a `sites/` folder. Created by the `create-dive-region` skill.

- **`<slug>.md`.** Geography, typical conditions, sites currently covered, dive shops and emergency.
- **`<slug>-site-conventions.md`.** What is specific to the region for every site written in it: its datum, current type, research sources, region-only tools, and the reaches that behave differently.
- **`<slug>-planning-conventions.md`.** The conditions every dive there is checked against, in the region's order, with the region-only tool for each and the local rules.
- **Bookkeeping.** A row in the README's "Regions currently covered" table and an entry in `map/data.js`'s `regions` object, keyed by the folder slug. Keep both current when a region is added or its display name or file path changes.

Important! Always read all three steering files whenever working on or referencing a region.

## Sites

A site is a guidebook style `<slug>.md` in its region's `sites/` folder (coordinates, depth range, currents, entry, hazards, wind exposure, temperatures, marine life), with a `<slug>.json` beside it: name, coordinate, time zone, seabed depth, and the tool extracts `current`, `wind` and `viz`. Created or substantially rewritten by the `create-dive-site` skill.

- **Bookkeeping.** A row in the region file's "Sites currently covered" table and an entry in `map/data.js`'s `sites` array. Keep both, and the JSON's `name`, current when the site's coordinates, name, type, parking or entry point change.
- **Re-extract.** `current` and `wind` when the coordinates, entry point or type change; `viz` when the coordinates change.

Important! Always read the region's three steering files and the site's `<slug>.md` whenever working on or referencing a site.

## Map

`map.html` and `map/` plot every site, colored by shore or boat access, with parking and entry pins for shore sites. Its index is `map/data.js`: a `regions` object keyed by folder slug, holding each region's display name and steering-file link, and a `sites` array whose `region` field is only a lookup key into it. The map derives nothing from a slug. The skills keep their part of `map/data.js` current; never edit it by hand.

The data layers (`map/currents/`, `map/depth/`, `map/tides/`) are written by `map_export.py` over `map/coverage.json`, gitignored, and published as a GitHub release that the Pages deploy unzips on the next push to `main`.

## Planning a dive

A plan is an entry-to-exit profile for a known site and date, checked against current, tide and wind at both ends of the dive, presented in chat as a table and a summary. Created by the `create-dive-plan` skill.

## Tools

- @tool-config.jsonc
- @tools/tide.md
- @tools/current.md
- @tools/map_export.md
- @tools/depth.md
- @tools/shore_exposure.md
- @tools/forecast.md
- @tools/satellite_viz.md
- @tools/logbook.md
- @tools/site_info.md

- **Config.** `tool-config.jsonc` holds personal data and is gitignored. If it is missing at session start, stop and ask the user to copy `tool-config_template.jsonc` to it and fill it in. It is JSON with `//` comments; each tool reads its own subsection, and every service's contact address comes from the top-level `user_agent_email`. A new parameter goes in both files, with its comment and default.
- **Shape.** Each tool is `tools/<name>.md` paired with `tools/<name>.py`. A tool doc is self-contained: it references no other tool doc, skill or region, and works in every region. Which tool to run when is the skills' job.
- **Region specifics.** A region's conventions files name only what is specific to it: datum, current type, region-only tools, research sources, and any rule about how a tool reads there.
- **A failure is a stop.** If a tool errors, an API is unreachable or a service is down, stop and tell the user what failed and what it was meant to provide, then wait. Never substitute a cached value, an estimate, another station or another bin, and never present a plan or site file as complete when a source failed. A plan built on partial data looks exactly like one built on complete data, and a skipped check surfaces only with a diver in the water.
- **Research web pages are the exception,** and follow Web access below.

## Web access

Every web page a task reads is reached by these steps, each tried only when the one before fails (an error, refusal, timeout, block or captcha, login or cookie wall, empty or script-only page, or a page cut short):

1. **WebFetch.** The WebFetch tool, or the `web-fetch` agent where there is none.
2. **curl.** `curl --compressed -L` with a current desktop browser's User-Agent, the text read out of the HTML.
3. **An archived copy.** `https://archive.org/wayback/available?url=<page>` for the newest snapshot, read with `curl --compressed`, kept only when it holds the whole page.
4. **A real browser.** Chrome through Claude in Chrome, then Safari, then Firefox, driven through computer use where no extension reaches, its rendered text read.

- **Same page.** Every step reads the same page, never a stand-in.
- **An unreachable page never stops the work.** A page failing all four is recorded with what each step gave, and the work goes on without it, without asking. Nothing from it goes into a file or plan.
- **Called out at the end.** The closing report lists every unreachable page: its URL, what each step gave, and what it would have fed.
- **Note the step.** A research ledger notes which step read each page.

## Conventions

- **Metric.** Bar, metres, litres, celsius, in the arithmetic and the results, with no imperial conversions unless asked.
- **Unit spacing.** `6 m`, `28 °C`; no space for bearings and percentages, `230°`, `9.1%`. A range takes the unit once, `4 to 30 m`, both when they differ, `630 m to 2.2 km`.
- **Site local time.** Every time in a plan, site file or log is in the site's own zone, never UTC, and every tool with `--tz` runs with the site JSON's `tz`. A source read in the wrong zone shifts slack by hours, which shows, or by exactly one hour across DST, which looks plausible.
- **Depth on a fixed datum.** Where water has a tide, an un-normalized depth is comparable to nothing. Every kept depth is normalized to the region's datum, named in its site conventions, and never mixed with another. A region with no tide uses a plain observed depth.
- **Datum names.** `MLLW`, `CHS` (Chart Datum), `LAKE` (a lake's surface), `NONE` (plain observed depth) and `MSL` (GEBCO's grid far offshore, never a site's datum), from `tools/lib/datums.py`. Every site JSON carries it as `seabed_datum` beside `seabed_m`. Depth below the surface is the datum depth plus the tide height; on `LAKE` and `NONE` the height is 0.
- **NDL only.** Plan inside the no-decompression limit for the depth and gas on the day; never plan a decompression dive.
- **EAN32 by default,** unless the user names another mix.

## Writing style: clean like a book

- **State facts positively.** Write what a thing is or does ("leaves the entry flat"), not what it isn't ("does not count against the entry"), and drop "instead of Y" or "rather than Y". Keep a contrast only when it corrects something a reader would plausibly assume.
- **Bold only as a bullet's lead topic or a table's left column.**
- **One line per paragraph or bullet** in the markdown source, however long; no hard breaks.
- **No dash as a connector.** Use commas, periods, parentheses, or "to" for a range. Hyphens in names and compound words are fine.
- **State a fact flatly.** No confidence flags, source attributions (a book, the forums, our log), or logged dive stats standing in for a fact (dive counts, runtimes, dive numbers, bookmarks). A number you're unsure of is stated conservatively.
- **Leave out what isn't known.** Never write "unknown", "not established", "not confirmed" or the like. State what is known, conservatively ("usually slight, at times strong enough to stop a diver"), and drop the rest. Gaps are reported in chat.
- **A public dive guidebook.** Factual, readable and useful to any diver preparing for the region or site, not our own notes.
- **A site file stands alone.** Never name another site as a comparison; describe the behaviour itself.
