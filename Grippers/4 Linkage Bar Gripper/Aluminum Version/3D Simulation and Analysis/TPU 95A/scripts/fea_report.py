"""Report outputs of the 3D FEA: per-part table, 3D-vs-2D table and the overview renders of the six cases."""
import csv, json, math
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk
import matplotlib
from matplotlib import cm
import fea_export as FX
from fea_setup import *      # noqa: F401,F403

CASE_LABEL = {'Can355': 'US 12 oz can, 355 mL', 'OliveOil1L': '1 L olive-oil bottle', 'Chartreuse700': 'Chartreuse 70 cl'}


def tables(cases, infos, out_dir):
    rows = []
    for case, inf in infos.items():
        for nm, p in inf['parts'].items():
            rows.append([case, cases[case]['container'], cases[case]['grip'], nm, round(p['vm_max'], 3), round(p['s1_max'], 3),
                         round(min(p['sf_min'], 999.0), 2), round(p['disp_max'], 4)])
    with open(out_dir / 'fea3d_results_by_case.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['case', 'container', 'grip', 'part', 'peak_von_mises_MPa', 'peak_max_principal_MPa', 'min_safety_factor_vs_45MPa', 'max_displacement_mm'])
        w.writerows(rows)
    with open(out_dir / 'fea3d_load_cases.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['case', 'container', 'mass_kg', 'grip', 'opening_mm', 'gear_angle_deg', 'grip_force_per_jaw_N', 'friction_needed_per_pad_N',
                    'friction_coefficient_needed', 'slips_with_mu_0p5', 'joint_A_force_N', 'link_force_N'])
        for case, c in cases.items():
            w.writerow([case, c['container'], round(c['mass'], 4), c['grip'], round(c['w'], 2), round(c['theta'], 2), round(c['F'], 2), round(c['f'], 3),
                        round(c['mu_req'], 3), c['slips'], round(float(np.linalg.norm(c['st']['FA'])), 2), round(-c['st']['fC'], 2)])
    return rows


def render_overview_panel(case, c, surf, path, vmax, k, container_parts, size=(900, 1000), hide_front=True, scale=100.0):
    th = c['theta']; parts = {nm: FX.analysed_part(nm, case) for nm in FX.ANALYSED}
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(*size); rw.AddRenderer(ren); rw.SetMultiSamples(0)
    lut = matplotlib.colormaps[FX.CMAP]
    for nm, p in parts.items():
        if hide_front and nm == 'Frame_Plate_Front':
            continue
        Mx = FX.loc_matrix(M.tf(p['body'], p['side'], th)); X = FX.apply(Mx, p['nodes']) + k * (p['disp'] @ Mx[:3, :3].T)
        bf = FX.boundary_faces(p['elems']); pd = FX.tri_pd(X, bf)
        col = (lut(np.clip(p['vm'] / vmax, 0, 1))[:, :3] * 255).astype(np.uint8)
        ca = numpy_to_vtk(col, deep=True, array_type=vtk.VTK_UNSIGNED_CHAR); ca.SetName('col'); pd.GetPointData().SetScalars(ca)
        FX.add_actor(ren, pd, None)
    for it in surf:
        if it['name'] in FX.ANALYSED or it['name'].startswith('N20_MotorCover'):
            continue
        if hide_front and float(it['V'][:, 2].mean()) > 33.4:
            continue                                   # front-plate hardware, hidden with the front plate
        Mx = FX.loc_matrix(M.tf(it['body'], it['side'], th))
        FX.add_actor(ren, FX.tri_pd(FX.apply(Mx, it['V'].astype(float)), it['F']), tuple(FX.lighten(it['rgb'], 0.55)))
    Mc = FX.placed_container(c)
    for nm, (s, rgba, mat, rho) in container_parts.items():
        vs, tris = s.tessellate(0.1, 0.4)
        V = FX.apply(Mc, np.array([[v.x, v.y, v.z] for v in vs]))
        FX.add_actor(ren, FX.tri_pd(V, np.array(tris)), tuple(rgba[:3]), opacity=0.18)
    kit = vtk.vtkLightKit(); kit.SetKeyLightIntensity(0.9); kit.AddLightsToRenderer(ren)
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(0, -55, 23); cam.SetPosition(0, -55, 23 + 900); cam.SetViewUp(0, 1, 0)
    cam.Elevation(-38); cam.Azimuth(28); cam.OrthogonalizeViewUp(); cam.SetViewAngle(20)
    cam.ParallelProjectionOn(); cam.SetParallelScale(scale)
    ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(6); ren.ResetCameraClippingRange(); rw.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(rw); w2i.SetInputBufferTypeToRGB(); w2i.ReadFrontBufferOff(); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(str(path)); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write(); rw.Finalize()
