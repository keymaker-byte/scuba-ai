---
name: create-dive-plan
description: This skill should be used when the user asks to plan a dive, create a dive plan, plan a dive at a site, or build an entry-to-exit profile. Covers identifying the site and date, loading the region's planning conventions, the current prediction for the entry and exit time, the forecast's wind, waves, surface current, weather and warnings, the tide check, ordering the route so the return never fights the current, applying the workspace conventions, and presenting the plan in chat as a table plus a summary.
---

# Create a dive plan

Plan one dive at a known site on a known date and present it in chat: tables of every figure the plan rests on, then a short summary. This is a verification and sequencing task as much as a writing one: a plan is only as good as its sources, and a failed source stops it.

## 1. Inputs

Ask and wait if either is missing; never guess.

- **Site.** An existing site file under `regions/<region>/sites/`.
- **Date,** and ideally a target entry time or window.

## 2. Load

Read the site file, its `<slug>.json`, and the region's three steering files in full. The site conventions name the datum and current type; the planning conventions give the factors, their order and limits, and any region-only tool.

## 3. Read the tools

Follow the planning conventions' order. Run every tool below on every site, with the site JSON as `--file` and its `tz` as `--tz`, at the entry and the exit time.

- **Current, `current.md`.** By the region's current type:
  - **Tidal.** `predict` and `window` for the day's slacks, sets and windows at the bottom and in the fastest water above, and `at` at entry and exit. A current prediction sets the slack, never a tide station. Where the header reports no station within reach, the slack is a starting point to confirm from the beach.
  - **Wind driven.** `at` gives the tidal set, a data point outside the call: its direction, and whether it runs with the wind's drift or against it.
  - **None.** A lake answers 0 m/s; the Current rows state no tidal current.
- **Depth, `tide.md`.** `project` turns the site's datum depths into depth below the surface across the dive. On `MLLW` or `CHS` it runs at a station on the site's datum in the same water, found with `stations --near --datum <K>`, name and position verified, with `predict` for the day's highs and lows. On `LAKE` and `NONE` it runs with no station.
- **Forecast, `forecast.md`.** `at` at entry and exit, and `day` for the hour by hour picture behind the window. Every block goes into the plan. Where two wind models answer, the plan carries the more severe call. Where the wave grid point is flagged far, the plan names the distance. Where no ocean model holds the water, the water temperature is the region file's.
- **Satellite visibility, `satellite_viz.md`.** `at --file` with the dive date: clarity ranked against the site's history, light depth, and the rain before the dive. A site with no satellite water reads the rain alone. Where the header asks for a new extract, run it first. Informational.
- **Recent reports, `site_info.md`.** `recent --file`, with `feed` for the water around a site with no recent report. Where a header names the wrong site or matching refuses, find the record by hand (`near --file`, `search`) and name it beside `--file`. Informational: it sets expectations and gear, and a hazard a report names at the entry (drift logs, surge, a closure) goes beside the factor it concerns.
- **Past dives, `logbook.md`.** The site's earlier dives: depths, notes, hazards hit, how the current ran.

## 4. Judge

- **Both ends.** Every factor at entry and again at exit: current builds, wind shifts and fog moves in while the diver is down.
- **Never return against the current.** The leg back runs with the current or through slack. Where the set after slack is known, work the far leg first, up-current, and turn before the current builds against the return.
- **Wind.** A marginal call means a short surface swim only, entry and exit confirmed from shore before kitting up.
- **Wind against current.** At entry and exit, a wind from within 45° of the direction the current flows toward, from outside the site's Fine sectors, while the current runs at or above the region's threshold, stands the chop up steeper and shorter: note it beside the wind call. Not on a wind driven or no current site.
- **Waves.** The forecast call at entry and exit. The waves breaking at the entry are judged from shore before kitting up against the same limits (`waves_go_below_m`, `waves_nogo_above_m`), and decide where the two differ.
- **Surface current.** Its set against the forecast header's swim out: say which way it carries a diver on the surface. In a wind driven region it is the forecast of that current.
- **Warnings.** A marginal or noted alert carries its headline beside the factor it concerns (a Coastal Flood Advisory on entry and parking, a Small Craft Advisory on the waves). An alert marked not about the water stays out.
- **The verdict.** A no go on any factor ends the plan at that site and time; a marginal one stays with the condition its band attaches.
- **Divable window.** From every factor's overlap, suggest the best window.
- **Decisions.** Where in doubt or a choice is needed, stop, present the options and ask.

## 5. Present

- **Clock.** 12-hour.
- **Day.** By its day or date ("Saturday's tide"); "today", "tonight" or "tomorrow" only for a dive on the session's own calendar day.
- **Directions.** The 8 compass point abbreviations.

**The data.** A general table, then entry and exit tables.

| Item | |
|---|---|
| **Site and date** | Site name, region, date and dive time |
| **Site summary** | The site, where to park, how to enter |
| **Divable window** | The window from the factors' overlap and its padding |
| **Verdict** | Go, marginal or no go, and the deciding factor |
| **Time** | Meet, entry, exit, runtime |
| **Current** | Predicted slack closest to the dive and its set either side |
| **Tide** | Tide turn closest to the dive, and the exchange's size against the month |
| **Weather** | Wind across the dive, air temperature and feels-like, sky, rain, fog and thunder |
| **Waves** | Height, period, direction, swell and call, with the grid point's distance where flagged |
| **Surface current** | The surface drift and its effect on the swim, where the block reads |
| **Warnings** | Every alert in effect with its band, or none |
| **Satellite visibility** | Band, light depth and latest reading's age where the site has satellite water, transparency where it reads; the rain call where the site carries one |
| **Recent reports** | Latest reports with dates: visibility in metres and what each notes of water and entry, or the nearby sites' |
| **Temperature** | Water temperature: the forecast's surface reading, or the region file's |
| **Route** | Entry to exit in order: far leg, features and depths, turn, return, safety stop |
| **Hazards on the day** | The site's hazards that apply, and any binding local rule |

| Entry Factor | |
|---|---|
| **Time** | Entry time |
| **Current** | Speed and set at the bottom and in the fastest water above |
| **Tide** | Height |
| **Wind** | Speed, direction, gust and call, and any wind against current |
| **Waves** | Height, period, direction and call |
| **Weather** | Air temperature, sky, rain, fog and thunder, and any warning in effect |

The Exit Factor table has the same rows, at the exit time.

**The summary.** Short and to the point, with the resulting figures (current speed and direction, wind, depth, temperature, visibility).

- **Title.** Site name, day and date, splash time.
- **Description.** One short paragraph: where the site is, the scene and life, any important rule.
- **Bullets.** Emoji-led: times, parking, entry, surface swim, current, tide, depth, wind, waves, weather, temperature, viz, warnings (dropped when none), route, watch for.

```markdown
### 🤿 Example Reef: Sat 12 Jul, 9:30 AM

A low rock reef runs out from the beach at a small city park, a line of boulders crossing a sand slope into open water. Plumose anemones cover the tops of the rocks, with rockfish and greenling in the gaps, and sea pens and flounders on the sand either side. A second, deeper boulder pile lies 30 m past the end of the main reef. The site is a marine reserve, so look, don't take.

- ⏰ **Times:** meet 8:45 AM, in the water 9:30 AM, out 10:30 AM (60 min).
- 🚗 **Parking:** free street parking along the park road beside the picnic area. Restrooms by the lot.
- 🚶 **Entry:** follow the paved path down to the beach, then cross a short stretch of cobble to the water, easier on a higher tide.
- 🏊 **Surface swim:** about 100 m W, lined up on the flagpole, until rocks appear below. Descend there.
- 🌊 **Current:** slack around 10:05 AM on a small exchange, under 0.10 m/s for the whole dive towards SW.
- 🌙 **Tide:** high +3.20 m at 10:10 AM.
- 📏 **Depth:** 8 to 15 m along the reef, 18 m maximum at the outer pile.
- 💨 **Wind:** N at 2 to 3 m/s, offshore, gusts under 4 m/s, flat water. Go.
- 🌊 **Waves:** under 0.2 m from the NW, 6 s period, offshore. Go.
- ☁️ **Weather:** sunny, dry, no fog or thunder.
- 🌡️ **Temperature:** water about 11 °C, air 16 to 18 °C, feels like 15 °C.
- 🚨 **Warnings:** Small Craft Advisory until 9 AM, lifting before the splash.
- 👀 **Viz:** about 5 m (nearby site, 9 Jul).
- 🧭 **Route:** W at 270° along the reef, hold the bearing across the gap to the outer pile, turn by 10:00 AM, follow the reef E home, safety stop at 5 m.
- ⚠️ **Watch for:** boat traffic (fly a buoy), seals (keep 90 m away).
```
