"""The two comparison texts of a grade's freecad/ folder, written from its FreeCAD check table:
the 'What to expect from FreeCAD' section of LOAD_SHEET.md and the bullets under the check table of README.md.
usage: python fc_text.py GRADE freecad_check.csv load_sheet.json numbers_<grade>.json OUT_EXPECT.md OUT_BULLETS.md"""
import csv, json, sys

G, CK, LS, NU, OUT_E, OUT_B = sys.argv[1:7]
rows = list(csv.DictReader(open(CK)))
S = json.load(open(LS))
N = json.load(open(NU))
CASES = ['Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side']
NAME = {'Can355_Side': 'can', 'OliveOil1L_Side': 'oil bottle', 'Chartreuse700_Side': 'Chartreuse'}
fl = lambda r, k: float(r[k]) if r.get(k) not in (None, '') else None
grp = lambda r: 'jaw' if r['part'] == 'jaw' else 'link' if r['part'].startswith('Link') else 'arm'
R = {g: [r for r in rows if grp(r) == g] for g in ('jaw', 'link', 'arm')}
jr = {r['case']: r for r in R['jaw']}


def dev(rs, a, b):
    return [100.0 * (fl(r, a) / fl(r, b) - 1.0) for r in rs if fl(r, a) is not None and fl(r, b)]


def within(v):
    """'0.3' -> largest absolute deviation, as a short number"""
    m = max(abs(x) for x in v)
    return ('%.1f' % m) if m < 1 else ('%.0f' % m)


def span(v, unit=' %'):
    a, b = min(v), max(v)
    fa, fb = '%.0f' % a, '%.0f' % b
    return (fa if fa == fb else fa + ' to ' + fb) + unit


def lessmore(v):
    return 'less' if max(v) < 0 else ('more' if min(v) > 0 else 'more or less')


def signed(v):
    return ', '.join(('%+.0f %%' % x).replace('-', '−') for x in v)


C0 = (26.3715, -68.7860)                      # pin C, gripper frame (fea_setup.C0)


def where_fc(r):
    """plain words for where FreeCAD's jaw peak (off the glue line) sits"""
    x, y, z = (float(t) for t in r['vm_at'].split())
    if abs(((x - C0[0]) ** 2 + (y - C0[1]) ** 2) ** 0.5 - 4.5) < 0.8:
        return 'seat'
    if ((x - 14.0) ** 2 + (y + 92.9) ** 2) ** 0.5 < 2.5:
        return 'corner'
    face = 'bottom face' if abs(z - 18.5) < 0.3 else 'top face' if abs(z - 27.5) < 0.3 else 'z = %.1f mm' % z
    return 'on the jaw\'s %s, %.0f mm from pin C' % (face, ((x - C0[0]) ** 2 + (y - C0[1]) ** 2) ** 0.5)


L_disp, A_disp = dev(R['link'], 'disp', 'ref_disp'), dev(R['arm'], 'disp', 'ref_disp')
L_far = dev(R['link'], 'vm_far', 'ref_vm_far') + dev(R['link'], 's1_far', 'ref_s1_far')
A_far = dev(R['arm'], 'vm_far', 'ref_vm_far') + dev(R['arm'], 's1_far', 'ref_s1_far')
L_pk = dev(R['link'], 'vm', 'ref_vm') + dev(R['link'], 's1', 'ref_s1')
A_pk = [fl(r, 'vm') / fl(r, 'ref_vm') for r in R['arm']] + [fl(r, 's1') / fl(r, 'ref_s1') for r in R['arm']]
have_jaw = all(k in jr for k in CASES)
if have_jaw:
    J = [jr[k] for k in CASES]
    J_disp = dev(J, 'disp', 'ref_disp')
    J_vf = dev(J, 'vm_far_edge', 'ref_vm_far_edge'); J_sf = dev(J, 's1_far_edge', 'ref_s1_far_edge')
    J_pk = dev(J, 'vm', 'ref_vm')
    J_sq = dev(J, 'squeeze', 'ref_squeeze')
    sq2d = [100.0 * (fl(jr[k], 'squeeze') / S['cases'][k]['jaw']['pad_strips'][G]['squeeze_2d_mm'] - 1.0) for k in CASES]
    vm_all = [S['cases'][k]['jaw']['result']['vm_all'] for k in CASES]
    off_fc = [fl(jr[k], 'vm') for k in CASES]; off_rep = [fl(jr[k], 'ref_vm') for k in CASES]
    on_glue = [vm_all[i] > 1.01 * off_rep[i] for i in range(3)]
    fc_at = [where_fc(jr[k]) for k in CASES]
facts = dict(L_disp=L_disp, A_disp=A_disp, L_far=L_far, A_far=A_far, L_pk=L_pk, A_pk=A_pk)
if have_jaw:
    facts.update(J_disp=J_disp, J_vf=J_vf, J_sf=J_sf, J_pk=J_pk, J_sq=J_sq, sq2d=sq2d, vm_all=vm_all)
for k, v in facts.items():
    print('%-7s %s' % (k, ' '.join('%.3g' % x for x in v)))

B = []
B.append('- **Displacements** agree: links within %s %%, gear arms within %s %%.%s' % (
    within(L_disp), within(A_disp),
    (' The jaw moves %s %s in FreeCAD (relative to its pin pockets), whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat.' % (
        span([abs(x) for x in J_disp]), lessmore(J_disp))) if have_jaw else ''))
B.append('- **Stresses away from the holes** agree: links within about %s %%, gear arms within %s %%.%s' % (
    within(L_far), within(A_far),
    (' For the jaw, compare the values 2 mm or more from the pin seats and 1 mm or more from the glue line\'s edges: von Mises %s and max principal %s in FreeCAD against the report (%s).' % (
        signed(J_vf), signed(J_sf), ', '.join(NAME[k] for k in CASES))) if have_jaw else ''))
if have_jaw:
    GLUE_AT = {'Can355_Side': 'the finger\'s bottom edge right behind the contact, where the squeezed pad pulls its flange off the finger\'s bottom face',
               'OliveOil1L_Side': 'the inner corner at the pad\'s palm end, where the bottle\'s corner presses the pad\'s end wall against the jaw',
               'Chartreuse700_Side': 'the finger\'s bottom edge right behind the contact'}
    gi = [i for i in range(3) if on_glue[i]]
    txt = ('- **In the report, the jaw\'s highest stresses are on the glue line**, which this comparison leaves out: ' if len(gi) == 3 else
           '- **In the report, the jaw\'s highest stresses for the %s are on the glue line**, which this comparison leaves out: ' % ' and the '.join(NAME[CASES[i]] for i in gi))
    txt += '; '.join('%s MPa on %s (%s)' % ('%.1f' % vm_all[i], GLUE_AT[CASES[i]], NAME[CASES[i]]) for i in gi) + '. '
    txt += ('These are the aluminium elements\' own values; FreeCAD cannot give them, because it averages each node\'s stress over the aluminium and TPU elements around it. '
            'Even the highest leaves a safety factor of %.0f against the 276 MPa yield.' % (276.0 / max(vm_all)))
    B.append(txt)
    seat = [i for i in range(3) if fc_at[i] == 'seat']
    txt = ('- **Off the glue line**, the report puts the jaw\'s peak at the edge of the bearing seat at C, where the pin\'s force comes in: %s MPa (%s). ' % (
        ', '.join('%.1f' % v for v in off_rep), ', '.join(NAME[k] for k in CASES)))
    if seat:
        txt += 'FreeCAD puts it there too for the %s (%s MPa), where its rigid-body constraint ends. ' % (' and the '.join(NAME[CASES[i]] for i in seat), ', '.join('%.1f' % off_fc[i] for i in seat))
    for i in range(3):
        if fc_at[i] == 'corner':
            txt += 'For the %s, FreeCAD\'s peak (%.1f MPa) is at the inner corner at the pad\'s palm end, next to the glue line\'s edge: a sharp corner whose value depends on the mesh. ' % (NAME[CASES[i]], off_fc[i])
        elif fc_at[i] != 'seat':
            txt += 'For the %s, FreeCAD\'s peak (%.1f MPa) is %s, where the pin\'s moments come in. ' % (NAME[CASES[i]], off_fc[i], fc_at[i])
    B.append(txt.rstrip())
    k_oil = CASES.index('OliveOil1L_Side')
    if abs(J_sf[k_oil]) > 12 or abs(J_vf[k_oil]) > 12:
        ro = jr['OliveOil1L_Side']
        B.append('- **Near pin C the two models differ most.** Away from the seats and the glue line\'s edges, the oil bottle\'s largest stresses in the report sit on the jaw\'s top and bottom faces about 10 mm from pin C, where the pin moments enter the jaw: '
                 'von Mises %.1f and max principal %.1f MPa; FreeCAD\'s largest away from the seats and the glue line\'s edges are %.1f and %.1f MPa. FreeCAD brings the moments in through rigid seats, the report spreads them over the seat walls as bearing pressure, and a real pin with clearance in its bearing lies somewhere between.' % (
                     fl(ro, 'ref_vm_far_edge'), fl(ro, 'ref_s1_far_edge'), fl(ro, 'vm_far_edge'), fl(ro, 's1_far_edge')))
B.append('- **Peak stresses at held holes** sit right at the edges of the faces held by a fixed or rigid-body constraint: the screw holes of the gear arms, the pin seats of the jaw. '
         'A held face cannot deform, so the stress jumps where it ends, and the value there depends on exactly which faces are held and on the mesh. '
         'The macro holds the screw-hole walls and puts the pin forces through rigid-body constraints; my own model held every node within 2.3 mm of each screw axis and spread each pin force as a bearing pressure. '
         'So FreeCAD\'s gear-arm peaks reach %.1f times the report\'s while the stress a couple of millimetres away agrees. The links, held and loaded alike in both models, agree within %s %% even at the peaks. '
         'Judge a part by the stress a millimetre or two from a held hole; with `RUN = True` the macro prints both.' % (max(A_pk), within(L_pk)))
if have_jaw:
    B.append('- **Pad squeeze:** %s below the report\'s 3D values at mid-height, and %s against its 2D plane-strain values. '
             'FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly and holds the face from spreading sideways; the round container\'s contact squeezes it most in the middle, and the report gives that peak.%s' % (
                 span([abs(x) for x in J_sq]) if max(J_sq) < 0 else signed(J_sq), signed(sq2d),
                 (' With the soft %s pad the oil bottle\'s corner presses a long stretch of the pad and squeezes it %.1f mm in the report, against %.1f mm under FreeCAD\'s flat strip: the soft pad follows the corner\'s curve, which a flat strip cannot.' % (
                     G, fl(jr['OliveOil1L_Side'], 'ref_squeeze'), fl(jr['OliveOil1L_Side'], 'squeeze'))) if J_sq[1] < -35 else ''))
open(OUT_B, 'w').write('\n'.join(B) + '\n')

E = ['## What to expect from FreeCAD', '', 'The macro was run for all three grips; `README.md` in this folder has the full table, FreeCAD against the report.', '']
E.append('- **Displacements** agree: links within %s %%, gear arms within %s %%%s.' % (
    within(L_disp), within(A_disp), ('; the jaw (relative to the pin pockets) moves %s %s in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat' % (
        span([abs(x) for x in J_disp]), lessmore(J_disp))) if have_jaw else ''))
E.append('- **Stresses 2 mm or more from the held and loaded holes** agree: links within about %s %%, gear arms within %s %%.%s' % (
    within(L_far), within(A_far), (' For the jaw, read the values that also leave out the glue line\'s edges (the macro prints both): von Mises %s, max principal %s.' % (signed(J_vf), signed(J_sf))) if have_jaw else ''))
if have_jaw:
    gi = [i for i in range(3) if on_glue[i]]
    E.append('- **Jaw stresses on the glue line:** FreeCAD mixes the aluminium and TPU elements at the nodes the two share, so the macro reads only the aluminium nodes off the glue line. '
             'The report\'s jaw peaks %s on the glue line (%s MPa); off it, the report gives %s MPa and FreeCAD %s MPa (can, oil bottle, Chartreuse).' % (
                 'are' if len(gi) == 3 else 'for the %s are' % ' and the '.join(NAME[CASES[i]] for i in gi),
                 ', '.join('%.1f' % vm_all[i] for i in gi), ', '.join('%.1f' % v for v in off_rep), ', '.join('%.1f' % v for v in off_fc)))
E.append('- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. '
         'FreeCAD\'s gear-arm peaks therefore reach %.1f times the report\'s; the links, held and loaded alike in both, agree within %s %%.' % (max(A_pk), within(L_pk)))
if have_jaw:
    E.append('- **Pad squeeze:** %s below the report\'s 3D values at mid-height; FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly.' % (
        span([abs(x) for x in J_sq]) if max(J_sq) < 0 else signed(J_sq)))
E.append('- The worm\'s neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.')
open(OUT_E, 'w').write('\n'.join(E) + '\n')
print('written', OUT_E, OUT_B)
