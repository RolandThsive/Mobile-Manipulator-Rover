"""Set-up for the 3D per-part FEA of the gripper, Aluminium Version, under the three container load cases.
Everything needed by the solve and export steps is rebuilt from files, so each step can run in a fresh kernel.
Same method as the PETG Version; what changes is set here: the parts of Assembly_GripperV5d6_N20_AluminumSheet.step
(frame plates, motor cover, frame spacer and the wrap-around TPU pads differ from the PETG Version), the material of the
designed parts (aluminium 6061-T6) and the motor torque (the aluminium worm no longer limits it, so the N20 can push up
to its stall torque, 3.0 kg.cm).
Units: mm, N, MPa. Coordinates: gripper frame of GripperV5d6_N20 (x across, y along, z through the plates), closed pose."""
import sys, os, math, json, gc, time, pathlib
sys.path += ['/home/claude/work/scripts', '/home/claude/work/sa_src/scripts']   # motion library (motion_v53_lib, gripper_v31); this folder's own modules come first
import numpy as np
import cadquery as cq
import trimesh
import gripper_linkage as gl
import motion_v53_lib as M
import gripper_v31 as g
# the motion library puts its own folder first on the path: put this folder back in front, so that every module of the
# Aluminium Version (fea_pad, fea_solve, fea_jawpad, ...) is taken from here and never from the PETG working copies
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [_HERE] + [p for p in sys.path if p not in (_HERE, '/home/claude/work/scripts', '/home/claude/work/sa_src/scripts')] + ['/home/claude/work/scripts', '/home/claude/work/sa_src/scripts']
import fea3d as F3
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape

CACHE = '/home/claude/work/cache/alu_v1'                   # parts of the Aluminium Version (build_alu_cache.py)
IDX = json.load(open(f'{CACHE}/index.json'))
NAME2I = {}
for r in IDX:
    NAME2I.setdefault(r['name'], []).append(r['i'])
WORK = pathlib.Path(os.environ.get('CS_WORKDIR', 'work'))
FC = pathlib.Path(os.environ.get('FEA3D_CACHE', '/home/claude/work/alu/fc95'))   # FEA3D_CACHE: the result folder of one pad grade (Aluminium Version)
FC.mkdir(parents=True, exist_ok=True)
RESULTS = pathlib.Path('/home/claude/results')

# ------------------------------------------------------------------ materials and drive
ALU = dict(E=68900.0, nu=0.33, yield_=276.0, ultimate=310.0, shear=159.0, bearing=414.0)   # 6061-T6 (MPa), as in the earlier capacity study
G0, KGCM = 9.80665, 98.0665
MU_PAD = 0.5
T_M = 3.0 * KGCM                                    # 60 RPM N20 at stall, 3.0 kg.cm: the aluminium worm D-bore (about 17.5 kg.cm at 386 MPa bearing yield) no longer limits it
LAM = math.atan(math.pi / (2 * math.pi * 3.5))      # worm lead angle (m1, 1 start, pitch radius 3.5)
def eta(mu, an=math.radians(20)):
    return math.tan(LAM) / math.tan(LAM + math.atan(mu / math.cos(an)))
ETA = eta(0.25)                                     # worm drive taken as dry, mu 0.25, as for the PETG Version
TR_MOTOR = 13 * ETA * T_M                           # gear torque per side when the motor pushes 3.0 kg.cm
R_WHEEL, R_WORM = 13.0, 3.5
F_T = TR_MOTOR / R_WHEEL                            # worm-wheel tangential tooth force (= worm thrust per wheel)
F_A = (T_M / 2) / R_WORM                            # worm tangential force = wheel axial force, per wheel
F_R = F_T * math.tan(math.radians(20)) / math.cos(LAM)   # separating (radial) tooth force

A0, B0, C0, O0 = gl.A_CLOSED, gl.B, gl.C_CLOSED, gl.O
P0L = np.array([gl.P0[0], gl.P0[1], 23.0])
Z_FRONT, Z_BACK = 30.5, 15.5                        # mid-planes of the front and back links / arms
SCREWS = [(7.0, 0.0), (16.5, -9.5), (16.5, 9.5), (26.0, 0.0)]   # M2 arm-to-wheel screws (right side)


def load_shape(name, k=0):
    s = TopoDS_Shape(); BRepTools.Read_s(s, f'{CACHE}/{NAME2I[name][k]:03d}.brep', BRep_Builder()); return cq.Shape.cast(s)


cross2 = lambda a, b: a[0] * b[1] - a[1] * b[0]


def rot3(v, a):
    c, s = math.cos(a), math.sin(a); v = np.asarray(v, float)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]])


def statics_general(theta, Fp):
    """Right jaw, 2D four-bar statics. Fp = in-plane force ON the pad (N).
    Returns FA (force ON the jaw at A from the gear arms), fC (link force, along u; on the jaw = fC*u), TR (gear torque)."""
    A, C, phi, T = gl.jaw_pose(theta); P = T(gl.P0)
    u = (C - gl.B) / np.linalg.norm(C - gl.B)
    fC = -cross2(P - A, Fp) / cross2(C - A, u)
    FA = -(np.asarray(Fp, float) + fC * u)
    TR = cross2(A - gl.O, -FA)
    return dict(A=A, C=C, P=P, phi=phi, u=u, fC=fC, FA=FA, TR=TR, n=gl.rot(np.array([1.0, 0.0]), phi))


def link_angle(theta):
    C = gl.rocker_pin(theta)
    return math.atan2(*(C - B0)[::-1]) - math.atan2(*(C0 - B0)[::-1])


def build_cases():
    props = json.load(open(RESULTS / 'Containers' / 'container_properties.json'))
    cont = {'Can355': ('US12oz_Can_355mL', dict(Side=(66.07, 61.0), Top=(66.07, 74.0))),
            'OliveOil1L': ('OliveOil_Marasca_1L', dict(Side=(74.5, None), Top=(31.5, 296.0))),
            'Chartreuse700': ('Chartreuse_70cl', dict(Side=(82.0, None), Top=(36.8, 244.5)))}
    cases = {}
    for cn, (key, grips) in cont.items():
        mass = props[key]['mass_kg']
        for gname in ('Side', 'Top'):
            w, zc = grips[gname]
            if zc is None:
                zc = float(props[key]['cg_z_mm'])
            th = gl.theta_for_opening(w); W_ = mass * G0; f = W_ / 2
            s_n = statics_general(th, statics_general(th, [1.0, 0.0])['n'])
            if gname == 'Side':          # gripper horizontal, front plate up: weight along -z, carried by pad friction
                F = TR_MOTOR / s_n['TR']; f_ip = np.zeros(2); f_z = -f
            else:                        # gripper pointing down: weight along -y
                s_f = statics_general(th, np.array([0.0, -f])); F = (TR_MOTOR - s_f['TR']) / s_n['TR']; f_ip = np.array([0.0, -f]); f_z = 0.0
            Fp = F * s_n['n'] + f_ip
            st = statics_general(th, Fp)
            cases[f'{cn}_{gname}'] = dict(container=cn, step=key, grip=gname, w=w, theta=th, mass=mass, W=W_, F=F, f=f, f_z=f_z,
                                          f_ip=f_ip, Fp=Fp, mu_req=f / F, slips=bool(f / F > MU_PAD), st=st, zc=zc,
                                          gear_angle=th - gl.THETA_CLOSED, link_rot=link_angle(th))
    return cases


# ------------------------------------------------------------------ meshing (cached)
MESH_SPEC = {'Jaw_R': (0.03, 0.25, 0.6), 'Link_R_Front': (0.03, 0.25, 0.25), 'Link_R_Back': (0.03, 0.25, 0.25),
             'GearArm_R_Driven_Front': (0.06, 0.4, 0.45), 'GearArm_R_Driven_Back': (0.06, 0.4, 0.45),
             'GearArm_L_Idler_Front': (0.06, 0.4, 0.45), 'GearArm_L_Idler_Back': (0.06, 0.4, 0.45),
             'WormWheel_m1.0_26T_R': (0.15, 0.8, 0.6, 2.0), 'WormWheel_m1.0_26T_L': (0.2, 0.9, 0.9, 2.5), 'Worm_m1.0_1start_N20': (0.07, 0.45, 0.3),
             'Frame_Plate_Front': (0.05, 0.3, 1.0), 'Frame_Plate_Back': (0.05, 0.3, 1.0)}


def get_mesh(name, force=False):
    fn = FC / f'mesh_{name}.npz'
    if fn.exists() and not force:
        d = np.load(fn); return d['nodes'], d['elems']
    spec = MESH_SPEC[name]; tl, an, mv = spec[:3]; mr = spec[3] if len(spec) > 3 else 1.6
    shp = load_shape(name)
    # Aluminium Version: the frame plate has no raised ribs (only a 1 mm boss ring around each 626 pocket): meshed whole
    from OCP.BRepTools import BRepTools as _BT
    from OCP.BRepMesh import BRepMesh_IncrementalMesh as _BM
    for attempt in range(4):
        try:
            _BT.Clean_s(shp.wrapped); _BM(shp.wrapped, tl, False, an, True)
            nd, el, _ = F3.tet_mesh(shp, tol=tl, ang=an, maxvol=mv, minratio=mr, mindihedral=8)
            break
        except RuntimeError:
            tl *= 0.7
    else:
        raise RuntimeError('could not mesh ' + name)
    np.savez_compressed(fn, nodes=nd, elems=el)
    return nd, el


def get_part(name):
    nd, el = get_mesh(name)
    return F3.Part(name, nd, el, ALU['E'], ALU['nu'])


# ------------------------------------------------------------------ selections
def radial_sel(part, cx, cy, r, z0=-1e9, z1=1e9, tol=0.08):
    rr = np.hypot(part.f_cen[:, 0] - cx, part.f_cen[:, 1] - cy)
    return part.facets_where((np.abs(rr - r) < tol) & (part.f_cen[:, 2] > z0 - 1e-6) & (part.f_cen[:, 2] < z1 + 1e-6) & (np.abs(part.f_nrm[:, 2]) < 0.2))


def annulus_sel(part, cx, cy, r0, r1, z, tol=0.02):
    rr = np.hypot(part.f_cen[:, 0] - cx, part.f_cen[:, 1] - cy)
    return part.facets_where((rr > r0 - 0.05) & (rr < r1 + 0.05) & (np.abs(part.f_cen[:, 2] - z) < tol) & (np.abs(part.f_nrm[:, 2]) > 0.95))


def within_sel(part, cx, cy, rmax):
    rr = np.hypot(part.f_cen[:, 0] - cx, part.f_cen[:, 1] - cy)
    return part.facets_where(rr < rmax)


def radial_dirs(xyz, cx, cy):
    d = np.c_[xyz[:, 0] - cx, xyz[:, 1] - cy, 0 * xyz[:, 0]]
    return (d / np.linalg.norm(d, axis=1)[:, None])[:, None, :]


# ------------------------------------------------------------------ results
def stress_fields(part, u):
    S = part.stresses(u)
    vm, s1 = S['vm'], S['s1']
    sf = ALU['yield_'] / np.maximum(vm, 1e-6)                 # ductile aluminium: von Mises against the yield strength
    return dict(disp=part.vertex_disp(u), vm=vm, s1=s1, s3=S['s3'], sf=np.minimum(sf, 999.0),
                vm_qp_max=S['vm_qp_max'], s1_qp_max=S['s1_qp_max'])


def save_result(name, case, part, u, extra):
    fields = stress_fields(part, u)
    np.savez_compressed(FC / f'res_{name}__{case}.npz', disp=fields['disp'], vm=fields['vm'], s1=fields['s1'], s3=fields['s3'], sf=fields['sf'])
    summ = dict(part=name, case=case, max_disp_mm=float(np.linalg.norm(fields['disp'], axis=1).max()),
                vm_max_MPa=float(fields['vm'].max()), s1_max_MPa=float(fields['s1'].max()),
                vm_qp_max_MPa=fields['vm_qp_max'], s1_qp_max_MPa=fields['s1_qp_max'],
                sf_min=float(fields['sf'].min()), **extra)
    json.dump(summ, open(FC / f'res_{name}__{case}.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))
    return summ
