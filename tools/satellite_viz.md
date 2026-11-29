# Satellite visibility (water clarity off a site, and the rain before the dive)

<https://coastwatch.noaa.gov/erddap/griddap/noaacwN20VIIRSkd490SectorUSDaily.html>, <https://coastwatch.noaa.gov/erddap/griddap/noaacwN21VIIRSkd490SectorUSDaily.html>, <https://open-meteo.com/en/docs>

How clear the water off a dive site has been over the last days, read from space, set against that same water's own history, with the rain at the entry over the days before the dive. A site's pixels, its limits and its daily history are extracted once into its JSON, the way `current.md` extracts its constants, and a plan downloads only the recent days over those pixels. It reads every site by two types chosen for that site from its research: its water type, whose limits were measured in that kind of water, and its runoff type, how rain reaches its water. A lake site, whose water the satellite datasets leave out, or a site whose water is too narrow for the satellite, carries an extract whose status says so.

- **Use it for.** Writing a site: `extract --site` with its `--water-type` and `--runoff` once the dive area coordinate holds, beside the current and wind extracts. Planning a dive: `at --file` on the site JSON with the dive date, for the visibility row: whether the water off the site is as clear as usual, clearer or hazier, how deep the daylight reaches into it, and where the site's runoff carries a rain call, whether recent rain has likely clouded the inshore water.
- **What it reads.** Kd490, the diffuse attenuation coefficient of blue-green light (490 nm) in the upper water, calculated by NOAA from the colour of the light the sea sends back to VIIRS on NOAA-20 and NOAA-21, and served as numbers per 750 m pixel by NOAA CoastWatch's ERDDAP: one daytime pass a day from each satellite, in the early afternoon. The higher the Kd490, the murkier the water: plankton, dissolved organic matter and suspended sediment all raise it. Pure seawater sits near 0.016 /m, clear tropical water around 0.04 to 0.05 /m, and temperate coastal water from about 0.2 /m up.
- **Light depth.** 1 / Kd490, the depth over which blue-green daylight falls to 37% of what entered the water, and to 14% over twice that depth: how much daylight is left for natural-light photography at depth, through the water the satellite sees.

## The site JSON

`extract --site` reads `lat`, `lon` and `tz`, takes the site's `--water-type` and `--runoff` on its first extract and the recorded ones after, and writes `viz`. It holds data alone: the choices made for the site, what the extract measured, and a status code. What a type means, its rain call and its transparency, and the words of every message, are the tool's, so a type tuned later reads through every site's history with no new extract.

- **`water_type`, `runoff` and `overrides`.** The site's choices: its two types, and any `min_shore_km` or `radius_km` given for it alone.
- **`extract_point`.** What the extract was taken with: the point (`lat`, `lon`), when it was `extracted`, the `min_shore_km` and `radius_km` its pixels were chosen by, `max_pixels`, and the ERDDAP `datasets` its history was read from. A `lake` site records the point and the time alone.
- **`status`.** `ok`, the site has pixels and a history; `too_narrow`, fewer than `min_pixels` (3) pixels lie clear of the shore within reach, and `pixels` holds the ones found; `skipped`, the satellite was not read, since the datasets hold no water of the site's type, a `lake`.
- **`pixels`.** The pixels the site reads, nearest first, each its grid `key` (`"lat,lon"` of the pixel's centre), its `km` from the dive area and its `shore_km` off the coastline.
- **`history`.** One reading per local date, `{"2026-02-05": 0.281, ...}`: every day the site's pixels came through clear, from the datasets' start; empty unless the status is `ok`.

`at --file` reads that section, and its header asks for `extract --site` again when the site's coordinate no longer matches the extract, when its water type now gives other limits than the ones its pixels were chosen by, or when the extract is more than `history_stale_days` (60) old, which brings the history up to date. A history read from other datasets than `satellite_viz.datasets` names stops the plan until the site is extracted again.

## Water types and runoff types

Both are held in the tool (`WATER_TYPES` and `RUNOFF_TYPES` in `tools/satellite_viz.py`), each with the measurements or reasons behind it written beside it, and both are chosen for each site from what its research says of it, since one stretch of coast holds sites in open channels and sites off a river mouth. A first extract names them with `--water-type` and `--runoff`, the JSON keeps them, and every extract after reads them back; giving one again changes it.

- **Water types.** What belongs to the kind of water: how far off the shore a pixel must lie, the reach around the site, and whether the transparency depth holds. `clear-blue` is clear water over bright sand and reef; `green-coastal` is temperate coastal water; `lake` is inland water, which the datasets' land mask leaves out, so its extract skips the satellite and holds no pixels.
- **Runoff types.** How rain reaches the site's water, which sets the rain block. `direct`, rain running straight off dry land into the sea down gullies, dry stream beds and streets; `river`, a river mouth, a stream or a storm outfall near the site, carrying rain into the water over days; `none`, no runoff reaching the site, an islet with no streams of its own or an open channel far from any outfall.

- **The water it reads.** The nearest `pixels` (12) VIIRS pixels within the water type's `radius_km` of the dive area that lie its `min_shore_km` or more off OpenStreetMap's coastline. A pixel nearer the shore mixes the shallow bottom and the land into its colour and reads murkier than the water is, out to a distance set by the water itself. Clear water over bright sand and reef (`clear-blue`) carries that glow farther out, about 1.5 km; in green coastal water (`green-coastal`) the bottom drops out of sight sooner and the reading holds at the open water's figure from about 1 km. Water narrower than about twice the margin holds no pixel clear of the shore.
- **A site's own limits.** `--min-shore-km` and `--radius-km` set one site's own margin and reach, recorded under `overrides` and taken again on every extract after, until `--no-override` drops them: a site whose nearest open water lies just past its water type's reach, say. `pixels --file` lists the pixels a site reads with their distances.
- **Transparency.** In a water type with `transparency` set, clear blue water, the Kd490 is also turned into a depth by Lee et al. (2015), Z = ln(|0.14 − Rrs| / 0.013) / (2.5 Kd), with Rrs near 0.005 /sr, which gives about 0.94 / Kd490: the depth at which a white disk lowered from the surface drops out of sight, about 20 m at 0.045 /m. It holds in clear blue water alone: in green coastal water the transparent window moves to 550 nm, where Kd490 says little about it. A diver's horizontal visibility at depth is a different measure, set by the beam attenuation along the line of sight. The figure leans low, since the transparent window in blue water sits a little below 490 nm.
- **Rain at the entry.** The daily rainfall at the entry (the dive area for a boat site) over the runoff type's `days` before the dive date and on the day itself, from Open-Meteo's `rain_model` (ECMWF IFS): modelled for the days gone, a forecast for today and after, up to 15 days ahead. A `direct` site carries a call over 3 days: a day of 20 mm or more reads as runoff likely, a total of 5 mm or more as some runoff possible, and less as dry, set on an arid island where 20 mm in a day is a heavy rain. That runoff clouds the shallows inside the satellite's margin, so the rain block is the tool's only read of it. A `river` site prints the rain over 7 days, the time a river takes to carry it down, and a `none` site over 3, both with no call.

## Readings

- **One day's reading.** For each satellite pass, the median of the site's pixels that came through clear of cloud and glint, kept when `min_pixels` (3) or more did; with both satellites on one day, the median of the two. A reading from few pixels sits next to cloud, where the retrieval is weakest, and the pixel count prints beside it.
- **Against its own history.** Every recent reading is ranked against the site's history as a percentile: under `clearer_below_pct` (25) clearer than usual, up to `hazier_above_pct` (75) usual, up to `hazy_above_pct` (90) hazier than usual, above it hazy, among the murkiest days on record there. A history of fewer than `min_history_days` (30) readings carries no band.
- **Noise.** Over clear tropical water, the two satellites over the same water on the same afternoon differ by a median of about 20%, and one day's reading from the next by 11 to 32%. A single reading one band off usual is inside that noise; a run of days, or both satellites agreeing, carries the signal.
- **The dive date.** `--date` (default today) ends the window of readings shown (`--days`, default 10). The latest reading more than `stale_days` (3) before the date is marked stale. Ocean colour is a picture of the water now, with no forecast; for a dive days away, the latest reading says what the water has been doing, and the rain forecast what may change inshore.
- **Clouds and gaps.** Cloud, sun glint and the satellite's own quality flags blank many passes: a site under tropical trade wind cloud reads about one day in four, and a temperate coast in summer about one pass in two, with far fewer under winter cloud. A window with no reading says so.

## Downloads

- **At extract, the whole history.** ERDDAP spends its time opening one file per satellite pass, whatever the size of the area asked for, so a site's history comes a month per request and sites that share water share the requests: `extract` chooses every site's pixels first, then downloads a 0.25° tile at a time over all the pixels the sites read there, and writes each site as soon as every tile it reads is in. A tile takes a few minutes. Each month a tile has read is kept in `tools/db/satellite_viz_progress/` while the run lasts, so a stopped run keeps the sites it wrote and the months it read, and `--missing` picks up the rest from there, along with any site whose extract holds too few pixels; a run that writes every site deletes the folder. The history itself lives in the site JSON.
- **At planning, the recent days.** One request per satellite over the site's pixels from the start of the window to the newest pass, a few seconds.
- **A failed download stops the run.** coastwatch.noaa.gov resets a connection now and then, and a dropped or reset connection is tried again after 5 seconds, 20 seconds, 1 minute and 2 minutes; any other failure, or a fifth drop, ends the run with what failed and the URL asked for, as does a refused or unreadable answer from Open-Meteo. A dataset that answers "not found" while ERDDAP's own pages answer is being reloaded: ERDDAP's status page (`/erddap/status.html`) shows a major LoadDatasets running, and the dataset answers again once it is reached.

## Before relying on it

- **It is the open water's surface layer, never the reef.** A runoff plume hugging the shore, silt kicked up on a sandy entry, and surge stirring the shallows are all invisible to it. It reads the upper few light depths: in clear blue water about the top 20 m, in green coastal water only the top 3 to 5 m. The water off the reef is what the current carries past it, so a hazy offshore reading usually reaches the reef.
- **Layered water reads by its top.** In temperate coastal water a bloom or a river layer often sits over clear water, and the reading then says the shallows and the light are poor while the water at depth may be clear, most of all off a river mouth. A clear reading with a murky dive points the other way, to water stirred or bloomed below the surface layer.
- **A water type on trial.** A water type's entry in `WATER_TYPES` says when its readings are still being judged against what divers see; there the site's region's own visibility reports stay the source. The raw Kd490 is what the history keeps, so a water type's call can change, to fixed cutoffs or another measure of light at depth, and read every site's history again with no new download.
- **Two coasts, two waters.** A site on a lee shore reads the sheltered water off it; a site on a windward shore reads the open ocean water, where swell and floating weed come in.
- **The history is short.** It starts in February 2026, when NOAA-20 and NOAA-21's sector product starts, so a season the history has not yet seen ranks against the months it has. Each new extract brings it up to date.
- **A satellite ends.** S-NPP's VIIRS, the first of the series, ended its mission on 2 November 2026 and its products stop there. A dataset whose newest pass stops advancing has ended; `satellite_viz.datasets` takes a replacement on the same grid, and every site is extracted again.

## Adding a type

A water type is an entry in `WATER_TYPES`, for water that reads unlike the ones there, with its `min_shore_km`, `radius_km` and `transparency` and the measurements beside it. Measure `min_shore_km` before relying on it: bin a season of readings over that water by each pixel's distance from the coastline, and take the distance from which the median holds at the open water's figure. Set `transparency` for clear blue water alone. A runoff type is an entry in `RUNOFF_TYPES` with its `days`, `note_mm` and `runoff_mm` and the reason beside it. Any coast inside the datasets' sector (0° to 60° N, 142° to 52° W for the US00 sector) reads with them.

## `tools/satellite_viz.py`

Standard library only.

```sh
python3 tools/satellite_viz.py extract --site <path/to/slug.json> --water-type clear-blue --runoff direct   # site file: the first extract
python3 tools/satellite_viz.py extract --site <path/to/slug.json> [<path> ...]             # again every couple of months, with the recorded types
python3 tools/satellite_viz.py extract --site regions/<slug>/sites/*.json --missing        # a region, picking up where a stopped run left off
python3 tools/satellite_viz.py extract --site <path/to/slug.json> --radius-km 6            # one site's own reach, kept for later extracts
python3 tools/satellite_viz.py at --file <path/to/slug.json> --date 2026-12-02             # planning: the recent days and the rain before the dive
python3 tools/satellite_viz.py at --near <lat> <lon> --tz <IANA_ZONE> --water-type <T> --runoff <R> [--entry <lat> <lon>]   # any coordinate, its history downloaded on the fly
python3 tools/satellite_viz.py pixels --file <path/to/slug.json>                           # the pixels a site reads
```

`at` prints the water and runoff types, the pixels read, the history's span and median, each recent day's reading with its Kd490, light depth, transparency where the region prints it, percentile, band and the passes behind it (satellite, median, pixel count and local time), the latest reading and its age, then the rain at the entry by day with the site's call. Times are in the site's zone: `--file` reads its `tz`, and a `--tz` beside it must match.

`tool-config.jsonc`'s `satellite_viz` section holds the limits a plan reads with, each with its default, and the `datasets`, each a `name`, an ERDDAP `server` and a dataset `id`. The top-level `user_agent_email` sets the contact address sent in the User-Agent.
