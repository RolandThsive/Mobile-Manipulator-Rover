"""Reproduces every number of the report and pictures 02-08 and 11.
Needs only: Python 3.10+, numpy, scipy, shapely 2, matplotlib.     Run:  python scripts/run_analysis.py   (about 1-3 min)
Inputs : ../data/outlines/*.json   mid-plane outlines of the jaw, one link and one gear arm, cut from the STEP model
         ../data/worm_sections.csv  worm cross-sections along its axis, cut from the STEP model
Outputs: ../data/*.csv and ../pictures/02..08, 11 (*.png)
Units  : mm, N, MPa (N/mm2), N.mm; motor torque in kg.cm (1 kg.cm = 98.07 N.mm)."""
import os, sys, json, math, csv, textwrap
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import shapely
from shapely.geometry import Polygon, Point, box
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gripper_linkage as gl
import fea2d as fe
DATA, PICS = os.path.join(HERE, '..', 'data'), os.path.join(HERE, '..', 'pictures')
os.makedirs(PICS, exist_ok=True)
G, KGCM = 9.80665, 98.0665                     # m/s2, N.mm per kg.cm
MU_PAD = 0.5                                   # TPU pad on a typical object (conservative)
WIDTHS = [5, 20, 40, 60, 80, 100, 120]         # object widths studied (mm)

# ---- figure style: drawn 8.5 in wide for a GitHub README column (about 880 px); text 10 / 9 / 8 pt
W, DPI = 8.5, 220
plt.rcParams.update({'font.size': 9, 'axes.titlesize': 10, 'axes.labelsize': 10, 'legend.fontsize': 9,
                     'xtick.labelsize': 8, 'ytick.labelsize': 8, 'axes.titlelocation': 'left', 'axes.titleweight': 'normal',
                     'axes.spines.top': False, 'axes.spines.right': False, 'xtick.direction': 'out', 'ytick.direction': 'out',
                     'legend.frameon': False, 'axes.axisbelow': True, 'grid.color': '#e6e6e6', 'grid.linewidth': 0.6})
BLUE, VERMILION, GREEN, AMBER, ALARM, GREY, INK = '#0072B2', '#D55E00', '#009E73', '#E69F00', '#d1495b', '#666666', '#191919'
def letter(ax, s):
    ax.annotate(s, (0, 1), xycoords='axes fraction', xytext=(-8, 6), textcoords='offset points', ha='right', va='baseline', fontsize=11, weight='bold')
def save(fig, name):
    path = os.path.join(PICS, name); fig.savefig(path, dpi=DPI, bbox_inches='tight', pad_inches=0.04)
    if callable(globals().get('CHECK')): CHECK(fig, path)          # optional layout check, supplied by the caller
    plt.close(fig); print('  wrote pictures/' + name)
def write_csv(name, header, rows):
    with open(os.path.join(DATA, name), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print('  wrote data/' + name)

# ===================================================================== 1. materials, motors, worm drive
PETG = dict(name='PETG, 100% infill (printed)', t=45.0, s=27.0, br=50.0, E=2000.0, nu=0.38)
ALU = dict(name='Aluminium 6061-T6', t=276.0, s=159.0, br=414.0, E=69000.0, nu=0.33)
PIN_YIELD = {'SS304 (annealed)': 215.0, 'Brass (drawn)': 200.0}
MOTORS = {'100 RPM': (0.52, 1.8), '60 RPM': (0.97, 3.0), '40 RPM': (1.2, 3.0), '15 RPM': (1.5, 10.0)}   # (rated, stall) kg.cm at 12 V
LAM = math.atan(math.pi / (2 * math.pi * 3.5))         # worm lead angle: lead = pi mm (m1, 1 start), pitch radius 3.5 mm
def eta(mu, an=math.radians(20)):                       # worm-drive efficiency, normal pressure angle 20 deg
    return math.tan(LAM) / math.tan(LAM + math.atan(mu / math.cos(an)))
ETA = eta(0.25)                                         # dry PETG on PETG
R_WHEEL, RATIO = 13.0, 26                               # worm-wheel pitch radius (mm), 26:1 per wheel; the worm drives both wheels
write_csv('materials.csv', ['material', 'tensile_or_yield_MPa', 'shear_MPa', 'bearing_MPa', 'E_MPa', 'poisson'],
          [[m['name'], m['t'], m['s'], m['br'], m['E'], m['nu']] for m in (PETG, ALU)] + [[k, v, round(0.58 * v, 1), '', 193000 if 'SS' in k else 100000, 0.3] for k, v in PIN_YIELD.items()])

# ===================================================================== 2. kinematics and force flow
rows = []
for th in np.arange(gl.THETA_CLOSED, gl.THETA_OPEN + 1e-9, 0.5):
    g0, g1 = gl.statics(th), gl.statics(th, MU_PAD)
    rows.append([round(th, 2), round(gl.opening(th), 3), round(math.degrees(g0['phi']), 3), round(g0['TR'], 3), round(g1['TR'], 3),
                 round(float(np.linalg.norm(g0['FA'])), 4), round(float(np.linalg.norm(g1['FA'])), 4), round(g0['fC'], 4), round(g1['fC'], 4)])
write_csv('kinematics.csv', ['gear_angle_deg', 'opening_mm', 'jaw_tilt_deg', 'gear_torque_per_N_grip_Nmm', 'gear_torque_per_N_grip_with_payload_Nmm',
                             'joint_A_force_per_N', 'joint_A_force_per_N_with_payload', 'link_force_per_N(neg=tension)', 'link_force_per_N_with_payload'], rows)
K = np.array(rows)
fig, axs = plt.subplots(1, 3, figsize=(W, 3.0))
axs[0].plot(K[:, 1], K[:, 3], color=BLUE, lw=1.8)
axs[0].set_ylabel('gear torque per N of grip (N·mm/N)')
axs[0].set_title(textwrap.fill(f'Lever arm falls from {K[0, 3]:.0f} to {K[-1, 3]:.0f} mm as the jaws open', 30))
axs[1].plot(K[:, 1], -K[:, 7], color=GREEN, lw=1.8, label='link B–C (tension)')
axs[1].plot(K[:, 1], K[:, 5], color=VERMILION, lw=1.8, label='joint A (arm–jaw)')
axs[1].legend(loc='lower left', handlelength=1.6)
axs[1].set_ylabel('force per N of grip (N/N)')
axs[1].set_title(textwrap.fill(f'Pin loads peak when closed, at {max(K[0, 5], -K[0, 7]):.1f}× the grip', 30))
axs[2].plot(K[:, 1], K[:, 2], color=BLUE, lw=1.8)
axs[2].set_ylabel('jaw tilt (°)')
axs[2].set_title(textwrap.fill(f'Pads are parallel only when closed; {K[-1, 2]:.0f}° tilt fully open', 30))
for ax, s in zip(axs, 'abc'):
    ax.set_xlabel('jaw opening (mm)'); ax.grid(True); ax.set_ylim(bottom=0); ax.margins(x=0.03); letter(ax, s)
fig.tight_layout(w_pad=1.5); save(fig, '02_kinematics_lever_forces_tilt.png')

# ===================================================================== 3. FEA validation (plate with a hole, Kt)
Wp, r = 100.0, 5.0
poly = box(-Wp / 2, -Wp / 2, Wp / 2, Wp / 2).difference(Point(0, 0).buffer(r, 256))
P, T = fe.mesh_polygon(poly, 2.5, refine=[(0, 0, 14, 0.35)])
F = np.zeros(2 * len(P)); s0 = 10.0
Rn = np.where(np.abs(P[:, 0] - Wp / 2) < 1e-6)[0]; Ln = np.where(np.abs(P[:, 0] + Wp / 2) < 1e-6)[0]
o = np.argsort(P[Rn, 1]); Rn = Rn[o]; ys = P[Rn, 1]; trib = np.zeros(len(Rn)); trib[1:] += np.diff(ys) / 2; trib[:-1] += np.diff(ys) / 2
F[2 * Rn] += s0 * trib
fixed = np.array(list(2 * Ln) + [2 * Ln[np.argmin(np.abs(P[Ln, 1]))] + 1])
u, sig, vm, s1, Ar, _ = fe.solve(P, T, 1.0, 2000.0, 0.38, fixed, F)
cen = P[T].mean(1); band = np.abs(cen[:, 0]) < 0.4
rr = np.hypot(cen[band, 0], cen[band, 1]); sx = sig[band, 0] / s0
KT_FEA = sig[np.hypot(cen[:, 0], cen[:, 1]) < r + 0.6][:, 0].max() / s0
dW = 2 * r / Wp; KT_HEYWOOD = (2 + (1 - dW) ** 3) / (1 - dW)        # finite-width plate, gross-section Kt (Heywood)
rk = np.linspace(r, 50, 200); kir = 1 + 0.5 * (r / rk) ** 2 + 1.5 * (r / rk) ** 4
fig, ax = plt.subplots(figsize=(W * 0.75, 3.4))
show, showk = rr <= 30, rk <= 30                                   # the region near the hole; the far field is flat at 1.0
ax.plot(rr[show], sx[show], '.', ms=2.5, color=BLUE, label=f'this 2D solver (peak Kt {KT_FEA:.2f})')
ax.plot(rk[showk], kir[showk], color=INK, lw=1.4, label='Kirsch exact solution, infinite plate (Kt 3.00)')
ax.set_xlabel('distance from the hole centre along x = 0 (mm)'); ax.set_ylabel('σx / applied stress'); ax.margins(0.04); ax.grid(True)
ax.set_title(textwrap.fill(f'Solver check: stress at a hole is {KT_FEA:.2f}× the applied stress; theory gives {KT_HEYWOOD:.2f} for this plate', 60))
ax.legend(loc='upper right')
fig.tight_layout(); save(fig, '11_fea_validation_plate_with_hole.png')

# ===================================================================== 4. FEA of the jaw, link and gear arm
def load_outline(name):
    d = json.load(open(os.path.join(DATA, 'outlines', f'{name}_outline.json')))
    return Polygon(d['exterior'], d['interiors']).buffer(0), d['thickness_mm']
jaw, t_jaw = load_outline('jaw'); link, t_link = load_outline('link'); arm, t_arm = load_outline('gear_arm')
def holes(poly):
    return [(Polygon(rg).centroid.x, Polygon(rg).centroid.y, math.sqrt(Polygon(rg).area / math.pi)) for rg in poly.interiors]
near = lambda H, pt: min(H, key=lambda h: math.hypot(h[0] - pt[0], h[1] - pt[1]))
HJ, HL, HA = holes(jaw), holes(link), holes(arm)
hA_j, hC_j = near(HJ, gl.A_CLOSED), near(HJ, gl.C_CLOSED); hC_l, hB_l = near(HL, gl.C_CLOSED), near(HL, gl.B); hA_a = near(HA, gl.A_CLOSED)
MESH = {'jaw': fe.mesh_polygon(jaw, 1.2, refine=[(hA_j[0], hA_j[1], hA_j[2] + 5, 0.3), (hC_j[0], hC_j[1], hC_j[2] + 5, 0.3)]),
        'link': fe.mesh_polygon(link, 0.8, refine=[(hC_l[0], hC_l[1], hC_l[2] + 4, 0.2), (hB_l[0], hB_l[1], hB_l[2] + 4, 0.2)]),
        'arm': fe.mesh_polygon(arm, 1.0, refine=[(hA_a[0], hA_a[1], hA_a[2] + 5, 0.25)] + [(x, y, rh + 1.5, 0.3) for x, y, rh in HA if rh < 1.5])}
THK = {'jaw': t_jaw, 'link': t_link, 'arm': t_arm}
def edge_traction(P, poly, yc, half, Fl):
    on = shapely.distance(shapely.points(P), poly.exterior) < 1e-3
    cand = np.where(on & (np.abs(P[:, 1] - yc) < half))[0]
    xmid = np.interp(P[cand, 1], [-145.0, -85.0], [9.24, 17.35])          # just inside the jaw's slanted pad-side edge
    e = cand[P[cand, 0] < xmid]; e = e[np.argsort(P[e, 1])]; ys = P[e, 1]
    trib = np.zeros(len(e)); dy = np.diff(ys); trib[1:] += dy / 2; trib[:-1] += dy / 2; w = trib / trib.sum()
    Fv = np.zeros(2 * len(P)); Fv[2 * e] += Fl[0] * w; Fv[2 * e + 1] += Fl[1] * w
    return Fv, e
def minimal_supports(P):
    i = int(np.argmin(P[:, 0] + P[:, 1])); j = int(np.argmax(np.hypot(P[:, 0] - P[i, 0], P[:, 1] - P[i, 1]))); d = P[j] - P[i]
    return [2 * i, 2 * i + 1, 2 * j + (0 if abs(d[1]) > abs(d[0]) else 1)], [i, j]
def rigid_free(P, u, ref):
    """Deformation relative to the part's supports: subtract the rigid-body motion that best fits the nodes 'ref' (pin-hole edges)."""
    c = P.mean(0); X = P - c
    A = np.zeros((2 * len(P), 3)); A[0::2, 0] = 1; A[1::2, 1] = 1; A[0::2, 2] = -X[:, 1]; A[1::2, 2] = X[:, 0]
    rows_ = np.sort(np.r_[2 * ref, 2 * ref + 1])
    sol = np.linalg.lstsq(A[rows_], u[rows_], rcond=None)[0]; return u - A @ sol
REF = {'jaw': np.unique(np.r_[fe.boundary_nodes_on_circle(MESH['jaw'][0], *hA_j), fe.boundary_nodes_on_circle(MESH['jaw'][0], *hC_j)]),
       'link': fe.boundary_nodes_on_circle(MESH['link'][0], *hB_l),
       'arm': np.unique(np.concatenate([fe.boundary_nodes_on_circle(MESH['arm'][0], x, y, rh) for x, y, rh in HA if 2 * rh < 3.0 or abs(2 * rh - 6.0) < 0.2]))}
REF_TXT = {'jaw': 'pins A and C', 'link': 'pivot B', 'arm': 'the hub'}
def fea_case(part, theta, carry, E=2000.0, nu=0.38):
    """Linear plane-stress FEA for 1 N of grip on the pad. Loads are balanced (statics); 3 DOF restraints only."""
    s = gl.statics(theta, MU_PAD if carry else 0.0); P, T = MESH[part]; Fv = np.zeros(2 * len(P)); loaded = []
    if part == 'jaw':
        a = -s['phi']; Fp = gl.rot(np.array([1.0, 0.0]), s['phi']) + (np.array([0.0, -MU_PAD]) if carry else 0.0)
        Fe, e = edge_traction(P, jaw, gl.P0[1], 8.0, gl.rot(Fp, a)); Fv += Fe; loaded = list(e)
        fe.bearing_load(P, Fv, fe.boundary_nodes_on_circle(P, *hC_j), hC_j[0], hC_j[1], *gl.rot(s['fC'] * s['u'], a))
        fe.bearing_load(P, Fv, fe.boundary_nodes_on_circle(P, *hA_j), hA_j[0], hA_j[1], *gl.rot(s['FA'], a))
    elif part == 'link':                     # one of the two links carries half of the link force
        a = -(math.atan2(*(s['C'] - gl.B)[::-1]) - math.atan2(*(gl.C_CLOSED - gl.B)[::-1]))
        fe.bearing_load(P, Fv, fe.boundary_nodes_on_circle(P, *hC_l), hC_l[0], hC_l[1], *gl.rot(-s['fC'] * s['u'] / 2, a))
        fe.bearing_load(P, Fv, fe.boundary_nodes_on_circle(P, *hB_l), hB_l[0], hB_l[1], *gl.rot(s['fC'] * s['u'] / 2, a))
    else:                                    # one of the two gear arms: half the jaw force at A, reacted by the axle (force) and 4 M2 screws (torque)
        a = -math.radians(theta - gl.THETA_CLOSED); fA = gl.rot(-s['FA'] / 2, a)
        fe.bearing_load(P, Fv, fe.boundary_nodes_on_circle(P, *hA_a), hA_a[0], hA_a[1], *fA)
        ax_ = next(h for h in HA if abs(2 * h[2] - 6.0) < 0.2)
        fe.bearing_load(P, Fv, fe.boundary_nodes_on_circle(P, *ax_), ax_[0], ax_[1], *(-fA))
        Tq = gl.cross(np.array(hA_a[:2]) - np.array(ax_[:2]), fA); scr = [h for h in HA if 2 * h[2] < 3.0]
        for x, y, rh in scr:
            rv = np.array([x - ax_[0], y - ax_[1]]); L = np.linalg.norm(rv); tv = np.array([-rv[1], rv[0]]) / L
            fe.bearing_load(P, Fv, fe.boundary_nodes_on_circle(P, x, y, rh), x, y, *(-Tq / (len(scr) * L) * tv))
    fixed, sup = minimal_supports(P)
    u, sig, vm, s1, Ar, _ = fe.solve(P, T, THK[part], E, nu, np.array(fixed), Fv)
    bad = set(sup) | set(loaded); clean = np.array([not (bad & set(tri)) for tri in T])
    ud = rigid_free(P, u, REF[part])
    return dict(u=u, ud=ud, d_max=float(np.hypot(ud[0::2], ud[1::2]).max()), vm=vm, s1=s1, clean=clean, P=P, T=T,
                vm_max=float(vm[clean].max()), s1_max=float(s1[clean].max()),
                at=P[T].mean(1)[np.argmax(np.where(clean, np.maximum(vm, s1), -1))])
fea_rows, FEA = [], {}
for w in WIDTHS:
    th = gl.theta_for_opening(w)
    for carry in (False, True):
        for part in ('jaw', 'link', 'arm'):
            r_ = fea_case(part, th, carry); FEA[(w, carry, part)] = r_
            fea_rows.append([w, round(th, 2), 'grip + payload' if carry else 'grip', part, round(r_['vm_max'], 4), round(r_['s1_max'], 4),
                             round(r_['d_max'], 6), round(r_['at'][0], 2), round(r_['at'][1], 2)])
write_csv('fea_results_per_newton.csv', ['object_width_mm', 'gear_angle_deg', 'load_case', 'part', 'peak_von_mises_MPa_per_N',
                                         'peak_max_principal_MPa_per_N', 'max_deformation_mm_per_N_PETG', 'peak_x_mm', 'peak_y_mm'], fea_rows)
ALLOW = {'jaw': ('s1', PETG['t']), 'link': ('s1', PETG['t']), 'arm': ('vm', PETG['br'])}     # arm peak = bearing at the M2 screw holes
NAMES = {'jaw': ('The jaw (9 mm thick)', 'the wall of the C-pin bearing pocket'),
         'link': ('One link (5 mm thick, two work in parallel)', 'the lug around pin C'),
         'arm': ('One gear arm (5 mm thick, two work in parallel)', 'the M2 screw holes (bearing)')}
def mm(x): return f'{x:.1f}' if x >= 1 else f'{x:.2g}'          # two significant figures below 1 mm
for i, part in enumerate(('jaw', 'link', 'arm')):
    r_ = FEA[(5, True, part)]; key, allow = ALLOW[part]; per_n = r_[key + '_max']
    Ff = allow / per_n                                             # grip force (N per jaw) at which this part reaches failure stress
    P, T = r_['P'], r_['T']; v = r_['vm'] * Ff; ud = r_['ud'] * Ff
    dmag = np.hypot(ud[0::2], ud[1::2]); dmax = float(dmag.max())
    k = max(1.0, round({'jaw': 4.0, 'link': 1.5, 'arm': 3.0}[part] / max(dmax, 1e-9)))
    Pd = P + k * np.column_stack([ud[0::2], ud[1::2]])
    outline = {'jaw': jaw, 'link': link, 'arm': arm}[part]
    x0, y0, x1, y1 = outline.bounds; pw = (W - 1.0) / 2
    fig, axs = plt.subplots(1, 2, figsize=(W, min(9.0, pw * (y1 - y0) / (x1 - x0) + 2.4)))
    pc = PolyCollection(P[T], array=np.clip(v, 0, allow), cmap='plasma', edgecolors='none'); pc.set_clim(0, allow); axs[0].add_collection(pc)
    axs[0].plot(*r_['at'], marker='X', ms=10, mfc='white', mec=ALARM, mew=1.8, zorder=5)
    cb = fig.colorbar(pc, ax=axs[0], orientation='horizontal', fraction=0.045, pad=0.09)
    cb.set_label(f'von Mises stress (MPa); top of scale = PETG limit')
    axs[0].set_title(textwrap.fill(f'{NAMES[part][0]} fails first at {NAMES[part][1]} (✕), at ≈{Ff:.0f}\u00a0N of grip per jaw', 44))
    pc2 = PolyCollection(Pd[T], array=dmag[T].mean(1), cmap='viridis', edgecolors='none'); axs[1].add_collection(pc2)
    axs[1].plot(*outline.exterior.xy, color=GREY, lw=0.7, ls='--')
    for rg in outline.interiors: axs[1].plot(*rg.xy, color=GREY, lw=0.6, ls='--')
    cb2 = fig.colorbar(pc2, ax=axs[1], orientation='horizontal', fraction=0.045, pad=0.09); cb2.set_label(f'deformation relative to {REF_TXT[part]} (mm)')
    scale_txt = 'true scale' if k == 1 else f'drawn {k:.0f}× larger'
    axs[1].set_title(textwrap.fill(f'Bent shape at that load ({scale_txt}; dashed: unloaded): moves up to {mm(dmax)}\u00a0mm in PETG, '
                                   f'{mm(dmax * PETG["E"] / ALU["E"])}\u00a0mm in aluminium', 44))
    for ax, s in zip(axs, 'ab'):
        ax.autoscale(); ax.set_aspect('equal'); ax.margins(0.05); ax.set_xlabel('x (mm)'); letter(ax, s)
    axs[0].set_ylabel('y (mm)')
    fig.tight_layout(w_pad=2.0); save(fig, f'0{3 + i}_fea_{part}_stress_and_bending.png')

# ===================================================================== 5. drive-train limits (hand calculations)
ws = np.genfromtxt(os.path.join(DATA, 'worm_sections.csv'), delimiter=',', names=True)
ZP = float(ws['torsion_modulus_J_over_rmax_mm3'].min())          # weakest torsion section of the worm (neck at the D-bore bottom)
y_neck = float(ws['y_mm'][np.argmin(ws['torsion_modulus_J_over_rmax_mm3'])])
wf = 2 * math.sqrt(1.5 ** 2 - 1.0 ** 2)                          # D-flat width of the 3 mm N20 shaft (0.5 mm flat)
def dbore_Tm(br): return br * 7.1 * wf ** 2 / 8                  # N.mm: uniform crushing pressure on one half of the flat, 7.1 mm engaged
def wheel_TR(st): return st * 7.6 * 1.0 * 0.35 * R_WHEEL         # N.mm: Lewis, m1, z26 (Y 0.35), toothed face 7.6 mm
drive = []
for mat in (PETG, ALU):
    drive.append([mat['name'], 'worm D-bore on the motor shaft', round(dbore_Tm(mat['br']) / KGCM, 2)])
    drive.append([mat['name'], 'worm-wheel teeth (Lewis)', round(wheel_TR(mat['t']) / (13 * ETA) / KGCM, 2)])
    drive.append([mat['name'], f'worm neck torsion (y = {y_neck:.2f} mm, Zp {ZP:.1f} mm3)', round(mat['s'] * ZP / KGCM, 2)])
write_csv('drive_train_limits_motor_torque.csv', ['build', 'element', 'max_motor_torque_kgcm'], drive)
fig, ax = plt.subplots(figsize=(W, 3.2))
yy = np.arange(3); pv, av = [d[2] for d in drive[:3]], [d[2] for d in drive[3:]]
ax.barh(yy + 0.2, pv, height=0.38, color=AMBER, label='PETG build')
ax.barh(yy - 0.2, av, height=0.38, color=BLUE, label='aluminium build')
ax.text(av[0] + 0.3, -0.2, f'{av[0]:.1f}', va='center', fontsize=9, color=INK)          # headline number (the PETG one is in the title)
for lab_, st, yt in (('100 RPM stall', 1.8, 3.12), ('60 / 40 RPM stall', 3.0, 2.68), ('15 RPM stall', 10.0, 3.12)):
    ax.plot([st, st], [-0.6, yt + 0.3 if yt > 3 else 3.0], color=GREY, lw=0.9, ls=':')   # the 60/40 line stops below the 100 RPM label
    ax.text(st + 0.2, yt, f'{lab_} {st:g}', fontsize=9, color=GREY, ha='left', va='bottom')
ax.set_yticks(yy); ax.set_yticklabels(['worm D-bore\n(on the motor shaft)', 'worm-wheel teeth\n(bending)', 'worm neck\n(torsion)'])
ax.set_xlabel('motor torque at which the part fails (kg·cm)'); ax.set_ylim(-0.6, 3.45); ax.set_xlim(0, 33)
ax.set_title(f'In PETG the worm D-bore gives way first, at {pv[0]:.1f} kg·cm of motor torque')
ax.legend(loc='lower right'); ax.grid(axis='x', visible=True)
fig.tight_layout(); save(fig, '07_drive_train_limits.png')
fig, ax = plt.subplots(figsize=(W, 3.1))
ax.plot(ws['y_mm'], ws['torsion_modulus_J_over_rmax_mm3'], color=BLUE, lw=1.8)
ax.axvline(y_neck, color=ALARM, lw=1.0, ls='--')
ax.annotate(f'neck at y = {y_neck:.2f} mm: {ZP:.1f} mm³\n(Ø4.9 tube around the Ø3 bore)', (y_neck, ZP), xytext=(-30, 12), textcoords='offset points',
            ha='right', va='center', color=ALARM, fontsize=9, arrowprops=dict(arrowstyle='-', color=ALARM, lw=0.8))
for xa, xb, lab in ((-23.5, -18.5, '688 bearing'), (-18.5, -9.0, 'Ø8 journal'), (-8.0, 7.0, 'thread'), (9.9, 17.0, 'D-bore hub')):
    ax.axvspan(xa, xb, color='#f0f0f0', zorder=0, lw=0); ax.text((xa + xb) / 2, 113, lab, ha='center', fontsize=9, color=GREY)
ax.set_xlabel('position along the worm axis, y (mm)'); ax.set_ylabel('torsion modulus J / r (mm³)'); ax.set_ylim(0, 124); ax.margins(x=0.01)
ax.set_title(f'The worm is weakest in torsion at the neck above the motor-shaft bore')
ax.grid(True)
fig.tight_layout(); save(fig, '06_worm_torsion_sections.png')

# ===================================================================== 6. capacity: structure vs motor
C0 = {'684': 225.0, '694': 350.0, '625': 670.0}
def limits(mat, pin_y):
    out = {}
    for w in WIDTHS:
        th = gl.theta_for_opening(w); gr, ca = gl.statics(th), gl.statics(th, MU_PAD)
        TRn = max(gr['TR'], ca['TR']); FA = float(np.linalg.norm(ca['FA'])); fC = abs(ca['fC']); L = {}
        L['worm D-bore'] = 13 * ETA * dbore_Tm(mat['br']) / TRn
        L['worm-wheel teeth'] = wheel_TR(mat['t']) / TRn
        L['worm neck torsion'] = 13 * ETA * mat['s'] * ZP / TRn
        L['jaw'] = mat['t'] / FEA[(w, True, 'jaw')]['s1_max']; L['link'] = mat['t'] / FEA[(w, True, 'link')]['s1_max']
        L['gear arm'] = mat['br'] / FEA[(w, True, 'arm')]['vm_max']
        L['pin A (4 mm)'] = pin_y / (0.298 * FA); L['pin C (4 mm)'] = pin_y / (0.298 * fC); L['pin B (5 mm)'] = pin_y / (0.265 * fC)
        Mm = max(np.linalg.norm(7.25 * (st_['TR'] / R_WHEEL) * np.array([math.tan(math.radians(20)) / math.cos(LAM), 1.0]) - 3.5 * st_['FA']) for st_ in (gr, ca))
        L['gear axle (6 mm)'] = pin_y / (32 * Mm / (math.pi * 6 ** 3))
        L['684 bearings (C)'] = C0['684'] / (fC / 2); L['694 bearings (A)'] = C0['694'] / (FA / 2); L['625 bearings (B)'] = C0['625'] / (fC / 2)
        L['M2 screws arm-wheel'] = 8 * 9.5 * (0.58 * 450 * 1.79) / TRn
        out[w] = (th, gr['TR'], L)
    return out
kg = lambda F: 2 * MU_PAD * F / G
LP, LA = limits(PETG, PIN_YIELD['SS304 (annealed)']), limits(ALU, PIN_YIELD['SS304 (annealed)'])
srows = []
for w in WIDTHS:
    for lab, Lx in (('PETG', LP), ('Aluminium', LA)):
        th, TRg, L = Lx[w]; order = sorted(L.items(), key=lambda q: q[1])
        srows.append([w, round(th, 2), lab, order[0][0], round(order[0][1], 1), round(kg(order[0][1]), 2), order[1][0], round(order[1][1], 1), order[2][0], round(order[2][1], 1)])
write_csv('capacity_structure.csv', ['object_width_mm', 'gear_angle_deg', 'build', 'fails_first', 'grip_at_failure_N_per_jaw', 'payload_at_failure_kg',
                                     'second', 'second_N', 'third', 'third_N'], srows)
write_csv('structure_limits_all_elements.csv', ['object_width_mm', 'build', 'element', 'grip_at_failure_N_per_jaw', 'payload_at_failure_kg'],
          [[w, lab, el, round(v_, 1), round(kg(v_), 2)] for w in WIDTHS for lab, Lx in (('PETG', LP), ('Aluminium', LA)) for el, v_ in sorted(Lx[w][2].items(), key=lambda q: q[1])])
mrows = []
for name, (rt, st) in MOTORS.items():
    for w in WIDTHS:
        TRg = LP[w][1]
        Fr, Fs = 13 * ETA * rt * KGCM / TRg, 13 * ETA * st * KGCM / TRg
        mrows.append([name, rt, st, w, round(Fr, 2), round(kg(Fr), 2), round(Fs, 2), round(kg(Fs), 2)])
write_csv('capacity_motor.csv', ['motor', 'rated_kgcm', 'stall_kgcm', 'object_width_mm', 'grip_rated_N', 'payload_rated_kg', 'grip_stall_N', 'payload_stall_kg'], mrows)
fig, axs = plt.subplots(1, 2, figsize=(W, 3.5))
SER = [('100 RPM', BLUE), ('60 RPM', AMBER), ('15 RPM', GREEN)]
TITLES = ('PETG build: the 60/40 and 15 RPM motors can break it at stall', 'Aluminium build: every motor stalls before the structure fails')
for ax, (Lx, top, title), s in zip(axs, ((LP, 14, TITLES[0]), (LA, 21, TITLES[1])), 'ab'):
    lim = [kg(min(Lx[w][2].values())) for w in WIDTHS]
    ax.fill_between(WIDTHS, lim, top, color='#f2f2f2', lw=0); ax.plot(WIDTHS, lim, color=GREY, lw=1.8, ls=(0, (5, 3)))
    ax.text(62, top * 0.9, 'structure fails (dashed line: first failure)', ha='center', color=GREY, fontsize=9)
    for name, col in SER:
        ys_ = [row[7] for row in mrows if row[0] == name]
        ax.plot(WIDTHS, ys_, color=col, lw=1.8, marker='o', ms=4.5, mec='white', mew=0.9)
        ax.annotate(name if name != '60 RPM' else '60/40 RPM', (WIDTHS[-1], ys_[-1]), xytext=(5, 0), textcoords='offset points', va='center', fontsize=9, color=col)
    ax.set_xlim(0, 150); ax.set_ylim(0, top); ax.set_xticks([0, 20, 40, 60, 80, 100, 120]); ax.set_xlabel('object width (mm)'); ax.set_ylabel('payload held (kg)')
    ax.grid(axis='y', visible=True); ax.set_title(textwrap.fill(title, 40)); letter(ax, s)
fig.tight_layout(w_pad=2.0); save(fig, '08_capacity_vs_object_width.png')
print(f'worm lead angle {math.degrees(LAM):.2f} deg, efficiency dry {ETA:.3f}, greased {eta(0.12):.3f}, self-locking while friction > {math.tan(LAM) * math.cos(math.radians(20)):.3f}')
print(f'FEA check: Kt {KT_FEA:.3f} (Kirsch 3.000, Heywood finite plate {KT_HEYWOOD:.3f})')
print('done')
