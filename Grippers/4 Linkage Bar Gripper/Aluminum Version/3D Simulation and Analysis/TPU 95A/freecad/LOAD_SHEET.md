# FreeCAD FEM load sheet: Gripper V5d6 (N20), Aluminium Version, side grips

Every analysed part of the 3D FEA in `../README.md` (section 4), set up for FreeCAD FEM (CalculiX) with the loads of the three side grips:
a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle, TPU 95A pads glued to the jaws, the 60 RPM N20 at its 3.0 kg·cm stall torque.
`GripperV5d6_FEM.FCMacro` builds the jaw, link and gear-arm analyses from these numbers automatically; the tables below are for checking it and for setting up the other parts by hand.

## Conventions

- **Coordinates:** the part STEP files in `CAD/Step Files/Parts` are already in the gripper frame, closed pose: x across the jaws, y along the gripper with the jaws toward −y, z through the plates (mid-plane z = 23). Every point and vector below is in that frame, so you can import the STEP file and type the numbers in as they are.
  - Exception: there is one `Link_R.step`, placed as the front link (z 28 to 33). For the back link, move a copy 15 mm down (z 13 to 18); the back-link numbers below are for that moved copy.
- **Units:** mm, N, N·mm, MPa. In FreeCAD type the unit with each value (`12.5 N`, `150 N*mm`); a bare number is read in FreeCAD's internal units.
- **Signs:** every force and moment is the load ON the part, applied at the point given.
- **Materials:** aluminium 6061-T6, E = 68 900 MPa, Poisson 0.33, 2700 kg/m³ (yield 276 MPa). TPU pad: E = 26 MPa (95A), 12 MPa (85A), 9.35 MPa (80A), 3.61 MPa (60A), Poisson 0.47.
- **Mesh:** Gmsh, second-order tetrahedra with straight mid-side nodes ("Second order linear"; curved ones make CalculiX stop with "nonpositive jacobian" at the small rounds), 2.0 mm, 0.6 mm on the pin, screw and hub holes and on the contact strip, 1.2 mm in the TPU pad.

## How each kind of support or load is made in FreeCAD

| In this sheet | FreeCAD FEM object | Settings |
|---|---|---|
| **rigid body, load** | Rigid body constraint on the hole faces listed | Reference node at the point given. Translational modes X, Y, Z = Load with the force; rotational modes = Load with the moment where one is given, otherwise Free. |
| **rigid body, held in x and y** | Rigid body constraint | Reference node at the point; translational X and Y = Constraint (0), everything else Free. A hub that can turn and slide on its axle. |
| **fixed** | Fixed constraint on the faces listed | All three translations zero. |
| **point support** | Displacement constraint on one vertex | The axes listed fixed at 0. Three of them (3-2-1) stop rigid-body motion when every other force is a load; with balanced loads they carry almost nothing. |
| **bearing load** | Force constraint on the half of the hole wall facing the force (or a rigid body with a load) | The force given; my solver spread it as a cosine-weighted pressure over the hole wall. |

Joint and feature positions (closed pose, mm):

| Point | x | y | What it is |
|---|---:|---:|---|
| A | 42.053 | -36.493 | jaw to gear arms (694 bearings in the jaw, Ø4 pin) |
| B | 20.856 | -28.875 | link pivot on the frame (625 bearings in the plates) |
| C | 26.372 | -68.786 | jaw to links (684 bearings in the jaw, Ø4 pin) |
| O | 16.500 | 0.000 | gear axle (626 bearings in the plates) |
| M2 screws, right gear body | 7, 0; 16.5, −9.5; 16.5, 9.5; 26, 0 | | arm to worm wheel (left side: x negated) |

Faces to pick (all are z-axis cylinders):

| Part | Feature | Radius (mm) | z range (mm) |
|---|---|---:|---|
| Jaw | bearing seats at A (two faces) | 5.5 | 18.5–22.5 and 23.5–27.5 |
| Jaw | bearing seats at C (two faces) | 4.5 | 18.5–22.5 and 23.5–27.5 |
| Link | hole C / hole B | 2.0 / 2.5 | 28–33 (front), 13–18 (back copy) |
| Gear arm | hole A / hub / M2 holes (+ counterbores) | 2.0 / 3.0 / 1.2 (2.2) | 28–33 (front), 13–18 (back) |
| Worm wheel | bore / M2 screw holes | 3.0 / 0.9 | 18–28 / 25–28 front arm, 18–21 back arm |
| Frame plate | 626 pocket / 625 pocket / M2 motor-holder holes / M3 holes | 9.5 / 8.0 / 1.1 / 1.65 | plate thickness |

## US 12 oz can, side grip (`Can355_Side`)

- Gear angle (jaw pose) 54.12°, grip force per jaw 17.92 N (horizontal), friction coefficient needed 0.271, weight friction per pad 1.93 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -121.69, 23.21) | (17.42, -4.21, -1.93) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (6.42, -51.63, -3.68) | (51.36, -1.37), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-23.84, 55.84, 5.62) | (-35.89, -10.76), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 95A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -124.64 | -119.96 | -121.69 | 0.388 / 0.368 |
| 85A | 12.00 | -126.25 | -118.76 | -122.41 | not run / 0.673 |
| 80A | 9.35 | -126.67 | -118.22 | -122.64 | not run / 0.813 |
| 60A | 3.61 | -129.43 | -116.73 | -123.29 | not run / 1.719 |

The container force acts 0.21 mm above the pad's mid-height (z = 23.21 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 6.0e-04 N and 2 N·mm. In plane they are within 1.1 % of the four-bar statics, A (6.64, -52.15, 0.00) and C (-24.06, 56.35, -0.00) N. Report result (jaw, stress pass): von Mises 7.03 MPa, max principal 4.09 MPa, largest displacement relative to the pin pockets 0.0133 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 3.11 MPa and max principal 2.77 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 2.50 MPa and max principal 2.30 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.48, -32.42, -2.94) | (-4.48, 32.43, 2.94) | 5.63 / 8.33, 0.0067 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (3.91, -28.27, -2.94) | (-3.90, 28.27, 2.94) | 5.00 / 7.61, 0.0067 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (-0.49, 30.03, 1.98) | (16.50, 0.00, 30.50) | fixed | (2.00, -0.62, -0.00) | 4.02 / 3.22, 0.0044 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-1.09, 22.51, 1.98) | (16.50, 0.00, 15.50) | fixed | (1.57, -0.64, -0.00) | 4.32 / 3.56, 0.0040 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (0.49, 30.03, 1.98) | (-16.50, 0.00, 30.50) | fixed | (-2.03, -0.55, 0.00) | 4.41 / 3.08, 0.0044 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (1.09, 22.51, 1.98) | (-16.50, 0.00, 15.50) | fixed | (-1.66, -0.65, -0.00) | 3.24 / 3.68, 0.0040 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.54, -4.52, -0.43) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (23.23, -5.82, 2.31) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-7.10, 1.33, -0.32) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-15.15, 38.42, 0.42) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.34, -3.19, -0.42) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (16.20, -3.95, 2.34) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-5.09, 0.96, -0.37) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-10.97, 28.06, 0.43) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.22, 4.26, 23.00) | (64.62, 75.41, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-66.62, -126.69, -45.99) · report 15.49 / 13.18 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.48, -4.48, -0.44) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-23.13, -5.97, 2.39) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (6.92, 1.37, -0.34) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (15.15, 38.57, 0.37) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.28, -3.15, -0.42) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-16.09, -4.02, 2.35) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (4.97, 1.02, -0.33) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (10.83, 28.01, 0.37) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.22, 4.26, 23.00) | (-64.49, 75.03, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (66.61, -126.38, 38.07) · report 20.33 / 17.22 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 497.1° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-2.56, 0.00, 25.38) | (55.24, -98.88, 6.07) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (2.56, 0.00, 20.62) | (-55.24, -98.88, -6.07) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (-0.01, 197.75, -0.64) / (4.37, -301.64, -2.15) N·mm |
| check: journal reaction | | (0.01, -0.00, 0.64) |

Report: von Mises 136.1 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (8.73, 70.73, 22.99) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-8.75, 70.52, -19.04) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (24.04, -32.26, -2.94) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-24.04, -32.26, -2.94) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.75, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.75, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.75, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.75, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.21, 0.00, 0.00) |
| Front | report | | von Mises 11.3 / max principal 12.0 MPa, disp 0.010 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (8.93, 70.81, 22.99) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-8.91, 70.63, -19.04) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (12.57, -16.87, -2.94) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-12.57, -16.87, -2.94) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.64, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.64, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.64, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.64, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.21, 0.00, 0.00) |
| Back | report | | von Mises 18.8 / max principal 22.2 MPa, disp 0.013 mm |

## 1 L Marasca olive-oil bottle, side grip (`OliveOil1L_Side`)

- Gear angle (jaw pose) 67.89°, grip force per jaw 33.35 N (horizontal), friction coefficient needed 0.475, weight friction per pad 7.33 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -90.71, 23.76) | (31.51, -10.94, -7.33) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (7.98, -45.24, -9.41) | (126.07, -7.67), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-39.47, 56.18, 16.74) | (5.21, 18.98), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 95A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -92.46 | -89.58 | -90.71 | 0.631 / 0.504 |
| 85A | 12.00 | -94.67 | -89.22 | -91.04 | not run / 0.957 |
| 80A | 9.35 | -95.09 | -89.22 | -91.28 | not run / 1.163 |
| 60A | 3.61 | -98.81 | -89.22 | -92.45 | not run / 2.343 |

The container force acts 0.76 mm above the pad's mid-height (z = 23.76 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 1.5e-02 N and 11 N·mm. In plane they are within 0.8 % of the four-bar statics, A (8.19, -45.56, 0.00) and C (-39.70, 56.50, -0.00) N. Report result (jaw, stress pass): von Mises 16.44 MPa, max principal 8.26 MPa, largest displacement relative to the pin pockets 0.0097 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 4.30 MPa and max principal 3.76 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 3.07 MPa and max principal 3.06 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.09, -29.62, -9.05) | (-4.09, 29.62, 9.05) | 14.97 / 22.23, 0.0204 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (5.36, -38.78, -9.05) | (-5.35, 38.78, 9.05) | 13.94 / 21.27, 0.0205 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (4.04, 32.60, 5.39) | (16.50, 0.00, 30.50) | fixed | (1.61, 0.33, 0.00) | 6.27 / 7.07, 0.0105 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-1.18, 13.60, 5.39) | (16.50, 0.00, 15.50) | fixed | (0.99, -0.53, 0.00) | 4.90 / 6.87, 0.0099 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-4.04, 32.60, 5.39) | (-16.50, 0.00, 30.50) | fixed | (-1.73, 0.31, 0.00) | 6.83 / 6.45, 0.0105 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (1.18, 13.60, 5.39) | (-16.50, 0.00, 15.50) | fixed | (-1.16, -0.59, 0.00) | 4.73 / 7.59, 0.0099 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.87, -6.19, -1.19) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (33.61, -9.54, 6.40) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-8.95, 1.56, -0.94) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-19.88, 47.10, 1.12) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.18, -1.83, -1.14) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (8.91, -2.16, 6.41) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-2.99, 0.58, -0.94) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-6.28, 16.48, 1.07) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (5.58, 7.06, 23.00) | (80.83, 58.06, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-86.29, -104.06, -52.81) · report 15.32 / 13.60 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.78, -6.16, -1.18) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-33.57, -9.76, 6.45) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (8.82, 1.64, -0.92) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (19.76, 47.19, 1.03) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.13, -1.74, -1.14) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-8.79, -2.17, 6.43) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (2.85, 0.62, -0.92) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (6.09, 16.30, 1.02) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-5.58, 7.06, 23.00) | (-80.53, 57.60, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (86.29, -103.52, 31.25) · report 19.31 / 15.01 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 855.0° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-2.48, 0.00, 25.47) | (55.42, -98.88, 4.05) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (2.48, 0.00, 20.53) | (-55.42, -98.88, -4.05) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.44, 197.75, -0.31) / (3.50, -300.40, 0.09) N·mm |
| check: journal reaction | | (-0.44, -0.00, 0.31) |

Report: von Mises 135.5 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.82, 66.22, 26.40) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.83, 65.95, -15.63) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (47.15, -33.96, -9.05) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-47.15, -33.96, -9.05) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.75, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.75, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.75, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.75, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.26, 0.00, 0.00) |
| Front | report | | von Mises 18.6 / max principal 26.1 MPa, disp 0.027 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.85, 66.77, 26.40) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.83, 66.50, -15.63) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (8.88, -6.40, -9.05) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-8.88, -6.40, -9.05) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.62, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.62, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.62, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.62, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.26, 0.00, 0.00) |
| Back | report | | von Mises 28.1 / max principal 35.1 MPa, disp 0.030 mm |

## Chartreuse 70 cl, side grip (`Chartreuse700_Side`)

- Gear angle (jaw pose) 60.40°, grip force per jaw 21.34 N (horizontal), friction coefficient needed 0.437, weight friction per pad 6.62 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -121.86, 23.65) | (20.48, -6.02, -6.62) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (11.91, -53.59, -13.40) | (182.25, -12.68), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-32.39, 59.61, 20.02) | (-106.51, -42.27), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 95A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -125.41 | -119.30 | -121.86 | 0.418 / 0.390 |
| 85A | 12.00 | -126.73 | -117.74 | -122.52 | not run / 0.700 |
| 80A | 9.35 | -127.09 | -117.32 | -122.67 | not run / 0.846 |
| 60A | 3.61 | -131.53 | -115.95 | -123.55 | not run / 1.763 |

The container force acts 0.65 mm above the pad's mid-height (z = 23.65 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 3.5e-03 N and 6 N·mm. In plane they are within 1.3 % of the four-bar statics, A (12.25, -54.20, 0.00) and C (-32.72, 60.22, -0.00) N. Report result (jaw, stress pass): von Mises 9.00 MPa, max principal 5.31 MPa, largest displacement relative to the pin pockets 0.0216 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 5.76 MPa and max principal 5.31 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 4.43 MPa and max principal 3.90 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (5.51, -39.88, -10.44) | (-5.51, 39.88, 10.44) | 17.46 / 25.91, 0.0236 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (3.87, -28.00, -10.44) | (-3.87, 28.00, 10.44) | 15.58 / 23.80, 0.0236 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (0.80, 40.68, 7.13) | (16.50, 0.00, 30.50) | fixed | (2.36, -0.34, -0.00) | 7.46 / 8.69, 0.0135 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-4.41, 14.76, 7.13) | (16.50, 0.00, 15.50) | fixed | (1.35, -1.16, 0.00) | 5.69 / 8.48, 0.0131 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-0.80, 40.68, 7.13) | (-16.50, 0.00, 30.50) | fixed | (-2.54, -0.39, 0.00) | 8.19 / 7.96, 0.0135 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (4.41, 14.76, 7.13) | (-16.50, 0.00, 15.50) | fixed | (-1.58, -1.24, 0.00) | 5.92 / 9.47, 0.0130 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.85, -6.53, -1.58) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (34.00, -8.81, 8.49) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-9.94, 1.80, -1.25) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-21.75, 53.89, 1.48) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.02, -1.14, -1.51) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (3.84, -0.12, 8.49) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-2.38, 0.53, -1.24) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-4.53, 14.33, 1.40) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.76, 5.58, 23.00) | (72.54, 68.04, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-72.65, -121.98, -56.30) · report 15.76 / 14.14 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.75, -6.51, -1.56) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-33.98, -9.06, 8.54) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (9.82, 1.90, -1.21) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (21.56, 53.96, 1.37) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (0.03, -1.01, -1.50) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-3.70, -0.11, 8.52) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (2.22, 0.58, -1.23) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (4.29, 14.07, 1.34) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.76, 5.58, 23.00) | (-72.31, 67.55, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (72.82, -121.37, 27.76) · report 20.26 / 14.19 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 660.3° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (1.76, 0.00, 19.98) | (-54.62, -98.88, 10.22) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (-1.76, 0.00, 26.02) | (54.62, -98.88, -10.22) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.12, 197.75, -0.52) / (3.69, -301.13, -0.18) N·mm |
| check: journal reaction | | (-0.12, -0.00, 0.52) |

Report: von Mises 135.6 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (4.51, 70.26, 28.15) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-4.53, 69.98, -13.88) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (47.67, -47.84, -10.44) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-47.67, -47.84, -10.44) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.62, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.62, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.62, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.62, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.26, 0.00, 0.00) |
| Front | report | | von Mises 20.1 / max principal 29.2 MPa, disp 0.030 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (4.80, 70.86, 28.15) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-4.79, 70.59, -13.88) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (0.70, -0.71, -10.44) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-0.70, -0.71, -10.44) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.75, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.75, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.75, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.75, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.26, 0.00, 0.00) |
| Back | report | | von Mises 30.1 / max principal 37.1 MPa, disp 0.034 mm |

## What to expect from FreeCAD

The macro was run for all three grips; `README.md` in this folder has the full table, FreeCAD against the report.

- **Displacements** agree: links within 0.2 %, gear arms within 3 %; the jaw (relative to the pin pockets) moves 7 to 16 % less in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat.
- **Stresses 2 mm or more from the held and loaded holes** agree: links within about 5 %, gear arms within 15 %. For the jaw, read the values that also leave out the glue line's edges (the macro prints both): von Mises −7 %, −13 %, −19 %, max principal +1 %, −34 %, −9 %.
- **Jaw stresses on the glue line:** FreeCAD mixes the aluminium and TPU elements at the nodes the two share, so the macro reads only the aluminium nodes off the glue line. The report's jaw peaks are on the glue line (7.0, 16.4, 9.0 MPa); off it, the report gives 3.1, 4.3, 5.8 MPa and FreeCAD 2.4, 5.1, 4.7 MPa (can, oil bottle, Chartreuse).
- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. FreeCAD's gear-arm peaks therefore reach 1.8 times the report's; the links, held and loaded alike in both, agree within 10 %.
- **Pad squeeze:** 12 to 20 % below the report's 3D values at mid-height; FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly.
- The worm's neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.
