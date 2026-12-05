"""Aluminium Version. Tables of the glued jaw-and-pad results (fea_jawpad) for the 3D report: data/jaw_pad_bonded.csv,
data/jaw_joint_forces.csv and data/fea3d_pad_squeeze.csv (2D section model and 3D glued model side by side)."""
import sys, os, json, csv, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fea_setup import FC, RESULTS
import fea_pad as FP
import fea_jawpad as JPm

SA3 = pathlib.Path(os.environ['GRIP_SA3']) if os.environ.get('GRIP_SA3') else RESULTS / '3D Simulation and Analysis'   # GRIP_SA3: one grade's report folder
GRADE = os.environ.get('GRIP_GRADE', '95A')                                                       # the report's pad grade
CASES = ('Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side')
GR = ('60A', '80A', '85A', '95A')


def res(case, grade, kind):
    return json.load(open(JPm.JP / f'res_{kind}__{case}__TPU{grade}.json'))


def r3(v, n=3):
    return [round(float(x), n) for x in v]


def bonded_table():
    cols = ['case', 'tpu_grade', 'E_TPU_MPa', 'pass', 'jaw_peak_von_mises_MPa', 'jaw_peak_max_principal_MPa', 'jaw_min_principal_MPa',
            'jaw_max_displacement_rel_pockets_mm', 'pad_peak_von_mises_MPa', 'pad_peak_max_principal_MPa', 'pad_min_principal_MPa',
            'pad_max_compressive_strain_pct', 'pad_max_tensile_strain_pct', 'squeeze_mid_height_mm', 'squeeze_max_mm',
            'glue_area_mm2', 'glue_tension_max_MPa', 'glue_tension_p99_MPa', 'glue_compression_max_MPa', 'glue_shear_max_MPa', 'glue_shear_p99_MPa',
            'interface_departure_from_rigid_max_mm', 'interface_departure_from_rigid_rms_mm', 'load_correction_pct', 'cg_iterations', 'unknowns']
    rows = []
    for case in CASES:
        for g in (GRADE,):
            for kind in ('pass1', 'pass2', 'pass2t'):
                fn = JPm.JP / f'res_{kind}__{case}__TPU{g}.json'
                if not fn.exists():
                    continue
                s = json.load(open(fn))
                lab = {'pass1': '1 (pins held, even pressure over the height)', 'pass2': '2 (stress pass, even pressure)',
                       'pass2t': '2 (stress pass, pressure gradient over the height: a = %.3f)' % s.get('pressure_gradient_a', 0.0)}[kind]
                rows.append([case, g, s['E_TPU_MPa'], lab, round(s['vm_max_MPa'], 3), round(s['s1_max_MPa'], 3), round(s['s3_min_MPa'], 3),
                             round(s['max_disp_mm'], 4), round(s['tpu_vm_max_MPa'], 3), round(s['tpu_s1_max_MPa'], 3), round(s['tpu_s3_min_MPa'], 3),
                             round(s['tpu_strain_compression_max_pct'], 2), round(s['tpu_strain_tension_max_pct'], 2), round(s['squeeze_mid_height_mm'], 4),
                             round(s['squeeze_max_mm'], 4), round(s['interface_area_mm2'], 1), round(s['interface_tension_max_MPa'], 4),
                             round(s['interface_tension_p99_MPa'], 4), round(s['interface_compression_max_MPa'], 4), round(s['interface_shear_max_MPa'], 4),
                             round(s['interface_shear_p99_MPa'], 4), round(s['interface_nonrigid_max_mm'], 4), round(s['interface_nonrigid_rms_mm'], 4),
                             round(s['load']['correction_pct'], 3), s['cg_iters'], s['ndof']])
    with open(SA3 / 'data' / 'jaw_pad_bonded.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    return rows


def joint_table():
    cols = ['case', 'model', 'RA_x_N', 'RA_y_N', 'RA_z_N', 'MA_x_Nmm', 'MA_y_Nmm', 'RC_x_N', 'RC_y_N', 'RC_z_N', 'MC_x_Nmm', 'MC_y_Nmm',
            'statics_FA_x_N', 'statics_FA_y_N', 'statics_FC_x_N', 'statics_FC_y_N']
    rows, dev = [], {}
    for case in CASES:
        new = res(case, GRADE, 'pass1'); old = json.load(open(FC / f'res_Jaw_R__{case}.json'))
        FA = np.array(new['FA_statics_local'][:2]); FC_ = np.array(new['u_loc'][:2]) * new['fC_statics']
        ra = ramp_analysis(case, GRADE)
        grad = dict(new, **ra['reactions_after'])
        for tag, j in (('glued pad, pressure gradient over the height (this report)', grad), ('glued pad, even pressure over the height', new),
                       ('pad force on the seat (earlier jaw model)', old)):
            rows.append([case, tag] + r3(j['RA'], 2) + r3(j['MA'][:2], 1) + r3(j['RC'], 2) + r3(j['MC'][:2], 1) + r3(FA, 2) + r3(FC_, 2))
        d_in = max(np.linalg.norm(np.array(new[k][:2]) - np.array(old[k][:2])) / np.linalg.norm(np.array(old[k][:2])) for k in ('RA', 'RC'))
        d_z = max(abs(new[k][2] - old[k][2]) / max(abs(old[k][2]), 1e-9) for k in ('RA', 'RC'))
        d_m = max(np.linalg.norm(np.array(new[k][:2]) - np.array(old[k][:2])) / np.linalg.norm(np.array(old[k][:2])) for k in ('MA', 'MC'))
        st = max(np.linalg.norm(np.array(new['RA'][:2]) - FA) / np.linalg.norm(FA), np.linalg.norm(np.array(new['RC'][:2]) - FC_) / np.linalg.norm(FC_))
        dev[case] = dict(inplane=d_in, z=d_z, moments=d_m, statics=st)
    with open(SA3 / 'data' / 'jaw_joint_forces.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    return rows, dev


def squeeze_table():
    """2D section model (every grade, plane strain and plane stress, from the pad_*.json results of fea_pad) and the glued
    3D model where it was run, side by side."""
    cols = ['case', 'container', 'tpu_grade', 'E_MPa', 'poisson', 'section_model', 'jaw_angle_first_touch_deg', 'jaw_angle_final_deg',
            'closing_past_first_touch_deg', 'horizontal_pad_force_N', 'normal_contact_force_N', 'inplane_friction_N', 'weight_friction_N',
            'friction_coefficient_needed', 'max_squeeze_mm', 'contact_length_mm', 'contact_area_mm2', 'peak_contact_pressure_MPa',
            'mean_contact_pressure_MPa', 'peak_von_mises_MPa', 'max_compressive_strain_pct', 'max_tensile_strain_pct', 'contact_centroid_from_palm_end_mm']
    extra = ['squeeze_3d_glued_mid_height_mm', 'squeeze_3d_glued_max_mm', 'max_compressive_strain_3d_glued_pct', 'peak_von_mises_3d_glued_MPa',
             'glue_tension_max_MPa', 'glue_shear_max_MPa', 'model_3d']
    out = []
    for case in CASES:
        for g in GR:
            for plane, lab in (('strain', 'plane strain'), ('stress', 'plane stress')):
                j = json.load(open(FC / f'pad_{case}__{plane}__TPU{g}.json'))
                r = dict(case=case, container=case.replace('_Side', ''), tpu_grade=g, E_MPa=j['E_MPa'], poisson=j['nu'], section_model=lab,
                         jaw_angle_first_touch_deg=round(j['theta_first_touch_deg'], 3), jaw_angle_final_deg=round(j['theta_deg'], 3),
                         closing_past_first_touch_deg=round(j['closing_past_touch_deg'], 3), horizontal_pad_force_N=round(j['H_N'], 2),
                         normal_contact_force_N=round(j['normal_force_N'], 2), inplane_friction_N=round(j['inplane_friction_N'], 2),
                         weight_friction_N=round(j['weight_friction_N'], 3), friction_coefficient_needed=round(j['mu_required'], 3),
                         max_squeeze_mm=round(j['max_squeeze_mm'], 3), contact_length_mm=round(j['contact_length_mm'], 2),
                         contact_area_mm2=round(j['contact_area_mm2'], 1), peak_contact_pressure_MPa=round(j['peak_pressure_MPa'], 3),
                         mean_contact_pressure_MPa=round(j['mean_pressure_MPa'], 3), peak_von_mises_MPa=round(j['vm_max_MPa'], 2),
                         max_compressive_strain_pct=round(j['strain_compression_max_pct'], 1), max_tensile_strain_pct=round(j['strain_tension_max_pct'], 1),
                         contact_centroid_from_palm_end_mm=round(FP.Y_PALM - j['contact_centroid_local'][1], 2))
                kind = 'pass2t' if (JPm.JP / f'res_pass2t__{case}__TPU{g}.json').exists() else 'pass1'
                if plane == 'strain' and (JPm.JP / f'res_{kind}__{case}__TPU{g}.json').exists():
                    s = res(case, g, kind)
                    r.update(squeeze_3d_glued_mid_height_mm=round(s['squeeze_mid_height_mm'], 3), squeeze_3d_glued_max_mm=round(s['squeeze_max_mm'], 3),
                             max_compressive_strain_3d_glued_pct=round(s['tpu_strain_compression_max_pct'], 1), peak_von_mises_3d_glued_MPa=round(s['tpu_vm_max_MPa'], 2),
                             glue_tension_max_MPa=round(s['interface_tension_max_MPa'], 3), glue_shear_max_MPa=round(s['interface_shear_max_MPa'], 3),
                             model_3d='stress pass, pressure gradient over the height' if kind == 'pass2t' else 'first pass, even pressure over the height (only the mid-height squeeze is comparable)')
                else:
                    r.update({k: '' for k in extra})
                out.append(r)
    with open(SA3 / 'data' / 'fea3d_pad_squeeze.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols + extra); w.writeheader(); w.writerows(out)
    return out




# ------------------------------------------------------------------ squeeze along the pad face, from the 3D model
_FACE = {}


def face_mesh():
    """Triangles of the pad's contact face (x = 0) in the jaw-and-pad mesh, as (vertex ids, triangles)."""
    if 'f' not in _FACE:
        X, T, mat = JPm.load_mesh()
        Tt = T[mat == JPm.MAT_TPU]
        F = np.vstack([Tt[:, [1, 2, 3]], Tt[:, [0, 2, 3]], Tt[:, [0, 1, 3]], Tt[:, [0, 1, 2]]])
        key = np.sort(F, 1); _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
        B = F[idx[cnt == 1]]
        onf = np.abs(X[:, 0]) < 2e-3
        Ff = B[onf[B].all(1)]
        _FACE['f'] = (X, Ff)
    return _FACE['f']


def face_profile_3d(case, grade, kind='pass1', z=23.0, n=1201):
    """Squeeze (relative to the bonded interface) along the pad face at height z: distance from the palm end, squeeze."""
    from matplotlib.tri import Triangulation, LinearTriInterpolator
    X, Ff = face_mesh(); d = np.load(JPm.JP / f'res_{kind}__{case}__TPU{grade}.npz')
    used = np.unique(Ff); remap = -np.ones(len(X), np.int64); remap[used] = np.arange(len(used))
    tri = Triangulation(X[used, 1], X[used, 2], remap[Ff])
    y = np.linspace(FP.Y_TIP, FP.Y_PALM, n)
    sq = np.asarray(LinearTriInterpolator(tri, d['u_pad'][used, 0].astype(float))(y, np.full(n, z)).filled(np.nan))
    return FP.Y_PALM - y, sq


# ------------------------------------------------------------------ mid-height section of the jaw and pad (for figure 2)
def section_z(case, grade='95A', kind='pass2', z=23.0, field='vm'):
    """Cut both material blocks at height z: per material, triangle points (x, y), triangles and the field at the points."""
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
    X, T, mat = JPm.load_mesh(); d = np.load(JPm.JP / f'res_{kind}__{case}__TPU{grade}.npz')
    out = {}
    for k, tag in ((JPm.MAT_JAW, 'jaw'), (JPm.MAT_TPU, 'tpu')):
        Tm = T[mat == k]
        ug = vtk.vtkUnstructuredGrid(); pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(X), deep=True)); ug.SetPoints(pts)
        arr = np.hstack([np.full((len(Tm), 1), 4, np.int64), Tm]).ravel()
        ca = vtk.vtkCellArray(); ca.SetCells(len(Tm), numpy_to_vtkIdTypeArray(arr, deep=True)); ug.SetCells(vtk.VTK_TETRA, ca)
        v = np.nan_to_num(d[f'{field}_{tag}'].astype(float)); va = numpy_to_vtk(v, deep=True); va.SetName('f'); ug.GetPointData().SetScalars(va)
        pl = vtk.vtkPlane(); pl.SetOrigin(0, 0, z); pl.SetNormal(0, 0, 1)
        cut = vtk.vtkCutter(); cut.SetCutFunction(pl); cut.SetInputData(ug)
        tf = vtk.vtkTriangleFilter(); tf.SetInputConnection(cut.GetOutputPort()); tf.Update()
        pd = tf.GetOutput()
        P = vtk_to_numpy(pd.GetPoints().GetData()); F = vtk_to_numpy(pd.GetPolys().GetData()).reshape(-1, 4)[:, 1:]
        out[tag] = (P[:, :2], F, vtk_to_numpy(pd.GetPointData().GetScalars()))
    return out


# ------------------------------------------------------------------ bond stresses along the pad (for figure 6)
def bond_profiles(case, grade='95A', kind='pass2', dy=1.0):
    """Glue-line stresses along the pad, per face of the jaw's finger that the pad wraps: 'front' (the contact side, where the
    pad's working part with its cells is glued on), 'back', the rounded 'tip' and the finger's top and bottom faces under the
    pad's flanges ('flanges'). For each 1 mm of y: the largest tension, the largest compression and the largest shear over the
    pad's height. Position = distance from the palm end of the pad."""
    d = np.load(JPm.JP / f'res_{kind}__{case}__TPU{grade}.npz')
    c, n, sn, tau = d['if_cen'].astype(float), d['if_n'].astype(float), d['if_sn'].astype(float), d['if_tau'].astype(float)
    wall = np.where(np.abs(n[:, 2]) > 0.7, 'flanges', np.where(c[:, 1] < -142.2, 'tip', np.where(n[:, 0] > 0, 'front', 'back')))
    pos = FP.Y_PALM - c[:, 1]
    edges = np.arange(0.0, FP.Y_PALM - FP.Y_TIP + dy, dy); mid = 0.5 * (edges[1:] + edges[:-1])
    out = {}
    for w in ('front', 'back', 'tip', 'flanges'):
        m = wall == w
        k = np.digitize(pos[m], edges) - 1
        T = np.full(len(mid), np.nan); Cm = np.full(len(mid), np.nan); S = np.full(len(mid), np.nan)
        for i in range(len(mid)):
            s = k == i
            if s.any():
                T[i] = sn[m][s].max(); Cm[i] = sn[m][s].min(); S[i] = tau[m][s].max()
        out[w] = (mid, T, Cm, S)
    return out, dict(tension_max=float(sn.max()), compression_max=float(-sn.min()), shear_max=float(tau.max()),
                     where_tension=c[np.argmax(sn)].tolist(), where_shear=c[np.argmax(tau)].tolist())


# ------------------------------------------------------------------ pressure over the pad height: tilt-free combination
def face_tilt(u_pad, case, grade='95A'):
    """Squeeze across the pad height in the contact zone: least-squares line sq = s0 + s1 (z - 23) over the face vertices
    whose y lies in the 2D contact strip, weighted by the 2D contact pressure there. Returns s0 (mm), s1 (mm/mm)."""
    X, T, mat = JPm.load_mesh(); CL = JPm.ContactLoad(case, grade)
    face = (np.abs(X[:, 0]) < 2e-3)
    pr, dist = CL.pressure(X[face, :2]); w = np.where(dist < 0.02, np.maximum(pr, 0.0), 0.0)
    z = X[face, 2] - 23.0; sq = u_pad[face, 0].astype(float)
    A = np.c_[np.ones_like(z), z] * np.sqrt(w)[:, None]
    s0, s1 = np.linalg.lstsq(A, sq * np.sqrt(w), rcond=None)[0]
    return float(s0), float(s1)


def ramp_analysis(case, grade='95A'):
    """Pressure gradient over the height, p(y, z) = p(y) (1 + a (z - 23)/h), h = half the pad height (6.5 mm here), that keeps the loaded face straight
    (no tilt against a rigid upright container), from the uniform (pass 1) and ramp solutions by superposition."""
    u0 = np.load(JPm.JP / f'res_pass1__{case}__TPU{grade}.npz')['u_pad']; u1 = np.load(JPm.JP / f'res_ramp1__{case}__TPU{grade}.npz')['u_pad']
    j0 = json.load(open(JPm.JP / f'res_pass1__{case}__TPU{grade}.json')); j1 = json.load(open(JPm.JP / f'res_ramp1__{case}__TPU{grade}.json'))
    s00, s01 = face_tilt(u0, case, grade); s10, s11 = face_tilt(u1, case, grade)
    a_star = -s01 / s11
    a_use = float(np.clip(a_star, -1.0, 1.0))
    comb = {k: (np.array(j0[k]) + a_use * np.array(j1[k])).tolist() for k in ('RA', 'MA', 'RC', 'MC')}
    s_c0, s_c1 = s00 + a_use * s10, s01 + a_use * s11
    return dict(case=case, grade=grade, tilt_uniform_mm_per_mm=s01, squeeze_centre_uniform=s00, tilt_ramp_mm_per_mm=s11,
                a_star=a_star, a_used=a_use, line_of_action_shift_mm=a_use * 1.5, tilt_after_mm_per_mm=s_c1, squeeze_centre_after=s_c0,
                squeeze_top_uniform=s00 + 0.5 * FP.T_PAD * s01, squeeze_bottom_uniform=s00 - 0.5 * FP.T_PAD * s01,
                squeeze_top_after=s_c0 + 0.5 * FP.T_PAD * s_c1, squeeze_bottom_after=s_c0 - 0.5 * FP.T_PAD * s_c1,
                reactions_uniform={k: j0[k] for k in ('RA', 'MA', 'RC', 'MC')}, reactions_after=comb,
                reactions_per_unit_a={k: j1[k] for k in ('RA', 'MA', 'RC', 'MC')})


if __name__ == '__main__':
    bonded_table(); print(joint_table()[1]); squeeze_table()
