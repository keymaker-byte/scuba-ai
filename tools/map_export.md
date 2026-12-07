# Map export (the map viewer's data layers)

The data layers `map.html` draws: the total depth at the map's moment, the tide stations behind it, and the tidal current. Each layer is computed with the same library functions the depth, tide and current tools answer with, and carries sample values the browser reproduces before it draws, so a point on the map reads what the tool gives at that coordinate.

- **One call.** `python3 tools/map_export.py` writes every layer over the areas in `map/coverage.json`, downloading whatever data it lacks. Run it after the coverage changes, after a current rebuild, after a new VDatum package, in January when CHS adds a year, and after a depth source's data is replaced.
- **One area.** `--area <name>`, repeatable, rewrites the depth and current layers over the named areas alone and keeps every other area's files. It needs areas that share no tile at any zoom the map draws, and a layer already written over every area once; it refuses otherwise. The tide layer is one file and always writes every area's stations.
- **Coverage.** `map/coverage.json` lists the map's areas, each a `name`, a `label` and `boxes` as `[south, west, north, east]`, set by the water the layers draw and independent of the regions sites are written in. Every layer is cut to those boxes; an area removed takes its current layer with it.
- **Kept in step with the tools.** A change to the depth, tide or current method is mirrored in the browser's code (`map/depth.js`, `map/tides.js`, `map/currents.js`), and the next export's checks prove the two agree.

## Depth

The total depth at the map's moment: the seabed below its datum plus the tide there. The map shows no datum; a pixel's datum only decides which tide is added.

- **The tiles.** `map/depth/tiles/{z}/{x}/{y}.png`, each pixel the depth the depth calculation answers at its centre, to 0.1 m, and its water: sea below MLLW, sea below Chart Datum, sea with no tide, or a lake by its outline. Ground and drying ground carry their height as a negative depth, so the tide covers them where it rises past them; ground above the year's highest tide draws as land.
- **The tide added.** MLLW pixels take the NOAA stations' tide, Chart Datum pixels the CHS stations', each blended from its family's three nearest stations by inverse square distance; lakes and tideless sea take none. A coarse global grid on mean sea level draws as tideless sea, its tide well inside its precision.
- **Each source at its own resolution.** A source is stored at the zoom matching its grid, from 12 for the coarsest to 16 for the finest. A zoom 12 tile covers all the water; a finer tile exists only where a finer source answers. The viewer reads the finest tile holding a value at each point, so each join is the depth calculation's own seam; where a coarser tile has no value at a point, the finer tile keeps the coarser source's pixel, so the join draws no hole. Zooms 8 to 11 are means, for drawing alone.
- **Checks.** 16 sample pixels of every source and lake, read back from the tiles and asked of the depth calculation at the pixel's centre; a difference in depth, water or source stops the export before `map/depth/depth.js` is written. The browser reads the same points and refuses the layer past 0.06 m.
- **Lakes.** Each lake the bathymetry holds water in, with its level and the water joined to it.

## Tide stations

`map/tides/stations.js`: every tide station within 0.3° of the boxes that carries its own harmonic constants, grouped by datum.

- **NOAA reference stations.** Constants with each UTC year's node factors and arguments, from the year before the export to ten years after.
- **CHS stations.** Foreman-fitted constants with the part of Foreman's table they use; the browser moves the node factors day by day. An unfitted station is fitted during the export, about three minutes each.
- **Left out and named.** NOAA subordinate stations, which their references stand for, and every station that answers nothing: a failed fit, a non-tidal station, or a series with a gap.
- **Checks.** Each station's heights at 4 sample moments, reproduced by the browser within 2 mm, and its highest tide of the year.

## Current

One overlay per area from the built current region holding it, 2 m above the seabed: every mesh element in the boxes whose corners all have a seabed depth. The browser runs the current blend at the point under the pointer over the seabed the depth layer reads there.

- **Cells.** `map/currents/<area>-seafloor/`: `common.js` (stations, astronomy, coastline) and a quadtree of cells split above 4,000 mesh nodes, each carrying the mesh 2 km past its edge so a point reads on its cell alone what the whole mesh gives. Cells in view load from zoom 9, and the cell under the pointer at any zoom.
- **Checks.** Each cell carries the current at two of its nodes and up to three interior points, and each area 20 points just off the mesh's shoreline; the browser reproduces them within 1 mm/s and 0.15° before the cell draws.
- **The region.** An area's boxes lie inside a built current region; a box past it stops the export, naming the `current.py build` to run.

## Publish

The layer folders `map/depth/`, `map/currents/` and `map/tides/` are gitignored; the online map reads them from a GitHub release.

- **`publish`.** Zips each layer (`map-depth.zip`, `map-currents.zip`, `map-tides.zip`) into a release tagged `map-<UTC time>`, keeps the newest two map releases (`--keep`) and deletes the rest with their tags. It needs the GitHub CLI logged in, and sends nothing until every layer's description is on disk and the depth and current layers hold every area of `map/coverage.json`.
- **Going online.** The Pages deploy on every push to `main` unzips the newest `map-*` release beside `map.html`. An export changes only this machine, and a release changes nothing online until the next push.
- **A fresh clone.** Has no layers until an export writes them or the newest release is unzipped at the workspace root (`gh release download <tag> --pattern 'map-*.zip'`).

## Before relying on it

- **The browser refuses what it cannot reproduce.** A sample off by more than the layer allows stops that layer or cell, naming the check.
- **A failed download stops the run,** with what failed and the URL; report it and wait. A first export can run long.
- **The map must be served.** Browsers allow reading tile pixels only from a web address, so the depth layer and current readout stay blank on `map.html` opened from disk. Each export stamps its file addresses, so a browser never pairs one export's description with another's tiles.

## `tools/map_export.py`

Standard library only.

```sh
python3 tools/map_export.py                       # every layer, over map/coverage.json
python3 tools/map_export.py tides                 # map/tides/stations.js
python3 tools/map_export.py currents              # map/currents/<area>-seafloor/ and map/currents/index.js
python3 tools/map_export.py depth                 # map/depth/tiles/ and map/depth/depth.js
python3 tools/map_export.py depth --area <name>   # one area's depth tiles, keeping every other area's
python3 tools/map_export.py publish               # every layer zipped into a GitHub release
```
