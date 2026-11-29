# Logbook (dives done, from every dive log on this machine)

The diver's own dives, read from every dive log source set up on this machine through one set of commands, each source turned into one common dive record, so a site file and a plan read one tool whatever app keeps the log. Every source is read-only: the app that keeps a log owns its file, and this tool never writes it.

What any dive log is for: user-specific experience, a site's depth range, gas consumption, water temperature, viz by season, hazards hit, and how the current actually ran on dives done. Two levels live in it. The per-dive aggregates (max depth, temperature, gas, visibility, current, the site) answer the daily questions; the full profile (depth and the rest, sampled every few seconds) places the deepest point, the turn and the ascent on the clock, which is what an ascent-behaviour read needs. Read the free-text notes: notes are where *"anxiety again… down current"* lives, the thing that could actually hurt you, and the hazards are in the prose. Weight the subjective fields carefully; a visibility or current value is weak on its own, trustworthy only in aggregate.

- **Use it for.** Writing a site: the site's dives, matched by name and logged position. Planning a dive: the site's earlier dives, their depths, notes, hazards hit and how the current ran.
- **Naming a dive.** A dive is named by its source's own dive number, `469`, or as `<source>:<number>`, `subsurface:469`, which every command accepts and which tells two sources' dives of one number apart. Any other selector is text matched against the date, the site's name and region, and the tags; a selector matching several dives lists them.
- **One record for every source.** Every value is metric, converted from whatever units the log holds: metres, bar, litres, kilograms, celsius. The condition ratings sit on one scale of 1 to 5, the worst first: visibility 1 poor to 5 excellent, current 1 strong to 5 slack, and wavesize, surge and chill 1 severe to 5 calm or none.
- **Times are local.** A dive's start is the local clock time its computer logged, with no zone. A sample's time is seconds into the dive, and its clock time the start plus that offset.
- **A snapshot.** A log is read as it was last saved, so recent dives, or notes added since, are missing until the next save, never wrong.
- **Sources set up on this machine.** A source is read when its section in `tool-config.jsonc`'s `logbook` names a log that exists here; every other source is left out. `--source KEY` reads one source alone and stops with what it lacks when it is not set up. No source set up stops the run, naming what each one needs.
- **A failed read stops the run.** A log that cannot be read or parsed ends the run with what failed and the file.

## Sources

### Subsurface

Subsurface's saved logbook, its path set in `logbook.subsurface.file` in `tool-config.jsonc`, or by the `SUBSURFACE_XML` environment variable, which takes its place.

- **Format.** Subsurface native XML (`program='subsurface'`), also saved as `.ssrf`. Every value carries its unit inline (`depth='23.1 m'`, `pressure0='219.67 bar'`, `size='9.67 l'`), so each is converted off its suffix to metric, whatever units the app displays.
- **Sites.** The name holds the site alone, the location (e.g. "Howe Sound") lives in the site's notes, and country, state and ocean live in its georeference entries. The tool joins them into the site's region.
- **Ratings.** Subsurface's own 1 to 5 scales are the tool's.
- **Shared with the app.** Subsurface rewrites the file on save; a run caught mid-save stops with a parse error, and runs again once the app is closed.
- **The code.** `tools/lib/subsurface.py`.

## Adding a source

A source is a class in `tools/lib/<name>.py`, listed in `tools/lib/logbook.py`'s `sources()`, with its key and name, whether it is set up on this machine, and every dive in its log as a `Dive`, each value metric and each rating on the tool's 1 to 5 scale; the interface and the `Dive` record are written out at the top of `tools/lib/logbook.py`. Its settings go in their own subsection, `logbook.<key>`, of `tool-config.jsonc` and `tool-config_template.jsonc`, and it takes a section above.

## `tools/logbook.py`

Standard library only.

```sh
python3 tools/logbook.py list [--site S] [--since D] [--limit N]   # recent dives, one line each
python3 tools/logbook.py show SELECTOR                             # one dive: aggregates, ratings, marks, notes
python3 tools/logbook.py profile SELECTOR [--csv]                  # one dive: the per-sample series
python3 tools/logbook.py show subsurface:469                       # a dive named with its source
python3 tools/logbook.py list --source subsurface                  # one source alone
```

`list --site` matches the site's name and region. `show` gives the aggregates, the SAC, OTU and CNS where the log holds them, the condition ratings, the buddy and divemaster, the site's region, the gas of each cylinder, gas changes on multi-cylinder dives, whatever else the computer logged, any in-dive marks, and the notes. `profile` stamps each sample with its clock time. With more than one source set up, `list` names each dive with its source.
