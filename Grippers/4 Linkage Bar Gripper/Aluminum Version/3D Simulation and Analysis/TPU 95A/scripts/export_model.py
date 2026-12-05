"""The ParaView package's model/ folder: every part of the aluminium assembly in the closed pose, one .vtu of surface
triangles per part, and Gripper_all.vtm to load them at once. python export_model.py OUT_DIR (in a fresh process)."""
import os, sys, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import vtk
import fea_export as FX

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
items = FX.surfaces_all()                       # closed pose, CAD frame; the PETG Version's M3 nuts are left out
entries = []
for it in items:
    fn = '%03d_%s.vtu' % (it['i'], FX.safe(it['name']))
    FX.vtu(out / fn, it['V'].astype(float), it['F'].astype(np.int64), vtk.VTK_TRIANGLE)
    entries.append((it['name'], fn))
FX.vtm(out / 'Gripper_all.vtm', entries)
print('model: %d parts written to %s' % (len(entries), out))
