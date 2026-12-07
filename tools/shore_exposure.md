# Shore exposure (orientation and wind fetch)

<https://osmdata.openstreetmap.de/data/land-polygons.html>, <https://www.hydrosheds.org/products/hydrolakes>

Which way a dive site's shore faces, and how far wind travels over open water to reach it from each of 16 compass directions, classed by how badly each wind direction affects the site. It reads OpenStreetMap's coastline for the sea and HydroLAKES for lakes, both downloaded once and read locally, with one method at any coordinate worldwide.

- **Sea shoreline.** OpenStreetMap's land polygons from osmdata.openstreetmap.de, rebuilt daily: a ~900 MB download unpacked into `tools/db/land_polygons/` (1.2 GB). The polygons are cut on a roughly 1° grid through land, so a cut never stands between a site and open water.
- **Lake shoreline.** HydroLAKES (HydroSHEDS, CC BY 4.0), every lake of 10 ha or more, islands as holes: a ~820 MB download unpacked into `tools/db/hydrolakes/` (1.4 GB). A coordinate the land polygons call land is looked up there, and the lake's id, area and name (where carried) are reported. Its ~30 m outlines add a few degrees of noise to a facing. A point on land in no lake stops the run: walk it toward the water.
- **Downloads.** The first sea run and the first lake run each take a few minutes; every run after reads locally in under a second. Deleting a folder fetches the current edition.
- **Faces.** The seaward direction of the shore: the mean normal of the shoreline within `shore_span_m` of the nearest shore point, turned toward the water. At a point or bay mouth it averages the curve, so read it with the fetch table. The dive area shore facing is for the shore nearest the dive area; with `--entry`, the entry shore facing is for the shore the entry faces, and sets the onshore column. Across a channel the two face opposite ways.
- **Swim out.** With `--entry`, the bearing and distance from entry to dive area, and its angle off the entry facing. A large angle means a swim along the shore, or a dive area off a point.
- **Fetch.** The distance along each bearing to the first mapped shoreline, capped at `max_fetch_km`; a capped reading means open water as far as fetch matters. Measured in straight lines, so along a winding valley lake, where wind follows the bends, it reads short.
- **Relation.** Onshore within 67.5° of the entry facing (the dive area facing at a boat site), cross-shore to 112.5°, offshore beyond.
- **Class.** By relation and fetch, from fetch-limited wind wave growth (JONSWAP): at a no-go wind speed, 1 km of fetch builds ripples and 5 km real chop. Swell is outside it. Short fetch and Mixed stand on one rung.

  | Relation | Fetch | Class |
  |---|---|---|
  | Onshore | 5 km or more | Bad |
  | Onshore | 1 to 5 km | Short fetch |
  | Onshore | Under 1 km | Fine |
  | Cross-shore | 5 km or more | Mixed |
  | Cross-shore | Under 5 km | Fine |
  | Offshore | Any | Fine |

- **Raised by local knowledge.** `--raise SECTOR=CLASS` moves a direction up a class, never down (Fine to Short fetch, Mixed or Bad; Short fetch or Mixed to Bad); a raise to the measured class or below stops the run. `--calm-only` classes every direction Bad. Both are kept and reapplied on every later extract until replaced by new ones or dropped with `--no-raise`. A raise a new shoreline makes moot is reported and kept.
- **Sectors.** Adjacent directions of one class joined, named clockwise end to end (`SW-WNW`, `N`); all 16 read `N-NNW`.
- **Shoreline only.** Terrain is outside it: a high bluff blocking an offshore wind, or a narrows funnelling one, reads as a flat shore. Small rocks, piers and breakwaters are mapped unevenly.

## The site JSON

`extract --site` reads `lat` and `lon`, the dive area, and writes `wind`:

- **`extract_point`.** The dive area `lat` and `lon`, the `entry` (`null` for a boat site), the `shore_span_m` and `max_fetch_km` used, and the date `extracted`.
- **`shoreline`.** The land polygons, or the HydroLAKES lake by name and id.
- **`dive_area_faces` and `entry_faces`.** The two facings in degrees true; `entry_faces` is `null` for a boat site.
- **`swim_out`.** `bearing`, `distance_m` and `off_entry_faces`; `null` for a boat site.
- **`fetch`.** The 16 points clockwise from north, each with its `from` point, `bearing`, `fetch_km`, `capped`, `relation` (`onshore`, `cross-shore`, `offshore`) and `class` (`bad`, `short`, `mixed`, `fine`) after any raise.
- **`calm_only` and `raised`.** Whether every direction is Bad, and each raised point with its class.
- **`sectors`.** The `bad`, `short`, `mixed` and `fine` sectors, each a list in compass shorthand.

A shore site's first extract names its entry with `--entry`, a boat site's with `--boat`. After that, `extract --site` alone reuses the recorded entry and raises, so a batch re-extracts in one call. Every site is measured before any is written, so a refused one leaves nothing changed. Extract again when the coordinate or entry changes, and after a fresh shoreline download.

## `tools/shore_exposure.py`

Standard library only.

```sh
python3 tools/shore_exposure.py extract --site <path/to/slug.json> --entry <entry lat> <entry lon>   # shore site: write its wind section
python3 tools/shore_exposure.py extract --site <path/to/slug.json> --boat                            # boat site
python3 tools/shore_exposure.py extract --site <path/to/slug.json> --raise N=bad --raise S-SW=bad     # directions moved up a class
python3 tools/shore_exposure.py extract --site <path/to/slug.json> --calm-only                       # a site dived only in calm
python3 tools/shore_exposure.py extract --site <path/to/slug.json> [<path> ...]                      # again, at each recorded entry
python3 tools/shore_exposure.py at <dive lat> <dive lon> --entry <entry lat> <entry lon>             # any coordinate, shore
python3 tools/shore_exposure.py at <dive lat> <dive lon>                                             # any coordinate, boat
python3 tools/shore_exposure.py at <dive lat> <dive lon> --entry <entry lat> <entry lon> --json      # the same as JSON
```

`at` reads any coordinate, for walking a point before it goes in a JSON; a bare coordinate reads as `at`. It prints the shoreline source, the nearest shore's distance and bearing, the facings, the swim out, and for each of the 16 points its fetch, relation and measured class, before any raise. Bearings are degrees true; a fetch row is labelled by the direction the wind blows from.

`tool-config.jsonc` keys: `max_fetch_km` (30) and `shore_span_m` (250), overridden per run by `--max-fetch` and `--shore-span`; the top-level `user_agent_email` sets the contact address for a dataset download.
