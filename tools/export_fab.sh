#!/usr/bin/env bash
# Writes the fab upload files (gerbers zip, BOM, placement) to build/fab/
# Usage: tools/export_fab.sh
# KICAD_CLI picks the kicad-cli to use; it must be new enough to open the project.
set -euo pipefail
cd "$(dirname "$0")/.."
k=${KICAD_CLI:-${BACKPLANE_KICAD_CLI:-kicad-cli}}; b=boards/koireader/koireader; o=build/fab
rm -rf $o; mkdir -p $o/gerbers
$k pcb export gerbers -o $o/gerbers --check-zones --subtract-soldermask --use-drill-file-origin \
  -l F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts $b.kicad_pcb
$k pcb export drill -o $o/gerbers/ --format excellon --excellon-separate-th --drill-origin plot --excellon-units mm $b.kicad_pcb
$k sch export bom -o $o/bom.csv --fields 'Value,Reference,Footprint,LCSC,MPN' \
  --labels 'Comment,Designator,Footprint,LCSC Part #,MPN' --group-by 'Value,Footprint,LCSC' --ref-range-delimiter '' --exclude-dnp $b.kicad_sch
python3 - <<'M'
# one line per fab part: parts that differ only in name (switch labels) are merged
import csv
rows=list(csv.DictReader(open('build/fab/bom.csv'))); out={}
for r in rows:
    key=r['LCSC Part #'] or r['Designator']
    if key in out:
        out[key]['Designator']+=','+r['Designator']; out[key]['Comment']=r['MPN']
    else: out[key]=r
w=csv.DictWriter(open('build/fab/bom.csv','w'),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(out.values())
M
$k pcb export pos -o $o/pos_raw.csv --format csv --units mm --side both --exclude-dnp --use-drill-file-origin $b.kicad_pcb
python3 - <<'P'
import csv
rows=list(csv.DictReader(open('build/fab/pos_raw.csv')))
keep={r for l in csv.DictReader(open('build/fab/bom.csv')) if l['LCSC Part #'] for r in l['Designator'].split(',')}
w=csv.writer(open('build/fab/positions.csv','w'))
w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
for r in rows:
    if r['Ref'] in keep: w.writerow([r['Ref'],r['PosX'],r['PosY'],'T' if r['Side']=='top' else 'B',r['Rot']])
P
rm $o/pos_raw.csv
(cd $o/gerbers && python3 -m zipfile -c ../gerbers.zip *)
python3 -I tools/fab_align.py
echo "Fab files are in $o/"
