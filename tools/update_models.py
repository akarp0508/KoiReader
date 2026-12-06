#!/usr/bin/env python3
"""Brings the CAD models up to date with the board.

Usage: python3 tools/update_models.py

1. exports the board from KiCad as a STEP file (mech/hardware/board.step), with the
   origin at the board's lower left corner, as the case and assembly expect it,
2. rebuilds mech/hardware/board.sc from that STEP file,
3. updates the links in mech/koireader_assembly.sc (case, board, screen, battery, screws).

KICAD_CLI and SOLIDCRAFT_CLI pick the programs to use. Close the designs in the
SolidCraft window first (or save them and reopen afterwards): this writes the
files on disk and a design that stays open would hold the old copy.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOARD = ROOT / "boards/koireader/koireader.kicad_pcb"
HARDWARE = ROOT / "mech/hardware"
ASSEMBLY = ROOT / "mech/koireader_assembly.sc"
# KiCad's page origin of the board's lower left corner (x, y in mm); the unit must be given
ORIGIN = "100x107mm"


def kicad_cli():
    return os.environ.get("KICAD_CLI") or os.environ.get("BACKPLANE_KICAD_CLI") or "kicad-cli"


def solidcraft_cli():
    found = os.environ.get("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli")
    if not found:
        # NixOS does not put the command line tool on PATH
        import glob
        installed = glob.glob("/nix/store/*solidcraft*extracted/usr/bin/solidcraft-cli")
        found = max(installed, key=os.path.getmtime, default=None)
    if not found:
        sys.exit("solidcraft-cli not found: set SOLIDCRAFT_CLI")
    return found


def run(*command):
    result = subprocess.run([str(part) for part in command], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"failed: {command[0]}\n{result.stderr[-2000:]}")


def run_script(commands, design, save):
    with tempfile.TemporaryDirectory() as temp:
        script = Path(temp) / "script.json"
        script.write_text(json.dumps(commands))
        run(solidcraft_cli(), "run", script, "--in", design, "--save", save, "--quiet")


def main():
    step = HARDWARE / "board.step"
    run(kicad_cli(), "pcb", "export", "step", "--user-origin=" + ORIGIN, "--subst-models",
        "--force", "-o", step, BOARD)
    print("mech/hardware/board.step")
    run_script([], step, HARDWARE / "board.sc")
    print("mech/hardware/board.sc")
    run_script([{"command": "component.update_links"}], ASSEMBLY, ASSEMBLY)
    print("mech/koireader_assembly.sc")


if __name__ == "__main__":
    main()
