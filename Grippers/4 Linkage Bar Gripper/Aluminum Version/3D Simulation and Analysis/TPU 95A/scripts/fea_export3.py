"""Export of the side grips with each jaw and its bonded TPU pad as one two-material part (fea_jawpad results).

Aluminium Version. Builds on fea_export (aluminium parts, context, writers) and fea_export2 (pad colours, container
strips). The jaw (6061-T6) and its glued wrap-around pad (TPU) come from one 3D mesh and one solution (stress pass with the pressure gradient over the pad height, for
the pad grade GRADE, set by the environment variable GRIP_GRADE; 95A by default): the pads deform with the jaws and carry
their own stresses, strains and squeeze. The left jaw and pad are the mirror image of the right ones. The four-grade
comparison uses the first pass of each grade (pins held), with each pad drawn relative to its bonded interface."""
import json, math, os
import numpy as np
import trimesh, vtk
from vtk.util.numpy_support import numpy_to_vtk
import matplotlib
import fea_export as FX
import fea_export2 as FX2
from fea_export import *            # noqa: F401,F403
import fea_pad as FP
import fea_jawpad as JPm

GRADE = os.environ.get('GRIP_GRADE', '95A')
OTHERS = [g for g in ('95A', '85A', '60A') if g != GRADE]       # the other versions of the package
COVER_M3 = [(24.93, 24.48), (-24.93, 24.48), (24.93, 40.48), (-24.93, 40.48), (18.93, 32.48), (-18.93, 32.48)]
GRADE_ORDER = FX2.GRADE_ORDER
PAD_NAMES = FX2.PAD_NAMES
_M = {}


def jawpad_mesh():
    if 'mesh' not in _M:
        _M['mesh'] = JPm.load_mesh()
    return _M['mesh']


def block(mt):
    """Vertices and tets of one material (local numbering), and their indices in the full vertex list."""
    X, T, mat = jawpad_mesh()
    Tm = T[mat == mt]; used = np.unique(Tm); remap = -np.ones(len(X), np.int64); remap[used] = np.arange(len(used))
    return X[used], remap[Tm], used


def result(case, grade=GRADE, kind='pass2t'):
    tag = f'{kind}__{case}__TPU{grade}'
    return np.load(JPm.JP / f'res_{tag}.npz'), json.load(open(JPm.JP / f'res_{tag}.json'))


# ------------------------------------------------------------------ the jaws: aluminium block of the jaw-and-pad model
_analysed_part = getattr(FX, '_analysed_part_tetgen', FX.analysed_part)   # original loader (TetGen meshes): every part but the jaws
FX._analysed_part_tetgen = _analysed_part


def analysed_part(name, case):
    if MIRRORED.get(name, name) != 'Jaw_R' or not case:
        return _analysed_part(name, case)
    nd, el, used = block(JPm.MAT_JAW); d, s = result(case)
    disp = d['disp'][used].astype(float); vm = np.maximum(d['vm_jaw'][used].astype(float), 0.0)
    s1 = d['s1_jaw'][used].astype(float); s3 = d['s3_jaw'][used].astype(float)
    sf = np.minimum(ALU['yield_'] / np.maximum(vm, 1e-6), 999.0)            # aluminium 6061-T6: von Mises against yield
    side = 'R'
    if name == 'Jaw_L':
        nd, el = mirror_mesh(nd, el); disp[:, 0] *= -1; side = 'L'
    return dict(nodes=nd, elems=el, body='jaw', side=side, disp=disp, vm=vm, s1=s1, s3=s3, sf=sf)


FX.analysed_part = analysed_part           # fea_report.render_overview_panel and fea_export.render_case use it
FX2.analysed_part = analysed_part


# ------------------------------------------------------------------ the pads: TPU block of the same model
def pad_fields(case, grade=GRADE, kind='pass2t'):
    nd, el, used = block(JPm.MAT_TPU); d, s = result(case, grade, kind)
    disp = d['disp'][used].astype(float); upad = d['u_pad'][used].astype(float)
    CL = JPm.ContactLoad(case, grade); pr, dist = CL.pressure(nd[:, :2])
    pres = np.where(dist < 0.02, np.maximum(pr, 0.0), 0.0)
    f = {'Squeeze_mm': upad[:, 0], 'Contact_Pressure': pres, 'von_Mises': np.maximum(d['vm_tpu'][used], 0.0),
         'Max_Principal': d['s1_tpu'][used], 'Min_Principal': d['s3_tpu'][used],
         'Max_Tensile_Strain_pct': 100 * d['e1_tpu'][used], 'Max_Compressive_Strain_pct': -100 * d['e3_tpu'][used]}
    return nd, el, disp, upad, {k: np.asarray(v, float) for k, v in f.items()}, s, CL


def pad_parts(case, c, k, theta):
    """Both pads posed at 'theta': true displacement (with the jaw, relative to its joint pockets) and display
    displacement (k times the jaw's motion at the bonded interface plus the true squeeze), global axes."""
    nd, el, disp, upad, fld, s, CL = pad_fields(case)
    out = {}
    for name, mirror, side in (('TPU_Pad_Dome_R', False, 'R'), ('TPU_Pad_Dome_L', True, 'L')):
        X, E = mirror_mesh(nd, el) if mirror else (nd, el)
        sgn = np.array([-1.0, 1.0, 1.0]) if mirror else np.ones(3)
        U, Up = disp * sgn, upad * sgn
        Mx = loc_matrix(M.tf('jaw', side, theta)); R3 = Mx[:3, :3]
        out[name] = dict(X=apply(Mx, X), W=E, F=boundary_faces(E), U=U @ R3.T, Ud=(k * U - (k - 1) * Up) @ R3.T, fields=fld, summary=s)
    return out


def display_theta(case, c):
    """Jaw angle for the scenes (as fea_export2.display_theta): the pad contact was solved with a rigid jaw, but the jaw
    also bends outward under the pad force, so it closes a little further for the same squeeze."""
    nd, el, disp, upad, fld, s, CL = pad_fields(case)
    Q = CL.Q3; j = int(np.argmin(np.linalg.norm(nd - Q, axis=1)))
    uQ = disp[j] - upad[j]                                       # the jaw's own movement at the contact (squeeze removed)
    cn, yc, th = c['container'], c['yc'], c['theta']

    def gap(theta):
        R, t, phi = FP.jaw_rt(theta); return FP.sdf(cn, (R @ Q[:2] + t - [0.0, yc])[None])
    g0, ng = gap(th); R, t, phi = FP.jaw_rt(th); nl = (ng @ R)[0]
    dn = float(uQ[:2] @ nl)
    h = 1e-3; dg = (gap(th + h)[0][0] - gap(th - h)[0][0]) / (2 * h)
    return th - dn / dg, dn


SQ_SCALE = {'95A': 0.6, '85A': 1.2, '80A': 1.5, '60A': 3.0}.get(GRADE, 1.5)   # mm, top of the squeeze colour scale in the case scenes


# ------------------------------------------------------------------ one side case
def export_case(case, c, surf, log=print):
    out = PKG / 'results' / case; out.mkdir(parents=True, exist_ok=True)
    th, dn = display_theta(case, c)
    parts = {nm: analysed_part(nm, case) for nm in ANALYSED}
    dmax = max(float(np.linalg.norm(p['disp'], axis=1).max()) for p in parts.values())
    vmax = VM_SCALE; k = nice_factor(dmax)
    pads = pad_parts(case, c, k, th)
    entries = []
    scenes = {'deformed': trimesh.Scene(), 'true': trimesh.Scene(), 'undeformed': trimesh.Scene()}
    for nm, p in parts.items():
        Mx = loc_matrix(M.tf(p['body'], p['side'], th))
        X = apply(Mx, p['nodes']); U = p['disp'] @ Mx[:3, :3].T
        pdata = {'Displacement': U, 'Displacement_Magnitude': np.linalg.norm(U, axis=1), 'Display_Displacement': k * U,
                 'von_Mises': p['vm'], 'Max_Principal': p['s1'], 'Min_Principal': p['s3'], 'Safety_Factor': p['sf']}
        fn = f'{safe(nm)}.vtu'; vtu(out / fn, X, p['elems'], vtk.VTK_TETRA, pdata); entries.append((nm, fn))
        bf = boundary_faces(p['elems']); used = np.unique(bf); remap = -np.ones(len(X), np.int64); remap[used] = np.arange(len(used))
        col = colours(p['vm'][used], vmax)
        for key, XX in (('deformed', X + k * U), ('true', X + U), ('undeformed', X)):
            scenes[key].add_geometry(trimesh.Trimesh(XX[used], remap[bf], vertex_colors=col, process=False), node_name=nm, geom_name=nm)
    vtm(out / f'{case}_results.vtm', entries)
    pentries = []
    for nm, q in pads.items():
        pdata = {'Displacement': q['U'], 'Displacement_Magnitude': np.linalg.norm(q['U'], axis=1), 'Display_Displacement': q['Ud'], **q['fields']}
        fn = f'{nm}.vtu'; FX2.vtu32(out / fn, q['X'], q['W'], vtk.VTK_TETRA, pdata); pentries.append((nm, fn))
        used = np.unique(q['F']); remap = -np.ones(len(q['X']), np.int64); remap[used] = np.arange(len(used))
        col = FX2.sq_colours(q['fields']['Squeeze_mm'][used], SQ_SCALE)
        for key, XX in (('deformed', q['X'] + q['Ud']), ('true', q['X'] + q['U']), ('undeformed', q['X'])):
            scenes[key].add_geometry(trimesh.Trimesh(XX[used], remap[q['F']], vertex_colors=col, process=False), node_name=nm, geom_name=nm)
    vtm(out / f'{case}_pads.vtm', pentries)
    # context: every other part, posed, merged into one file with its CAD colour
    PV, PF, PC, PI = [], [], [], []; off = 0
    skip = set(ANALYSED) | set(PAD_NAMES)
    for it in surf:
        if it['name'] in skip:
            continue
        Mx = loc_matrix(M.tf(it['body'], it['side'], th)); V = apply(Mx, it['V'].astype(float))
        PV.append(V); PF.append(it['F'] + off); off += len(V)
        PC.append(np.repeat((np.asarray(it['rgb']) * 255).astype(np.uint8)[None, :], len(it['F']), 0)); PI.append(np.full(len(it['F']), it['i']))
        tm = trimesh.Trimesh(V, it['F'], process=False)
        tm.visual.face_colors = np.r_[(lighten(it['rgb']) * 255).astype(np.uint8), 255]
        for sc in scenes.values():
            sc.add_geometry(tm, node_name=f"{it['i']:03d}_{it['name']}", geom_name=f"{it['i']:03d}_{it['name']}")
    V = np.vstack(PV); F = np.vstack(PF)
    ug = vtk.vtkUnstructuredGrid(); vp = vtk.vtkPoints(); vp.SetData(numpy_to_vtk(V, deep=True)); ug.SetPoints(vp)
    from vtk.util.numpy_support import numpy_to_vtkIdTypeArray
    arr = np.hstack([np.full((len(F), 1), 3, np.int64), F.astype(np.int64)]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(arr, deep=True)); ug.SetCells(vtk.VTK_TRIANGLE, ca)
    rgb = numpy_to_vtk(np.vstack(PC), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR); rgb.SetName('RGB'); ug.GetCellData().AddArray(rgb)
    pid = numpy_to_vtk(np.concatenate(PI).astype(np.int32), deep=True); pid.SetName('PartIndex'); ug.GetCellData().AddArray(pid)
    w = vtk.vtkXMLUnstructuredGridWriter(); w.SetFileName(str(out / 'context_parts.vtu')); w.SetInputData(ug)
    w.SetDataModeToAppended(); w.EncodeAppendedDataOff(); w.SetCompressorTypeToZLib(); w.Write()
    gdir = PKG / 'glb'; gdir.mkdir(exist_ok=True)
    scenes['deformed'].export(str(gdir / f'{case}_deformed_x{k}.glb'))
    scenes['true'].export(str(gdir / f'{case}_true_scale.glb'))
    scenes['undeformed'].export(str(gdir / f'{case}_undeformed.glb'))
    colourbar(vmax, gdir / f'{case}_colour_scale_von_Mises.png', case, k)
    FX2.colourbar_squeeze(SQ_SCALE, gdir / f'{case}_colour_scale_pad_squeeze.png',
                          f'TPU {GRADE} pad squeeze (mm), {case}; drawn at true scale in every GLB')
    ps = pads['TPU_Pad_Dome_R']['summary']; s2 = json.load(open(FC / f'pad_{case}__strain__TPU{GRADE}.json'))
    Mr = loc_matrix(M.tf('jaw', 'R', th)); Qg = apply(Mr, np.array([[*s2['contact_centroid_local'], 23.0]]))[0]
    info = dict(case=case, theta_deg=th, theta_pad_solve_deg=c['theta'], jaw_deflection_at_contact_mm=dn, theta_design_deg=c['theta_design'],
                theta_first_touch_deg=c['theta_first_touch'], opening_mm=c['w'], container_centre_y_mm=c['yc'], grip_force_N=c['F'],
                grip_force_design_N=c['F_design'], pad_normal_force_N=c['N_normal'], inplane_friction_per_pad_N=c['f_inplane'],
                weight_friction_per_pad_N=c['f'], mu_required=c['mu_req'], slips_at_mu_0p5=c['slips'],
                link_force_N=-float(c['st']['fC']), joint_A_force_N=float(np.linalg.norm(c['st']['FA'])),
                max_displacement_mm=dmax, vm_scale_max_MPa=vmax, exaggeration=k, pad_squeeze_scale_mm=SQ_SCALE,
                pad_view_focus=[float(Qg[0]), float(Qg[1])],
                pad=dict(grade=GRADE, E_MPa=FP.GRADES[GRADE]['E'], nu=FP.NU_TPU, model='3D, glued to the jaw (one two-material mesh)',
                         max_squeeze_mm=ps['squeeze_max_mm'], squeeze_mid_height_mm=ps['squeeze_mid_height_mm'],
                         squeeze_2d_plane_strain_mm=s2['max_squeeze_mm'], contact_length_mm=s2['contact_length_mm'],
                         contact_area_mm2=s2['contact_area_mm2'], peak_pressure_MPa=s2['peak_pressure_MPa'], mean_pressure_MPa=s2['mean_pressure_MPa'],
                         vm_max_MPa=ps['tpu_vm_max_MPa'], compressive_strain_max_pct=ps['tpu_strain_compression_max_pct'],
                         tensile_strain_max_pct=ps['tpu_strain_tension_max_pct'], interface_area_mm2=ps['interface_area_mm2'],
                         interface_tension_max_MPa=ps['interface_tension_max_MPa'], interface_shear_max_MPa=ps['interface_shear_max_MPa'],
                         jaw_closing_past_first_touch_deg=s2['closing_past_touch_deg']),
                parts={nm: dict(vm_max=float(p['vm'].max()), s1_max=float(p['s1'].max()), sf_min=float(p['sf'].min()),
                                disp_max=float(np.linalg.norm(p['disp'], axis=1).max())) for nm, p in parts.items()})
    json.dump(info, open(out / f'{case}_summary.json', 'w'), indent=1)
    log('  %-20s exported: %d aluminium parts + 2 TPU pads (3D, glued), %d context triangles, max aluminium disp %.3f mm (x%d), pad squeeze %.3f mm' % (
        case, len(parts), len(F), dmax, k, ps['squeeze_max_mm']))
    return info


# ------------------------------------------------------------------ the four TPU grades
def export_pad_grades(case, c, log=print):
    """The right pad of each TPU grade at true scale, relative to its bonded interface (the jaw's frame), side by side
    along z, each with the strip of container surface it is pressed against at its own final jaw angle."""
    out = PKG / 'results' / case / 'pad_grades'; out.mkdir(parents=True, exist_ok=True)
    outline = FX2.container_outline(c['container'])
    res = {}
    for g in GRADE_ORDER:
        nd, el, disp, upad, fld, s, CL = pad_fields(case, g, 'pass1')
        res[g] = (nd, el, upad, fld, s, json.load(open(FC / f'pad_{case}__strain__TPU{g}.json')))
    sq_scale = FX.nice_ceil(max(r[4]['squeeze_max_mm'] for r in res.values()))
    pr_scale = FX.nice_ceil(max(r[5]['peak_pressure_MPa'] for r in res.values()))
    Qc = np.array(res[GRADE][5]['contact_centroid_local'])
    entries, grades = [], []; scene = trimesh.Scene()
    for i, g in enumerate(GRADE_ORDER):
        nd, el, upad, fld, s, s2 = res[g]; dz = FX2.GRADE_DZ * i
        X = nd + np.array([0.0, 0.0, dz])
        pdata = {'Displacement': upad, 'Displacement_Magnitude': np.linalg.norm(upad, axis=1), **fld}
        fn = f'pad_TPU{g}.vtu'; FX2.vtu32(out / fn, X, el, vtk.VTK_TETRA, pdata); entries.append((f'TPU {g} pad', fn))
        F = boundary_faces(el); used = np.unique(F); remap = -np.ones(len(X), np.int64); remap[used] = np.arange(len(used))
        scene.add_geometry(trimesh.Trimesh((X + upad)[used], remap[F], vertex_colors=FX2.sq_colours(fld['Squeeze_mm'][used], sq_scale), process=False),
                           node_name=f'TPU {g} pad', geom_name=f'TPU {g} pad')
        R, tt, phi = FP.jaw_rt(s2['theta_deg'])
        G = outline + [0.0, c['yc']]; Lc = (G - tt) @ R
        idx = np.where(np.linalg.norm(Lc - Qc, axis=1) < 16.0)[0]
        runs = np.split(idx, np.where(np.diff(idx) != 1)[0] + 1); Lr = Lc[max(runs, key=len)]
        z0, z1 = FP.Z_LO - 1.5 + dz, FP.Z_HI + 1.5 + dz; m = len(Lr)
        CX = np.vstack([np.c_[Lr, np.full(m, z0)], np.c_[Lr, np.full(m, z1)]])
        CF = np.vstack([np.c_[np.arange(m - 1), np.arange(1, m), np.arange(1, m) + m], np.c_[np.arange(m - 1), np.arange(1, m) + m, np.arange(m - 1) + m]])
        cfn = f'container_TPU{g}.vtu'; FX2.vtu32(out / cfn, CX, CF, vtk.VTK_TRIANGLE); entries.append((f'TPU {g} container surface', cfn))
        tm = trimesh.Trimesh(CX, CF, process=False); tm.visual.face_colors = [190, 205, 225, 110]
        scene.add_geometry(tm, node_name=f'TPU {g} container', geom_name=f'TPU {g} container')
        grades.append(dict(grade=g, E_MPa=FP.GRADES[g]['E'], max_squeeze_mm=s['squeeze_max_mm'], squeeze_mid_height_mm=s['squeeze_mid_height_mm'],
                           squeeze_2d_plane_strain_mm=s2['max_squeeze_mm'], contact_length_mm=s2['contact_length_mm'],
                           peak_pressure_MPa=s2['peak_pressure_MPa'], theta_deg=s2['theta_deg'], z_offset_mm=dz, label_y=0.08 + 0.2 * i))
    vtm(out / f'{case}_pad_grades.vtm', entries)
    scene.export(str(out / f'{case}_pad_grades_true_scale.glb'))
    FX2.colourbar_squeeze(sq_scale, out / f'{case}_pad_grades_colour_scale.png', f'pad squeeze (mm), {case}, true scale; pads 14 mm apart: 60A, 80A, 85A, 95A')
    info = dict(case=case, model='3D, pad glued to the jaw; drawn relative to the glued interface',
                frame='right jaw, closed pose (contact face at x = 0); pads offset along z',
                squeeze_scale_mm=sq_scale, pressure_scale_MPa=pr_scale, focus=[float(Qc[0]) + 4.0, float(Qc[1]), 23.0 + 1.5 * FX2.GRADE_DZ],
                grades=grades)
    json.dump(info, open(out / f'{case}_pad_grades.json', 'w'), indent=1)
    log('  %-20s pad grade comparison exported (squeeze scale %.2f mm, pressure scale %.2f MPa)' % (case, sq_scale, pr_scale))
    return info


# ------------------------------------------------------------------ overview render for the report (figure 12)
def render_overview(case, c, surf, path, vmax, k, container_parts, size=(900, 1000), scale=100.0):
    """As fea_report.render_overview_panel, with the bonded pads drawn deformed with their jaws in their CAD colour."""
    from vtk.util.numpy_support import numpy_to_vtk as n2v
    th, _ = display_theta(case, c); parts = {nm: analysed_part(nm, case) for nm in ANALYSED}
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.AddRenderer(ren); rw.SetMultiSamples(0)
    lut = matplotlib.colormaps[CMAP]
    for nm, p in parts.items():
        if nm == 'Frame_Plate_Front':
            continue
        Mx = loc_matrix(M.tf(p['body'], p['side'], th)); X = apply(Mx, p['nodes']) + k * (p['disp'] @ Mx[:3, :3].T)
        pd = tri_pd(X, boundary_faces(p['elems']))
        col = (lut(np.clip(p['vm'] / vmax, 0, 1))[:, :3] * 255).astype(np.uint8)
        ca = n2v(col, deep=True, array_type=vtk.VTK_UNSIGNED_CHAR); ca.SetName('col'); pd.GetPointData().SetScalars(ca)
        add_actor(ren, pd, None)
    pad_rgb = next(it['rgb'] for it in surf if it['name'] == 'TPU_Pad_Dome_R')
    for nm, q in pad_parts(case, c, k, th).items():
        add_actor(ren, tri_pd(q['X'] + q['Ud'], q['F']), tuple(lighten(pad_rgb, 0.25)))
    for it in surf:
        if it['name'] in ANALYSED or it['name'] in PAD_NAMES or it['name'].startswith('N20_MotorCover'):
            continue
        if float(it['V'][:, 2].mean()) > 33.4:
            continue                                   # front-plate hardware, hidden with the front plate
        Mx = loc_matrix(M.tf(it['body'], it['side'], th))
        add_actor(ren, tri_pd(apply(Mx, it['V'].astype(float)), it['F']), tuple(lighten(it['rgb'], 0.55)))
    Mc = FX.placed_container(c)
    for nm, (s, rgba, mat, rho) in container_parts.items():
        vs, tris = s.tessellate(0.1, 0.4)
        V = apply(Mc, np.array([[v.x, v.y, v.z] for v in vs]))
        add_actor(ren, tri_pd(V, np.array(tris)), tuple(rgba[:3]), opacity=0.18)
    kit = vtk.vtkLightKit(); kit.SetKeyLightIntensity(0.9); kit.AddLightsToRenderer(ren)
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(0, -55, 23); cam.SetPosition(0, -55, 23 + 900); cam.SetViewUp(0, 1, 0)
    cam.Elevation(-38); cam.Azimuth(28); cam.OrthogonalizeViewUp(); cam.SetViewAngle(20)
    cam.ParallelProjectionOn(); cam.SetParallelScale(scale)
    ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(6); ren.ResetCameraClippingRange(); rw.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(rw); w2i.SetInputBufferTypeToRGB(); w2i.ReadFrontBufferOff(); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(str(path)); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write(); rw.Finalize()


# ------------------------------------------------------------------ the bond: interface facets with their stresses
def interface_triangles():
    """Interface facets of the jaw-and-pad mesh, in the order fea_jawpad stores the bond stresses (skfem facet order)."""
    if 'if' not in _M:
        from skfem import MeshTet
        X, T, mat = jawpad_mesh()
        m = MeshTet(X.T.copy(), T.T.copy())
        f2t = m.f2t; inner = f2t[1] >= 0
        fac = np.where(inner & (mat[np.maximum(f2t[1], 0)] != mat[f2t[0]]))[0]
        _M['if'] = m.facets[:, fac].T.copy()
    return _M['if']


def export_bond(case, out, theta):
    """The bonded interface of both jaws, posed, with the bond stresses as cell data: <case>_bond.vtm."""
    X, T, mat = jawpad_mesh(); tri = interface_triangles(); d, s = result(case)
    used = np.unique(tri); remap = -np.ones(len(X), np.int64); remap[used] = np.arange(len(used))
    P0, F0 = X[used], remap[tri]
    entries = []
    for name, mirror, side in (('Bond_R', False, 'R'), ('Bond_L', True, 'L')):
        Pm, Fm = (P0 * np.array([-1.0, 1.0, 1.0]), F0[:, [0, 2, 1]]) if mirror else (P0, F0)
        Mx = loc_matrix(M.tf('jaw', side, theta))
        ug = vtk.vtkUnstructuredGrid(); vp = vtk.vtkPoints(); vp.SetData(numpy_to_vtk(np.ascontiguousarray(apply(Mx, Pm), np.float32), deep=True)); ug.SetPoints(vp)
        from vtk.util.numpy_support import numpy_to_vtkIdTypeArray
        arr = np.hstack([np.full((len(Fm), 1), 3, np.int64), Fm.astype(np.int64)]).ravel()
        ca = vtk.vtkCellArray(); ca.SetCells(len(Fm), numpy_to_vtkIdTypeArray(arr, deep=True)); ug.SetCells(vtk.VTK_TRIANGLE, ca)
        for nm, a in (('Bond_Normal_MPa', d['if_sn']), ('Bond_Shear_MPa', d['if_tau'])):
            va = numpy_to_vtk(np.ascontiguousarray(a, np.float32), deep=True); va.SetName(nm); ug.GetCellData().AddArray(va)
        w = vtk.vtkXMLUnstructuredGridWriter(); w.SetFileName(str(out / f'{name}.vtu')); w.SetInputData(ug)
        w.SetDataModeToAppended(); w.EncodeAppendedDataOff(); w.SetCompressorTypeToZLib(); w.Write()
        entries.append((name.replace('_', ' '), f'{name}.vtu'))
    vtm(out / f'{case}_bond.vtm', entries)


# ------------------------------------------------------------------ README of the ParaView package
def plate_far_vm(case, gap=5.0):
    """Largest von Mises of the two frame plates more than 'gap' mm from the six M3 screw axes into the motor cover."""
    best = 0.0
    for nm in ('Frame_Plate_Front', 'Frame_Plate_Back'):
        p = FX.analysed_part(nm, case); X = p['nodes']
        d = np.min([np.hypot(X[:, 0] - x, X[:, 1] - y) for x, y in COVER_M3], axis=0)
        best = max(best, float(p['vm'][d > gap].max()))
    return best


def write_readme(cases, infos, checks):
    leans = [json.load(open(JPm.FC / f'pad_{k}__strain__TPU{GRADE}.json'))['phi_deg'] for k in cases]      # pad lean at the final angle
    g3 = [g for g in ('60A', '80A', '85A', '95A') if all((JPm.JP / f'res_pass2t__{k}__TPU{g}.json').exists() for k in cases)]   # grades with the bonded 3D model
    L = [f'# Gripper V5d6 (N20), Aluminium Version: 3D finite-element results for ParaView, TPU {GRADE} pads', '',
         f'This is the TPU {GRADE} version of the package: the jaws\' pads are TPU {GRADE}, and every result, the jaws\' angles and the grip forces are those of TPU {GRADE} pads. The other versions are in ' + ' and '.join(f'`../TPU {g}`' for g in OTHERS) + ', with the same layout.', '',
         'Three load cases, all side grips: the gripper is horizontal with its front plate up and holds a US 12 oz can, a 1 L Marasca olive-oil bottle or a Chartreuse 70 cl bottle at its centre of gravity. Every part of `Assembly_GripperV5d6_N20_AluminumSheet` is in each scene.',
         'Fifteen aluminium parts (6061-T6) carry stress results: jaws, links, gear arms, worm wheels, the worm and both frame plates. Each TPU pad wraps the tip of its jaw and is glued to it, so each jaw and its pad were solved as one part with two materials: the pads carry their own stresses, strains and squeeze against the container, for TPU ' + GRADE + ' in the scenes and for 60A, 80A, 85A and 95A side by side in `pad_grades/`.',
         'The containers are only loads. They are not in the result files; `containers/` has them placed between the jaws for each case.', '',
         '## Folders', '',
         '| Folder | Contents |', '|---|---|',
         '| `model/` | The whole gripper in the closed pose, one `.vtu` per part. Open `Gripper_all.vtm` to load all of them at once. |',
         '| `results/<case>/` | `<case>_results.vtm`: the fifteen aluminium parts with their result fields (the jaws without their pads). `<case>_pads.vtm`: the two TPU ' + GRADE + ' pads, from the same solution as their jaws, with their squeeze, contact pressure, stresses and strains. `<case>_bond.vtm`: the glued interface between each pad and its jaw, with the glue-line stresses. `context_parts.vtu`: every other part in the same pose, with its CAD colour in the cell array `RGB`. `<case>_summary.json`: the case numbers. |',
         '| `results/<case>/pad_grades/` | The right pad in TPU 60A, 80A, 85A and 95A from the 2D section model (the pad held where it is glued, the jaw rigid), extruded through the pad height, side by side 14 mm apart along z, each pressed against its own strip of container surface: `<case>_pad_grades.vtm`, a GLB of it and its colour key, and `<case>_pad_grades.json`. |',
         '| `glb/` | `<case>_deformed_x<k>.glb`: aluminium parts in stress colours with their deflection drawn k times larger, pads in squeeze colours riding on their jaws with their squeeze at true scale. `<case>_true_scale.glb`: everything at true scale. `<case>_undeformed.glb`: the same colours on the undeformed shapes. Two colour keys per case: von Mises (aluminium) and pad squeeze. |',
         '| `containers/` | Each case\'s container placed in the gripper frame, as `.step`, `.stl` and `.glb`. |',
         '| `scripts/` | `open_case.py` sets up a case in ParaView, `open_pad_grades.py` sets up the grade comparison, `make_all_states.py` writes `.pvsm` states and screenshots for every case. |', '',
         'Units are mm, N and MPa. The coordinates are the gripper frame: x across the jaws, y along the gripper with the jaws toward -y, z through the plates.', '',
         '## Fields', '',
         'Aluminium parts (point data):', '',
         '- `Displacement`: a vector, in mm. `Displacement_Magnitude` is its length. `Display_Displacement` is `Displacement` times the case\'s exaggeration factor k. The jaws\' displacement is relative to their joint pockets.',
         '- `von_Mises`, `Max_Principal` and `Min_Principal`: stresses in MPa.',
         '- `Safety_Factor`: 276 MPa (6061-T6 tensile yield strength) divided by the von Mises stress, capped at 999.', '',
         'TPU pads (point data):', '',
         '- `Displacement`: the true movement, in mm, from the same solution as the jaw (relative to the jaw\'s joint pockets): the jaw\'s movement where it holds the pad, plus the pad\'s squeeze.',
         '- `Display_Displacement`: k times the jaw\'s movement at the glued interface plus the true squeeze, so the pads stay on the exaggerated jaws while their squeeze is shown as it is.',
         '- `Squeeze_mm`: how far the pad material has moved toward the jaw (along x in the jaw\'s own frame), relative to the bonded interface.',
         '- `Contact_Pressure`: the container\'s pressure on the pad face, in MPa (zero away from the contact).',
         '- `von_Mises`, `Max_Principal`, `Min_Principal` (MPa), and `Max_Compressive_Strain_pct`, `Max_Tensile_Strain_pct` (%).', '',
         'Glue line between pad and jaw (cell data on the interface triangles):', '',
         '- `Bond_Normal_MPa`: the stress across the glue line, positive when it pulls the pad off the jaw.',
         '- `Bond_Shear_MPa`: the stress along the glue line (magnitude).', '',
         '## Viewing in ParaView (5.10 or newer)', '',
         '1. Quickest: in the ParaView window, **View > Python Shell > Run Script** and pick `scripts/open_case.py`. It opens the case named in `CASE` at the top of the script (the olive-oil bottle); change that line to `Can355_Side` or `Chartreuse700_Side` for the others, and use **Edit > Reset Session** before you open another case.',
         '   - From a terminal, `pvpython scripts/open_case.py <case> --save-state` writes `results/<case>/<case>.pvsm`; open it in the ParaView window with **File > Load State**. (Run without `--save-state`, `pvpython` closes its window as soon as the script ends.)',
         '   - In the terminal, add `--true-scale` to see the pads squeezed against the see-through container exactly as computed, and `--pad-view` to frame the right pad. In the window, the by-hand steps below give the same.',
         '   - Without `--true-scale` the aluminium parts are drawn k times larger and the pads keep their true squeeze.',
         '2. By hand:',
         '   - **File > Open** `results/<case>/<case>_results.vtm` and `results/<case>/<case>_pads.vtm`, and click **Apply**.',
         '   - Add **Filters > Warp By Vector** to each, with Vectors = `Display_Displacement` and Scale Factor 1. Use `Displacement` with Scale Factor 1 for true scale.',
         '   - Colour the aluminium parts by `von_Mises` (preset *Turbo*, 0 to %.0f MPa) and the pads by `Squeeze_mm` (preset *Viridis*, 0 to %.1f mm) or `Contact_Pressure`.' % (VM_SCALE, SQ_SCALE),
         '   - **File > Open** `results/<case>/context_parts.vtu`. Colour it by `RGB` (cells) and untick **Map Scalars** to get the CAD colours.',
         '   - **File > Open** `containers/<case>_*.stl` and set its Opacity to about 0.25.',
         '   - For the glue line: **File > Open** `results/<case>/<case>_bond.vtm` and colour it by `Bond_Shear_MPa` or `Bond_Normal_MPa` (cells); hide the pads to see it.',
         '3. The four TPU grades: run `scripts/open_pad_grades.py` the same way (its `CASE` line picks the case), or `pvpython scripts/open_pad_grades.py <case> --save-state` (add `--pressure` to colour by contact pressure).',
         '4. `pvpython scripts/make_all_states.py` writes `.pvsm` states and screenshots for every case. Reload one with **File > Load State**.',
         '5. **File > Open** reads the `.glb` files directly. Blender, Windows 3D Viewer and other glTF viewers open them too.', '',
         '## Load cases', '',
         'The 60 RPM N20 runs up to its stall torque, 3.0 kg.cm: the aluminium worm no longer limits it. The worm drive (friction coefficient 0.25, efficiency 0.336) gives 1285 N.mm per gear, and the four-bar turns that into the grip force at the point where the container touches the pad. Each pad carries half the weight by friction.', '',
         '| Case | Container | Mass (kg) | Jaw angle at first touch (deg) | Jaw angle with TPU ' + GRADE + ' pads (deg) | Grip force per jaw (N) | Contact point on the pad | Friction needed per pad (N) | Friction coefficient needed | Holds with TPU pads (mu 0.5)? |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for case, c in cases.items():
        fr = math.hypot(c['f_inplane'], c['f'])
        where = 'pad centre' if c['container'] != 'OliveOil1L' else f"{FP.Y_PALM - c['Q3'][1]:.1f} mm from the palm end"
        L.append(f"| {case} | {c['step'].replace('_', ' ')} | {c['mass']:.3f} | {c['theta_first_touch']:.2f} | {c['theta']:.2f} | {c['F']:.1f} | {where} | {fr:.2f} | {c['mu_req']:.2f} | {'no, it slips' if c['slips'] else 'yes'} |")
    L += ['', '- The friction needed holds the weight (along -z) and also stops the container from being squeezed out toward the jaw tips: at these openings the pads lean by ' + f'{min(leans):.0f} to {max(leans):.0f}' + ' degrees, so their normal forces push the container outward.',
          '- The round containers are placed so that they first touch each pad at its centre. The square bottle is centred on the pads; its rounded corner (R 13 mm) touches near the palm end of the pad (where: the table above), with the jaws further open.',
          '- The scenes are posed slightly further closed than the angle in this table (by ' + ', '.join(f"{infos[k]['theta_pad_solve_deg'] - infos[k]['theta_deg']:.2f}" for k in cases) + ' deg, `theta_deg` in each summary). The contact was found with a rigid jaw; the real jaw bends outward under the pad force, so it closes that much more for the same squeeze.', '',
          '## TPU pad squeeze', '',
          'Two models: the 2D section of the pad against the container (plane strain, rigid jaw), which finds the contact, and for TPU ' + (', '.join(g3[:-1]) + ' and ' + g3[-1] if len(g3) > 1 else g3[0]) + ' the 3D model of the jaw with its glued pad under that contact (stress pass with the pressure gradient over the height). The 3D squeeze is relative to the glued interface, at the pad\'s mid-height.', '',
          '| Case | TPU grade | E (MPa) | Squeeze, 2D plane strain (mm) | Squeeze, 3D glued, mid-height (mm) | Contact length x 13 mm (mm) | Peak pressure (MPa) | Largest compressive strain, 2D / 3D (%) | Jaw closes past first touch (deg) |',
          '|---|---|---|---|---|---|---|---|---|']
    for case in cases:
        for g in GRADE_ORDER:
            s = json.load(open(FC / f'pad_{case}__strain__TPU{g}.json'))
            if (JPm.JP / f'res_pass2t__{case}__TPU{g}.json').exists():
                r = result(case, g)[1]; s3, e3 = f"{r['squeeze_mid_height_mm']:.2f}", f"{r['tpu_strain_compression_max_pct']:.0f}"
            else:
                s3, e3 = '', ''
            L.append(f"| {case} | {g} | {s['E_MPa']:.1f} | {s['max_squeeze_mm']:.2f} | {s3} | {s['contact_length_mm']:.1f} | {s['peak_pressure_MPa']:.2f} | {s['strain_compression_max_pct']:.0f}{(' / ' + e3) if e3 else ''} | {s['closing_past_touch_deg']:.2f} |")
    L += ['', 'Above about 20 % strain (60A and 80A, and 85A on the oil bottle) the linear model is only a guide: real TPU is no longer linear there and the thin ribs bend far.', '',
          '## Highest stresses (aluminium 6061-T6)', '',
          '| Case | Part with the highest stress | von Mises (MPa) | Max principal (MPa) | Lowest safety factor | Largest displacement (mm) |', '|---|---|---|---|---|---|']
    for case, inf in infos.items():
        parts = {k: v for k, v in inf['parts'].items() if not k.startswith('Worm_')}
        nm, pv = max(parts.items(), key=lambda kv: max(kv[1]['vm_max'], kv[1]['s1_max']))
        L.append(f"| {case} | {PRETTY.get(nm, nm)} | {pv['vm_max']:.1f} | {pv['s1_max']:.1f} | {min(p['sf_min'] for p in parts.values()):.1f} | {inf['max_displacement_mm']:.3f} |")
    far_plate = max(plate_far_vm(k) for k in infos)
    lk = [f"{max(v['s1_max'] for n, v in infos[k]['parts'].items() if n.startswith('Link_')):.1f}" for k in infos]
    links = ', '.join(lk[:-1]) + ' and ' + lk[-1]
    worm = [v['vm_max'] for k in infos for n, v in infos[k]['parts'].items() if n.startswith('Worm_')]
    L += ['', f'The frame-plate peaks sit at the M3 screws into the motor cover; more than 5 mm from those screws the plates stay below {math.ceil(far_plate):.0f} MPa. Of the finger parts, the links are the most stressed: {links} MPa max principal (can, oil bottle, Chartreuse).',
          f'The worm is left out of this table: its sharp neck corner is a stress singularity (about {np.mean(worm):.0f} MPa in every case); see the analysis report. The full per-part list is in `results/<case>/<case>_summary.json`.', '',
          '## How it was solved', '',
          '- **Contact.** Between its top and bottom flanges the pad is a prism (the same section through the jaw\'s 9 mm height), its face runs the full 13 mm, and the containers touch it along lines parallel to z, so the contact is found on its 2D mid-section (quadratic triangles, plane strain), with an anti-plane shear solve for the weight-carrying friction. The container and the jaw are rigid in this step. The jaw closes past first touch until the horizontal pad force equals the force the motor torque gives at the contact point; frictionless normal contact is solved exactly and the friction the container needs is spread in proportion to the pressure.',
          '- **Jaw with its pad.** The pad wraps the jaw\'s tip and is glued to it, so the two were meshed together (gmsh) as one part with two materials sharing their nodes at the interface: a perfect glue line. Quadratic tetrahedra (scikit-fem). The contact tractions of the 2D solution act on the pad face. Over the pad\'s height the pressure grows linearly toward the top edge, by as much as keeps the pad face straight against the upright container: the friction that carries the weight would otherwise tilt the pad. A first pass holds the jaw at its pins and gives the joint forces; a second pass puts every joint force on as a distributed load for the stress field.',
          '- **Other aluminium parts.** Each part was solved on its own with quadratic tetrahedra (TetGen mesh, scikit-fem), with the forces found at one part\'s joints passed to the next: links, gear arms, worm wheels, worm, frame plates. The left jaw, left pad and left links show the mirror image of the right-side result; the left gear arms and left worm wheel are solved on their own meshes.',
          '- The frame plates are meshed whole (flat 6 mm plates with their 1 mm boss rings round the 626 pockets).',
          '- Static at 1 g, linear elastic: no shocks, no gripper self-weight. Aluminium 6061-T6: E = 68 900 MPa, Poisson\'s ratio 0.33. TPU: E from data sheets (85A, 95A) or Gent\'s Shore A relation (60A, 80A), Poisson\'s ratio 0.47.', '',
          '## Checks', '']
    for k_, v_ in checks.items():
        L.append(f'- {k_}: {v_}')
    L.append('')
    (PKG / 'README.md').write_text('\n'.join(L))
