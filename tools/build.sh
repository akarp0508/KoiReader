#!/usr/bin/env bash
# Builds everything: CAD models, STLs, fab files and the pictures in docs/.
# Usage: tools/build.sh [--check]
#   --check  only run ERC and DRC on the board and stop
# KICAD_CLI and SOLIDCRAFT_CLI pick the programs to use. Save your designs first and
# close the case and assembly in the SolidCraft window: the build writes those files.
set -euo pipefail
cd "$(dirname "$0")/.."
k=${KICAD_CLI:-${BACKPLANE_KICAD_CLI:-kicad-cli}}; b=boards/koireader/koireader

step() { printf '\n== %s\n' "$1"; }

step "Checks: ERC and DRC (must have no violations)"
$k sch erc --severity-error --exit-code-violations -o /dev/null $b.kicad_sch
$k pcb drc --severity-error --exit-code-violations --schematic-parity -o /dev/null $b.kicad_pcb
[ "${1:-}" = "--check" ] && exit 0

step "CAD models: board STEP, board.sc, assembly links"
python3 tools/update_models.py
step "STLs"
python3 tools/export_stl.py
step "Fab files"
tools/export_fab.sh
step "Pictures"
python3 tools/render.py
printf '\nDone: build/stl/, build/fab/ and docs/ are up to date.\n'
