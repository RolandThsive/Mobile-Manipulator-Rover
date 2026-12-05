"""Write LOAD_SHEET.md and load_sheet.csv (FreeCAD FEM set-up of every analysed part, three side grips) from load_sheet.json."""
import json, csv, sys, math, pathlib
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path('.')
S = json.load(open(sys.argv[1]))
GR = S.get('grade', '95A')                     # the pad grade whose grip these loads are
G = S['geometry']
CASES = list(S['cases'])
NAMES = {'Can355_Side': 'US 12 oz can, side grip', 'OliveOil1L_Side': '1 L Marasca olive-oil bottle, side grip', 'Chartreuse700_Side': 'Chartreuse 70 cl, side grip'}
f3 = lambda v: '(%s)' % ', '.join('%.2f' % x for x in v)
f2 = lambda v: '(%.3f, %.3f)' % (v[0], v[1])
rows = []
def row(case, part, feature, kind, faces, point, force=(0, 0, 0), moment=(0, 0, 0), note=''):
    rows.append([case, part, feature, kind, faces] + ['%.3f' % x for x in point] + ['%.3f' % x for x in force] + ['%.3f' % x for x in moment] + [note])

L = []
L += ['# FreeCAD FEM load sheet: Gripper V5d6 (N20), side grips', '',
      'Every analysed part of the 3D FEA in `../README.md` (section 4), set up for FreeCAD FEM (CalculiX) with the loads of the three side grips:',
      'a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle, TPU ' + GR + ' pads, the 60 RPM N20 current-limited to 2.2 kg·cm.',
      '`GripperV5d6_FEM.FCMacro` builds the jaw, link and gear-arm analyses from these numbers automatically; the tables below are for checking it and for setting up the other parts by hand.', '',
      '## Conventions', '',
      '- **Coordinates:** the part STEP files in `CAD/Step Files/Parts` are already in the gripper frame, closed pose: x across the jaws, y along the gripper with the jaws toward −y, z through the plates (mid-plane z = 23). Every point and vector below is in that frame, so you can import the STEP file and type the numbers in as they are.',
      '  - Exception: there is one `Link_R.step`, placed as the front link (z 28 to 33). For the back link, move a copy 15 mm down (z 13 to 18); the back-link numbers below are for that moved copy.',
      '- **Units:** mm, N, N·mm, MPa. In FreeCAD type the unit with each value (`12.5 N`, `150 N*mm`); a bare number is read in FreeCAD\'s internal units.',
      '- **Signs:** every force and moment is the load ON the part, applied at the point given.',
      '- **Materials:** PETG (100 % infill) E = 2000 MPa, Poisson 0.38, 1270 kg/m³. TPU pad: E = 26 MPa (95A), 12 MPa (85A), 9.35 MPa (80A), 3.61 MPa (60A), Poisson 0.47.',
      '- **Mesh:** Gmsh, second-order tetrahedra with straight mid-side nodes ("Second order linear"; curved ones make CalculiX stop with "nonpositive jacobian" at the small rounds), 2.0 mm, 0.6 mm on the pin, screw and hub holes and on the contact strip, 1.2 mm in the TPU pad.', '',
      '## How each kind of support or load is made in FreeCAD', '',
      '| In this sheet | FreeCAD FEM object | Settings |', '|---|---|---|',
      '| **rigid body, load** | Rigid body constraint on the hole faces listed | Reference node at the point given. Translational modes X, Y, Z = Load with the force; rotational modes = Load with the moment where one is given, otherwise Free. |',
      '| **rigid body, held in x and y** | Rigid body constraint | Reference node at the point; translational X and Y = Constraint (0), everything else Free. A hub that can turn and slide on its axle. |',
      '| **fixed** | Fixed constraint on the faces listed | All three translations zero. |',
      '| **point support** | Displacement constraint on one vertex | The axes listed fixed at 0. Three of them (3-2-1) stop rigid-body motion when every other force is a load; with balanced loads they carry almost nothing. |',
      '| **bearing load** | Force constraint on the half of the hole wall facing the force (or a rigid body with a load) | The force given; my solver spread it as a cosine-weighted pressure over the hole wall. |', '',
      'Joint and feature positions (closed pose, mm):', '',
      '| Point | x | y | What it is |', '|---|---:|---:|---|',
      '| A | %.3f | %.3f | jaw to gear arms (694 bearings in the jaw, Ø4 pin) |' % tuple(G['A']),
      '| B | %.3f | %.3f | link pivot on the frame (625 bearings in the plates) |' % tuple(G['B']),
      '| C | %.3f | %.3f | jaw to links (684 bearings in the jaw, Ø4 pin) |' % tuple(G['C']),
      '| O | %.3f | %.3f | gear axle (626 bearings in the plates) |' % tuple(G['O']),
      '| M2 screws, right gear body | 7, 0; 16.5, −9.5; 16.5, 9.5; 26, 0 | | arm to worm wheel (left side: x negated) |', '',
      'Faces to pick (all are z-axis cylinders):', '',
      '| Part | Feature | Radius (mm) | z range (mm) |', '|---|---|---:|---|',
      '| Jaw | bearing seats at A (two faces) | 5.5 | 18.5–22.5 and 23.5–27.5 |',
      '| Jaw | bearing seats at C (two faces) | 4.5 | 18.5–22.5 and 23.5–27.5 |',
      '| Link | hole C / hole B | 2.0 / 2.5 | 28–33 (front), 13–18 (back copy) |',
      '| Gear arm | hole A / hub / M2 holes (+ counterbores) | 2.0 / 3.0 / 1.2 (2.2) | 28–33 (front), 13–18 (back) |',
      '| Worm wheel | bore / M2 screw holes | 3.0 / 0.9 | 18–28 / 25–28 front arm, 18–21 back arm |',
      '| Frame plate | 626 pocket / 625 pocket / M2 motor-holder holes / M3 holes | 9.5 / 8.0 / 1.1 / 1.65 | plate thickness |', '']

for case in CASES:
    c = S['cases'][case]; j = c['jaw']
    L += ['## %s (`%s`)' % (NAMES[case], case), '',
          '- Gear angle (jaw pose) %.2f°, grip force per jaw %.2f N (horizontal), friction coefficient needed %.3f, weight friction per pad %.2f N.' % (
              c['theta_deg'], c['grip_H_N'], c['mu_required'], c['weight_friction_per_pad_N']), '']
    # ---------------- jaw
    L += ['### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on', '',
          'Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)', '',
          '| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |', '|---|---|---|---|---|---|',
          '| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | %s | %s | free |' % (f3(j['pad_strips'][GR]['centroid'] + [j['pad'].get('z', 23.0)]), f3(j['pad']['force'])),
          '| pin A | rigid body, load | bearing seats at A | %s | %s | %s, z free |' % (f3(j['A']['point']), f3(j['A']['force']), f3(j['A']['moment'][:2])),
          '| pin C | rigid body, load | bearing seats at C | %s | %s | %s, z free |' % (f3(j['C']['point']), f3(j['C']['force']), f3(j['C']['moment'][:2])),
          '| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |', '',
          'Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU ' + GR + ' one:', '',
          '| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |', '|---|---:|---:|---:|---:|---|']
    for g in ('95A', '85A', '80A', '60A'):
        s = j['pad_strips'][g]
        sq3 = ('%.3f' % s['squeeze_mm']) if str(s.get('squeeze_model', '')).startswith('3D') else 'not run'   # 80A: 2D section model only
        L.append('| %s | %.2f | %.2f | %.2f | %.2f | %s / %.3f |' % (g, s['E_MPa'], s['y_from'], s['y_to'], s['centroid'][1], sq3, s.get('squeeze_2d_mm', float('nan'))))
    L += ['', 'The container force acts %.2f mm above the pad\'s mid-height (z = %.2f mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to %.1e N and %.0f N·mm. In plane they are within %.1f %% of the four-bar statics, A %s and C %s N. Report result (jaw, stress pass): von Mises %.2f MPa, max principal %.2f MPa, largest displacement relative to the pin pockets %.3f mm; 2 mm or more from the pin seats and 1 mm or more from the bond\'s edges, von Mises %.2f MPa and max principal %.2f MPa.' % (
              j['pad'].get('z', 23.0) - 23.0, j['pad'].get('z', 23.0),
              max(abs(x) for x in j['balance_force']), max(abs(x) for x in j['balance_moment']),
              100 * max(math.hypot(j[k]['force'][0] - j[st][0], j[k]['force'][1] - j[st][1]) / math.hypot(j[st][0], j[st][1]) for k, st in (('A', 'statics_FA'), ('C', 'statics_FC'))),
              f3(j['statics_FA']), f3(j['statics_FC']), j['result']['vm'], j['result']['s1'], j['result']['disp'], j['result']['vm_far_edge'], j['result']['s1_far_edge']), '']
    row(case, 'Jaw + pad', 'container on the pad strip', 'rigid body, load', 'pad face x=0, strip (%s)' % GR, j['pad_strips'][GR]['centroid'] + [j['pad'].get('z', 23.0)], j['pad']['force'], note='strip y %.2f..%.2f' % (j['pad_strips'][GR]['y_from'], j['pad_strips'][GR]['y_to']))
    row(case, 'Jaw + pad', 'pin A', 'rigid body, load (Rz free)', 'jaw seats r 5.5 at A', j['A']['point'], j['A']['force'], j['A']['moment'])
    row(case, 'Jaw + pad', 'pin C', 'rigid body, load (Rz free)', 'jaw seats r 4.5 at C', j['C']['point'], j['C']['force'], j['C']['moment'])
    # ---------------- links
    L += ['### Links (`Link_R.step`)', '', '| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |', '|---|---|---|---|---|---|---|']
    for nm, lk in c['links'].items():
        L.append('| %s | hole C | rigid body, load | %s | %s | %s | %.2f / %.2f, %.3f |' % (nm.replace('Link_R_', 'link, '), f3(lk['C']['point']), f3(lk['C']['force']), f3(lk['reaction_B']), lk['result']['vm'], lk['result']['s1'], lk['result']['disp']))
        L.append('| %s | hole B | fixed | %s | | | |' % (nm.replace('Link_R_', 'link, '), f3(lk['B']['point'])))
        row(case, nm, 'hole C', 'rigid body, load', 'hole r 2.0 at C', lk['C']['point'], lk['C']['force'])
        row(case, nm, 'hole B', 'fixed', 'hole r 2.5 at B', lk['B']['point'])
    L += ['', 'The two links share the jaw\'s out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw\'s tilting moment at C becomes opposite axial forces in them.', '']
    # ---------------- gear arms
    L += ['### Gear arms (`GearArm_*.step`)', '', '| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |', '|---|---|---|---|---|---|---|']
    for nm, a in c['gear_arms'].items():
        L.append('| %s | %s | %s | %s | fixed | %s | %.2f / %.2f, %.3f |' % (nm, f3(a['A']['point']), f3(a['A']['force']), f3(a['hub']['point']), f3(a['hub']['reaction']), a['result']['vm'], a['result']['s1'], a['result']['disp']))
        row(case, nm, 'hole A', 'rigid body, load', 'hole r 2.0 at A', a['A']['point'], a['A']['force'])
        row(case, nm, 'hub', 'rigid body, x and y held', 'hub r 3.0 at O', a['hub']['point'])
        row(case, nm, 'four M2 holes', 'fixed', 'holes r 1.2 (+ counterbore r 2.2)', a['hub']['point'], note='screws at ' + '; '.join('%.1f, %.1f' % tuple(s) for s in a['screws']))
    L += ['', 'Each arm takes half the joint-A force, plus the jaw\'s tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.', '']
    # ---------------- worm wheels
    L += ['### Worm wheels (`WormWheel_m1d0_26T_*.step`)', '',
          'Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.', '',
          '| Wheel | Feature | Point (mm) | Force on the part (N) |', '|---|---|---|---|']
    for nm, w in c['worm_wheels'].items():
        for sc in w['screw_forces']:
            L.append('| %s | M2 hole (%s arm), z %g–%g | (%.2f, %.2f) | %s |' % (nm.replace('WormWheel_m1.0_26T_', 'wheel '), sc['arm'].lower(), sc['z_range'][0], sc['z_range'][1], sc['xy'][0], sc['xy'][1], f3(sc['force'])))
            row(case, nm, 'M2 hole, %s arm' % sc['arm'].lower(), 'bearing load', 'hole r 0.9, z %g-%g' % tuple(sc['z_range']), sc['xy'] + [sum(sc['z_range']) / 2], sc['force'])
        L.append('| %s | tooth in mesh (faces within 3.2 mm of the point) | %s | %s |' % (nm.replace('WormWheel_m1.0_26T_', 'wheel '), f3(w['tooth']['point']), f3(w['tooth']['force'])))
        row(case, nm, 'tooth in mesh', 'face load', 'tooth flank faces within 3.2 mm', w['tooth']['point'], w['tooth']['force'])
        L.append('| %s | check: bore reaction | (%.2f, %.2f) | %s · report %.2f / %.2f MPa |' % (nm.replace('WormWheel_m1.0_26T_', 'wheel '), w['bore']['centre'][0], w['bore']['centre'][1], f3(w['bore']['reaction']), w['result']['vm'], w['result']['s1']))
    L += ['']
    # ---------------- worm
    wm = c['worm']
    L += ['### Worm (`Worm_m1d0_1start_N20.step`)', '',
          'Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned %.1f° from the closed pose (26 times the gear angle), which moves the mesh points as listed.' % wm['worm_turn_deg'], '',
          '| Feature | Point (mm) | Force on the part (N) |', '|---|---|---|']
    for t in wm['teeth']:
        L.append('| tooth in mesh with the %s wheel (faces within 2.6 mm) | %s | %s |' % ('right' if t['side'] == 'R' else 'left', f3(t['point']), f3(t['force'])))
        row(case, 'Worm', 'tooth, %s wheel' % t['side'], 'face load', 'thread faces within 2.6 mm', t['point'], t['force'])
    L += ['| check: D-bore reaction / moment | (0, 13.45, 23) | %s / %s N·mm |' % (f3(wm['bore_reaction']), f3(wm['bore_moment'])),
          '| check: journal reaction | | %s |' % f3(wm['journal_reaction']), '',
          'Report: von Mises %.1f MPa at the sharp neck corner (a stress singularity; see the report).' % wm['result']['vm'], '']
    # ---------------- plates
    L += ['### Frame plates (`Frame_Plate.step`, front and back)', '',
          'Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket\'s seat face).', '',
          '| Plate | Feature | Centre (x, y) | Force on the plate (N) |', '|---|---|---|---|']
    for nm, p in c['plates'].items():
        for ld in p['loads']:
            name = {'626': '626 bearing pocket (gear axle)', '625': '625 bearing pocket (link pivot)', 'M2': 'M2 motor-holder screw', 'M3spacer': 'M3 spacer screw (worm journal)'}[ld['feature']]
            L.append('| %s | %s | %s | %s |' % (nm.replace('Frame_Plate_', ''), name, f2(ld['xy']), f3(ld['force'])))
            row(case, nm, name, 'bearing load', ld['feature'], ld['xy'] + [0.0], ld['force'])
        L.append('| %s | report | | von Mises %.1f / max principal %.1f MPa, disp %.2f mm |' % (nm.replace('Frame_Plate_', ''), p['result']['vm'], p['result']['s1'], p['result']['disp']))
    L += ['']

EXPECT_DEFAULT = ['## What to expect from FreeCAD', '',
      'The macro was run for all three grips; `README.md` in this folder has the full table, FreeCAD against the report.', '',
      '- **Displacements** agree: links to 0.1 %, gear arms within 4 %; the jaw (relative to the pin pockets) moves 9 to 23 % less in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat.',
      '- **Stresses 2 mm or more from the held and loaded holes** agree: links within about 5 %, gear arms within 15 %. For the jaw, read the values that also leave out the bond\'s edges (the macro prints both): von Mises up to 23 % lower in FreeCAD; max principal within 1 % (can) to 40 % lower (oil bottle, on the jaw\'s top face near pin C, where the two models bring the pin moments in differently).',
      '- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. FreeCAD\'s gear-arm peaks therefore reach 1.8 times the report\'s; the links, held and loaded alike in both, agree within 8 %.',
      '- **Olive-oil jaw:** the bottle\'s corner presses the pad at its palm end and the bonded pad carries that force into the jaw at the sharp inner corner there. Both put the jaw\'s peak at that corner: 5.5 MPa in FreeCAD, 9.4 MPa in the report, whose mesh is finer there. A millimetre away both give 3.0 MPa.',
      '- **Pad squeeze:** with 95A, 16 to 25 % below the report\'s 3D values at mid-height and 6 to 12 % below its 2D plane-strain values; with 60A, 17 to 21 % below the 2D values. FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly.',
      '- The worm\'s neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.', '']
# a grade other than 95A brings its own 'What to expect' section (Markdown file, third argument)
L += (pathlib.Path(sys.argv[3]).read_text().rstrip('\n').split('\n') + ['']) if len(sys.argv) > 3 else EXPECT_DEFAULT
(OUT / 'LOAD_SHEET.md').write_text('\n'.join(L))
with open(OUT / 'load_sheet.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['case', 'part', 'feature', 'freecad_object', 'faces', 'x_mm', 'y_mm', 'z_mm', 'Fx_N', 'Fy_N', 'Fz_N', 'Mx_Nmm', 'My_Nmm', 'Mz_Nmm', 'note'])
    w.writerows(rows)
print('written', len(L), 'lines,', len(rows), 'csv rows')
