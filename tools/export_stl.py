#!/usr/bin/env python3
"""Writes one STL per printed part of the case to build/stl/.

Usage: python3 tools/export_stl.py

SOLIDCRAFT_CLI picks the SolidCraft command line tool. Save your designs first:
the STLs are made from the files on disk.

Each body in PRINT_FACES is laid on the face picked there (a point on the face),
so it sits flat on Z = 0: the front half on its outer face, the button caps on
their bottom face. The back half is exported as modelled, which already is its
print orientation (outer face down); its face cannot be picked as a print face.
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "mech/koireader_case.sc"
OUT = ROOT / "build/stl"
# body -> a point on the face it is printed on (mm, model coordinates)
PRINT_FACES = {
    "case_front": [-41, 0, 1],
    "button_a": [-22.2672, -24.1352, -5.8],
    "button_b": [2.4828, -24.1352, -5.8],
    "button_c": [26.4828, -24.1352, -5.8],
    "unlock_button": [23, 23, -5.8],
}
PARTS = ["case_front", "case_back", "button_a", "button_b", "button_c", "unlock_button"]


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


def stl_height(path):
    """Lowest and highest Z of a binary STL."""
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    zs = [struct.unpack_from("<f", data, 84 + 50 * i + 12 + 8 + 12 * v)[0]
          for i in range(count) for v in range(3)]
    return min(zs), max(zs)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    script = [{"command": "body.print_face", "params": {"body": body, "point": point}}
              for body, point in PRINT_FACES.items()]
    script += [{"command": "file.export_stl",
                "params": {"path": str(OUT / f"{part}.stl"), "bodies": [part],
                           "lay_on_print_faces": True, "quality": "fine"}}
               for part in PARTS]
    with tempfile.TemporaryDirectory() as temp:
        script_file = Path(temp) / "export.json"
        script_file.write_text(json.dumps(script))
        result = subprocess.run([solidcraft_cli(), "run", str(script_file), "--in", str(CASE), "--quiet"],
                                capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"failed: solidcraft-cli\n{result.stderr[-2000:]}")
    for part in PARTS:
        low, high = stl_height(OUT / f"{part}.stl")
        print(f"build/stl/{part}.stl  z {low:.2f} .. {high:.2f} mm")


if __name__ == "__main__":
    main()
