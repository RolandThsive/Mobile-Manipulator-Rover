"""Figure 05 of the aluminium grade reports: how the wrap-around TPU pad sits on the jaw's finger, and where it is glued.
Geometry only (the same for every grade). Run in a fresh kernel: python fig05_glue.py OUT.png
Also writes the glue areas per face as JSON to $GLUE_JSON (default /home/claude/work/alu/glue_areas.json)."""
import os, sys, json, pathlib
os.environ.setdefault('FEA3D_CACHE', '/home/claude/work/alu/fc95')
sys.path.insert(0, '/home/claude/work/alu/fea')
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
import fea_pad as FP, fea_jawpad as JPm

OUT = pathlib.Path(sys.argv[1])
exec(open('/home/claude/work/alu/figs/_helpers.py').read())          # figure-style helpers loader (apply_figure_style, panel_letter, render_check)

X, T, mat = JPm.load_mesh()
# ---- the glued interface: faces shared by an aluminium tet and a TPU tet
FACES = np.array([[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]])


def faces_of(Tm):
    f = Tm[:, FACES].reshape(-1, 3); opp = np.repeat(np.arange(len(Tm)), 4)
    return np.sort(f, axis=1), f, opp


kj, fj, oj = faces_of(T[mat == JPm.MAT_JAW])
kt, ft, ot = faces_of(T[mat == JPm.MAT_TPU])
dt = {tuple(k): i for i, k in enumerate(kt)}
hit = [(i, dt[tuple(k)]) for i, k in enumerate(kj) if tuple(k) in dt]
IF = np.array([kt[j] for _, j in hit])                                   # interface triangles (corner nodes)
Ttpu = T[mat == JPm.MAT_TPU]
cen_tet = X[Ttpu[[ot[j] for _, j in hit]]].mean(axis=1)                  # centroid of the TPU tet on each face
A, B, C = (X[IF[:, k]] for k in range(3))
nrm = np.cross(B - A, C - A); area = 0.5 * np.linalg.norm(nrm, axis=1); nrm /= (2 * area)[:, None]
cen = (A + B + C) / 3
nrm *= np.sign(np.einsum('ij,ij->i', cen - cen_tet, nrm))[:, None]       # normal from the pad into the jaw
cat = np.where(np.abs(nrm[:, 2]) > 0.7, 'flanges', np.where(cen[:, 1] < -142.2, 'tip', np.where(nrm[:, 0] > 0, 'front', 'back')))
AREA = {k: float(area[cat == k].sum()) for k in ('front', 'back', 'tip', 'flanges')}
print('glued area by face (mm2):', {k: round(v, 1) for k, v in AREA.items()}, 'total %.1f' % area.sum())


def cut_tris(plane_pt, plane_n, tets):
    """Section of linear tets by a plane: list of polygons (3 or 4 points each)."""
    P = X[tets]; d = (P - plane_pt) @ plane_n
    keep = (d.min(axis=1) < 0) & (d.max(axis=1) > 0)
    polys = []
    for Pk, dk in zip(P[keep], d[keep]):
        pts = []
        for a, b in ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)):
            if dk[a] * dk[b] < 0:
                t = dk[a] / (dk[a] - dk[b]); pts.append(Pk[a] + t * (Pk[b] - Pk[a]))
        pts = np.array(pts)
        if len(pts) == 4:                                                 # order the quad around its centre
            c = pts.mean(axis=0); u = pts[1] - pts[0]; u /= np.linalg.norm(u); v = np.cross(plane_n, u)
            ang = np.arctan2((pts - c) @ v, (pts - c) @ u); pts = pts[np.argsort(ang)]
        polys.append(pts)
    return polys


def cut_lines(plane_pt, plane_n, mask):
    P = np.stack([A[mask], B[mask], C[mask]], axis=1); d = (P - plane_pt) @ plane_n
    segs = []
    for Pk, dk in zip(P, d):
        pts = [Pk[a] + dk[a] / (dk[a] - dk[b]) * (Pk[b] - Pk[a]) for a, b in ((0, 1), (0, 2), (1, 2)) if dk[a] * dk[b] < 0]
        if len(pts) == 2:
            segs.append(np.array(pts))
    return segs


apply_figure_style(sizes=(9, 8, 7))
GREY, GREEN, RED = '#a7adb3', '#3f9b4f', '#d62728'
fig = plt.figure(figsize=(7.2, 5.3))
gs = fig.add_gridspec(2, 2, height_ratios=[1.55, 1.0], width_ratios=[1.55, 1.0], hspace=0.42, wspace=0.22)
Y0 = FP.Y_PALM


def hsec(ax, z, title):
    n = np.array([0.0, 0.0, 1.0]); p = np.array([0.0, 0.0, z])
    for tets, col in ((T[mat == JPm.MAT_JAW], GREY), (T[mat == JPm.MAT_TPU], GREEN)):
        polys = [np.c_[Y0 - q[:, 1], q[:, 0]] for q in cut_tris(p, n, tets)]
        ax.add_collection(PolyCollection(polys, facecolors=col, edgecolors=col, linewidths=0.2, rasterized=True))
    segs = [np.c_[Y0 - s[:, 1], s[:, 0]] for s in cut_lines(p, n, np.ones(len(A), bool))]
    ax.add_collection(LineCollection(segs, colors=RED, linewidths=1.3))
    ax.set_aspect('equal'); ax.set_xlim(-4, 66); ax.set_ylim(-3, 33)
    ax.set_xlabel('distance from the palm end of the pad (mm)'); ax.set_ylabel('x, from the pad face (mm)')
    ax.set_title(title, fontsize=8, loc='left')


ax_a = fig.add_subplot(gs[0, :]); hsec(ax_a, 23.0, 'mid-height, z = 23 mm: the working part with its 11 cells, the back wall and the rounded end')
ax_b = fig.add_subplot(gs[1, 0]); hsec(ax_b, 17.5, 'bottom flange, z = 17.5 mm')
ax_b.set_xlim(-4, 66)
# ---- vertical cut across the pad at its centre
ax_c = fig.add_subplot(gs[1, 1])
yc = -121.836; n = np.array([0.0, 1.0, 0.0]); p = np.array([0.0, yc, 0.0])
for tets, col in ((T[mat == JPm.MAT_JAW], GREY), (T[mat == JPm.MAT_TPU], GREEN)):
    polys = [np.c_[q[:, 0], q[:, 2]] for q in cut_tris(p, n, tets)]
    ax_c.add_collection(PolyCollection(polys, facecolors=col, edgecolors=col, linewidths=0.2, rasterized=True))
segs = [np.c_[s[:, 0], s[:, 2]] for s in cut_lines(p, n, np.ones(len(A), bool))]
ax_c.add_collection(LineCollection(segs, colors=RED, linewidths=1.3))
ax_c.set_aspect('equal'); ax_c.set_xlim(-1.5, 23.5); ax_c.set_ylim(15, 31)
ax_c.set_xlabel('x, from the pad face (mm)'); ax_c.set_ylabel('z (mm)')
ax_c.set_title('across the pad at its centre,\n%.1f mm from the palm end' % (Y0 - yc), fontsize=8, loc='left')
for L, ax in zip('abc', (ax_a, ax_b, ax_c)):
    panel_letter(ax, L, dx=-0.08 if ax is ax_a else -0.2)
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
lab = {'front': 'front wall', 'back': 'back wall', 'tip': 'rounded end', 'flanges': 'top and bottom faces'}
h = [Patch(color=GREY, label='aluminium jaw (6061-T6)'), Patch(color=GREEN, label='TPU pad'),
     Line2D([], [], color=RED, lw=1.3, label='glue line: %.0f mm² in all (front wall %.0f, back wall %.0f, rounded end %.0f, top and bottom faces %.0f)' % (
         area.sum(), AREA['front'], AREA['back'], AREA['tip'], AREA['flanges']))]
fig.legend(handles=h, loc='lower center', ncol=2, bbox_to_anchor=(0.5, -0.06), fontsize=7)
# Methods: 05_pad_wraparound_glue.png
# 1. The jaw-and-pad mesh of the report (gmsh, the jaw and pad CAD solids fragmented so that they share their nodes where they touch).
# 2. Glue line: every triangle shared by an aluminium tetrahedron and a TPU tetrahedron; its area summed per face of the jaw's finger, by the face's direction.
# 3. Panels: the mesh cut by the planes z = 23 mm and z = 17.5 mm (along the pad) and y = -121.8 mm (across the pad at its centre); the glue line cut by the same planes.
fig.savefig(OUT, dpi=300, bbox_inches='tight')
print(render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)
json.dump(dict(area_mm2=AREA, total_mm2=float(area.sum())), open(os.environ.get('GLUE_JSON', '/home/claude/work/alu/glue_areas.json'), 'w'), indent=1)   # the glue areas, read by report/extra_alu.py
