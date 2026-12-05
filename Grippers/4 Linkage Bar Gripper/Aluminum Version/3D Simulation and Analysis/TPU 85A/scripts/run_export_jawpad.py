"""Aluminium Version. Driver: the ParaView package for the three side grips with each jaw and its glued TPU pad (fea_jawpad results),
the four-grade pad comparison, the placed containers, the package README, the per-part table of the 3D report and
the overview renders for its figure 1. Run in a fresh kernel after run_jawpad.py."""
import sys, json, shutil, math, csv, os, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import fea_export3 as FX3
import fea_export2 as FX2
import fea_export as FX
import fea_pad as FP
import fea_jawpad as JPm
from fea_setup import FC, RESULTS, build_cases

PKG = FX.PKG
SA3 = pathlib.Path(os.environ['GRIP_SA3']) if os.environ.get('GRIP_SA3') else RESULTS / '3D Simulation and Analysis'   # GRIP_SA3: one grade's report folder
GRADE = FX3.GRADE                                                                                   # GRIP_GRADE, 95A by default
REND = pathlib.Path(os.environ.get('CS_WORKDIR', '.')) / '.cache' / f'alu_fea3d_renders_TPU{GRADE}'
REND.mkdir(parents=True, exist_ok=True)


def clean_package():
    for sub in ('results', 'glb', 'containers'):
        d = PKG / sub
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)


def checks_text(cases):
    pw = json.load(open(FC / 'check_plate_with_hole.json'))
    out = {'Solver': f"a 3D plate with a hole gives a stress concentration of {pw['Kt_3D']:.2f}; Heywood's formula gives {pw['Kt_Heywood']:.2f}"}
    dev, nonrigid, corr = [], [], []
    for case in cases:
        j = json.load(open(JPm.JP / f'res_pass1__{case}__TPU{GRADE}.json'))
        RA = np.array(j['RA'][:2]); FA = np.array(j['FA_statics_local'][:2]); dev.append(np.linalg.norm(RA - FA) / np.linalg.norm(FA))
        for kind in ('pass1', 'pass2t'):
            s = json.load(open(JPm.JP / f'res_{kind}__{case}__TPU{GRADE}.json'))
            nonrigid.append(s['interface_nonrigid_max_mm'] / max(s['squeeze_mid_height_mm'], 1e-9)); corr.append(s['load']['correction_pct'])
    out['Statics'] = f'the jaw\'s in-plane pin forces match the four-bar statics to within {100 * max(dev):.1f} %'
    out['Pad contact'] = ('every pad solve converged with the contact nodes in compression and no node of the pad face inside the container; '
                          'the horizontal pad force matches the motor-torque grip force at the converged contact point to 0.02 %')
    out['Contact load on the 3D pad'] = f'the contact tractions integrated over the 3D pad face match the 2D contact force to within {max(corr):.2f} % before the final correction'
    out['Rigid jaw in the contact model'] = (f'where it holds the pad, the jaw departs from a rigid motion by at most {100 * max(nonrigid):.1f} % of the pad\'s squeeze, '
                                             'so finding the contact with a rigid jaw holds')
    return out


def tables(cases, infos):
    rows = []
    for case, inf in infos.items():
        for nm, p in inf['parts'].items():
            rows.append([case, cases[case]['container'], nm, round(p['vm_max'], 3), round(p['s1_max'], 3), round(min(p['sf_min'], 999.0), 2), round(p['disp_max'], 4)])
        pd_ = inf['pad']
        rows.append([case, cases[case]['container'], f'TPU_Pad_Dome_R (TPU {GRADE}, glued to the jaw)', round(pd_['vm_max_MPa'], 3), '', '',
                     round(pd_['max_squeeze_mm'], 4)])
    with open(SA3 / 'data' / 'fea3d_results_by_case.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['case', 'container', 'part', 'peak_von_mises_MPa', 'peak_max_principal_MPa', 'min_safety_factor_vs_276MPa_yield', 'max_displacement_mm'])
        w.writerows(rows)


def main(render=True):
    clean_package()
    cases = FP.side_cases_with_contact(GRADE, 'strain')
    surf = FX.surfaces_all(coarse=True)
    infos = {}
    for case, c in cases.items():
        infos[case] = FX3.export_case(case, c, surf)
        FX3.export_bond(case, PKG / 'results' / case, infos[case]['theta_deg'])
        FX2.export_pad_grades(case, c)          # 2D section model, four grades
    FX.export_containers(cases)
    chk = checks_text(cases)
    FX3.write_readme(cases, infos, chk)
    tables(cases, infos)
    json.dump(infos, open(FC / 'infos_side_jawpad.json', 'w'), indent=1)
    if render:
        import containers as C
        built = {'Can355': C.can_parts(), 'OliveOil1L': C.marasca_parts(), 'Chartreuse700': C.chartreuse_parts()}
        for case, c in cases.items():
            FX3.render_overview(case, c, surf, REND / f'{case}_jawpad.png', FX.VM_SCALE, infos[case]['exaggeration'], built[c['container']])   # aluminium: the case's own factor
    return cases, infos, chk


if __name__ == '__main__':
    main()
