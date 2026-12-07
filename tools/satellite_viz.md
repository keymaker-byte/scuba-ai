# Satellite visibility (water clarity off a site, and the rain before the dive)

<https://coastwatch.noaa.gov/erddap/griddap/noaacwN20VIIRSkd490SectorUSDaily.html>, <https://coastwatch.noaa.gov/erddap/griddap/noaacwN21VIIRSkd490SectorUSDaily.html>, <https://open-meteo.com/en/docs>

How clear the water off a dive site has been over recent days, read from space and ranked against that water's own history, with the rain at the entry over the days before the dive. A site's pixels and daily history are extracted once into its JSON; a plan downloads only the recent days over those pixels.

- **What it reads.** Kd490, the diffuse attenuation of blue-green light (490 nm) in the upper water, from VIIRS on NOAA-20 and NOAA-21, one early-afternoon pass a day each, served per 750 m pixel by NOAA CoastWatch's ERDDAP. Higher is murkier: plankton, dissolved organic matter and sediment all raise it. Pure seawater sits near 0.016 /m, clear tropical water 0.04 to 0.05 /m, temperate coastal water from about 0.2 /m up.
- **Light depth.** 1 / Kd490, the depth at which blue-green daylight falls to 37% (14% at twice that): how much daylight is left for natural-light photography.
- **Commands.** `extract --site` once a site's coordinate holds; `at --file` with the dive date for the plan.

## Water types and runoff types

Chosen per site from its research, given on the first extract with `--water-type` and `--runoff`, kept in the JSON, and changed by giving one again. Both are held in the tool (`WATER_TYPES` and `RUNOFF_TYPES` in `tools/satellite_viz.py`) with the measurements behind them, so a type tuned later reads through every site's history with no new extract.

- **Water types.** `clear-blue`, clear water over bright sand and reef; `green-coastal`, temperate coastal water; `lake`, inland water the datasets' land mask leaves out, whose extract skips the satellite.
- **The water read.** The nearest `pixels` (12) within the water type's `radius_km` of the dive area that lie `min_shore_km` or more off OpenStreetMap's coastline. A pixel nearer shore mixes in bottom and land and reads murkier: bright sand carries that glow about 1.5 km out, green coastal water about 1 km. Water narrower than about twice the margin holds no clear pixel.
- **A site's own limits.** `--min-shore-km` and `--radius-km` set one site's margin and reach, kept under `overrides` until `--no-override`. `pixels --file` lists a site's pixels with their distances.
- **Transparency.** In `clear-blue` water alone, Kd490 is also turned into a white disk depth by Lee et al. (2015), Z = ln(|0.14 − Rrs| / 0.013) / (2.5 Kd) with Rrs near 0.005 /sr, about 0.94 / Kd490 (about 20 m at 0.045 /m). It leans low. Horizontal visibility at depth is a different measure, set by beam attenuation.
- **Runoff types.** `direct`, rain running straight off dry land into the sea; `river`, a river, stream or storm outfall near the site carrying rain over days; `none`, no runoff reaching the site.
- **Rain at the entry.** Daily rain at the entry (the dive area for a boat site) over the runoff type's `days` before the dive and on the day, from Open-Meteo's `rain_model` (ECMWF IFS), modelled for past days and forecast up to 15 days ahead. `direct` carries a call over 3 days: a day of 20 mm or more reads as runoff likely, a total of 5 mm or more as some runoff possible, less as dry. That runoff clouds the shallows inside the satellite's margin, so the rain is the only read of it. `river` prints 7 days and `none` 3, both with no call.

## The site JSON

`extract --site` reads `lat`, `lon` and `tz` and writes `viz`, data alone (the words and type meanings stay in the tool):

- **`water_type`, `runoff`, `overrides`.** The site's choices.
- **`extract_point`.** The point, when it was `extracted`, the `min_shore_km`, `radius_km` and `max_pixels` used, and the ERDDAP `datasets` read. A `lake` records the point and time alone.
- **`status`.** `ok`; `too_narrow`, fewer than `min_pixels` (3) clear of shore within reach, `pixels` holding those found; or `skipped`, a `lake`.
- **`pixels`.** Nearest first, each its `key` (`"lat,lon"` of the centre), `km` from the dive area and `shore_km` off the coastline.
- **`history`.** One reading per local date, `{"2026-02-05": 0.281, ...}`, from the datasets' start; empty unless `ok`.

`at --file` asks for a new extract when the coordinate no longer matches, when the water type now gives other limits, or when the extract is over `history_stale_days` (60) old. A history from datasets other than the configured ones stops the run until the site is extracted again.

## Readings

- **One day.** Per pass, the median of the site's pixels clear of cloud and glint, kept with `min_pixels` (3) or more; with both satellites, the median of the two. The pixel count prints beside it, since a reading from few pixels sits next to cloud.
- **Against its history.** Each reading's percentile: under `clearer_below_pct` (25) clearer than usual, to `hazier_above_pct` (75) usual, to `hazy_above_pct` (90) hazier than usual, above it hazy. Under `min_history_days` (30) readings, no band.
- **Noise.** Over clear water the two satellites differ by a median of about 20% on the same afternoon, and one day from the next by 11 to 32%. One reading a band off is noise; a run of days, or both satellites agreeing, is signal.
- **The dive date.** `--date` (default today) ends the window of `--days` (10). A latest reading over `stale_days` (3) before the date is marked stale. Ocean colour has no forecast: for a dive days away, the latest reading says what the water has been doing, the rain forecast what may change inshore.
- **Clouds.** Cloud, glint and quality flags blank many passes: a site reads from about one day in two to one in four, and far fewer under winter cloud. A window with no reading says so.

## Downloads

- **At extract, the whole history.** ERDDAP's cost is per file opened, so history comes a month per request, a 0.25° tile at a time over every pixel the sites in the run read there; sites sharing water share requests, and each is written once its tiles are in. A tile takes a few minutes. Months read are kept in `tools/db/satellite_viz_progress/` while the run lasts; `--missing` resumes, along with any site holding too few pixels. A run that writes every site deletes the folder.
- **At planning, the recent days.** One request per satellite, a few seconds.
- **A failed download stops the run.** A dropped or reset connection is retried after 5 s, 20 s, 1 min and 2 min; any other failure, or a fifth drop, stops the run with what failed and the URL, as does a refused or unreadable Open-Meteo answer. A dataset answering "not found" while ERDDAP itself answers is being reloaded (`/erddap/status.html` shows a LoadDatasets running) and returns once reached.

## Before relying on it

- **It reads the open water's surface, never the reef.** A runoff plume hugging the shore, silt from a sandy entry, and surge in the shallows are invisible to it. It sees the top few light depths: about 20 m in clear blue water, 3 to 5 m in green coastal water. A hazy offshore reading usually reaches the reef with the current.
- **Layered water reads by its top.** A bloom or river layer over clear water reads poor while the water at depth may be clear; a clear reading with a murky dive points to water stirred or bloomed below.
- **A water type on trial.** Where its entry in `WATER_TYPES` says so, its band is informational alone. The raw Kd490 is kept, so a call can change and reread every history with no download.
- **Lee and windward shores** read different water: the sheltered water off one, the open ocean off the other.
- **The history is short.** It starts in February 2026, so an unseen season ranks against the months seen. Each extract brings it up to date.
- **A satellite ends.** A dataset whose newest pass stops advancing has ended: put its replacement on the same grid in `satellite_viz.datasets` and extract every site again.

## Adding a type

A water type is an entry in `WATER_TYPES` with `min_shore_km`, `radius_km` and `transparency` and the measurements beside it. Measure `min_shore_km` by binning a season of readings by each pixel's distance from shore and taking the distance where the median settles at the open water's figure. Set `transparency` for clear blue water alone. A runoff type is an entry in `RUNOFF_TYPES` with `days`, `note_mm` and `runoff_mm` and the reason. Any coast inside the datasets' sector (0° to 60° N, 142° to 52° W) reads with them.

## `tools/satellite_viz.py`

Standard library only.

```sh
python3 tools/satellite_viz.py extract --site <path/to/slug.json> --water-type clear-blue --runoff direct   # first extract
python3 tools/satellite_viz.py extract --site <path/to/slug.json> [<path> ...]             # again, with the recorded types
python3 tools/satellite_viz.py extract --site <folder>/*.json --missing                    # many sites, resuming a stopped run
python3 tools/satellite_viz.py extract --site <path/to/slug.json> --radius-km 6            # one site's own reach, kept
python3 tools/satellite_viz.py at --file <path/to/slug.json> --date 2026-12-02             # the recent days and the rain before the dive
python3 tools/satellite_viz.py at --near <lat> <lon> --tz <IANA_ZONE> --water-type <T> --runoff <R> [--entry <lat> <lon>]   # any coordinate, history on the fly
python3 tools/satellite_viz.py pixels --file <path/to/slug.json>                           # a site's pixels
```

`at` prints the types, pixels, the history's span and median, each recent day's Kd490, light depth, transparency where it applies, percentile, band and passes (satellite, median, pixel count, local time), the latest reading and its age, then the rain by day with the call. Times are in the site's zone; a `--tz` beside `--file` must match.

`tool-config.jsonc`'s `satellite_viz` section holds the limits with their defaults and the `datasets`, each a `name`, an ERDDAP `server` and a dataset `id`. The top-level `user_agent_email` sets the contact address in the User-Agent.
