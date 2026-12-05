"""Aluminium Version. Write README.md of a grade's freecad/ folder with the FreeCAD-vs-report check table from its check csv
and the grade's comparison bullets (Markdown file, fourth argument), written from that check."""
import csv
import sys

check_csv, out_md = sys.argv[1], sys.argv[2]
GR = sys.argv[3] if len(sys.argv) > 3 else '95A'                 # pad grade of the grip
BULLETS = sys.argv[4]                                            # the grade's comparison bullets (Markdown)
rows = list(csv.DictReader(open(check_csv)))
CASE = {'Can355_Side': 'Can', 'OliveOil1L_Side': 'Olive oil', 'Chartreuse700_Side': 'Chartreuse'}
PART = {'jaw': 'Jaw + TPU %s pad' % GR, 'Link_R_Front': 'Link, front', 'Link_R_Back': 'Link, back',
        'GearArm_R_Driven_Front': 'Gear arm R, front', 'GearArm_R_Driven_Back': 'Gear arm R, back',
        'GearArm_L_Idler_Front': 'Gear arm L, front', 'GearArm_L_Idler_Back': 'Gear arm L, back'}
f = lambda r, k, fmt='%.2f': (fmt % float(r[k])) if r.get(k) not in (None, '') else ''
_secs = sum(float(r['seconds']) for r in rows); _n = {}
for r in rows:
    _n.setdefault('jaw' if r['part'] == 'jaw' else ('link' if r['part'].startswith('Link') else 'arm'), []).append(int(r['nodes']))
_t = {k: [float(r['seconds']) for r in rows if (r['part'] == 'jaw') == (k == 'jaw') and r['part'].startswith('Link') == (k == 'link') and r['part'].startswith('Gear') == (k == 'arm')] for k in ('jaw', 'link', 'arm')}
_msecs = sum(float(r.get('mesh_seconds') or 0) for r in rows)
TIME_LINE = ('Time: the %d analyses here (%d grips) took %.0f minutes to build and mesh and %.0f minutes to solve on 2 CPU cores: the jaw about %.0f s, a gear arm about %.0f s and a link about %.0f s to solve. '
             'The jaw model has about %s nodes, a gear arm %s and a link %s.') % (
    len(rows), len({r['case'] for r in rows}), _msecs / 60, _secs / 60, sum(_t['jaw']) / max(len(_t['jaw']), 1), sum(_t['arm']) / max(len(_t['arm']), 1),
    sum(_t['link']) / max(len(_t['link']), 1), *('{:,}'.format(int(round(sum(_n[k]) / len(_n[k]), -2))).replace(',', ' ') if k in _n else '?' for k in ('jaw', 'arm', 'link')))

table = ['| Part | Grip | Nodes | Time (s) | Peak von Mises (MPa) | Peak max principal (MPa) | von Mises, 2 mm or more from the holes (MPa) | Max principal, 2 mm or more from the holes (MPa) | Jaw: von Mises, also 1 mm or more from the glue line\'s edges (MPa) | Jaw: max principal, also 1 mm or more from the glue line\'s edges (MPa) | Displacement (mm) | Pad squeeze (mm) |',
         '|---|---|---:|---:|---|---|---|---|---|---|---|---|']
pair = lambda r, a, b, fmt='%.2f': ('%s / %s' % (f(r, a, fmt), f(r, b, fmt))) if r.get(a) else ''
for r in rows:
    table.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        PART.get(r['part'], r['part']), CASE.get(r['case'], r['case']), r['nodes'], f(r, 'seconds', '%.0f'),
        pair(r, 'vm', 'ref_vm'), pair(r, 's1', 'ref_s1'), pair(r, 'vm_far', 'ref_vm_far'), pair(r, 's1_far', 'ref_s1_far'),
        pair(r, 'vm_far_edge', 'ref_vm_far_edge'), pair(r, 's1_far_edge', 'ref_s1_far_edge'),
        pair(r, 'disp', 'ref_disp', '%.4f'), pair(r, 'squeeze', 'ref_squeeze', '%.3f')))

L = ['# FreeCAD FEM set-up: Gripper V5d6 (N20), Aluminium Version, side grips, TPU %s pads' % GR, '',
     'This folder sets up the 3D FEA of the report in the folder above ([`../README.md`](../README.md), sections 3 and 4) in FreeCAD FEM with CalculiX, for the three side grips:',
     'the US 12 oz can, the 1 L Marasca olive-oil bottle and the Chartreuse 70 cl bottle.', '',
     '| File | What it is |', '|---|---|',
     '| `GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and (optionally) solves the jaw with its TPU pad, both links and the four gear arms, for any of the three grips, with every load and support applied. |',
     '| `LOAD_SHEET.md` | Every load, support and face for every analysed part and grip, in the gripper frame, with the report\'s results to compare against. Use it to check the macro or to set up the other parts (worm wheels, worm, frame plates) by hand. |',
     '| `load_sheet.csv` | The same loads as one table (case, part, feature, FreeCAD object, faces, point, force, moment). |',
     '| `load_sheet.json` | The same data for scripts; the macro carries a copy of it, so it needs nothing but the STEP files. |',
     '| `freecad_check.csv` | The macro\'s results for every part and grip next to the report\'s (the table below). |', '',
     '## One analysis per part, no assembly mesh', '',
     'Each part is analysed on its own, as in the report. The forces that its neighbours put on it (pin forces, the container\'s push on the pad, '
     'the screw and tooth forces) come from the statics of the whole gripper and are applied as loads; the surfaces it is held by are supports. '
     'You do not need to mesh the assembly: the load sheet already holds the forces the assembly passes from part to part. '
     'An assembly model with contact between every part would give the same stresses for far more set-up and solve time.', '',
     '## Quick start (FreeCAD window)', '',
     '1. Keep the repository as it is: the macro finds the STEP files in `CAD/Step Files` (`CAD/Step Files/Parts/...`), looking up to three folders above itself. Elsewhere, set `STEPS_DIR` at the top of the macro to that folder.',
     '2. Use FreeCAD 1.0 or newer (it has the rigid-body constraint); Gmsh and CalculiX come with the FreeCAD installers.',
     '3. Open the macro (Macro > Macros..., pick `GripperV5d6_FEM.FCMacro`, Edit) and set `CASES`, `PARTS` and `PAD_GRADE` at the top. Then Execute.',
     '4. The model tree gets one analysis per part and grip, already meshed. For each: double-click its CalculiX solver, press **Write .inp file**, then **Run CalculiX**, close, and double-click the result to colour the part by von Mises stress, principal stress or displacement.',
     '5. Or set `RUN = True`: the macro then solves every analysis itself and prints, for each part, FreeCAD\'s peak stresses next to the report\'s in the Report view (View > Panels > Report view).', '',
     'Headless: `freecadcmd GripperV5d6_FEM.FCMacro` with `RUN = True` (and `SAVE_AS`, `RESULTS_CSV` to keep the document and a table of the results).', '',
     TIME_LINE, '',
     'Memory: CalculiX\'s default (direct) solver needed about 5.1 GB for the jaw and 2.9 GB for a gear arm here. On a computer with less memory, solve the jaw on its own, '
     'or set its solver object\'s `MatrixSolverType` to `iterativecholesky`, which needs far less memory but may take longer.', '',
     '## Settings at the top of the macro', '',
     '| Setting | Default | What it does |', '|---|---|---|',
     '| `STEPS_DIR` | empty | path of the repository\'s `CAD/Step Files` folder (older copies: `Steps`); empty: found from the macro\'s location |',
     '| `CASES` | `[\'Chartreuse700_Side\']` | any of `Can355_Side`, `OliveOil1L_Side`, `Chartreuse700_Side` |',
     '| `PARTS` | jaw, links, gear arms | which analyses to build |',
     '| `PAD_GRADE` | `%s` | TPU grade of the pad: sets its modulus (60A 3.61, 80A 9.35, 85A 12, 95A 26 MPa) and the length of the contact strip the container presses. The forces stay those of the %s grip; %s |' % (GR, GR, 'the softer grades\' grip forces are 1 to 8 % lower, so this errs on the safe side.' if GR == '95A' else 'the other grades\' grip forces differ by 1 to 8 %.'),
     '| `MESH_MAX`, `MESH_FINE`, `MESH_PAD` | 2.0, 0.6, 1.2 mm | element size: overall; at the pin, screw and hub holes and on the contact strip; inside the pad |',
     '| `MESH_NOW` | True | mesh every analysis right away |',
     '| `RUN` | False | also solve every analysis and print FreeCAD against the report |',
     '| `FAST_LOOKUP`, `RETAG_OPEN_DOCUMENT` | True, False | see "Keeping FreeCAD fast" below |',
     '| `HOLE_GAP`, `BOND_GAP` | 2.0, 1.0 mm | the "away from the holes" peaks leave out the nodes this close to a held or loaded hole; the jaw\'s "away from the glue line\'s edges" peaks also leave out the nodes this close to the edges of the glue line between pad and jaw (the report\'s points along them are in `load_sheet.json`) |',
     '| `SAVE_AS`, `RESULTS_CSV`, `WORK_DIR` | empty | optional: save the document, write the results table, keep the CalculiX files in a folder |', '',
     '## What the macro builds', '',
     '- **Jaw with its TPU pad.** The pad wraps the tip of the jaw\'s finger and is glued on, so it is joined to the jaw over their whole contact (front wall, back wall, rounded end, top and bottom faces), as in the report. The macro cuts the pad at both ends of the contact strip and fuses it with the jaw (Boolean fragments, so the mesh is shared at the glue line). '
     'Aluminium 6061-T6 for the jaw, TPU for the pad. The container\'s force (grip force plus the friction that holds the weight) pushes on the strip through a rigid-body constraint, '
     'at the height of the report\'s line of action (a little above the pad\'s mid-height, report section 3.2), so the strip moves as a flat rigid face and squeezes the pad. The pin forces and tilting moments at A and C, from the report\'s glued model, go in through rigid-body constraints on the bearing seats, '
     'with rotation about the pin axis free. Three point supports (3-2-1) stop the jaw floating away; the loads balance, so they carry less than 1 N.',
     '- **Links, front and back.** The pin-C force through a rigid-body constraint on hole C; hole B (the frame pivot) fixed. The back link is `Link_R.step` moved 15 mm down.',
     '- **Gear arms (four).** The pin-A force through a rigid-body constraint on hole A; the hub held in x and y (it can still turn and slide on the axle); the four M2 screw holes fixed.',
     '- Every load is in the gripper frame and comes from `load_sheet.json`, the same numbers as `LOAD_SHEET.md`.', '',
     '## Check: FreeCAD against the report', '',
     'All three grips and every part the macro builds, with its default mesh, run headless here with the conda-forge FreeCAD 26.3.0 development build (16 Sep 2026) and CalculiX 2.24 on 2 CPU cores. '
     + 'Every row is from the TPU %s grip. ' % GR +
     'Each cell is **FreeCAD / report**. "2 mm or more from the holes" leaves out the nodes within 2 mm of a held or loaded hole (pin seats, hub, screw holes) in both results; '
     'for the jaw, "also 1 mm or more from the glue line\'s edges" leaves out, in addition, the nodes within 1 mm of the edges of the glue line between pad and jaw, sharp corners whose peak depends on the mesh. '
     'For the jaw, only the aluminium nodes off the glue line count, in both results: FreeCAD averages each node\'s stress over all the elements around it, so on the glue line it mixes aluminium and TPU. '
     'The report\'s own jaw peaks, on the glue line and from the aluminium elements alone, are in its section 4. The jaw\'s displacement is measured relative to the two pin pockets, as in the report. '
     'FreeCAD\'s pad squeeze is how far the strip moves into the pad relative to the pad\'s glued faces on the jaw; it is compared with the report\'s glued 3D model at the pad\'s mid-height. '
     'The same table is in `freecad_check.csv`.', ''] + table + ['',
     ] + open(BULLETS).read().rstrip('\n').split('\n') + [''] + ['',
     '## Keeping FreeCAD fast', '',
     'Writing the CalculiX input means finding the mesh nodes of every picked face and solid. FreeCAD does this by testing nodes against the geometry one at a time; '
     'for the PETG Version\'s jaw model, smaller than this one, that ran for more than ten minutes before I stopped it. The macro avoids it:', '',
     '- The aluminium material has no reference shape, so it takes every element that is not TPU; only the TPU material picks solids.',
     '- Two mesh-group objects under the jaw\'s mesh, named after the two materials, make Gmsh put each material\'s elements in a mesh group. FreeCAD\'s writer takes the elements from these groups instead of searching.',
     '- After meshing, `tag_groups` adds a mesh group of nodes for each support and load. FreeCAD 1.1 and newer make a mesh group for every face and solid, and these are built from them. '
     'FreeCAD 1.0 does not, so there the supports\' nodes are searched as usual, which is quick for these small faces. '
     'The groups are saved with the document, but a new mesh drops the ones `tag_groups` made: after re-meshing by hand, run the macro once with `RETAG_OPEN_DOCUMENT = True`.',
     '- `FAST_LOOKUP` lets FreeCAD take the nodes of any picked face or solid from the mesh group Gmsh made for it, when the mesh was made from that shape (FreeCAD 1.1 and newer). Same nodes, seconds instead of minutes; it stays on until FreeCAD is restarted. `FAST_LOOKUP = False` keeps FreeCAD\'s own search.', '',
     'With these, the jaw\'s input file was written in about 8 s. '
     'The meshes use straight mid-side nodes (Gmsh "Second order linear"): with curved ones, CalculiX stopped with "nonpositive jacobian" on a few elements at the small rounds.', '',
     '## Other parts', '',
     'The worm wheels, the worm and the frame plates are in `LOAD_SHEET.md` with their faces, points and forces, to set up by hand in the same way (rigid-body or fixed constraints for supports, force constraints for the screw, bearing and tooth loads).', '',
     '## Viewing FreeCAD results in ParaView', '',
     'Select a result object in the tree and use File > Export, type "FEM result VTK", to get a `.vtu` file that ParaView opens. The report\'s own ParaView package (with the squeezed pads) is in `Aluminum_Gripper_3D_FEA_ParaView`, folder `TPU ' + GR + '`.', '']
open(out_md, 'w').write('\n'.join(L))
print('README.md:', len(L), 'lines,', len(rows), 'result rows')
