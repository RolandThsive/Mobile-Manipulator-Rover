"""Export of the side grips with the TPU pads squeezed against the containers (ParaView files, GLBs, containers, renders).
Builds on fea_export (PETG parts, context, writers). The pads come from the 2D section solution of fea_pad, extruded
through the pad height (the pad is a prism, so the fields do not change along z)."""
import json, math
import numpy as np
import trimesh, vtk
from scipy.spatial import cKDTree
import matplotlib
from matplotlib import colors as mcolors
import fea_export as FX
from fea_export import *            # noqa: F401,F403
import fea_pad as FP

PAD_GRADE, PAD_PLANE = '95A', 'strain'
GRADE_ORDER = ('60A', '80A', '85A', '95A')
PAD_LAYERS = np.array([FP.Z_LO, FP.Z_HI])     # the fields do not change through the height: one layer of wedges
SQ_CMAP = 'viridis'
SQ_SCALE_SCENE = 0.6                       # mm, top of the squeeze colour scale in the case scenes (TPU 95A pads)
PAD_NAMES = ('TPU_Pad_Dome_R', 'TPU_Pad_Dome_L')
GRADE_DZ = 14.0                            # mm between the pads of the grade comparison


def placed_container(c):
    """Side grip: container axis along +z, centred at x = 0 and at the y found from first touch, pads at the height zc."""
    Mx = np.eye(4); Mx[:3, 3] = [0.0, float(c['yc']), 23.0 - c['zc']]
    return Mx


FX.placed_container = placed_container      # used by FX.export_containers and the renders


# ------------------------------------------------------------------ pad mesh: 2D section extruded through the height
def pad_section():
    p, t = FP.build_mesh(); return p, t


def extrude(p, t, zs, mirror=False):
    """Wedges of the extruded section. VTK wedge: (0,1,2) is the base, its right-hand normal pointing away from (3,4,5)."""
    nv = len(p); X = np.vstack([np.c_[p, np.full(nv, z)] for z in zs])
    tt = t if mirror else t[:, [0, 2, 1]]
    W = np.vstack([np.c_[tt + L * nv, tt + (L + 1) * nv] for L in range(len(zs) - 1)])
    if mirror:
        X[:, 0] *= -1
    return X, W


def boundary_edges_2d(t):
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    key = np.sort(e, axis=1); _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    return e[idx[cnt == 1]]                                     # oriented with the domain on the left (CCW triangles)


def extrude_surface(p, t, z0, z1, mirror=False):
    """Closed outward-oriented surface of the prism (bottom, top, sides) on 2 x nv points (z0 layer, then z1 layer)."""
    nv = len(p); be = boundary_edges_2d(t)
    bot = t[:, [0, 2, 1]]; top = t + nv
    a, b = be[:, 0], be[:, 1]
    sides = np.vstack([np.c_[a, b, b + nv], np.c_[a, b + nv, a + nv]])
    F = np.vstack([bot, top, sides])
    X = np.vstack([np.c_[p, np.full(nv, z0)], np.c_[p, np.full(nv, z1)]])
    if mirror:
        X[:, 0] *= -1; F = F[:, [0, 2, 1]]
    return X, F


def jaw_disp_at(case, pts):
    """Displacement of the right jaw (stress pass, relative to its joint pockets) carried to the pad points (IDW, 8 nearest)."""
    nd, _ = get_mesh('Jaw_R'); d = np.load(FC / f'res_Jaw_R__{case}.npz')['disp']
    tree = cKDTree(nd); dist, idx = tree.query(pts, k=8)
    w = 1.0 / np.maximum(dist, 1e-6) ** 2; w /= w.sum(1, keepdims=True)
    return np.einsum('nk,nkc->nc', w, d[idx])


def pad_result(case, grade=PAD_GRADE, plane=PAD_PLANE):
    d = np.load(FC / f'pad_{case}__{plane}__TPU{grade}.npz'); s = json.load(open(FC / f'pad_{case}__{plane}__TPU{grade}.json'))
    return d, s


def pad_vertex_fields(d):
    return {'Squeeze_mm': d['squeeze'], 'Contact_Pressure': d['pressure'], 'von_Mises': d['vm'], 'Max_Principal': d['s1'],
            'Min_Principal': d['s3'], 'Max_Tensile_Strain_pct': 100 * d['e1'], 'Max_Compressive_Strain_pct': -100 * d['e3']}


def pad_parts(case, c, k, theta, grade=PAD_GRADE, plane=PAD_PLANE):
    """Both pads, posed at 'theta': volume (wedges, analysis mesh) and display surface (coarser mesh), with true and
    display displacements (global)."""
    p, t = pad_section(); d, s = pad_result(case, grade, plane); nv = len(p)
    Upad = d['U']; fields2 = pad_vertex_fields(d)
    pc, tc = display_section(); nvc = len(pc)
    Upad_c = to_display(Upad); sq_c = to_display(fields2['Squeeze_mm'])
    out = {}
    for name, mirror, side in (('TPU_Pad_Dome_R', False, 'R'), ('TPU_Pad_Dome_L', True, 'L')):
        X, W = extrude(p, t, PAD_LAYERS, mirror)
        XS, FS = extrude_surface(pc, tc, FP.Z_LO, FP.Z_HI, mirror)
        sgn = np.array([-1.0, 1.0, 1.0]) if mirror else np.ones(3)
        Uj = jaw_disp_at(case, X * sgn) * sgn                     # right-jaw field evaluated at the right-pad point, mirrored back
        UjS = jaw_disp_at(case, XS * sgn) * sgn
        Up = np.tile(Upad, (len(PAD_LAYERS), 1)) * sgn; UpS = np.tile(Upad_c, (2, 1)) * sgn
        Mx = loc_matrix(M.tf('jaw', side, theta)); R3 = Mx[:3, :3]
        fld = {kk: np.tile(v, len(PAD_LAYERS)) for kk, v in fields2.items()}
        out[name] = dict(X=apply(Mx, X), W=W, U=(Uj + Up) @ R3.T, Ud=(k * Uj + Up) @ R3.T, fields=fld,
                         XS=apply(Mx, XS), FS=FS, US=(UjS + UpS) @ R3.T, UdS=(k * UjS + UpS) @ R3.T, sqS=np.tile(sq_c, 2), summary=s)
    return out


def display_theta(case, c):
    """Jaw angle for the scenes. The pad solve takes the jaw as rigid; the real jaw also bends outward under the pad
    force, so it closes a little further for the same squeeze. Posing the scene at that angle and then adding the jaw's
    own deflection puts the squeezed pad face back on the container at true scale."""
    s = pad_result(case)[1]; Q = np.array([*s['contact_centroid_local'], 23.0])
    uQ = jaw_disp_at(case, Q[None, :])[0]
    cn, yc, th = c['container'], c['yc'], c['theta']
    def gap(theta):
        R, t, phi = FP.jaw_rt(theta); return FP.sdf(cn, (R @ Q[:2] + t - [0.0, yc])[None])
    g0, ng = gap(th); R, t, phi = FP.jaw_rt(th); nl = (ng @ R)[0]
    dn = float(uQ[:2] @ nl)                                      # jaw deflection at the contact, along the contact normal
    h = 1e-3; dg = (gap(th + h)[0][0] - gap(th - h)[0][0]) / (2 * h)
    return th - dn / dg, dn


def vtu32(path, pts, cells, celltype, point_data=None):
    """Like fea_export.vtu, with points and fields stored as float32 (the pad files are large otherwise)."""
    ug = vtk.vtkUnstructuredGrid(); vp = vtk.vtkPoints(); vp.SetData(numpy_to_vtk(np.ascontiguousarray(pts, np.float32), deep=True)); ug.SetPoints(vp)
    k = cells.shape[1]; arr = np.hstack([np.full((len(cells), 1), k, np.int64), cells.astype(np.int64)]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(cells), numpy_to_vtkIdTypeArray(arr, deep=True)); ug.SetCells(celltype, ca)
    for nm, a in (point_data or {}).items():
        va = numpy_to_vtk(np.ascontiguousarray(a, np.float32), deep=True); va.SetName(nm); ug.GetPointData().AddArray(va)
    if point_data and 'Squeeze_mm' in point_data:
        ug.GetPointData().SetActiveScalars('Squeeze_mm')
    w = vtk.vtkXMLUnstructuredGridWriter(); w.SetFileName(str(path)); w.SetInputData(ug); w.SetDataModeToAppended(); w.EncodeAppendedDataOff()
    w.SetCompressorTypeToZLib(); w.Write()


_DISPLAY = {}


def display_section():
    """Coarser triangulation of the pad section for the GLB surfaces, with a linear interpolator from the analysis mesh."""
    if 'mesh' not in _DISPLAY:
        import triangle as tr
        from matplotlib.tri import Triangulation, LinearTriInterpolator
        loops, _ = FP.section_loops(ds=0.25)
        V, S, H = [], [], []; off = 0
        for i, L in enumerate(loops):
            n = len(L); V.append(L); S.append(np.c_[np.arange(n), (np.arange(n) + 1) % n] + off); off += n
            if i > 0:
                H.append(FP._inside_point(L))
        m = tr.triangulate(dict(vertices=np.vstack(V), segments=np.vstack(S), holes=np.array(H)), 'pq28a0.08')
        pc, tc = m['vertices'], m['triangles'].astype(np.int64)
        a2 = (pc[tc[:, 1], 0] - pc[tc[:, 0], 0]) * (pc[tc[:, 2], 1] - pc[tc[:, 0], 1]) - (pc[tc[:, 2], 0] - pc[tc[:, 0], 0]) * (pc[tc[:, 1], 1] - pc[tc[:, 0], 1])
        tc[a2 < 0] = tc[a2 < 0][:, [0, 2, 1]]
        p, t = pad_section(); tri = Triangulation(p[:, 0], p[:, 1], t)
        _DISPLAY['mesh'] = (pc, tc); _DISPLAY['tri'] = tri; _DISPLAY['interp'] = LinearTriInterpolator
    return _DISPLAY['mesh']


def to_display(values):
    """Interpolate vertex values of the analysis mesh (n,) or (n,k) to the display mesh vertices."""
    pc, tc = display_section(); tri = _DISPLAY['tri']; I = _DISPLAY['interp']
    v = np.asarray(values, float); cols = v[:, None] if v.ndim == 1 else v
    out = np.column_stack([np.asarray(I(tri, cols[:, j])(pc[:, 0], pc[:, 1]).filled(np.nan)) for j in range(cols.shape[1])])
    if np.isnan(out).any():                                  # points a hair outside the analysis mesh: nearest vertex
        from scipy.spatial import cKDTree
        bad = np.isnan(out).any(1); _, idx = cKDTree(np.c_[tri.x, tri.y]).query(pc[bad]); out[bad] = cols[idx]
    return out[:, 0] if v.ndim == 1 else out


def sq_colours(v, vmax):
    return (matplotlib.colormaps[SQ_CMAP](np.clip(np.asarray(v) / vmax, 0, 1))[:, :4] * 255).astype(np.uint8)


def colourbar_squeeze(vmax, path, label):
    import matplotlib.pyplot as plt
    from matplotlib import cm as _cm
    fig, ax = plt.subplots(figsize=(5.0, 0.9))
    cb = fig.colorbar(_cm.ScalarMappable(norm=mcolors.Normalize(0, vmax), cmap=SQ_CMAP), cax=ax, orientation='horizontal')
    cb.set_label(label, fontsize=8); cb.ax.tick_params(labelsize=8)
    fig.savefig(path, dpi=200, bbox_inches='tight'); plt.close(fig)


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
        p['vm'] = np.maximum(p['vm'], 0.0)
        pdata = {'Displacement': U, 'Displacement_Magnitude': np.linalg.norm(U, axis=1), 'Display_Displacement': k * U,
                 'von_Mises': p['vm'], 'Max_Principal': p['s1'], 'Min_Principal': p['s3'], 'Safety_Factor': p['sf']}
        fn = f'{safe(nm)}.vtu'; vtu(out / fn, X, p['elems'], vtk.VTK_TETRA, pdata); entries.append((nm, fn))
        bf = boundary_faces(p['elems']); used = np.unique(bf); remap = -np.ones(len(X), np.int64); remap[used] = np.arange(len(used))
        col = colours(p['vm'][used], vmax)
        for key, XX in (('deformed', X + k * U), ('true', X + U), ('undeformed', X)):
            scenes[key].add_geometry(trimesh.Trimesh(XX[used], remap[bf], vertex_colors=col, process=False), node_name=nm, geom_name=nm)
    vtm(out / f'{case}_results.vtm', entries)
    # TPU pads
    pentries = []
    for nm, q in pads.items():
        pdata = {'Displacement': q['U'], 'Displacement_Magnitude': np.linalg.norm(q['U'], axis=1), 'Display_Displacement': q['Ud'], **q['fields']}
        fn = f'{nm}.vtu'; vtu32(out / fn, q['X'], q['W'], vtk.VTK_WEDGE, pdata); pentries.append((nm, fn))
        col = sq_colours(q['sqS'], SQ_SCALE_SCENE)
        for key, XX in (('deformed', q['XS'] + q['UdS']), ('true', q['XS'] + q['US']), ('undeformed', q['XS'])):
            scenes[key].add_geometry(trimesh.Trimesh(XX, q['FS'], vertex_colors=col, process=False), node_name=nm, geom_name=nm)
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
    colourbar_squeeze(SQ_SCALE_SCENE, gdir / f'{case}_colour_scale_pad_squeeze.png',
                      f'TPU {PAD_GRADE} pad squeeze (mm), {case}; drawn at true scale in every GLB')
    ps = pads['TPU_Pad_Dome_R']['summary']
    Mr = loc_matrix(M.tf('jaw', 'R', th)); Qg = apply(Mr, np.array([[*ps['contact_centroid_local'], 23.0]]))[0]
    info = dict(case=case, theta_deg=th, theta_pad_solve_deg=c['theta'], jaw_deflection_at_contact_mm=dn, theta_design_deg=c['theta_design'], theta_first_touch_deg=c['theta_first_touch'], opening_mm=c['w'],
                container_centre_y_mm=c['yc'], grip_force_N=c['F'], grip_force_design_N=c['F_design'], pad_normal_force_N=c['N_normal'],
                inplane_friction_per_pad_N=c['f_inplane'], weight_friction_per_pad_N=c['f'], mu_required=c['mu_req'], slips_at_mu_0p5=c['slips'],
                link_force_N=-float(c['st']['fC']), joint_A_force_N=float(np.linalg.norm(c['st']['FA'])),
                max_displacement_mm=dmax, vm_scale_max_MPa=vmax, exaggeration=k, pad_squeeze_scale_mm=SQ_SCALE_SCENE,
                pad_view_focus=[float(Qg[0]), float(Qg[1])],
                pad=dict(grade=PAD_GRADE, E_MPa=FP.GRADES[PAD_GRADE]['E'], nu=FP.NU_TPU, model='2D section, plane ' + PAD_PLANE,
                         max_squeeze_mm=ps['max_squeeze_mm'], contact_length_mm=ps['contact_length_mm'], contact_area_mm2=ps['contact_area_mm2'],
                         peak_pressure_MPa=ps['peak_pressure_MPa'], mean_pressure_MPa=ps['mean_pressure_MPa'], vm_max_MPa=ps['vm_max_MPa'],
                         compressive_strain_max_pct=ps['strain_compression_max_pct'], tensile_strain_max_pct=ps['strain_tension_max_pct'],
                         jaw_closing_past_first_touch_deg=ps['closing_past_touch_deg']),
                parts={nm: dict(vm_max=float(p['vm'].max()), s1_max=float(p['s1'].max()), sf_min=float(p['sf'].min()),
                                disp_max=float(np.linalg.norm(p['disp'], axis=1).max())) for nm, p in parts.items()})
    json.dump(info, open(out / f'{case}_summary.json', 'w'), indent=1)
    log('  %-20s exported: %d PETG parts + 2 TPU pads, %d context triangles, max PETG disp %.3f mm (x%d), pad squeeze %.3f mm' % (
        case, len(parts), len(F), dmax, k, ps['max_squeeze_mm']))
    return info


# ------------------------------------------------------------------ container outline (for the grade comparison)
def container_outline(cn, n=1440):
    """Closed outline of the container section relative to its centre (star-shaped, found along rays)."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); dirs = np.c_[np.cos(a), np.sin(a)]
    lo, hi = np.zeros(n), np.full(n, 100.0)
    for _ in range(60):
        mid = 0.5 * (lo + hi); inside = FP.sdf(cn, dirs * mid[:, None])[0] < 0
        lo = np.where(inside, mid, lo); hi = np.where(inside, hi, mid)
    return dirs * (0.5 * (lo + hi))[:, None]


def export_pad_grades(case, c, log=print):
    """The right pad of each TPU grade at true scale, in the jaw's own frame, side by side along z, each with the strip
    of container surface it is pressed against at its own final jaw angle."""
    out = PKG / 'results' / case / 'pad_grades'; out.mkdir(parents=True, exist_ok=True)
    p, t = pad_section(); nv = len(p)
    outline = container_outline(c['container'])
    res = {g: pad_result(case, g, PAD_PLANE) for g in GRADE_ORDER}
    sq_scale = FX.nice_ceil(max(s['max_squeeze_mm'] for d, s in res.values()))
    pr_scale = FX.nice_ceil(max(s['peak_pressure_MPa'] for d, s in res.values()))
    entries, grades = [], []; scene = trimesh.Scene()
    Qc = np.array(res[PAD_GRADE][1]['contact_centroid_local'])
    for i, g in enumerate(GRADE_ORDER):
        d, s = res[g]; dz = GRADE_DZ * i
        X, W = extrude(p, t, PAD_LAYERS + dz); U = np.tile(d['U'], (len(PAD_LAYERS), 1))
        fld = {kk: np.tile(v, len(PAD_LAYERS)) for kk, v in pad_vertex_fields(d).items()}
        pdata = {'Displacement': U, 'Displacement_Magnitude': np.linalg.norm(U, axis=1), **fld}
        fn = f'pad_TPU{g}.vtu'; vtu32(out / fn, X, W, vtk.VTK_WEDGE, pdata); entries.append((f'TPU {g} pad', fn))
        pc, tc = display_section(); XS, FS = extrude_surface(pc, tc, FP.Z_LO + dz, FP.Z_HI + dz)
        US = np.tile(to_display(d['U']), (2, 1)); sqS = np.tile(to_display(d['squeeze']), 2)
        scene.add_geometry(trimesh.Trimesh(XS + US, FS, vertex_colors=sq_colours(sqS, sq_scale), process=False),
                           node_name=f'TPU {g} pad', geom_name=f'TPU {g} pad')
        # container strip in the jaw frame at this grade's final angle
        R, tt, phi = FP.jaw_rt(s['theta_deg'])
        G = outline + [0.0, c['yc']]; Lc = (G - tt) @ R                       # local = R^T (g - t)
        keep = np.linalg.norm(Lc - Qc, axis=1) < 16.0
        idx = np.where(keep)[0]
        # keep the longest contiguous run of outline points
        runs = np.split(idx, np.where(np.diff(idx) != 1)[0] + 1); run = max(runs, key=len); Lr = Lc[run]
        z0, z1 = FP.Z_LO - 1.5 + dz, FP.Z_HI + 1.5 + dz; m = len(Lr)
        CX = np.vstack([np.c_[Lr, np.full(m, z0)], np.c_[Lr, np.full(m, z1)]])
        CF = np.vstack([np.c_[np.arange(m - 1), np.arange(1, m), np.arange(1, m) + m], np.c_[np.arange(m - 1), np.arange(1, m) + m, np.arange(m - 1) + m]])
        cfn = f'container_TPU{g}.vtu'; vtu32(out / cfn, CX, CF, vtk.VTK_TRIANGLE); entries.append((f'TPU {g} container surface', cfn))
        tm = trimesh.Trimesh(CX, CF, process=False); tm.visual.face_colors = [190, 205, 225, 110]
        scene.add_geometry(tm, node_name=f'TPU {g} container', geom_name=f'TPU {g} container')
        grades.append(dict(grade=g, E_MPa=FP.GRADES[g]['E'], max_squeeze_mm=s['max_squeeze_mm'], contact_length_mm=s['contact_length_mm'],
                           peak_pressure_MPa=s['peak_pressure_MPa'], theta_deg=s['theta_deg'], z_offset_mm=dz, label_y=0.08 + 0.2 * i))
    vtm(out / f'{case}_pad_grades.vtm', entries)
    scene.export(str(out / f'{case}_pad_grades_true_scale.glb'))
    colourbar_squeeze(sq_scale, out / f'{case}_pad_grades_colour_scale.png', f'pad squeeze (mm), {case}, true scale; pads 14 mm apart: 60A, 80A, 85A, 95A')
    info = dict(case=case, model='2D section, plane ' + PAD_PLANE, frame='right jaw, closed pose (contact face at x = 0); pads offset along z',
                squeeze_scale_mm=sq_scale, pressure_scale_MPa=pr_scale, focus=[float(Qc[0]) + 4.0, float(Qc[1]), 23.0 + 1.5 * GRADE_DZ],
                grades=grades)
    json.dump(info, open(out / f'{case}_pad_grades.json', 'w'), indent=1)
    log('  %-20s pad grade comparison exported (squeeze scale %.2f mm, pressure scale %.2f MPa)' % (case, sq_scale, pr_scale))
    return info


# ------------------------------------------------------------------ README of the ParaView package (side grips + pads)
def write_readme(cases, infos, checks):
    L = ['# Gripper V5d6 (N20): 3D finite-element results for ParaView', '',
         'Three load cases, all side grips: the gripper is horizontal with its front plate up and holds a US 12 oz can, a 1 L Marasca olive-oil bottle or a Chartreuse 70 cl bottle at its centre of gravity. All 224 parts of `Assembly_GripperV5d6_N20` are in each scene.',
         'Fifteen PETG parts carry stress results: jaws, links, gear arms, worm wheels, the worm and both frame plates. The two TPU pads carry their squeeze against the container, for TPU 95A in the scenes and for 60A, 80A, 85A and 95A side by side in `pad_grades/`.',
         'The containers are only loads. They are not in the result files; `containers/` has them placed between the jaws for each case.', '',
         '## Folders', '',
         '| Folder | Contents |', '|---|---|',
         '| `model/` | The whole gripper in the closed pose, one `.vtu` per part. Open `Gripper_all.vtm` to load all of them at once. |',
         '| `results/<case>/` | `<case>_results.vtm`: the fifteen PETG parts with their result fields. `<case>_pads.vtm`: the two TPU 95A pads with their squeeze, contact pressure, stresses and strains. `context_parts.vtu`: every other part in the same pose, with its CAD colour in the cell array `RGB`. `<case>_summary.json`: the case numbers. |',
         '| `results/<case>/pad_grades/` | The right pad in TPU 60A, 80A, 85A and 95A, side by side 14 mm apart along z, each pressed against its own strip of container surface: `<case>_pad_grades.vtm`, a GLB of it and its colour key, and `<case>_pad_grades.json`. |',
         '| `glb/` | `<case>_deformed_x<k>.glb`: PETG parts in stress colours with their deflection drawn k times larger, pads in squeeze colours at true scale. `<case>_true_scale.glb`: everything at true scale. `<case>_undeformed.glb`: the same colours on the undeformed shapes. Two colour keys per case: von Mises (PETG) and pad squeeze. |',
         '| `containers/` | Each case\'s container placed in the gripper frame, as `.step`, `.stl` and `.glb`. |',
         '| `scripts/` | `open_case.py` sets up a case in ParaView, `open_pad_grades.py` sets up the grade comparison, `make_all_states.py` writes `.pvsm` states and screenshots for every case. |', '',
         'Units are mm, N and MPa. The coordinates are the gripper frame: x across the jaws, y along the gripper with the jaws toward -y, z through the plates.', '',
         '## Fields (point data)', '',
         'PETG parts:', '',
         '- `Displacement`: a vector, in mm. `Displacement_Magnitude` is its length. `Display_Displacement` is `Displacement` times the case\'s exaggeration factor k.',
         '- `von_Mises`, `Max_Principal` and `Min_Principal`: stresses in MPa.',
         '- `Safety_Factor`: 45 MPa (PETG tensile strength at 100 % infill) divided by the larger of the von Mises and the max principal stress, capped at 999.', '',
         'TPU pads:', '',
         '- `Displacement`: the true movement, in mm: the jaw\'s own deflection carried to the pad, plus the pad\'s squeeze.',
         '- `Display_Displacement`: k times the jaw\'s deflection plus the true squeeze, so the pads stay on the exaggerated jaws while their squeeze is shown as it is.',
         '- `Squeeze_mm`: how far the pad material has moved into the pad, square to its contact face, relative to the jaw.',
         '- `Contact_Pressure`: the container\'s pressure on the pad face, in MPa (zero away from the contact).',
         '- `von_Mises`, `Max_Principal`, `Min_Principal` (MPa), and `Max_Compressive_Strain_pct`, `Max_Tensile_Strain_pct` (%).', '',
         '## Viewing in ParaView (5.10 or newer)', '',
         '1. Quickest: run `scripts/open_case.py` from **View > Python Shell > Run Script**, or in a terminal `pvpython scripts/open_case.py <case>`.',
         '   - Add `--true-scale` to see the pads squeezed against the see-through container exactly as computed, and `--pad-view` to frame the right pad.',
         '   - Without `--true-scale` the PETG parts are drawn k times larger and the pads keep their true squeeze.',
         '2. By hand:',
         '   - **File > Open** `results/<case>/<case>_results.vtm` and `results/<case>/<case>_pads.vtm`, and click **Apply**.',
         '   - Add **Filters > Warp By Vector** to each, with Vectors = `Display_Displacement` and Scale Factor 1. Use `Displacement` with Scale Factor 1 for true scale.',
         '   - Colour the PETG parts by `von_Mises` (preset *Turbo*, 0 to 30 MPa) and the pads by `Squeeze_mm` (preset *Viridis*, 0 to 0.6 mm) or `Contact_Pressure`.',
         '   - **File > Open** `results/<case>/context_parts.vtu`. Colour it by `RGB` (cells) and untick **Map Scalars** to get the CAD colours.',
         '   - **File > Open** `containers/<case>_*.stl` and set its Opacity to about 0.25.',
         '3. The four TPU grades: `pvpython scripts/open_pad_grades.py <case>` (add `--pressure` to colour by contact pressure).',
         '4. `pvpython scripts/make_all_states.py` writes `.pvsm` states and screenshots for every case. Reload one with **File > Load State**.',
         '5. **File > Open** reads the `.glb` files directly. Blender, Windows 3D Viewer and other glTF viewers open them too.', '',
         '## Load cases', '',
         'The 60 RPM N20 is current-limited to 2.2 kg.cm. The dry PETG worm drive (efficiency 0.336) gives 943 N.mm per gear, and the four-bar turns that into the grip force at the point where the container touches the pad. Each pad carries half the weight by friction.', '',
         '| Case | Container | Mass (kg) | Jaw angle at first touch (deg) | Jaw angle with TPU 95A pads (deg) | Grip force per jaw (N) | Contact point on the pad | Friction needed per pad (N) | Friction coefficient needed | Holds with TPU pads (mu 0.5)? |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for case, c in cases.items():
        inf = infos[case]; fr = math.hypot(c['f_inplane'], c['f'])
        where = 'pad centre' if c['container'] != 'OliveOil1L' else f"{FP.Y_PALM - c['Q3'][1]:.1f} mm from the palm end"
        L.append(f"| {case} | {c['step'].replace('_', ' ')} | {c['mass']:.3f} | {c['theta_first_touch']:.2f} | {c['theta']:.2f} | {c['F']:.1f} | {where} | {fr:.2f} | {c['mu_req']:.2f} | {'no, it slips' if c['slips'] else 'yes'} |")
    L += ['', '- The friction needed holds the weight (along -z) and also stops the container from being squeezed out toward the jaw tips: at these openings the pads lean by 14 to 19 degrees, so their normal forces push the container outward.',
          '- The round containers are placed so that they first touch each pad at its centre. The square bottle is centred on the pads; its rounded corner (R 13 mm) touches first, 1.5 mm from the palm end of the pad, with the jaws further open.',
          '- The scenes are posed slightly further closed than the angle in this table (by ' + ', '.join(f"{infos[k]['theta_pad_solve_deg'] - infos[k]['theta_deg']:.2f}" for k in cases) + ' deg, `theta_deg` in each summary). The jaw bends outward under the pad force, so the real jaw closes that much more for the same squeeze; with the jaw\'s deflection added, the squeezed pads meet the container at true scale to within 0.05 mm.', '',
          '## TPU pad squeeze', '',
          '| Case | TPU grade | E (MPa) | Squeeze (mm) | Contact length x 9 mm (mm) | Peak pressure (MPa) | Largest compressive strain (%) | Jaw closes past first touch (deg) |', '|---|---|---|---|---|---|---|---|']
    for case in cases:
        for g in GRADE_ORDER:
            s = json.load(open(FC / f'pad_{case}__{PAD_PLANE}__TPU{g}.json'))
            L.append(f"| {case} | {g} | {s['E_MPa']:.1f} | {s['max_squeeze_mm']:.2f} | {s['contact_length_mm']:.1f} | {s['peak_pressure_MPa']:.2f} | {s['strain_compression_max_pct']:.0f} | {s['closing_past_touch_deg']:.2f} |")
    rat = [json.load(open(FC / f'pad_{case}__stress__TPU{g}.json'))['max_squeeze_mm'] / json.load(open(FC / f'pad_{case}__strain__TPU{g}.json'))['max_squeeze_mm']
           for case in cases for g in GRADE_ORDER]
    L += ['', f'Plane-strain values. A plane-stress model, the soft limit for the 9 mm thick pad, squeezes {100 * (min(rat) - 1):.0f} to {100 * (max(rat) - 1):.0f} % more, and a 3D model of the pad lands about halfway between the two (see Checks). Above about 20 % strain (60A and 80A, and 85A on the oil bottle) the linear model is only a guide: real TPU is no longer linear there and the thin ribs bend far.', '',
          '## Highest stresses (PETG, 100 % infill)', '',
          '| Case | Part with the highest stress | von Mises (MPa) | Max principal (MPa) | Lowest safety factor | Largest displacement (mm) |', '|---|---|---|---|---|---|']
    for case, inf in infos.items():
        parts = {k: v for k, v in inf['parts'].items() if not k.startswith('Worm_')}
        nm, pv = max(parts.items(), key=lambda kv: max(kv[1]['vm_max'], kv[1]['s1_max']))
        L.append(f"| {case} | {PRETTY.get(nm, nm)} | {pv['vm_max']:.1f} | {pv['s1_max']:.1f} | {min(p['sf_min'] for p in parts.values()):.1f} | {inf['max_displacement_mm']:.2f} |")
    L += ['', 'The frame-plate peaks sit at the M3 screws into the motor cover; more than 5 mm from those screws the plates stay below 9 MPa. Of the finger parts, the links are the most stressed: 8.8, 23.8 and 28.1 MPa max principal (can, oil bottle, Chartreuse).',
          'The worm is left out of this table: its sharp neck corner is a stress singularity (about 99 MPa in every case); see the analysis report. The full per-part list is in `results/<case>/<case>_summary.json`.', '',
          '## How it was solved', '',
          '- **TPU pads.** The pad is a prism (the same section through its 9 mm height), held by the jaw on faces that run through that height, and the containers touch it along lines parallel to z. It is therefore solved as its 2D section (quadratic triangles; plane strain, with plane stress as the soft limit), with an anti-plane shear solve for the weight-carrying friction. The container is rigid. The jaw closes past first touch until the horizontal pad force equals the force the motor torque gives at the contact point; frictionless normal contact is solved exactly and the friction the container needs is spread in proportion to the pressure. The section result is extruded through the pad height for these files.',
          '- **PETG parts.** Each part was solved on its own with quadratic tetrahedra (TetGen mesh, scikit-fem), with the forces found at one part\'s joints passed to the next: jaw (pad force through the contact point), links, gear arms, worm wheels, worm, frame plates. The left jaw, left links and left pad show the mirror image of the right-side result; the left gear arms and left worm wheel are solved on their own meshes.',
          '- The 1 mm raised ribs on the plates\' outer faces are left out of the plate mesh, so the plate stresses err on the high side.',
          '- Static at 1 g, linear elastic: no shocks, no gripper self-weight. TPU: E from data sheets (85A, 95A) or Gent\'s Shore A relation (60A, 80A), Poisson\'s ratio 0.47.', '',
          '## Checks', '']
    for k_, v_ in checks.items():
        L.append(f'- {k_}: {v_}')
    L.append('')
    (PKG / 'README.md').write_text('\n'.join(L))
