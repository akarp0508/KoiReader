# Tools

Run from the repository root. Both need a `kicad-cli` new enough to open the
project; set `KICAD_CLI` if the one on `PATH` is older.

| Command | What it does |
|---|---|
| `tools/build.sh` | runs everything below in order: ERC and DRC, CAD models, STLs, fab files, pictures (`--check` stops after ERC and DRC) |
| `python3 tools/update_models.py` | exports the board STEP, rebuilds `mech/hardware/board.sc` and updates the assembly links |
| `python3 tools/export_stl.py` | writes one STL per printed part (both case halves, four button caps) to `build/stl/` |
| `tools/export_fab.sh` | writes the gerbers, BOM and placement files to `build/fab/` |
| `python3 tools/render.py` | redraws the pictures in `docs/`; add `board` or `case` to do only one |

- The CAD steps and the case pictures also need `solidcraft-cli` (`SOLIDCRAFT_CLI`).
- `update_models.py` and `build.sh` write the files in `mech/`: close the case and assembly in the SolidCraft window first, or the open copy keeps the old version.
- The STLs lie flat on Z = 0 on the face listed in `PRINT_FACES` in `export_stl.py`; the back half is exported as modelled (outer face down).
- Save your designs before running either tool.
- After renaming or adding parts in the assembly, update `explode_script()` in
  `render.py`.
- `fab_corrections.csv` lines up each footprint with the fab's zero angle and
  centre. After adding a new footprint, measure it with
  `python3 -I tools/fab_align.py <folder with the fab's .kicad_mod files>`.
