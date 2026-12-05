"""Figure 01 of one aluminium grade report: the three side grips, composed from the offscreen renders of run_export_jawpad.
python fig01_compose.py GRADE PICTURES_DIR RENDER_DIR"""
import os, sys, json, pathlib
G = sys.argv[1]; OUT = pathlib.Path(sys.argv[2]) / '01_fea3d_container_cases.png'; REND = pathlib.Path(sys.argv[3])
os.environ['GRIP_GRADE'] = G; os.environ['FEA3D_CACHE'] = '/home/claude/work/alu/fc' + G[:2]
sys.path.insert(0, '/home/claude/work/alu/fea')
exec(open('/home/claude/work/alu/figs/_helpers.py').read())
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import cm, colors as mcolors
from PIL import Image
import fea_export as FX
from fea_setup import FC
assert str(FC).endswith('fc' + G[:2])
INFOS = json.load(open(FC / 'infos_side_jawpad.json'))
order = [('Can355_Side', 'a', 'Can 355 mL'), ('OliveOil1L_Side', 'b', 'Olive oil 1 L'), ('Chartreuse700_Side', 'c', 'Chartreuse 70 cl')]
IMS = {case: np.asarray(Image.open(REND / f'{case}_jawpad.png').convert('RGB')) for case, _, _ in order}
boxes = [np.where((im < 248).any(axis=2)) for im in IMS.values()]
y0 = max(min(b[0].min() for b in boxes) - 8, 0); y1 = max(b[0].max() for b in boxes) + 8
x0 = max(min(b[1].min() for b in boxes) - 8, 0); x1 = max(b[1].max() for b in boxes) + 8
apply_figure_style(sizes=(9, 8, 7))
asp = (y1 - y0) / (x1 - x0)
fig = plt.figure(figsize=(7.2, 7.2 / 3 * asp + 1.1))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.045], hspace=0.04, wspace=0.04)
ks = sorted({INFOS[k]['exaggeration'] for k, _, _ in order}); vmax = INFOS[order[0][0]]['vm_scale_max_MPa']
for k, (case, L, short) in enumerate(order):
    ax = fig.add_subplot(gs[0, k])
    ax.imshow(IMS[case][y0:y1, x0:x1]); ax.set_axis_off()
    inf = INFOS[case]
    fingers = {k_: v_ for k_, v_ in inf['parts'].items() if k_.startswith(('Jaw', 'Link', 'GearArm'))}
    nm, pv = max(fingers.items(), key=lambda kv: kv[1]['vm_max'])
    part = FX.PRETTY[nm].split(',')[0].split(' (')[0]
    ax.set_title(r'$\mathbf{%s}$   %s' % (L, short) + '\n%ss %.1f MPa von Mises\nfriction needed %.2f%s' % (part, pv['vm_max'], inf['mu_required'],
                 ' (slips)' if inf['slips_at_mu_0p5'] else ''), fontsize=7.5, pad=2)
cax = fig.add_subplot(gs[1, 0:3])
cb = fig.colorbar(cm.ScalarMappable(norm=mcolors.Normalize(0, vmax), cmap=FX.CMAP), cax=cax, orientation='horizontal', extend='max')
cb.set_label('von Mises stress, aluminium 6061-T6 (MPa); shapes drawn %s times larger than the deformation\nTPU %s pads in their CAD colour, glued to the jaws' % (
    ' or '.join('%g' % k for k in ks), G))
# Methods: 01_fea3d_container_cases.png
# 1. Three side grips: US 12 oz can, 1 L Marasca olive-oil bottle and Chartreuse 70 cl, held at their centre of gravity, weight along -z.
# 2. Contact found with the TPU pads squeezed against each rigid container; grip force from the 60 RPM N20 at its 3.0 kg.cm stall torque through the worm drive (efficiency 0.336) and the four-bar statics at the contact point.
# 3. Each jaw and its glued pad solved as one two-material part (stress pass, pressure gradient over the pad height); the other aluminium parts solved one by one at the same grip with the joint forces passed on; left jaw, pad and links mirrored.
# 4. Colour: von Mises stress on one scale for the three panels; aluminium shapes drawn k times larger than the computed deformation, pads moving with their jaws; containers drawn faint; front plate and its hardware hidden.
# 5. Titles: the highest von Mises stress in the jaws, links and gear arms, and the friction coefficient the pads need.
fig.savefig(OUT, dpi=300, bbox_inches='tight')
print(render_check(fig, bbox_inches='tight', final_width_in=7.2, min_pt=7)); plt.close(fig)
