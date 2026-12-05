"""Merge FreeCAD check tables (run_check.py / run_check_parts.py outputs) into one freecad_check.csv, ordered by grip and
then jaw, front link, back link, gear arms R front/back, L front/back. A later file's row replaces an earlier one's.
usage: python merge_checks.py OUT.csv IN1.csv [IN2.csv ...]"""
import csv, sys

CASES = ['Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side']
PARTS = ['jaw', 'Link_R_Front', 'Link_R_Back', 'GearArm_R_Driven_Front', 'GearArm_R_Driven_Back', 'GearArm_L_Idler_Front', 'GearArm_L_Idler_Back']
out, ins = sys.argv[1], sys.argv[2:]
rows, cols = {}, []
for fn in ins:
    with open(fn) as f:
        rd = csv.DictReader(f)
        cols += [c for c in rd.fieldnames if c not in cols]
        for r in rd:
            rows[(r['case'], r['part'])] = r
keys = sorted(rows, key=lambda k: (CASES.index(k[0]), PARTS.index(k[1])))
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for k in keys:
        w.writerow({c: rows[k].get(c, '') for c in cols})
missing = [(c, p) for c in CASES for p in PARTS if (c, p) not in rows]
print('%s: %d rows; missing: %s' % (out, len(keys), missing or 'none'))
