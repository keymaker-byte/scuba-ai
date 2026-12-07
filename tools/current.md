# Current (tidal currents at any point and height)

<https://adcirc.org/products/adcirc-tidal-databases/>, <https://api.tidesandcurrents.noaa.gov/mdapi/prod/>, <https://tides.gc.ca/en/web-services-offered-canadian-hydrographic-service>

The tidal current at any point of a built region, 2 m above the seabed and in the fastest water above: an ADCIRC tidal database corrected by the current stations around the point (NOAA's and CHS's, by one method), equal to a station's own current at its position. A site's constants are extracted once into its JSON, and every slack, speed and window comes from them.

- **Commands.** `extract --site` once a site's coordinate and `seabed_m` hold; `predict`, `window` and `at` on the site JSON.
- **A refused extract stops the site.** A point outside the coverage is refused with the reason; report it and wait.
- **Read the header.** It names the flood direction and the station that sets it, the stations behind the correction, and warns when no station lies within reach (the database's own current) or when the extract is out of date.
- **Tidal currents only.** Wind drift and river outflow are absent. A weak, eddying current off a point, in a bay or behind pilings can differ by an hour from a station a km away.
- **A lake.** A site on `LAKE` takes `extract --site` without the database: no constants, no axis, no station. Every prediction answers 0 m/s, with a header naming the lake.
- **CHS stations are fits.** CHS publishes predictions, not constants, so `build` fits each station to the current year: slack within 3 minutes at the median and 9 minutes for 90%, peak speed within 5%. At a few rapids and narrows whose current is far from a sum of tides a slack can sit 20 to 30 minutes off; CHS's own tables are the official word at its stations.
- **Times.** `--tz` is required on every prediction.
- **Local data.** Each source downloads into `tools/db/` on first need; a first `build` can run long (a CHS station's year takes about two minutes at 30 requests a minute). Deleting a source's folder refetches it. A failed download stops the run with what failed and the URL.

## The site JSON

`extract --site` reads `lat`, `lon`, `seabed_m` and `seabed_datum`, and writes `current`: the point it was taken for and when, `flood_dir` and `ebb_dir` in degrees true, constants at the `bottom` and `upper` heights, and the `stations` behind the correction, each with its `id`. On `LAKE` both directions are `null`, the constants empty and no station. A prediction warns when the site's coordinate or seabed no longer matches the extract, and stops when its `seabed_datum` differs.

## Accuracy

`verify` runs three tests over 30 days from 1 December and writes `<region>_verify.json`.

- **At the stations.** Every NOAA bin at its own position and height reads 0 minutes on slack, 0% on peak speed and 0°; anything else is a regression. A CHS station reads its fit's own distance from CHS.
- **Between stations.** A NOAA station left out and predicted from the rest misses slack by about half an hour at the median and peak speed by about 30%, better than copying the nearest station or the database alone, and closer the nearer the remaining stations.
- **Legacy tables.** NOAA's 2010 subordinate stations near the surface: slack within about 25 minutes and peak speed within 25%.
- **Near shore.** In a database element touching the shore the axis follows the mesh's coarse coastline. Under a few cm/s the flood label ties loosely to its station and can flip over a few hundred metres.

## Upkeep

- **Stale station data.** Run `verify-stations --file` before a plan that matters more than usual, and at least yearly. A NOAA station passes within 0.02 m/s and 3 minutes of its live predictions, a CHS station when every cached value matches its live API. A failure is a stop: delete the files the message names, then rebuild. An extract with no station has nothing to verify.
- **A new year.** Rebuild in January, when CHS publishes the next year.
- **Rebuild.** `build` and `verify` with no `--name`, then `extract --site` on every site JSON.
- **`selftest`.** After any change to `tools/lib/adcirc.py` or `tools/lib/tcd.py`: the astronomy against each database's header, and the legacy tables' reader against NOAA's printed 2013 slack times.

## Extending it

The method is `tools/lib/blend.py`. Its inputs come through three lists a new source joins without touching the correction:

- **Tidal databases.** `DATABASES` in `tools/lib/adcirc.py`, chosen by `database_for(bbox)`. A new model needs element connectivity and constituents in NOAA's convention (`to_noaa`, `TREF`); the blend sees only `uv`, the complex east and north constituents at a point.
- **Station networks.** `NETWORKS` in `tools/lib/current_stations.py`. A network has a `kind`, `gather(inbox, fit_year)`, `prepare(station, H, Hdem, fit_year, log)`, `owns(id)` and `verify(id)`. A station is a dict with `id`, `kind`, `name`, `lat`, `lon` and `flood`; each bin is [fraction of depth, steady current cm/s, azimuth, {constituent: complex amplitude}]. A predictions-only network fits constants to a year (`harmonic_fit`) as one bin at mid-depth or its stated depth.
- **Bathymetries.** `SOURCES` in `tools/lib/seabed.py`, asked in order for the seabed under each station and node. A source has a `name`, a `datum` and `elevation(lat, lon)` in metres, negative under water, or None.
- **A new region.** `build --name <region> --bbox S W N E`, then `verify --name <region>`, whose at-stations test must read 0, 0, 0, then `extract --site` on its sites. Region boxes stay apart: the first box holding a point wins. A region with no station takes the database's constants, a 1/7 power law profile, and the axis ends for flood and ebb.
- **Changing the method.** Change one thing, rebuild, `verify`, keep the at-stations test at zero and compare the medians. A change to the region file layout raises `FORMAT`, which makes every command ask for a rebuild.

## `tools/current.py`

Standard library only.

```sh
python3 tools/current.py extract --site <path/to/slug.json> [<path> ...]                        # once per site, and after every rebuild
python3 tools/current.py predict --date 2026-07-12 --tz <IANA_ZONE> --file <path/to/slug.json>   # slacks and maxima, bottom and above
python3 tools/current.py window --date 2026-07-12 --tz <IANA_ZONE> --file <path/to/slug.json>    # spans under --max-speed at the bottom
python3 tools/current.py at --time "2026-07-12 09:18" --tz <IANA_ZONE> --file <path/to/slug.json> # speed and direction at a moment
python3 tools/current.py verify-stations --file <path/to/slug.json>                             # a site's stations against their live services
python3 tools/current.py build [--name <region> --bbox S W N E]                                 # rebuild every region, or build a new one
python3 tools/current.py verify [--name <region>]                                               # after each build
python3 tools/current.py selftest [--db <database>]                                             # after a change to adcirc.py or tcd.py
```

`window`'s threshold defaults to `current.max_speed_ms` in `tool-config.jsonc`. `verify-stations` also takes `--name <region>` or station IDs. A built region keeps its box, so naming one alone rebuilds it as it was.
