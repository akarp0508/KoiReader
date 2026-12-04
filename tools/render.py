#!/usr/bin/env python3
"""Renders the pictures in docs/ from the current models.

Usage: python3 tools/render.py [board] [case]      (no argument: both)

KICAD_CLI and SOLIDCRAFT_CLI pick the programs to use. Save your designs first:
the renders are made from the files on disk. The case is rendered from a
temporary copy of mech/, so the models are never changed.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BOARD = ROOT / "boards/koireader/koireader.kicad_pcb"
ASSEMBLY = "koireader_assembly.sc"
PLACES = ["bottom left", "bottom right", "top left", "top right"]


def kicad_cli():
    return os.environ.get("KICAD_CLI") or os.environ.get("BACKPLANE_KICAD_CLI") or "kicad-cli"


def solidcraft_cli():
    found = os.environ.get("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli")
    if not found:
        # NixOS does not put the command line tool on PATH
        installed = glob.glob("/nix/store/*solidcraft*extracted/usr/bin/solidcraft-cli")
        found = max(installed, key=os.path.getmtime, default=None)
    if not found:
        sys.exit("solidcraft-cli not found: set SOLIDCRAFT_CLI")
    return found


def run(*command, cwd=None):
    result = subprocess.run([str(part) for part in command], cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"failed: {command[0]}\n{result.stderr[-2000:]}")


def render_board():
    for side in ["top", "bottom"]:
        run(kicad_cli(), "pcb", "render", "--side", side, "--width", 1768, "--height", 984,
            "-o", DOCS / f"board-{side}.png", BOARD)
        print(f"docs/board-{side}.png")


def snapshot(design, name, size, camera, folder):
    run(solidcraft_cli(), "snapshot", design, "--out", DOCS / name,
        "--width", size[0], "--height", size[1], "--camera", json.dumps(camera),
        "--transparent", "--no-grid", "--no-axes", "--quality", "fine", cwd=folder)
    print(f"docs/{name}")


def explode_script():
    """SolidCraft commands that pull the assembly apart along the viewing axis (Z)."""
    steps = []

    def step(command, **params):
        steps.append({"command": command, "params": params})

    def move_part(occurrence, z):
        step("occurrence.move", occurrence=occurrence, space="world", translate=[0, 0, z], capture=True)

    # joints would pull the parts back together
    for joint in ["case to board"] + [f"{kind} {place}" for kind in ["screw", "insert"] for place in PLACES]:
        step("joint.delete", joint=joint)
    step("component.break_link", component="case")  # so its bodies can move one by one
    step("occurrence.ground", occurrence="board:1", grounded=False)

    move_part("screen:1", 16)
    move_part("battery:1", -18)
    for place in PLACES:
        move_part(f"screw {place}:1", 52)
        move_part(f"insert {place}:1", -24)
    for bodies, offset in [(["case_front"], [0, 0, 36]),
                           (["case_back"], [0, 0, -38]),
                           (["button_a", "button_b", "button_c"], [0, -12, 0]),
                           (["unlock_button"], [0, 12, 0])]:
        step("solid.move", bodies=bodies, translate=offset)
    return steps


def render_case():
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "mech"
        shutil.copytree(ROOT / "mech", folder, ignore=shutil.ignore_patterns(".~*", "*.bak", "*.step"))
        snapshot(ASSEMBLY, "reader-front.png", (1600, 1000),
                 {"target": [44, 23, -5], "yaw": -0.38, "pitch": 0.8, "distance": 175, "fov": 0.5}, folder)
        (folder / "explode.json").write_text(json.dumps(explode_script()))
        run(solidcraft_cli(), "run", "explode.json", "--in", ASSEMBLY, "--save", "exploded.sc",
            "--quiet", cwd=folder)
        snapshot("exploded.sc", "reader-exploded.png", (1400, 1300),
                 {"target": [44, 23, 3], "yaw": -0.75, "pitch": 0.38, "distance": 300, "fov": 0.5}, folder)


if __name__ == "__main__":
    renderers = {"board": render_board, "case": render_case}
    wanted = sys.argv[1:] or list(renderers)
    if any(name not in renderers for name in wanted):
        sys.exit(__doc__)
    for name in wanted:
        renderers[name]()
