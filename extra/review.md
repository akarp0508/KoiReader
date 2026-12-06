# KoiReader design review: board, case and repo

Date: 2026-12-06. State: `master` at the merge of PR #1 (redesigned board, synced case, build tools).
It replaces the earlier review of 2026-12-04, whose block-by-block schematic notes are in the git history (the circuit has not changed since). The schematic was found correct then and ERC is still clean.

## Checks run

| Check | Result |
|---|---|
| ERC, all severities | 0 |
| DRC with schematic parity, all severities | 0 errors, 0 unconnected, 0 parity. 5 warnings, all cosmetic: the J1 silkscreen crosses the board edge (2), and the glue-area outline on B.Silkscreen is clipped by J1's shield pads (3) |
| BOM against the fab's stock (live, 2026-12-06) | 33 of 33 lines in stock, all allow economic assembly. 8 extended parts (loading fee), as before. Lowest stock: USBLC6-2SC6 (3,959) |
| Assembly interference (case, board, screen, battery, screws) | no real overlaps. Expected contacts only: screws cutting into the posts, display cables in their connectors, the screen film touching the front face by 0.01 mm |
| `tools/build.sh` | runs end to end |

## Open issues and decisions

1. **USB-C shield legs in the glue area.** The four through-hole legs of J1 are inside the display glue area (roughly board x 81 to 86, y 32 to 41), and the glue outline on B.Silkscreen crosses them. Judged minor: the glue goes around them.
2. **USB-C shell is 0.145 mm from the display glass** (0.33 mm from the case walls). The glue is not a problem; the case can be adjusted if the shell touches the glass.
3. **Battery sits 0.09 mm under the board.** Nothing in its outline is taller than that gap. The wire pads J2 and J3 are 3 mm outside the outline; there is free room over the microcontroller to route the wires.
4. **Long, thin nets.** `+1V1` is 67 mm of 0.2 mm track (digital core supply, 6 vias), `/PWR_EN` 143 mm, `/BTN_UNLOCK` 90 mm, `/RUN` 41 mm, the booster switch node about 18 mm. All are low current or slow; they are the first places to look if the board misbehaves. Left as it is. If `+1V1` ever needs it, widening it to 0.35 mm where there is room is the cheap fix.
5. **Case lip next to the USB-C.** The old design stopped the lip 3 mm short of the USB-C shell. The new opening cuts the lip only where the opening is, so it ends about 0.3 mm from the shell. To be reviewed on the case.
6. **SolidCraft file format.** The files are saved as format 76 but the command line tool reads up to 75. Reading works with a warning, but a feature saved in the newer form once failed to load. If `tools/build.sh` reports "Not read: feature", update the command line tool to match the app.
7. **STL of the back half** is exported as modelled (outer face down, Z from -9.6 to -3), not laid on Z = 0, because that face cannot be marked as a print face.
8. **To check on real hardware:** frontlight resistor value, crystal start-up (firmware multiplier), battery wire side. Nothing protects against swapped battery wires.

## Fixed in this review

- README: USB-C position, tools section and build steps (`tools/build.sh`, `build/stl/`).
- `extra/review.md`: replaced by this review.
- `.backplane/intent.md` (local notes): USB-C edge, unlock position, battery pads, screws without inserts, button positions.
- Earlier today: `tools/fab_corrections.csv` got the via-window RP2040 footprint, so the fab placement file builds.

## Repo state

- `master` and GitHub match. Local leftovers: branches `board-redesign`, `board-redesign-clean`, `board-redesign-backup`, `master-backup` (none needed after the merge, except the two backups if the old history matters).
- Untracked on disk and ignored: `build/`, `.bak` files in `mech/`, three `_restore_backup_*` folders in `boards/koireader/`. The backup folders can be deleted.
- Backplane still adds "design:" and "snapshot" commits unless its "Keep Backplane's commits off my branch" setting is on for this project.
