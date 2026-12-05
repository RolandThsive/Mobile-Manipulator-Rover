"""Figures 02, 03, 04 and 06 of one aluminium grade report. Run in a fresh process:
    python grade_figs.py GRADE PICTURES_DIR [figs]      (figs: any of 02,03,04,06; default all)
Needs the grade's 2D pad results and its glued jaw-and-pad passes (FEA3D_CACHE is set here from the grade)."""
import os, sys, json, pathlib
G = sys.argv[1]
OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
WHICH = sys.argv[3].split(',') if len(sys.argv) > 3 else ['02', '03', '04', '06']
os.environ['GRIP_GRADE'] = G; os.environ['FEA3D_CACHE'] = '/home/claude/work/alu/fc' + G[:2]
sys.path.insert(0, '/home/claude/work/alu/fea')
exec(open('/home/claude/work/alu/figs/_helpers.py').read())
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import cm, colors as mcolors
from matplotlib.lines import Line2D
import fea_pad as FP, fea_jawpad as JPm, post_jawpad as PJ, fea_export2 as FX2
from fea_setup import build_cases, FC
assert str(FC).endswith('fc' + G[:2]), FC
ORDER = [('Can355_Side', 'Can 355 mL'), ('OliveOil1L_Side', 'Olive oil 1 L'), ('Chartreuse700_Side', 'Chartreuse 70 cl')]
base = build_cases()
JMAX = float(os.environ.get('JAW_SCALE_FIG2', '10')); PMAX = float(os.environ.get('PAD_SCALE_FIG2', '3'))
apply_figure_style(sizes=(9, 8, 7))

# ---------------------------------------------------------------- figure 2: the jaw and its glued pad, two cuts
if '02' in WHICH:
    fig = plt.figure(figsize=(7.2, 6.4))
    gs = fig.add_gridspec(5, 2, height_ratios=[1, 1, 1, 0.16, 0.05], hspace=0.32, wspace=0.12)
    for i, (case, name) in enumerate(ORDER):
        s2d = json.load(open(JPm.FC / f'pad_{case}__strain__TPU{G}.json'))
        R, t, phi = FP.jaw_rt(s2d['theta_deg']); ft = FP.first_touch(case, base[case])
        Gc = FX2.container_outline(base[case]['container']) + [0.0, ft['yc']]; Lc = (Gc - t) @ R
        for j, (zz, lab) in enumerate(((18.6, 'just above the jaw\'s bottom face (z = 18.6 mm)'), (23.0, 'mid-height (z = 23 mm)'))):
            ax = fig.add_subplot(gs[i, j])
            sec = PJ.section_z(case, grade=G, kind='pass2t', z=zz)
            P_, F_, v_ = sec['jaw']
            ax.tripcolor(FP.Y_PALM - P_[:, 1], P_[:, 0], F_, v_, shading='gouraud', cmap='turbo', vmin=0, vmax=JMAX, rasterized=True)
            Pt, Ft, vt = sec['tpu']
            ax.tripcolor(FP.Y_PALM - Pt[:, 1], Pt[:, 0], Ft, vt, shading='gouraud', cmap='viridis', vmin=0, vmax=PMAX, rasterized=True)
            m = (Lc[:, 0] < 0.6) & (Lc[:, 0] > -4.5)
            ax.plot(FP.Y_PALM - Lc[m, 1], Lc[m, 0], '.', color='0.45', ms=0.6)
            k = int(np.argmax(v_))
            if v_[k] > 0.75 * JMAX:
                xk, yk = FP.Y_PALM - P_[k, 1], P_[k, 0]
                ax.annotate('jaw %.1f MPa' % v_[k], (xk, yk), xytext=(xk + 9, yk + 7), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6, color='k'))
            ax.set_aspect('equal'); ax.set_xlim(-6, 64); ax.set_ylim(-4.5, 30)
            ax.set_yticks([0, 10, 20])
            if j == 1:
                ax.set_yticklabels([])
            else:
                ax.set_ylabel('%s\nx (mm)' % name)
            if i < 2:
                ax.set_xticklabels([])
            else:
                ax.set_xlabel('distance from the palm end of the pad (mm)')
            if i == 0:
                ax.set_title(lab, fontsize=8)
    for col, (cmap, vmax, lab) in enumerate((('turbo', JMAX, 'von Mises stress, aluminium jaw (MPa)'),
                                             ('viridis', PMAX, 'von Mises stress, TPU %s pad (MPa)' % G))):
        cax = fig.add_subplot(gs[4, col])
        cb = fig.colorbar(cm.ScalarMappable(norm=mcolors.Normalize(0, vmax), cmap=cmap), cax=cax, orientation='horizontal', extend='max')
        cb.set_label(lab, labelpad=1)
    out = OUT / '02_jaw_pad_bonded.png'
    # Methods: 02_jaw_pad_bonded.png
    # 1. The aluminium jaw and its TPU pad meshed together (gmsh) as one part, glued where they meet; quadratic tetrahedra.
    # 2. Load: the container's contact pressure and friction from the 2D contact model on the pad face, with the pressure gradient over the height that keeps the face straight against the rigid, upright container; joint forces as distributed loads (stress pass).
    # 3. Von Mises stress averaged at the nodes over each material's own elements, cut through the 3D field just above the jaw's bottom face and at mid-height; jaw and pad on separate colour scales.
    # 4. Grey dots: the container's outline at the jaws' final angle, in the jaw's frame (x = 0 is the pad face).
    fig.savefig(out, dpi=300, bbox_inches='tight')
    print('fig 02', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------------------------------------------------------- figure 3: squeeze and pressure along the pad
if '03' in WHICH:
    p2, t2 = FP.build_mesh()
    SIDE = [k for k, _ in ORDER]
    TITLE = {'Can355_Side': 'can, R 33.0 mm', 'OliveOil1L_Side': 'oil bottle, corner R 13 mm', 'Chartreuse700_Side': 'Chartreuse, R 41.0 mm'}
    GR = ('60A', '80A', '85A', '95A')
    GCOL = dict(zip(GR, [matplotlib.colormaps['viridis'](v) for v in (0.05, 0.38, 0.62, 0.86)]))
    face_v = np.where(np.abs(p2[:, 0]) < 2e-3)[0]; face_v = face_v[np.argsort(p2[face_v, 1])]

    def face_profile(case, plane, g):
        d = np.load(JPm.FC / f'pad_{case}__{plane}__TPU{g}.npz'); s = json.load(open(JPm.FC / f'pad_{case}__{plane}__TPU{g}.json'))
        return FP.Y_PALM - p2[face_v, 1], d['U'][face_v, 0], d['pressure'][face_v], s

    WIN = {'Can355_Side': (18, 46), 'OliveOil1L_Side': (0, 16), 'Chartreuse700_Side': (18, 46)}
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 4.6), sharey='row', gridspec_kw=dict(hspace=0.35, wspace=0.12))
    for j, case in enumerate(SIDE):
        for g in GR:
            pos, sq, pr, s = face_profile(case, 'strain', g)
            pos2, sq2, pr2, s2 = face_profile(case, 'stress', g)
            axs[0, j].fill_between(pos, sq, sq2, color=GCOL[g], alpha=0.22, lw=0)
            axs[0, j].plot(pos, sq, color=GCOL[g], lw=1.3, label='TPU %s (E %.1f MPa)' % (g, FP.GRADES[g]['E']))
            if g == G:
                p3, s3 = PJ.face_profile_3d(case, g, 'pass2t', z=23.0)
                axs[0, j].plot(p3, s3, color='k', lw=1.0, ls=(0, (3, 1.5)))
            axs[1, j].plot(pos, pr, color=GCOL[g], lw=1.3)
        for r_ in (0, 1):
            axs[r_, j].set_xlim(*WIN[case]); axs[r_, j].axhline(0, color='0.6', lw=0.5)
        axs[0, j].set_title(TITLE[case], fontsize=8)
        if case != 'OliveOil1L_Side':
            for r_ in (0, 1):
                axs[r_, j].axvline(FP.Y_PALM + 121.836, color='0.5', lw=0.6, ls=':')
    axs[0, 0].set_ylabel('squeeze into pad (mm)'); axs[1, 0].set_ylabel('contact pressure (MPa)')
    axs[0, 0].set_ylim(bottom=-0.05); axs[1, 0].set_ylim(bottom=-0.05)
    for j, L in enumerate('abc'):
        panel_letter(axs[0, j], L, dx=-0.08)
    for j, L in enumerate('def'):
        panel_letter(axs[1, j], L, dx=-0.08)
    fig.text(0.5, 0.155, 'distance from the palm end of the pad (mm)', ha='center', va='top', fontsize=8)
    h, l = axs[0, 0].get_legend_handles_labels()
    h += [Line2D([], [], color='0.3', lw=1.3), Line2D([], [], color='k', lw=1.0, ls=(0, (3, 1.5)))]
    l += ['2D section, plane strain (band: to plane stress)', 'TPU %s, 3D, glued to the jaw, mid-height' % G]
    fig.legend(h, l, loc='lower center', ncol=3, bbox_to_anchor=(0.5, -0.04), fontsize=7)
    fig.subplots_adjust(bottom=0.22, left=0.1)
    out = OUT / '03_pad_squeeze_profiles.png'
    # Methods: 03_pad_squeeze_profiles.png
    # 1. 2D section model: the TPU pad's mid-section (quadratic triangles), held where it is glued to the jaw, pressed by each rigid container; normal contact solved exactly with the jaw angle as unknown until the horizontal pad force equals the motor's grip force (N20 at its 3.0 kg.cm stall torque); friction in proportion to pressure; the force spread over the 13 mm pad face.
    # 2. Solid lines: plane strain; shaded band: from plane strain to plane stress (the two 2D limits).
    # 3. Black dashed line: the 3D model of the aluminium jaw with its glued pad under the same contact tractions (stress pass, pressure gradient over the height), the pad's displacement toward the jaw relative to the glued interface, at mid-height (z = 23 mm).
    # 4. Pressure: consistent traction from the nodal contact forces, plane strain; dotted line: pad centre.
    fig.savefig(out, dpi=300, bbox_inches='tight')
    print('fig 03', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------------------------------------------------------- figure 4: squeezed pad sections, 95A and 60A
if '04' in WHICH:
    p2, t2 = FP.build_mesh(); T3 = t2[:, :3]
    edges = np.sort(np.vstack([T3[:, [0, 1]], T3[:, [1, 2]], T3[:, [2, 0]]]), 1)
    ue, cnt = np.unique(edges, axis=0, return_counts=True); bnd = ue[cnt == 1]
    WIN = {'Can355_Side': (18.0, 46.0), 'OliveOil1L_Side': (-1.0, 27.0), 'Chartreuse700_Side': (18.0, 46.0)}
    G2 = ('95A', '60A')
    EMAX = {}
    for g in G2:
        e = max(json.load(open(FC / f'pad_{k}__strain__TPU{g}.json'))['strain_compression_max_pct'] for k, _ in ORDER)
        EMAX[g] = float(np.ceil(e / 5.0) * 5.0)
    fig = plt.figure(figsize=(7.2, 5.2))
    gs = fig.add_gridspec(4, 2, height_ratios=[1, 1, 1, 0.07], hspace=0.5, wspace=0.08)
    for i, (case, name) in enumerate(ORDER):
        x0, x1 = WIN[case]
        for j, g in enumerate(G2):
            ax = fig.add_subplot(gs[i, j])
            d = np.load(FC / f'pad_{case}__strain__TPU{g}.npz'); s = json.load(open(FC / f'pad_{case}__strain__TPU{g}.json'))
            U = d['U']; X = p2[:, 0] + U[:, 0]; Y = FP.Y_PALM - (p2[:, 1] + U[:, 1])
            ec = np.clip(-d['e3'] * 100.0, 0, None)
            ax.tripcolor(Y, X, T3, ec, shading='gouraud', cmap='magma_r', vmin=0, vmax=EMAX[g], rasterized=True)
            for (a_, b_) in bnd:
                ax.plot(FP.Y_PALM - p2[[a_, b_], 1], p2[[a_, b_], 0], color='0.55', lw=0.35, ls=(0, (2, 1.5)))
            from matplotlib.collections import LineCollection
            segs = [np.c_[Y[[a_, b_]], X[[a_, b_]]] for a_, b_ in bnd]
            ax.add_collection(LineCollection(segs, colors='k', linewidths=0.45))
            R, t, phi = FP.jaw_rt(s['theta_deg']); ft = FP.first_touch(case, base[case])
            Gc = FX2.container_outline(base[case]['container']) + [0.0, ft['yc']]; Lc = (Gc - t) @ R
            m = (FP.Y_PALM - Lc[:, 1] > x0 - 1) & (FP.Y_PALM - Lc[:, 1] < x1 + 1) & (Lc[:, 0] > -6)
            xs, ys = np.where(m, FP.Y_PALM - Lc[:, 1], np.nan), np.where(m, Lc[:, 0], np.nan)     # break the outline where it leaves the window
            ax.plot(xs, ys, color='#2c5aa0', lw=1.0)
            ax.set_xlim(x0, x1); ax.set_ylim(-3.6, 11.5); ax.set_aspect('equal')
            ax.set_xticks([]); ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_visible(False)
            ax.set_xlabel('squeeze %.2f mm, strain %.0f %%' % (s['max_squeeze_mm'], s['strain_compression_max_pct']), fontsize=8, labelpad=1)
            if i == 0:
                ax.set_title('TPU %s' % g, fontsize=9)
            if j == 0:
                ax.text(-0.03, 0.5, name, transform=ax.transAxes, rotation=90, ha='right', va='center', fontsize=8)
    for j, g in enumerate(G2):
        cax = fig.add_subplot(gs[3, j])
        cb = fig.colorbar(cm.ScalarMappable(norm=mcolors.Normalize(0, EMAX[g]), cmap='magma_r'), cax=cax, orientation='horizontal')
        cb.set_label('compressive strain, TPU %s (%%)' % g, labelpad=1)
    out = OUT / '04_pad_squeeze_sections.png'
    # Methods: 04_pad_squeeze_sections.png
    # 1. The pad's 2D mid-section model: quadratic plane-strain triangles, the pad held where it is glued to the jaw, the container rigid, contact solved exactly with the jaw angle as unknown until the pad pushes back with the motor's grip force (N20 at its 3.0 kg.cm stall torque, aluminium worm).
    # 2. Drawn at true scale in the jaw's frame: the squeezed pad (black outline; displacements not magnified), coloured by its largest compressive strain on one scale per grade; grey dashes: the pad before it is squeezed; blue: the container at the jaws' final angle.
    # 3. Under each panel: largest squeeze and largest compressive strain of that section.
    fig.savefig(out, dpi=300, bbox_inches='tight')
    print('fig 04', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------------------------------------------------------- figure 6: glue-line stresses along the pad
if '06' in WHICH:
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 4.1), sharex=True, gridspec_kw=dict(hspace=0.12, wspace=0.3))
    for j, (case, name) in enumerate(ORDER):
        prof, info = PJ.bond_profiles(case, grade=G, kind='pass2t')
        s2d = json.load(open(JPm.FC / f'pad_{case}__strain__TPU{G}.json'))
        c0, c1 = FP.Y_PALM - s2d['contact_y_to'], FP.Y_PALM - s2d['contact_y_from']
        for r_ in (0, 1):
            axs[r_, j].axvspan(c0, c1, color='0.88', lw=0, zorder=0)
            axs[r_, j].axhline(0, color='0.6', lw=0.5)
        for w, ls, lw, lab in (('front', '-', 1.2, 'front wall (pad\'s working side)'), ('back', '--', 0.9, 'back wall'), ('tip', ':', 1.2, 'rounded end'),
                               ('flanges', '-.', 0.9, 'top and bottom faces (flanges)')):
            mid, Tn, Cn, Sh = prof[w]
            axs[0, j].plot(mid, Tn, ls, color='#c0392b', lw=lw, label='tension, ' + lab)
            axs[0, j].plot(mid, Cn, ls, color='#2c5aa0', lw=lw, label='compression, ' + lab)
            axs[1, j].plot(mid, Sh, ls, color='k', lw=lw, label=lab)
        axs[0, j].set_title(name, fontsize=8)
        axs[0, j].set_xlim(0, 63)
    axs[0, 0].set_ylabel('normal (MPa)'); axs[1, 0].set_ylabel('shear (MPa)')
    for j, L in enumerate('abc'):
        panel_letter(axs[0, j], L, dx=-0.26)
    for j, L in enumerate('def'):
        panel_letter(axs[1, j], L, dx=-0.26)
    fig.text(0.5, 0.135, 'distance from the palm end of the pad (mm)', ha='center', va='top', fontsize=8)
    h = [Line2D([], [], color='#c0392b', lw=1.2), Line2D([], [], color='#2c5aa0', lw=1.2), Line2D([], [], color='k', lw=1.2)]
    l = ['tension (normal, top row)', 'compression (normal, top row)', 'shear (bottom row)']
    h += [Line2D([], [], color='0.4', ls=ls, lw=1.1) for ls in ('-', '--', ':', '-.')]
    l += ['front wall (pad\'s working side)', 'back wall', 'rounded end', 'top and bottom faces (flanges)']
    fig.legend(h, l, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.06), fontsize=7)
    fig.subplots_adjust(bottom=0.2, left=0.1)
    out = OUT / '06_bond_stresses.png'
    # Methods: 06_bond_stresses.png
    # 1. Same model and load as figure 2: the aluminium jaw with its glued TPU pad, stress pass, pressure gradient over the height that keeps the pad face straight.
    # 2. Glue-line stresses at every interface facet from the stress in the TPU element next to it: normal (tension positive: pulling the pad off the jaw) and shear magnitude.
    # 3. For each 1 mm along the pad: the largest tension, largest compression and largest shear per face of the jaw's finger (front wall, back wall, rounded end, top and bottom faces under the flanges).
    # 4. Grey band: where the container touches the pad (2D contact model).
    fig.savefig(out, dpi=300, bbox_inches='tight')
    print('fig 06', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)
