"""Part cache of the Aluminium Version, in the same frame, naming and file layout as the PETG cache (final_v1):
every PETG entry whose part is unchanged keeps its BREP; the changed parts (frame plates, N20 motor cover, frame spacer,
TPU pads) are taken from the aluminium assembly STEP at their placed positions; the M3 nuts (PETG only) are dropped.
Usage: python -I build_alu_cache.py <aluminium assembly.step> <petg cache dir> <out dir>"""
import sys, os, json, shutil
sys.path.insert(0, '/home/claude/work/scripts')
import numpy as np
from stepio import read_parts
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools
from OCP.Quantity import Quantity_TypeOfColor

step, cache, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
idx = json.load(open(f'{cache}/index.json'))
P = read_parts(step)
alu = []
for n, s, c in P:
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p, 1e-6)
    ce = p.CentreOfMass() if s.Solids() else None
    alu.append(dict(name=n, shape=s, col=c, vol=p.Mass() if s.Solids() else 0.0, c=np.array([ce.X(), ce.Y(), ce.Z()]) if ce else np.zeros(3)))
print(len(alu), 'leaf instances in the aluminium assembly')
CHANGED = {'Frame_Plate_Front': 'Frame_Plate', 'Frame_Plate_Back': 'Frame_Plate', 'N20_MotorCover': 'N20_MotorCover',
           'Spacer_3.0x10x21': 'Spacer_3d0x10x21', 'TPU_Pad_Dome_L': 'TPU_Pad_Dome_L', 'TPU_Pad_Dome_R': 'TPU_Pad_Dome_R'}
rows, used = [], set()
k = 0
for r in idx:
    if r['name'].startswith(('Nut_M3', 'Hex nut')):
        continue                          # note: the cache in use was built before 'Hex nut' was matched; the export skips them
    nr = dict(r); nr['i'] = k
    if r['name'] in CHANGED:
        key = CHANGED[r['name']]
        cand = [j for j, a in enumerate(alu) if a['name'].startswith(key) and j not in used]
        if not cand:
            raise SystemExit('no aluminium instance for ' + r['name'] + ' (looked for names starting with ' + key + ')')
        j = min(cand, key=lambda j: abs(alu[j]['c'][2] - r['c'][2]) + abs(alu[j]['c'][0] - r['c'][0]))   # front/back and left/right by position
        used.add(j); a = alu[j]
        BRepTools.Write_s(a['shape'].wrapped, f'{out}/{k:03d}.brep')
        b = a['shape'].BoundingBox()
        nr.update(vol=round(a['vol'], 3), bb=[round(v, 3) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)],
                  c=[round(float(v), 3) for v in a['c']], source='aluminium assembly: ' + a['name'])
        print('replaced %-20s <- %-28s vol %9.1f -> %9.1f  centre %s' % (r['name'], a['name'], r['vol'], a['vol'], np.round(a['c'], 2)))
    else:
        shutil.copyfile(f"{cache}/{r['i']:03d}.brep", f'{out}/{k:03d}.brep')
        nr['source'] = 'PETG cache (part unchanged)'
    rows.append(nr); k += 1
json.dump(rows, open(f'{out}/index.json', 'w'), indent=0)
print(len(rows), 'entries written to', out, '| nuts dropped:', sum(r['name'].startswith('Nut_M3') for r in idx))
# names in the aluminium assembly that were not matched to a changed part, for the record
print('aluminium instance names:', sorted(set(a['name'] for a in alu))[:80])
