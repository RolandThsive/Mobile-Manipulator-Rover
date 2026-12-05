# FreeCAD FEM set-up: Gripper V5d6 (N20), Aluminium Version, side grips, TPU 95A pads

This folder sets up the 3D FEA of the report in the folder above ([`../README.md`](../README.md), sections 3 and 4) in FreeCAD FEM with CalculiX, for the three side grips:
the US 12 oz can, the 1 L Marasca olive-oil bottle and the Chartreuse 70 cl bottle.

| File | What it is |
|---|---|
| `GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and (optionally) solves the jaw with its TPU pad, both links and the four gear arms, for any of the three grips, with every load and support applied. |
| `LOAD_SHEET.md` | Every load, support and face for every analysed part and grip, in the gripper frame, with the report's results to compare against. Use it to check the macro or to set up the other parts (worm wheels, worm, frame plates) by hand. |
| `load_sheet.csv` | The same loads as one table (case, part, feature, FreeCAD object, faces, point, force, moment). |
| `load_sheet.json` | The same data for scripts; the macro carries a copy of it, so it needs nothing but the STEP files. |
| `freecad_check.csv` | The macro's results for every part and grip next to the report's (the table below). |

## One analysis per part, no assembly mesh

Each part is analysed on its own, as in the report. The forces that its neighbours put on it (pin forces, the container's push on the pad, the screw and tooth forces) come from the statics of the whole gripper and are applied as loads; the surfaces it is held by are supports. You do not need to mesh the assembly: the load sheet already holds the forces the assembly passes from part to part. An assembly model with contact between every part would give the same stresses for far more set-up and solve time.

## Quick start (FreeCAD window)

1. Keep the repository as it is: the macro finds the STEP files in `CAD/Step Files` (`CAD/Step Files/Parts/...`), looking up to three folders above itself. Elsewhere, set `STEPS_DIR` at the top of the macro to that folder.
2. Use FreeCAD 1.0 or newer (it has the rigid-body constraint); Gmsh and CalculiX come with the FreeCAD installers.
3. Open the macro (Macro > Macros..., pick `GripperV5d6_FEM.FCMacro`, Edit) and set `CASES`, `PARTS` and `PAD_GRADE` at the top. Then Execute.
4. The model tree gets one analysis per part and grip, already meshed. For each: double-click its CalculiX solver, press **Write .inp file**, then **Run CalculiX**, close, and double-click the result to colour the part by von Mises stress, principal stress or displacement.
5. Or set `RUN = True`: the macro then solves every analysis itself and prints, for each part, FreeCAD's peak stresses next to the report's in the Report view (View > Panels > Report view).

Headless: `freecadcmd GripperV5d6_FEM.FCMacro` with `RUN = True` (and `SAVE_AS`, `RESULTS_CSV` to keep the document and a table of the results).

Time: the 21 analyses here (3 grips) took 2 minutes to build and mesh and 19 minutes to solve on 2 CPU cores: the jaw about 83 s, a gear arm about 70 s and a link about 4 s to solve. The jaw model has about 218 500 nodes, a gear arm 83 100 and a link 13 500.

Memory: CalculiX's default (direct) solver needed about 5.1 GB for the jaw and 2.9 GB for a gear arm here. On a computer with less memory, solve the jaw on its own, or set its solver object's `MatrixSolverType` to `iterativecholesky`, which needs far less memory but may take longer.

## Settings at the top of the macro

| Setting | Default | What it does |
|---|---|---|
| `STEPS_DIR` | empty | path of the repository's `CAD/Step Files` folder (older copies: `Steps`); empty: found from the macro's location |
| `CASES` | `['Chartreuse700_Side']` | any of `Can355_Side`, `OliveOil1L_Side`, `Chartreuse700_Side` |
| `PARTS` | jaw, links, gear arms | which analyses to build |
| `PAD_GRADE` | `95A` | TPU grade of the pad: sets its modulus (60A 3.61, 80A 9.35, 85A 12, 95A 26 MPa) and the length of the contact strip the container presses. The forces stay those of the 95A grip; the softer grades' grip forces are 1 to 8 % lower, so this errs on the safe side. |
| `MESH_MAX`, `MESH_FINE`, `MESH_PAD` | 2.0, 0.6, 1.2 mm | element size: overall; at the pin, screw and hub holes and on the contact strip; inside the pad |
| `MESH_NOW` | True | mesh every analysis right away |
| `RUN` | False | also solve every analysis and print FreeCAD against the report |
| `FAST_LOOKUP`, `RETAG_OPEN_DOCUMENT` | True, False | see "Keeping FreeCAD fast" below |
| `HOLE_GAP`, `BOND_GAP` | 2.0, 1.0 mm | the "away from the holes" peaks leave out the nodes this close to a held or loaded hole; the jaw's "away from the glue line's edges" peaks also leave out the nodes this close to the edges of the glue line between pad and jaw (the report's points along them are in `load_sheet.json`) |
| `SAVE_AS`, `RESULTS_CSV`, `WORK_DIR` | empty | optional: save the document, write the results table, keep the CalculiX files in a folder |

## What the macro builds

- **Jaw with its TPU pad.** The pad wraps the tip of the jaw's finger and is glued on, so it is joined to the jaw over their whole contact (front wall, back wall, rounded end, top and bottom faces), as in the report. The macro cuts the pad at both ends of the contact strip and fuses it with the jaw (Boolean fragments, so the mesh is shared at the glue line). Aluminium 6061-T6 for the jaw, TPU for the pad. The container's force (grip force plus the friction that holds the weight) pushes on the strip through a rigid-body constraint, at the height of the report's line of action (a little above the pad's mid-height, report section 3.2), so the strip moves as a flat rigid face and squeezes the pad. The pin forces and tilting moments at A and C, from the report's glued model, go in through rigid-body constraints on the bearing seats, with rotation about the pin axis free. Three point supports (3-2-1) stop the jaw floating away; the loads balance, so they carry less than 1 N.
- **Links, front and back.** The pin-C force through a rigid-body constraint on hole C; hole B (the frame pivot) fixed. The back link is `Link_R.step` moved 15 mm down.
- **Gear arms (four).** The pin-A force through a rigid-body constraint on hole A; the hub held in x and y (it can still turn and slide on the axle); the four M2 screw holes fixed.
- Every load is in the gripper frame and comes from `load_sheet.json`, the same numbers as `LOAD_SHEET.md`.

## Check: FreeCAD against the report

All three grips and every part the macro builds, with its default mesh, run headless here with the conda-forge FreeCAD 26.3.0 development build (16 Sep 2026) and CalculiX 2.24 on 2 CPU cores. Every row is from the TPU 95A grip. Each cell is **FreeCAD / report**. "2 mm or more from the holes" leaves out the nodes within 2 mm of a held or loaded hole (pin seats, hub, screw holes) in both results; for the jaw, "also 1 mm or more from the glue line's edges" leaves out, in addition, the nodes within 1 mm of the edges of the glue line between pad and jaw, sharp corners whose peak depends on the mesh. For the jaw, only the aluminium nodes off the glue line count, in both results: FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU. The report's own jaw peaks, on the glue line and from the aluminium elements alone, are in its section 4. The jaw's displacement is measured relative to the two pin pockets, as in the report. FreeCAD's pad squeeze is how far the strip moves into the pad relative to the pad's glued faces on the jaw; it is compared with the report's glued 3D model at the pad's mid-height. The same table is in `freecad_check.csv`.

| Part | Grip | Nodes | Time (s) | Peak von Mises (MPa) | Peak max principal (MPa) | von Mises, 2 mm or more from the holes (MPa) | Max principal, 2 mm or more from the holes (MPa) | Jaw: von Mises, also 1 mm or more from the glue line's edges (MPa) | Jaw: max principal, also 1 mm or more from the glue line's edges (MPa) | Displacement (mm) | Pad squeeze (mm) |
|---|---|---:|---:|---|---|---|---|---|---|---|---|
| Jaw + TPU 95A pad | Can | 218614 | 83 | 2.44 / 3.11 | 3.06 / 2.77 | 2.36 / 2.50 | 2.36 / 2.30 | 2.32 / 2.50 | 2.32 / 2.30 | 0.0124 / 0.0133 | 0.330 / 0.388 |
| Link, front | Can | 13525 | 4 | 5.20 / 5.63 | 7.82 / 8.33 | 2.56 / 2.53 | 2.71 / 2.65 |  |  | 0.0067 / 0.0067 |  |
| Link, back | Can | 13514 | 4 | 5.07 / 5.00 | 7.63 / 7.61 | 2.48 / 2.38 | 2.63 / 2.53 |  |  | 0.0067 / 0.0067 |  |
| Gear arm R, front | Can | 81942 | 73 | 4.69 / 4.02 | 4.72 / 3.22 | 3.37 / 3.20 | 2.82 / 3.06 |  |  | 0.0045 / 0.0044 |  |
| Gear arm R, back | Can | 81800 | 70 | 3.63 / 4.32 | 5.43 / 3.56 | 2.70 / 2.74 | 2.23 / 2.33 |  |  | 0.0041 / 0.0040 |  |
| Gear arm L, front | Can | 84241 | 70 | 4.74 / 4.41 | 4.09 / 3.08 | 3.40 / 3.06 | 2.84 / 3.05 |  |  | 0.0045 / 0.0044 |  |
| Gear arm L, back | Can | 84210 | 71 | 3.91 / 3.24 | 5.63 / 3.68 | 2.68 / 2.72 | 2.25 / 2.31 |  |  | 0.0041 / 0.0040 |  |
| Jaw + TPU 95A pad | Olive oil | 218224 | 86 | 5.07 / 4.30 | 4.39 / 3.76 | 5.07 / 3.07 | 2.50 / 3.06 | 2.67 / 3.07 | 2.00 / 3.06 | 0.0081 / 0.0097 | 0.553 / 0.631 |
| Link, front | Olive oil | 13525 | 4 | 13.84 / 14.97 | 20.89 / 22.23 | 6.49 / 6.43 | 7.03 / 6.86 |  |  | 0.0205 / 0.0204 |  |
| Link, back | Olive oil | 13514 | 3 | 14.12 / 13.94 | 21.30 / 21.27 | 6.67 / 6.39 | 7.20 / 6.89 |  |  | 0.0205 / 0.0205 |  |
| Gear arm R, front | Olive oil | 81991 | 75 | 8.21 / 6.27 | 10.57 / 7.07 | 5.77 / 6.05 | 5.46 / 5.89 |  |  | 0.0107 / 0.0105 |  |
| Gear arm R, back | Olive oil | 81850 | 67 | 7.85 / 4.90 | 11.81 / 6.87 | 3.57 / 3.98 | 3.22 / 3.53 |  |  | 0.0102 / 0.0099 |  |
| Gear arm L, front | Olive oil | 84242 | 67 | 8.15 / 6.83 | 9.14 / 6.45 | 5.81 / 5.92 | 5.44 / 5.84 |  |  | 0.0107 / 0.0105 |  |
| Gear arm L, back | Olive oil | 84209 | 70 | 8.13 / 4.73 | 12.06 / 7.59 | 3.54 / 4.00 | 3.27 / 3.47 |  |  | 0.0102 / 0.0099 |  |
| Jaw + TPU 95A pad | Chartreuse | 218601 | 81 | 4.73 / 5.76 | 6.46 / 5.31 | 3.63 / 4.43 | 3.63 / 3.90 | 3.57 / 4.43 | 3.55 / 3.90 | 0.0186 / 0.0216 | 0.334 / 0.418 |
| Link, front | Chartreuse | 13602 | 4 | 15.74 / 17.46 | 23.98 / 25.91 | 7.58 / 7.54 | 8.20 / 8.02 |  |  | 0.0236 / 0.0236 |  |
| Link, back | Chartreuse | 13514 | 4 | 15.77 / 15.58 | 23.82 / 23.80 | 7.37 / 7.04 | 7.99 / 7.64 |  |  | 0.0236 / 0.0236 |  |
| Gear arm R, front | Chartreuse | 81991 | 72 | 10.15 / 7.46 | 12.99 / 8.69 | 6.83 / 7.04 | 6.19 / 6.78 |  |  | 0.0139 / 0.0135 |  |
| Gear arm R, back | Chartreuse | 81803 | 67 | 9.96 / 5.69 | 14.97 / 8.48 | 4.06 / 4.64 | 3.51 / 3.82 |  |  | 0.0134 / 0.0131 |  |
| Gear arm L, front | Chartreuse | 84241 | 71 | 10.09 / 8.19 | 11.23 / 7.96 | 6.88 / 6.88 | 6.18 / 6.73 |  |  | 0.0139 / 0.0135 |  |
| Gear arm L, back | Chartreuse | 84211 | 70 | 10.24 / 5.92 | 15.25 / 9.47 | 4.04 / 4.73 | 3.58 / 3.74 |  |  | 0.0134 / 0.0130 |  |

- **Displacements** agree: links within 0.2 %, gear arms within 3 %. The jaw moves 7 to 16 % less in FreeCAD (relative to its pin pockets), whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat.
- **Stresses away from the holes** agree: links within about 5 %, gear arms within 15 %. For the jaw, compare the values 2 mm or more from the pin seats and 1 mm or more from the glue line's edges: von Mises −7 %, −13 %, −19 % and max principal +1 %, −34 %, −9 % in FreeCAD against the report (can, oil bottle, Chartreuse).
- **In the report, the jaw's highest stresses are on the glue line**, which this comparison leaves out: 7.0 MPa on the finger's bottom edge right behind the contact, where the squeezed pad pulls its flange off the finger's bottom face (can); 16.4 MPa on the inner corner at the pad's palm end, where the bottle's corner presses the pad's end wall against the jaw (oil bottle); 9.0 MPa on the finger's bottom edge right behind the contact (Chartreuse). These are the aluminium elements' own values; FreeCAD cannot give them, because it averages each node's stress over the aluminium and TPU elements around it. Even the highest leaves a safety factor of 17 against the 276 MPa yield.
- **Off the glue line**, the report puts the jaw's peak at the edge of the bearing seat at C, where the pin's force comes in: 3.1, 4.3, 5.8 MPa (can, oil bottle, Chartreuse). FreeCAD puts it there too for the can and the Chartreuse (2.4, 4.7 MPa), where its rigid-body constraint ends. For the oil bottle, FreeCAD's peak (5.1 MPa) is at the inner corner at the pad's palm end, next to the glue line's edge: a sharp corner whose value depends on the mesh.
- **Near pin C the two models differ most.** Away from the seats and the glue line's edges, the oil bottle's largest stresses in the report sit on the jaw's top and bottom faces about 10 mm from pin C, where the pin moments enter the jaw: von Mises 3.1 and max principal 3.1 MPa; FreeCAD's largest away from the seats and the glue line's edges are 2.7 and 2.0 MPa. FreeCAD brings the moments in through rigid seats, the report spreads them over the seat walls as bearing pressure, and a real pin with clearance in its bearing lies somewhere between.
- **Peak stresses at held holes** sit right at the edges of the faces held by a fixed or rigid-body constraint: the screw holes of the gear arms, the pin seats of the jaw. A held face cannot deform, so the stress jumps where it ends, and the value there depends on exactly which faces are held and on the mesh. The macro holds the screw-hole walls and puts the pin forces through rigid-body constraints; my own model held every node within 2.3 mm of each screw axis and spread each pin force as a bearing pressure. So FreeCAD's gear-arm peaks reach 1.8 times the report's while the stress a couple of millimetres away agrees. The links, held and loaded alike in both models, agree within 10 % even at the peaks. Judge a part by the stress a millimetre or two from a held hole; with `RUN = True` the macro prints both.
- **Pad squeeze:** 12 to 20 % below the report's 3D values at mid-height, and −10 %, +10 %, −14 % against its 2D plane-strain values. FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly and holds the face from spreading sideways; the round container's contact squeezes it most in the middle, and the report gives that peak.


## Keeping FreeCAD fast

Writing the CalculiX input means finding the mesh nodes of every picked face and solid. FreeCAD does this by testing nodes against the geometry one at a time; for the PETG Version's jaw model, smaller than this one, that ran for more than ten minutes before I stopped it. The macro avoids it:

- The aluminium material has no reference shape, so it takes every element that is not TPU; only the TPU material picks solids.
- Two mesh-group objects under the jaw's mesh, named after the two materials, make Gmsh put each material's elements in a mesh group. FreeCAD's writer takes the elements from these groups instead of searching.
- After meshing, `tag_groups` adds a mesh group of nodes for each support and load. FreeCAD 1.1 and newer make a mesh group for every face and solid, and these are built from them. FreeCAD 1.0 does not, so there the supports' nodes are searched as usual, which is quick for these small faces. The groups are saved with the document, but a new mesh drops the ones `tag_groups` made: after re-meshing by hand, run the macro once with `RETAG_OPEN_DOCUMENT = True`.
- `FAST_LOOKUP` lets FreeCAD take the nodes of any picked face or solid from the mesh group Gmsh made for it, when the mesh was made from that shape (FreeCAD 1.1 and newer). Same nodes, seconds instead of minutes; it stays on until FreeCAD is restarted. `FAST_LOOKUP = False` keeps FreeCAD's own search.

With these, the jaw's input file was written in about 8 s. The meshes use straight mid-side nodes (Gmsh "Second order linear"): with curved ones, CalculiX stopped with "nonpositive jacobian" on a few elements at the small rounds.

## Other parts

The worm wheels, the worm and the frame plates are in `LOAD_SHEET.md` with their faces, points and forces, to set up by hand in the same way (rigid-body or fixed constraints for supports, force constraints for the screw, bearing and tooth loads).

## Viewing FreeCAD results in ParaView

Select a result object in the tree and use File > Export, type "FEM result VTK", to get a `.vtu` file that ParaView opens. The report's own ParaView package (with the squeezed pads) is in `Aluminum_Gripper_3D_FEA_ParaView`, folder `TPU 95A`.
