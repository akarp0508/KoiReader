# Tools

Run from the repository root. Both need a `kicad-cli` new enough to open the
project; set `KICAD_CLI` if the one on `PATH` is older.

| Command | What it does |
|---|---|
| `tools/export_fab.sh` | writes the gerbers, BOM and placement files to `build/fab/` |
| `python3 tools/render.py` | redraws the pictures in `docs/`; add `board` or `case` to do only one |

- The case pictures also need `solidcraft-cli` (`SOLIDCRAFT_CLI`).
- Save your designs before running either tool.
- After renaming or adding parts in the assembly, update `explode_script()` in
  `render.py`.
- `fab_corrections.csv` lines up each footprint with the fab's zero angle and
  centre. After adding a new footprint, measure it with
  `python3 -I tools/fab_align.py <folder with the fab's .kicad_mod files>`.
