# FreeCAD FEM set-up: Gripper V5d6 (N20), side grips, TPU 85A pads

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

Time: building and meshing the seven analyses of one grip took about a minute here, and solving them about four minutes (the jaw and each gear arm about 45 s, each link 3 s) on 2 CPU cores. The jaw model has about 156 000 nodes, a gear arm 82 000 and a link 13 500. A document with all three grips solved is about 500 MB when saved.

## Settings at the top of the macro

| Setting | Default | What it does |
|---|---|---|
| `STEPS_DIR` | empty | path of the repository's `CAD/Step Files` folder (older copies: `Steps`); empty: found from the macro's location |
| `CASES` | `['Chartreuse700_Side']` | any of `Can355_Side`, `OliveOil1L_Side`, `Chartreuse700_Side` |
| `PARTS` | jaw, links, gear arms | which analyses to build |
| `PAD_GRADE` | `85A` | TPU grade of the pad: sets its modulus (60A 3.61, 80A 9.35, 85A 12, 95A 26 MPa) and the length of the contact strip the container presses. The forces stay those of the 85A grip; the other grades' grip forces differ by 1 to 8 %. |
| `MESH_MAX`, `MESH_FINE`, `MESH_PAD` | 2.0, 0.6, 1.2 mm | element size: overall; at the pin, screw and hub holes and on the contact strip; inside the pad |
| `MESH_NOW` | True | mesh every analysis right away |
| `RUN` | False | also solve every analysis and print FreeCAD against the report |
| `FAST_LOOKUP`, `RETAG_OPEN_DOCUMENT` | True, False | see "Keeping FreeCAD fast" below |
| `HOLE_GAP`, `BOND_GAP` | 2.0, 1.0 mm | the "away from the holes" peaks leave out the nodes this close to a held or loaded hole; the jaw's "away from the bond's edges" peaks also leave out the nodes this close to the edges of the bond between pad and jaw (the report's points along them are in `load_sheet.json`) |
| `SAVE_AS`, `RESULTS_CSV`, `WORK_DIR` | empty | optional: save the document, write the results table, keep the CalculiX files in a folder |

## What the macro builds

- **Jaw with its TPU pad.** The pad is printed onto the jaw with beam interlocking, so it is bonded to the jaw over their whole contact, as in the report. The macro cuts the pad at both ends of the contact strip and fuses it with the jaw (Boolean fragments, so the mesh is shared at the bond). PETG for the jaw, TPU for the pad. The container's force (grip force plus the friction that holds the weight) pushes on the strip through a rigid-body constraint, at the height of the report's line of action (a little above the pad's mid-height, report section 3.2), so the strip moves as a flat rigid face and squeezes the pad. The pin forces and tilting moments at A and C, from the report's bonded model, go in through rigid-body constraints on the bearing seats, with rotation about the pin axis free. Three point supports (3-2-1) stop the jaw floating away; the loads balance, so they carry less than 1 N.
- **Links, front and back.** The pin-C force through a rigid-body constraint on hole C; hole B (the frame pivot) fixed. The back link is `Link_R.step` moved 15 mm down.
- **Gear arms (four).** The pin-A force through a rigid-body constraint on hole A; the hub held in x and y (it can still turn and slide on the axle); the four M2 screw holes fixed.
- Every load is in the gripper frame and comes from `load_sheet.json`, the same numbers as `LOAD_SHEET.md`.

## Check: FreeCAD against the report

All three grips and every part the macro builds, with its default mesh, run headless here with the conda-forge FreeCAD 26.3.0 development build (16 Sep 2026) and CalculiX 2.24 on 2 CPU cores. Every row is from the TPU 85A grip. Each cell is **FreeCAD / report**. "2 mm or more from the holes" leaves out the nodes within 2 mm of a held or loaded hole (pin seats, hub, screw holes) in both results; for the jaw, "also 1 mm or more from the bond's edges" leaves out, in addition, the nodes within 1 mm of the edges of the bond between pad and jaw, sharp corners whose peak depends on the mesh. Only PETG nodes count, not those shared with the pad. The jaw's displacement is measured relative to the two pin pockets, as in the report. FreeCAD's pad squeeze is how far the strip moves into the pad relative to the pad's seat on the jaw; it is compared with the report's bonded 3D model at the pad's mid-height. The same table is in `freecad_check.csv`.

| Part | Grip | Nodes | Time (s) | Peak von Mises (MPa) | Peak max principal (MPa) | von Mises, 2 mm or more from the holes (MPa) | Max principal, 2 mm or more from the holes (MPa) | Jaw: von Mises, also 1 mm or more from the bond's edges (MPa) | Jaw: max principal, also 1 mm or more from the bond's edges (MPa) | Displacement (mm) | Pad squeeze (mm) |
|---|---|---:|---:|---|---|---|---|---|---|---|---|
| Jaw + TPU 85A pad | Can | 157444 | 40 | 2.02 / 2.51 | 2.86 / 2.24 | 1.86 / 2.29 | 1.87 / 1.91 | 1.81 / 2.01 | 1.80 / 1.80 | 0.328 / 0.358 | 0.606 / 0.757 |
| Link, front | Can | 13513 | 2 | 5.04 / 5.50 | 8.28 / 8.84 | 2.42 / 2.39 | 2.59 / 2.53 |  |  | 0.228 / 0.229 |  |
| Link, back | Can | 13506 | 2 | 4.91 / 4.78 | 8.07 / 8.07 | 2.33 / 2.23 | 2.51 / 2.40 |  |  | 0.228 / 0.228 |  |
| Gear arm R, front | Can | 81991 | 39 | 4.01 / 3.23 | 4.83 / 2.99 | 2.81 / 2.69 | 2.40 / 2.64 |  |  | 0.144 / 0.141 |  |
| Gear arm R, back | Can | 81802 | 41 | 3.34 / 3.22 | 5.47 / 3.33 | 2.12 / 2.17 | 1.79 / 1.90 |  |  | 0.134 / 0.130 |  |
| Gear arm L, front | Can | 84240 | 40 | 3.93 / 3.50 | 4.31 / 2.74 | 2.83 / 2.62 | 2.42 / 2.61 |  |  | 0.144 / 0.141 |  |
| Gear arm L, back | Can | 84187 | 41 | 3.52 / 2.49 | 5.57 / 3.57 | 2.11 / 2.15 | 1.82 / 1.89 |  |  | 0.134 / 0.130 |  |
| Jaw + TPU 85A pad | Olive oil | 156210 | 40 | 4.29 / 9.16 | 4.35 / 6.33 | 4.29 / 9.16 | 1.81 / 6.33 | 2.58 / 2.81 | 1.51 / 2.48 | 0.217 / 0.280 | 0.856 / 1.274 |
| Link, front | Olive oil | 13525 | 2 | 13.64 / 14.85 | 22.50 / 23.98 | 6.32 / 6.24 | 6.91 / 6.71 |  |  | 0.694 / 0.693 |  |
| Link, back | Olive oil | 13506 | 2 | 13.91 / 13.52 | 22.93 / 22.95 | 6.47 / 6.17 | 7.05 / 6.72 |  |  | 0.694 / 0.694 |  |
| Gear arm R, front | Olive oil | 81991 | 39 | 7.53 / 5.51 | 11.14 / 6.79 | 5.12 / 5.51 | 4.91 / 5.34 |  |  | 0.356 / 0.348 |  |
| Gear arm R, back | Olive oil | 81803 | 41 | 7.43 / 4.09 | 12.26 / 6.84 | 2.99 / 3.43 | 2.78 / 3.06 |  |  | 0.342 / 0.332 |  |
| Gear arm L, front | Olive oil | 84408 | 42 | 7.41 / 5.89 | 9.93 / 6.29 | 5.15 / 5.37 | 4.90 / 5.28 |  |  | 0.357 / 0.347 |  |
| Gear arm L, back | Olive oil | 84234 | 43 | 7.58 / 4.31 | 12.38 / 7.65 | 2.97 / 3.49 | 2.82 / 3.00 |  |  | 0.343 / 0.332 |  |
| Jaw + TPU 85A pad | Chartreuse | 158059 | 42 | 4.31 / 5.00 | 6.50 / 4.69 | 3.01 / 3.85 | 3.02 / 3.35 | 2.96 / 3.85 | 2.92 / 3.35 | 0.537 / 0.658 | 0.614 / 0.806 |
| Link, front | Chartreuse | 13495 | 2 | 16.07 / 17.50 | 26.48 / 28.23 | 7.46 / 7.39 | 8.13 / 7.92 |  |  | 0.805 / 0.805 |  |
| Link, back | Chartreuse | 13506 | 2 | 15.67 / 15.23 | 25.85 / 25.88 | 7.22 / 6.87 | 7.90 / 7.52 |  |  | 0.805 / 0.804 |  |
| Gear arm R, front | Chartreuse | 81992 | 39 | 9.52 / 6.73 | 14.05 / 8.58 | 6.25 / 6.64 | 5.80 / 6.38 |  |  | 0.470 / 0.458 |  |
| Gear arm R, back | Chartreuse | 81801 | 42 | 9.59 / 5.61 | 15.83 / 8.71 | 3.82 / 4.28 | 3.27 / 3.72 |  |  | 0.458 / 0.445 |  |
| Gear arm L, front | Chartreuse | 84240 | 44 | 9.41 / 7.27 | 12.53 / 7.98 | 6.29 / 6.48 | 5.78 / 6.31 |  |  | 0.470 / 0.457 |  |
| Gear arm L, back | Chartreuse | 84210 | 40 | 9.74 / 5.50 | 15.95 / 9.74 | 3.81 / 4.33 | 3.27 / 3.52 |  |  | 0.458 / 0.444 |  |

- **Displacements** agree: links to 0.3 %, gear arms within 4 %. The jaw moves 8 to 23 % less in FreeCAD, whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat.
- **Stresses away from the holes** agree: links within about 5 %, gear arms within 15 % (FreeCAD mostly lower). For the jaw, compare the values that also leave out the bond's edges. Von Mises: 8 % lower in FreeCAD for the oil bottle, 10 % for the can and 23 % for the Chartreuse, in step with the jaw's displacement. Max principal: the same for the can and 13 % lower for the Chartreuse. For the oil bottle it is 1.5 MPa in FreeCAD against 2.5 MPa in the report, on the jaw's top face near pin C, where the pin moments enter the jaw: FreeCAD brings them in through rigid seats, the report spreads them over the seat walls, and a real pin with clearance in a printed hole lies somewhere between.
- **Peak stresses** sit right at the edges of the faces held by a fixed or rigid-body constraint: the screw holes of the gear arms, the pin seats of the jaw. A held face cannot deform, so the stress jumps where it ends, and the value there depends on exactly which faces are held and on the mesh. The macro holds the screw-hole walls and puts the pin forces through rigid-body constraints; the report held every node within 2.3 mm of each screw axis (the counterbore floor too) and spread each pin force as a bearing pressure. So FreeCAD's gear-arm peaks reach 1.8 times the report's while the stress a couple of millimetres away agrees. The links, held and loaded alike in both models, agree within 9 % even at the peaks.
- **Olive-oil jaw:** the bottle's corner presses the pad at its palm end, and the bonded pad carries that force into the jaw at the sharp inner corner where the pad's end wall meets the finger. The report puts the jaw's peak there, 9.2 MPa; FreeCAD's peak, 4.3 MPa, is also within a millimetre of the bond's edge, with coarser elements there. A sharp corner has no finite peak, so the value grows as the mesh gets finer; a millimetre away the two give 2.6 and 2.8 MPa von Mises. Even the report's 9.2 MPa leaves a safety factor of about 5 against the 45 MPa PETG strength, and a 1 mm round at the corner would take the peak out (report, section 6).
- **Pad squeeze:** with the 85A pad, 20 to 33 % below the report's 3D values at mid-height. FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly; the round container's contact squeezes it most in the middle, and the report gives that peak.


## Keeping FreeCAD fast

Writing the CalculiX input means finding the mesh nodes of every picked face and solid. FreeCAD does this by testing nodes against the geometry one at a time; for the jaw model that ran for more than ten minutes here before I stopped it. The macro avoids it:

- The PETG material has no reference shape, so it takes every element that is not TPU; only the TPU material picks solids.
- Two mesh-group objects under the jaw's mesh, named after the two materials, make Gmsh put each material's elements in a mesh group. FreeCAD's writer takes the elements from these groups instead of searching.
- After meshing, `tag_groups` adds a mesh group of nodes for each support and load. FreeCAD 1.1 and newer make a mesh group for every face and solid, and these are built from them. FreeCAD 1.0 does not, so there the supports' nodes are searched as usual, which is quick for these small faces. The groups are saved with the document, but a new mesh drops the ones `tag_groups` made: after re-meshing by hand, run the macro once with `RETAG_OPEN_DOCUMENT = True`.
- `FAST_LOOKUP` lets FreeCAD take the nodes of any picked face or solid from the mesh group Gmsh made for it, when the mesh was made from that shape (FreeCAD 1.1 and newer). Same nodes, seconds instead of minutes; it stays on until FreeCAD is restarted. `FAST_LOOKUP = False` keeps FreeCAD's own search.

With these, the jaw's input file was written in 3 s. The meshes use straight mid-side nodes (Gmsh "Second order linear"): with curved ones, CalculiX stopped with "nonpositive jacobian" on a few elements at the small rounds.

## Other parts

The worm wheels, the worm and the frame plates are in `LOAD_SHEET.md` with their faces, points and forces, to set up by hand in the same way (rigid-body or fixed constraints for supports, force constraints for the screw, bearing and tooth loads).

## Viewing FreeCAD results in ParaView

Select a result object in the tree and use File > Export, type "FEM result VTK", to get a `.vtu` file that ParaView opens. The report's own ParaView package (with the squeezed pads) is in `Gripper_3D_FEA_ParaView`, folder `TPU 85A`.
