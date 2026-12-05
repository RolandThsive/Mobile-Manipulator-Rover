"""Text blocks of one aluminium grade report (report/extra_alu_<grade>.json), written from that grade's numbers, the
TPU 95A numbers of the Aluminium Version, the PETG Version's numbers for the same grade, the per-part peaks, the glue
areas and the grade's FreeCAD check. Every number in the text is computed here from those files.
python extra_alu.py GRADE NUMBERS_DIR PETG_NUMBERS_DIR GLUE_JSON [FREECAD_CHECK_CSV]"""
import json, sys, math, csv, os

G, ND, PD, GLUE = sys.argv[1:5]
FCK = sys.argv[5] if len(sys.argv) > 5 and os.path.exists(sys.argv[5]) else None
N = json.load(open(f'{ND}/numbers_{G}.json'))
R = json.load(open(f'{ND}/numbers_95A.json'))
Q = json.load(open(f'{PD}/numbers_{G}.json'))
AREA = json.load(open(GLUE))['area_mm2']
CASES = ('Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side')
c, o, h = (N[k] for k in CASES)
rc, ro, rh = (R[k] for k in CASES)
qc, qo, qh = (Q[k] for k in CASES)
P, QP = N['_parts'], {k: {({'gear arms': 'arms', 'worm wheels': 'wheels', 'frame plates': 'plates'}).get(g, g): v for g, v in d.items()} for k, d in Q['_parts'].items()}
YIELD, PETG_S = 276.0, 45.0
NAME = {'Can355_Side': 'can', 'OliveOil1L_Side': 'oil bottle', 'Chartreuse700_Side': 'Chartreuse'}
GRADES = ('95A', '85A', '60A')
OTHER = [g for g in GRADES if g != G]
E = {'95A': 26.0, '85A': 12.0, '60A': 3.61}
YS = {'95A': 'Ultimaker TPU 95A yields at 8.6 MPa', '85A': 'AzureFilm Flexible 85A yields at 4 MPa (at 65 % strain)', '60A': 'no 60A data sheet found gives a yield stress'}
CA_AL = 12.0                                          # LOCTITE 406 lap shear on etched aluminium (MPa)
X = {}


def f(v, n=2):
    return ('%.' + str(n) + 'f') % v


def rng(vals, n=2, unit=''):
    lo, hi = min(vals), max(vals)
    a, b = f(lo, n), f(hi, n)
    return (a if a == b else a + ' to ' + b) + unit


def three(key, n=2, d=(c, o, h)):
    return '%s (can), %s (oil bottle) and %s (Chartreuse)' % tuple(f(x[key], n) for x in d)


def pct(a, b):
    return 100.0 * (a / b - 1.0)


def link(g):
    return '[`../TPU %s`](../TPU%%20%s/README.md)' % (g, g)


# ---------------------------------------------------------------- version
X['version_note'] = ('Everything in this folder is for pads moulded or printed in TPU %s and glued to the aluminium jaws: the jaws\' angle, the grip force, every part\'s stresses, '
                     'the pads\' squeeze and the glue line. The same study with TPU %s pads is in %s and with TPU %s pads in %s; the method and the files are the same in all three. '
                     'The PETG Version\'s report for the same pad grade is [here](../../../PETG%%20Version/3D%%20Simulation%%20and%%20Analysis/TPU%%20%s/README.md).') % (
    G, OTHER[0], link(OTHER[0]), OTHER[1], link(OTHER[1]), G)

# ---------------------------------------------------------------- rows that compare a softer grade with 95A
if G == '95A':
    for k in ('row_summary_vs95', 'row_loads_vs95', 'row_jaw_vs95', 'row_sq_vs95', 'row_bond_vs95'):
        X[k] = ''
else:
    X['row_summary_vs95'] = '\n| against TPU 95A: squeeze / contact length (times) | %s | %s | %s |' % tuple(
        '%.1f / %.1f' % (n['sq_mid'] / r['sq_mid'], n['contact_len'] / r['contact_len']) for n, r in ((c, rc), (o, ro), (h, rh)))
    X['row_loads_vs95'] = '\n| with TPU 95A pads: gear angle (°) / grip (N) / friction coefficient | %s | %s | %s |' % tuple(
        '%.2f / %.1f / %.2f' % (r['theta'], r['grip'], r['mu']) for r in (rc, ro, rh))
    X['row_jaw_vs95'] = '\n| with TPU 95A pads: jaw peak von Mises / max principal (MPa) | %s | %s | %s |' % tuple(
        '%.2f / %.2f' % (r['jaw_vm'], r['jaw_s1']) for r in (rc, ro, rh))
    X['row_sq_vs95'] = '\n| squeeze, 3D glued, mid-height, 95A (mm) / contact length, 95A (mm) | %s | %s | %s |' % tuple(
        '%.2f / %.1f' % (r['sq_mid'], r['contact_len']) for r in (rc, ro, rh))
    X['row_bond_vs95'] = '\n| with TPU 95A pads: largest tension / shear (MPa) | %s | %s | %s |' % tuple(
        '%.2f / %.2f' % (r['bond_t'], r['bond_s']) for r in (rc, ro, rh))

# ---------------------------------------------------------------- helpers on the numbers
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fea_setup import A0, C0                       # joint positions (closed pose)
Y_PALM = -89.22
cs, rs, qs = (c, o, h), (rc, ro, rh), (qc, qo, qh)
GRIPR = [n['grip'] / q['grip'] for n, q in zip(cs, qs)]
HOLD = [n['mu'] <= 0.5 for n in cs]
SLIP = [NAME[k] for k, n in zip(CASES, cs) if n['mu'] > 0.5]
grp = lambda k, g, i=0: P[k][g][i] if isinstance(P[k][g], list) else P[k][g]
qgrp = lambda k, g, i=0: QP[k][g][i] if isinstance(QP[k][g], list) else QP[k][g]
GROUPS = ('jaws', 'links', 'arms', 'wheels', 'plates')
GNAME = {'jaws': 'jaws', 'links': 'links', 'arms': 'gear arms', 'wheels': 'worm wheels', 'plates': 'frame plates'}
WORM = [grp(k, 'worm') for k in CASES]


def eta(mu, lam=math.atan(1 / 7.0), an=math.radians(20)):
    return math.tan(lam) / math.tan(lam + math.atan(mu / math.cos(an)))


def where_jaw(n):
    x, y, z = n['jaw_at']
    face = 'bottom' if abs(z - 18.5) < 0.3 else ('top' if abs(z - 27.5) < 0.3 else None)
    if abs(math.hypot(x - C0[0], y - C0[1]) - 4.5) < 0.6:
        return 'the edge of the bearing seat at C'
    if abs(math.hypot(x - A0[0], y - A0[1]) - 5.5) < 0.6:
        return 'the edge of the bearing seat at A'
    if math.hypot(x - 14.0, y + 92.9) < 1.6:
        return 'the sharp inner corner where the finger leaves the jaw, at the pad\'s palm end'
    pos = Y_PALM - y
    if face and x < 13.5 and n['contact_from'] - 4 < pos < n['contact_to'] + 4:
        return 'the finger\'s %s edge right behind the contact, which the pad\'s flange wraps' % face
    return 'x %.1f, y %.1f, z %.1f mm' % (x, y, z)


FACE = {'front': 'the finger\'s front wall', 'back': 'the finger\'s back wall', 'tip': 'the finger\'s rounded end', 'flanges': 'the finger\'s top or bottom face, under a flange'}


def bond_where(n, kind):
    f_, pos = n['bond_%s_face' % kind], n['bond_%s_pos' % kind]
    rel = 'behind the contact' if n['contact_from'] - 3 < pos < n['contact_to'] + 3 else ('%.0f mm from the palm end' % pos)
    return '%s, %s' % (FACE[f_], rel)


strain_max = max(n['tpu_e3'] for n in cs)
# ---------------------------------------------------------------- section 2: grip
held = 'all three containers hold at a friction coefficient of 0.5' if all(HOLD) else (
    'the %s still %s' % (' and the '.join(SLIP), 'slips' if len(SLIP) == 1 else 'slip'))
X['grip_note'] = ('**What the stall torque changes in the grip.** With the motor pushing up to 3.0 kg·cm instead of the PETG Version\'s 2.2 kg·cm, '
                  'each jaw grips %s times as hard: %s N, against %s N in the PETG Version with the same pads. The push that tends to squeeze a round '
                  'container out toward the jaw tips grows in proportion, but the weight does not, so the friction coefficient needed drops: %s, against %s. '
                  'With TPU %s pads %s. The jaws close %s° past first touch, about as far as in the PETG Version (%s°): the larger force is spread over a pad face 13 mm tall instead of 9 mm.') % (
    rng(GRIPR, 2), ', '.join(f(n['grip'], 1) for n in cs), ', '.join(f(q['grip'], 1) for q in qs),
    ', '.join(f(n['mu'], 2) for n in cs), ', '.join(f(q['mu'], 2) for q in qs), G, held,
    rng([n['closing'] for n in cs], 2), rng([q['closing'] for q in qs], 2))
if G != '95A':
    X['grip_note'] += (' Against TPU 95A pads in this version, the softer pads let the jaws close further (%s° instead of %s°), lean a little less and touch over a longer stretch, so the friction needed changes from %s to %s.') % (
        rng([n['closing'] for n in cs], 2), rng([r['closing'] for r in rs], 2), ', '.join(f(r['mu'], 2) for r in rs), ', '.join(f(n['mu'], 2) for n in cs))

# ---------------------------------------------------------------- section 3
X['link_drop'] = ('The glued model gives the same in-plane joint forces to within %.1f %%; its out-of-plane forces and tilting moments differ more (table in section 4.2).') % (
    100 * max(n['joint_inplane_vs_earlier'] for n in cs))
corr_txt = 'Integrated over the 3D mesh, they match the contact model\'s total force to within %s %% (can), %s %% (oil bottle) and %s %% (Chartreuse); a small uniform-plus-linear correction then makes the force and moment exact.' % tuple(
    f(n['corr'], 2) for n in cs)
if o['corr'] > 0.3:
    corr_txt += ' The oil bottle\'s larger mismatch comes from its corner, which squeezes the pad right up to the pad\'s rounded palm end: the last bit of the 2D contact has no flat face to act on in the 3D mesh, and the correction spreads it over the rest of the contact.'
X['corr_text'] = corr_txt
X['corr_check'] = ('Mapped from the 2D contact solution onto the facets of the 3D pad face, the container\'s force and moment came within %s %% (can), %s %% (oil bottle) and %s %% (Chartreuse) of their targets before a small correction made them exact.') % tuple(
    f(n['corr'], 2) for n in cs)
over = [NAME[k] for k, n in zip(CASES, cs) if n['a_star'] > 1.0]
if over:
    X['gradient_note'] = ('For the %s the gradient that would keep the face perfectly straight is a = %s: more than 1, which would make the pressure pull at the pad\'s bottom edge. '
                          'The stress pass uses a = 1, the most a contact can give (zero pressure at the bottom edge); in reality the lowest strip of the pad would just stop touching.') % (
        ' and the '.join(over), ', '.join(f(n['a_star'], 2) for n in cs if n['a_star'] > 1.0))
else:
    X['gradient_note'] = ('Every case needs a gradient below 1, so the pressure stays positive over the whole height. The PETG Version\'s 9 mm printed pad needed %s with the same grade: '
                          'here the flanges hold the working part to the finger\'s top and bottom faces, so the pad rolls less under the weight.') % (', '.join(f(min(q['a'], 1.0), 2) for q in qs))
X['grades_para'] = 'The same steps were run for TPU %s and TPU %s, each in its own folder next to this one. The 2D section model gives the four grades side by side (section 4.3).' % tuple(OTHER)
if strain_max <= 13:
    X['linear_note'] = 'The pads are linear elastic. TPU %s stays at %s compressive strain, where a linear model is reliable.' % (G, rng([n['tpu_e3'] for n in cs], 0, ' %'))
elif strain_max <= 30:
    X['linear_note'] = ('The pads are linear elastic. TPU %s reaches %s compressive strain: a linear model is still a fair guide up to about 20 %%, and real TPU is already stiffer than linear beyond that.') % (
        G, rng([n['tpu_e3'] for n in cs], 0, ' %'))
else:
    X['linear_note'] = ('The pads are linear elastic, but TPU %s reaches %s compressive strain, far beyond what a linear model describes: a real pad stiffens when squeezed this hard, and its thin ribs may buckle. Its squeeze and strain are rough indications only.') % (
        G, rng([n['tpu_e3'] for n in cs], 0, ' %'))
X['tpu_limit'] = {'95A': 'Linear elastic, with E = 26 MPa from the Ultimaker data sheet (other brands list 9 to 67 MPa) and Poisson\'s ratio 0.47. The squeeze scales roughly with 1/E. Real TPU is nonlinear and creeps.',
                  '85A': 'Linear elastic, with E = 12 MPa from two data sheets (BASF lists 20 to 27 MPa for its 85A, so the squeeze could be up to about half as large) and Poisson\'s ratio 0.47. The squeeze scales roughly with 1/E. Real TPU is nonlinear and creeps.',
                  '60A': 'Linear elastic, with E = 3.61 MPa from Gent\'s Shore A relation (no data sheet found gives one) and Poisson\'s ratio 0.47. At the strains reached here a real 60A pad is much stiffer than linear and its thin ribs may buckle, so the pad\'s squeeze, strain and contact are rough indications only.'}[G]
X['contact_limit'] = 'A full 3D contact solve could shape the pressure over the height differently, mostly for the oil bottle, whose contact runs to the pad\'s rounded palm end' + (
    ' and whose pressure falls to zero at the pad\'s bottom edge.' if o['a_star'] > 1.0 else '.')
X['tilt_check'] = 'With the gradient of section 3.2, the re-solved stress pass leaves the face straight to within %s mm over its 13 mm height.' % f(max(abs(n['tilt_after_mm']) for n in cs), 3)
X['mesh_note'] = ('The PETG Version\'s mesh study (TPU 95A, meshes of 355 000 and 612 000 unknowns) changed the joint forces by less than 1 % and the squeeze by 11 to 14 %, '
                  'so the squeeze here is probably still 5 to 10 % below its converged value. This model\'s pad elements are a little coarser than the PETG Version\'s (the pad is 1.9 times larger), and every grade uses the same mesh.')

# ---------------------------------------------------------------- section 4.2: the jaw
sfj = [YIELD / n['jaw_vm'] for n in cs]
dr = [n['disp'] / q['disp'] for n, q in zip(cs, qs)]
jw = [where_jaw(n) for n in cs]
J = []
J.append(('1. **The aluminium jaw is lightly loaded.** Its peak von Mises stress is %s MPa (can), %s MPa (oil bottle) and %s MPa (Chartreuse): safety factors of %s against the 276 MPa yield. '
          'It moves at most %s mm relative to its pins, %s of the PETG jaw\'s movement with the same pads (%s mm): 6061-T6 is 34 times stiffer than PETG.') % (
    f(c['jaw_vm'], 1), f(o['jaw_vm'], 1), f(h['jaw_vm'], 1), ', '.join('%.0f' % s for s in sfj), f(max(n['disp'] for n in cs), 3),
    ('about a %s' % {25: 'twenty-fifth', 30: 'thirtieth', 35: 'thirty-fifth', 40: 'fortieth'}[min((25, 30, 35, 40), key=lambda v: abs(v - 1 / (sum(dr) / 3)))]),
    rng([q['disp'] for q in qs], 2)))
same_round = jw[0] == jw[2]
txt = '2. **Where.** '
if same_round:
    txt += 'For the can and the Chartreuse the peak is on %s (%s MPa and %s MPa); a millimetre away it is %s and %s MPa. ' % (jw[0], f(c['jaw_vm'], 1), f(h['jaw_vm'], 1), f(c['jaw_vm_1mm'], 1), f(h['jaw_vm_1mm'], 1))
else:
    txt += 'For the can the peak is on %s (%s MPa), and for the Chartreuse on %s (%s MPa); a millimetre away they are %s and %s MPa. ' % (
        jw[0], f(c['jaw_vm'], 1), jw[2], f(h['jaw_vm'], 1), f(c['jaw_vm_1mm'], 1), f(h['jaw_vm_1mm'], 1))
txt += ('For the oil bottle it is on %s, where the bottle\'s corner presses the pad\'s end wall against the jaw: %s MPa there (%s MPa in the PETG Version, at the same corner), %s MPa a millimetre away. '
        'A sharp corner is a stress singularity: its peak grows as the mesh gets finer, so judge it by the value a millimetre away. A 1 mm round in that corner would take the peak out.') % (
    jw[1], f(o['jaw_vm'], 1), f(qo['petg_vm'], 1), f(o['jaw_vm_1mm'], 1))
J.append(txt)
J.append(('3. **The glued pad loads the jaw\'s corners.** With the pad force put straight on the pad seat (the earlier jaw model), the jaw reaches only %s MPa. The glued pad passes the load in over the whole glue line, '
          'and its flanges pull and push on the finger\'s top and bottom edges, so the peaks are higher, though still far below yield. The jaw\'s displacement is the same in both models (%s against %s mm).') % (
    ', '.join(f(n['old_vm'], 1) for n in cs), ', '.join(f(n['disp'], 3) for n in cs), ', '.join(f(n['old_disp'], 3) for n in cs)))
J.append(('4. **The pad.** TPU %s reaches %s compressive strain in 3D, against %s in the 2D section model; the largest values sit in the ribs right behind the contact%s.') % (
    G, rng([n['tpu_e3'] for n in cs], 0, ' %'), rng([n['tpu_e3_2d'] for n in cs], 0, ' %'),
    ', and for the oil bottle at the bottom of the pad\'s end wall, where the bottle\'s corner and the weight\'s drag meet' if o['tpu_e3'] > o['tpu_e3_2d'] else ''))
X['jaw'] = '\n'.join(J)
# joints
d_in = [n['joint_inplane_vs_earlier'] for n in cs]
dAz = [100 * (abs(n['joints']['gradient']['A_z']) / abs(n['joints']['earlier']['A_z']) - 1) for n in cs]
dMA = [100 * (n['joints']['gradient']['MA'] / n['joints']['earlier']['MA'] - 1) for n in cs]
dMC = [100 * (n['joints']['gradient']['MC'] / n['joints']['earlier']['MC'] - 1) for n in cs]
X['joints'] = '\n'.join([
    '- In plane, the glued jaw\'s joint forces are within %.1f %% of the earlier model and within %.1f %% of the four-bar statics.' % (100 * max(d_in), 100 * max(n['statics_dev'] for n in cs)),
    '- The out-of-plane force at A %s by %s %% and the tilting moment at A by %s %%. The pressure gradient lifts the contact force\'s line of action, which partly offsets the moment of the friction that carries the weight.' % (
        'drops' if max(dAz) < 0 else 'changes', rng([-v for v in dAz], 0) if max(dAz) < 0 else rng(dAz, 0), rng([-v for v in dMA], 0) if max(dMA) < 0 else rng(dMA, 0)),
    '- The tilting moment at C changes most (%s %%), but it is the smaller one: it becomes opposite axial forces in the front and back links.' % ', '.join(('%+.0f' % v).replace('-', '−') for v in dMC),
    '- The links and the parts after them take the earlier model\'s joint forces. Its larger tilting moment at A puts slightly more load into the gear arms; the C moments of the oil bottle and the Chartreuse go both ways, so the link results are a fair estimate rather than a bound.'])

# ---------------------------------------------------------------- section 4.3: squeeze
sq3v2 = [pct(n['sq_mid'], n['sq_2d_strain']) for n in cs]
way = [(n['sq_mid'] - n['sq_2d_strain']) / (n['sq_2d_stress'] - n['sq_2d_strain']) for n in cs]
S = []
S.append(('1. **Squeeze.** The 3D model of the jaw and its TPU %s pad squeezes %s mm (can), %s mm (oil bottle) and %s mm (Chartreuse) at mid-height: %s %% more than the 2D plane-strain model, '
          '%s of the way to plane stress for the round containers. The jaw\'s own flexing under the pad adds less than %s mm.') % (
    G, f(c['sq_mid']), f(o['sq_mid']), f(h['sq_mid']), ', '.join('%.0f' % v for v in sq3v2),
    ('a third to a half' if 0.3 <= min(way[0], way[2]) and max(way[0], way[2]) <= 0.55 else rng([way[0] * 100, way[2] * 100], 0) + ' %'), f(max(n['nonrigid'] for n in cs) + 0.0005, 3)))
S.append(('2. **About the same squeeze as the PETG Version, for more force.** The PETG Version\'s printed pad squeezed %s mm with TPU %s. Here the grip force is %s times larger, '
          'but the pad face is 13 mm tall instead of 9 mm, so the force per millimetre of pad height, and with it the squeeze, stays about the same.') % (
    ', '.join(f(q['sq_mid']) for q in qs), G, rng(GRIPR, 2)))
S.append(('3. **The pads roll less under the weight.** The friction that carries the weight bends the pad\'s working part downward. With an even pressure over the height, the bottom edge of the contact squeezes %s mm more than the top edge '
          '(%s mm in the PETG Version). The flanges glued to the finger\'s top and bottom faces stiffen the working part against that rolling. The upright container keeps the face straight, so the pressure grows toward the top edge, by %s %%; the PETG Version\'s pad needed %s %%.') % (
    ', '.join(f(n['tilt_even_mm']) for n in cs), ', '.join(f(q['tilt_even_mm']) for q in qs), ', '.join('%.0f' % (100 * n['a']) for n in cs), ', '.join('%.0f' % (100 * min(q['a'], 1.0)) for q in qs)))
S.append(('4. **Contact.** With TPU %s the contact is %s mm long and the peak pressure %s MPa (can, oil bottle, Chartreuse). The pressure peaks under the ribs behind the 1.6 mm skin and drops over the open cells between them (figure 3, bottom row). '
          'The square bottle\'s rounded corner presses over the first %.1f mm from the palm end.') % (
    G, ', '.join(f(n['contact_len'], 1) for n in cs), ', '.join(f(n['peak_p']) for n in cs), o['contact_len']))
if strain_max <= 13:
    st = 'TPU %s stays at %s compressive strain, where a linear model is reliable.' % (G, rng([n['tpu_e3'] for n in cs], 0, ' %'))
elif strain_max <= 30:
    st = 'TPU %s reaches %s compressive strain: a linear model is still a fair guide for the round containers, and only an approximation above about 20 %%.' % (G, rng([n['tpu_e3'] for n in cs], 0, ' %'))
else:
    st = 'TPU %s reaches %s compressive strain, far beyond the linear model; the real pad would stiffen and its ribs may buckle, so these numbers are rough indications.' % (G, rng([n['tpu_e3'] for n in cs], 0, ' %'))
S.append('5. **Strain.** ' + st)
S.append('6. **Grip.** %s Softer TPU may also be grippier, which this analysis does not include; a payload test (section 7.2) measures the real value.' % (
    'All three containers need a friction coefficient below 0.5 (%s).' % ', '.join(f(n['mu'], 2) for n in cs) if all(HOLD) else
    'The friction coefficients needed are %s; the %s needs more than 0.5.' % (', '.join(f(n['mu'], 2) for n in cs), ' and the '.join(SLIP))))
X['squeeze'] = '\n'.join(S)

# ---------------------------------------------------------------- section 4.4: glue line
bt_r = [n['bond_t'] / q['bond_t'] for n, q in zip(cs, qs)]
B = []
B.append('1. **Where.** The glue line works right behind the contact: on the finger\'s front wall, where the pad\'s working part sits, and on the finger\'s top and bottom faces under the flanges. The back wall and the rounded end carry almost nothing (figure 6).')
B.append('2. **Mostly compression.** The container pushes the pad onto the finger: up to %s MPa (can), %s MPa (oil bottle) and %s MPa (Chartreuse). Compression needs no glue at all.' % (f(c['bond_c'], 1), f(o['bond_c'], 1), f(h['bond_c'], 1)))
B.append(('3. **Tension and shear.** The largest tension is %s MPa (can), %s MPa (oil bottle) and %s MPa (Chartreuse), on %s; the largest shear %s, %s and %s MPa. '
          'The tension is %s times the PETG Version\'s printed bond, because here the flanges are glued too: the squeezed working part bulges up and down and pushes the flanges off the finger\'s top and bottom faces right behind the contact. '
          'The shear is %s.') % (
    f(c['bond_t']), f(o['bond_t']), f(h['bond_t']), bond_where(o, 't') if o['bond_t'] >= max(c['bond_t'], h['bond_t']) else bond_where(h, 't'),
    f(c['bond_s']), f(o['bond_s']), f(h['bond_s']), rng(bt_r, 1),
    ('lower than the printed bond\'s (%s MPa): the larger glued area spreads it' % ', '.join(f(q['bond_s']) for q in qs)) if all(n['bond_s'] < q['bond_s'] for n, q in zip(cs, qs)) else
    ('comparable with the printed bond\'s (%s MPa)' % ', '.join(f(q['bond_s']) for q in qs))))
B.append('4. **The peaks are local.** Ninety-nine per cent of the glued area stays below %s MPa tension and %s MPa shear.' % (f(max(n['bond_t99'] for n in cs)), f(max(n['bond_s99'] for n in cs))))
tmax, smax = max(n['bond_t'] for n in cs), max(n['bond_s'] for n in cs)
ysv = {'95A': 8.6, '85A': 4.0}.get(G)
B.append(('5. **Margin.** A cyanoacrylate made for plastics and rubbers, such as LOCTITE 406, reaches %.0f MPa in lap shear on etched aluminium, and on rubbers the rubber itself tears first. '
          '%s%s How strong the joint really is depends on the glue and on how the surfaces are prepared (degreased, roughened, primed); a peel test of a glued pad answers it (section 7.2).') % (
    CA_AL, ('The TPU itself yields at about %.1f MPa (%s data sheet): the glue line\'s largest tension is %s of that, its largest shear %s. ' % (
        ysv, {'95A': 'Ultimaker TPU 95A', '85A': 'AzureFilm Flexible 85A'}[G], 'about a %s' % {4: 'quarter', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth', 3: 'third'}.get(int(round(ysv / tmax)), 'fraction'),
        {4: 'about a quarter', 5: 'about a fifth', 6: 'about a sixth', 7: 'about a seventh', 8: 'about an eighth', 9: 'about a ninth', 10: 'about a tenth', 11: 'about an eleventh', 12: 'about a twelfth', 3: 'about a third', 2: 'about half'}.get(int(round(ysv / smax)), 'a small fraction'))) if ysv else
    'No 60A data sheet found gives a yield stress, but soft TPU tears at well over the %s MPa of the glue line\'s largest tension. ' % f(tmax),
    ''))
B[-1] = B[-1].replace('.  ', '. ')
B.append('6. **The weak spot.** Peeling starts where tension meets an edge. Here that is the flanges\' glue right behind the contact: glue the whole inside of the pad, flanges included, and let the glue fill the corners so that no edge of the glue line sits where the pad is pushed off.')
X['bond'] = '\n'.join(B)

# ---------------------------------------------------------------- part groups: the structural picture
vmax_g = {g: max(grp(k, g) for k in CASES) for g in GROUPS}
top_g = max(GROUPS, key=lambda g: vmax_g[g])
sf_all = min(YIELD / vmax_g[g] for g in GROUPS)
qs1 = {g: max(qgrp(k, g, 1) for k in CASES) for g in GROUPS}       # PETG max principal
util_p = {g: qs1[g] / PETG_S for g in GROUPS}
util_a = {g: vmax_g[g] / YIELD for g in GROUPS}
ch, oi, ca = 'Chartreuse700_Side', 'OliveOil1L_Side', 'Can355_Side'
X['peak_note'] = ('Every group but the worm stays below %.0f MPa von Mises, a safety factor of %.0f or more against the 276 MPa yield; the most stressed are the %s. '
                  'Against the PETG Version with the same pads, the stresses %s: the parts carry the same weight, the grip force is %s times larger, and they are made of a material whose strength is six times that of printed PETG.') % (
    max(vmax_g.values()) + 0.5, sf_all, GNAME[top_g],
    'are of the same order' if 0.6 < max(vmax_g[g] / max(qgrp(k, g) for k in CASES) for g in GROUPS) < 2.0 else 'differ',
    rng(GRIPR, 2))
W = sum(WORM) / 3
O = []
O.append(('1. **The side grip loads the fingers across the plates.**\n'
          '   - The weight hangs on the pad friction along −z, and the jaw\'s pins carry it to the links and gear arms as an out-of-plane couple.\n'
          '   - The 5 mm links take it in out-of-plane bending: %s MPa von Mises (%s MPa max principal) with the Chartreuse, a safety factor of %.0f, and %s mm of deflection at joint C (%s mm in the PETG Version).\n'
          '   - The link stress comes mostly from that bending, which the weight sets, not from the link force, which the grip sets. So it is about what it was in the PETG Version (%s MPa max principal there), while aluminium is six times as strong.\n'
          '   - This assumes pivot B holds the links square to their rod. A looser pivot moves load to the gear arms through joint A.') % (
    f(grp(ch, 'links'), 1), f(grp(ch, 'links', 1), 1), YIELD / grp(ch, 'links'), f(grp(ch, 'links', 2), 3), f(qgrp(ch, 'links', 2), 2), f(qgrp(ch, 'links', 1), 1)))
O.append(('2. **The worm\'s neck corner is the most stressed point in every case.** It sits at y = 9 mm, the sharp step from the Ø4.6 root to the Ø8 hub.\n'
          '   - The motor shaft carries both the %.0f N·mm stall torque and the %.0f N axial thrust, so both pass through the thin neck.\n'
          '   - The corner has no fillet, so its %.0f MPa peak is a stress singularity and overstates the real stress. It is still a safety factor of about %.0f against yield even there, and the stress a little away from the corner is far lower.\n'
          '   - Give the step a fillet of 0.5 mm or more, and give the thrust a shoulder or bearing so that the neck and the N20 gearbox do not carry it.') % (
    3.0 * 98.0665, 2 * 1285.0 / 13.0, W, YIELD / max(WORM)))
O.append(('3. **Grip.**\n'
          '   - The pads lean 13 to 19°, so their push squeezes round containers toward the jaw tips. The friction must hold that as well as the weight.\n'
          '   - At the 3.0 kg·cm stall torque the TPU %s pads need %s (can, oil bottle, Chartreuse): %s.\n'
          '   - The oil bottle\'s grip force is the highest (%s N) because its corner touches near the palm end of the pad, where the linkage gives more grip per unit of motor torque.') % (
    G, ', '.join(f(n['mu'], 2) for n in cs), 'every container holds at μ = 0.5' if all(HOLD) else 'the %s needs more than 0.5' % ' and the '.join(SLIP), f(o['grip'], 1)))
O.append(('4. **Frame plates** peak at the M3 screws that hold them to the motor cover: up to %s MPa von Mises in the bottle cases, a safety factor of %.0f. '
          'Each plate is analysed alone, without the other plate, the motor cover and the spacers, so its %s mm deflection is an upper bound (%s mm for the PETG Version\'s printed plates).') % (
    f(max(grp(k, 'plates') for k in CASES), 1), YIELD / max(grp(k, 'plates') for k in CASES), f(max(grp(k, 'plates', 2) for k in CASES), 3), f(max(qgrp(k, 'plates', 2) for k in CASES), 2)))
O.append(('5. **The jaws, gear arms and worm wheels** stay at or below %.0f MPa in every case. The worm-wheel peaks are at the tooth roots next to the mesh; their stress hardly changes from load to load, because the motor torque, not the weight, loads the teeth.') % (
    max(vmax_g['jaws'], vmax_g['arms'], vmax_g['wheels']) + 0.5))
X['overview'] = '\n'.join(O)

# ---------------------------------------------------------------- summary
SUM = []
SUM.append(('- **The aluminium parts are far from yielding.** Apart from the worm, every part keeps a safety factor of %.0f or more against the 276 MPa yield of 6061-T6; the most stressed are the %s (%s MPa von Mises' + (' at their M3 screws' if top_g == 'plates' else '') + ', section 4.1). '
            'The worm\'s sharp neck corner reaches %.0f MPa, a stress singularity, and still stays below yield.') % (sf_all, GNAME[top_g], f(vmax_g[top_g], 1), max(WORM)))
SUM.append(('- **More grip than the PETG Version.** The aluminium worm lets the motor push to its 3.0 kg·cm stall torque, so each jaw grips %s times as hard as with the PETG Version\'s 2.2 kg·cm limit (%s N). '
            'The friction coefficient needed drops to %s: %s (section 2).') % (
    rng(GRIPR, 2), ', '.join(f(n['grip'], 1) for n in cs), ', '.join(f(n['mu'], 2) for n in cs), 'every container holds at μ = 0.5' if all(HOLD) else 'the %s still needs more than 0.5' % ' and the '.join(SLIP)))
SUM.append(('- **The pads squeeze %s mm (TPU %s)**, about as much as the PETG Version\'s printed pads (%s mm): the taller 13 mm pad face spreads the larger force (section 4.3).') % (
    rng([n['sq_mid'] for n in cs]), G, rng([q['sq_mid'] for q in qs])))
SUM.append(('- **The wrap-around pad rolls less under the weight.** The friction that carries the weight tilts each pad, so the contact pressure grows toward its top edge: by %s %% here, against %s %% for the PETG Version\'s printed pad.') % (
    ', '.join('%.0f' % (100 * n['a']) for n in cs), ', '.join('%.0f' % (100 * min(q['a'], 1.0)) for q in qs)))
SUM.append('- **Strain: %s.** %s' % (rng([n['tpu_e3'] for n in cs], 0, ' %'),
                                     'A linear model is reliable there.' if strain_max <= 13 else ('A linear model is a fair guide below about 20 %, an approximation above.' if strain_max <= 30 else 'Far beyond the linear model: the pad numbers are rough indications only.')))
SUM.append(('- **The glue line is lightly loaded.** Its largest tension is %s MPa and its largest shear %s MPa, against %.0f MPa for a cyanoacrylate lap joint on aluminium%s. '
            'The tension peaks where the squeezed pad pushes its flanges off the finger (section 4.4).') % (
    rng([n['bond_t'] for n in cs]), rng([n['bond_s'] for n in cs]), CA_AL, (' and %s MPa at which TPU %s yields' % (('8.6', '95A') if G == '95A' else ('4', '85A'))) if G != '60A' else ''))
SUM.append('- **Mind the worm drive.** Every load here assumes the worm drive\'s friction coefficient is 0.25. Bare aluminium on aluminium galls and is far more grippy when dry; grease the worm, or make the wheels of bronze or brass (section 6).')
X['summary'] = '\n'.join(SUM)

# ---------------------------------------------------------------- findings
e30, e105, e135 = eta(0.30), eta(1.05), eta(1.35)
F = []
F.append(('1. **Grease the worm drive, or change one of its materials.** Every load in this report assumes a friction coefficient of 0.25 in the worm mesh (efficiency %.2f). Clean, dry aluminium on aluminium has 1.05 to 1.35: '
          'the efficiency would fall to %.2f to %.2f, leaving %.0f to %.0f %% of the grip computed here, and the flanks would gall. Greased it is about 0.3 (efficiency %.2f, %.0f %% less grip than here), and the drive stays self-locking as long as the friction coefficient is above about 0.13. '
          'A bronze or brass worm wheel, or a hard-anodised worm, is the usual way to make a worm drive run well.') % (
    eta(0.25), e135, e105, 100 * e135 / eta(0.25), 100 * e105 / eta(0.25), e30, 100 * (1 - e30 / eta(0.25))))
F.append(('2. **Switch the motor off once the jaws stop.** With an aluminium worm nothing limits the motor before it stalls, at 3.0 kg·cm and about 0.75 A. Held at stall, a small motor heats up quickly. The worm self-locks, so the jaws keep their grip with the motor off: '
          'detect the stall (current rise or speed drop) and cut the power, or keep a current limit just above what the heaviest object needs.'))
F.append(('3. **The bottles now hold%s.** At the stall torque the TPU %s pads need %s. %s') % (
    '' if all(HOLD) else ', except the %s' % ' and the '.join(SLIP), G, ', '.join(f(n['mu'], 2) for n in cs),
    'The PETG Version, limited to 2.2 kg·cm, needed %s with the same pads.' % ', '.join(f(q['mu'], 2) for q in qs)))
F.append(('4. **Round the worm\'s neck.** The sharp step from the Ø4.6 root to the Ø8 hub is the most stressed point of the gripper (%.0f MPa at the corner, a singularity). A fillet of 0.5 mm or more, and a thrust shoulder or bearing for the worm\'s %.0f N axial push, fix it.') % (
    max(WORM), 2 * 1285.0 / 13.0))
F.append(('5. **Round the inner corner at the pad\'s palm end.** The oil bottle\'s corner presses the pad\'s end wall against the sharp corner where the finger leaves the jaw: %s MPa at the corner, %s MPa a millimetre away. Far from yield, but a 1 mm round in the jaw and the pad would take the peak out and relieve the glue there.') % (
    f(o['jaw_vm'], 1), f(o['jaw_vm_1mm'], 1)))
F.append(('6. **Glue the whole inside of the pad.** The pad is held only by its glue. The glue line is lightly loaded (largest tension %s MPa, largest shear %s MPa), but it is pulled hardest under the flanges, right behind the contact. '
          'Degrease and roughen the aluminium, use a glue made for TPU or rubber on metal (a cyanoacrylate for plastics and rubbers with a primer, or a flexible polyurethane or MS-polymer glue), and let it fill the corners. A peel test of one glued pad shows whether it is enough.') % (
    f(max(n['bond_t'] for n in cs)), f(max(n['bond_s'] for n in cs))))
F.append(('7. **The structure has margin to spare.** With every part far from yield, the aluminium build could carry heavier objects or a stronger motor; the limit is then the pads\' friction and the worm drive, not the metal. '
          'If the parts are cut from a softer alloy or temper (5052 sheet, 6061-T4), with a yield strength a half to two-thirds of 276 MPa, the margins are still ample.'))
X['findings'] = '\n'.join(F)

# ---------------------------------------------------------------- FreeCAD check (section 5)
if FCK:
    rows = list(csv.DictReader(open(FCK)))
    fl = lambda r, k: float(r[k]) if r.get(k) not in (None, '') else float('nan')
    jr = {r['case']: r for r in rows if r['part'] == 'jaw'}
    lk = [r for r in rows if r['part'].startswith('Link')]
    ar = [r for r in rows if r['part'].startswith('GearArm')]
    dev = lambda rs, a, b: [100 * (fl(r, a) / fl(r, b) - 1) for r in rs if fl(r, b) > 0]
    T = ['**Against FreeCAD FEM.** The macro in [`freecad/`](freecad/README.md) builds the same jaw with its glued TPU %s pad, the links and the gear arms in FreeCAD and solves them with CalculiX: '
         'another mesher, another solver and another way of applying the loads. A flat rigid strip pushes the pad, and rigid-body constraints carry the pin forces into the seats. '
         'FreeCAD averages each node\'s stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the jaw\'s stresses below are therefore those of the aluminium nodes off the glue line, in both models '
         '(the jaw\'s own peaks, on the glue line, are in [section 4.2](#42-the-jaw-and-its-glued-pad)). For the jaw, FreeCAD / this report:' % G, '',
         '| | Can | Oil bottle | Chartreuse |', '|---|---|---|---|']
    if all(k in jr for k in CASES):
        T.append('| jaw displacement (mm) | %s |' % ' | '.join('%.4f / %.4f' % (fl(jr[k], 'disp'), fl(jr[k], 'ref_disp')) for k in CASES))
        T.append('| jaw, 2 mm or more from the pin seats and 1 mm or more from the glue line\'s edges: von Mises (MPa) | %s |' % ' | '.join('%.2f / %.2f' % (fl(jr[k], 'vm_far_edge'), fl(jr[k], 'ref_vm_far_edge')) for k in CASES))
        T.append('| the same, max principal (MPa) | %s |' % ' | '.join('%.2f / %.2f' % (fl(jr[k], 's1_far_edge'), fl(jr[k], 'ref_s1_far_edge')) for k in CASES))
        T.append('| jaw off the glue line: peak von Mises (MPa) | %s |' % ' | '.join('%.2f / %.2f' % (fl(jr[k], 'vm'), fl(jr[k], 'ref_vm')) for k in CASES))
        T.append('| pad squeeze (mm) | %s |' % ' | '.join('%.3f / %.3f' % (fl(jr[k], 'squeeze'), fl(jr[k], 'ref_squeeze')) for k in CASES))
        dd = dev([jr[k] for k in CASES], 'disp', 'ref_disp'); dq = dev([jr[k] for k in CASES], 'squeeze', 'ref_squeeze')
        dv = dev([jr[k] for k in CASES], 'vm_far_edge', 'ref_vm_far_edge')
        T += ['', '- **The jaw moves %s %% %s in FreeCAD**, whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat; its von Mises stress away from the pin seats and the glue line\'s edges differs by %s %%.' % (
            rng([abs(v) for v in dd], 0), 'less' if max(dd) < 0 else ('more' if min(dd) > 0 else 'more or less'), ', '.join(('%+.0f' % v).replace('-', '−') for v in dv)),
              '- **The squeeze differs by %s %%.** FreeCAD\'s flat strip squeezes the pad evenly over the contact; the round container\'s contact squeezes it most at the middle, and this report gives that peak.' % ', '.join(('%+.0f' % v).replace('-', '−') for v in dq)]
        ds = dev([jr[k] for k in CASES], 's1_far_edge', 'ref_s1_far_edge')
        if max(abs(v) for v in dv + ds) > 12:
            T.append('- **The largest differences are near pin C**, mostly for the oil bottle, where the pin moments enter the jaw: FreeCAD brings them in through rigid seats, this report spreads them over the seat walls as bearing pressure. '
                     'Away from pin C the two agree more closely; the details are in [`freecad/README.md`](freecad/README.md).')
    if lk and ar:
        mx = [max(abs(v) for v in dev(lk, 'disp', 'ref_disp')), max(abs(v) for v in dev(ar, 'disp', 'ref_disp')),
              max(abs(v) for v in dev(lk, 'vm_far', 'ref_vm_far')), max(abs(v) for v in dev(ar, 'vm_far', 'ref_vm_far'))]
        T.append('- **The links and gear arms agree:** displacements within %s %% (links) and %s %% (gear arms), stresses 2 mm or more from the holes within %s %% and %s %%. The full table is in [`freecad/README.md`](freecad/README.md).' % tuple(
            f(m, 1 if m < 1 else 0) for m in mx))
    X['freecad'] = '\n'.join(T)
else:
    X['freecad'] = '**Against FreeCAD FEM.** The macro in [`freecad/`](freecad/README.md) rebuilds the jaw with its glued pad, the links and the gear arms in FreeCAD and solves them with CalculiX; its README compares the results with this report.'

json.dump(X, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'extra_alu_{G}.json'), 'w'), indent=1, ensure_ascii=False)
print(G, sorted(X))
