"""Write load_sheet.json (every load, support and reference result of the analysed parts, three side grips) from the
3D FEA results (Aluminium Version): the jaw with its glued TPU pad (fea_jawpad: first-pass reactions combined for the pressure gradient over
the pad height, stress-pass results) and the other parts (fea_solve results)."""
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))   # the 3D FEA scripts, one folder up
import numpy as np
import fea_pad as FP
import fea_jawpad as JPm
import post_jawpad as PJ
from fea_solve import plate_loads, side_geom, ARM_NAMES, roty, COVER_M3
from fea_setup import FC, A0, B0, C0, O0, F_T, F_A, F_R, TR_MOTOR, T_M

OUT = sys.argv[1] if len(sys.argv) > 1 else 'load_sheet.json'
GAP = 2.0
GRADE = os.environ.get('GRIP_GRADE', '95A')          # the pad grade of the grip (set FEA3D_CACHE too for a grade other than 95A)
cases = FP.side_cases_with_contact(GRADE, 'strain')
J = lambda nm, case: json.load(open(FC / f'res_{nm}__{case}.json'))
r = lambda v, n=3: [round(float(x), n) for x in v]
X, T, mat = JPm.load_mesh()
far = (np.hypot(X[:, 0] - A0[0], X[:, 1] - A0[1]) > 5.5 + GAP) & (np.hypot(X[:, 0] - C0[0], X[:, 1] - C0[1]) > 4.5 + GAP)
# the aluminium nodes off the glue line: FreeCAD averages a node's stress over every element around it, so on the glue line
# it mixes aluminium and TPU, and the macro reads only the aluminium nodes not shared with the pad. The reference values
# for the check are taken the same way; the report's own peak (on the glue line, aluminium elements only) is kept as vm_all.
_jn = np.zeros(len(X), bool); _jn[T[mat == JPm.MAT_JAW].ravel()] = True
_pn = np.zeros(len(X), bool); _pn[T[mat == JPm.MAT_TPU].ravel()] = True
off = _jn & ~_pn


def bond_edge_points(X, T, mat, step=0.2):
    """Points every 'step' mm along the edges of the bonded interface between jaw and pad (the boundary of the set of
    mesh triangles shared by an aluminium and a TPU element)."""
    F = np.vstack([T[:, [1, 2, 3]], T[:, [0, 2, 3]], T[:, [0, 1, 3]], T[:, [0, 1, 2]]]); own = np.tile(np.arange(len(T)), 4)
    Fs = np.sort(F, axis=1); o = np.lexsort(Fs.T[::-1]); Fs, own = Fs[o], own[o]
    i = np.where(np.all(Fs[1:] == Fs[:-1], axis=1))[0]
    tri = Fs[i[mat[own[i]] != mat[own[i + 1]]]]
    E = np.sort(np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [0, 2]]]), axis=1)
    Eu, ce = np.unique(E, axis=0, return_counts=True)
    pts = []
    for a, b in Eu[ce == 1]:
        n = max(int(np.ceil(np.linalg.norm(X[b] - X[a]) / step)), 1)
        pts.append(X[a] + np.linspace(0, 1, n + 1)[:, None] * (X[b] - X[a]))
    return np.unique(np.round(np.vstack(pts), 3), axis=0)


from scipy.spatial import cKDTree


def far_peak(name, case, holes):
    """Peak von Mises and max principal of a per-part result 'GAP' mm or more from every held or loaded hole ((x, y), radius),
    as the FreeCAD macro measures it."""
    X = np.load(FC / f'mesh_{name}.npz')['nodes']; d = np.load(FC / f'res_{name}__{case}.npz')
    m = np.ones(len(X), bool)
    for (cx, cy), rad in holes:
        m &= np.hypot(X[:, 0] - cx, X[:, 1] - cy) > rad + GAP
    return round(float(d['vm'][m].max()), 3), round(float(d['s1'][m].max()), 3)
EDGE_GAP = 1.0
BOND_EDGE = bond_edge_points(X, T, mat)
far_edge = far & (cKDTree(BOND_EDGE).query(X)[0] > EDGE_GAP)
SHEET_EDGE = dict(note='Right jaw: points every 0.2 mm along the edges of the bond between jaw and pad (closed-pose gripper frame, mm). '
                       'The jaw\'s "away from the bond\'s edges" peaks leave out nodes within %.0f mm of them.' % EDGE_GAP,
                  points=np.round(BOND_EDGE, 2).tolist())
SHEET = {'grade': GRADE, 'units': 'mm, N, N.mm, MPa', 'frame': 'closed-pose gripper frame = the coordinates of the part STEP files in CAD/Step Files/Parts',
         'motor': dict(T_motor_Nmm=round(T_M, 1), gear_torque_Nmm=round(TR_MOTOR, 1), worm_thrust_per_wheel_N=round(F_T, 2),
                       wheel_axial_N=round(F_A, 2), separating_N=round(F_R, 2)),
         'geometry': {'A': [float(A0[0]), float(A0[1])], 'B': [float(B0[0]), float(B0[1])], 'C': [float(C0[0]), float(C0[1])], 'O': [float(O0[0]), float(O0[1])]},
         'cases': {}}
for case, c in cases.items():
    ra = PJ.ramp_analysis(case, GRADE); p1 = json.load(open(JPm.JP / f'res_pass1__{case}__TPU{GRADE}.json'))
    s2 = json.load(open(JPm.JP / f'res_pass2t__{case}__TPU{GRADE}.json')); d2 = np.load(JPm.JP / f'res_pass2t__{case}__TPU{GRADE}.npz')
    zq = 23.0 + ra['line_of_action_shift_mm']
    Q = np.array([*p1['Q3'][:2], zq]); Fp = np.array(p1['F_pad_local'])
    RA, MA, RC, MC = (np.array(ra['reactions_after'][k]) for k in ('RA', 'MA', 'RC', 'MC'))
    pA = np.array([A0[0], A0[1], 23.0]); pC = np.array([C0[0], C0[1], 23.0])
    Fsum = Fp + RA + RC; Msum = np.cross(Q - pA, Fp) + np.cross(pC - pA, RC) + MA + MC
    strips = {}
    for g in ('60A', '80A', '85A', '95A'):
        s = json.load(open(FC / f'pad_{case}__strain__TPU{g}.json'))
        f3d = JPm.JP / f'res_pass2t__{case}__TPU{g}.json'
        f3d = f3d if f3d.exists() else JPm.JP / f'res_pass1__{case}__TPU{g}.json'
        if f3d.exists():
            sq, model = json.load(open(f3d))['squeeze_mid_height_mm'], '3D, glued, mid-height'
        else:
            sq, model = s['max_squeeze_mm'], '2D section, plane strain'
        strips[g] = dict(y_from=round(s['contact_y_from'], 2), y_to=round(s['contact_y_to'], 2), centroid=r(s['contact_centroid_local'], 3),
                         H_N=round(s['H_N'], 2), squeeze_mm=round(sq, 3), squeeze_model=model, squeeze_2d_mm=round(s['max_squeeze_mm'], 3), E_MPa=s['E_MPa'])
    vm, s1 = d2['vm_jaw'].astype(float), d2['s1_jaw'].astype(float); ok = off & ~np.isnan(vm); m = far & ok; me = far_edge & ok
    jaw = dict(pad=dict(point=r(Q), force=r(Fp), z=round(zq, 3), pressure_gradient_a=round(ra['a_used'], 3)),
               A=dict(point=r(pA), force=r(RA), moment=r(MA[:2]) + [0.0]), C=dict(point=r(pC), force=r(RC), moment=r(MC[:2]) + [0.0]),
               statics_FA=r(p1['FA_statics_local']), statics_FC=r(np.array(p1['u_loc']) * p1['fC_statics']), balance_force=r(Fsum, 4), balance_moment=r(Msum, 3),
               pad_strips=strips,
               result=dict(vm=round(float(vm[ok].max()), 3), s1=round(float(s1[ok].max()), 3), disp=round(s2['max_disp_mm'], 5),
                           vm_far=round(float(vm[m].max()), 3), s1_far=round(float(s1[m].max()), 3),
                           vm_far_edge=round(float(vm[me].max()), 3), s1_far_edge=round(float(s1[me].max()), 3),
                           vm_all=round(s2['vm_max_MPa'], 2), s1_all=round(s2['s1_max_MPa'], 2),
                           note='vm, s1 and the far values: aluminium nodes off the glue line, as the macro reads FreeCAD\'s result; '
                                'vm_all, s1_all: the report\'s peaks over every jaw node, glue line included (aluminium elements only)'))
    links = {}
    for nm, zm in (('Link_R_Front', 30.5), ('Link_R_Back', 15.5)):
        L = J(nm, case); F = np.array(L['F_C_local']); F[2] = L['Z_C']
        links[nm] = dict(C=dict(point=[round(C0[0], 3), round(C0[1], 3), zm], force=r(F)), B=dict(point=[round(B0[0], 3), round(B0[1], 3), zm]),
                         reaction_B=r(L['RB_local']), moment_B=r(L['MB_local']), result=dict(vm=round(L['vm_max_MPa'], 2), s1=round(L['s1_max_MPa'], 2), disp=round(L['max_disp_mm'], 5)))
        links[nm]['result']['vm_far'], links[nm]['result']['s1_far'] = far_peak(nm, case, [((B0[0], B0[1]), 2.5), ((C0[0], C0[1]), 2.0)])
    arms = {}
    for side in ('R', 'L'):
        Oc, Ac, scr, _ = side_geom(side)
        for nm in ARM_NAMES[side]:
            Aj = J(nm, case); zm = 30.5 if 'Front' in nm else 15.5
            F = np.array(Aj['F_A_local']); F[2] = Aj['Z_A']
            arms[nm] = dict(A=dict(point=[round(Ac[0], 3), round(Ac[1], 3), zm], force=r(F)), hub=dict(point=[round(Oc[0], 3), round(Oc[1], 3), zm], reaction=r(Aj['R_hub_local'])),
                            screws=[[round(s_[0], 3), round(s_[1], 3)] for s_ in scr], screw_reactions=[r(x) for x in Aj['R_screws_local']],
                            result=dict(vm=round(Aj['vm_max_MPa'], 2), s1=round(Aj['s1_max_MPa'], 2), disp=round(Aj['max_disp_mm'], 5)))
            arms[nm]['result']['vm_far'], arms[nm]['result']['s1_far'] = far_peak(nm, case, [((Ac[0], Ac[1]), 2.0), ((Oc[0], Oc[1]), 3.0)] + [((sx, sy), 2.2) for sx, sy in scr])
    wheels = {}
    have_rest = (FC / f'res_Frame_Plate_Back__{case}.json').exists()       # wheels, worm and plates solved (STEPS run): else jaw, links and arms only
    for side, wn in ((('R', 'WormWheel_m1.0_26T_R'), ('L', 'WormWheel_m1.0_26T_L')) if have_rest else ()):
        W = J(wn, case); Oc, _, scr, _ = side_geom(side); sc = []
        for nm, key in zip(ARM_NAMES[side], ('Front', 'Back')):
            Aj = J(nm, case)
            for k, R in enumerate(np.array(Aj['R_screws_local'])):
                sc.append(dict(arm=key, xy=[round(scr[k][0], 3), round(scr[k][1], 3)], z_range=[25.0, 28.0] if key == 'Front' else [18.0, 21.0], force=r(-R)))
        wheels[wn] = dict(screw_forces=sc, tooth=dict(point=r(W['mesh_point_local']), force=r(W['tooth_reaction_local']), tangent=r(W['tangent_local'])),
                          bore=dict(centre=[round(Oc[0], 3), round(Oc[1], 3)], reaction=r(W['bore_reaction_local'])),
                          result=dict(vm=round(W['vm_max_MPa'], 2), s1=round(W['s1_max_MPa'], 2), disp=round(W['max_disp_mm'], 5)))
    worm, plates = {}, {}
    if have_rest:
      Wm = J('Worm_m1.0_1start_N20', case); a = Wm['alpha']
      worm = dict(teeth=[dict(side='R', point=r(Wm['mesh_points_local'][0]), force=r(roty(np.array([-F_R, -F_T, -F_A]), -a))),
                         dict(side='L', point=r(Wm['mesh_points_local'][1]), force=r(roty(np.array([F_R, -F_T, F_A]), -a)))],
                  bore_reaction=r(Wm['bore_reaction_local']), bore_moment=r(Wm['bore_moment_local']), journal_reaction=r(Wm['journal_reaction_local']),
                  worm_turn_deg=round(math.degrees(a), 2), result=dict(vm=round(Wm['vm_max_MPa'], 2), s1=round(Wm['s1_max_MPa'], 2)))
      for key, nm in (('Front', 'Frame_Plate_Front'), ('Back', 'Frame_Plate_Back')):
          P = J(nm, case)
          plates[nm] = dict(loads=[dict(feature=k, xy=[round(float(xy[0]), 3), round(float(xy[1]), 3)], force=r(F)) for k, xy, F in plate_loads(case, c)[key]],
                            cover_screws=COVER_M3, result=dict(vm=round(P['vm_max_MPa'], 2), s1=round(P['s1_max_MPa'], 2), disp=round(P['max_disp_mm'], 5)))
    SHEET['cases'][case] = dict(container=c['container'], theta_deg=round(c['theta'], 3), grip_H_N=round(c['F'], 2), mu_required=round(c['mu_req'], 3),
                                weight_friction_per_pad_N=round(c['f'], 3), jaw=jaw, links=links, gear_arms=arms, worm_wheels=wheels, worm=worm, plates=plates)
    print('%-19s jaw balance F %s N, M %s N.mm; pad Q %s F %s; gradient a %.3f' % (case, r(Fsum, 4), r(Msum, 3), r(Q, 2), r(Fp, 2), ra['a_used']))
SHEET['jaw_bond_edge'] = SHEET_EDGE
import re
txt = json.dumps(SHEET, indent=1)
txt = re.sub(r'\[\s+([-0-9.eE,\s]+?)\s+\]', lambda mo: '[' + ', '.join(x.strip() for x in mo.group(1).split(',')) + ']', txt)   # one line per list of numbers
open(OUT, 'w').write(txt)
print('written', OUT)
