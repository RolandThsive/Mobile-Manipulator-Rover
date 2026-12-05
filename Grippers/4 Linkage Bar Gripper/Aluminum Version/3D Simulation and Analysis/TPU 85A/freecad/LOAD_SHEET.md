# FreeCAD FEM load sheet: Gripper V5d6 (N20), Aluminium Version, side grips

Every analysed part of the 3D FEA in `../README.md` (section 4), set up for FreeCAD FEM (CalculiX) with the loads of the three side grips:
a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle, TPU 85A pads glued to the jaws, the 60 RPM N20 at its 3.0 kg·cm stall torque.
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

- Gear angle (jaw pose) 53.89°, grip force per jaw 17.72 N (horizontal), friction coefficient needed 0.250, weight friction per pad 1.93 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -122.41, 23.23) | (17.23, -4.12, -1.93) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (6.44, -51.85, -3.69) | (51.45, -1.43), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-23.68, 55.97, 5.62) | (-37.27, -11.25), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 85A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -124.64 | -119.96 | -121.69 | not run / 0.368 |
| 85A | 12.00 | -126.25 | -118.76 | -122.41 | 0.709 / 0.673 |
| 80A | 9.35 | -126.67 | -118.22 | -122.64 | not run / 0.813 |
| 60A | 3.61 | -129.43 | -116.73 | -123.29 | not run / 1.719 |

The container force acts 0.23 mm above the pad's mid-height (z = 23.23 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 5.0e-04 N and 2 N·mm. In plane they are within 0.8 % of the four-bar statics, A (6.61, -52.25, 0.00) and C (-23.85, 56.37, -0.00) N. Report result (jaw, stress pass): von Mises 5.85 MPa, max principal 3.39 MPa, largest displacement relative to the pin pockets 0.0135 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 3.11 MPa and max principal 2.78 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 2.51 MPa and max principal 2.32 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.48, -32.42, -2.97) | (-4.48, 32.42, 2.97) | 5.66 / 8.37, 0.0067 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (3.90, -28.21, -2.97) | (-3.90, 28.21, 2.97) | 5.03 / 7.65, 0.0067 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (-0.48, 30.09, 2.00) | (16.50, 0.00, 30.50) | fixed | (2.00, -0.62, -0.00) | 4.04 / 3.24, 0.0044 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-1.15, 22.55, 2.00) | (16.50, 0.00, 15.50) | fixed | (1.58, -0.65, -0.00) | 4.33 / 3.57, 0.0040 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (0.48, 30.09, 2.00) | (-16.50, 0.00, 30.50) | fixed | (-2.04, -0.55, 0.00) | 4.43 / 3.10, 0.0044 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (1.15, 22.55, 2.00) | (-16.50, 0.00, 15.50) | fixed | (-1.67, -0.66, -0.00) | 3.25 / 3.70, 0.0040 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.54, -4.54, -0.44) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (23.29, -5.84, 2.33) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-7.12, 1.34, -0.32) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-15.19, 38.51, 0.42) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.33, -3.18, -0.43) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (16.11, -3.91, 2.37) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-5.08, 0.96, -0.37) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-10.94, 28.03, 0.43) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.20, 4.21, 23.00) | (64.33, 75.69, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-66.27, -127.06, -46.03) · report 15.55 / 13.19 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.48, -4.49, -0.44) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-23.19, -5.99, 2.41) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (6.93, 1.37, -0.35) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (15.18, 38.66, 0.38) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.28, -3.13, -0.42) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-15.99, -3.98, 2.38) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (4.96, 1.02, -0.33) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (10.79, 27.97, 0.38) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.20, 4.21, 23.00) | (-64.21, 75.36, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (66.28, -126.79, 38.03) · report 20.37 / 17.23 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 491.2° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-2.31, 0.00, 25.63) | (55.57, -98.88, 0.32) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (2.31, 0.00, 20.37) | (-55.57, -98.88, -0.32) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (-0.10, 197.75, -0.77) / (4.74, -300.04, -1.89) N·mm |
| check: journal reaction | | (0.10, -0.00, 0.77) |

Report: von Mises 135.6 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (8.78, 70.81, 23.01) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-8.80, 70.62, -19.02) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (23.89, -32.43, -2.97) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-23.89, -32.43, -2.97) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.74, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.74, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.74, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.74, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.26, 0.00, 0.00) |
| Front | report | | von Mises 11.3 / max principal 12.0 MPa, disp 0.010 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (8.98, 70.90, 23.01) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-8.96, 70.74, -19.02) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (12.41, -16.85, -2.97) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-12.41, -16.85, -2.97) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.62, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.62, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.62, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.62, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.26, 0.00, 0.00) |
| Back | report | | von Mises 18.8 / max principal 22.3 MPa, disp 0.014 mm |

## 1 L Marasca olive-oil bottle, side grip (`OliveOil1L_Side`)

- Gear angle (jaw pose) 67.35°, grip force per jaw 32.72 N (horizontal), friction coefficient needed 0.437, weight friction per pad 7.33 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -91.04, 23.77) | (30.94, -10.63, -7.33) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (7.61, -45.17, -9.40) | (126.05, -7.71), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-38.53, 55.80, 16.73) | (2.35, 17.40), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 85A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -92.46 | -89.58 | -90.71 | not run / 0.504 |
| 85A | 12.00 | -94.67 | -89.22 | -91.04 | 1.228 / 0.957 |
| 80A | 9.35 | -95.09 | -89.22 | -91.28 | not run / 1.163 |
| 60A | 3.61 | -98.81 | -89.22 | -92.45 | not run / 2.343 |

The container force acts 0.77 mm above the pad's mid-height (z = 23.77 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 2.6e-02 N and 12 N·mm. In plane they are within 1.1 % of the four-bar statics, A (7.87, -45.59, 0.00) and C (-38.82, 56.22, -0.00) N. Report result (jaw, stress pass): von Mises 15.33 MPa, max principal 7.72 MPa, largest displacement relative to the pin pockets 0.0096 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 4.27 MPa and max principal 3.74 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 3.05 MPa and max principal 3.03 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.07, -29.48, -9.11) | (-4.07, 29.48, 9.11) | 15.05 / 22.35, 0.0206 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (5.28, -38.20, -9.11) | (-5.27, 38.20, 9.11) | 14.00 / 21.37, 0.0206 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (3.88, 32.78, 5.45) | (16.50, 0.00, 30.50) | fixed | (1.63, 0.30, 0.00) | 6.29 / 7.12, 0.0106 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-0.98, 13.39, 5.45) | (16.50, 0.00, 15.50) | fixed | (0.95, -0.49, 0.00) | 4.94 / 6.96, 0.0100 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-3.88, 32.78, 5.45) | (-16.50, 0.00, 30.50) | fixed | (-1.76, 0.28, 0.00) | 6.85 / 6.49, 0.0106 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (0.98, 13.39, 5.45) | (-16.50, 0.00, 15.50) | fixed | (-1.13, -0.55, 0.00) | 4.79 / 7.69, 0.0100 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.87, -6.17, -1.21) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (33.44, -9.45, 6.47) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-8.94, 1.56, -0.95) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-19.85, 47.14, 1.13) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.18, -1.86, -1.15) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (9.11, -2.26, 6.47) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-3.00, 0.58, -0.95) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-6.32, 16.44, 1.08) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (5.52, 6.96, 23.00) | (80.28, 58.80, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-85.76, -104.78, -52.92) · report 16.03 / 13.80 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.78, -6.14, -1.20) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-33.40, -9.67, 6.52) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (8.81, 1.64, -0.93) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (19.73, 47.22, 1.04) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.14, -1.76, -1.15) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-8.99, -2.27, 6.50) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (2.86, 0.62, -0.93) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (6.12, 16.26, 1.03) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-5.52, 6.96, 23.00) | (-80.15, 58.59, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (85.93, -104.49, 31.14) · report 19.16 / 14.79 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 841.2° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-1.81, 0.00, 26.00) | (54.78, -98.88, -9.35) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (1.81, 0.00, 20.00) | (-54.78, -98.88, 9.35) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.22, 197.75, -0.59) / (4.47, -300.00, -0.01) N·mm |
| check: journal reaction | | (-0.22, -0.00, 0.59) |

Report: von Mises 135.4 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (7.01, 66.33, 26.46) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-7.02, 66.20, -15.57) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (46.70, -34.45, -9.11) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-46.70, -34.45, -9.11) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.76, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.76, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.76, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.76, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.31, 0.00, 0.00) |
| Front | report | | von Mises 18.7 / max principal 26.2 MPa, disp 0.027 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (7.08, 66.86, 26.46) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-7.07, 66.74, -15.57) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (8.28, -6.12, -9.11) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-8.28, -6.12, -9.11) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.60, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.60, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.60, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.60, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.31, 0.00, 0.00) |
| Back | report | | von Mises 28.2 / max principal 35.2 MPa, disp 0.031 mm |

## Chartreuse 70 cl, side grip (`Chartreuse700_Side`)

- Gear angle (jaw pose) 60.13°, grip force per jaw 21.09 N (horizontal), friction coefficient needed 0.426, weight friction per pad 6.62 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -122.52, 23.72) | (20.25, -5.91, -6.62) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (11.82, -53.66, -13.44) | (182.54, -13.62), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-32.06, 59.57, 20.06) | (-110.04, -43.87), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 85A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -125.41 | -119.30 | -121.86 | not run / 0.390 |
| 85A | 12.00 | -126.73 | -117.74 | -122.52 | 0.752 / 0.700 |
| 80A | 9.35 | -127.09 | -117.32 | -122.67 | not run / 0.846 |
| 60A | 3.61 | -131.53 | -115.95 | -123.55 | not run / 1.763 |

The container force acts 0.72 mm above the pad's mid-height (z = 23.72 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 4.3e-03 N and 7 N·mm. In plane they are within 1.3 % of the four-bar statics, A (12.15, -54.29, 0.00) and C (-32.41, 60.20, -0.00) N. Report result (jaw, stress pass): von Mises 7.49 MPa, max principal 5.32 MPa, largest displacement relative to the pin pockets 0.0219 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 5.77 MPa and max principal 5.32 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 4.46 MPa and max principal 3.93 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (5.53, -40.03, -10.48) | (-5.53, 40.03, 10.48) | 17.53 / 26.02, 0.0237 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (3.83, -27.70, -10.48) | (-3.82, 27.70, 10.48) | 15.63 / 23.88, 0.0237 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (0.76, 40.81, 7.18) | (16.50, 0.00, 30.50) | fixed | (2.37, -0.35, -0.00) | 7.49 / 8.73, 0.0136 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-4.41, 14.71, 7.18) | (16.50, 0.00, 15.50) | fixed | (1.34, -1.16, 0.00) | 5.71 / 8.52, 0.0131 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-0.76, 40.81, 7.18) | (-16.50, 0.00, 30.50) | fixed | (-2.55, -0.40, -0.00) | 8.22 / 7.99, 0.0136 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (4.41, 14.71, 7.18) | (-16.50, 0.00, 15.50) | fixed | (-1.57, -1.24, 0.00) | 5.96 / 9.52, 0.0131 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.85, -6.54, -1.59) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (34.02, -8.81, 8.54) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-9.96, 1.80, -1.26) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-21.78, 54.00, 1.48) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.02, -1.13, -1.52) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (3.79, -0.11, 8.54) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-2.37, 0.53, -1.25) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-4.50, 14.26, 1.41) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.73, 5.52, 23.00) | (72.33, 68.59, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-72.40, -122.60, -56.38) · report 15.76 / 14.03 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.75, -6.51, -1.57) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-34.00, -9.06, 8.59) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (9.84, 1.91, -1.22) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (21.59, 54.07, 1.38) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (0.03, -1.00, -1.51) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-3.66, -0.10, 8.57) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (2.21, 0.57, -1.23) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (4.26, 14.00, 1.35) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.73, 5.52, 23.00) | (-72.00, 67.89, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (72.47, -121.77, 27.68) · report 20.59 / 14.37 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 653.4° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (1.39, 0.00, 19.79) | (-53.01, -98.88, 16.68) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (-1.39, 0.00, 26.21) | (53.01, -98.88, -16.68) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (-0.13, 197.75, -0.55) / (3.25, -299.39, -1.38) N·mm |
| check: journal reaction | | (0.13, -0.00, 0.55) |

Report: von Mises 135.1 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (4.58, 70.46, 28.19) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-4.60, 70.07, -13.84) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (47.50, -48.23, -10.48) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-47.50, -48.23, -10.48) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.62, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.62, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.62, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.62, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.23, 0.00, 0.00) |
| Front | report | | von Mises 20.2 / max principal 29.3 MPa, disp 0.031 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (4.89, 71.07, 28.19) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-4.87, 70.68, -13.84) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (0.47, -0.48, -10.48) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-0.47, -0.48, -10.48) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.73, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.73, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.73, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.73, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.23, 0.00, 0.00) |
| Back | report | | von Mises 30.2 / max principal 37.2 MPa, disp 0.034 mm |

## What to expect from FreeCAD

The macro was run for all three grips; `README.md` in this folder has the full table, FreeCAD against the report.

- **Displacements** agree: links within 0.1 %, gear arms within 3 %; the jaw (relative to the pin pockets) moves 7 to 16 % less in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat.
- **Stresses 2 mm or more from the held and loaded holes** agree: links within about 5 %, gear arms within 15 %. For the jaw, read the values that also leave out the glue line's edges (the macro prints both): von Mises −7 %, +2 %, −19 %, max principal +1 %, −31 %, −9 %.
- **Jaw stresses on the glue line:** FreeCAD mixes the aluminium and TPU elements at the nodes the two share, so the macro reads only the aluminium nodes off the glue line. The report's jaw peaks are on the glue line (5.8, 15.3, 7.5 MPa); off it, the report gives 3.1, 4.3, 5.8 MPa and FreeCAD 2.4, 3.9, 4.8 MPa (can, oil bottle, Chartreuse).
- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. FreeCAD's gear-arm peaks therefore reach 1.8 times the report's; the links, held and loaded alike in both, agree within 8 %.
- **Pad squeeze:** 20 to 26 % below the report's 3D values at mid-height; FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly.
- The worm's neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.
