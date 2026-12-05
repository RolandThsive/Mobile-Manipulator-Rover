# 3D FEA scripts, Aluminium Version

These are the exact scripts behind this report ([`../README.md`](../README.md)) and the matching ParaView package (`Aluminum_Gripper_3D_FEA_ParaView`, same pad grade). They are the PETG Version's scripts with the aluminium build's settings: the part cache of the aluminium assembly, 6061-T6 for every designed part (E = 68 900 MPa, ν = 0.33, safety factor against the 276 MPa yield), the N20 at its 3.0 kg·cm stall torque, the 13 mm wrap-around pad glued to the jaw, and the flat frame plates meshed whole. The same scripts serve all three pad grades, TPU 95A, 85A and 60A; this copy is identical to the ones in the other grades' folders. They are here so the method can be read and checked.

They need our CAD workspace to run as they stand:

- The parts of `Assembly_GripperV5d6_N20_AluminumSheet.step`, cached as one BREP file per part with an `index.json` (the PETG Version's cache with the frame plates, motor cover, frame spacer and pads taken from the aluminium assembly; the ParaView scenes leave out the PETG Version's M3 nuts, which the aluminium build does not have).
- The motion library that poses the parts at any gear angle.

**Pad grade.** TPU 95A is the default. For another grade, set these environment variables before Python starts (the per-part results of each grade have the same file names, so each grade needs its own cache folder):

| Variable | What it sets |
|---|---|
| `GRIP_GRADE` | the pad grade of the grip, `85A` or `60A` |
| `FEA3D_CACHE` | the result cache folder of that grade (`fea_setup.FC`) |
| `GRIP_PKG` | the ParaView package folder the export writes |
| `GRIP_SA3` | the report folder whose `data/` the tables go to |

| File | What it does |
|---|---|
| `containers.py` | CadQuery models of the can, the Marasca olive-oil bottle and the Chartreuse bottle, with their closures |
| `fea3d.py` | TetGen meshing, quadratic tetrahedra in scikit-fem, exact directional supports, traction loads and AMG-preconditioned CG (pyamg) |
| `fea_setup.py` | Materials (6061-T6), motor and worm-drive numbers (N20 at 3.0 kg·cm), the container load cases, meshing settings and face selections |
| `fea_pad.py` | The TPU pad squeeze: 2D mid-section mesh of the 13 mm pad (triangle), quadratic plane-strain/plane-stress and anti-plane solves, exact contact with a rigid container and the jaw angle as unknown, four TPU grades; also the side-grip load cases with the pad contact |
| `fea_solve.py` | The per-part solves, in load-path order: links, gear arms, worm wheels, worm, frame plates (and the earlier jaw model, loaded on its pad seat, which gives their joint forces) |
| `run_parts.py` | Driver: `fea_solve` for one grade's grip (`python run_parts.py 85A`, with `FEA3D_CACHE` set; `STEPS=wheels,worm,plates` runs only those steps) |
| `fea_jawpad.py` | The jaw with its glued TPU pad: one conforming mesh with two materials, the 2D contact tractions mapped onto the 3D pad face, the first pass (pins held), the stress pass and the pressure ramp over the pad height; stresses at the element corners per material, the pad's squeeze and the tractions across the glue line |
| `jawpad_alu.geo` | gmsh script of the jaw-and-pad mesh: Boolean fragments of the jaw and pad BREP files, so the two share their nodes at the glue line; finer elements in the pad, on the pad face and at the pin seats |
| `run_grade.py` | Driver: every pass of the jaw with its glued pad for one grade (`python run_grade.py 85A`): first pass, stress pass with even pressure, pressure ramp, and the stress pass with the gradient that keeps the pad face straight, the report's results |
| `run_jawpad.py`, `run_ramp.py`, `run_tiltfree.py` | The same steps as `run_grade.py`, as they were first run for the PETG Version's TPU 95A |
| `post_jawpad.py` | The glued model's tables in `../data/`, squeeze profiles and sections, glue-line profiles per face of the finger, the face tilt, and `ramp_analysis` (the gradient and the joint forces combined for it) |
| `report_numbers.py` | The numbers quoted in the report, read from the result files (`python report_numbers.py numbers_85A.json` writes them for one grade) |
| `report_render.py`, `report/` | The README of each grade folder: the template `report/README_alu.tmpl.md` filled with those numbers, the PETG Version's numbers for the same grade and the grade's text blocks (`report/extra_alu_<grade>.json`, written by `report/extra_alu.py` from the same numbers) |
| `fea_export.py` | VTU/VTM files for ParaView, stress-coloured GLBs, colour keys and the placed containers |
| `fea_export2.py` | The side-grip scenes with the TPU pads of the 2D section model, and the four-grade pad comparison |
| `fea_export3.py` | The glued jaws and pads in the ParaView package (pads as tetrahedra, the glue line's tractions), the renders of figure 1 and the package README |
| `run_export_jawpad.py` | Driver: the package export, `../data/fea3d_results_by_case.csv` and the renders of figure 1 |
| `run_export_side_pads.py` | The earlier export driver (pads from the 2D section model), kept for reference |
| `export_model.py` | The ParaView package's `model/` folder: every part of the aluminium assembly in the closed pose |
| `build_alu_cache.py` | How the aluminium part cache was built: the PETG Version's cache with the changed parts taken from the aluminium assembly STEP |
| `report/extra_alu.py`, `report/results_alu.py`, `report/extra_index_alu.py`, `report/render_index_alu.py` | The grade report's text blocks, `Results_Aluminum.md` and the index README, all written from the numbers files |
| `figures/` | The scripts that draw the report's figures: `grade_figs.py` (figures 2, 3, 4, 6), `fig01_compose.py` (figure 1 from the export's renders), `fig05_glue.py` (figure 5) and `results_figs.py` (the figures of `Results_Aluminum.md`) |
| `make_grade_outputs.sh` | Driver: the export, tables, numbers, figures and this scripts folder for one grade, after its solves |
| `fea_checks.py` | 3D plate with a hole (stress concentration Kt) and the PETG Version's 3D-versus-2D comparison |
| `fea_report.py` | Result tables and overview renders of the PETG Version's first 3D run (kept for `render_overview_panel`) |
| `gripper_linkage.py` | Four-bar kinematics and statics, shared with the 2D analysis |
| `vtkrender.py` | Offscreen VTK rendering helpers |
| `freecad/make_load_sheet_json.py` | `../freecad/load_sheet.json` from the results: every load, support and reference result, and the points along the glue line's edges |
| `freecad/make_load_sheet.py` | `../freecad/LOAD_SHEET.md` and `load_sheet.csv` from `load_sheet.json` |
| `freecad/GripperV5d6_FEM_template.py`, `freecad/build_macro.py` | The FreeCAD macro, written from the template with the load sheet inside |
| `freecad/make_freecad_readme.py` | `../freecad/README.md` with the check table, from the macro's results (`freecad_check.csv`) |
| `freecad/run_check_items.py` | The FreeCAD check: runs the macro headless in `freecadcmd`, one analysis at a time, and appends each result to a check table (rows already there are skipped, so a stopped run can go on) |
| `freecad/merge_checks.py`, `freecad/fc_text.py` | `freecad_check.csv` in the report's order, and the comparison texts of `LOAD_SHEET.md` and the FreeCAD README, written from it |
| `fc_prepare.sh`, `fc_queue.sh`, `fc_finish.sh`, `grade_report.sh`, `peakmem.sh` | Drivers: the FreeCAD set-up of one grade, its checks grip by grip (with the peak memory of FreeCAD and CalculiX), the `freecad/` folder, and the grade README with its FreeCAD block |

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8 (the `tetgen` package), triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6; the FreeCAD check with FreeCAD 26.3.0 (development build) and CalculiX 2.24.

The order of a full run is in section 8 of [`../README.md`](../README.md).
