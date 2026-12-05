# FreeCAD FEM load sheet: Gripper V5d6 (N20), side grips

Every analysed part of the 3D FEA in `../README.md` (section 4), set up for FreeCAD FEM (CalculiX) with the loads of the three side grips:
a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle, TPU 60A pads, the 60 RPM N20 current-limited to 2.2 kg·cm.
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

- Gear angle (jaw pose) 53.07°, grip force per jaw 12.62 N (horizontal), friction coefficient needed 0.243, weight friction per pad 1.93 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -123.39, 23.52) | (12.29, -2.85, -1.93) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (4.37, -37.92, -3.63) | (50.76, -1.44), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-16.66, 40.77, 5.57) | (-40.39, -10.93), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 60A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -124.76 | -119.84 | -121.73 | 0.417 / 0.386 |
| 85A | 12.00 | -126.31 | -118.64 | -122.47 | 0.757 / 0.703 |
| 80A | 9.35 | -126.73 | -118.16 | -122.69 | not run / 0.849 |
| 60A | 3.61 | -130.21 | -116.67 | -123.39 | 1.929 / 1.797 |

The container force acts 0.52 mm above the pad's mid-height (z = 23.52 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 6.0e-04 N and 1 N·mm. In plane they are within 1.0 % of the four-bar statics, A (4.52, -38.29, 0.00) and C (-16.81, 41.13, -0.00) N. Report result (jaw, stress pass): von Mises 2.48 MPa, max principal 2.22 MPa, largest displacement relative to the pin pockets 0.361 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 2.00 MPa and max principal 1.80 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (3.35, -24.27, -2.95) | (-3.35, 24.27, 2.95) | 5.50 / 8.84, 0.229 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (2.73, -19.75, -2.95) | (-2.73, 19.75, 2.95) | 4.77 / 8.05, 0.228 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (-0.26, 23.00, 1.98) | (16.50, 0.00, 30.50) | fixed | (1.52, -0.42, 0.00) | 3.23 / 2.99, 0.141 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-0.89, 15.53, 1.98) | (16.50, 0.00, 15.50) | fixed | (1.09, -0.45, -0.00) | 3.22 / 3.34, 0.131 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (0.26, 23.00, 1.98) | (-16.50, 0.00, 30.50) | fixed | (-1.56, -0.38, -0.00) | 3.49 / 2.74, 0.141 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (0.89, 15.53, 1.98) | (-16.50, 0.00, 15.50) | fixed | (-1.18, -0.47, -0.00) | 2.50 / 3.58, 0.130 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.42, -3.49, -0.42) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (17.90, -4.64, 2.33) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-5.50, 1.05, -0.32) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-11.56, 29.67, 0.39) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.23, -2.18, -0.41) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (10.84, -2.72, 2.33) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-3.49, 0.67, -0.34) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-7.37, 19.31, 0.40) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.14, 4.03, 23.00) | (46.40, 56.27, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-47.86, -93.94, -34.79) · report 11.95 / 10.05 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.36, -3.46, -0.42) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-17.84, -4.77, 2.39) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (5.37, 1.09, -0.34) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (11.53, 29.77, 0.35) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.18, -2.13, -0.41) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-10.75, -2.77, 2.35) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (3.41, 0.72, -0.31) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (7.23, 19.24, 0.35) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.14, 4.03, 23.00) | (-46.38, 56.23, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (47.98, -93.92, 26.86) · report 14.01 / 12.62 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 469.7° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-1.18, 0.00, 26.29) | (38.01, -72.51, -14.68) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (1.18, 0.00, 19.71) | (-38.01, -72.51, 14.68) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.12, 145.02, -0.40) / (3.32, -220.19, 0.49) N·mm |
| check: journal reaction | | (-0.12, -0.00, 0.40) |

Report: von Mises 98.6 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.71, 52.04, 17.39) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.72, 52.01, -13.43) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (18.43, -26.07, -2.95) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-18.43, -26.07, -2.95) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (2.02, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (2.02, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (2.02, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (2.02, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.21, 0.00, 0.00) |
| Front | report | | von Mises 8.9 / max principal 11.8 MPa, disp 0.39 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (6.91, 52.12, 17.39) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-6.89, 52.11, -13.43) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (7.22, -10.21, -2.95) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-7.22, -10.21, -2.95) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-1.91, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-1.91, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-1.91, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-1.91, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.21, 0.00, 0.00) |
| Back | report | | von Mises 15.0 / max principal 17.6 MPa, disp 0.40 mm |

## 1 L Marasca olive-oil bottle, side grip (`OliveOil1L_Side`)

- Gear angle (jaw pose) 65.64°, grip force per jaw 22.49 N (horizontal), friction coefficient needed 0.400, weight friction per pad 7.33 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -92.56, 24.50) | (21.35, -7.09, -7.33) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (4.93, -33.22, -9.73) | (130.09, -8.29), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-26.29, 40.31, 17.06) | (-0.88, 14.95), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 60A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -92.70 | -89.52 | -90.70 | 0.660 / 0.531 |
| 85A | 12.00 | -94.79 | -89.22 | -91.09 | 1.274 / 1.001 |
| 80A | 9.35 | -95.21 | -89.22 | -91.33 | not run / 1.215 |
| 60A | 3.61 | -99.11 | -89.22 | -92.56 | 3.498 / 2.434 |

The container force acts 1.50 mm above the pad's mid-height (z = 24.50 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 5.6e-03 N and 4 N·mm. In plane they are within 1.3 % of the four-bar statics, A (5.19, -33.60, 0.00) and C (-26.54, 40.69, -0.00) N. Report result (jaw, stress pass): von Mises 7.62 MPa, max principal 5.31 MPa, largest displacement relative to the pin pockets 0.286 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 2.52 MPa and max principal 2.45 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (2.81, -20.36, -9.12) | (-2.81, 20.36, 9.12) | 15.07 / 24.33, 0.704 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (3.84, -27.75, -9.12) | (-3.83, 27.75, 9.12) | 13.69 / 23.22, 0.704 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (3.37, 26.63, 5.45) | (16.50, 0.00, 30.50) | fixed | (1.28, 0.35, 0.00) | 5.60 / 6.93, 0.356 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-1.30, 7.31, 5.45) | (16.50, 0.00, 15.50) | fixed | (0.56, -0.40, 0.00) | 4.19 / 7.02, 0.341 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-3.37, 26.63, 5.45) | (-16.50, 0.00, 30.50) | fixed | (-1.42, 0.29, -0.00) | 5.98 / 6.42, 0.355 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (1.30, 7.31, 5.45) | (-16.50, 0.00, 15.50) | fixed | (-0.75, -0.48, 0.00) | 4.42 / 7.84, 0.341 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.72, -5.07, -1.17) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (27.49, -7.88, 6.49) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-7.35, 1.30, -0.93) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-16.20, 38.62, 1.06) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (0.07, -0.85, -1.12) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (3.50, -0.81, 6.46) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-1.46, 0.30, -0.91) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-2.86, 8.27, 1.01) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (5.32, 6.62, 23.00) | (57.77, 45.22, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-61.67, -79.10, -41.72) · report 13.33 / 9.72 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.63, -5.04, -1.16) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-27.49, -8.09, 6.51) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (7.29, 1.40, -0.90) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (16.05, 38.66, 0.99) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (-0.03, -0.76, -1.12) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (-3.40, -0.81, 6.50) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (1.34, 0.33, -0.90) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (2.65, 8.06, 0.96) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-5.32, 6.62, 23.00) | (-57.77, 45.21, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (61.99, -78.96, 19.92) · report 14.60 / 10.72 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 796.6° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (0.81, 0.00, 26.41) | (23.82, -72.51, -33.06) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (-0.81, 0.00, 19.59) | (-23.82, -72.51, 33.06) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.04, 145.02, -0.09) / (1.22, -219.98, 1.13) N·mm |
| check: journal reaction | | (-0.04, -0.00, 0.09) |

Report: von Mises 98.1 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.51, 49.04, 20.86) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.53, 49.03, -9.96) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (37.96, -30.22, -9.12) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-37.96, -30.22, -9.12) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (1.97, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (1.97, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (1.97, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (1.97, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.04, 0.00, 0.00) |
| Front | report | | von Mises 17.7 / max principal 25.4 MPa, disp 1.00 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (5.63, 49.56, 20.86) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-5.62, 49.55, -9.96) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (0.04, -0.04, -9.12) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-0.04, -0.04, -9.12) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-1.96, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-1.96, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-1.96, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-1.96, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (-0.04, 0.00, 0.00) |
| Back | report | | von Mises 25.0 / max principal 32.1 MPa, disp 1.02 mm |

## Chartreuse 70 cl, side grip (`Chartreuse700_Side`)

- Gear angle (jaw pose) 59.18°, grip force per jaw 14.95 N (horizontal), friction coefficient needed 0.513, weight friction per pad 6.62 N.

### Jaw (`Jaw.step`) with the TPU pad (`TPU_Pad_Dome_R.step`) bonded on

Cut the pad at the two ends of the contact strip (planes y = strip ends, so the strip on the pad face x = 0 is a face of its own), then bond pad and jaw (Part > Boolean > Boolean fragments of both, mode CompSolid, tolerance 0.01 mm). Give the TPU material the pad solids and leave the PETG material without a reference: it then takes every other element. (Picking the jaw solid for PETG also works, but FreeCAD then tests every mesh node against the geometry and writing the input file takes many minutes.)

| Feature | Kind | Faces | Point (mm) | Force on the part (N) | Moment (N·mm) |
|---|---|---|---|---|---|
| container on the pad | rigid body, load | pad face x = 0 between the strip ends below | (-0.00, -123.70, 24.50) | (14.38, -4.09, -6.62) | free |
| pin A | rigid body, load | bearing seats at A | (42.05, -36.49, 23.00) | (8.25, -39.44, -13.27) | (181.21, -13.23), z free |
| pin C | rigid body, load | bearing seats at C | (26.37, -68.79, 23.00) | (-22.63, 43.53, 19.89) | (-122.09, -41.96), z free |
| 3-2-1 | point supports | one jaw vertex near A: x y z; one near C: x z; one near the tip: z | | ~0 | |

Contact strip on the pad face x = 0 (y range, mm), by pad grade; the force above is the TPU 60A one:

| Grade | E (MPa) | strip y from | strip y to | strip centre y | squeeze in the report: 3D at mid-height / 2D plane strain (mm) |
|---|---:|---:|---:|---:|---|
| 95A | 26.00 | -125.53 | -119.24 | -121.91 | 0.450 / 0.407 |
| 85A | 12.00 | -126.79 | -117.62 | -122.56 | 0.806 / 0.731 |
| 80A | 9.35 | -127.15 | -117.20 | -122.71 | not run / 0.885 |
| 60A | 3.61 | -131.71 | -115.89 | -123.70 | 2.006 / 1.836 |

The container force acts 1.50 mm above the pad's mid-height (z = 24.50 mm): the friction that carries the weight tilts the pad, so the pressure grows toward the top edge of the pad until its face stays straight against the upright container (report, section 3.2). The joint forces at A and C are the reactions of a first pass of the jaw with its bonded pad (pins held, pad loaded), combined for that pressure gradient: they balance the pad force to 5.0e-04 N and 2 N·mm. In plane they are within 1.0 % of the four-bar statics, A (8.45, -39.82, 0.00) and C (-22.83, 43.91, -0.00) N. Report result (jaw, stress pass): von Mises 4.98 MPa, max principal 4.67 MPa, largest displacement relative to the pin pockets 0.669 mm; 2 mm or more from the pin seats and 1 mm or more from the bond's edges, von Mises 3.86 MPa and max principal 3.35 MPa.

### Links (`Link_R.step`)

| Part | Feature | Kind | Point (mm) | Force on the part (N) | Check: reaction at B (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| link, Front | hole C | rigid body, load | (26.37, -68.79, 30.50) | (4.33, -31.32, -10.45) | (-4.32, 31.32, 10.45) | 17.55 / 28.32, 0.808 |
| link, Front | hole B | fixed | (20.86, -28.88, 30.50) | | | |
| link, Back | hole C | rigid body, load | (26.37, -68.79, 15.50) | (2.45, -17.70, -10.45) | (-2.44, 17.70, 10.45) | 15.25 / 25.91, 0.807 |
| link, Back | hole B | fixed | (20.86, -28.88, 15.50) | | | |

The two links share the jaw's out-of-plane force (the C pin carries E-clips on both outer faces), and the jaw's tilting moment at C becomes opposite axial forces in them.

### Gear arms (`GearArm_*.step`)

| Arm | Hole A: point (mm) | Hole A: force on the part (N) | Hub (held in x and y) at | M2 holes | Check: hub reaction (N) | Report: von Mises / max principal (MPa), disp (mm) |
|---|---|---|---|---|---|---|
| GearArm_R_Driven_Front | (42.05, -36.49, 30.50) | (1.08, 33.31, 7.14) | (16.50, 0.00, 30.50) | fixed | (1.87, -0.13, -0.00) | 6.72 / 8.58, 0.460 |
| GearArm_R_Driven_Back | (42.05, -36.49, 15.50) | (-3.69, 7.32, 7.14) | (16.50, 0.00, 15.50) | fixed | (0.77, -0.85, 0.00) | 5.61 / 8.78, 0.446 |
| GearArm_L_Idler_Front | (-42.05, -36.49, 30.50) | (-1.08, 33.31, 7.14) | (-16.50, 0.00, 30.50) | fixed | (-2.06, -0.22, 0.00) | 7.26 / 7.98, 0.459 |
| GearArm_L_Idler_Back | (-42.05, -36.49, 15.50) | (3.69, 7.32, 7.14) | (-16.50, 0.00, 15.50) | fixed | (-1.01, -0.95, 0.00) | 5.54 / 9.82, 0.446 |

Each arm takes half the joint-A force, plus the jaw's tilting moment as opposite forces in the front and back arm, plus half the out-of-plane force. The left arms carry the mirror image of the right ones.

### Worm wheels (`WormWheel_m1d0_26T_*.step`)

Supports: bore (r 3.0, z 18–28) held radially and axially (a Displacement constraint in a cylindrical Transform), and one bore point held tangentially (carries ~0 because the tooth force balances the screw torque). Loads: the arm screws on the M2 holes, the worm on the tooth in mesh.

| Wheel | Feature | Point (mm) | Force on the part (N) |
|---|---|---|---|
| wheel R | M2 hole (front arm), z 25–28 | (7.00, 0.00) | (0.71, -5.45, -1.53) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, -9.50) | (28.48, -7.62, 8.51) |
| wheel R | M2 hole (front arm), z 25–28 | (16.50, 9.50) | (-8.29, 1.52, -1.23) |
| wheel R | M2 hole (front arm), z 25–28 | (26.00, 0.00) | (-17.95, 44.72, 1.39) |
| wheel R | M2 hole (back arm), z 18–21 | (7.00, 0.00) | (-0.06, -0.21, -1.46) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, -9.50) | (-0.96, 0.81, 8.46) |
| wheel R | M2 hole (back arm), z 18–21 | (16.50, 9.50) | (-0.81, 0.23, -1.18) |
| wheel R | M2 hole (back arm), z 18–21 | (26.00, 0.00) | (-1.10, 5.64, 1.32) |
| wheel R | tooth in mesh (faces within 3.2 mm of the point) | (4.64, 5.33, 23.00) | (52.33, 51.47, 30.82) |
| wheel R | check: bore reaction | (16.50, 0.00) | (-52.36, -91.10, -45.10) · report 13.11 / 10.17 MPa |
| wheel L | M2 hole (front arm), z 25–28 | (-7.00, 0.00) | (-0.62, -5.43, -1.51) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, -9.50) | (-28.50, -7.87, 8.52) |
| wheel L | M2 hole (front arm), z 25–28 | (-16.50, 9.50) | (8.24, 1.64, -1.17) |
| wheel L | M2 hole (front arm), z 25–28 | (-26.00, 0.00) | (17.74, 44.74, 1.29) |
| wheel L | M2 hole (back arm), z 18–21 | (-7.00, 0.00) | (0.10, -0.09, -1.46) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, -9.50) | (1.07, 0.84, 8.52) |
| wheel L | M2 hole (back arm), z 18–21 | (-16.50, 9.50) | (0.67, 0.26, -1.18) |
| wheel L | M2 hole (back arm), z 18–21 | (-26.00, 0.00) | (0.83, 5.35, 1.26) |
| wheel L | tooth in mesh (faces within 3.2 mm of the point) | (-4.64, 5.33, 23.00) | (-52.07, 50.87, -30.82) |
| wheel L | check: bore reaction | (-16.50, 0.00) | (52.53, -90.32, 16.55) · report 15.38 / 10.96 MPa |

### Worm (`Worm_m1d0_1start_N20.step`)

Supports: the D-bore (y 9.9 to 17.05, radius 1.6) fixed on the motor shaft; the 688 journal (radius 4.0, y −23.5 to −18.5) held radially. The worm has turned 628.7° from the closed pose (26 times the gear angle), which moves the mesh points as listed.

| Feature | Point (mm) | Force on the part (N) |
|---|---|---|
| tooth in mesh with the right wheel (faces within 2.6 mm) | (-0.08, 0.00, 19.50) | (-30.21, -72.51, 27.35) |
| tooth in mesh with the left wheel (faces within 2.6 mm) | (0.08, 0.00, 26.50) | (30.21, -72.51, -27.35) |
| check: D-bore reaction / moment | (0, 13.45, 23) | (0.13, 145.02, -0.35) / (3.47, -219.31, 1.44) N·mm |
| check: journal reaction | | (-0.13, -0.00, 0.35) |

Report: von Mises 98.1 MPa at the sharp neck corner (a stress singularity; see the report).

### Frame plates (`Frame_Plate.step`, front and back)

Support: the six M3 holes into the motor cover fixed: (±24.93, 24.48), (±24.93, 40.48), (±18.93, 32.48). Loads: the bearing and screw forces below, each as a bearing load on its hole or pocket wall (the z part on the pocket's seat face).

| Plate | Feature | Centre (x, y) | Force on the plate (N) |
|---|---|---|---|
| Front | 626 bearing pocket (gear axle) | (16.500, 0.000) | (3.63, 51.90, 22.55) |
| Front | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-3.65, 51.58, -8.27) |
| Front | 625 bearing pocket (link pivot) | (20.856, -28.875) | (40.14, -42.54, -10.45) |
| Front | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (-40.14, -42.54, -10.45) |
| Front | M2 motor-holder screw | (10.110, 31.300) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 31.300) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (10.110, 41.480) | (1.92, -18.13, 0.00) |
| Front | M2 motor-holder screw | (-10.110, 41.480) | (1.92, -18.13, 0.00) |
| Front | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.17, 0.00, 0.00) |
| Front | report | | von Mises 19.7 / max principal 28.3 MPa, disp 1.13 mm |
| Back | 626 bearing pocket (gear axle) | (16.500, 0.000) | (4.00, 52.48, 22.55) |
| Back | 626 bearing pocket (gear axle) | (-16.500, 0.000) | (-3.99, 52.15, -8.27) |
| Back | 625 bearing pocket (link pivot) | (20.856, -28.875) | (-6.18, 6.54, -10.45) |
| Back | 625 bearing pocket (link pivot) | (-20.856, -28.875) | (6.18, 6.54, -10.45) |
| Back | M2 motor-holder screw | (10.110, 31.300) | (-2.00, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 31.300) | (-2.00, -18.13, 0.00) |
| Back | M2 motor-holder screw | (10.110, 41.480) | (-2.00, -18.13, 0.00) |
| Back | M2 motor-holder screw | (-10.110, 41.480) | (-2.00, -18.13, 0.00) |
| Back | M3 spacer screw (worm journal) | (0.000, -28.875) | (0.17, 0.00, 0.00) |
| Back | report | | von Mises 27.1 / max principal 34.0 MPa, disp 1.14 mm |

## What to expect from FreeCAD

The macro was run for all three grips with TPU 60A; `README.md` in this folder has the full table, FreeCAD against the report.

- **Displacements** agree: links to 0.3 %, gear arms within 4 %; the jaw (relative to the pin pockets) moves 8 to 23 % less in FreeCAD, whose rigid-body constraints keep the pin seats round and the contact strip flat.
- **Stresses 2 mm or more from the held and loaded holes** agree: links within about 5 %, gear arms within about 15 %. For the jaw, read the values that also leave out the bond's edges (the macro prints both): von Mises 10 to 23 % lower in FreeCAD; max principal the same (can) to 38 % lower (oil bottle, on the jaw's top face near pin C, where the two models bring the pin moments in differently).
- **Peaks at held holes** depend on exactly which faces are held and on the mesh: the macro holds the screw-hole walls and loads the pins through rigid-body constraints, the report held a 2.3 mm patch round each screw and spread the pin forces as bearing pressure. FreeCAD's gear-arm peaks therefore reach 1.8 times the report's; the links, held and loaded alike in both, agree within 9 %.
- **Olive-oil jaw:** the bottle's corner presses the pad at its palm end and the bonded pad carries that force into the jaw at the sharp inner corner there: 7.6 MPa in the report, 3.4 MPa in FreeCAD, whose mesh is coarser there. A millimetre or more away the two give 2.5 and 2.0 MPa.
- **Pad squeeze:** with 60A, 23 to 48 % below the report's 3D values at mid-height. FreeCAD presses the pad with a flat rigid strip, which squeezes it evenly. Both models are linear, which TPU 60A is not at these strains.
- The worm's neck corner has no fillet: its peak grows as the mesh gets finer. Read the stress one element away from the corner.
