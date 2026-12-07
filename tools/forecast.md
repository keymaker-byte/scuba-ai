# Forecast (wind, waves, surface current, weather and hazards at a site)

<https://api.weather.gov>, <https://open-meteo.com/en/docs/ecmwf-api>, <https://open-meteo.com/en/docs/marine-weather-api>

The forecast at a dive site in five blocks, each with a go, marginal or no go call: wind against the site's own sectors, waves against the entry's shore, the surface current and water temperature, weather with fog and thunder, and hazard alerts in effect. Each block is answered by the first source covering the site, the National Weather Service in US water and Open-Meteo anywhere, and every answer names its source, grid point and that point's distance from the site.

- **Two points.** Wind, weather and hazards are read at the land point, the entry (the dive area at a boat site). Waves and surface current are read at the sea point, the dive area.
- **The site JSON.** `--file` reads `lat`, `lon` and `tz`, and from its `wind` section the entry, the Bad, Short fetch and Mixed sectors, and each compass point's shore relation. A JSON with no `wind` section, or one taken at another coordinate, stops the run. A site on `LAKE` takes no wave or ocean reading: its chop is the wind call's.
- **By hand.** `--near` the land point, `--sea` the sea point (default `--near`), `--tz` the zone, and `--bad` and `--short` the sectors in compass shorthand (`SW-WNW`, `N`), comma separated or repeated. With no sectors, wind and waves carry no call.
- **Blocks.** `--block wind,waves,current,weather,hazards` reads some; all by default.
- **Times.** Read and printed in the site's zone; a `--tz` beside `--file` must match its `tz`.
- **A failed source stops the run** before anything prints, naming the block, what failed and the URL. So does a time outside a source's forecast window. A block no source covers prints as not covered, with the reason.

## The blocks

### Wind

Sustained speed at 10 m, direction (blowing from), gust, and its relation to the entry shore, with the call.

- **Sources.** NWS's gridpoint forecast where a public forecast zone or coastal marine zone holds the land point; Open-Meteo's ECMWF IFS, with GFS as a cross-check, elsewhere. `--source open-meteo` or `--source nws` forces one.
- **The call.**
  - **Bad sector.** Go under `go_below_ms` (5 m/s), marginal to `nogo_above_ms` (8 m/s), no go above.
  - **Short fetch and Mixed sectors.** The same bands moved up by `short_fetch_shift_ms` (3 m/s).
  - **Fine sector.** Go to `offshore_marginal_ms` (8 m/s), marginal above, for the surface drift an offshore wind puts on a diver.
  - **Gusts.** On a Bad or Short reading, a gust more than `gust_margin_ms` (3 m/s) over the sustained speed moves the call up one band.
- **Anchored to Beaufort.** Force 3 (3.4 to 5.4 m/s) wavelets and scattered whitecaps, force 4 (5.5 to 7.9 m/s) small waves and frequent whitecaps, force 5 (8.0 to 10.7 m/s) moderate waves and many whitecaps.
- **Two models.** On Open-Meteo each model takes its own call; readings differing by more than 3 m/s or 30°, or in call, are flagged, and the more severe call stands.

### Waves

Significant wave height, direction (coming from) and period, split where the model carries it into wind waves and primary and secondary swell, with the call.

- **Source.** Open-Meteo's marine API: Meteo-France MFWAM at about 8 km (about 9 days ahead), with ECMWF WAM at about 25 km as a cross-check, flagged past 0.3 m apart, or 30° on waves of 0.3 m or more.
- **The call.** Waves from an onshore or cross-shore direction: go under `waves_go_below_m` (0.5 m), marginal to `waves_nogo_above_m` (1 m), no go above. Waves from an offshore direction are go.
- **Open water.** A coastal cell steps out to the nearest sea cell, often several km out and sometimes tens. Past `grid_far_km` (5 km) it is flagged: a headland, harbour or spit between it and the entry changes what reaches the beach. The waves breaking at the entry are judged from the shore before kitting up.
- **Where it reads.** Open coasts, straits and main basins. Enclosed water neither model holds reads as not covered.

### Surface current

The current at the sea surface, speed and direction flowing toward, and the water temperature.

- **Source.** Open-Meteo's marine API, Mercator's global ocean model (SMOC) at about 8 km: circulation, tidal current and wave drift together.
- **What it is.** A picture of the drift on the surface swim, best as a guide where the current is wind driven. It reads the surface alone and never sets a slack.
- **Where it reads.** Open coasts and straits; inland water the model leaves out reads as not covered.

### Weather and temperature

Air temperature, feels-like, dew point and humidity, cloud and sky, chance and amount of rain, visibility and fog, and thunder.

- **Sources.** As for the wind: NWS where it covers the land point, Open-Meteo's ECMWF IFS elsewhere.
- **Fog.** Fog or freezing fog in the forecast, or visibility under `fog_visibility_m` (1 km).
- **Thunder.** On NWS, a probability of `thunder_probability_pct` (15%) or more, or thunderstorms in the forecast. On Open-Meteo, a thunderstorm weather code, with CAPE beside it (above about 1,000 J/kg the air holds a storm's energy).
- **The call.** Fog takes `fog_call` and thunder `thunder_call`, both no go: in fog the shore drops out of sight from the water, and in thunder a surfaced diver is the highest point on it. The more severe stands; with neither, go.

### Hazards and warnings

Every NWS alert in effect over the day for every zone holding the land or sea point (public, county, coastal and offshore marine), each with its event, severity, start and end, headline and band.

- **Source.** NWS active alerts, covering US land and water and NWS's offshore marine zones. A point in no NWS zone prints as not covered.
- **Land zones.** NWS outlines can put a beach entry in the water. Where no public zone holds the entry, the tool walks inland, opposite the shore facing, 100 m at a time up to 1 km, and names the distance.
- **The band.** An event bearing on a dive (water, wind, air or shore): a warning takes `warning_call` (no go), a watch `watch_call` and an advisory `advisory_call` (marginal), a statement or other event `statement_call` (a note). Anything else prints as not about the water.
- **Issued ahead.** A few days at most, so a dive further out reads none.

## Sources

- **NWS.** The gridpoint forecast on its 2.5 km grid, about seven days ahead, and the active alerts. No key; a User-Agent with `tool-config.jsonc`'s top-level `user_agent_email` is required, and the tool stops without it. A cell straddling the shore can read land-side conditions. Values are held over spans of hours, and `at` reports the span holding the moment. An HTTP 500 or dropped connection is retried once after two seconds. Code: `tools/lib/nws.py`.
- **Open-Meteo.** Weather and marine APIs, free with no key for non-commercial use, worldwide. Wind: ECMWF IFS HRES at 9 km, the most accurate global model for medium-range wind, with GFS in the same call, about 16 days ahead. Weather: ECMWF IFS alone. A grid point a few km off is normal; near a coastline or sharp terrain, read the distance before trusting a number. Code: `tools/lib/open_meteo.py`.

## Configuration

The `forecast` section of `tool-config.jsonc`, defaults shown above: the wind limits, the wave limits, `fog_visibility_m`, `thunder_probability_pct`, `grid_far_km`, the calls (`fog_call`, `thunder_call`, `warning_call`, `watch_call`, `advisory_call`, `statement_call`, each `go`, `marginal`, `no go` or `note`), and the models `wind_model` (`ecmwf_ifs`), `wind_cross_check_model` (`gfs_seamless`), `weather_model` (`ecmwf_ifs`), `wave_model` (`meteofrance_wave`), `wave_cross_check_model` (`ecmwf_wam025`) and `ocean_model` (`meteofrance_currents`), each any Open-Meteo model id.

## Adding a source

A class in `tools/lib/<name>.py` implementing the interface at the top of `tools/lib/forecast.py`, joined to that file's `sources()` list for each block it answers, in order. A national weather service goes ahead of Open-Meteo for wind and weather, and its alerts beside NWS's. It takes a section above.

## `tools/forecast.py`

Standard library only.

```sh
python3 tools/forecast.py at --file <path/to/slug.json> --time "2026-07-12 09:30"                      # every block at a moment
python3 tools/forecast.py day --file <path/to/slug.json> --date 2026-07-12                             # every block, hour by hour
python3 tools/forecast.py at --file <path/to/slug.json> --time "2026-07-12 09:30" --block wind,waves   # some blocks
python3 tools/forecast.py at --near <lat> <lon> --sea <lat> <lon> --tz <IANA_ZONE> --time "2026-07-12 09:30" --bad WSW-W --short SW,WNW-NW,S   # by hand
python3 tools/forecast.py day --near <lat> <lon> --tz <IANA_ZONE> --date 2026-07-12                    # by hand, no call
```

The header names the site, sectors, land point, shore facing, swim out, sea point and zone; each block then names its source, grid point and update time. `at` interpolates Open-Meteo between hours, directions on the circle. Speeds are m/s, heights m, temperatures °C; wind and waves name the direction they come from, the current the direction it flows toward. A calm-only site, every direction Bad, runs by hand as `--bad N-NNW`.
