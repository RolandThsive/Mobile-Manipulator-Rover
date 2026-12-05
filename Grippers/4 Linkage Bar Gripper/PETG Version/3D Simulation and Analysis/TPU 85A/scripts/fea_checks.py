"""Checks of the 3D solver: plate with a hole (Kt) and 3D jaw/link/arm stresses against the 2D plane-stress results."""
import csv, math, json
import numpy as np
import cadquery as cq
from fea_setup import *     # noqa: F401,F403


def plate_with_hole(W=100.0, t=2.0, r=5.0, s0=10.0, maxvol=1.5):
    shp = cq.Workplane('XY').box(W, W, t).faces('>Z').workplane().hole(2 * r).val()
    from OCP.BRepTools import BRepTools as _BT
    from OCP.BRepMesh import BRepMesh_IncrementalMesh as _BM
    _BT.Clean_s(shp.wrapped); _BM(shp.wrapped, 0.005, False, 0.05, True)
    nd, el, _ = F3.tet_mesh(shp, tol=0.005, ang=0.05, maxvol=maxvol, minratio=1.4, mindihedral=12)
    P = F3.Part('plate_hole', nd, el, PETG['E'], PETG['nu'])
    right = P.facets_where(np.abs(P.f_cen[:, 0] - W / 2) < 1e-6); left = P.facets_where(np.abs(P.f_cen[:, 0] + W / 2) < 1e-6)
    f = P.resultant_load(right, np.array([s0 * W * t, 0, 0]))
    nL = P.nodes_of_facets(left); xL = P.node_xyz[nL]
    n0 = nL[np.argmin(np.hypot(xL[:, 1], xL[:, 2]))]; n1 = nL[np.argmin(np.hypot(xL[:, 1] - 0.4 * W, xL[:, 2]))]
    u, rr, info = P.solve(f, [(nL, np.array([[1.0, 0, 0]])), (np.array([n0]), np.array([[0, 1.0, 0], [0, 0, 1.0]])), (np.array([n1]), np.array([[0, 0, 1.0]]))])
    S = P.stresses(u)
    pv = P.m.p.T
    edge = (np.abs(np.hypot(pv[:, 0], pv[:, 1]) - r) < 0.05) & (np.abs(pv[:, 0]) < 0.6)
    kt = float(S['s1'][edge].max() / s0)
    dW = 2 * r / W; kt_heywood = (2 + (1 - dW) ** 3) / (1 - dW)
    return dict(Kt_3D=kt, Kt_Heywood=kt_heywood, Kt_Kirsch=3.0, dofs=P.ndof, tets=len(el), cg_iters=info['iters'])


def compare_2d(case='Can355_Top'):
    c = build_cases()[case]
    rows = list(csv.DictReader(open(RESULTS / 'Simulation and Analysis' / 'data' / 'fea_results_per_newton.csv')))
    out = []
    for part2d, part3d, key in (('jaw', 'Jaw_R', 's1'), ('link', 'Link_R_Front', 's1'), ('arm', 'GearArm_R_Driven_Front', 'vm')):
        sel = sorted([r for r in rows if r['part'] == part2d and r['load_case'] == 'grip'], key=lambda r: float(r['object_width_mm']))
        ws = np.array([float(r['object_width_mm']) for r in sel])
        col = 'peak_max_principal_MPa_per_N' if key == 's1' else 'peak_von_mises_MPa_per_N'
        per_n = float(np.interp(c['w'], ws, [float(r[col]) for r in sel]))
        d_n = float(np.interp(c['w'], ws, [float(r['max_deformation_mm_per_N_PETG']) for r in sel]))
        j = json.load(open(FC / f'res_{part3d}__{case}.json'))
        s3d = j['s1_max_MPa'] if key == 's1' else j['vm_max_MPa']
        out.append(dict(part=part2d, measure='max principal' if key == 's1' else 'von Mises', stress_2D_MPa=per_n * c['F'], stress_3D_MPa=s3d,
                        ratio_3D_over_2D=s3d / (per_n * c['F']), deformation_2D_mm=d_n * c['F'], deformation_3D_mm=j['max_disp_mm']))
    return c, out
