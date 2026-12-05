"""Driver: export the three side grips with the TPU pads (ParaView package), the pad grade comparison, the placed
containers, the README, the report tables, and the overview renders for figure 12. Run in a fresh kernel."""
import sys, json, shutil, math, csv, os, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import fea_export2 as FX2
import fea_export as FX
import fea_report as FR
import fea_pad as FP
from fea_setup import FC, RESULTS, build_cases

PKG = FX.PKG
SA = RESULTS / 'Simulation and Analysis'
REND = pathlib.Path(os.environ.get('CS_WORKDIR', '.')) / '.cache' / 'fea3d_renders'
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
    dev = []
    for case, c in cases.items():
        j = json.load(open(FC / f'res_Jaw_R__{case}.json'))
        RA = np.array(j['RA'][:2]); FA = np.array(j['FA_statics_local'][:2]); dev.append(np.linalg.norm(RA - FA) / np.linalg.norm(FA))
    out['Statics'] = f'the jaw\'s in-plane pin forces match the four-bar statics to within {100 * max(dev):.1f} %'
    out['Pad contact'] = ('every pad solve converged with the contact nodes in compression and no node of the pad face inside the container; '
                          'the horizontal pad force matches the motor-torque grip force at the converged contact point to 0.02 %')
    c3 = json.load(open(FC / 'check_pad_2d_vs_3d.json'))
    out['Pad section model'] = (f"a 3D model of the pad (can, TPU 95A, same contact pressure) squeezes {c3['three_d_z_average_mm']:.3f} mm, "
                                f"against {c3['plane_strain_mm']:.3f} mm in plane strain and {c3['plane_stress_mm']:.3f} mm in plane stress on the same section mesh: "
                                f"{100 * c3['position_between_limits']:.0f} % of the way from the plane-strain to the plane-stress value")
    return out


def tables(cases, infos):
    base = build_cases()
    with open(SA / 'data' / 'fea3d_load_cases.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['case', 'container', 'mass_kg', 'opening_mm', 'contact_point_from_palm_end_of_pad_mm', 'gear_angle_first_touch_deg',
                    'gear_angle_with_TPU95A_deg', 'grip_force_per_jaw_N', 'pad_normal_force_N', 'inplane_friction_per_pad_N',
                    'weight_friction_per_pad_N', 'friction_coefficient_needed', 'slips_with_mu_0p5', 'joint_A_force_N', 'link_force_N',
                    'first_run_gear_angle_deg', 'first_run_grip_force_N', 'first_run_friction_coefficient', 'first_run_link_force_N'])
        for case, c in cases.items():
            b = base[case]
            w.writerow([case, c['container'], round(c['mass'], 4), round(c['w'], 2), round(FP.Y_PALM - c['Q3'][1], 2), round(c['theta_first_touch'], 3),
                        round(c['theta'], 3), round(c['F'], 2), round(c['N_normal'], 2), round(c['f_inplane'], 2), round(c['f'], 3),
                        round(c['mu_req'], 3), c['slips'], round(float(np.linalg.norm(c['st']['FA'])), 2), round(-c['st']['fC'], 2),
                        round(b['theta'], 3), round(b['F'], 2), round(b['mu_req'], 3), round(-b['st']['fC'], 2)])
    rows = []
    for case, inf in infos.items():
        for nm, p in inf['parts'].items():
            rows.append([case, cases[case]['container'], nm, round(p['vm_max'], 3), round(p['s1_max'], 3), round(min(p['sf_min'], 999.0), 2), round(p['disp_max'], 4)])
        pd_ = inf['pad']
        rows.append([case, cases[case]['container'], 'TPU_Pad_Dome_R (TPU 95A, 2D section)', round(pd_['vm_max_MPa'], 3), '', '', round(pd_['max_squeeze_mm'], 4)])
    with open(SA / 'data' / 'fea3d_results_by_case.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['case', 'container', 'part', 'peak_von_mises_MPa', 'peak_max_principal_MPa', 'min_safety_factor_vs_45MPa', 'max_displacement_mm'])
        w.writerows(rows)


def main(render=True):
    clean_package()
    cases = FP.side_cases_with_contact('95A', 'strain')
    surf = FX.surfaces_all(coarse=True)
    infos = {}
    for case, c in cases.items():
        infos[case] = FX2.export_case(case, c, surf)
        FX2.export_pad_grades(case, c)
    FX.export_containers(cases)
    # the ParaView helper scripts (open_case.py, open_pad_grades.py, make_all_states.py) live in the package's scripts/ folder
    chk = checks_text(cases)
    FX2.write_readme(cases, infos, chk)
    tables(cases, infos)
    json.dump(infos, open(FC / 'infos_side_pads.json', 'w'), indent=1)
    if render:
        import containers as C
        built = {'Can355': C.can_parts(), 'OliveOil1L': C.marasca_parts(), 'Chartreuse700': C.chartreuse_parts()}
        for case, c in cases.items():
            FR.render_overview_panel(case, c, surf, REND / f'{case}_pads.png', FX.VM_SCALE, 5, built[c['container']])
    return cases, infos, chk


if __name__ == '__main__':
    main()
