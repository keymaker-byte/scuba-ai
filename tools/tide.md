# Tide (tide height at a station, and therefore depth)

<https://api.tidesandcurrents.noaa.gov/mdapi/prod/>, <https://api-iwls.dfo-mpo.gc.ca/swagger-ui/index.html>

The predicted tide at a station: its height above the station's datum at any moment, the day's highs and lows, and the year's range. It turns an observed depth into a depth on a fixed datum, and a datum depth into the depth below the surface on a given day. Every source is read through one set of commands, and every answer names its source and datum.

- **Answers.** The height across an entry window, the day's high and low water, and with `range` a full year's median and largest daily range and its high/low span, in about a second. The largest and smallest daily ranges cluster near the solstices, following diurnal inequality.
- **Pick a hydraulically near station.** Water level varies smoothly, so the nearest station in the same body of water is usually right. Verify the station's name and position before trusting its label: a mislabelled station once cost about 1 m at high water.
- **Naming a station.** By its source's own ID, `9447130`. Where two sources share an ID, name it `<source>:<id>`, `noaa:9447130`, which every command accepts. `stations --near` lists every source's stations around a point, nearest first, with source and datum.
- **Times.** `--tz` is required on every command that prints a time; every time prints in that zone, named in the header.
- **Local data.** Each source keeps its station list and one file per station under `tools/db/tide/<source>/`, downloaded when missing, after which predictions need no network. Every header prints the fetch date. Deleting a station's file, or the source's folder, fetches current values on the next run.
- **A failed download stops the run,** naming what failed and the URL, and leaves no partial file.
- **The prediction.** Harmonic constants summed with Schureman's astronomy under NOAA's conventions, node factors held at mid-year and changed at the first hour of the UTC year (NOAA), or moved day by day (Foreman, for CHS).

## Datums

Datum names are shared with the site JSON's `seabed_datum`. Depth below the surface is the datum depth plus the tide height, on every datum.

- **`MLLW`.** Mean Lower Low Water, NOAA's datum. Read at NOAA stations alone.
- **`CHS`.** CHS Chart Datum, Lower Low Water, Large Tide on the Pacific coast, often about a metre below MLLW, so a depth on one plus a tide on the other is off by that much. Read at CHS stations alone.
- **`LAKE`.** A lake's own surface. No tide: the height is 0 and no station is named; the header notes the level moves with the seasons.
- **`NONE`.** A plain observed depth, in water whose tide is too small to normalize against. The height is 0 and no station is named.
- **`MSL`.** Mean sea level, the surface of a coarse global grid. No site is written on it and no tide source predicts above it.
- **The check.** Every station command takes `--file`, a site JSON, or `--datum K`. A station on another datum stops the run, naming the stations to choose from; on `LAKE` or `NONE` a named station stops the run, and with none every height is 0. `project` always takes one of the two. `stations --datum K` lists only stations on that datum.

## Sources

### NOAA CO-OPS

Every NOAA tide prediction station, about 3,500, computed locally from the harmonic constants and datums NOAA publishes. Heights above MLLW.

- **The data.** NOAA's station list and one file per station: a reference station's constants and its MSL, MLLW and NAVD 88 datums, or a subordinate station's corrections.
- **Reference stations.** MSL above MLLW plus the sum of the constituents, 37 at most stations and up to 120 where NOAA publishes shallow-water compounds. Against NOAA's live API over 30 days on all 1,255 usable reference stations: every six-minute height within 0.002 m, every high and low within 3 minutes and 0.02 m.
- **Subordinate stations.** Defined by highs and lows alone: the reference station's, moved by two time and two height corrections (a ratio or an offset). The reference station downloads with it. Between extremes the tool follows the reference curve stretched to fit, an estimate closest where the corrections are small, so `at`, `normalize` and `project` work anywhere. On all 2,241 usable subordinate stations every high and low agrees within 2 minutes and 0.02 m. A reference station in the same water gives a proven height at any moment.
- **Stations it refuses.** Six, with a message: four reference stations with no constants (8660754, 8762483, 9450623, 9751388), one with no MSL or MLLW datum (8764311), and one subordinate station naming itself as reference (1841275).
- **The turn of the year.** The node factor change at 00:00 UTC on January 1 puts a step of a few centimetres in the curve, in NOAA's predictions and here alike; a high or low within an hour of it can sit minutes from NOAA's listing.
- **`verify`.** Compares with NOAA's live predictions over the same dates: the six-minute height at a reference station and every high and low, passing within 0.02 m and 3 minutes. A flat top is judged on its height; one at the turn of the UTC year is left out and counted. `verify --all` makes about 4,800 requests over about three hours.

### CHS

Every Canadian Hydrographic Service water level prediction station, about 1,150, read from the IWLS API and computed locally from constants fitted to CHS's own predictions. Heights above Chart Datum (`CHS`).

- **The data.** CHS's station list, one file per station (position, characteristic heights such as MWL, MLLW, LLWLT, HAT and LAT, reference port, and the span CHS holds), and one fit per station, `<id>_fit.json`. A station CHS lists as non-tidal stops the run.
- **The fit.** CHS keeps its constants to itself, so the tool fits its own by least squares to CHS's heights every 15 minutes over the newest two complete years: Foreman's 68 standard constituents, plus every shallow-water compound from Foreman's table standing 0.5 mm or more in the residual, in up to three rounds. Foreman's table (`tide3.dat`, from R. Pawlowicz's t_tide) downloads into `tools/db/tide/foreman/` on the first fit. CHS's predictions are held in memory during the fit and dropped after.
- **The test.** The fit is tested on predictions it never saw: the months after the two years, or the year before where those are under 90 days. It passes when both spans keep within 2 mm rms and 0.02 m at worst hourly, and every high and low within 3 minutes and 0.02 m. A fit takes about three minutes, at CHS's 30 requests a minute.
- **Accuracy.** It reproduces CHS's predictions to the millimetre: on 20 tested stations within 0.3 mm rms and 0.7 mm worst, every high and low within 3 minutes and 1 mm.
- **A station that fails its test stops the run,** with its figures and the limits missed; choose another with `stations --near`. The usual cause is a revision CHS made from a given date, a step no set of constants follows.
- **A gap in CHS's series** inside the span it holds stops the run with the moment of the hole, and nothing is cached.
- **The span CHS holds.** Predictions are published a year at a time; a date outside the span answers from the same constants, and the header names the span.
- **CHS's own highs and lows** occasionally sit centimetres off its own series. A high or low listed more than 0.01 m from the series is left out of the check and counted; each listed event is told high or low by the heights an hour either side.
- **`verify`.** Compares with CHS's live 15-minute heights and highs and lows, passing within 0.02 m and 3 minutes. Refit by deleting `<id>_fit.json`; do that and `verify` each January, when CHS adds a year.

## Before relying on it

- **It is the astronomical tide.** Wind, pressure and river flow move the real water around it.
- **Data goes stale silently.** Run `verify` on a station whose file is over a year old. On a failure delete its files (with its reference station's for a NOAA subordinate, with `<id>_fit.json` for CHS), `verify` again, and report it if it still fails.
- **A `verify` failure is a stop.** Report it and wait; never substitute another station.

## Adding a source

A class in `tools/lib/tide.py`'s `SOURCES`, implementing the interface written at the top of that file, with a datum from `tools/lib/datums.py` and a cache folder under `tools/db/tide/`. A source with harmonic constants predicts with `tools/lib/tide_harmonics.py`. It takes a section above.

## `tools/tide.py`

Standard library only.

```sh
python3 tools/tide.py stations --near <lat> <lon> --datum <K>                                       # stations on a datum, nearest first
python3 tools/tide.py predict STATION_ID --date 2026-07-12 --tz <IANA_ZONE> --file <slug.json>      # high/low water and the day's range
python3 tools/tide.py at STATION_ID --time "2026-07-12 09:18" --tz <IANA_ZONE> --file <slug.json>   # height at a moment
python3 tools/tide.py range STATION_ID --year 2026 --tz <IANA_ZONE> --file <slug.json>              # median and max daily range, year's span
python3 tools/tide.py project STATION_ID --date 2026-07-12 --tz <IANA_ZONE> --file <slug.json>      # seabed_m to depth below surface, all day
python3 tools/tide.py project STATION_ID --datum-depth 15.4 --datum <K> --date 2026-07-12 --tz <IANA_ZONE>   # any datum depth
python3 tools/tide.py normalize STATION_ID --time "2026-07-12 09:21" --depth 14.5 --tz <IANA_ZONE> --file <slug.json>  # observed depth to datum depth
python3 tools/tide.py project --date 2026-07-12 --tz <IANA_ZONE> --file <lake-or-none-site.json>    # LAKE or NONE: no station, height 0
python3 tools/tide.py fetch --near <lat> <lon> --km 50                                              # cache every station within a radius
python3 tools/tide.py fetch STATION_ID [STATION_ID ...]                                             # cache named stations
python3 tools/tide.py fetch --all [--source noaa]                                                   # cache every station a source lists
python3 tools/tide.py verify STATION_ID --days 30                                                   # one station against its live source
python3 tools/tide.py verify --all [--source noaa]                                                  # every cached station
```

`project` and `normalize` are inverses: datum depth is observed depth minus tide height, depth below surface is datum depth plus tide height, heights signed. `project --file` takes the JSON's `seabed_m` unless `--datum-depth` gives another.

`stations` and `fetch --near` read every source; `--source` narrows to one. `fetch` caches for offline work, subordinate references included, skipping what is cached so a stopped run resumes. All NOAA stations take about an hour and 14 MB; a CHS station takes about three minutes with its fit. A station whose fit fails is kept and listed with the reason.

`verify --all` writes one JSON line per station to the source's `_verify.jsonl`, skipping stations already there so a stopped run resumes; delete the file to start over.
