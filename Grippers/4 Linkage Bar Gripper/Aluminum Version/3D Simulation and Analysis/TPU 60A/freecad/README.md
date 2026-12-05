# FreeCAD FEM set-up: Gripper V5d6 (N20), Aluminium Version, side grips, TPU 60A pads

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

Time: the 21 analyses here (3 grips) took 2 minutes to build and mesh and 18 minutes to solve on 2 CPU cores: the jaw about 83 s, a gear arm about 67 s and a link about 3 s to solve. The jaw model has about 221 100 nodes, a gear arm 83 100 and a link 13 500.

Memory: CalculiX's default (direct) solver needed about 5.1 GB for the jaw and 2.9 GB for a gear arm here. On a computer with less memory, solve the jaw on its own, or set its solver object's `MatrixSolverType` to `iterativecholesky`, which needs far less memory but may take longer.

## Settings at the top of the macro

| Setting | Default | What it does |
|---|---|---|
| `STEPS_DIR` | empty | path of the repository's `CAD/Step Files` folder (older copies: `Steps`); empty: found from the macro's location |
| `CASES` | `['Chartreuse700_Side']` | any of `Can355_Side`, `OliveOil1L_Side`, `Chartreuse700_Side` |
| `PARTS` | jaw, links, gear arms | which analyses to build |
| `PAD_GRADE` | `60A` | TPU grade of the pad: sets its modulus (60A 3.61, 80A 9.35, 85A 12, 95A 26 MPa) and the length of the contact strip the container presses. The forces stay those of the 60A grip; the other grades' grip forces differ by 1 to 8 %. |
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

All three grips and every part the macro builds, with its default mesh, run headless here with the conda-forge FreeCAD 26.3.0 development build (16 Sep 2026) and CalculiX 2.24 on 2 CPU cores. Every row is from the TPU 60A grip. Each cell is **FreeCAD / report**. "2 mm or more from the holes" leaves out the nodes within 2 mm of a held or loaded hole (pin seats, hub, screw holes) in both results; for the jaw, "also 1 mm or more from the glue line's edges" leaves out, in addition, the nodes within 1 mm of the edges of the glue line between pad and jaw, sharp corners whose peak depends on the mesh. For the jaw, only the aluminium nodes off the glue line count, in both results: FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU. The report's own jaw peaks, on the glue line and from the aluminium elements alone, are in its section 4. The jaw's displacement is measured relative to the two pin pockets, as in the report. FreeCAD's pad squeeze is how far the strip moves into the pad relative to the pad's glued faces on the jaw; it is compared with the report's glued 3D model at the pad's mid-height. The same table is in `freecad_check.csv`.

| Part | Grip | Nodes | Time (s) | Peak von Mises (MPa) | Peak max principal (MPa) | von Mises, 2 mm or more from the holes (MPa) | Max principal, 2 mm or more from the holes (MPa) | Jaw: von Mises, also 1 mm or more from the glue line's edges (MPa) | Jaw: max principal, also 1 mm or more from the glue line's edges (MPa) | Displacement (mm) | Pad squeeze (mm) |
|---|---|---:|---:|---|---|---|---|---|---|---|---|
| Jaw + TPU 60A pad | Can | 219832 | 82 | 2.43 / 3.08 | 3.07 / 2.75 | 2.38 / 2.50 | 2.38 / 2.32 | 2.34 / 2.50 | 2.34 / 2.32 | 0.0127 / 0.0136 | 1.446 / 1.808 |
| Link, front | Can | 13525 | 4 | 5.22 / 5.66 | 7.86 / 8.37 | 2.57 / 2.54 | 2.72 / 2.67 |  |  | 0.0067 / 0.0067 |  |
| Link, back | Can | 13514 | 3 | 5.09 / 5.01 | 7.65 / 7.64 | 2.48 / 2.39 | 2.64 / 2.53 |  |  | 0.0067 / 0.0067 |  |
| Gear arm R, front | Can | 81991 | 68 | 4.70 / 4.03 | 4.76 / 3.24 | 3.38 / 3.21 | 2.83 / 3.08 |  |  | 0.0045 / 0.0044 |  |
| Gear arm R, back | Can | 81803 | 81 | 3.66 / 4.33 | 5.48 / 3.58 | 2.71 / 2.75 | 2.24 / 2.34 |  |  | 0.0042 / 0.0040 |  |
| Gear arm L, front | Can | 84242 | 66 | 4.75 / 4.42 | 4.12 / 3.09 | 3.41 / 3.07 | 2.85 / 3.06 |  |  | 0.0045 / 0.0044 |  |
| Gear arm L, back | Can | 84230 | 67 | 3.94 / 3.25 | 5.68 / 3.71 | 2.68 / 2.73 | 2.28 / 2.33 |  |  | 0.0042 / 0.0040 |  |
| Jaw + TPU 60A pad | Olive oil | 221079 | 80 | 3.76 / 4.23 | 4.47 / 3.73 | 3.76 / 3.04 | 2.56 / 2.97 | 3.76 / 3.04 | 2.56 / 2.97 | 0.0081 / 0.0096 | 1.838 / 3.379 |
| Link, front | Olive oil | 13533 | 3 | 14.09 / 15.24 | 21.28 / 22.64 | 6.61 / 6.54 | 7.15 / 6.98 |  |  | 0.0209 / 0.0209 |  |
| Link, back | Olive oil | 13514 | 3 | 14.33 / 14.14 | 21.62 / 21.60 | 6.76 / 6.47 | 7.29 / 6.99 |  |  | 0.0209 / 0.0209 |  |
| Gear arm R, front | Olive oil | 81989 | 67 | 8.39 / 6.38 | 10.82 / 7.24 | 5.86 / 6.14 | 5.52 / 5.97 |  |  | 0.0111 / 0.0108 |  |
| Gear arm R, back | Olive oil | 81802 | 61 | 8.12 / 4.99 | 12.22 / 7.11 | 3.65 / 4.09 | 3.34 / 3.67 |  |  | 0.0105 / 0.0102 |  |
| Gear arm L, front | Olive oil | 84242 | 63 | 8.32 / 6.94 | 9.36 / 6.60 | 5.90 / 6.00 | 5.50 / 5.92 |  |  | 0.0111 / 0.0108 |  |
| Gear arm L, back | Olive oil | 84210 | 66 | 8.41 / 4.90 | 12.47 / 7.86 | 3.63 / 4.11 | 3.38 / 3.60 |  |  | 0.0105 / 0.0102 |  |
| Jaw + TPU 60A pad | Chartreuse | 222345 | 88 | 4.77 / 5.70 | 6.52 / 5.29 | 3.69 / 4.45 | 3.70 / 3.92 | 3.62 / 4.45 | 3.61 / 3.92 | 0.0191 / 0.0221 | 1.379 / 1.884 |
| Link, front | Chartreuse | 13533 | 4 | 16.24 / 17.56 | 24.50 / 26.07 | 7.65 / 7.58 | 8.26 / 8.07 |  |  | 0.0237 / 0.0237 |  |
| Link, back | Chartreuse | 13609 | 3 | 15.42 / 15.63 | 23.55 / 23.88 | 7.37 / 7.06 | 8.01 / 7.66 |  |  | 0.0237 / 0.0237 |  |
| Gear arm R, front | Chartreuse | 81991 | 63 | 10.20 / 7.48 | 13.04 / 8.73 | 6.84 / 7.04 | 6.18 / 6.78 |  |  | 0.0140 / 0.0137 |  |
| Gear arm R, back | Chartreuse | 81682 | 67 | 10.07 / 5.75 | 15.14 / 8.58 | 4.12 / 4.70 | 3.59 / 3.92 |  |  | 0.0135 / 0.0132 |  |
| Gear arm L, front | Chartreuse | 84240 | 70 | 10.14 / 8.21 | 11.28 / 7.99 | 6.88 / 6.88 | 6.17 / 6.72 |  |  | 0.0140 / 0.0136 |  |
| Gear arm L, back | Chartreuse | 84257 | 66 | 10.36 / 6.00 | 15.42 / 9.58 | 4.09 / 4.79 | 3.66 / 3.83 |  |  | 0.0135 / 0.0131 |  |

- **Displacements** agree: links within 0.1 %, gear arms within 3 %. The jaw moves 7 to 16 % less in FreeCAD (relative to its pin pockets), whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat.
- **Stresses away from the holes** agree: links within about 4 %, gear arms within 15 %. For the jaw, compare the values 2 mm or more from the pin seats and 1 mm or more from the glue line's edges: von Mises −6 %, +24 %, −19 % and max principal +1 %, −14 %, −8 % in FreeCAD against the report (can, oil bottle, Chartreuse).
- **In the report, the jaw's highest stresses for the can and the oil bottle are on the glue line**, which this comparison leaves out: 4.5 MPa on the finger's bottom edge right behind the contact, where the squeezed pad pulls its flange off the finger's bottom face (can); 11.9 MPa on the inner corner at the pad's palm end, where the bottle's corner presses the pad's end wall against the jaw (oil bottle). These are the aluminium elements' own values; FreeCAD cannot give them, because it averages each node's stress over the aluminium and TPU elements around it. Even the highest leaves a safety factor of 23 against the 276 MPa yield.
- **Off the glue line**, the report puts the jaw's peak at the edge of the bearing seat at C, where the pin's force comes in: 3.1, 4.2, 5.7 MPa (can, oil bottle, Chartreuse). FreeCAD puts it there too for the can and the Chartreuse (2.4, 4.8 MPa), where its rigid-body constraint ends. For the oil bottle, FreeCAD's peak (3.8 MPa) is on the jaw's bottom face, 10 mm from pin C, where the pin's moments come in.
- **Near pin C the two models differ most.** Away from the seats and the glue line's edges, the oil bottle's largest stresses in the report sit on the jaw's top and bottom faces about 10 mm from pin C, where the pin moments enter the jaw: von Mises 3.0 and max principal 3.0 MPa; FreeCAD's largest away from the seats and the glue line's edges are 3.8 and 2.6 MPa. FreeCAD brings the moments in through rigid seats, the report spreads them over the seat walls as bearing pressure, and a real pin with clearance in its bearing lies somewhere between.
- **Peak stresses at held holes** sit right at the edges of the faces held by a fixed or rigid-body constraint: the screw holes of the gear arms, the pin seats of the jaw. A held face cannot deform, so the stress jumps where it ends, and the value there depends on exactly which faces are held and on the mesh. The macro holds the screw-hole walls and puts the pin forces through rigid-body constraints; my own model held every node within 2.3 mm of each screw axis and spread each pin force as a bearing pressure. So FreeCAD's gear-arm peaks reach 1.8 times the report's while the stress a couple of millimetres away agrees. The links, held and loaded alike in both models, agree within 8 % even at the peaks. Judge a part by the stress a millimetre or two from a held hole; with `RUN = True` the macro prints both.
- **Pad squeeze:** 20 to 46 % below the report's 3D values at mid-height, and −16 %, −22 %, −22 % against its 2D plane-strain values. FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly and holds the face from spreading sideways; the round container's contact squeezes it most in the middle, and the report gives that peak. With the soft 60A pad the oil bottle's corner presses a long stretch of the pad and squeezes it 3.4 mm in the report, against 1.8 mm under FreeCAD's flat strip: the soft pad follows the corner's curve, which a flat strip cannot.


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

Select a result object in the tree and use File > Export, type "FEM result VTK", to get a `.vtu` file that ParaView opens. The report's own ParaView package (with the squeezed pads) is in `Aluminum_Gripper_3D_FEA_ParaView`, folder `TPU 60A`.
