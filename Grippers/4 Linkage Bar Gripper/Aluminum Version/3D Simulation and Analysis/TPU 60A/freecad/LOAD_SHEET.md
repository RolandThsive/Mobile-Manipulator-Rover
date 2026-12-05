# FreeCAD FEM load sheet: Gripper V5d6 (N20), Aluminium Version, side grips

Every analysed part of the 3D FEA in `../README.md` (section 4), set up for FreeCAD FEM (CalculiX) with the loads of the three side grips:
a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle, TPU 60A pads glued to the jaws, the 60 RPM N20 at its 3.0 kg·cm stall torque.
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

- Gear angle (jaw pose) 53.12°, grip force per jaw 17.24 N (horizontal), friction coefficient needed 0.222, weight friction per pad 1.93 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -123.29, 23.27) | (16.80, -3.90, -1.93) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (6.00, -51.74, -3.62) | (50.85, -1.10), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-22.79, 55.64, 5.55) | (-40.78, -11.15), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 60A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -124.64 | -119.96 | -121.69 | not run / 0.368 |
| 85A | 12.00 | -126.25 | -118.76 | -122.41 | not run / 0.673 |
| 80A | 9.35 | -126.67 | -118.22 | -122.64 | not run / 0.813 |
| 60A | 3.61 | -129.43 | -116.73 | -123.29 | 1.808 / 1.719 |

The container force acts 0.27 mm above the pad's mid-height (z = 23.27 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 6.0e-04 N and 2 N·mm. In plane they are within 0.9 % of the four-bar statics, A (6.19, -52.20, 0.00) and C (-22.98, 56.10, -0.00) N. Report result (jaw, stress pass): von Mises 4.48 MPa, max principal 2.75 MPa, largest displacement relative to the pin pockets 0.0136 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 3.08 MPa and max principal 2.75 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 2.50 MPa and max principal 2.32 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.46, -32.27, -2.97) | (-4.46, 32.27, 2.97) | 5.66 / 8.37, 0.0067 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (3.84, -27.78, -2.97) | (-3.84, 27.78, 2.97) | 5.01 / 7.64, 0.0067 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (-0.50, 30.07, 2.00) | (16.50, 0.00, 30.50) | fixed | (2.00, -0.62, -0.00) | 4.03 / 3.24, 0.0044 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-1.06, 22.47, 2.00) | (16.50, 0.00, 15.50) | fixed | (1.56, -0.63, -0.00) | 4.33 / 3.58, 0.0040 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (0.50, 30.07, 2.00) | (-16.50, 0.00, 30.50) | fixed | (-2.04, -0.55, 0.00) | 4.42 / 3.09, 0.0044 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (1.06, 22.47, 2.00) | (-16.50, 0.00, 15.50) | fixed | (-1.65, -0.65, -0.00) | 3.25 / 3.71, 0.0040 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.54, -4.53, -0.44) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (23.23, -5.82, 2.33) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-7.10, 1.34, -0.32) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-15.16, 38.46, 0.42) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.34, -3.19, -0.43) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (16.21, -3.96, 2.37) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-5.09, 0.96, -0.37) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-10.96, 28.04, 0.43) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.14, 4.04, 23.00) | (63.32, 76.60, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-65.32, -127.89, -46.03) · report 16.15 / 13.50 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.48, -4.48, -0.44) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-23.13, -5.97, 2.41) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (6.92, 1.37, -0.35) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (15.15, 38.60, 0.38) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.28, -3.15, -0.42) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-16.10, -4.03, 2.38) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (4.97, 1.02, -0.33) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (10.82, 27.98, 0.38) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.14, 4.04, 23.00) | (-63.30, 76.54, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (65.43, -127.89, 38.03) · report 18.70 / 16.82 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 471.2° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-1.26, 0.00, 26.26) | (52.33, -98.88, -18.70) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (1.26, 0.00, 19.74) | (-52.33, -98.88, 18.70) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (-0.18, 197.75, -0.47) / (2.91, -301.53, -1.72) N·mm |
| check: journal reaction | | (0.18, -0.00, 0.47) |

Report: von Mises 135.8 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (9.15, 70.93, 23.02) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-9.17, 70.89, -19.01) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (23.18, -32.68, -2.97) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-23.18, -32.68, -2.97) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.74, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.74, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.74, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.74, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.19, 0.00, 0.00) |
| Front | report | | von Mises 11.3 / max principal 12.0 MPa, disp 0.010 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (9.37, 71.01, 23.02) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-9.35, 71.00, -19.01) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (11.89, -16.77, -2.97) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-11.89, -16.77, -2.97) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.65, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.65, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.65, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.65, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.19, 0.00, 0.00) |
| Back | report | | von Mises 18.9 / max principal 22.3 MPa, disp 0.014 mm |

## 1 L Marasca olive-oil bottle, side grip (`OliveOil1L_Side`)

- Gear angle (jaw pose) 65.75°, grip force per jaw 30.80 N (horizontal), friction coefficient needed 0.334, weight friction per pad 7.33 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -92.45, 23.86) | (29.22, -9.73, -7.33) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (6.76, -45.20, -9.58) | (128.78, -7.25), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-35.95, 54.92, 16.90) | (-5.13, 11.69), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 60A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -92.46 | -89.58 | -90.71 | not run / 0.504 |
| 85A | 12.00 | -94.67 | -89.22 | -91.04 | not run / 0.957 |
| 80A | 9.35 | -95.09 | -89.22 | -91.28 | not run / 1.163 |
| 60A | 3.61 | -98.81 | -89.22 | -92.45 | 3.379 / 2.343 |

The container force acts 0.86 mm above the pad's mid-height (z = 23.86 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 3.3e-02 N and 14 N·mm. In plane they are within 1.5 % of the four-bar statics, A (7.12, -45.80, 0.00) and C (-36.34, 55.52, -0.00) N. Report result (jaw, stress pass): von Mises 11.95 MPa, max principal 6.03 MPa, largest displacement relative to the pin pockets 0.0096 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 4.23 MPa and max principal 3.73 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 3.04 MPa and max principal 2.97 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.01, -29.03, -9.24) | (-4.01, 29.03, 9.24) | 15.24 / 22.64, 0.0209 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (5.07, -36.70, -9.24) | (-5.07, 36.70, 9.24) | 14.14 / 21.60, 0.0209 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (3.72, 33.13, 5.58) | (16.50, 0.00, 30.50) | fixed | (1.66, 0.27, 0.00) | 6.38 / 7.24, 0.0108 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-0.89, 13.13, 5.58) | (16.50, 0.00, 15.50) | fixed | (0.93, -0.47, 0.00) | 4.99 / 7.11, 0.0102 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-3.72, 33.13, 5.58) | (-16.50, 0.00, 30.50) | fixed | (-1.79, 0.24, 0.00) | 6.94 / 6.60, 0.0108 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (0.89, 13.13, 5.58) | (-16.50, 0.00, 15.50) | fixed | (-1.10, -0.53, 0.00) | 4.90 / 7.86, 0.0102 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.86, -6.18, -1.24) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (33.42, -9.40, 6.63) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-8.98, 1.57, -0.97) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-19.92, 47.41, 1.16) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.19, -1.85, -1.18) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (9.08, -2.28, 6.63) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-2.97, 0.57, -0.98) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-6.25, 16.21, 1.10) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (5.33, 6.65, 23.00) | (78.80, 61.37, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-84.22, -107.42, -53.19) · report 17.73 / 13.17 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.77, -6.15, -1.22) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-33.38, -9.63, 6.68) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (8.85, 1.65, -0.95) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (19.79, 47.49, 1.07) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.14, -1.75, -1.18) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-8.96, -2.29, 6.66) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (2.82, 0.61, -0.95) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (6.05, 16.03, 1.05) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-5.33, 6.65, 23.00) | (-78.83, 61.41, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (84.56, -107.38, 30.87) · report 19.96 / 14.47 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 799.4° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (0.65, 0.00, 26.44) | (34.61, -98.88, -43.48) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (-0.65, 0.00, 19.56) | (-34.61, -98.88, 43.48) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.03, 197.75, -0.14) / (1.16, -299.22, 1.44) N·mm |
| check: journal reaction | | (-0.03, -0.00, 0.14) |

Report: von Mises 134.3 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (7.50, 66.86, 26.59) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-7.52, 66.88, -15.43) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (45.23, -35.84, -9.24) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-45.23, -35.84, -9.24) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.69, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.69, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.69, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.69, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.06, 0.00, 0.00) |
| Front | report | | von Mises 18.8 / max principal 26.5 MPa, disp 0.027 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (7.63, 67.38, 26.59) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-7.62, 67.40, -15.43) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (6.77, -5.37, -9.24) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-6.77, -5.37, -9.24) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.66, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.66, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.66, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.66, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.06, 0.00, 0.00) |
| Back | report | | von Mises 28.5 / max principal 35.5 MPa, disp 0.031 mm |

## Chartreuse 70 cl, side grip (`Chartreuse700_Side`)

- Gear angle (jaw pose) 59.24°, grip force per jaw 20.44 N (horizontal), friction coefficient needed 0.411, weight friction per pad 6.62 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) glued on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then join pad and jaw as if glued (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm): the pad wraps the finger, so they share its front wall, back wall, rounded end and top and bottom faces, 1941 mm². Give the TPU material the pad solids and leave the aluminium material without a reference: it then takes every other element. (Picking the jaw solid for the aluminium also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (0.00, -123.55, 23.82) | (19.65, -5.60, -6.62) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (11.28, -53.78, -13.18) | (180.68, -12.22), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-30.93, 59.38, 19.80) | (-123.98, -43.37), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 60A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -125.41 | -119.30 | -121.86 | not run / 0.390 |
| 85A | 12.00 | -126.73 | -117.74 | -122.52 | not run / 0.700 |
| 80A | 9.35 | -127.09 | -117.32 | -122.67 | not run / 0.846 |
| 60A | 3.61 | -131.53 | -115.95 | -123.55 | 1.884 / 1.763 |

The container force acts 0.82 mm above the pad's mid-height (z = 23.82 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its glued pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 2.7e-03 N and 7 N·mm. In plane they are within 1.0 % of the four-bar statics, A (11.54, -54.28, 0.00) and C (-31.20, 59.88, -0.00) N. Report result (jaw, stress pass): von Mises 5.70 MPa, max principal 5.29 MPa, largest displacement relative to the pin pockets 0.0221 mm. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the macro therefore reads only the aluminium nodes off the glue line, and the report's values taken the same way are: von Mises 5.70 MPa and max principal 5.29 MPa; 2 mm or more from the pin seats and 1 mm or more from the glue line's edges, von Mises 4.45 MPa and max principal 3.92 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (5.55, -40.16, -10.51) | (-5.54, 40.16, 10.51) | 17.56 / 26.07, 0.0237 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (3.69, -26.72, -10.51) | (-3.69, 26.72, 10.51) | 15.63 / 23.88, 0.0237 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (0.51, 40.90, 7.20) | (16.50, 0.00, 30.50) | fixed | (2.40, -0.40, -0.00) | 7.48 / 8.73, 0.0137 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-4.06, 14.49, 7.20) | (16.50, 0.00, 15.50) | fixed | (1.30, -1.09, 0.00) | 5.75 / 8.58, 0.0132 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-0.51, 40.90, 7.20) | (-16.50, 0.00, 30.50) | fixed | (-2.58, -0.45, 0.00) | 8.21 / 7.99, 0.0136 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (4.06, 14.49, 7.20) | (-16.50, 0.00, 15.50) | fixed | (-1.53, -1.17, 0.00) | 6.00 / 9.58, 0.0131 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.83, -6.49, -1.59) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (33.63, -8.65, 8.57) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-9.90, 1.80, -1.26) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-21.65, 53.83, 1.49) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.03, -1.19, -1.52) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (4.26, -0.32, 8.56) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-2.42, 0.53, -1.25) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-4.64, 14.37, 1.41) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.65, 5.34, 23.00) | (71.36, 69.95, 42.03) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-71.51, -123.84, -56.43) · report 15.70 / 13.75 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.73, -6.46, -1.57) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-33.61, -8.90, 8.61) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (9.79, 1.90, -1.22) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (21.46, 53.90, 1.38) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (0.01, -1.06, -1.52) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-4.12, -0.30, 8.60) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (2.25, 0.58, -1.24) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (4.40, 14.11, 1.36) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.65, 5.34, 23.00) | (-71.03, 69.21, -42.03) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (71.58, -122.97, 27.63) · report 20.80 / 14.42 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 630.2° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (0.02, 0.00, 19.50) | (-42.19, -98.88, 36.17) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (-0.02, 0.00, 26.50) | (42.19, -98.88, -36.17) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.48, 197.75, -0.49) / (4.83, -299.28, 2.94) N·mm |
| check: journal reaction | | (-0.48, -0.00, 0.49) |

Report: von Mises 134.8 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.00, 70.78, 28.21) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.02, 70.37, -13.82) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (46.49, -49.13, -10.51) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-46.49, -49.13, -10.51) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.61, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.61, -24.72, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.61, -24.72, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.61, -24.72, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.24, 0.00, 0.00) |
| Front | report | | von Mises 20.3 / max principal 29.4 MPa, disp 0.031 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.37, 71.34, 28.21) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.36, 70.94, -13.82) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (-0.08, 0.08, -10.51) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (0.08, 0.08, -10.51) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.73, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.73, -24.72, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.73, -24.72, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.73, -24.72, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.24, 0.00, 0.00) |
| Back | report | | von Mises 30.4 / max principal 37.3 MPa, disp 0.034 mm |

## What to expect from FreeCAD

The macro was run for all three grips; `README.md` in this folder has the full table, FreeCAD against the report.

- **Displacements** agree: links within 0.1 %, gear arms within 3 %; the jaw (relative to the pin pockets) moves 7 to 16 % less in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat.
- **Stresses 2 mm or more from the held and loaded holes** agree: links within about 4 %, gear arms within 15 %. For the jaw, read the values that also leave out the glue line's edges (the macro prints both): von Mises −6 %, +24 %, −19 %, max principal +1 %, −14 %, −8 %.
- **Jaw stresses on the glue line:** FreeCAD mixes the aluminium and TPU elements at the nodes the two share, so the macro reads only the aluminium nodes off the glue line. The report's jaw peaks for the can and the oil bottle are on the glue line (4.5, 11.9 MPa); off it, the report gives 3.1, 4.2, 5.7 MPa and FreeCAD 2.4, 3.8, 4.8 MPa (can, oil bottle, Chartreuse).
- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. FreeCAD's gear-arm peaks therefore reach 1.8 times the report's; the links, held and loaded alike in both, agree within 8 %.
- **Pad squeeze:** 20 to 46 % below the report's 3D values at mid-height; FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly.
- The worm's neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.
