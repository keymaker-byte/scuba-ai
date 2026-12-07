# Logbook (dives done, from every dive log on this machine)

The diver's own dives, read from every dive log source set up on this machine through one set of commands, each turned into one common, metric dive record. Every source is read-only: the app that keeps a log owns its file.

- **What it holds.** Per-dive aggregates (max depth, temperature, gas, visibility, current, site) and the full profile (depth and the rest every few seconds), which places the deepest point, the turn and the ascent on the clock. The free-text notes hold the hazards and the diver's own state ("anxiety again… down current"): read them. A visibility or current rating is weak alone and trustworthy only in aggregate.
- **Naming a dive.** By its source's own number, `469`, or `<source>:<number>`, `subsurface:469`, which tells two sources' dives apart. Any other selector is text matched against the date, site name and region, and tags; several matches are listed.
- **One record.** Every value metric (metres, bar, litres, kilograms, celsius), whatever units the log holds. Ratings on one 1 to 5 scale, worst first: visibility poor to excellent, current strong to slack, wavesize, surge and chill severe to calm or none.
- **Times are local.** A dive's start is its computer's local clock, with no zone; a sample's time is seconds into the dive, and its clock time the start plus that offset.
- **A snapshot.** A log reads as last saved: newer dives or notes are missing until the next save, never wrong.
- **Sources set up here.** A source is read when its section in `tool-config.jsonc`'s `logbook` names a log that exists; the rest are left out. `--source KEY` reads one alone and stops with what it lacks when it is not set up. None set up stops the run, naming what each needs.
- **A failed read stops the run,** naming what failed and the file.

## Sources

### Subsurface

Subsurface's saved logbook, at `logbook.subsurface.file` in `tool-config.jsonc` or the `SUBSURFACE_XML` environment variable, which takes its place.

- **Format.** Subsurface native XML (`.ssrf` too), every value carrying its unit inline (`depth='23.1 m'`, `pressure0='219.67 bar'`), converted off its suffix.
- **Sites.** The name holds the site alone; its location sits in the site's notes, and country, state and ocean in its georeference entries. The tool joins them into the region.
- **Ratings.** Subsurface's own 1 to 5 scales.
- **Shared with the app.** A run caught mid-save stops with a parse error and runs again once the app is closed.
- **The code.** `tools/lib/subsurface.py`.

## Adding a source

A class in `tools/lib/<name>.py`, listed in `tools/lib/logbook.py`'s `sources()`, implementing the interface and `Dive` record written at the top of that file: its key and name, whether it is set up, and every dive as a metric `Dive` on the 1 to 5 scale. Its settings go in `logbook.<key>` of `tool-config.jsonc` and `tool-config_template.jsonc`, and it takes a section above.

## `tools/logbook.py`

Standard library only.

```sh
python3 tools/logbook.py list [--site S] [--since D] [--limit N]   # recent dives, one line each
python3 tools/logbook.py show SELECTOR                             # one dive: aggregates, ratings, marks, notes
python3 tools/logbook.py profile SELECTOR [--csv]                  # one dive: the per-sample series
python3 tools/logbook.py show subsurface:469                       # a dive named with its source
python3 tools/logbook.py list --source subsurface                  # one source alone
```

`list --site` matches the site's name and region, and with several sources names each dive's. `show` gives the aggregates, SAC, OTU and CNS where logged, ratings, buddy and divemaster, region, each cylinder's gas and gas changes, whatever else the computer logged, in-dive marks, and the notes. `profile` stamps each sample with its clock time.
