# 3D FEA scripts

These are the exact scripts behind this report ([`../README.md`](../README.md)) and the matching ParaView package (`Gripper_3D_FEA_ParaView`, same pad grade). The same scripts serve all three pad grades, TPU 95A, 85A and 60A; this copy is identical to the ones in the other grades' folders. They are here so the method can be read and checked.

They need our CAD workspace to run as they stand:

- The parts of `Assembly_GripperV5d6_N20_3DPrinted.step`, cached as one BREP file per part with an `index.json`.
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
| `fea_setup.py` | Materials, motor and worm-drive numbers, the container load cases (first run), meshing settings and face selections |
| `fea_pad.py` | The TPU pad squeeze: 2D section mesh (triangle), quadratic plane-strain/plane-stress and anti-plane solves, exact contact with a rigid container and the jaw angle as unknown, four TPU grades; also the side-grip load cases with the pad contact |
| `fea_solve.py` | The per-part solves, in load-path order: links, gear arms, worm wheels, worm, frame plates (and the earlier jaw model, loaded on its pad seat, which gives their joint forces) |
| `run_parts.py` | Driver: `fea_solve` for one grade's grip (`python run_parts.py 85A`, with `FEA3D_CACHE` set) |
| `fea_jawpad.py` | The jaw with its bonded TPU pad: one conforming mesh with two materials, the 2D contact tractions mapped onto the 3D pad face, the first pass (pins held), the stress pass and the pressure ramp over the pad height; stresses at the element corners per material, the pad's squeeze and the tractions across the bond |
| `jawpad4.geo` | gmsh script of the jaw-and-pad mesh: Boolean fragments of the jaw and pad BREP files, so the two share their nodes at the bond; finer elements in the pad, on the pad face and at the pin seats |
| `run_grade.py` | Driver: every pass of the jaw with its bonded pad for one grade (`python run_grade.py 85A`): first pass, stress pass with even pressure, pressure ramp, and the stress pass with the gradient that keeps the pad face straight, the report's results |
| `run_jawpad.py`, `run_ramp.py`, `run_tiltfree.py` | The same steps as `run_grade.py`, as they were run for TPU 95A |
| `post_jawpad.py` | The bonded model's tables in `../data/`, squeeze profiles and sections, bond profiles, the face tilt, and `ramp_analysis` (the gradient and the joint forces combined for it) |
| `report_numbers.py` | The numbers quoted in the report, read from the result files (`python report_numbers.py numbers_85A.json` writes them for one grade) |
| `report_render.py`, `report/` | The README of the TPU 85A and 60A folders: the template `report/README.tmpl.md` filled with those numbers, the TPU 95A numbers for comparison and the grade's own text blocks (`report/extra_85A.json`, `report/extra_60A.json`). The TPU 95A README was written directly from the same result files |
| `fea_export.py` | VTU/VTM files for ParaView, stress-coloured GLBs, colour keys and the placed containers |
| `fea_export2.py` | The side-grip scenes with the TPU pads of the 2D section model, and the four-grade pad comparison |
| `fea_export3.py` | The bonded jaws and pads in the ParaView package (pads as tetrahedra, the bond's tractions), the renders of figure 1 and the package README |
| `run_export_jawpad.py` | Driver: the package export, `../data/fea3d_results_by_case.csv` and the renders of figure 1 |
| `run_export_side_pads.py` | The earlier export driver (pads from the 2D section model), kept for reference |
| `fea_checks.py` | 3D plate with a hole (stress concentration Kt) and the 3D-versus-2D comparison |
| `fea_report.py` | Result tables and overview renders of the first 3D run |
| `gripper_linkage.py` | Four-bar kinematics and statics, shared with the 2D analysis |
| `vtkrender.py` | Offscreen VTK rendering helpers |
| `freecad/make_load_sheet_json.py` | `../freecad/load_sheet.json` from the results: every load, support and reference result, and the points along the bond's edges |
| `freecad/make_load_sheet.py` | `../freecad/LOAD_SHEET.md` and `load_sheet.csv` from `load_sheet.json` |
| `freecad/GripperV5d6_FEM_template.py`, `freecad/build_macro.py` | The FreeCAD macro, written from the template with the load sheet inside |
| `freecad/make_freecad_readme.py` | `../freecad/README.md` with the check table, from the macro's results (`freecad_check.csv`) |

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8 (the `tetgen` package), triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6; the FreeCAD check with FreeCAD 26.3.0 (development build) and CalculiX 2.24.

The order of a full run is in section 8 of [`../README.md`](../README.md).
