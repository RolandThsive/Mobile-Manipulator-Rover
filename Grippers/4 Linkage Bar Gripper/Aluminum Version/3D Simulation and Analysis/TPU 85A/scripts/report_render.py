"""Aluminium Version. Fill the report template (report/README_alu.tmpl.md, Python str.format fields) with the numbers of
one pad grade.

Run with GRIP_GRADE and FEA3D_CACHE set, in a fresh process:
    python report_render.py TEMPLATE OUT numbers_95A.json PETG_numbers_<grade>.json glue_areas.json
Fields: c, o, h = report_numbers.numbers() of the can, oil bottle and Chartreuse; qc, qo, qh = the PETG Version's numbers
for the same pad grade (its numbers_<grade>.json); P = per-part peaks by group (infos_side_jawpad.json); X = the grade's
text blocks (report/extra_alu_<grade>.json next to the template); M = model and drive numbers; D = derived values; G = the
grade; E = its TPU modulus. The TPU 95A numbers file feeds the rows that compare a softer grade with 95A (in X)."""
import os, sys, json, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
import report_numbers as RN
from fea_setup import FC, A0, C0, ALU, TR_MOTOR, F_T, KGCM
import fea_jawpad as JPm

YIELD = ALU['yield_']


class Obj(dict):
    """dict whose items read as attributes too, and whose missing keys show up as an error, not silently."""
    def __getattr__(self, k):
        return self[k]


def wrap(x):
    if isinstance(x, dict):
        return Obj({k: wrap(v) for k, v in x.items()})
    if isinstance(x, (list, tuple)):
        return [wrap(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


def where(n, tree):
    """Plain words for the jaw's peak location."""
    x, y, z = n['jaw_at']
    face = 'bottom face' if abs(z - 18.5) < 0.3 else 'top face' if abs(z - 27.5) < 0.3 else 'z = %.1f mm' % z
    rC, rA = math.hypot(x - C0[0], y - C0[1]), math.hypot(x - A0[0], y - A0[1])
    if abs(rC - 4.5) < 0.6:
        return 'edge of the bearing seat at C, ' + face
    if abs(rA - 5.5) < 0.6:
        return 'edge of the bearing seat at A, ' + face
    if math.hypot(x - 14.0, y + 92.9) < 1.6:
        return 'inner corner at the pad\'s palm end, ' + face
    if tree.query([x, y, z])[0] < 0.6:
        return 'edge of the glue line, where the pad ends on the finger, ' + face
    pos = -89.22 - y
    if face in ('bottom face', 'top face') and x < 13.5 and n['contact_from'] - 4 < pos < n['contact_to'] + 4:
        return 'the finger\'s %s edge right behind the contact, under the pad\'s flange' % face.split()[0]
    return 'x %.1f, y %.1f, z %.1f mm' % (x, y, z)


def rng(vals, fmt='%.2f', sep=' to '):
    lo, hi = min(vals), max(vals)
    return (fmt % lo) if fmt % lo == fmt % hi else (fmt % lo) + sep + (fmt % hi)


def thin(n):
    """Whole number with a space as thousands separator (141 068)."""
    return '{:,}'.format(int(n)).replace(',', ' ')


def main(tmpl, out, ref95, petg, glue):
    N = RN.numbers()
    c, o, h = (wrap(N[k]) for k in RN.CASES)
    infos = json.load(open(FC / 'infos_side_jawpad.json'))
    P = wrap(RN.part_groups(infos))
    q = json.load(open(petg)); qc, qo, qh = (q[k] for k in RN.CASES)
    xf = os.path.join(os.path.dirname(os.path.abspath(tmpl)), 'extra_alu_%s.json' % RN.GRADE)
    X = wrap(json.load(open(xf)))
    tree = cKDTree(RN.mesh()['edge_pts'])
    cs = (c, o, h)
    groups = ('jaws', 'links', 'arms', 'wheels', 'plates')
    D = Obj(where_c=where(c, tree), where_o=where(o, tree), where_h=where(h, tree),
            sf_links=[YIELD / P[k].links[0] for k in RN.CASES], sf_plates=[YIELD / P[k].plates[0] for k in RN.CASES],
            sf_jaw=[YIELD / n.jaw_vm for n in cs], sf_min=[min(YIELD / P[k][g][0] for g in groups) for k in RN.CASES],
            worm_max=max(P[k].worm[0] for k in RN.CASES), top_pct=[100 * n.a for n in cs],
            worm_txt=rng([P[k].worm[0] for k in RN.CASES], '%.0f'),
            holds=['yes' if n.mu <= 0.5 else ('just no' if n.mu <= 0.53 else 'no') for n in cs],
            statics_max=100 * max(n.statics_dev for n in cs), nonrigid_max=max(n.nonrigid for n in cs),
            nonrigid_pct_max=max(100 * n.nonrigid / n.sq_mid for n in cs), point_max=max(n.point_reaction for n in cs),
            point_txt=(lambda v: ('%.0f × 10' % (v / 10 ** math.floor(math.log10(v)))) + ''.join('⁰¹²³⁴⁵⁶⁷⁸⁹⁻'[10 if ch == '-' else int(ch)] for ch in str(int(math.floor(math.log10(v))))) if v > 0 else '0')(max(n.point_reaction for n in cs)),
            glue_area=Obj(json.load(open(glue))['area_mm2']))
    T2 = {}                                                   # the 2D section model, every grade
    for case in RN.CASES:
        T2[case] = Obj({g: Obj(json.load(open(FC / f'pad_{case}__strain__TPU{g}.json'))) for g in ('95A', '85A', '80A', '60A')})
    D.update(T2=Obj(T2))
    X_, T_, mat = JPm.load_mesh(); s2t = json.load(open(JPm.JP / f'res_pass2t__Can355_Side__TPU{RN.GRADE}.json'))
    ks = sorted({inf['exaggeration'] for inf in infos.values()}) if all('exaggeration' in inf for inf in infos.values()) else []
    wf2 = 4 * (1.5 ** 2 - 1.0 ** 2)                          # D-flat of the 3 mm motor shaft (0.5 mm flat): width squared
    M = Obj(dbore_kgcm=386.0 * 7.1 * wf2 / 8 / KGCM, gear_Nmm=TR_MOTOR, thrust_N=2 * F_T,
            tets=thin(len(T_)), tets_jaw=thin((mat == JPm.MAT_JAW).sum()), tets_pad=thin((mat == JPm.MAT_TPU).sum()),
            dofs=thin(s2t['ndof']), dofs_k=s2t['ndof'] / 1000.0,
            vm_scale=infos['Can355_Side']['vm_scale_max_MPa'], jaw_scale=float(os.environ.get('JAW_SCALE_FIG2', '10')),
            pad_scale=float(os.environ.get('PAD_SCALE_FIG2', '3')),
            k_text=(' or '.join('%g' % k for k in ks) if ks else os.environ.get('K_TEXT', '?')))
    txt = open(tmpl).read().format(c=c, o=o, h=h, qc=qc, qo=qo, qh=qh, P=P, X=X, D=D, M=M, G=RN.GRADE, E=c.E, rng=rng)
    txt = '\n'.join(re.sub(r'(?<=[\s/(])-(?=\d)', '−', ln) if ln.startswith('|') else ln for ln in txt.split('\n'))   # minus signs in tables
    open(out, 'w').write(txt)
    left = [ln for ln in txt.split('\n') if '{' in ln or '}' in ln]
    print('written %s: %d lines, %d characters%s' % (out, txt.count('\n') + 1, len(txt), ('; lines with braces left: %d' % len(left)) if left else ''))


if __name__ == '__main__':
    main(*sys.argv[1:6])
