# FreeCAD FEM load sheet: Gripper V5d6 (N20), side grips

Every analysed part of the 3D FEA in `../README.md` (section 4), set up for FreeCAD FEM (CalculiX) with the loads of the three side grips:
a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle, TPU 95A pads, the 60 RPM N20 current-limited to 2.2 kg·cm.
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

- Gear angle (jaw pose) 54.11°, grip force per jaw 13.13 N (horizontal), friction coefficient needed 0.289, weight friction per pad 1.93 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -121.73, 23.42) | (12.77, -3.08, -1.93) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (4.71, -37.86, -3.68) | (51.17, -1.42), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-17.47, 40.94, 5.61) | (-35.92, -10.65), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 95A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -124.76 | -119.84 | -121.73 | 0.417 / 0.386 |
| 85A | 12.00 | -126.31 | -118.64 | -122.47 | 0.757 / 0.703 |
| 80A | 9.35 | -126.73 | -118.16 | -122.69 | not run / 0.849 |
| 60A | 3.61 | -130.21 | -116.67 | -123.39 | 1.929 / 1.797 |

The container force acts 0.42 mm above the pad's mid-height (z = 23.42 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 1.4e-03 N and 0 N·mm. In plane they are within 1.1 % of the four-bar statics, A (4.87, -38.24, 0.00) and C (-17.64, 41.32, -0.00) N. Report result (jaw, stress pass): von Mises 2.62 MPa, max principal 2.23 MPa, largest displacement relative to the pin pockets 0.352 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 2.00 MPa and max principal 1.79 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (3.36, -24.34, -2.93) | (-3.36, 24.34, 2.93) | 5.47 / 8.79, 0.227 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (2.79, -20.17, -2.93) | (-2.79, 20.17, 2.93) | 4.75 / 8.02, 0.227 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (-0.24, 22.96, 1.96) | (16.50, 0.00, 30.50) | fixed | (1.52, -0.41, 0.00) | 3.22 / 2.97, 0.140 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-0.92, 15.57, 1.96) | (16.50, 0.00, 15.50) | fixed | (1.10, -0.46, -0.00) | 3.22 / 3.31, 0.129 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (0.24, 22.96, 1.96) | (-16.50, 0.00, 30.50) | fixed | (-1.56, -0.37, -0.00) | 3.48 / 2.72, 0.140 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (0.92, 15.57, 1.96) | (-16.50, 0.00, 15.50) | fixed | (-1.19, -0.48, -0.00) | 2.49 / 3.55, 0.129 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.42, -3.49, -0.41) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (17.90, -4.64, 2.31) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-5.49, 1.05, -0.32) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-11.55, 29.64, 0.39) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.23, -2.18, -0.41) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (10.82, -2.71, 2.31) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-3.50, 0.67, -0.34) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-7.37, 19.34, 0.40) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.22, 4.25, 23.00) | (47.39, 55.36, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-48.85, -93.03, -34.74) · report 11.35 / 9.83 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.36, -3.46, -0.42) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-17.84, -4.77, 2.36) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (5.37, 1.09, -0.33) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (11.52, 29.73, 0.35) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.18, -2.13, -0.41) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-10.73, -2.76, 2.33) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (3.41, 0.72, -0.31) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (7.24, 19.27, 0.35) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.22, 4.25, 23.00) | (-47.29, 55.06, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (48.88, -92.74, 26.90) · report 14.90 / 12.87 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 496.8° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-2.55, 0.00, 25.40) | (40.53, -72.51, 4.21) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (2.55, 0.00, 20.60) | (-40.53, -72.51, -4.21) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.11, 145.02, -0.48) / (3.68, -221.12, -0.89) N·mm |
| check: journal reaction | | (-0.11, -0.00, 0.48) |

Report: von Mises 99.2 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.38, 51.88, 17.37) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.39, 51.71, -13.45) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (19.12, -25.68, -2.93) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-19.12, -25.68, -2.93) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.02, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.02, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.02, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.02, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.20, 0.00, 0.00) |
| Front | report | | von Mises 8.9 / max principal 11.7 MPa, disp 0.39 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.58, 51.98, 17.37) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.56, 51.83, -13.45) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (7.71, -10.36, -2.93) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-7.71, -10.36, -2.93) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-1.92, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.20, 0.00, 0.00) |
| Back | report | | von Mises 14.9 / max principal 17.5 MPa, disp 0.39 mm |

## 1 L Marasca olive-oil bottle, side grip (`OliveOil1L_Side`)

- Gear angle (jaw pose) 67.86°, grip force per jaw 24.44 N (horizontal), friction coefficient needed 0.524, weight friction per pad 7.33 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -90.70, 24.50) | (23.09, -8.01, -7.33) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (5.83, -33.19, -9.42) | (125.31, -8.89), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-28.92, 41.20, 16.75) | (6.36, 19.88), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 95A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -92.70 | -89.52 | -90.70 | 0.660 / 0.531 |
| 85A | 12.00 | -94.79 | -89.22 | -91.09 | 1.274 / 1.001 |
| 80A | 9.35 | -95.21 | -89.22 | -91.33 | not run / 1.215 |
| 60A | 3.61 | -99.11 | -89.22 | -92.56 | 3.498 / 2.434 |

The container force acts 1.50 mm above the pad's mid-height (z = 24.50 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 8.0e-04 N and 0 N·mm. In plane they are within 0.8 % of the four-bar statics, A (5.99, -33.41, 0.00) and C (-29.08, 41.42, -0.00) N. Report result (jaw, stress pass): von Mises 9.40 MPa, max principal 6.41 MPa, largest displacement relative to the pin pockets 0.281 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 2.98 MPa and max principal 2.50 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (2.85, -20.60, -8.91) | (-2.84, 20.60, 8.91) | 14.76 / 23.82, 0.688 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (4.08, -29.54, -8.91) | (-4.08, 29.54, 8.91) | 13.45 / 22.82, 0.689 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (3.68, 26.08, 5.24) | (16.50, 0.00, 30.50) | fixed | (1.22, 0.41, 0.00) | 5.48 / 6.74, 0.344 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-1.57, 7.79, 5.24) | (16.50, 0.00, 15.50) | fixed | (0.62, -0.46, 0.00) | 4.04 / 6.75, 0.328 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-3.68, 26.08, 5.24) | (-16.50, 0.00, 30.50) | fixed | (-1.35, 0.36, -0.00) | 5.85 / 6.24, 0.343 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (1.57, 7.79, 5.24) | (-16.50, 0.00, 15.50) | fixed | (-0.80, -0.53, 0.00) | 4.25 / 7.54, 0.328 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.72, -5.07, -1.13) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (27.64, -7.99, 6.24) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-7.32, 1.28, -0.90) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-16.15, 38.26, 1.02) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.07, -0.85, -1.08) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (3.38, -0.72, 6.21) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-1.49, 0.31, -0.87) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-2.91, 8.59, 0.98) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (5.58, 7.05, 23.00) | (59.32, 42.71, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-63.27, -76.54, -41.31) · report 11.49 / 10.14 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.64, -5.05, -1.11) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-27.64, -8.20, 6.27) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (7.24, 1.38, -0.86) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (16.01, 38.30, 0.95) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.03, -0.76, -1.07) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-3.29, -0.71, 6.26) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (1.38, 0.35, -0.86) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (2.70, 8.39, 0.93) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-5.58, 7.05, 23.00) | (-59.08, 42.34, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (63.34, -76.04, 20.33) · report 14.09 / 11.22 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 854.2° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-2.44, 0.00, 25.51) | (40.68, -72.51, 2.39) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (2.44, 0.00, 20.49) | (-40.68, -72.51, -2.39) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.20, 145.02, -0.29) / (2.63, -220.25, -0.69) N·mm |
| check: journal reaction | | (-0.20, -0.00, 0.29) |

Report: von Mises 98.8 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.02, 48.56, 20.66) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.03, 48.34, -10.17) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (39.36, -28.39, -8.91) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-39.36, -28.39, -8.91) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.01, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.01, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.01, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.01, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.17, 0.00, 0.00) |
| Front | report | | von Mises 17.4 / max principal 24.9 MPa, disp 0.98 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.04, 49.11, 20.66) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.02, 48.88, -10.17) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (1.69, -1.22, -8.91) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-1.69, -1.22, -8.91) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-1.92, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-1.92, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.17, 0.00, 0.00) |
| Back | report | | von Mises 24.5 / max principal 31.7 MPa, disp 1.00 mm |

## Chartreuse 70 cl, side grip (`Chartreuse700_Side`)

- Gear angle (jaw pose) 60.38°, grip force per jaw 15.64 N (horizontal), friction coefficient needed 0.529, weight friction per pad 6.62 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -121.91, 24.31) | (15.00, -4.41, -6.62) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (8.73, -39.29, -13.42) | (181.65, -14.12), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-23.74, 43.70, 20.04) | (-105.79, -41.34), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 95A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -125.53 | -119.24 | -121.91 | 0.450 / 0.407 |
| 85A | 12.00 | -126.79 | -117.62 | -122.56 | 0.806 / 0.731 |
| 80A | 9.35 | -127.15 | -117.20 | -122.71 | not run / 0.885 |
| 60A | 3.61 | -131.71 | -115.89 | -123.70 | 2.006 / 1.836 |

The container force acts 1.31 mm above the pad's mid-height (z = 24.31 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 4.8e-03 N and 0 N·mm. In plane they are within 1.3 % of the four-bar statics, A (8.98, -39.75, 0.00) and C (-23.98, 44.16, -0.00) N. Report result (jaw, stress pass): von Mises 4.98 MPa, max principal 4.67 MPa, largest displacement relative to the pin pockets 0.649 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 3.83 MPa and max principal 3.33 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.27, -30.89, -10.37) | (-4.26, 30.89, 10.37) | 17.42 / 28.12, 0.802 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (2.61, -18.89, -10.37) | (-2.61, 18.89, 10.37) | 15.18 / 25.79, 0.801 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (1.37, 33.07, 7.07) | (16.50, 0.00, 30.50) | fixed | (1.83, -0.08, -0.00) | 6.70 / 8.54, 0.455 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-4.02, 7.60, 7.07) | (16.50, 0.00, 15.50) | fixed | (0.82, -0.92, 0.00) | 5.58 / 8.66, 0.442 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-1.37, 33.07, 7.07) | (-16.50, 0.00, 30.50) | fixed | (-2.02, -0.16, 0.00) | 7.24 / 7.94, 0.454 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (4.02, 7.60, 7.07) | (-16.50, 0.00, 15.50) | fixed | (-1.06, -1.02, 0.00) | 5.46 / 9.68, 0.441 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.72, -5.49, -1.52) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (28.84, -7.78, 8.42) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-8.32, 1.52, -1.22) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-18.05, 44.75, 1.38) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (-0.07, -0.16, -1.45) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (-1.36, 0.99, 8.38) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-0.78, 0.23, -1.17) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-0.99, 5.62, 1.30) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.75, 5.57, 23.00) | (53.23, 50.01, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-53.24, -89.68, -44.95) · report 13.13 / 10.49 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.63, -5.47, -1.50) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-28.86, -8.03, 8.44) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (8.27, 1.64, -1.16) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (17.84, 44.77, 1.28) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (0.11, -0.04, -1.45) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (1.48, 1.02, 8.44) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (0.65, 0.26, -1.17) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (0.73, 5.33, 1.24) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.75, 5.57, 23.00) | (-53.03, 49.58, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (53.46, -89.06, 16.69) · report 14.78 / 10.49 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 659.9° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (1.74, 0.00, 19.96) | (-40.00, -72.51, 7.77) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (-1.74, 0.00, 26.04) | (40.00, -72.51, -7.77) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.16, 145.02, -0.47) / (3.78, -222.09, 0.52) N·mm |
| check: journal reaction | | (-0.16, -0.00, 0.47) |

Report: von Mises 99.3 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (3.27, 51.49, 22.48) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-3.29, 51.26, -8.35) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (41.08, -41.26, -10.37) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-41.08, -41.26, -10.37) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (1.92, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.24, 0.00, 0.00) |
| Front | report | | von Mises 19.6 / max principal 28.1 MPa, disp 1.12 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (3.56, 52.11, 22.48) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-3.55, 51.87, -8.35) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (-5.63, 5.65, -10.37) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (5.63, 5.65, -10.37) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.04, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.04, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.04, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.04, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.24, 0.00, 0.00) |
| Back | report | | von Mises 26.8 / max principal 33.9 MPa, disp 1.13 mm |

## What to expect from FreeCAD

The macro was run for all three grips; `README.md` in this folder has the full table, FreeCAD against the report.

- **Displacements** agree: links to 0.1 %, gear arms within 4 %; the jaw (relative to the pin pockets) moves 9 to 23 % less in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat.
- **Stresses 2 mm or more from the held and loaded holes** agree: links within about 5 %, gear arms within 15 %. For the jaw, read the values that also leave out the bond's edges (the macro prints both): von Mises up to 23 % lower in FreeCAD; max principal within 1 % (can) to 40 % lower (oil bottle, on the jaw's top face near pin C, where the two models bring the pin moments in differently).
- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. FreeCAD's gear-arm peaks therefore reach 1.8 times the report's; the links, held and loaded alike in both, agree within 8 %.
- **Olive-oil jaw:** the bottle's corner presses the pad at its palm end and the bonded pad carries that force into the jaw at the sharp inner corner there. Both put the jaw's peak at that corner: 5.5 MPa in FreeCAD, 9.4 MPa in the report, whose mesh is finer there. A millimetre away both give 3.0 MPa.
- **Pad squeeze:** with 95A, 16 to 25 % below the report's 3D values at mid-height and 6 to 12 % below its 2D plane-strain values; with 60A, 17 to 21 % below the 2D values. FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly.
- The worm's neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.
