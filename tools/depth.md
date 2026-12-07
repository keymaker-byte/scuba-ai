# Depth (seabed depth at any point)

<https://www.ncei.noaa.gov/products/coastal-elevation-models>, <https://vdatum.noaa.gov>, <https://open.canada.ca/data/en/dataset/e6e11b99-f0cc-44f7-f5eb-3b995fb1637e>, <https://www.dcbd.nl/resource/2869>, <https://cdi-bathymetry.seadatanet.org/search>, <https://www.gebco.net/data-products/gridded-bathymetry-data>

The seabed depth at a point, below the datum of the water it lies in, from the finest bathymetry covering it. Every answer names its source and datum. Each piece of data is downloaded once, the first time a point inside it is asked for, and read locally after that.

- **Answers.** The water depth at a dive point, the value a site JSON keeps as `seabed_m` with its datum as `seabed_datum`. Also a check on a coordinate: is the point underwater, and at a divable depth?
- **Which source answers.** The first source in the list below that covers the point, or with `--datum K` the first whose answer is on that datum. A source with no survey at the point passes it on; any other answer with no depth (land, shore) stands. A point with nothing on the datum asked for stops the run, naming what each source gave.
- **Datums.** `MLLW` (NCEI), `CHS` (GSC and the seam), `LAKE` (a lake's own surface), `NONE` (a plain observed depth, in water whose tide sits inside the survey's precision) and `MSL` (GEBCO, never a site's datum). Two tidal datums are different surfaces: a depth on one is never compared with a depth on the other, nor added to a tide above it.
- **No depth.** A point on land, on the shore, inland in water no lake holds, or in a lake whose level cannot be found answers with the reason. Walk the coordinate out and ask again.
- **A site JSON.** `at --file` reads `lat`, `lon` and `seabed_datum`, answers on that datum, and checks `seabed_m` at 0.1 m, exiting non-zero on a difference or a missing `seabed_datum`.
- **A failed download stops the run,** naming what failed and the URL, and leaves no partial file. A hand-ordered dataset that is missing stops the run with the steps to order it and the folder to save it in.

## Sources

Where two overlap, the finer is asked first. Each answer prints the depth below the datum, the source's own figure and the conversion between them, and the tile or grid.

### NCEI coastal DEM

NOAA NCEI's 1/9 arc-second (about 3 m) coastal DEM on NAVD 88, with MLLW from NOAA VDatum's grids. About 930 quarter-degree tiles along the US coasts, lakes included.

- **The data.** `tools/db/depth/ncei/`: the tile list, one GeoTIFF per tile (about 200 MB each, minutes to download), and `lake_levels.json`. Deleting a tile refetches it.
- **The value is the pixel the point falls in,** by the tile's own georeferencing. NCEI's live service answers half a cell south-east, so the two differ by centimetres on a gentle bottom and up to 1.4 m on a steep wall.
- **MLLW, computed locally.** The chain VDatum's own service runs: GEOID18 to NAD83(2011), HTDP to IGS14 at epoch 2026.0, xGEOID20B, then the sub-region's `tss` grid to MSL and `mllw` grid to MLLW. It matches VDatum's service within 2 mm. The answer names the offset and the sub-region.
- **Where it answers.** Where its tiles hold data and a VDatum sub-region holds the point, or inland of the coastline for a lake. At sea past VDatum, the next source answers.
- **Sub-regions.** The one VDatum itself picks: the highest polygon type holding the point, first in VDatum's order on a tie. A sea point in none, in a non-tidal area, or landward of the grids' shoreline stops the run. Where two meet, an empty node takes the neighbouring grid's value, so the offset runs on with no step. A sub-region not on IGS14 stops the run, naming its frame.
- **The VDatum package.** `tools/db/vdatum/` holds the full package as downloaded (`vdatum_all_<date>.zip`, about 3 GB, newest by date read), its sub-region index, and one folder per sub-region extracted on first use. VDatum's page refuses automated clients, so a missing package stops the run with <https://vdatum.noaa.gov/download.php>: save the full package unopened in that folder. Deleting a sub-region's folder extracts it again from a new package.
- **Lakes.** Depth is the lake's level minus the bed elevation. The level is read from the DEM's flat water surface where the survey never reached the bed: a height repeating along 10 of 12 stretches of shore, within 10 m of HydroLAKES' rough level. A lake with none gives no depth. The level is the survey day's, usually within a metre.
- **Where the sea ends.** At OpenStreetMap's coastline, and a lake at its HydroLAKES outline: a point behind a lock or dike is never seabed. Low inland ground joined to a lake (more than 1 m below its level and at or below sea level, inside a levelless lake, or within 100 m of the outline) takes the lake's level, traced on a 6 m grid.
- **`--verify`.** Passes when NCEI's live service answers from the same tile with a value matching one of the nine pixels around the point within 0.01 m.
- **`selftest`.** The MLLW offset at a dozen points against VDatum's service, within 3 mm. Run it after a new VDatum package or a change to `tools/lib/vdatum.py`.

### GSC West Coast DEM

The Geological Survey of Canada's West Coast topo-bathymetric DEM (Open File 8963, Version 2, 2025), 10 m, sea depths below CHS Chart Datum. Covers 47.2° to 56.2° N and 134.8° to 120.9° W: the whole British Columbia coast and shelf, and the adjoining US water, where NCEI answers first.

- **Built from.** CHS multibeam (1 to 5 m) where it exists, interpolated from older soundings and contours between surveys, with regional land and lidar models.
- **The data.** `tools/db/depth/gsc/`: one 7.9 GB BigTIFF and its world file, read out of NRCan's 12.2 GB zip by byte range on first use, its size and CRC checked. A stopped download starts over. Deleting the folder refetches.
- **The value is the pixel the point falls in,** the coordinate projected to BC Albers (EPSG:3005) as NAD83.
- **Datum.** Chart Datum in Canadian water, within 0.01 to 0.30 m of CHS's own Chart Datum bathymetry on flat bottom. In US water it sits on another surface and is a placeholder; the tool holds no boundary line, so a US point is read on `MLLW`.
- **A Canadian point inside NCEI's tiles.** Read with `--datum CHS` (or a `CHS` site JSON), which skips NCEI and answers here, on the tide station's datum. NCEI is also the weaker reading there.
- **Drying ground.** At or above Chart Datum gives no depth, with the drying height. A point in a HydroLAKES lake gives no depth.
- **`--verify`.** Against NRCan's map service over a window a few metres across, matching one of the nine pixels within 0.01 m.
- **`selftest`.** Five coordinates projected to EPSG:3005 against Esri's geometry service, within 1 mm.

### The NCEI to GSC seam

Where NCEI's water ends against the GSC DEM's (the tiles' edge, or a VDatum sub-region's edge), a 100 m band answers on `CHS`: the GSC depth plus the two DEMs' difference at NCEI's nearest edge point, full at the edge and fading to none at the band's end, so the depth runs on with no step.

- **NCEI's depth on Chart Datum.** The edge point's MLLW depth moved by MLLW's height above Chart Datum, from CHS's MLLW figure at the three nearest CHS stations publishing one, by inverse square distance.
- **Where it answers.** Where the GSC DEM answers sea within 100 m outside NCEI's water. Drying ground or land keeps the GSC answer.
- **The answer.** Names the distance past the edge, the edge depth on both datums, the GSC depth at the point and under the edge, and the share added.
- **`selftest`.** Random points 10 m past NCEI's edge, passing within 1.0 m at the median and below the GSC DEM's own step at the median and p90.

### DCBD coastal bathymetry of Bonaire

E. Meesters' 2020 coastal bathymetry of Bonaire and Klein Bonaire (Dutch Caribbean Biodiversity Database), 2 m, a plain observed depth (`NONE`).

- **Coverage.** 12.01° to 12.34° N, 68.44° to 68.19° W, from a few metres off the shoreline to the survey's reach, often 10 to 12 m, 20 m at most. It resolves terrace, sand and reef crest.
- **The data.** `tools/db/depth/dcbd/`: the GeoTIFF (48 MB) out of DCBD's 34 MB zip, CRC checked, `index.json` with the sizes and CRC served, and `wet_mask.bin`, where the grid holds water, rebuilt when the grid changes. Deleting the folder refetches.
- **The value is the pixel the point falls in,** projected to UTM 19N (EPSG:32619), with the shallowest and deepest pixel within 10 m as the relief around it.
- **Datum.** None stated; the shoreline sits at zero, and the island's tide of about 30 cm is inside the grid's precision.
- **No data at a pixel.** Names the nearest pixel with data within 100 m, its distance, bearing and depth. A small gap between the grid's water (pixels within 30 m on opposite sides, no empty angle of 180° or more) is filled by inverse square distance, at sea and where the 2019 survey holds no cell.
- **`--verify`.** The grid is served as a file: one byte range request reads the live zip's directory and passes when the sizes and CRC match `index.json`.
- **`selftest`.** Five coordinates projected to EPSG:32619 against Esri's geometry service, within 1 mm.

### Royal Netherlands Navy survey of Bonaire, 2019

The Navy Hydrographic Service's November 2019 multibeam survey of Bonaire's leeward coast, south tip and southern east coast (`HY191121-22-23-24`), a 20 m grid of mean depths below LAT, aligned to DCBD and answering on `NONE`. CC BY 4.0: every answer credits the Hydrographic Service and SeaDataNet.

- **Coverage.** About 1 to 230 m: the whole wall and slope below it along the southern leeward coast, a strip to about 30 m along the northern leeward coast, the east coast wall to about 12.16° N, and the east side of Klein Bonaire.
- **Where it answers.** Where DCBD holds no data. A DCBD pixel at or above the surface stays DCBD's.
- **The data.** `tools/db/depth/nlhs/`: SeaDataNet's order zip (`order_<number>_unrestricted.zip`) or the text file inside it, newest version read, and `offset.json`. SeaDataNet serves it behind a free login and order: order it unrestricted at <https://cdi-bathymetry.seadatanet.org/search>, ready in minutes.
- **The value.** Bilinear between the four 20 m cell centres around the point, or the cell it falls in at the edge, with the shallowest and deepest cell within 20 m.
- **Gaps between swaths.** A point with finer data within 100 m in three of four quadrants takes the survey's cells within 100 m by inverse square distance, and says so. The strip between shore and survey is no gap.
- **Aligned to DCBD.** On flat bottom it reads 2.2 m shallower than DCBD, so every depth moves by the median difference over cells flat in both (within 3 m across, no deeper than 22 m). The answer prints the offset, its cell count and spread; it is measured again whenever either file changes.
- **`--verify`.** No live service: prints the version held and the record to compare by hand, <https://cdi-bathymetry.seadatanet.org/report/edmo/574/hy191121-22-23-24>, and reads NOT CHECKED.
- **`selftest`.** Every sounding on a 20 m cell centre within 5 cm, read back equal to itself.

### Royal Netherlands Navy soundings of Bonaire, 1970 to 1972

Five single-beam surveys digitized from fair sheets (`HY1024lm1(digi)`, `HY1024lm2(digi)`, `HY1024lm6(digi)`, `HY1024lm7(digi)`, `HY1026lm11(digi)`), 8,518 soundings below LAT on tracks a few hundred metres apart, from 1 to 2,600 m, read as published on `NONE` (within 0.13 m of DCBD on flat bottom). CC BY 4.0, credited the same way. A rough depth beyond diving limits: a sounding predicted from its neighbours is 38% off at the median.

- **The data.** In `tools/db/depth/nlhs/` beside the 2019 survey, ordered the same way.
- **Where it answers.** At sea where neither finer survey holds data: seaward of their edge, a notch in it, or a patch they left unsurveyed (their data within 300 m in three of four quadrants). Water behind the finer surveys, a lagoon or wetland the open sea reaches only through them or over land, takes no depth (`behind.bin`, a 25 m flood fill rebuilt when a survey, the DCBD grid or the coastline changes).
- **The value.** Inverse square distance from the 8 nearest soundings within 1.5 km, where the point lies within 500 m of a sounding or with no empty angle of 180° or more around it. Inside the soundings' coverage (`enclosed.bin`, a 50 m grid built the same way) water ringed by covered cells, or a strip under 200 m wide, takes the 8 nearest however far. Past the last track it gives no depth. Every answer names the distance to the nearest sounding.
- **`--verify`.** Prints the versions held and reads NOT CHECKED.
- **`selftest`.** Every sounding read back at its own position, with the leave-one-out spread.

### Bonaire's shore strip

The water between OpenStreetMap's coastline and the finer surveys' first pixel, within 60 m across: depth runs linearly from zero at the coastline to the finer surveys' depth at their nearest edge point, on `NONE`. It answers before the 1970s soundings. Water behind the finer surveys three 25 m cells wide or more takes no depth from it. The answer names both distances and the edge depth. It is a shape, not a survey: a shore dropping at the waterline reads shallower than it is.

### The Bonaire seams

Between Bonaire's sources, finest first, each band answers the coarser source's depth plus the two's difference at the finer edge point, full at the edge and fading to none at the band's end, so a depth line crosses the join with no step.

- **DCBD to the 2019 survey.** 40 m. DCBD's edge on the wall sits at the lip of the drop-off, so the steep drop drawn there is the wall itself.
- **To the 1970s soundings.** 100 m past the nearer finer survey's edge.
- **The 1970s soundings to GEBCO.** 500 m past the soundings' coverage, on `NONE`; GEBCO past it on `MSL`.
- **The answer.** Names the distance past the edge, the edge depth, the coarser depth at the point and under the edge, and the share added.
- **`selftest`.** The step a short way past the edge (2 m, 5 m and 50 m), within a steep wall's drop at the median (2.5 m, 6 m and 15 m) and below the coarser source alone at the median and p90.

### GEBCO global grid

GEBCO_2026, 15 arc-seconds (about 460 m), elevations above mean sea level (`MSL`), with its Type Identifier (TID) grid. Public domain; every answer carries GEBCO's acknowledgement: GEBCO Compilation Group (2026) GEBCO 2026 Grid (doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa). Not for navigation.

- **Coverage.** Every ocean, last in the list: it answers at sea only where no finer source does.
- **The data.** `tools/db/depth/gebco/`: `grid.json` and one folder per one-degree cell (`elevation.asc`, `tid.asc`, `meta.json`, about 1 MB), cut by GEBCO's download service on first use with no login or contact address. Deleting the folder takes the newest grid.
- **The value.** Bilinear between four wet cell centres, or the cell's own value where any of the four is dry. Each answer names the TID: measured, indirect (satellite gravity, interpolated, contours) or unknown. Gravity-predicted cells can sit hundreds of metres off.
- **Rough.** How deep the open ocean is out there, never a dive figure.
- **`--verify`.** Cuts a small box again and compares every cell, elevation and TID, failing when the service now serves a newer grid.
- **`selftest`.** Every cell read back at its centres, and every TID code one GEBCO documents.

## Before relying on it

- **A bathymetry is a model of the bottom,** blended from surveys of different ages and densities. A wall or pinnacle smaller than a few pixels is smoothed. Good to a metre or two at most sites.
- **Data goes stale silently.** `--verify` compares with the live source at the point; run it when a depth matters more than usual.
- **A `--verify` failure is a stop.** Report it and wait. To refetch: NCEI, delete the tile and tile list; GSC, DCBD or GEBCO, delete its folder (or a GEBCO cell's); the Navy's surveys, delete the zip and order again. Run it again, and report it if it still fails.

## Adding a source

A class in `tools/lib/depth.py`'s `SOURCES`: name and coverage, whether it covers a point, the depth below the water's datum with the reading behind it and the datum's `key` from `tools/lib/datums.py`, an area download, a live check, and a self-test, plus a section above. The finer source goes first in the list.

## `tools/depth.py`

Standard library only.

```sh
python3 tools/depth.py at <lat> <lon>                                  # depth below the water's datum, and the source
python3 tools/depth.py at <lat> <lon> --datum CHS                      # the depth on one datum
python3 tools/depth.py at <lat> <lon> --verify                         # also compare with the source's live service
python3 tools/depth.py at --file <path/to/slug.json>                   # a site JSON's point, on its datum, checked against seabed_m
python3 tools/depth.py transect <lat1> <lon1> <lat2> <lon2> --step 10  # the depth every 10 m along a line
python3 tools/depth.py fetch <S> <W> <N> <E> [<S> <W> <N> <E> ...]     # every source's data touching the boxes
python3 tools/depth.py selftest                                        # each source's own checks
```

`transect` answers each point as `at` does, every `--step` metres (default 10), and takes `--datum`. `fetch` caches for offline work, six downloads at a time (`--workers`), skipping what is cached so a stopped run resumes. NCEI tiles run about 200 MB each, the GSC DEM 7.3 GB, the DCBD grid 34 MB. `tool-config.jsonc`'s top-level `user_agent_email` sets the contact address in a download's User-Agent.
