# Simulation and Analysis: N20 worm-drive linkage gripper (V5.6)

This folder is the strength and carrying-capacity study of the gripper in `Assembly_GripperV5d6_N20.step` (in the `Steps` folder of this repository). It answers five questions for someone who has never seen the gripper:

1. How does it move, and how does motor torque turn into grip force?
2. How much can it carry if every part is printed in PETG (100 % infill)?
3. How much can each N20 motor (100, 60, 40 and 15 RPM) make it carry?
4. How much could an aluminium version carry?
5. Where does it break first, and how do the parts bend?

Every number here comes from the scripts in [`scripts/`](scripts) and the tables in [`data/`](data). The whole analysis runs again in under a minute (see [section 9](#9-how-to-reproduce)).

> **Status:** an engineering estimate from hand calculations and 2D finite-element analysis (FEA). Nothing has been load-tested yet. **No safety factor is applied anywhere**: for real use, divide the capacities by 2 to 3.

## Contents

1. [Summary](#1-summary)
2. [The gripper](#2-the-gripper)
3. [Inputs and assumptions](#3-inputs-and-assumptions)
4. [Method](#4-method)
5. [Results](#5-results)
6. [Carrying capacity tables](#6-carrying-capacity-tables)
7. [Design findings and recommendations](#7-design-findings-and-recommendations)
8. [Limitations and what to check next](#8-limitations-and-what-to-check-next)
9. [How to reproduce](#9-how-to-reproduce)
10. [Files in this folder](#10-files-in-this-folder)
11. [Sources](#11-sources)
12. [Glossary](#12-glossary)

## 1. Summary

**Payload** here means the weight the two TPU pads can hold by friction (friction coefficient 0.5), with the gripper pointing down, at the moment the first part fails (structure) or the motor stalls (motor). Each range runs from a 5 mm object to a 120 mm object. Narrow objects give the lower number, because the linkage gives the least grip force per unit of motor torque when the jaws are nearly closed.

| Case | Payload | What limits it |
|---|---|---|
| Whole gripper printed in PETG, 100 % infill | **0.79 to 2.79 kg** | the worm's D-shaped bore crushes on the N20 shaft at 2.26 kg·cm of motor torque |
| Aluminium 6061-T6 parts, SS304 pins and screws | **5.17 to 19.05 kg** | the Ø6 mm SS304 gear axle bends (the 684 bearings at 120 mm) |
| N20 100 RPM at stall (1.8 kg·cm) | 0.66 to 2.22 kg | the motor; it is weaker than the PETG drive, so it cannot break it |
| N20 60 RPM or 40 RPM at stall (3.0 kg·cm) | 1.10 to 3.69 kg | the PETG worm breaks first unless the motor current is limited |
| N20 15 RPM at stall (10 kg·cm) | 3.67 to 12.32 kg | breaks the PETG worm; within the aluminium build's strength |

The main findings:

- **The weakest part of the PETG build is not a finger.** It is the worm's D-shaped bore on the N20 output shaft (figure 7). Next come the worm-wheel teeth (3.63 kg·cm) and the worm's neck (5.09 kg·cm).
- **The jaws, links and gear arms are 15 to 27 times stronger** than the PETG drive train can load them (figures 3 to 5).
- **The worm's gripping thrust has no bearing shoulder to land on.** It is about 200 N at 3 kg·cm and goes into the N20 gearbox (figure 9, section 7).
- **The dry PETG worm drive is self-locking**, so it holds the object with the motor off. Greasing it may stop that (section 4.2).

![Where the gripper would break](pictures/10_failure_locations_overview.png)

**Figure 10.** Where the gripper would fail, numbered in failure order. Red: PETG build. Blue: aluminium build. Grey: parts with a large margin. Orange: the thrust design issue of section 7. Closed pose, seen from the front. The margins compare each part's failure grip with the grip at which the PETG worm fails, at the same object width.

## 2. The gripper

It is a **two-finger, gear-synchronised four-bar linkage gripper driven by a worm**:

- An N20 micro gear motor turns a single-start worm (module 1).
- The worm drives two 26-tooth worm wheels, one on each side, so the wheels turn in opposite directions and the fingers stay synchronised.
- Each wheel is screwed to a pair of gear arms (front and back).
- Each finger is a four-bar linkage:

| Bar | Part | Length between pins |
|---|---|---:|
| ground O–B | frame plates | 29.20 mm |
| crank O–A | gear arm (two per finger) | 44.55 mm |
| coupler A–C | jaw, which carries the TPU pad | 35.90 mm |
| rocker B–C | link (two per finger) | 40.29 mm |

**Coordinates** (mm): x runs across the gripper and y along it, with the pads at −y. z runs through the plates: the plates sit at z 5.5 to 12.5 and 33.5 to 40.5, and the mid-plane is z = 23.

**Joints of the right finger, closed:** O (16.5, 0), B (20.856, −28.875), A (42.05, −36.49), C (26.37, −68.79). The pad contact point is (0, −121.84). The left finger is the mirror image about x = 0.

**Gear angle θ** is the crank's angle from the −y direction:

- 35° when the jaws touch.
- 110° when fully open, 125.8 mm between the pads.

The four-bar is not a parallelogram, so the pads stay parallel only near closed. They tilt by up to 29° when fully open.

**Pivots** are dowel rods (SS304 or brass) held by DIN 6799 E-clips:

| Joint | Rod | Bearings |
|---|---|---|
| gear axle O | Ø6 × 40 | 2× 626 in the frame plates |
| link pivot B | Ø5 × 38 | 2× 625 in the frame plates |
| joint A (jaw on gear arm) | Ø4 × 24 | 2× 694 in the jaw |
| joint C (jaw on link) | Ø4 × 24 | 2× 684 in the jaw |

The worm's lower journal runs in a 688 bearing.

![The mechanism](pictures/01_mechanism_four_bar.png)

**Figure 1.** The four-bar of each finger, drawn over mid-plane sections of the parts:

- **a**: closed.
- **b**: holding a 120 mm object.

O is the gear axle and B the link pivot, both fixed in the frame. A and C are the jaw's two pins. The back gear arm and back link of each finger are shown.

## 3. Inputs and assumptions

### 3.1 Materials

These are the values in [`data/materials.csv`](data/materials.csv).

| Material | Tensile or yield (MPa) | Shear (MPa) | Bearing (MPa) | Young's modulus E (MPa) | Poisson's ratio |
|---|---:|---:|---:|---:|---:|
| PETG, 100 % infill (printed) | 45 | 27 | 50 | 2000 | 0.38 |
| Aluminium 6061-T6 | 276 | 159 | 414 | 69 000 | 0.33 |
| SS304, annealed (pins) | 215 | 125 | – | 193 000 | 0.30 |
| Brass, drawn (pins) | 200 | 116 | – | 100 000 | 0.30 |

- **PETG** values are typical datasheet figures. Check your filament's datasheet. Printed parts are weaker across the layers (often 50 to 70 % of the in-plane strength). The parts here are loaded in their own plane, which runs along the layers if they are printed flat.
- **Screws** are SS304, A2-70: 450 MPa proof stress, shear taken as 0.58 × 450 MPa.
- **Bearing static load ratings** C0 are typical catalogue values: 684 225 N, 694 350 N, 625 670 N, 626 1050 N. Check your bearing's datasheet.

### 3.2 Motors (12 V N20)

| Motor | Rated torque (kg·cm) | Stall torque (kg·cm) | Source |
|---|---:|---:|---|
| 100 RPM | 0.52 | 1.8 | robu.in listing |
| 60 RPM | 0.97 | 3.0 | robu.in listing |
| 40 RPM | 1.2 | 3.0 | typical E-S Motor values. robu.in's 6 V 40 RPM listing gives 0.14 / 0.54 kg·cm, which looks like a copy error |
| 15 RPM (1:1000) | 1.5 | 10 | Zbotic listing. NFP gives 7.8 kg·cm for its 1000:1 gearbox |

- **Rated torque** is what the motor can deliver continuously.
- **Stall torque** is a short peak, reached when the jaws squeeze an object and the motor stops. A self-locking worm then holds that grip.

1 kg·cm = 98.07 N·mm.

### 3.3 Other assumptions

- **Pad friction:** μ = 0.5 (TPU on a typical dry object). Payload = 2·μ·F/g, with F the grip force per jaw and the gripper pointing down.
- **Worm drive friction:** μ = 0.25 (dry PETG on PETG).
- **Load sharing:** the two fingers share the load equally. Inside a finger, the two gear arms and the two links also share equally.
- **Static loads only:** no impacts, fatigue or creep.
- **In-plane loads:** the jaw, links and gear arms are treated in 2D (plane stress), with their loads in the plate plane. Out-of-plane loads are not covered (section 8).

## 4. Method

### 4.1 Kinematics and statics of one finger

**Positions.** The crank pin is

```math
\mathbf{A}(\theta) = \mathbf{O} + L_{crank}\,(\sin\theta,\ -\cos\theta)
```

Joint C is where the circle of radius L_link about B meets the circle of radius L_jaw about A. The jaw's rotation φ follows from A and C.

**Forces**, per 1 N of grip:

- The object pushes the pad along its outward normal **n** with 1 N.
- When a payload is held, friction adds μ × 1 N along −y.
- Moments about A on the jaw give the link force, force balance gives the pin force at A, and the gear torque is the moment of that force about O:

```math
f_C = -\frac{(\mathbf{P}-\mathbf{A}) \times \mathbf{F}_p}{(\mathbf{C}-\mathbf{A}) \times \mathbf{u}}, \qquad
\mathbf{F}_A = -\left(\mathbf{F}_p + f_C\,\mathbf{u}\right), \qquad
T_R = (\mathbf{A}-\mathbf{O}) \times (-\mathbf{F}_A)
```

Here **u** is the unit vector from B to C, **P** the pad point, **F**_p the pad force, and × the 2D cross product (a·b⊥). A negative f_C means the link is in tension.

T_R per newton of grip is the effective **lever arm**. It falls from 123.4 mm when closed to 22.2 mm when fully open (figure 2). [`scripts/gripper_linkage.py`](scripts/gripper_linkage.py) implements all of this in about 60 lines.

### 4.2 Worm drive

The worm is single-start, module 1, so its lead is π mm. Its pitch radius is 3.5 mm.

```math
\lambda = \arctan\frac{\pi}{2\pi \cdot 3.5} = 8.13^\circ
```

Efficiency with the worm driving, at a normal pressure angle of 20°:

```math
\eta = \frac{\tan\lambda}{\tan\!\left(\lambda + \arctan\dfrac{\mu}{\cos 20^\circ}\right)} = 0.336 \ \ (\mu = 0.25,\ \text{dry PETG}), \qquad 0.518 \ \ (\mu = 0.12,\ \text{greased})
```

**Self-locking.** The wheels cannot turn the worm backwards while μ > tan λ · cos 20° = **0.134**. The dry drive therefore holds its grip with the motor off. With grease it may not.

**Ratio.** Each wheel turns at 26:1. The worm drives both wheels, so each wheel gets half of the motor torque T_m:

```math
T_R = \frac{26}{2}\,\eta\,T_m = 13\,\eta\,T_m, \qquad
F_{thrust} = 2\,\frac{T_R}{r_w} = 2\,\frac{13\,\eta\,T_m}{13\ \text{mm}}, \qquad
F_{grip} = \frac{13\,\eta\,T_m}{T_R/F}
```

Here r_w = 13 mm is the wheel's pitch radius. The worm's axial thrust is about 66 N per kg·cm of motor torque, dry. It is 198 N at the 60 and 40 RPM motors' stall torque and 659 N at the 15 RPM motor's.

### 4.3 Drive-train checks (hand formulas)

**Worm D-bore on the N20 shaft** (figure 7):

- The shaft is Ø3 with a 0.5 mm flat, so the flat is w_f = 2√(1.5² − 1²) = 2.236 mm wide.
- It engages the bore over L = 7.1 mm.
- The shaft drives through its flat; take a uniform crushing pressure on half of the flat:

```math
T_{m,\max} = \sigma_{bearing}\; L\; \frac{w_f^{2}}{8}
```

For PETG: 50 × 7.1 × 2.236² / 8 = 222 N·mm = **2.26 kg·cm**.

**Worm neck in torsion** (figure 6):

- Cross-sections of the worm every 0.25 mm come from the CAD model ([`data/worm_sections.csv`](data/worm_sections.csv)).
- The weakest is a Ø4.9 tube around the Ø3 bore at y = 8.85 mm, with torsion modulus Z_p = J / r = 18.48 mm³.
- T_max = τ · Z_p, so for PETG 27 × 18.48 = 499 N·mm = **5.09 kg·cm**.

**Worm-wheel teeth (Lewis equation):**

- σ = F_t / (b · m · Y), with face width b = 7.6 mm, m = 1 and Y = 0.35 for 26 teeth.
- The whole load is taken on one tooth.
- So T_R,max = σ · b · m · Y · r_w = 45 × 7.6 × 0.35 × 13 = 1556 N·mm per wheel, and T_m = T_R / (13η) = **3.63 kg·cm**.

**Other elements:**

- **Pins** (Ø4 at A and C, Ø5 at B) in bending: σ = 32M / (πd³), with the lever arm from the part stack-up.
- **Ø6 gear axle** in bending: the moment comes from the worm-mesh force (lever 7.25 mm) and the arm force (lever 3.5 mm). σ = 32M / (π · 6³), against the pin material's yield.
- **Bearings:** the radial load on each bearing (two per joint) against its static rating C0.
- **M2 screws** joining each gear arm pair to its worm wheel: 8 screws at 9.5 mm radius, in shear on their 1.79 mm² core.

The exact coefficients are in `limits()` in [`scripts/run_analysis.py`](scripts/run_analysis.py).

### 4.4 2D finite-element analysis (jaw, link, gear arm)

**Geometry.** Each part is its mid-plane outline, cut from the STEP model ([`data/outlines/`](data/outlines)). Thickness is 9 mm for the jaw and 5 mm for the link and gear arm.

**Mesh.** Linear (constant-strain) triangles from a small Delaunay mesher in [`scripts/fea2d.py`](scripts/fea2d.py), made finer at the pin holes:

| Part | Triangles | Element size (mm) | Element size at the holes (mm) |
|---|---:|---:|---:|
| jaw | 13 926 | 1.2 | 0.3 |
| link | 14 193 | 0.8 | 0.2 |
| gear arm | 9 270 | 1.0 | 0.25 to 0.3 |

**Loads** come from the statics of 4.1, for 1 N of grip, at seven object widths, with and without a payload:

- Pin forces act as a cosine-distributed bearing pressure on the loaded half of each hole.
- The pad force is spread along the pad-side edge of the jaw.
- One link carries half of the link force.
- One gear arm carries half of the force at A. Its axle takes the force and its four M2 screws take the torque.

**Supports.** The loads are in equilibrium, so three restraints are enough to stop rigid-body motion. Elements touching a restraint or the pad load are left out when the peak stress is read.

**Failure criteria:**

- Jaw and link: maximum principal stress = 45 MPa.
- Gear arm: the peak is bearing stress at its M2 screw holes, compared with 50 MPa.

**Linearity.** Stresses scale with the load, so [`data/fea_results_per_newton.csv`](data/fea_results_per_newton.csv) lists stress and deformation per newton of grip.

**Deformation** is shown relative to each part's own supports: pins A and C for the jaw, pivot B for the link, and the hub (axle and screws) for the gear arm.

**Solver check** (figure 11). A 100 mm square plate with a 10 mm hole in tension gives a stress concentration of **Kt = 3.09**. Theory gives 3.03 for this finite plate (Heywood) and 3.00 for an infinite one (Kirsch). A 2 % difference at a sharp stress peak is good enough for this study.

![FEA solver check](pictures/11_fea_validation_plate_with_hole.png)

**Figure 11.** Solver check on a textbook case: the stress along the section through the hole, divided by the applied stress, from this solver (points) and from Kirsch's exact solution (line).

### 4.5 Carrying capacity

For each object width, the grip at which every element fails is worked out: drive train, FEA parts, pins, axles, bearings and screws. All are listed in [`data/structure_limits_all_elements.csv`](data/structure_limits_all_elements.csv).

- The **structural limit** is the smallest of these.
- The **motor limit** is the grip the motor's torque produces through the worm and the linkage (4.2).
- Both are turned into payload with 2·μ·F/g.

## 5. Results

### 5.1 How motor torque becomes grip

![Kinematics and force flow](pictures/02_kinematics_lever_forces_tilt.png)

**Figure 2.**

- **a**: The gear torque needed per newton of grip is largest when the jaws are nearly closed. So narrow objects get the least grip from a given motor torque, and wide objects up to 5.6 times more.
- **b**: Pin loads are largest when closed: the link carries 4.3 times the grip in tension (5.3 times while holding a payload), and joint A 4.3 times (4.8 times).
- **c**: The pads tilt as the jaws open, up to 29°.

### 5.2 Jaw, link and gear arm: stress and bending

Each picture below shows the part at the grip that brings it to its own PETG limit. The worst case is a 5 mm object while holding a payload. The left panel shows stress and the right panel shows the bent shape.

![Jaw: stress and bending](pictures/03_fea_jaw_stress_and_bending.png)

**Figure 3. Jaw.** The jaw works as a short cantilever held by its two pins: the object pushes the pad outward and the jaw bends outward about pin C.

- **Where it fails:** the stress peaks on the inner wall of the C-pin bearing pocket (✕), with a band of high stress along the inner edge below it. It fails at ≈298 N of grip per jaw. At wider openings it is stronger, up to 409 N.
- **How it bends:** at 298 N the pad end moves 8.0 mm in PETG. At the grips the PETG drive train can actually make (7.7 to 27.3 N) it moves 0.21 to 0.60 mm. At the 15 RPM motor's stall grip it would move 0.96 to 2.67 mm, which is only possible with a metal drive train. Aluminium bends 35 times less.

![Link: stress and bending](pictures/04_fea_link_stress_and_bending.png)

**Figure 4. Link.** A tension member.

- **Where it fails:** the stress collects in the lug around pin C (✕), mostly as bearing stress at the hole. It fails at ≈193 N of grip.
- **How it bends:** it stretches 0.23 mm at that load, and 0.02 mm or less in service.

![Gear arm: stress and bending](pictures/05_fea_arm_stress_and_bending.png)

**Figure 5. Gear arm.** The long lobe from the hub to joint A bends.

- **Where it fails:** the highest stress is bearing stress at the M2 screw holes that pass the torque to the worm wheel (✕). It fails at ≈211 N of grip.
- **How it bends:** at that load the A end moves 1.7 mm relative to the hub, and 0.06 mm or less at the PETG drive limit.

**Margins.** Compare these with the grip at which the PETG worm fails at the same object width (7.7 N at 5 mm up to 27.3 N at 120 mm). The jaw has at least 15.0 times that grip, the link 15.2 times and the gear arm 27.4 times. In a PETG build the fingers are not where it fails.

### 5.3 The worm

![Worm torsion sections](pictures/06_worm_torsion_sections.png)

**Figure 6.** Torsional strength along the worm, from 153 CAD cross-sections:

- The threads give a steady 61 mm³.
- The weakest point is the neck at y = 8.85 mm: a Ø4.9 tube left around the Ø3 motor-shaft bore, at 18.5 mm³.
- A few sections in the thread failed to compute in the CAD kernel and are missing; they are nowhere near the minimum.

![Worm thrust path](pictures/09_worm_thrust_path_section.png)

**Figure 9.** Section through the worm axis.

- While gripping, the wheels push the worm towards the 688 bearing with 2·η·T_m (198 N at 3 kg·cm, dry).
- The Ø8 journal runs straight through the 688 with no shoulder, so the bearing cannot take that thrust.
- It goes into the N20 output shaft and gearbox until the worm's end, 0.6 mm away, rubs on the spacer floor.
- The worm's top face touches the N20 gearbox front plate, so the reverse thrust (opening) is carried there.

### 5.4 Drive-train limits

![Drive-train limits](pictures/07_drive_train_limits.png)

**Figure 7.** The motor torque at which each drive element fails. The dotted lines are the N20 stall torques. In PETG, the 60, 40 and 15 RPM motors can all exceed the D-bore's limit.

Motor torque at failure, in kg·cm, from [`data/drive_train_limits_motor_torque.csv`](data/drive_train_limits_motor_torque.csv):

| Element | PETG build | Aluminium build | Formula (section 4.3) |
|---|---:|---:|---|
| worm D-bore on the N20 shaft | **2.26** | 18.73 | crushing of the bore on half the shaft flat |
| worm-wheel teeth | 3.63 | 22.27 | Lewis bending, whole load on one tooth |
| worm neck (torsion) | 5.09 | 29.96 | shear limit × smallest torsion modulus |

### 5.5 Capacity against object width

![Capacity against object width](pictures/08_capacity_vs_object_width.png)

**Figure 8.** Payload each motor can hold at stall (coloured lines), and the structural limit (dashed line; the shaded area above it means something breaks).

- **a: PETG.** The 100 RPM motor stays below the structural limit at every width. The 60, 40 and 15 RPM motors go above it, so at stall they would break the worm.
- **b: Aluminium.** Every motor stalls before the structure fails.

## 6. Carrying capacity tables

All payloads are in kg, with no safety factor; the columns are object widths.

**Structural limit.** From [`data/capacity_structure.csv`](data/capacity_structure.csv). In the PETG build the worm D-bore fails first at every width.

| | 5 mm | 20 mm | 40 mm | 60 mm | 80 mm | 100 mm | 120 mm |
|---|---:|---:|---:|---:|---:|---:|---:|
| gear angle (°) | 36.18 | 39.98 | 45.8 | 52.75 | 61.4 | 72.96 | 92.58 |
| **PETG**: grip at failure (N per jaw) | 7.7 | 9.1 | 10.6 | 12.4 | 14.8 | 18.4 | 27.3 |
| **PETG**: payload (kg) | **0.79** | **0.93** | **1.08** | **1.27** | **1.51** | **1.88** | **2.79** |
| **Aluminium**: grip at failure (N per jaw) | 50.7 | 59.4 | 70.0 | 82.7 | 100.1 | 127.7 | 186.8 |
| **Aluminium**: payload (kg) | **5.17** | **6.06** | **7.14** | **8.44** | **10.20** | **13.02** | **19.05** |
| Aluminium: fails first | gear axle Ø6 | gear axle Ø6 | gear axle Ø6 | gear axle Ø6 | gear axle Ø6 | gear axle Ø6 | 684 bearings at C |

- **Brass pins** in the aluminium build lower the axle limit by 7 %: 4.81, 5.63, 6.64, 7.85, 9.49, 12.12 and 19.05 kg. The 120 mm case is still limited by the 684 bearings.
- **PETG elements in order**, at 5 mm: worm D-bore 8 N, worm-wheel teeth 12 N, worm neck 17 N, gear axle 51 N, 684 bearings 87 N. At 120 mm: 27 N, 44 N, 62 N, then the 684 bearings at 187 N.

**Motor limit.** From [`data/capacity_motor.csv`](data/capacity_motor.csv), dry worm, efficiency 0.336. The two italic rows repeat the structural limits for comparison.

| | 5 mm | 20 mm | 40 mm | 60 mm | 80 mm | 100 mm | 120 mm |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 RPM, rated 0.52 kg·cm | 0.19 | 0.21 | 0.25 | 0.29 | 0.35 | 0.43 | 0.64 |
| 100 RPM, stall 1.8 kg·cm | 0.66 | 0.74 | 0.86 | 1.01 | 1.20 | 1.49 | 2.22 |
| 60 RPM, rated 0.97 kg·cm | 0.36 | 0.40 | 0.46 | 0.54 | 0.65 | 0.80 | 1.19 |
| 60 RPM, stall 3 kg·cm | 1.10 | 1.23 | 1.43 | 1.68 | 2.00 | 2.49 | 3.69 |
| 40 RPM, rated 1.2 kg·cm | 0.44 | 0.49 | 0.57 | 0.67 | 0.80 | 0.99 | 1.48 |
| 40 RPM, stall 3 kg·cm | 1.10 | 1.23 | 1.43 | 1.68 | 2.00 | 2.49 | 3.69 |
| 15 RPM, rated 1.5 kg·cm | 0.55 | 0.61 | 0.72 | 0.84 | 1.00 | 1.24 | 1.85 |
| 15 RPM, stall 10 kg·cm | 3.67 | 4.10 | 4.77 | 5.59 | 6.67 | 8.29 | 12.32 |
| *structure limit, PETG* | *0.79* | *0.93* | *1.08* | *1.27* | *1.51* | *1.88* | *2.79* |
| *structure limit, aluminium* | *5.17* | *6.06* | *7.14* | *8.44* | *10.20* | *13.02* | *19.05* |

**What the gripper can really do is the smaller of the motor limit and the structural limit.** In PETG:

- the 100 RPM motor is always the limit;
- the 60, 40 and 15 RPM motors must be torque-limited (section 7, item 3), or the worm becomes the limit by breaking.

## 7. Design findings and recommendations

1. **Give the worm's thrust a shoulder** (figure 9, marker 9 in figure 10).
   - The gripping thrust, 198 N at 3 kg·cm and 659 N at the 15 RPM stall, currently goes into the N20 gearbox, which uses plain bushings and is not made for that.
   - Fix: add a step or collar on the worm that sits on the 688's inner ring, with the outer ring backed by the holder's floor. Or put a thrust washer between the worm's end and a hard face.
2. **Strengthen the worm-to-motor joint.** The PETG D-bore crushes at 2.26 kg·cm. Options:
   - a brass or aluminium worm (an aluminium bore takes 18.7 kg·cm);
   - a metal hub with a set screw, glued into the worm;
   - a longer engagement (the limit grows with engaged length);
   - a stronger filament.
3. **Match the motor torque to the weakest part.**
   - The 100 RPM N20 cannot break the PETG build, even at stall.
   - For the 60 or 40 RPM motors, limit the current so the shaft torque stays below about 2.2 kg·cm (about 75 % of stall). Find that current by test.
   - Use the 15 RPM motor only with a metal drive train or a strong current limit.
4. **Keep the worm dry, or re-check self-locking after lubricating.**
   - Dry PETG (μ ≈ 0.25) self-locks.
   - Greased (μ ≈ 0.12) it may back-drive and drop the object when the motor is off.
   - Grease also raises the efficiency to 0.52, which puts 54 % more torque on the teeth and fingers for the same motor torque.
5. **Countersinks.** The plates' M3 seats are 68° cones with a Ø6.0 × 0.6 mm recess. ISO 14581 screw heads are 90°, so make the seats 90° and the heads bear on their cone instead of their edge.
6. **Inner jaw spacers (restored in the Steps folder).** The 1 mm spacers between the inner rings of the two jaw bearings at A and C match the jaw's 1 mm centre lip between the outer rings. With them, the joint can be clamped without pushing the bearings sideways.
7. **Duplicate screw.** One M3 screw was in the front plate twice. It has been removed in the Steps folder (14 M3 screws).
8. **Aluminium build.**
   - The Ø6 SS304 gear axle becomes the limit. Hardened steel dowels (yield above 1000 MPa) would raise it several times over.
   - Then the 684 bearings at joint C (static rating 225 N) are next; check them for wide objects.
9. **On a robot arm, check out-of-plane loads.** Held sideways, the payload's weight bends the jaws and pins across the plates. The 2D analysis does not cover this (case F8 in section 8.2).

## 8. Limitations and what to check next

### 8.1 Limitations

- **2D model.** Plane stress at the mid-plane only. Out-of-plane loads, stresses through the thickness at the bearing seats, and screw preload are not modelled.
- **PETG is not uniform.** It is treated as isotropic and linear-elastic. Real prints are weaker across the layers and creep under a sustained load. A self-locked grip will relax over hours, and the clamping force will drop.
- **Static strength only.** No fatigue, impact or wear, and no allowance for the pads' compliance.
- **Contact by formula.** The worm checks are hand formulas: uniform pressure on the D-flat, the Lewis tooth formula with the whole load on one tooth, and torsion at the weakest section. They are fair for ranking, but their absolute values can be off by ±30 %.
- **Motor data** come from shop listings, not tests (section 3.2).

### 8.2 What to simulate in 3D (FreeCAD FEM or any solver)

**Common settings:**

- Second-order tetrahedra (Gmsh or Netgen), 1 mm maximum size, 0.3 mm at bores and at the D-bore.
- Run again with half the element size; results should change by less than 5 %.
- PETG: E = 2000 MPa, ν = 0.38.

**Reference loads.** They are given per unit, so results can be scaled and compared with the 2D values.

- **Per 1 N of grip** (5 mm object, with payload): pad force 1 N outward, normal to the pad face, plus 0.5 N along −y. Force on the jaw at A: (−0.111, −4.615) N. Link force: 5.17 N in tension along B→C.
- **Per 1 kg·cm of motor torque** (dry): 428.5 N·mm on each wheel, 33.0 N tangential tooth force, 65.9 N worm thrust.

| # | What | Set-up | Compare with |
|---|---|---|---|
| F1 | Worm: D-bore crushing and neck torsion | `Worm_m1d0_1start_N20` plus a Ø3 D-shaft (0.5 mm flat) as a second body, with contact between flat and bore. Fix the thread flanks at both mesh zones and apply 98.07 N·mm (1 kg·cm) to the shaft. | about 22 MPa average pressure on the flat and 5.3 MPa neck shear, per kg·cm |
| F2 | Worm-wheel tooth bending | `WormWheel_m1d0_26T_R`. Fix the bore and the four M2 holes. Put 33.0 N tangential plus 12 N radial on one tooth flank at the pitch circle (r = 13 mm), per kg·cm. | Lewis: 12.4 MPa per kg·cm |
| F3 | Jaw in 3D | `Jaw`. Fix the 694 seats (A) and 684 seats (C). Pad face: 10 N outward normal plus 5 N along −y. | 2D: 1.51 MPa maximum principal at the C pocket per 10 N; pin reactions about 46 N at A and 52 N at C |
| F4 | Link | `Link_R`. Fix bore B; pull bore C away from B with 25.9 N (10 N of grip). | 2D: 2.3 MPa at the C lug |
| F5 | Gear arm | `GearArm_R_Driven_Back`. Fix the axle bore and the four M2 holes; put 23 N at bore A, mostly along +y (10 N of grip). | 2D: 2.4 MPa von Mises at the M2 holes. Also check the neck of the lobe. |
| F6 | Ø6 gear axle (aluminium build) | Beam on the two 626 seats with the arm and wheel-mesh forces. Hand calculation is enough. | limit at 50.7 N of grip (5 mm object) |
| F7 | Frame plate | `Frame_Plate`. Fix the screw and standoff faces. Put the axle and link-pivot reactions in the 626 and 625 pockets (about 2.3 N and 2.6 N per newton of grip per plate, plus the wheel-mesh forces). | deflection at the worm mesh should stay below about 0.05 mm |
| F8 | Out-of-plane load (gripper held sideways on an arm) | Jaw or `SubAssembly_Finger_R`, with the payload's weight along z: m·g/2 per jaw at the pad, pins fixed. | not covered by the 2D model; new information |
| F9 | Vibration (optional) | Modal analysis of the gripper on its arm mount | first natural frequency against the motor and vehicle excitation |

### 8.3 Simple physical tests

- **D-bore crush test.** Hang weights on a lever on a printed worm on an N20 shaft until it slips.
- **Self-locking check.** Load the jaws with the motor unpowered, dry and greased.
- **Payload test.** Increase the payload until it slips at a few object widths. This gives the real pad friction coefficient.
- **Creep test.** Measure how much grip a held object loses over a few hours.

## 9. How to reproduce

```bash
pip install numpy scipy shapely matplotlib
python "Simulation and Analysis/scripts/run_analysis.py"
```

- **What it writes:** every table in `data/` (except the CAD-derived inputs) and pictures 02 to 08 and 11. It takes 10 to 60 seconds.
- **Tested with:** Python 3.13, numpy 2.5, scipy 1.18, shapely 2.2 and matplotlib 3.11.
- **To try other assumptions:** edit the constants at the top of `run_analysis.py` and run it again. These are the pad friction `MU_PAD`, the `MOTORS` table, the `PETG` and `ALU` material properties, `PIN_YIELD` and the object `WIDTHS`.
- **CAD-derived inputs:** the outlines, worm sections and worm axial profile were cut from the STEP assembly with CadQuery (OpenCascade):
  - Outlines at mid-thickness in the closed pose: jaw at z = 20.5 mm, link and gear arm at z = 15.5 mm.
  - Worm sections every 0.25 mm normal to its axis.
  - The axial profile from 0.05 mm slices.
- **Pictures 01, 09 and 10** were drawn from the same model. The scripts for those steps depend on our CAD workspace and are not included. Their outputs are in `data/`, so nobody needs CAD software to run the analysis.

## 10. Files in this folder

| Path | What it is |
|---|---|
| `README.md` | this report |
| `pictures/01_mechanism_four_bar.png` | the four-bar, closed and at 120 mm |
| `pictures/02_kinematics_lever_forces_tilt.png` | lever arm, pin forces and pad tilt against opening |
| `pictures/03_fea_jaw_stress_and_bending.png` | jaw: stress at failure and bent shape |
| `pictures/04_fea_link_stress_and_bending.png` | link: stress at failure and bent shape |
| `pictures/05_fea_arm_stress_and_bending.png` | gear arm: stress at failure and bent shape |
| `pictures/06_worm_torsion_sections.png` | worm torsion modulus along its axis |
| `pictures/07_drive_train_limits.png` | motor torque at which each drive element fails |
| `pictures/08_capacity_vs_object_width.png` | payload against object width: motors and structure |
| `pictures/09_worm_thrust_path_section.png` | section through the worm: where the thrust goes |
| `pictures/10_failure_locations_overview.png` | map of failure locations, in order |
| `pictures/11_fea_validation_plate_with_hole.png` | FEA solver check against theory |
| `data/materials.csv` | material properties used |
| `data/kinematics.csv` | per 0.5° of gear angle: opening, pad tilt, lever arm, pin forces per N of grip |
| `data/fea_results_per_newton.csv` | FEA peak stresses and deformation per N of grip, 7 widths × 2 load cases × 3 parts |
| `data/drive_train_limits_motor_torque.csv` | motor torque limits of the D-bore, teeth and neck |
| `data/structure_limits_all_elements.csv` | grip and payload at failure of every element, per width and build |
| `data/capacity_structure.csv` | first three failures per width and build |
| `data/capacity_motor.csv` | grip and payload at rated and stall torque per motor and width |
| `data/worm_sections.csv` | worm cross-sections (from CAD) |
| `data/worm_axial_profile.json` | worm axial section (from CAD), for figure 9 |
| `data/outlines/*.json` | mid-plane outlines of the jaw, link and gear arm (from CAD), the FEA geometry |
| `scripts/run_analysis.py` | the whole analysis: numbers, tables, pictures 02 to 08 and 11 |
| `scripts/gripper_linkage.py` | four-bar kinematics and statics |
| `scripts/fea2d.py` | 2D mesher and plane-stress solver |

## 11. Sources

**Motor data:**

- robu.in, N20 100 RPM: <https://robu.in/product/n20-micro-gear-100rpm-6v-dc-motor-high-torque/>
- robu.in, N20 12 V 60 RPM: <https://robu.in/product/n20-12v-60-rpm-micro-metal-gear-box-dc-motor/>
- robu.in, N20 40 RPM (staging copy of the listing): <https://stg.robu.in/?p=268861>
- E-S Motor N20 40 RPM (RobotShop): <https://robotshop.com/products/e-s-motor-n20-micro-metal-gearmotor-w-20mm-length-m3-screw-shaft-3v-40rpm>
- Zbotic, N20 15 RPM, 1:1000: <https://zbotic.in/product/high-torque-n20-6v-15rpm-micro-dc-metal-gear-reduction-motor-reduction-ratio-11000/>
- NFP N20 gear motor data: <https://microdcmotors.com/product/2-4v-5v-12v-n20-miniature-gear-reducer-motor-model-nfp-gm12-n20pa>
- robu.in category of N20 motors without encoder: <https://robu.in/product-category/micro-gear-motor-without-encoder/>

**Methods.** These are standard machine-design and elasticity results found in textbooks such as Shigley's *Mechanical Engineering Design* and *Peterson's Stress Concentration Factors*:

- worm efficiency and self-locking;
- the Lewis tooth-bending formula;
- pin bending;
- the Kirsch and Heywood stress concentration at a hole.

## 12. Glossary

- **Four-bar linkage**: four bars joined by four pins. Here the frame (ground), the gear arm (crank), the jaw (coupler) and the link (rocker).
- **Worm drive**: a screw (the worm) turning a gear (the worm wheel). It gives a large reduction in one stage.
- **Lead angle λ**: the angle of the worm's thread.
- **Self-locking**: the gear cannot turn the worm backwards, so the grip holds with the motor off.
- **D-bore / D-shaft**: a shaft with one flat face, and the matching hole that drives it.
- **Stall torque**: the motor's torque when it is held still, a short peak.
- **Rated torque**: the torque the motor can deliver continuously.
- **FEA**: finite-element analysis, which splits a part into small elements and solves for stress and deformation.
- **Plane stress**: a 2D model for thin plates loaded in their own plane.
- **Von Mises stress**: a single number combining all the stress components, used for ductile failure.
- **Maximum principal stress**: the largest tensile stress at a point, used for brittle failure.
- **Bearing stress**: the contact pressure between a pin or screw and the hole wall.
- **Kt**: stress concentration factor, the peak stress at a notch or hole divided by the nominal stress.
- **C0**: a ball bearing's static load rating, the radial load above which permanent dents form.
- **Payload**: weight held by friction; here 2·μ·F/g with μ = 0.5.
