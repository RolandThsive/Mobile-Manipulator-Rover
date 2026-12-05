"""Figures of Results_Aluminum.md (Aluminium Version summary page). Run in a fresh process after every grade's report:
    python results_figs.py OUT_DIR MAIN_GRADE
Reads the aluminium numbers (alu/numbers_<g>.json), the PETG Version's numbers (numbers_<g>.json) and the grade folders'
pictures. FEA3D_CACHE is the 95A folder, whose jawpad/ holds links to the other grades' glued-pad results."""
import os, sys, json, pathlib, shutil, math
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); MAIN = sys.argv[2]
os.environ['GRIP_GRADE'] = '95A'; os.environ['FEA3D_CACHE'] = '/home/claude/work/alu/fc95'
sys.path.insert(0, '/home/claude/work/alu/fea')
exec(open('/home/claude/work/alu/figs/_helpers.py').read())
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import cm, colors as mcolors
import fea_pad as FP, fea_jawpad as JPm, post_jawpad as PJ, fea_export2 as FX2
from fea_setup import build_cases, FC
SA = pathlib.Path('/home/claude/results/4 Linkage Bar Gripper/Aluminum Version/3D Simulation and Analysis')
G3 = ('95A', '85A', '60A')
NUM = {g: json.load(open(f'/home/claude/work/alu/numbers_{g}.json')) for g in G3}
PET = {g: json.load(open(f'/home/claude/work/numbers_{g}.json')) for g in G3}
ren = {'gear arms': 'arms', 'worm wheels': 'wheels', 'frame plates': 'plates'}
PPET = {g: {c: {ren.get(k, k): v for k, v in PET[g]['_parts'][c].items()} for c in PET[g]['_parts']} for g in G3}
PALU = {g: NUM[g]['_parts'] for g in G3}
CASES = ['Can355_Side', 'OliveOil1L_Side', 'Chartreuse700_Side']
TICK = {'Can355_Side': 'Can', 'OliveOil1L_Side': 'Oil\nbottle', 'Chartreuse700_Side': 'Chartreuse'}
SHORT = {'Can355_Side': 'Can', 'OliveOil1L_Side': 'Oil bottle', 'Chartreuse700_Side': 'Chartreuse'}
LONG = {'Can355_Side': 'Can 355 mL, 0.39 kg', 'OliveOil1L_Side': 'Oil bottle 1 L, 1.50 kg', 'Chartreuse700_Side': 'Chartreuse 70 cl, 1.35 kg'}
CLAB = {'Can355_Side': 'can 355 mL (0.39 kg)', 'OliveOil1L_Side': 'olive-oil bottle 1 L (1.50 kg)', 'Chartreuse700_Side': 'Chartreuse 70 cl (1.35 kg)'}
CCOL = {'Can355_Side': '#0072B2', 'OliveOil1L_Side': '#E69F00', 'Chartreuse700_Side': '#009E73'}
GCOL = {'60A': matplotlib.colormaps['viridis'](0.05), '85A': matplotlib.colormaps['viridis'](0.62), '95A': matplotlib.colormaps['viridis'](0.86)}
YIELD = 276.0
shutil.copy(SA / f'TPU {MAIN}' / 'pictures' / '01_fea3d_container_cases.png', OUT / '04_gripper_holding_three_containers.png')
shutil.copy(SA / f'TPU {MAIN}' / 'pictures' / '02_jaw_pad_bonded.png', OUT / '06_jaw_stress_three_loads.png')

# ---------------- figure 1: the key numbers, three grades
apply_figure_style(sizes=(10, 9, 8))
spec = [('sq_mid', 'pad squeeze, mid-height (mm)', None), ('contact_len', 'contact length (mm)', None),
        ('peak_p', 'peak contact pressure (MPa)', None), ('tpu_e3', 'largest pad strain (%)', (20.0, '20 %')),
        ('mu', 'friction coefficient needed', (0.5, 'μ 0.5')), ('bond_s', 'largest glue-line shear (MPa)', None)]
fig, axs = plt.subplots(2, 3, figsize=(7.2, 5.2), gridspec_kw=dict(hspace=0.62, wspace=0.45))
x = np.arange(3); w = 0.26
for ax, (key, lab, ref), L in zip(axs.ravel(), spec, 'abcdef'):
    for k, g in enumerate(G3):
        ax.bar(x + (k - 1) * w, [NUM[g][c][key] for c in CASES], w * 0.92, color=GCOL[g], label=f'TPU {g}')
    if ref:
        ax.axhline(ref[0], color='0.2', lw=0.9, ls=(0, (4, 2)))
        ax.annotate(ref[1], (1.0, ref[0]), xycoords=('axes fraction', 'data'), xytext=(3, 0), textcoords='offset points', fontsize=8, va='center', ha='left', color='0.2')
    ax.set_xticks(x); ax.set_xticklabels([TICK[c] for c in CASES], fontsize=8)
    ax.set_title(lab, fontsize=9, loc='left', x=0.02)
    panel_letter(ax, L, dx=-0.22, dy=1.04)
axs[1, 1].set_ylim(0, max(0.62, 1.15 * max(NUM[g][c]['mu'] for g in G3 for c in CASES)))
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc='lower center', ncol=3, bbox_to_anchor=(0.5, -0.01), fontsize=9)
fig.subplots_adjust(bottom=0.15, top=0.93, left=0.08, right=0.95)
# Methods: 01_grade_comparison.png
# 1. Aluminium gripper, same three side grips (can 0.394 kg, olive-oil bottle 1.495 kg, Chartreuse 1.350 kg), N20 at its 3.0 kg.cm stall torque, pads in TPU 95A (E 26 MPa), 85A (12 MPa) or 60A (3.61 MPa), glued to the jaws.
# 2. Contact, jaw angle and grip force found on the pad's section model (rigid container, exact contact); jaw and glued pad then solved in 3D with those tractions and the pressure gradient over the pad height.
# 3. a: pad squeeze at mid-height, 3D; b, c: contact length and peak pressure from the contact model; d: largest compressive strain in the pad, 3D (dashed: about where a linear model stops describing TPU); e: friction coefficient the pads need, weight plus squeeze-out (dashed: 0.5, assumed for TPU); f: largest shear stress the pad passes to the jaw across the glue line.
fig.savefig(OUT / '01_grade_comparison.png', dpi=200, bbox_inches='tight')
print('fig 1', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------- figure 2: squeezed pad sections at true scale, three grades (2D section model)
p2, t2 = FP.build_mesh(); T3 = t2[:, :3]
edges = np.sort(np.vstack([T3[:, [0, 1]], T3[:, [1, 2]], T3[:, [2, 0]]]), 1)
ue, cnt = np.unique(edges, axis=0, return_counts=True); bnd = ue[cnt == 1]
base = build_cases()
WIN = {'Can355_Side': (18.0, 46.0), 'OliveOil1L_Side': (-1.0, 27.0), 'Chartreuse700_Side': (18.0, 46.0)}
EMAX = float(np.ceil(max(json.load(open(FC / f'pad_{c}__strain__TPU60A.json'))['strain_compression_max_pct'] for c in CASES) / 5) * 5)
fig = plt.figure(figsize=(7.2, 5.3))
gs = fig.add_gridspec(4, 3, height_ratios=[1, 1, 1, 0.07], hspace=0.5, wspace=0.05)
from matplotlib.collections import LineCollection
for i, case in enumerate(CASES):
    x0, x1 = WIN[case]
    for j, g in enumerate(G3):
        ax = fig.add_subplot(gs[i, j])
        d = np.load(FC / f'pad_{case}__strain__TPU{g}.npz'); s = json.load(open(FC / f'pad_{case}__strain__TPU{g}.json'))
        U = d['U']; X = p2[:, 0] + U[:, 0]; Y = FP.Y_PALM - (p2[:, 1] + U[:, 1])
        ec = np.clip(-d['e3'] * 100.0, 0, None)
        ax.tripcolor(Y, X, T3, ec, shading='gouraud', cmap='magma_r', vmin=0, vmax=EMAX, rasterized=True)
        ax.add_collection(LineCollection([np.c_[FP.Y_PALM - p2[[a_, b_], 1], p2[[a_, b_], 0]] for a_, b_ in bnd], colors='0.55', linewidths=0.35, linestyles=(0, (2, 1.5))))
        R, t, phi = FP.jaw_rt(s['theta_deg']); ft = FP.first_touch(case, base[case])
        Gc = FX2.container_outline(base[case]['container']) + [0.0, ft['yc']]; Lc = (Gc - t) @ R
        m = (FP.Y_PALM - Lc[:, 1] > x0 - 1) & (FP.Y_PALM - Lc[:, 1] < x1 + 1) & (Lc[:, 0] > -6)
        ax.plot(np.where(m, FP.Y_PALM - Lc[:, 1], np.nan), np.where(m, Lc[:, 0], np.nan), color='#2c5aa0', lw=1.0)
        ax.set_xlim(x0, x1); ax.set_ylim(-3.6, 11.5); ax.set_aspect('equal')
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_xlabel(f'squeeze {s["max_squeeze_mm"]:.2f} mm, strain {s["strain_compression_max_pct"]:.0f} %', fontsize=8, labelpad=1)
        if i == 0:
            ax.set_title(f'TPU {g}', fontsize=10)
        if j == 0:
            ax.text(-0.03, 0.5, SHORT[case], transform=ax.transAxes, rotation=90, ha='right', va='center', fontsize=9)
cax = fig.add_subplot(gs[3, :])
cb = fig.colorbar(cm.ScalarMappable(norm=mcolors.Normalize(0, EMAX), cmap='magma_r'), cax=cax, orientation='horizontal')
cb.set_label('compressive strain in the pad (%); blue: the container; grey dashes: the pad before it is squeezed')
# Methods: 02_pad_sections_three_grades.png
# 1. The pad's 2D mid-section model: quadratic plane-strain triangles, the pad held where it is glued to the jaw, the container rigid, contact solved exactly with the jaw angle as unknown until the pad pushes back with the motor's grip force (N20 at 3.0 kg.cm, aluminium worm).
# 2. Drawn at true scale in the jaw's frame: the squeezed pad (displacements not magnified), coloured by its largest compressive strain on one scale for every panel; the container's outline at the jaws' final angle.
# 3. Under each panel: largest squeeze and largest compressive strain of that section.
fig.savefig(OUT / '02_pad_sections_three_grades.png', dpi=220, bbox_inches='tight')
print('fig 2', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------- figure 3: 3D squeeze along the pad, three grades
WIN3 = {'Can355_Side': (18, 46), 'OliveOil1L_Side': (0, 16), 'Chartreuse700_Side': (18, 46)}
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.8), sharey=True, gridspec_kw=dict(wspace=0.12))
ymax = 0.0
for j, case in enumerate(CASES):
    x0, x1 = WIN3[case]
    for g in G3:
        p3, s3 = PJ.face_profile_3d(case, g, 'pass2t', z=23.0); m = (p3 >= x0) & (p3 <= x1)
        axs[j].plot(p3[m], s3[m], color=GCOL[g], lw=1.5, label=f'TPU {g}'); ymax = max(ymax, np.nanmax(s3[m]))
    axs[j].axhline(0, color='0.6', lw=0.5); axs[j].set_xlim(x0, x1)
    axs[j].set_title(LONG[case], fontsize=9, loc='left', x=0.04)
    panel_letter(axs[j], 'abc'[j], dx=-0.08, dy=1.04)
axs[0].set_ylabel('squeeze at mid-height (mm)'); axs[0].set_ylim(-0.1, 1.08 * ymax)
fig.supxlabel('distance from the palm end of the pad (mm)', fontsize=9, y=0.02)
axs[2].legend(loc='upper right', fontsize=8)
fig.subplots_adjust(bottom=0.2, top=0.86, left=0.08, right=0.99)
# Methods: 03_pad_squeeze_3d_three_grades.png
# 1. Aluminium jaw and pad meshed together and glued, quadratic tetrahedra, one model per pad grade under its own contact tractions.
# 2. Stress pass with the pressure gradient over the pad height that keeps the pad face straight against the upright container.
# 3. Squeeze: the pad face's displacement toward the jaw relative to the glued interface, after its rigid motion is taken out, at mid-height (z = 23 mm).
fig.savefig(OUT / '03_pad_squeeze_3d_three_grades.png', dpi=200, bbox_inches='tight')
print('fig 3', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------- figure 5: aluminium peak stress and deflection by load
GROUPS = [('jaws', 'jaws'), ('links', 'links'), ('arms', 'gear\narms'), ('wheels', 'worm\nwheels'), ('plates', 'frame\nplates')]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw=dict(width_ratios=[1.25, 1], wspace=0.3))
x = np.arange(len(GROUPS)); w = 0.26
for k, c in enumerate(CASES):
    for ax, idx in ((axs[0], 0), (axs[1], 2)):
        ref = np.array([PALU[MAIN][c][gk][idx] for gk, _ in GROUPS])
        lo = np.array([min(PALU[g][c][gk][idx] for g in G3) for gk, _ in GROUPS]); hi = np.array([max(PALU[g][c][gk][idx] for g in G3) for gk, _ in GROUPS])
        ax.bar(x + (k - 1) * w, ref, w * 0.92, color=CCOL[c], label=CLAB[c])
        ax.errorbar(x + (k - 1) * w, ref, yerr=[ref - lo, hi - ref], fmt='none', ecolor='0.15', elinewidth=0.8, capsize=1.5)
vtop = max(PALU[g][c][gk][0] for g in G3 for c in CASES for gk, _ in GROUPS)
axs[0].set_ylim(0, 1.25 * vtop); axs[0].set_ylabel('peak von Mises stress (MPa)')
axs[0].annotate('6061-T6 yields at 276 MPa, %.0f times the highest bar' % (YIELD / vtop), (0.02, 0.97), xycoords='axes fraction', fontsize=8, color='0.2', va='top')
axs[1].set_ylabel('largest displacement (mm)')
for ax, L in zip(axs, 'ab'):
    ax.set_xticks(x); ax.set_xticklabels([lab for _, lab in GROUPS], fontsize=8)
    panel_letter(ax, L, dx=-0.17, dy=1.03)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc='lower center', ncol=3, bbox_to_anchor=(0.5, -0.02), fontsize=8)
fig.subplots_adjust(bottom=0.27, top=0.95, left=0.08, right=0.99)
# Methods: 05_aluminium_stress_and_deflection_by_load.png
# 1. Every aluminium part solved in 3D (quadratic tetrahedra, scikit-fem) for each side grip, the joint forces passed from part to part: jaw with its glued pad, links, gear arms, worm wheels, frame plates.
# 2. Bars: the main pad grade of the summary page; whiskers: the lowest and highest value over the three pad grades (95A, 85A, 60A).
# 3. a: highest von Mises stress over every part of the group (frame plates: at their M3 screws; jaw: at sharp corners); b: largest displacement (jaw: relative to its pin pockets).
# 4. The worm is left out: its sharp neck corner is a stress singularity.
fig.savefig(OUT / '05_aluminium_stress_and_deflection_by_load.png', dpi=200, bbox_inches='tight')
print('fig 5', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------- N20 numbers (robu.in listing for the 12 V 60 RPM N20; no-load current from other listings of the same motor)
T0, TS, I0, IS, NNL = 3.0, 3.0, 0.06, 0.75, 60.0          # the aluminium solutions are at the stall torque
cur = lambda T: I0 + (IS - I0) * np.asarray(T) / TS
rpm = lambda T: NNL * (1 - np.asarray(T) / TS)
MU = 0.5; g0 = 9.80665
MASS = {'Can355_Side': 0.394, 'OliveOil1L_Side': 1.495, 'Chartreuse700_Side': 1.350}


def hold(g, c):
    d = NUM[g][c]; cap = math.sqrt((MU * d['N_normal']) ** 2 - d['f_inplane'] ** 2)       # weight friction per pad the pads hold at 3.0 kg.cm
    return T0 / cap * (g0 / 2.0), cap          # kg.cm of motor torque per kg of payload; capacity per pad (N) at 3.0 kg.cm


# ---------------- figure 7: motor torque needed against payload
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.9), sharey=True, gridspec_kw=dict(wspace=0.1))
m = np.linspace(0, 2.6, 60)
for j, c in enumerate(CASES):
    ax = axs[j]
    for g in G3:
        slope, cap = hold(g, c)
        ax.plot(m, slope * m, color=GCOL[g], lw=1.5, label=f'TPU {g}')
        ax.plot([MASS[c]], [slope * MASS[c]], 'o', ms=4.5, color=GCOL[g], mec='k', mew=0.5)
    ax.axhline(TS, color='0.2', lw=0.9, ls=(0, (4, 2))); ax.axhline(2.2, color='#922b21', lw=0.8, ls=(0, (1, 1.5))); ax.axhline(0.97, color='0.55', lw=0.8, ls=':')
    ax.axvline(MASS[c], color='0.8', lw=0.6, zorder=0)
    ax.set_xlim(0, 2.6); ax.set_ylim(0, 3.6)
    ax.set_title({'Can355_Side': 'can shape (Ø66)', 'OliveOil1L_Side': 'square-bottle shape', 'Chartreuse700_Side': 'Chartreuse shape (Ø82)'}[c], fontsize=9, loc='left', x=0.03)
    panel_letter(ax, 'abc'[j], dx=-0.1, dy=1.04)
axs[0].set_ylabel('motor torque to hold (kg·cm)')
axs[0].annotate('stall 3.0 kg·cm', (0.03, TS), xycoords=('axes fraction', 'data'), xytext=(0, 3), textcoords='offset points', fontsize=8, color='0.2')
axs[1].annotate('PETG limit 2.2', (0.02, 2.2), xycoords=('axes fraction', 'data'), xytext=(0, -3), textcoords='offset points', fontsize=8, color='#922b21', ha='left', va='top')   # under the line, left of the curves
axs[0].annotate('rated 0.97 kg·cm', (0.97, 0.97), xycoords=('axes fraction', 'data'), xytext=(0, 3), textcoords='offset points', fontsize=8, color='0.45', ha='right')
fig.supxlabel('payload mass (kg); dots: the real container', fontsize=9, y=0.02)
axs[2].legend(loc='lower right', fontsize=8)
fig.subplots_adjust(bottom=0.2, top=0.88, left=0.08, right=0.99)
# Methods: 07_motor_torque_needed_vs_payload.png
# 1. From each side-grip solution at the N20's 3.0 kg.cm stall torque: pad normal force N and the in-plane friction f that stops the container being squeezed out toward the jaw tips; both scale with motor torque at the same contact geometry, the weight does not.
# 2. Holding needs sqrt(f^2 + (m g / 2)^2) <= 0.5 N on each pad (TPU friction coefficient 0.5, assumed), which gives the motor torque needed for a payload m of the same shape and size: a straight line through zero.
# 3. Dots: the real container's mass. Dashed: the stall torque 3.0 kg.cm; dotted red: the PETG Version's 2.2 kg.cm current limit, for comparison; dotted grey: the rated torque 0.97 kg.cm (robu.in listing).
# 4. Scaling ignores the small change of contact point and jaw angle with grip; a first estimate.
fig.savefig(OUT / '07_motor_torque_needed_vs_payload.png', dpi=200, bbox_inches='tight')
print('fig 7', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------- figure 8: the N20 curve and where the loads put it
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.4), sharex=True, gridspec_kw=dict(hspace=0.12))
T = np.linspace(0, TS, 100)
axs[0].plot(T, rpm(T), color='k', lw=1.4); axs[1].plot(T, cur(T), color='k', lw=1.4)
for ax in axs:
    ax.axvline(0.97, color='0.55', lw=0.8, ls=':')
for c in CASES:
    Th = [hold(g, c)[0] * MASS[c] for g in G3]
    lo, hi = min(Th), max(Th)
    for ax, f in ((axs[0], rpm), (axs[1], cur)):
        ax.plot([lo, min(hi, TS)], [f(lo), f(min(hi, TS))], color=CCOL[c], lw=4, solid_capstyle='round', alpha=0.9, label=CLAB[c] if ax is axs[0] else None)
axs[0].plot([0], [NNL], 'o', color='k', ms=4); axs[1].plot([0], [I0], 'o', color='k', ms=4)
axs[0].plot([TS], [0], 'o', color='k', ms=4); axs[1].plot([TS], [IS], 'o', color='k', ms=4)
axs[0].annotate('jaws moving freely: about 60 RPM', (0.0, NNL), xytext=(10, 3), textcoords='offset points', fontsize=8, va='bottom')          # above the line
axs[0].annotate('stalls on the object:\n3.0 kg·cm, 0 RPM', (TS, 0), xytext=(-2, 66), textcoords='offset points', fontsize=8, ha='right', va='bottom',
                arrowprops=dict(arrowstyle='-', color='0.4', lw=0.6, shrinkA=0, shrinkB=3))                                                     # above the line, pointing at the stall point
axs[1].annotate('0.75 A at stall', (TS, IS), xytext=(-8, 5), textcoords='offset points', fontsize=8, ha='right', va='bottom')               # above the line
axs[0].set_ylabel('output speed (RPM)'); axs[1].set_ylabel('current at 12 V (A)')
axs[1].set_xlabel('torque at the N20 output shaft (kg·cm)')
axs[0].set_ylim(0, 70); axs[1].set_ylim(0, 0.88); axs[1].set_xlim(0, TS * 1.02)
panel_letter(axs[0], 'a', dx=-0.09, dy=1.0); panel_letter(axs[1], 'b', dx=-0.09, dy=1.0)
axs[0].legend(loc='lower left', bbox_to_anchor=(0.0, 0.0), fontsize=8, title='torque needed to hold, over the three grades', title_fontsize=8)   # under the line
fig.subplots_adjust(bottom=0.12, top=0.97, left=0.1, right=0.99)
# Methods: 08_n20_motor_curve_operating_points.png
# 1. N20 12 V 60 RPM gear motor from the robu.in listing: 60 RPM, stall torque 3.0 kg.cm, stall current 0.75 A; no-load current 0.06 A from other listings of the same motor. Speed and current taken as straight lines between no load and stall, as for a brushed DC motor.
# 2. Coloured bars: the torque each container needs to be held with pad friction 0.5, from figure 7, spanning the three pad grades.
# 3. Dotted: rated torque 0.97 kg.cm. In the aluminium build the motor runs on until it stalls at 3.0 kg.cm.
fig.savefig(OUT / '08_n20_motor_curve_operating_points.png', dpi=200, bbox_inches='tight')
print('fig 8', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)

# ---------------- figure 9: PETG and aluminium compared, same pad grade
STR = {'jaws': (45.0, 'vm'), 'links': (45.0, 's1')}
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.9), gridspec_kw=dict(wspace=0.42, width_ratios=[1, 1, 1.5]))
x = np.arange(3); w = 0.36
pc, ac = '#9e9e9e', '#3b6fb6'
axs[0].bar(x - w / 2, [PET[MAIN][c]['grip'] for c in CASES], w * 0.92, color=pc, label='PETG Version, 2.2 kg·cm')
axs[0].bar(x + w / 2, [NUM[MAIN][c]['grip'] for c in CASES], w * 0.92, color=ac, label='Aluminium Version, 3.0 kg·cm')
axs[0].set_ylabel('grip per jaw (N)')
axs[1].bar(x - w / 2, [PET[MAIN][c]['mu'] for c in CASES], w * 0.92, color=pc)
axs[1].bar(x + w / 2, [NUM[MAIN][c]['mu'] for c in CASES], w * 0.92, color=ac)
axs[1].axhline(0.5, color='0.2', lw=0.9, ls=(0, (4, 2))); axs[1].set_ylabel('friction coefficient needed')
for ax in axs[:2]:
    ax.set_xticks(x); ax.set_xticklabels([TICK[c] for c in CASES], fontsize=8)
# utilisation: peak stress / strength, worst case over the three loads (PETG: max principal / 45 MPa; aluminium: von Mises / 276 MPa)
GR5 = [('jaws', 'jaws'), ('links', 'links'), ('arms', 'gear\narms'), ('wheels', 'worm\nwheels'), ('plates', 'frame\nplates')]
xx = np.arange(len(GR5))
up = [max(PPET[MAIN][c][gk][1] for c in CASES) / 45.0 for gk, _ in GR5]
ua = [max(PALU[MAIN][c][gk][0] for c in CASES) / YIELD for gk, _ in GR5]
axs[2].bar(xx - w / 2, np.array(up) * 100, w * 0.92, color=pc); axs[2].bar(xx + w / 2, np.array(ua) * 100, w * 0.92, color=ac)
axs[2].set_ylabel('peak stress / strength (%)'); axs[2].set_xticks(xx); axs[2].set_xticklabels([lab for _, lab in GR5], fontsize=8)
for ax, L in zip(axs, 'abc'):
    panel_letter(ax, L, dx=-0.3 if L != 'c' else -0.2, dy=1.03)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc='lower center', ncol=2, bbox_to_anchor=(0.5, -0.03), fontsize=8)
fig.subplots_adjust(bottom=0.27, top=0.93, left=0.08, right=0.99)
# Methods: 09_petg_vs_aluminium.png
# 1. The same three side grips and the same pad grade in both builds: the PETG Version with its N20 current-limited to 2.2 kg.cm (printed worm), the Aluminium Version with the N20 at its 3.0 kg.cm stall torque.
# 2. a: grip per jaw; b: friction coefficient the pads need (dashed: 0.5, assumed for TPU).
# 3. c: the highest stress over the three loads divided by the strength: PETG max principal stress over its 45 MPa tensile strength (100 % infill), aluminium von Mises stress over the 276 MPa yield strength of 6061-T6.
fig.savefig(OUT / '09_petg_vs_aluminium.png', dpi=200, bbox_inches='tight')
print('fig 9', render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)
for c in CASES:
    print(c, ['%s %.2f kg.cm' % (g, hold(g, c)[0] * MASS[c]) for g in G3], 'capacity at 3.0:', ['%s %.2f kg' % (g, 2 * hold(g, c)[1] / g0) for g in G3])
