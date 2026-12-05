# FreeCAD FEM load sheet: Gripper V5d6 (N20), side grips

Every analysed part of the 3D FEA in `../README.md` (section 4), set up for FreeCAD FEM (CalculiX) with the loads of the three side grips:
a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle, TPU 85A pads, the 60 RPM N20 current-limited to 2.2 kg·cm.
`GripperV5d6_FEM.FCMacro` builds the jaw, link and gear-arm analyses from these numbers automatically; the tables below are for checking it and for setting up the other parts by hand.

## Conventions

- **Coordinates:** the part STEP files in `CAD/Step Files/Parts` are already in the gripper frame, closed pose: x across the jaws, y along the gripper with the jaws toward −y, z through the plates (mid-plane z = 23). Every point and vector below is in that frame, so you can import the STEP file and type the numbers in as they are.
  - Exception: there is one `Link_R.step`, placed as the front link (z 28 to 33). For the back link, move a copy 15 mm down (z 13 to 18); the back-link numbers below are for that moved copy.
- **Units:** mm, N, N·mm, MPa. In FreeCAD type the unit with each value (`12.5 N`, `150 N*mm`); a bare number is read in FreeCAD's internal units.
- **Signs:** every force and moment is the load ON the part, applied at the point given.
- **Materials:** PETG (100 % infill) E = 2000 MPa, Poisson 0.38, 1270 kg/m³. TPU pad: E = 26 MPa (95A), 12 MPa (85A), 9.35 MPa (80A), 3.61 MPa (60A), Poisson 0.47.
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

- Gear angle (jaw pose) 53.87°, grip force per jaw 12.98 N (horizontal), friction coefficient needed 0.269, weight friction per pad 1.93 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -122.47, 23.46) | (12.63, -3.02, -1.93) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (4.72, -38.02, -3.69) | (51.28, -1.77), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-17.34, 41.04, 5.63) | (-37.05, -11.02), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 85A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -124.76 | -119.84 | -121.73 | 0.417 / 0.386 |
| 85A | 12.00 | -126.31 | -118.64 | -122.47 | 0.757 / 0.703 |
| 80A | 9.35 | -126.73 | -118.16 | -122.69 | not run / 0.849 |
| 60A | 3.61 | -130.21 | -116.67 | -123.39 | 1.929 / 1.797 |

The container force acts 0.46 mm above the pad's mid-height (z = 23.46 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 1.8e-03 N and 0 N·mm. In plane they are within 0.9 % of the four-bar statics, A (4.84, -38.32, 0.00) and C (-17.47, 41.34, -0.00) N. Report result (jaw, stress pass): von Mises 2.51 MPa, max principal 2.24 MPa, largest displacement relative to the pin pockets 0.358 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 2.01 MPa and max principal 1.80 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (3.36, -24.34, -2.95) | (-3.36, 24.34, 2.95) | 5.50 / 8.84, 0.229 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (2.78, -20.11, -2.95) | (-2.78, 20.11, 2.95) | 4.78 / 8.07, 0.228 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (-0.23, 23.01, 1.98) | (16.50, 0.00, 30.50) | fixed | (1.52, -0.41, 0.00) | 3.23 / 2.99, 0.141 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-0.97, 15.59, 1.98) | (16.50, 0.00, 15.50) | fixed | (1.10, -0.47, -0.00) | 3.22 / 3.33, 0.130 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (0.23, 23.01, 1.98) | (-16.50, 0.00, 30.50) | fixed | (-1.56, -0.37, -0.00) | 3.50 / 2.74, 0.141 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (0.97, 15.59, 1.98) | (-16.50, 0.00, 15.50) | fixed | (-1.19, -0.49, -0.00) | 2.49 / 3.57, 0.130 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.42, -3.50, -0.42) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (17.96, -4.66, 2.33) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-5.51, 1.05, -0.32) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-11.59, 29.71, 0.39) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.23, -2.17, -0.41) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (10.73, -2.68, 2.33) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-3.48, 0.67, -0.34) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-7.34, 19.30, 0.40) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.20, 4.20, 23.00) | (47.17, 55.57, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-48.59, -93.30, -34.78) · report 11.38 / 9.82 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.37, -3.47, -0.42) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-17.90, -4.79, 2.39) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (5.38, 1.09, -0.34) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (11.55, 29.81, 0.35) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.18, -2.12, -0.41) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-10.64, -2.73, 2.35) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (3.40, 0.72, -0.31) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (7.20, 19.23, 0.35) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.20, 4.20, 23.00) | (-47.08, 55.32, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (48.63, -93.07, 26.86) · report 14.79 / 12.88 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 490.6° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-2.28, 0.00, 25.66) | (40.75, -72.51, -0.17) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (2.28, 0.00, 20.34) | (-40.75, -72.51, 0.17) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.02, 145.02, -0.54) / (3.98, -219.17, -0.68) N·mm |
| check: journal reaction | | (-0.02, -0.00, 0.54) |

Report: von Mises 98.5 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.42, 51.94, 17.39) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.44, 51.80, -13.43) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (19.01, -25.82, -2.95) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-19.01, -25.82, -2.95) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.01, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.01, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.01, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.01, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.21, 0.00, 0.00) |
| Front | report | | von Mises 8.9 / max principal 11.8 MPa, disp 0.39 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.62, 52.04, 17.39) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.60, 51.92, -13.43) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (7.59, -10.32, -2.95) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-7.59, -10.32, -2.95) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-1.90, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-1.90, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-1.90, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-1.90, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.21, 0.00, 0.00) |
| Back | report | | von Mises 14.9 / max principal 17.5 MPa, disp 0.40 mm |

## 1 L Marasca olive-oil bottle, side grip (`OliveOil1L_Side`)

- Gear angle (jaw pose) 67.30°, grip force per jaw 23.95 N (horizontal), friction coefficient needed 0.485, weight friction per pad 7.33 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -91.09, 24.50) | (22.65, -7.78, -7.33) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (5.56, -33.15, -9.44) | (125.61, -8.92), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-28.21, 40.93, 16.77) | (3.50, 18.36), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 85A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -92.70 | -89.52 | -90.70 | 0.660 / 0.531 |
| 85A | 12.00 | -94.79 | -89.22 | -91.09 | 1.274 / 1.001 |
| 80A | 9.35 | -95.21 | -89.22 | -91.33 | not run / 1.215 |
| 60A | 3.61 | -99.11 | -89.22 | -92.56 | 3.498 / 2.434 |

The container force acts 1.50 mm above the pad's mid-height (z = 24.50 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 3.6e-03 N and 2 N·mm. In plane they are within 1.0 % of the four-bar statics, A (5.76, -33.44, 0.00) and C (-28.41, 41.21, -0.00) N. Report result (jaw, stress pass): von Mises 9.16 MPa, max principal 6.33 MPa, largest displacement relative to the pin pockets 0.280 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 2.81 MPa and max principal 2.48 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (2.84, -20.56, -8.97) | (-2.84, 20.56, 8.97) | 14.85 / 23.98, 0.693 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (4.01, -29.03, -8.97) | (-4.01, 29.03, 8.97) | 13.52 / 22.95, 0.694 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (3.51, 26.27, 5.31) | (16.50, 0.00, 30.50) | fixed | (1.25, 0.38, 0.00) | 5.51 / 6.79, 0.348 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-1.39, 7.59, 5.31) | (16.50, 0.00, 15.50) | fixed | (0.59, -0.42, 0.00) | 4.09 / 6.84, 0.332 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-3.51, 26.27, 5.31) | (-16.50, 0.00, 30.50) | fixed | (-1.38, 0.32, -0.00) | 5.89 / 6.29, 0.347 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (1.39, 7.59, 5.31) | (-16.50, 0.00, 15.50) | fixed | (-0.77, -0.50, 0.00) | 4.31 / 7.65, 0.332 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.72, -5.05, -1.14) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (27.48, -7.91, 6.32) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-7.31, 1.29, -0.91) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-16.13, 38.32, 1.04) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.07, -0.87, -1.09) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (3.55, -0.80, 6.29) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-1.50, 0.31, -0.88) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-2.94, 8.53, 0.99) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (5.51, 6.95, 23.00) | (58.89, 43.26, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-62.84, -77.08, -41.44) · report 11.95 / 10.29 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.63, -5.03, -1.13) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-27.48, -8.12, 6.34) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (7.24, 1.38, -0.87) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (15.98, 38.36, 0.96) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.03, -0.78, -1.09) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-3.45, -0.80, 6.33) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (1.38, 0.34, -0.87) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (2.73, 8.32, 0.94) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-5.51, 6.95, 23.00) | (-58.77, 43.08, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (63.04, -76.77, 20.20) · report 14.02 / 11.03 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 839.8° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-1.74, 0.00, 26.04) | (40.00, -72.51, -7.79) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (1.74, 0.00, 19.96) | (-40.00, -72.51, 7.79) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.16, 145.02, -0.47) / (3.78, -221.97, 0.52) N·mm |
| check: journal reaction | | (-0.16, -0.00, 0.47) |

Report: von Mises 99.2 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.14, 48.63, 20.72) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.16, 48.52, -10.10) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (39.05, -28.87, -8.97) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-39.05, -28.87, -8.97) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.04, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.04, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.04, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.04, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.24, 0.00, 0.00) |
| Front | report | | von Mises 17.5 / max principal 25.0 MPa, disp 0.99 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.21, 49.16, 20.72) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.20, 49.05, -10.10) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (1.20, -0.89, -8.97) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-1.20, -0.89, -8.97) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-1.92, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.24, 0.00, 0.00) |
| Back | report | | von Mises 24.7 / max principal 31.9 MPa, disp 1.01 mm |

## Chartreuse 70 cl, side grip (`Chartreuse700_Side`)

- Gear angle (jaw pose) 60.10°, grip force per jaw 15.45 N (horizontal), friction coefficient needed 0.521, weight friction per pad 6.62 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -122.56, 24.43) | (14.84, -4.33, -6.62) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (8.65, -39.35, -13.46) | (182.03, -14.81), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-23.49, 43.68, 20.08) | (-109.39, -42.95), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 85A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -125.53 | -119.24 | -121.91 | 0.450 / 0.407 |
| 85A | 12.00 | -126.79 | -117.62 | -122.56 | 0.806 / 0.731 |
| 80A | 9.35 | -127.15 | -117.20 | -122.71 | not run / 0.885 |
| 60A | 3.61 | -131.71 | -115.89 | -123.70 | 2.006 / 1.836 |

The container force acts 1.43 mm above the pad's mid-height (z = 24.43 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 6.0e-04 N and 1 N·mm. In plane they are within 1.3 % of the four-bar statics, A (8.90, -39.82, 0.00) and C (-23.74, 44.15, -0.00) N. Report result (jaw, stress pass): von Mises 5.00 MPa, max principal 4.69 MPa, largest displacement relative to the pin pockets 0.658 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 3.85 MPa and max principal 3.35 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.29, -31.05, -10.42) | (-4.29, 31.05, 10.42) | 17.50 / 28.23, 0.805 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (2.57, -18.60, -10.42) | (-2.57, 18.60, 10.42) | 15.23 / 25.88, 0.804 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (1.33, 33.18, 7.11) | (16.50, 0.00, 30.50) | fixed | (1.84, -0.08, 0.00) | 6.73 / 8.58, 0.458 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-4.01, 7.53, 7.11) | (16.50, 0.00, 15.50) | fixed | (0.81, -0.92, 0.00) | 5.61 / 8.71, 0.445 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-1.33, 33.18, 7.11) | (-16.50, 0.00, 30.50) | fixed | (-2.03, -0.17, 0.00) | 7.27 / 7.98, 0.457 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (4.01, 7.53, 7.11) | (-16.50, 0.00, 15.50) | fixed | (-1.06, -1.02, -0.00) | 5.50 / 9.74, 0.444 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.72, -5.50, -1.53) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (28.86, -7.78, 8.47) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-8.33, 1.52, -1.22) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-18.08, 44.86, 1.39) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (-0.07, -0.15, -1.46) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (-1.40, 0.99, 8.43) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-0.77, 0.23, -1.18) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-0.96, 5.54, 1.31) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.73, 5.51, 23.00) | (53.07, 50.44, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-53.05, -90.15, -45.03) · report 13.16 / 10.42 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.63, -5.48, -1.51) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-28.88, -8.03, 8.49) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (8.28, 1.64, -1.16) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (17.87, 44.88, 1.29) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (0.11, -0.03, -1.45) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (1.51, 1.03, 8.49) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (0.63, 0.26, -1.18) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (0.70, 5.25, 1.25) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.73, 5.51, 23.00) | (-52.80, 49.86, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (53.21, -89.39, 16.61) · report 15.08 / 10.64 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 652.7° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (1.35, 0.00, 19.77) | (-38.72, -72.51, 12.70) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (-1.35, 0.00, 26.23) | (38.72, -72.51, -12.70) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (-0.07, 145.02, -0.42) / (2.29, -220.21, -1.05) N·mm |
| check: journal reaction | | (0.07, -0.00, 0.42) |

Report: von Mises 98.8 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (3.33, 51.65, 22.52) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-3.35, 51.34, -8.30) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (40.95, -41.64, -10.42) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-40.95, -41.64, -10.42) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (1.92, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.18, 0.00, 0.00) |
| Front | report | | von Mises 19.6 / max principal 28.1 MPa, disp 1.13 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (3.63, 52.27, 22.52) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-3.62, 51.95, -8.30) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (-5.81, 5.90, -10.42) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (5.81, 5.90, -10.42) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.01, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.01, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.01, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.01, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.18, 0.00, 0.00) |
| Back | report | | von Mises 26.9 / max principal 34.0 MPa, disp 1.14 mm |

## What to expect from FreeCAD

The macro was run for all three grips with TPU 85A; `README.md` in this folder has the full table, FreeCAD against the report.

- **Displacements** agree: links to 0.3 %, gear arms within 4 %; the jaw (relative to the pin pockets) moves 8 to 23 % less in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat.
- **Stresses 2 mm or more from the held and loaded holes** agree: links within about 5 %, gear arms within 15 %. For the jaw, read the values that also leave out the bond's edges (the macro prints both): von Mises 8 to 23 % lower in FreeCAD; max principal the same (can) to 39 % lower (oil bottle, on the jaw's top face near pin C, where the two models bring the pin moments in differently).
- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. FreeCAD's gear-arm peaks therefore reach 1.8 times the report's; the links, held and loaded alike in both, agree within 9 %.
- **Olive-oil jaw:** the bottle's corner presses the pad at its palm end and the bonded pad carries that force into the jaw at the sharp inner corner there: 9.2 MPa in the report, 4.3 MPa in FreeCAD, whose mesh is coarser there. A millimetre away the two give 2.8 and 2.6 MPa.
- **Pad squeeze:** with 85A, 20 to 33 % below the report's 3D values at mid-height. FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly.
- The worm's neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.
