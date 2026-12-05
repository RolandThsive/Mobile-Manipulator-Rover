"""Fill a report template (README.tmpl.md, Python str.format fields) with the numbers of one pad grade.

Run with GRIP_GRADE (and FEA3D_CACHE for a grade other than 95A) set, in a fresh process:
    python report_render.py TEMPLATE OUT [numbers_95A.json]
Fields: c, o, h = report_numbers.numbers() of the can, oil bottle and Chartreuse; r = the same for TPU 95A (from the
JSON file, for comparison); P = per-part peaks by group (infos_side_jawpad.json); X = extra values (FreeCAD check, link
check) from extra_<grade>.json next to the template, when present; G = the grade; and a few derived values in D."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import report_numbers as RN
from fea_setup import FC, A0, C0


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


def where(n):
    """Plain words for the jaw's peak location."""
    x, y, z = n['petg_at']
    face = {18.5: 'bottom face', 27.5: 'top face'}.get(round(z, 1), 'z = %.1f mm' % z)
    rC, rA = math.hypot(x - C0[0], y - C0[1]), math.hypot(x - A0[0], y - A0[1])
    if abs(rC - 4.5) < 0.6:
        return 'edge of the bearing seat at C'
    if abs(rA - 5.5) < 0.6:
        return 'edge of the bearing seat at A'
    if math.hypot(x - 14.0, y + 92.9) < 1.6:
        return 'inner corner at the pad\'s palm end, ' + face
    return 'edge of the bond, ' + face


def rng(vals, fmt='%.2f', sep=' to '):
    lo, hi = min(vals), max(vals)
    return (fmt % lo) if fmt % lo == fmt % hi else (fmt % lo) + sep + (fmt % hi)


def main(tmpl, out, ref=None):
    N = RN.numbers()
    c, o, h = (wrap(N[k]) for k in RN.CASES)
    infos = json.load(open(FC / 'infos_side_jawpad.json'))
    P = wrap(RN.part_groups(infos))
    r = wrap(json.load(open(ref))) if ref else None
    rc, ro, rh = (r[k] for k in RN.CASES) if r else (None, None, None)
    xf = os.path.join(os.path.dirname(os.path.abspath(tmpl)), 'extra_%s.json' % RN.GRADE)
    X = wrap(json.load(open(xf))) if os.path.exists(xf) else Obj()
    cs = (c, o, h)
    D = Obj(where_c=where(c), where_o=where(o), where_h=where(h),
            sq3d_vs_2d=[100 * (n.sq_mid / n.sq_2d_strain - 1) for n in cs],
            way_to_stress=[(n.sq_mid - n.sq_2d_strain) / (n.sq_2d_stress - n.sq_2d_strain) for n in cs],
            link_rise=[100 * (n.link / n.first_run.link - 1) for n in cs],
            nonrigid_pct=[100 * n.nonrigid / n.sq_mid for n in cs],
            sf_peak=[45.0 / max(n.petg_vm, n.petg_s1) for n in cs],
            disp_vs_old=[100 * (n.disp / n.old_disp - 1) for n in cs],
            top_pct=[100 * n.a for n in cs])
    D.update(holds=['yes' if n.mu <= 0.5 else 'just no' for n in cs], statics_max=100 * max(n.statics_dev for n in cs),
             nonrigid_max=max(n.nonrigid for n in cs), nonrigid_pct_max=max(100 * n.nonrigid / n.sq_mid for n in cs),
             tilt_after_max=max(abs(n.tilt_after_mm) for n in cs), point_max=max(n.point_reaction for n in cs),
             inplane_vs_earlier_max=(100 * max(n.joint_inplane_vs_earlier for n in cs)) if all(n.joint_inplane_vs_earlier is not None for n in cs) else None)
    T2 = {}                                                   # the 2D section model, every grade
    for case in RN.CASES:
        T2[case] = Obj({g: Obj(json.load(open(FC / f'pad_{case}__strain__TPU{g}.json'))) for g in ('95A', '85A', '80A', '60A')})
        for g in T2[case]:
            T2[case][g]['stress'] = Obj(json.load(open(FC / f'pad_{case}__stress__TPU{g}.json')))
    D.update(T2=Obj(T2))
    if r:
        D.update(sq_vs_95=[n.sq_mid / m.sq_mid for n, m in zip(cs, (rc, ro, rh))],
                 len_vs_95=[n.contact_len / m.contact_len for n, m in zip(cs, (rc, ro, rh))],
                 p_vs_95=[n.peak_p / m.peak_p for n, m in zip(cs, (rc, ro, rh))])
    txt = open(tmpl).read().format(c=c, o=o, h=h, r=r, rc=rc, ro=ro, rh=rh, P=P, X=X, D=D, G=RN.GRADE, E=c.E, rng=rng)
    import re
    txt = '\n'.join(re.sub(r'(?<=[\s/(])-(?=\d)', '\u2212', ln) if ln.startswith('|') else ln for ln in txt.split('\n'))   # minus signs in tables
    open(out, 'w').write(txt)
    left = [ln for ln in txt.split('\n') if '{' in ln or '}' in ln]
    print('written %s: %d lines, %d characters%s' % (out, txt.count('\n') + 1, len(txt), ('; lines with braces left: %d' % len(left)) if left else ''))


if __name__ == '__main__':
    main(*sys.argv[1:])
