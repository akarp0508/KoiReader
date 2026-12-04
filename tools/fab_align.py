"""Corrects positions.csv to the fab's zero angle and centre, by fitting pad positions.
Usage: python3 -I tools/fab_align.py <dir with the fab's .kicad_mod files>
Writes tools/fab_corrections.csv (footprint, angle, dx, dy); without a dir it just applies that file."""
import csv, glob, math, os, re, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
BOARD = 'boards/koireader/koireader.kicad_pcb'
CORRECTIONS = 'tools/fab_corrections.csv'
# board footprint (without library) -> prefix of the fab footprint file(s)
FAB = {
    'C_0402': 'C0402', 'C_0603': 'C0603', 'C_0805': 'C0805', 'R_0402': 'R0402', 'R_0603': 'R0603',
    'R_0805': 'R0805', 'D_SOD-123': 'SOD-123', 'D_SOD-323': 'SOD-323', 'USB_C': 'USB-C',
    'Hirose_FH34SRJ-24S': 'FFC-SMD_24P', 'Hirose_FH34SRJ-6S': 'FFC-SMD_6P', 'L_Changjiang': 'IND-SMD',
    'SOT-23-5': 'SOT-23-5', 'SOT-23-6': 'SOT-23-6', 'SOT-23': 'SOT-23_|SOT-23-3', 'QFN-56': 'LQFN-56',
    'SOIC-8': 'SOIC-8', 'SW_Push_1P1T-MP': 'KEY-SMD', 'SW_Push_1P1T_XKB': 'SW-SMD', 'Crystal': 'CRYSTAL',
}

# switches: the two libraries number the same pads differently (fab number -> ours)
RENAME = {'KEY-SMD': {'1': '1', '3': '1', '2': '2', '4': 'MP', '5': 'MP'},
          'SW-SMD': {'1': '1', '2': '1', '3': '2', '4': '2'}}

def rotate(x, y, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x * c + y * s, -x * s + y * c

def pads(text, rename={}):
    """pad number -> mean position (several pads may share a number)"""
    found = {}
    for m in re.finditer(r'\(pad\s+"?([^\s"()]*)"?\s+(?:smd|thru_hole)\b.*?\(at\s+([-\d.]+)\s+([-\d.]+)', text, re.S):
        if m.group(1):
            found.setdefault(rename.get(m.group(1), m.group(1)), []).append((float(m.group(2)), float(m.group(3))))
    return {n: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for n, v in found.items()}

def board_footprints():
    text = open(BOARD).read()
    for block in re.split(r'\n\t\(footprint ', text)[1:]:
        block = block.split('\n\t)\n')[0]
        name = block.split('"')[1].split(':')[-1]
        ref = re.search(r'\(property "Reference" "([^"]+)"', block).group(1)
        at = re.search(r'\(translate ([-\d.]+) ([-\d.]+)\)\s*\(rotate ([-\d.]+)\)', block)
        yield ref, name, (float(at[1]), float(at[2]), float(at[3])), pads(block)

def fit(ours, fab):
    common = ours.keys() & fab.keys()
    best = None
    for angle in (0, 90, 180, 270):
        turned = {n: rotate(*fab[n], angle) for n in common}
        dx = sum(ours[n][0] - turned[n][0] for n in common) / len(common)
        dy = sum(ours[n][1] - turned[n][1] for n in common) / len(common)
        error = max(math.hypot(ours[n][0] - turned[n][0] - dx, ours[n][1] - turned[n][1] - dy) for n in common)
        if best is None or error < best[0] - 1e-6:
            best = (error, angle, dx, dy, len(common), len(ours))
    return best

def measure(fab_dir):
    rows = {}
    for ref, name, at, ours in board_footprints():
        key = next((k for k in sorted(FAB, key=len, reverse=True) if name.startswith(k)), None)
        if not key or name in rows:
            continue
        files = [f for prefix in FAB[key].split('|') for f in glob.glob(f'{fab_dir}/{prefix}*.kicad_mod')]
        fits = [fit(ours, pads(open(f).read(), RENAME.get(FAB[key], {}))) for f in files]
        error, angle, dx, dy, common, total = fits[0]
        agree = all(f[1] == angle and math.hypot(f[2] - dx, f[3] - dy) < 0.1 for f in fits)
        print(f'{ref:4} {name[:40]:40} angle {angle:3} offset {dx:6.2f} {dy:6.2f} '
              f'misfit {error:.2f} pads {common}/{total} files {len(fits)}{"" if agree else " DISAGREE"}')
        rows[name] = (name, angle, round(dx, 3), round(dy, 3))
    csv.writer(open(CORRECTIONS, 'w')).writerows(rows.values())

def apply():
    fix = {r[0]: (float(r[1]), float(r[2]), float(r[3])) for r in csv.reader(open(CORRECTIONS))}
    board = {ref: (name, at) for ref, name, at, _ in board_footprints()}
    origin = re.search(r'\(aux_axis_origin ([-\d.]+) ([-\d.]+)\)', open(BOARD).read())
    rows = list(csv.DictReader(open('build/fab/positions.csv')))
    for row in rows:
        name, (x, y, rot) = board[row['Designator']]
        angle, dx, dy = fix[name]
        ox, oy = rotate(dx, dy, rot)
        row['Mid X'] = f'{x + ox - float(origin[1]):.4f}'
        row['Mid Y'] = f'{float(origin[2]) - (y + oy):.4f}'
        row['Rotation'] = f'{(rot + angle) % 360:.0f}'
    out = csv.DictWriter(open('build/fab/positions.csv', 'w'), fieldnames=rows[0].keys())
    out.writeheader()
    out.writerows(rows)

if len(sys.argv) > 1:
    measure(sys.argv[1])
else:
    apply()
