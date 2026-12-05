"""Export of the 3D FEA for ParaView: posed whole-gripper scene per load case (VTU/VTM), stress-coloured GLBs,
colour bars, placed containers (STEP/STL/GLB) and pvpython helper scripts."""
import os, math, json, pathlib, shutil
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import trimesh
import matplotlib; matplotlib.use('Agg')
from matplotlib import cm, colors as mcolors
from fea_setup import *            # noqa: F401,F403

PKG = pathlib.Path(os.environ['GRIP_PKG']) if os.environ.get('GRIP_PKG') else RESULTS / 'Gripper_3D_FEA_ParaView'   # GRIP_PKG: one pad grade's package
ANALYSED_R = ['Jaw_R', 'Link_R_Front', 'Link_R_Back', 'GearArm_R_Driven_Front', 'GearArm_R_Driven_Back', 'WormWheel_m1.0_26T_R']
ANALYSED_L = ['GearArm_L_Idler_Front', 'GearArm_L_Idler_Back', 'WormWheel_m1.0_26T_L']
MIRRORED = {'Jaw_L': 'Jaw_R', 'Link_L_Front': 'Link_R_Front', 'Link_L_Back': 'Link_R_Back'}   # left part <- mirrored right result
CENTRE = ['Worm_m1.0_1start_N20', 'Frame_Plate_Front', 'Frame_Plate_Back']
ANALYSED = ANALYSED_R + ANALYSED_L + list(MIRRORED) + CENTRE


# ------------------------------------------------------------------ posing of every part
def body_pose(name, shape):
    c = shape.Center(); side = 'R' if c.x > 0 else 'L'
    if name.startswith('N20_'):
        return 'fixed', side
    b, s = M.body_of(name, shape)
    if b == 'jaw' and not name.startswith(('Jaw_', 'TPU_Pad')):
        ax_ = abs(c.x)
        if min(math.hypot(ax_ - A0[0], c.y - A0[1]), math.hypot(ax_ - C0[0], c.y - C0[1])) < 7.0:
            return 'jaw', side                                   # pins, bearings, shims and clips of joints A and C
        for sx, sy in SCREWS:
            if math.hypot(ax_ - sx, c.y - sy) < 3.0 and (c.z < 18.5 or c.z > 27.5):
                return ('gearR' if side == 'R' else 'gearL'), side   # M2 screws holding the arms to the worm wheel
        return 'fixed', side
    return b, s


def loc_matrix(loc):
    T = loc.wrapped.Transformation(); Mx = np.eye(4)
    for i in range(3):
        for j in range(4):
            Mx[i, j] = T.Value(i + 1, j + 1)
    return Mx


def pose_matrix(name, shape, theta):
    b, s = body_pose(name, shape)
    return loc_matrix(M.tf(b, s, theta))


# ------------------------------------------------------------------ writers
def vtu(path, pts, cells, celltype, point_data=None):
    ug = vtk.vtkUnstructuredGrid(); vp = vtk.vtkPoints(); vp.SetData(numpy_to_vtk(np.ascontiguousarray(pts, float), deep=True)); ug.SetPoints(vp)
    k = cells.shape[1]; arr = np.hstack([np.full((len(cells), 1), k, np.int64), cells.astype(np.int64)]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(cells), numpy_to_vtkIdTypeArray(arr, deep=True))
    ug.SetCells(celltype, ca)
    for nm, a in (point_data or {}).items():
        va = numpy_to_vtk(np.ascontiguousarray(a, float), deep=True); va.SetName(nm); ug.GetPointData().AddArray(va)
    if point_data and 'von_Mises' in point_data:
        ug.GetPointData().SetActiveScalars('von_Mises')
    w = vtk.vtkXMLUnstructuredGridWriter(); w.SetFileName(str(path)); w.SetInputData(ug); w.SetDataModeToAppended(); w.EncodeAppendedDataOff()
    w.SetCompressorTypeToZLib(); w.Write()


def vtm(path, entries):
    """entries: list of (block name, relative file path)."""
    lines = ['<?xml version="1.0"?>', '<VTKFile type="vtkMultiBlockDataSet" version="1.0" byte_order="LittleEndian">', '  <vtkMultiBlockDataSet>']
    from xml.sax.saxutils import quoteattr
    for i, (nm, rel) in enumerate(entries):
        lines.append(f'    <DataSet index="{i}" name={quoteattr(nm)} file={quoteattr(rel)}/>')
    lines += ['  </vtkMultiBlockDataSet>', '</VTKFile>']
    pathlib.Path(path).write_text('\n'.join(lines) + '\n')


def boundary_faces(elems):
    f = np.vstack([elems[:, [0, 2, 1]], elems[:, [0, 1, 3]], elems[:, [1, 2, 3]], elems[:, [0, 3, 2]]])
    key = np.sort(f, axis=1)
    _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    return f[idx[cnt == 1]]


def mirror_mesh(nodes, elems):
    n2 = nodes.copy(); n2[:, 0] *= -1; e2 = elems.copy(); e2[:, [1, 2]] = e2[:, [2, 1]]
    return n2, e2


def apply(Mx, pts):
    return pts @ Mx[:3, :3].T + Mx[:3, 3]


def load_by_index(i):
    s = TopoDS_Shape(); BRepTools.Read_s(s, f'{CACHE}/{i:03d}.brep', BRep_Builder()); return cq.Shape.cast(s)


def safe(n):
    return ''.join(ch if ch.isalnum() or ch in '-_.' else '_' for ch in n).replace('.', 'd')


HARDWARE = ('Screw', 'Hex nut', 'E-clip', 'Shim', '6', 'Rod', 'Spacer', 'N20_Stage', 'N20_Motor_', 'N20_Output_Gear', 'N20_Gearbox')


def surfaces_all(tol=0.05, ang=0.3, coarse=False):
    """Closed-pose surface triangulation, CAD colour and pose body of every part (cached).
    coarse=True: bearings, screws, nuts, clips, rods, spacers and the small N20 gears are tessellated coarser
    (they dominate the triangle count but are only context in the result scenes and GLBs)."""
    fn = FC / ('surfaces_ctx.npz' if coarse else 'surfaces_all.npz')
    if fn.exists():
        d = np.load(fn, allow_pickle=True); return d['items'].tolist()
    from OCP.BRepTools import BRepTools as _BT
    items = []
    for r in IDX:
        if r['name'].startswith('Hex nut'):
            continue                     # the M3 nuts of the PETG Version: the aluminium motor cover is tapped instead (no nut traps)
        s = load_by_index(r['i'])
        t_, a_ = (0.15, 0.8) if (coarse and r['name'].startswith(HARDWARE)) else (tol, ang)
        _BT.Clean_s(s.wrapped)
        vs, tris = s.tessellate(t_, a_)
        V = np.array([[v.x, v.y, v.z] for v in vs], np.float32); F = np.array(tris, np.int32)
        b, sd = body_pose(r['name'], s)
        items.append(dict(i=r['i'], name=r['name'], rgb=r['rgb'], V=V, F=F, body=b, side=sd))
    np.savez_compressed(fn, items=np.array(items, dtype=object))
    return items


# ------------------------------------------------------------------ analysed parts: mesh + results for one case
def analysed_part(name, case):
    """Closed-pose vertices, tets, vertex fields and pose body for every analysed part (left jaw/links are mirrored right results)."""
    src = MIRRORED.get(name, name)
    nd, el = get_mesh(src)
    d = np.load(FC / f'res_{src}__{case}.npz') if case else None
    fields = None
    if d is not None:
        disp = d['disp'].copy(); fields = dict(vm=d['vm'], s1=d['s1'], s3=d['s3'], sf=d['sf'])
    if name in MIRRORED:
        nd, el = mirror_mesh(nd, el)
        if d is not None:
            disp[:, 0] *= -1
    body = {'Jaw': 'jaw', 'Lin': 'link', 'Gea': 'gear', 'Wor': 'gear', 'Fra': 'fixed'}[name[:3]]
    side = 'L' if ('_L' in name and not name.startswith('Frame')) else 'R'
    if name.startswith('Worm_'):
        body, side = 'worm', 'C'
    elif body == 'gear':
        body = 'gearL' if side == 'L' else 'gearR'
    out = dict(nodes=nd, elems=el, body=body, side=side)
    if d is not None:
        out.update(disp=disp, **fields)
    return out


def nice_ceil(x):
    if x <= 0:
        return 1.0
    e = 10 ** math.floor(math.log10(x))
    for m in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if m * e >= x:
            return m * e
    return 10 * e


def nice_factor(dmax, target=5.0):
    for k in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000):
        if dmax * k >= target * 0.6:
            return k
    return 5000


# ------------------------------------------------------------------ one load case
CMAP = 'turbo'
VM_SCALE = float(os.environ.get('VM_SCALE', '40'))   # MPa, top of the von Mises colour scale in the GLBs, colour keys and renders (aluminium: 40)


def colours(v, vmax):
    return (matplotlib.colormaps[CMAP](np.clip(np.asarray(v) / vmax, 0, 1))[:, :4] * 255).astype(np.uint8)


def lighten(rgb, k=0.45):
    c = np.asarray(rgb, float); return c + (1 - c) * k


def placed_container(c):
    """4x4 matrix placing the container (its own frame: base at z = 0, axis z) between the jaws for case c."""
    yP = float(c['st']['P'][1]); zc = c['zc']; Mx = np.eye(4)
    if c['grip'] == 'Side':        # gripper horizontal, front plate up: container axis along +z, pads at the height zc
        Mx[:3, 3] = [0.0, yP, 23.0 - zc]
    else:                          # gripper pointing down: container axis along +y (its top toward the gripper)
        Mx[:3, :3] = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
        Mx[:3, 3] = [0.0, yP - zc, 23.0]
    return Mx


def export_case(case, c, surf, log=print):
    th = c['theta']; out = PKG / 'results' / case; out.mkdir(parents=True, exist_ok=True)
    parts = {nm: analysed_part(nm, case) for nm in ANALYSED}
    dmax = max(float(np.linalg.norm(p['disp'], axis=1).max()) for p in parts.values())
    vmax = VM_SCALE                    # one colour scale for every case; only the worm's neck corner goes above it
    k = nice_factor(dmax)
    entries = []; glb_def, glb_und = trimesh.Scene(), trimesh.Scene()
    for nm, p in parts.items():
        Mx = loc_matrix(M.tf(p['body'], p['side'], th))
        X = apply(Mx, p['nodes']); U = p['disp'] @ Mx[:3, :3].T
        p['vm'] = np.maximum(p['vm'], 0.0)              # the L2 projection can dip a hair below zero
        pdata = {'Displacement': U, 'Displacement_Magnitude': np.linalg.norm(U, axis=1), 'von_Mises': p['vm'],
                 'Max_Principal': p['s1'], 'Min_Principal': p['s3'], 'Safety_Factor': p['sf']}
        fn = f'{safe(nm)}.vtu'; vtu(out / fn, X, p['elems'], vtk.VTK_TETRA, pdata); entries.append((nm, fn))
        bf = boundary_faces(p['elems']); used = np.unique(bf); remap = -np.ones(len(X), np.int64); remap[used] = np.arange(len(used))
        col = colours(p['vm'][used], vmax)
        for scene, XX in ((glb_def, X + k * U), (glb_und, X)):
            tm = trimesh.Trimesh(XX[used], remap[bf], vertex_colors=col, process=False)
            scene.add_geometry(tm, node_name=nm, geom_name=nm)
    vtm(out / f'{case}_results.vtm', entries)
    # context: every other part, posed, merged into one file with its CAD colour
    PV, PF, PC, PI = [], [], [], []; off = 0
    for it in surf:
        if it['name'] in ANALYSED:
            continue
        Mx = loc_matrix(M.tf(it['body'], it['side'], th)); V = apply(Mx, it['V'].astype(float))
        PV.append(V); PF.append(it['F'] + off); off += len(V)
        PC.append(np.repeat((np.asarray(it['rgb']) * 255).astype(np.uint8)[None, :], len(it['F']), 0)); PI.append(np.full(len(it['F']), it['i']))
        tm = trimesh.Trimesh(V, it['F'], process=False)
        tm.visual.face_colors = np.r_[(lighten(it['rgb']) * 255).astype(np.uint8), 255]
        for scene in (glb_def, glb_und):
            scene.add_geometry(tm, node_name=f"{it['i']:03d}_{it['name']}", geom_name=f"{it['i']:03d}_{it['name']}")
    V = np.vstack(PV); F = np.vstack(PF)
    ug = vtk.vtkUnstructuredGrid(); vp = vtk.vtkPoints(); vp.SetData(numpy_to_vtk(V, deep=True)); ug.SetPoints(vp)
    arr = np.hstack([np.full((len(F), 1), 3, np.int64), F.astype(np.int64)]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(arr, deep=True)); ug.SetCells(vtk.VTK_TRIANGLE, ca)
    rgb = numpy_to_vtk(np.vstack(PC), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR); rgb.SetName('RGB'); ug.GetCellData().AddArray(rgb)
    pid = numpy_to_vtk(np.concatenate(PI).astype(np.int32), deep=True); pid.SetName('PartIndex'); ug.GetCellData().AddArray(pid)
    w = vtk.vtkXMLUnstructuredGridWriter(); w.SetFileName(str(out / 'context_parts.vtu')); w.SetInputData(ug)
    w.SetDataModeToAppended(); w.EncodeAppendedDataOff(); w.SetCompressorTypeToZLib(); w.Write()
    gdir = PKG / 'glb'; gdir.mkdir(exist_ok=True)
    glb_def.export(str(gdir / f'{case}_deformed_x{k}.glb')); glb_und.export(str(gdir / f'{case}_undeformed.glb'))
    colourbar(vmax, gdir / f'{case}_colour_scale_von_Mises.png', case, k)
    info = dict(case=case, theta_deg=th, opening_mm=c['w'], grip_force_N=c['F'], friction_per_pad_N=c['f'], mu_required=c['mu_req'],
                slips_at_mu_0p5=c['slips'], max_displacement_mm=dmax, vm_scale_max_MPa=vmax, exaggeration=k,
                parts={nm: dict(vm_max=float(p['vm'].max()), s1_max=float(p['s1'].max()), sf_min=float(p['sf'].min()),
                                disp_max=float(np.linalg.norm(p['disp'], axis=1).max())) for nm, p in parts.items()})
    json.dump(info, open(out / f'{case}_summary.json', 'w'), indent=1)
    log('  %-20s exported: %d analysed parts, %d context triangles, max disp %.3f mm (x%d), von Mises scale 0-%.0f MPa' % (
        case, len(parts), len(F), dmax, k, vmax))
    return info


def colourbar(vmax, path, case, k):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5.0, 0.9))
    norm = mcolors.Normalize(0, vmax)
    cb = fig.colorbar(cm.ScalarMappable(norm=norm, cmap=CMAP), cax=ax, orientation='horizontal')
    cb.set_label(f'von Mises stress (MPa), {case}; shapes drawn {k}x larger; above {vmax:g} MPa (worm neck corner) shown in the top colour', fontsize=8); cb.ax.tick_params(labelsize=8)
    fig.savefig(path, dpi=200, bbox_inches='tight'); plt.close(fig)


# ------------------------------------------------------------------ containers placed for each case
def export_containers(cases, log=print):
    import containers as C
    from OCP.gp import gp_Trsf
    built = {'Can355': C.can_parts(), 'OliveOil1L': C.marasca_parts(), 'Chartreuse700': C.chartreuse_parts()}
    cdir = PKG / 'containers'; cdir.mkdir(parents=True, exist_ok=True)
    for case, c in cases.items():
        parts = built[c['container']]; Mx = placed_container(c)
        T = gp_Trsf(); T.SetValues(*[float(Mx[i, j]) for i in range(3) for j in range(4)]); loc = cq.Location(T)
        assy = cq.Assembly(name=f'{case}_{c["step"]}')
        scene = trimesh.Scene(); meshes = []
        for nm, (s, rgba, mat, rho) in parts.items():
            assy.add(s, name=nm, color=cq.Color(*rgba), loc=loc)
            vs, tris = s.tessellate(0.05, 0.3)
            V = apply(Mx, np.array([[v.x, v.y, v.z] for v in vs])); F = np.array(tris)
            tm = trimesh.Trimesh(V, F, process=False)
            tm.visual.face_colors = (np.array([*rgba[:3], rgba[3]]) * 255).astype(np.uint8)
            scene.add_geometry(tm, node_name=nm, geom_name=nm); meshes.append(tm)
        base = cdir / f'{case}_{c["step"]}'
        assy.export(str(base) + '.step')
        trimesh.util.concatenate(meshes).export(str(base) + '.stl')
        scene.export(str(base) + '.glb')
        log('  %-20s container placed: %s (.step .stl .glb)' % (case, base.name))


# ------------------------------------------------------------------ offscreen renders of the results (for the report)
def render_case(case, c, surf, path, vmax, k=None, size=(1100, 1000), azimuth=-35.0, elevation=28.0):
    th = c['theta']; parts = {nm: analysed_part(nm, case) for nm in ANALYSED}
    if k is None:
        k = nice_factor(max(float(np.linalg.norm(p['disp'], axis=1).max()) for p in parts.values()))
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.AddRenderer(ren); rw.SetMultiSamples(0)
    lut = matplotlib.colormaps[CMAP]
    for nm, p in parts.items():
        Mx = loc_matrix(M.tf(p['body'], p['side'], th)); X = apply(Mx, p['nodes']) + k * (p['disp'] @ Mx[:3, :3].T)
        bf = boundary_faces(p['elems']); pd = tri_pd(X, bf)
        col = (lut(np.clip(p['vm'] / vmax, 0, 1))[:, :3] * 255).astype(np.uint8)
        ca = numpy_to_vtk(col, deep=True, array_type=vtk.VTK_UNSIGNED_CHAR); ca.SetName('col'); pd.GetPointData().SetScalars(ca)
        add_actor(ren, pd, None)
    for it in surf:
        if it['name'] in ANALYSED:
            continue
        Mx = loc_matrix(M.tf(it['body'], it['side'], th))
        add_actor(ren, tri_pd(apply(Mx, it['V'].astype(float)), it['F']), tuple(lighten(it['rgb'], 0.55)), opacity=0.35 if it['name'].startswith('N20_MotorCover') else 1.0)
    kit = vtk.vtkLightKit(); kit.SetKeyLightIntensity(0.9); kit.AddLightsToRenderer(ren)
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(0, -60, 23); cam.SetPosition(0, -60 - 700, 23); cam.SetViewUp(0, 0, 1)
    cam.Azimuth(azimuth); cam.Elevation(elevation); cam.SetViewAngle(18); ren.ResetCamera(); cam.Zoom(1.25); ren.ResetCameraClippingRange()
    ren.SetUseDepthPeeling(1); rw.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(rw); w2i.SetInputBufferTypeToRGB(); w2i.ReadFrontBufferOff(); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(str(path)); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write(); rw.Finalize()
    return k


def tri_pd(X, F):
    pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(X, float), deep=True))
    arr = np.hstack([np.full((len(F), 1), 3, np.int64), np.asarray(F, np.int64)]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(arr, deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
    return pd


def add_actor(ren, pd, rgb, opacity=1.0):
    nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(35); nf.SplittingOn(); nf.ConsistencyOn(); nf.Update()
    mp = vtk.vtkPolyDataMapper(); mp.SetInputData(nf.GetOutput())
    if rgb is None:
        mp.SetColorModeToDirectScalars(); mp.ScalarVisibilityOn()
    else:
        mp.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(mp); pr = a.GetProperty()
    if rgb is not None:
        pr.SetColor(*rgb)
    pr.SetOpacity(opacity); pr.SetInterpolationToPhong(); pr.SetAmbient(0.2); pr.SetDiffuse(0.8); pr.SetSpecular(0.2)
    ren.AddActor(a)


# ------------------------------------------------------------------ README of the ParaView package
PRETTY = {'Jaw_R': 'jaw (right)', 'Jaw_L': 'jaw (left)', 'Link_R_Front': 'link, front (right)', 'Link_R_Back': 'link, back (right)',
          'Link_L_Front': 'link, front (left)', 'Link_L_Back': 'link, back (left)', 'GearArm_R_Driven_Front': 'gear arm, front (right)',
          'GearArm_R_Driven_Back': 'gear arm, back (right)', 'GearArm_L_Idler_Front': 'gear arm, front (left)', 'GearArm_L_Idler_Back': 'gear arm, back (left)',
          'WormWheel_m1.0_26T_R': 'worm wheel (right)', 'WormWheel_m1.0_26T_L': 'worm wheel (left)', 'Worm_m1.0_1start_N20': 'worm',
          'Frame_Plate_Front': 'frame plate, front', 'Frame_Plate_Back': 'frame plate, back'}


def write_readme(cases, infos, checks):
    L = []
    L += ['# Gripper V5d6 (N20): 3D finite-element results for ParaView', '',
          'Six load cases: three filled containers, each held two ways. All 224 parts of `Assembly_GripperV5d6_N20` are in the scene.',
          'Fifteen structural parts carry results: jaws, links, gear arms, worm wheels, the worm and both frame plates.',
          'The containers are only the loads. They are not in the result files; `containers/` has them placed between the jaws for each case.', '',
          '## Folders', '',
          '| Folder | Contents |', '|---|---|',
          '| `model/` | The whole gripper in the closed pose, one `.vtu` per part. Open `Gripper_all.vtm` to load all of them at once. |',
          '| `results/<case>/` | One `.vtu` per analysed part with the result fields, and `<case>_results.vtm` to load all of them. `context_parts.vtu` holds every other part in the same pose, with its CAD colour in the cell array `RGB`. `<case>_summary.json` has the case numbers. |',
          '| `glb/` | `<case>_deformed_x<k>.glb`: stress colours with the deformation drawn k times larger. `<case>_undeformed.glb`: the same colours on the true shape. `<case>_colour_scale_von_Mises.png`: the colour key. |',
          '| `containers/` | Each case\'s container placed in the gripper frame, as `.step`, `.stl` and `.glb`. |',
          '| `scripts/` | `open_case.py` sets up a case in ParaView. `make_all_states.py` writes a `.pvsm` state and a screenshot for every case. |', '',
          'Units are mm, N and MPa. The coordinates are the gripper frame: x across the jaws, y along the gripper with the jaws toward -y, z through the plates.', '',
          '## Fields on the analysed parts (point data)', '',
          '- `Displacement`: a vector, in mm. `Displacement_Magnitude` is its length.',
          '- `von_Mises`, `Max_Principal` and `Min_Principal`: stresses in MPa.',
          '- `Safety_Factor`: 45 MPa (PETG tensile strength at 100 % infill) divided by the larger of the von Mises and the max principal stress. Values are capped at 999.', '',
          '## Viewing in ParaView (5.10 or newer)', '',
          '1. **File > Open** `results/<case>/<case>_results.vtm` and click **Apply**.',
          '2. Add **Filters > Warp By Vector** with Vectors = `Displacement`. Set the Scale Factor to the `exaggeration` value in `<case>_summary.json`; it is also the k in the GLB file name.',
          '3. Colour by `von_Mises`; a good preset is *Turbo*.',
          '4. **File > Open** `results/<case>/context_parts.vtu` and click **Apply**. Colour it by `RGB` (cells) and untick **Map Scalars** to get the CAD colours.',
          '5. Or skip steps 1 to 4: run `scripts/open_case.py` from **View > Python Shell > Run Script**, or in a terminal `pvpython scripts/open_case.py <case>`.',
          '   `pvpython scripts/make_all_states.py` writes `results/<case>/<case>.pvsm` for every case. Reload one with **File > Load State**.',
          '6. **File > Open** reads the `.glb` files directly. Blender, Windows 3D Viewer and other glTF viewers open them too.',
          '   To export your own: colour by a point array, then use **File > Export Scene > glTF**. ParaView writes `.gltf`.', '',
          '## Load cases', '',
          '| Case | Container | Mass (kg) | Grip | Opening (mm) | Gear angle (deg) | Grip force per jaw (N) | Friction needed per pad (N) | Friction coefficient needed | Holds with TPU pads (mu 0.5)? |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for case, c in cases.items():
        L.append(f"| {case} | {c['step'].replace('_', ' ')} | {c['mass']:.3f} | {c['grip']} | {c['w']:.1f} | {c['theta']:.1f} | {c['F']:.1f} | {c['f']:.2f} | {c['mu_req']:.2f} | {'no, it slips' if c['slips'] else 'yes'} |")
    L += ['', '- **Side grip**: the gripper is horizontal with its front plate up. The jaws close on the container body at the container\'s centre of gravity, and the weight acts along -z, out of the gripper plane.',
          '- **Top grip**: the gripper points down. It holds the can body near the top, the oil bottle by its ROPP cap and the Chartreuse by its neck swell. The weight acts along -y.',
          '- **Grip force**: the 60 RPM N20 is current-limited to 2.2 kg.cm. The dry PETG worm drive is 0.336 efficient, which gives 943 N.mm per gear; the four-bar statics turn that into the grip force.',
          '- **Weight**: each pad carries half of it in friction. Where the friction needed is above 0.5, the result shows the load the gripper would carry if the pads did not slip.', '',
          '## Highest stresses (PETG, 100 % infill)', '',
          '| Case | Part with the highest stress | von Mises (MPa) | Max principal (MPa) | Lowest safety factor | Largest displacement (mm) |', '|---|---|---|---|---|---|']
    for case, inf in infos.items():
        nm, pv = max(inf['parts'].items(), key=lambda kv: max(kv[1]['vm_max'], kv[1]['s1_max']))
        L.append(f"| {case} | {PRETTY.get(nm, nm)} | {pv['vm_max']:.1f} | {pv['s1_max']:.1f} | {min(p['sf_min'] for p in inf['parts'].values()):.1f} | {inf['max_displacement_mm']:.2f} |")
    L += ['', 'The full per-part list for each case is in `results/<case>/<case>_summary.json`.', '',
          '## How each part was loaded and held', '',
          'Each part was solved on its own with quadratic tetrahedra (TetGen mesh, scikit-fem). The forces found at one part\'s joints were passed to the next part:', '',
          '1. **Jaw**: the pad force is spread over the faces the TPU pad sits on, with its line of action through the pad centre. Joint A holds the jaw at its bearing pockets, radially and axially. Joint C holds it like a pin: along the link and axially, free to tilt about the link.',
          '   The in-plane joint forces match the four-bar statics to within 1 %.',
          '2. **Links** (front and back): each takes half the link force. The jaw\'s tilting moment at C becomes opposite axial forces in the two links, and the pin passes half the out-of-plane force to each link. Each link is clamped at pivot B.',
          '3. **Gear arms** (front and back): each takes half the joint-A force, plus the jaw\'s moment as opposite forces and half the out-of-plane force. Each arm is held radially at its hub on the Ø6 axle and fully at its four M2 screws to the worm wheel.',
          '4. **Worm wheels**: the screw forces from both arms are applied. The tooth in mesh holds the wheel in the tangential direction, and the worm\'s separating and axial forces are applied there. The bore is held radially and axially.',
          '5. **Worm**: the tooth forces from both wheels are applied. The worm is fixed at the D-bore on the motor shaft and held radially at the 688 journal.',
          '6. **Frame plates**: the axle and pivot loads go to the 626 and 625 bearing pockets in proportion to where they sit along each rod. The worm\'s reaction goes in at the motor-holder and spacer screws. Each plate is held at its six M3 screws into the motor cover.', '',
          'Simplifications:', '',
          '- The left jaw and left links show the mirror image of the right-side result; the parts and their loads are mirror images. The left gear arms and left worm wheel are solved on their own meshes.',
          '- The 1 mm raised ribs on the plates\' outer faces are left out of the plate mesh. This makes the plates slightly weaker, so their stresses err on the high side.',
          '- The analysis is static at 1 g: no shocks or accelerations, no gripper self-weight, linear elastic, and the TPU pads are not modelled as material.', '',
          '## Checks', '']
    for k_, v_ in checks.items():
        L.append(f'- {k_}: {v_}')
    L.append('')
    (PKG / 'README.md').write_text('\n'.join(L))
