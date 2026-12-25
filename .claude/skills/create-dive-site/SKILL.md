---
name: create-dive-site
description: This skill should be used when the user asks to create a new dive site file, write up a dive site, add a site to a region, document a new site, or substantially rewrite an existing site file in this scuba diving workspace. Covers opening a git worktree for the work, gathering the required inputs, loading that region's own conventions, verifying the coordinate against bathymetry, writing the site JSON, running research passes, working out the depth, current, wind and visibility sections by the region's site conventions, the bookkeeping a new site needs, a final independent audit of the site file's prose by a fresh agent, and committing and merging the work into main.
---

# Create a dive site

Write `regions/<region>/sites/<slug>.md` from the template below, its `<slug>.json`, and the bookkeeping, then have a fresh agent audit the prose. Most of the work is pinning numbers down against live sources; the writing comes last. This skill holds how the workspace-wide tools are used in every region; the region's site conventions add only what is specific to it.

## Ground rules

- **A failed tool stops the site.** Report what failed and what it was meant to provide, and wait. A research web page that fails every Web access step goes in the ledger and the summary's Unreached pages, and the run goes on.
- **Behaviour, never numbers, from community sources.** Their depths sit at an unrecorded tide, and their slack times carry no station.
- **Reasoning in chat, facts in the file.** Station checks, confidence and source conflicts go in chat; the file carries only the best figure.

## 0. Open a worktree

All work happens in a worktree on its own branch off `main`, with every command run from the main checkout's root.

- **Main is clean.** Uncommitted changes in the main checkout to any of the four files below stop the run; ask the user to commit or discard them.
- **Create it and link the ignored files.** Named by region and slug; a leftover branch or folder of that name is reported, never reused or deleted. The tools need the gitignored files (`tool-config.jsonc`, `tools/db/`), linked in one command:

  ```sh
  W=.claude/worktrees/<region>-<slug>; git worktree add "$W" -b site/<region>/<slug> main
  git ls-files --others --ignored --exclude-standard --directory | grep -v '^\.claude/worktrees/' |
    while read -r p; do p=${p%/}; mkdir -p "$W/$(dirname "$p")"; ln -s "$PWD/$p" "$W/$p"; done
  ```

- **Four files, no others.** Only `regions/<region>/sites/<slug>.md`, `regions/<region>/sites/<slug>.json`, `map/data.js` and `regions/<region>/<region>.md`, inside the worktree. Anything else that seems to need changing is reported in chat. Scratch files go outside the repository.

## 1. Inputs

Ask and wait if any is missing; never guess.

- **Dive area coordinate.** A decimal-degree pair for the point actually dived, or a source that pins it (a guidebook page, a described forum post, a named chart feature).
- **Shore or boat.** A shore site also needs parking and entry coordinates, or a clear source for them.
- **Region.** Inferred only when the coordinate or the user's wording makes it unambiguous.

## 2. Load the region

Read `<region>-site-conventions.md` (datum, current type, research sources, region-only tools, local rules) and `<region>.md` (hydrography, subareas) in full.

## 3. Verify the coordinate, write the JSON

- **Depth.** `depth.py at <lat> <lon> --datum <K>` on the region's datum. Too deep or off the divable slope: walk it toward shore and recheck until it matches what sources describe as dived; `transect` walks the line from entry to dive area.
- **Site JSON.** Write `<slug>.json` once the coordinate holds. `name` is the site file's title word for word, with any other name in parentheses, `<name> (<other name>)`; `tz` is the IANA zone; `seabed_m` and `seabed_datum` are the depth and datum name `depth.md` printed. `depth.py at --file` checks both.

  ```json
  {
    "name": "<site name, as the site file's title>",
    "lat": <lat>,
    "lon": <lon>,
    "tz": "<IANA zone>",
    "seabed_m": <depth>,
    "seabed_datum": "<MLLW, CHS, LAKE or NONE>"
  }
  ```

## 4. Research

Three passes, each finished before the next.

### 4.1 Tools

`logbook.md`, `site_info.md`, then every tool the site conventions' Region Specific Research names. Done when each has answered or been reported as failed.

- **`logbook.md`.** The site's dives, by name and logged position; a dive matching only one of the two is checked, and confirmed with the user when unclear. Their depths, times, temperatures, visibility, current felt and notes feed every section.
- **`site_info.md`.** `record --file`: the site's record in every community source. Keep those whose description is this site, confirmed with the user when unclear. Where a source finds none or the wrong site, look by hand with `near --file` and `search` over every name variant, and name the right record beside `--file`. They give a second pin, entry, parking, landmarks, access, life and hazards. Then `recent --file --days 3650`: every diver report the tool holds for the site, for the current felt, observed slack, temperatures, visibility by season, life and hazards.

### 4.2 Region sources

Search every website under the site conventions' Web Sources for this site and read every hit in full. Guides the user supplies count here: re-derive their current and depth figures by the region's conventions, and check their access, parking, fees and closures against a recent report. Done when every source is searched and every hit read or recorded unreachable.

### 4.3 The open web

- **Search wide.** Many distinct queries, thorough mode, in parallel: every name variant (former names, the park, the point, the pier, the street); trip reports and forums; access (the managing agency, hours, fees, gates, closures, road work, towing); incidents (accidents, rescues, sheriff and coast guard reports); marine life (galleries, critter reports). Go on until new queries stop finding new pages.
- **Read deep.** Every relevant result in full; a snippet is a pointer.
- **Keep a ledger.** Every page, the Web access step that read it or that it was unreachable, and what it gave or why it was set aside. Show it in chat at the end.
- **Surface conflicts.** Two sources disagreeing on a fact go to the user before choosing; one that can't be settled is stated conservatively.
- **Check before adding.** Before adding a behaviour or hazard from a report, see whether the file already explains it.

## 5. Depth

Every depth on the region's datum, by these rules and any the site conventions' Depth section adds.

- **Seabed depth.** The JSON's `seabed_m`, stated in the Coordinates row.
- **Tide station.** On `MLLW` or `CHS`: a `tide.md` station on that datum in the same water, found with `stations --near --datum <K>`, name and position verified. A working input only, never in the file. `LAKE` and `NONE` take no station and no Tide typical range or Tidal swing bullet.
- **Tide typical range.** `tide.md`'s `range` at the station for the current year.
- **Depth range.** The log's maximum depths and the research. On a tidal datum each logged maximum is normalized with `tide.md`'s `normalize` at the moment the profile reached it; on `LAKE` and `NONE` it stands.

## 6. Current

By the current type the site conventions name, unless this site's water behaves differently, and any reach they describe.

- **Extract.** `current.md`'s `extract --site` on every site, at the default height. A refused coordinate stops the site.
- **Tidal.** The predictions give the Flood, Ebb and Diveable window bullets: slack, set, peak speeds, windows under the threshold. The log gives the set and strength felt. Where the header reports no station within reach, the prose gives the timing as a starting point to verify on the day.
- **Wind driven.** The Usual set and Drivers bullets come from the research and the log, as behaviour cross-checked between sources. A set no source pins down is written in general terms ("runs either way along the reef, varying with the day").
- **In words.** Where it pushes, in compass points, and how it feels (ripping, steady, gentle), with local behaviour such as an eddy, a set along a wall or a turn in the shallows.
- **Observation outranks the model.** A behaviour described from the water stays in the prose even where a tool disagrees; report the disagreement in chat.

## 7. Wind

`shore_exposure.md`'s `extract --site`, with `--entry` at the Entry point coordinates for a shore site or `--boat`. A dive area it reads as on land goes back to step 3; an entry on the beach is expected. A plan reads the sectors from the JSON, so the JSON is where a class is decided. Any region-specific reading is in the site conventions' Wind section.

- **Calm only.** A site research shows is dived only in calm whatever the direction (an exposed windward coast, a kite beach): extract again with `--calm-only`, the Bad bullet giving the reason.
- **Local knowledge.** Research can move a direction up a class, never down (funnelling along a narrows or valley lake, swell wrapping a point): extract again with every `--raise SECTOR=CLASS` in one call, the bullet giving the reason and source. An observed wind note in an existing file stays even where the class doesn't move.
- **The bullets follow the JSON.** Bad, Short fetch and Mixed name exactly `wind.sectors`, each with its fetch range from `wind.fetch`; Fine the rest.

## 8. Visibility

`satellite_viz.md`'s `extract --site` with `--water-type` and `--runoff`, chosen from this site's research.

- **Water type.** `clear-blue` (clear water over sand and reef), `green-coastal` (temperate coastal water) or `lake`.
- **Runoff.** `direct` where rain runs straight off dry land nearby (gullies, dry stream beds, streets); `river` where research places a river mouth, stream, storm outfall or plume at or near the site; `none` otherwise.
- **No satellite water.** A `skipped` or `too_narrow` status is reported in chat, and the site goes on.
- **A site's own reach.** Where the nearest open water lies just past the water type's reach, extract again with `--radius-km`, and report it.
- **The Visibility section** comes from the research and region file: the usual range in metres, its drivers, best and worst seasons. The extract's history is the open water a km or more out, never the site's range; a clearly hazier or clearer run of months is a season to check against the research.

## 9. Write the file

The figures from steps 5 to 8 and the research into the template, in its order, rows and formats.

- **Type** is exactly Shore or Boat. Shore is anything reachable from land, however long the swim; swim distance, restrictions and guided-only rules go in Getting there.
- **Skill level** is the diver's own call: no rating, though prose may note what a stretch asks of a diver.
- **Air fills and dive shops** go in the region file; Facilities names only what is physically at the site.
- **Every fact belongs,** from public data or repeated dives.

## 10. Bookkeeping

- **Region row.** Under "Sites currently covered" in `<region>.md`: the name linking to `sites/<slug>.md`, and one guidebook index sentence: where it is, terrain and structure, landmarks, notable life, anything unique. Hazards, current, slack and access stay in the site file.
- **Map entry.** One object in `map/data.js`'s `sites` array. `site` is the Coordinates row; `type` the Type row lowercased; `parking` and `entry` their rows, `null` for a boat site.

  ```json
  {
    "slug": "<site-slug>",
    "name": "<site name>",
    "region": "<region folder slug>",
    "type": "shore" or "boat",
    "file": "regions/<region>/sites/<slug>.md",
    "site": { "lat": <lat>, "lon": <lon> },
    "parking": { "lat": <lat>, "lon": <lon> } or null,
    "entry": { "lat": <lat>, "lon": <lon> } or null
  }
  ```

- **Site JSON matches the file.** `lat`, `lon` and `seabed_m` exactly as the Coordinates row, `seabed_datum` the region's, `wind.extract_point.entry` as the Entry point coordinates row (`null` for a boat site), and `wind.sectors` as the Wind bullets.
- **On a change.** A changed coordinate or seabed re-runs `current.md`'s extract; a changed coordinate `satellite_viz.md`'s; a changed coordinate, entry or type `shore_exposure.md`'s, with `--entry` or `--boat` when those changed. Recorded raises carry over.

## 11. Independent audit

Launch a fresh `general-purpose` agent with the site file, `CLAUDE.md` and this skill, read in full at audit time. It audits only the site file's prose: no tools, no fetching, no other file. Each finding gives file, line, rule broken, text as written and a proposed fix, checking:

- **Conventions.** `CLAUDE.md`'s writing style and conventions, line by line.
- **Structure.** Every template section in order, every required row and bullet present in its placeholder's format; Type exactly Shore or Boat; Facilities only what is at the site.
- **Gaps and sectors.** No gap phrasing; every Bad, Short fetch and Mixed sector named clockwise with its shorthand in parentheses and its fetch range.
- **Consistency.** A fact stated twice (depth, distance, bearing, current strength) reads the same everywhere.
- **Claims to check.** An anecdote stated as fact, or a fact that looks carried over from a neighbouring site.

Fix style, structure and consistency directly. Hold each flagged claim against the research: keep it if supported, restate it conservatively if partly, remove it if not. Report a table of findings in chat with what changed or why it stayed. The site is done when every finding is resolved.

## 12. Commit and merge

- **Commit.** In the worktree, stage the four files by path, confirm `git status` shows nothing else, and commit as `<region>: <site name>`, adding "rebuilt" for a rewrite.
- **Merge.** In the main checkout on `main`: `git merge --no-edit site/<region>/<slug>`. Never push.
- **Conflicts.** In the region table or `map/data.js`, where each side changed a different site, keep both in the file's order and check `map/data.js` still parses. Any other conflict stops the merge: show both sides and wait.
- **Clean up.** First check `git -C <worktree> status --short --ignored` lists only step 0's symlinks; anything else goes to the user. Then `git worktree remove --force .claude/worktrees/<region>-<slug>` and `git branch -d site/<region>/<slug>`. Other worktrees and `site/` branches belong to parallel runs: leave them untouched and unreported.

## 13. Summary

In chat after the merge, bold-led bullets of one or two lines:

- **Result.** The site, its coordinates, the merge commit, the files changed.
- **Key data points.** Seabed depth, depth range, distances.
- **Key sections.** Depth, Current and Wind.
- **Decisions made.** Each source conflict and how it was settled.
- **Gaps.** What could not be established.
- **Sources used.** Each source that contributed, and what.
- **Unreached pages.** Every page that failed every Web access step: URL, what each step gave, the section it would have fed. Dropped when every page was read.

## Template

Placeholder text says what each row or bullet holds. A required row with no figure takes the conservative figure the bathymetry or research supports; an optional row or bullet with nothing to say is dropped. A sector is spelled out with its shorthand in parentheses ("south through west (S-W)"). Depths are below the region's datum where it has one, otherwise observed.

```markdown
# Site Name

Two to five sentences: what the site is, where, its character, and its headline hazard.

| | |
|---|---|
| **Location** | Town, state, and the body of water |
| **Coordinates** | Decimal degrees of the dive area, with the seabed depth there in parentheses |
| **Parking coordinates** | Shore only: decimal degrees and a brief description |
| **Entry point coordinates** | Shore only: decimal degrees of where you step in, and a brief description |
| **Type** | Shore or Boat |
| **Depth range** | Shallowest to deepest dived |

## Getting there

* **Entry.** Where and how to get in the water.
* **Parking.** Where to leave the car, and cost.
* **Access.** Hours, distances, restrictions.
* **Facilities.** What is physically at the site.

## Navigation and landmarks

* **Topic.** Landmarks in order, each led by a bold topic.

## Site map

Optional, for a site with a mapped line or trail: a short description of how it runs and where the entry meets it, a diagram, and a table of features by distance along it with their datum depth.

## Depth

* **Tide typical range.** Tidal regions only: median and maximum daily range, and the year's span.
* **Tidal swing.** Tidal regions only: how much the tide swings the depth here.
* **Topic.** Further depth behaviour, each led by a bold topic: the bottom's profile, the working depth, how a feature reads at a low and a high, what the water level does to the entry.

Optional table of features by depth. The low and high columns are for tidal regions only, each headed with the tide height it reads at.

| Feature | Below <datum> | At a <height> m low | At a <height> m high |
|---|---|---|---|
| Feature name, and its distance or bearing where it helps | Depth below the datum | Depth below the surface at the low | Depth below the surface at the high |

## Current

Optional sentence on what dominates the current. Tidal and wind driven only.

* **Type.** Tidal, Wind driven, or None.
* **Flood.** Tidal: where it sets locally and how strongly it runs.
* **Ebb.** Tidal: the same, for the ebb.
* **Diveable window.** Tidal: which slack, how long it holds, and what narrows it.
* **Usual set.** Wind driven: where it sets and how strongly it runs.
* **Drivers.** Wind driven: the winds or seasons that strengthen or reverse the set.
* **Topic.** Further local behaviour, each led by a bold topic.

## Wind

Optional prose on the shoreline's shape where the facings in the site JSON's `wind` section don't carry it, from the tool output only.

* **Bad.** Each Bad sector, its fetch range ("over 8 to 19 km of open water"), and why it spoils the entry. Calm only: "all directions (N-NNW), calm only", with the reason.
* **Short fetch.** Each Short fetch sector, its fetch range, and why it spoils the entry.
* **Mixed.** Each Mixed sector, its fetch range, and the swell it runs past the entry.
* **Fine.** The Fine directions and what blocks them (a bluff, a headland, a breakwater).

## Visibility

* **Visibility typical range.** The usual range in metres, and what drops it at its worst.
* **Topic.** What drives it, and when it runs best and worst, across seasons.

## Temperature

* **At depth.** Range through the year, and exposure protection.
* **Surface layer.** Only where it differs sharply from depth.

## Marine life

* **Topic.** What is seen, grouped by zone or type.

## Hazards

* **Topic.** Each hazard led by a bold topic.
```
