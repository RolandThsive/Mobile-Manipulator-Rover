"""Aluminium Version. The numbers quoted in a grade's 3D report (README.md), computed from the result files: the jaw with its glued pad
(fea_jawpad, jawpad/res_*), the 2D pad contact (fea_pad), the earlier jaw model and the per-part results (fea_solve,
infos_side_jawpad.json of run_export_jawpad). Set GRIP_GRADE (and FEA3D_CACHE for a grade other than 95A) before
importing. numbers() returns one dict per grip; load_case_rows() the rows of data/fea3d_load_cases.csv."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
from fea_setup import FC, A0, C0
import fea_pad as FP
import fea_jawpad as JPm
import post_jawpad as PJ

GRADE = os.environ.get('GRIP_GRADE', '95A')
CASES = ('Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side')
_MESH = {}


def mesh():
    if not _MESH:
        X, T, mat = JPm.load_mesh()
        F = np.vstack([T[:, [1, 2, 3]], T[:, [0, 2, 3]], T[:, [0, 1, 3]], T[:, [0, 1, 2]]]); own = np.tile(np.arange(len(T)), 4)
        Fs = np.sort(F, axis=1); o = np.lexsort(Fs.T[::-1]); Fs, own = Fs[o], own[o]
        i = np.where(np.all(Fs[1:] == Fs[:-1], axis=1))[0]
        tri = Fs[i[mat[own[i]] != mat[own[i + 1]]]]
        E = np.sort(np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [0, 2]]]), axis=1)
        Eu, ce = np.unique(E, axis=0, return_counts=True)
        pts = []
        for a, b in Eu[ce == 1]:
            n = max(int(np.ceil(np.linalg.norm(X[b] - X[a]) / 0.2)), 1)
            pts.append(X[a] + np.linspace(0, 1, n + 1)[:, None] * (X[b] - X[a]))
        pts = np.unique(np.round(np.vstack(pts), 3), axis=0)
        holes = (np.hypot(X[:, 0] - A0[0], X[:, 1] - A0[1]) > 7.5) & (np.hypot(X[:, 0] - C0[0], X[:, 1] - C0[1]) > 6.5)
        _MESH.update(X=X, holes=holes, dedge=cKDTree(pts).query(X)[0], edge_pts=pts)
    return _MESH


def res(kind, case, grade=GRADE):
    return json.load(open(JPm.JP / f'res_{kind}__{case}__TPU{grade}.json'))


def peak(v, m, X):
    k = int(np.nanargmax(np.where(m, v, -np.inf))); return float(v[k]), [round(float(x), 1) for x in X[k]]


def numbers(grade=GRADE):
    M = mesh(); X = M['X']
    cases = FP.side_cases_with_contact(grade, 'strain')
    out = {}
    for case in CASES:
        c = cases[case]; s1, s2, s2t = res('pass1', case, grade), res('pass2', case, grade), res('pass2t', case, grade)
        d = np.load(JPm.JP / f'res_pass2t__{case}__TPU{grade}.npz'); vm, s1v = d['vm_jaw'].astype(float), d['s1_jaw'].astype(float)
        ok = np.isfinite(vm)
        p2 = {pl: json.load(open(FC / f'pad_{case}__{pl}__TPU{grade}.json')) for pl in ('strain', 'stress')}
        ra = PJ.ramp_analysis(case, grade)
        fo = FC / f'res_Jaw_R__{case}.json'                    # the earlier jaw model at this grade's grip (per-part run)
        old = json.load(open(fo)) if fo.exists() else None
        tilt_even = PJ.face_tilt(np.load(JPm.JP / f'res_pass2__{case}__TPU{grade}.npz')['u_pad'].astype(float), case, grade)[1]
        tilt_after = PJ.face_tilt(d['u_pad'].astype(float), case, grade)[1]
        FA = np.array(s1['FA_statics_local'][:2]); FCs = np.array(s1['u_loc'][:2]) * s1['fC_statics']
        statics = max(np.linalg.norm(np.array(s1['RA'][:2]) - FA) / np.linalg.norm(FA), np.linalg.norm(np.array(s1['RC'][:2]) - FCs) / np.linalg.norm(FCs))
        n = dict(case=case, grade=grade, E=FP.GRADES[grade]['E'],
                 theta_first=c['theta_first_touch'], theta=c['theta'], lean=p2['strain']['phi_deg'], grip=c['F'], link=-float(c['st']['fC']),
                 joint_A=float(np.linalg.norm(c['st']['FA'])), f_inplane=c['f_inplane'], f_weight=c['f'], mu=c['mu_req'], slips=c['slips'],
                 N_normal=c['N_normal'], contact_from_palm=FP.Y_PALM - c['Q3'][1],
                 jaw_vm=s2t['vm_max_MPa'], jaw_s1=s2t['s1_max_MPa'], jaw_at=peak(vm, ok, X)[1], disp=s2t['max_disp_mm'],
                 vm_far=peak(vm, ok & M['holes'], X)[0], s1_far=peak(s1v, ok & M['holes'], X)[0],
                 vm_far_edge=peak(vm, ok & M['holes'] & (M['dedge'] > 1.0), X)[0], s1_far_edge=peak(s1v, ok & M['holes'] & (M['dedge'] > 1.0), X)[0],
                 far_edge_at=peak(vm, ok & M['holes'] & (M['dedge'] > 1.0), X)[1],
                 jaw_vm_1mm=peak(vm, ok & M['holes'] & (np.linalg.norm(X - np.array(peak(vm, ok, X)[1]), axis=1) > 1.0), X)[0],
                 even_vm=s2['vm_max_MPa'], even_s1=s2['s1_max_MPa'], even_disp=s2['max_disp_mm'],
                 old_vm=old['vm_max_MPa'] if old else None, old_s1=old['s1_max_MPa'] if old else None, old_disp=old['max_disp_mm'] if old else None,
                 tpu_vm=s2t['tpu_vm_max_MPa'], tpu_e3=s2t['tpu_strain_compression_max_pct'], tpu_e1=s2t['tpu_strain_tension_max_pct'],
                 tpu_vm_even=s2['tpu_vm_max_MPa'], tpu_e3_even=s2['tpu_strain_compression_max_pct'], tpu_e3_2d=p2['strain']['strain_compression_max_pct'],
                 sq_mid=s2t['squeeze_mid_height_mm'], sq_max=s2t['squeeze_max_mm'], sq_mid_even=s2['squeeze_mid_height_mm'], sq_max_even=s2['squeeze_max_mm'],
                 sq_2d_strain=p2['strain']['max_squeeze_mm'], sq_2d_stress=p2['stress']['max_squeeze_mm'],
                 contact_len=p2['strain']['contact_length_mm'], peak_p=p2['strain']['peak_pressure_MPa'], closing=p2['strain']['closing_past_touch_deg'],
                 bond_t=s2t['interface_tension_max_MPa'], bond_t99=s2t['interface_tension_p99_MPa'], bond_s=s2t['interface_shear_max_MPa'],
                 bond_s99=s2t['interface_shear_p99_MPa'], bond_c=s2t['interface_compression_max_MPa'], bond_area=s2t['interface_area_mm2'],
                 bond_t_even=s2['interface_tension_max_MPa'], bond_s_even=s2['interface_shear_max_MPa'],
                 nonrigid=s2t['interface_nonrigid_max_mm'], corr=max(s['load']['correction_pct'] for s in (s1, s2, s2t)),
                 a=ra['a_used'], a_star=ra['a_star'], shift=ra['line_of_action_shift_mm'], tilt_even_mm=-FP.T_PAD * tilt_even, tilt_after_mm=-FP.T_PAD * tilt_after,
                 cg=s2t['cg_iters'], point_reaction=s2t['support_reaction_max'], statics_dev=statics)
        jf = {}
        for tag, j in ((('earlier', old),) if old else ()) + (('even', s1), ('gradient', dict(s1, **ra['reactions_after']))):
            jf[tag] = dict(A_inplane=float(np.hypot(*j['RA'][:2])), C_inplane=float(np.hypot(*j['RC'][:2])), A_z=float(j['RA'][2]), C_z=float(j['RC'][2]),
                           MA=float(np.hypot(*j['MA'][:2])), MC=float(np.hypot(*j['MC'][:2])))
        # where the glue line's largest tension and shear sit: position along the pad and the face of the finger
        cen, nn, sn, tau = d['if_cen'].astype(float), d['if_n'].astype(float), d['if_sn'].astype(float), d['if_tau'].astype(float)
        face = lambda k: 'flanges' if abs(nn[k, 2]) > 0.7 else ('tip' if cen[k, 1] < -142.2 else ('front' if nn[k, 0] > 0 else 'back'))
        kt, ks = int(np.argmax(sn)), int(np.argmax(tau))
        n.update(bond_t_at=[round(float(x), 1) for x in cen[kt]], bond_t_face=face(kt), bond_t_pos=float(FP.Y_PALM - cen[kt, 1]),
                 bond_s_at=[round(float(x), 1) for x in cen[ks]], bond_s_face=face(ks), bond_s_pos=float(FP.Y_PALM - cen[ks, 1]),
                 contact_from=float(FP.Y_PALM - p2['strain']['contact_y_to']), contact_to=float(FP.Y_PALM - p2['strain']['contact_y_from']))
        n['joints'] = jf
        n['joint_inplane_vs_earlier'] = None if not old else max(np.linalg.norm(np.array(dict(s1, **ra['reactions_after'])[k][:2]) - np.array(old[k][:2])) / np.linalg.norm(np.array(old[k][:2])) for k in ('RA', 'RC'))
        out[case] = n
    return out


def part_groups(infos):
    """Highest von Mises / max principal per part group and grip, from infos_side_jawpad.json."""
    G = {'jaws': ('Jaw_',), 'links': ('Link_',), 'arms': ('GearArm_',), 'wheels': ('WormWheel_',), 'worm': ('Worm_m',), 'plates': ('Frame_Plate_',)}
    out = {}
    for case, inf in infos.items():
        row = {}
        for g, pre in G.items():
            ps = [v for k, v in inf['parts'].items() if k.startswith(pre)]
            row[g] = (max(p['vm_max'] for p in ps), max(p['s1_max'] for p in ps), max(p['disp_max'] for p in ps))
        row['pads'] = inf['pad']['vm_max_MPa']
        out[case] = row
    return out


def load_case_rows(grade=GRADE):
    cases = FP.side_cases_with_contact(grade, 'strain'); rows = []
    for case in CASES:
        c = cases[case]
        rows.append([case, c['container'], round(c['mass'], 3), round(c['w'], 2), round(FP.Y_PALM - c['Q3'][1], 2), round(c['theta_first_touch'], 3),
                     round(c['theta'], 3), round(c['F'], 2), round(c['N_normal'], 2), round(c['f_inplane'], 2), round(c['f'], 3), round(c['mu_req'], 3),
                     bool(c['slips']), round(float(np.linalg.norm(c['st']['FA'])), 2), round(-float(c['st']['fC']), 2)])
    cols = ['case', 'container', 'mass_kg', 'opening_mm', 'contact_point_from_palm_end_of_pad_mm', 'gear_angle_first_touch_deg',
            f'gear_angle_with_TPU{grade}_deg', 'grip_force_per_jaw_N', 'pad_normal_force_N', 'inplane_friction_per_pad_N', 'weight_friction_per_pad_N',
            'friction_coefficient_needed', 'slips_with_mu_0p5', 'joint_A_force_N', 'link_force_N']
    return cols, rows


if __name__ == '__main__':
    # python report_numbers.py OUT.json: this grade's numbers per grip, with the per-part peaks by group under '_parts'
    # (needs infos_side_jawpad.json, which run_export_jawpad.py writes)
    n = numbers(GRADE)
    n['_parts'] = part_groups(json.load(open(FC / 'infos_side_jawpad.json')))
    json.dump(n, open(sys.argv[1], 'w'), indent=1, default=lambda v: v.item() if hasattr(v, 'item') else v.tolist())
    print('written', sys.argv[1])
