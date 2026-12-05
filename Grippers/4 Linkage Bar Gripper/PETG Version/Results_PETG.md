# Simulation results: 4 linkage bar gripper, PETG version

This page sums up the 3D finite-element analysis (FEA) of the 3D-printed gripper in [`PETG Version`](PETG%20Version/CAD/Step%20Files/Assemblies/Assembly_GripperV5d6_N20_3DPrinted.step) (Gripper V5.6, N20 motor). It answers three questions:

1. **Which TPU should the pads be printed in: 95A, 85A or 60A?** ([section 2](#2-tpu-pad-grades-95a-85a-and-60a-compared))
2. **How hard do different loads work the PETG parts?** ([section 3](#3-the-petg-parts-under-different-loads))
3. **How does the N20 motor behave with different loads?** ([section 4](#4-the-n20-motor-at-different-loads))

> **Status:** an engineering estimate from simulation. Nothing has been load-tested yet, and no safety factor is applied to any number on this page.

## Contents

1. [The set-up in brief](#1-the-set-up-in-brief)
2. [TPU pad grades 95A, 85A and 60A compared](#2-tpu-pad-grades-95a-85a-and-60a-compared)
3. [The PETG parts under different loads](#3-the-petg-parts-under-different-loads)
4. [The N20 motor at different loads](#4-the-n20-motor-at-different-loads)
5. [Recommendations](#5-recommendations)
6. [Limitations and simple tests](#6-limitations-and-simple-tests)
7. [Sources](#7-sources)

## Main findings

- **The pad grade changes the pads and the grip, not the PETG structure.** Softer TPU squeezes more and touches the container over a longer length, so less friction is needed to hold the 1 L olive-oil bottle. The PETG parts' stresses stay within a few per cent from one grade to another.
- **TPU 85A is the best compromise on these numbers.** It holds the oil bottle, which 95A just lets slip, at strains a linear model still describes fairly on round containers. TPU 60A grips best on paper, but it is squeezed far beyond what the model can describe, so it needs a real test first.
- **The links are the PETG parts to watch.** A bottle held from the side bends them out of plane to 28 MPa, a safety factor of about 1.6 against PETG's 45 MPa. Where the object sits on the pad matters as much as its weight.
- **The N20 is set by its current limit, not by the load.** It closes the jaws freely in 3 to 4 s, then stalls on the object at the 2.2 kg·cm limit, about 0.57 A. The self-locking worm then holds the grip with the motor off. The can needs about a third of that torque; the two bottles need three-quarters of it or more.
- **The worm's neck is the most stressed spot of the whole gripper** (about 99 MPa at a sharp corner, whatever the load). It needs a fillet.

## 1. The set-up in brief

**The gripper.** Each of the two fingers is a four-bar linkage: a jaw, a front and a back link, and a front and a back gear arm. A 12 V N20 gear motor (60 RPM) turns a single-start PETG worm, which drives two 26-tooth worm wheels; each wheel carries the two gear arms of one finger. The worm is dry, and a dry PETG worm is self-locking, so the jaws keep their grip when the motor stops.

**The motor setting.** The motor current is limited so that its output torque stays at **2.2 kg·cm**, just under the 2.26 kg·cm at which the PETG worm's D-bore would start to crush on the motor shaft. Through the worm (about 34 % efficient when dry) that gives 943 N·mm on each worm wheel.

**The pads.** Each jaw carries a TPU pad with 11 cells behind a 1.6 mm skin. The pads are printed onto the jaws with beam interlocking (Bambu Studio), so each pad is bonded to its jaw over 953 mm².

**The loads.** Three real containers, held from the side with the gripper horizontal and its front plate up, so the weight pulls across the plates:

| Load | Shape | Mass | Jaw opening |
|---|---|---:|---:|
| US 12 oz can, 355 mL | round, Ø66.1 mm | 0.394 kg | 66 mm |
| Marasca olive-oil bottle, 1 L | square, 74.5 mm, corners R 13 mm | 1.495 kg | 74.5 mm |
| Chartreuse bottle, 70 cl | round, Ø82 mm | 1.350 kg | 82 mm |

**How it was solved.**

- Fifteen PETG parts were meshed with quadratic tetrahedra and solved one by one, each with the joint forces of the part before it: jaws, links, gear arms, worm wheels, worm and frame plates.
- Each jaw and its pad were meshed together as one part with two materials, bonded where they meet.
- The pad's contact with the container was solved on the pad's section, with the jaw angle as an unknown. The jaws close past first touch until the squeezed pads push back with the motor's grip force.
- All materials are linear elastic: PETG E = 2000 MPa; TPU 95A E = 26 MPa, 85A 12 MPa and 60A 3.61 MPa. The pads' friction coefficient is taken as **0.5**, a typical value for TPU on dry glass or aluminium, assumed, not measured.

![The gripper holding the three containers, stress colours](Results_PETG_pictures/04_gripper_holding_three_containers.png)

**Figure 1.** The gripper holding the can, the olive-oil bottle and the Chartreuse bottle from the side, with TPU 85A pads. Colour is von Mises stress in the PETG parts, on one 0–30 MPa scale. The shapes are drawn 5 times larger than the deformation. The front frame plate is hidden so that the links, arms and wheels can be seen.

## 2. TPU pad grades 95A, 85A and 60A compared

The same gripper, motor setting and loads were solved three times, once for each pad grade.

![Key numbers for the three pad grades](Results_PETG_pictures/01_grade_comparison.png)

**Figure 2.** The key numbers for each pad grade and container.

- **a, b, c:** how far the pad squeezes, how long the contact is and how high the contact pressure gets.
- **d:** the largest compressive strain in the pad. The dashed line, at about 20 %, is roughly where a linear model stops describing TPU well.
- **e:** the friction coefficient the pads need to hold the container. The dashed line is the 0.5 assumed for TPU: above it, the container slips.
- **f:** the largest shear stress the pad passes to the jaw across the printed bond.

Each cell below gives can / olive-oil bottle / Chartreuse:

| | TPU 95A | TPU 85A | TPU 60A |
|---|---|---|---|
| TPU modulus E (MPa) | 26 | 12 | 3.61 |
| grip per jaw (N) | 13.1 / 24.4 / 15.6 | 13.0 / 23.9 / 15.5 | 12.6 / 22.5 / 14.9 |
| friction coefficient needed | 0.29 / **0.52** / **0.53** | 0.27 / 0.48 / **0.52** | 0.24 / 0.40 / **0.51** |
| holds at a friction coefficient of 0.5? | yes / no / no | yes / yes / no | yes / yes / just no |
| jaws close past first touch (°) | 0.29 / 0.64 / 0.35 | 0.53 / 1.19 / 0.63 | 1.33 / 2.85 / 1.55 |
| pad squeeze at mid-height (mm) | 0.42 / 0.66 / 0.45 | 0.76 / 1.27 / 0.81 | 1.93 / 3.50 / 2.01 |
| contact length along the pad (mm) | 4.9 / 3.2 / 6.3 | 7.7 / 5.6 / 9.2 | 13.5 / 9.9 / 15.8 |
| peak contact pressure (MPa) | 0.57 / 1.38 / 0.54 | 0.37 / 1.09 / 0.37 | 0.27 / 0.79 / 0.27 |
| largest compressive strain in the pad (%) | 9 / 13 / 10 | 15 / 27 / 18 | 36 / 78 / 43 |
| bond: largest tension (MPa) | 0.21 / 0.51 / 0.47 | 0.22 / 0.46 / 0.42 | 0.22 / 0.37 / 0.31 |
| bond: largest shear (MPa) | 0.37 / 1.37 / 0.54 | 0.31 / 1.29 / 0.46 | 0.24 / 1.05 / 0.36 |
| jaw: peak von Mises (MPa) | 2.6 / 9.4 / 5.0 | 2.5 / 9.2 / 5.0 | 2.5 / 7.6 / 5.0 |
| links: peak max principal (MPa) | 8.8 / 23.8 / 28.1 | 8.8 / 24.0 / 28.2 | 8.8 / 24.3 / 28.3 |

![The squeezed pad sections for the three grades, at true scale](Results_PETG_pictures/02_pad_sections_three_grades.png)

**Figure 3.** A section through each pad, squeezed by each container, at true scale. Nothing is magnified.

- Colour: compressive strain in the TPU, on one scale for all nine panels.
- Blue: the container's outline. Grey dashes: the pad before it is squeezed.
- The olive-oil bottle is square: its rounded corner presses on the end of the pad nearest the gripper's palm (the left edge of the middle row).

![Pad squeeze along the pad in 3D, three grades](Results_PETG_pictures/03_pad_squeeze_3d_three_grades.png)

**Figure 4.** How far each pad squeezes along its length, at mid-height, from the 3D model of the jaw with its bonded pad.

**What the softer pads change:**

1. **Squeeze and contact.** Going from 95A to 85A roughly doubles the squeeze: 0.76 to 1.27 mm against 0.42 to 0.66 mm. The contact becomes 1.5 to 1.8 times as long. With 60A the pad squeezes 1.9 to 3.5 mm over a contact 2.5 to 3 times as long as with 95A, at about half the peak pressure. The soft pad wraps the container instead of pressing on it at one rib (figure 3).
2. **Grip.**
   - Softer pads let the jaws close further past first touch. Because the four-bar is not a parallelogram, the pads lean 13 to 19° at these openings, and their push tends to squeeze a container out toward the jaw tips. Closing further makes the pads lean a little less, so less of the friction is spent stopping the container from squeezing out.
   - The olive-oil bottle then needs a friction coefficient of 0.52 with 95A (it slips), 0.48 with 85A and 0.40 with 60A.
   - The Chartreuse needs 0.51 to 0.53 with every grade, so it sits right at the edge of 0.5. The can holds easily with every grade.
   - Softer TPU may also be grippier, which this analysis does not include.
3. **Strain, and how far to trust the pad numbers.**
   - TPU 95A stays near 10 %, where a linear model is reliable.
   - TPU 85A reaches 15 to 18 % on the round containers, still a fair guide, and 27 % at the oil bottle's corner, where it is only an approximation.
   - TPU 60A reaches 36 to 78 %, far beyond what a linear model can describe. A real 60A pad stiffens when squeezed hard, and its thin ribs may buckle and let the cells close up, so its squeeze and strain numbers are rough indications only.
4. **The pads roll under the weight.** The friction that carries the weight tilts each pad's working part downward. So the contact pressure grows toward the pad's top edge: by about 30 % for the can and by 87 to 100 % for the bottles. With 60A, the bottles' pads would lift off along their bottom edge.
5. **The printed bond is lightly loaded with every grade.**
   - Its largest shear is 1.37, 1.29 and 1.05 MPa (95A, 85A, 60A), all at the oil bottle's corner. That is well below the TPU's own yield stress: 8.6 MPa for Ultimaker TPU 95A and 4 MPa for AzureFilm 85A. No 60A data sheet found gives one.
   - The peaks sit on the bond's edges at the pad's top and bottom faces. There, the slicer leaves two layers without interlocking beams.
6. **The PETG parts hardly notice the grade.** The motor sets the grip force, and the container's weight sets the load across the plates, whatever the pad's stiffness. The only clear change is the sharp-corner peak in the jaw at the oil bottle's corner: 9.4, 9.2 and 7.6 MPa (95A, 85A, 60A).

**Which grade?**

| Grade | For | Against |
|---|---|---|
| TPU 95A | the most predictable: strains near 10 %, smallest squeeze | the olive-oil bottle slips at a friction coefficient of 0.5 |
| **TPU 85A** | holds the olive-oil bottle; strains of 15 to 27 % | the Chartreuse still slips, just; the oil-bottle corner strain is past the linear range |
| TPU 60A | grips best on paper; gentlest contact | squeezed to 36 to 78 %, far beyond the model; the bottles' pads lift off at the bottom edge; untested |

On these numbers TPU 85A is a fair choice. A slip test with printed pads ([section 6](#6-limitations-and-simple-tests)) should confirm it.

## 3. The PETG parts under different loads

This section uses the TPU 85A results. With the other two grades every PETG part's peak stress changes by no more than about 6 %, except the jaw's sharp-corner peak (section 2).

![Peak stresses and displacements of the PETG parts for the three loads](Results_PETG_pictures/05_petg_stress_and_deflection_by_load.png)

**Figure 5.** The PETG parts for each load.

- **a:** the highest max principal stress in each part group. The dashed line is PETG's tensile strength, 45 MPa.
- **b:** the largest displacement in each part group.
- Bars are for TPU 85A pads; the whiskers span the three pad grades.
- The worm is left out: see item 5 below.

| Part group | Can (0.39 kg) | Olive-oil bottle (1.50 kg) | Chartreuse (1.35 kg) |
|---|---:|---:|---:|
| links: max principal (MPa) / safety factor | 8.8 / 5.1 | 24.0 / 1.9 | **28.2 / 1.6** |
| links: displacement at the jaw end (mm) | 0.23 | 0.69 | 0.81 |
| frame plates, at their M3 screws: max principal (MPa) | 17.5 | 31.8 | 34.0 |
| frame plates, more than 5 mm from the screws: von Mises (MPa) | 4.0 | 7.3 | 8.6 |
| frame plates: displacement (mm) | 0.40 | 1.01 | 1.14 |
| gear arms: max principal (MPa) | 3.6 | 7.6 | 9.7 |
| worm wheels: max principal / von Mises (MPa) | 12.9 / 14.8 | 11.0 / 14.0 | 10.6 / 15.1 |
| jaws: max principal (MPa) | 2.2 | 6.3 | 4.7 |
| jaws: displacement relative to their pins (mm) | 0.36 | 0.28 | 0.66 |
| worm neck corner: von Mises (MPa) | 98 | 99 | 99 |

Safety factors are against PETG's 45 MPa tensile strength. Printed parts are weaker across their layers, so treat these as upper bounds.

**What the loads do:**

1. **The links carry the weight across the plates.**
   - Each pad holds half the container's weight by friction, along the pad face. The jaw's two pins pass that load to the links and gear arms as an out-of-plane couple.
   - The 5 mm links take it in bending: 28.2 MPa with the Chartreuse, a safety factor of about 1.6, with 0.8 mm of deflection at the jaw end.
   - The link stress grows with the weight, not with the grip force, and it is the largest of all the finger parts.
2. **The lighter Chartreuse loads the links more than the heavier olive-oil bottle.**
   - The friction that carries the weight acts where the container touches the pad. The round Chartreuse touches the pad at its centre, 33 mm from its palm end. The square bottle's corner touches about 2 mm from the palm end, close to the jaw's pins.
   - So each newton of weight on a pad tilts the jaw by 27.6 N·mm at its main pin with the Chartreuse, against 17.2 N·mm with the oil bottle: 183 against 126 N·mm in all.
   - **Where an object sits on the pads matters as much as how heavy it is.** Heavy objects held near the palm are kinder to the links than lighter ones held out at the pad's centre.
3. **The frame plates** peak where they are screwed to the motor cover: up to 34 MPa right at the M3 screws, but below 9 MPa a few millimetres away. Each plate was solved on its own, without the other plate, the motor cover and the spacers, so its 1.1 mm deflection is an upper bound.
4. **The gear arms and worm wheels** stay below 16 MPa in every case.
   - The worm-wheel stress is nearly the same for all three loads: the motor's torque, not the weight, loads the teeth, and the torque is the same 2.2 kg·cm every time.
   - The peaks are at the tooth roots next to the worm.
5. **The worm's neck corner** is the most stressed point of the whole gripper in every case, at about 99 MPa von Mises.
   - It is the sharp step from the worm's Ø4.6 mm root to its Ø8 mm hub. The motor shaft passes both the 220 N·mm motor torque and the worm's 145 N axial thrust through it.
   - A sharp corner has no finite peak stress in a model, so 99 MPa overstates the real stress. But it marks the weak spot, and it does not depend on the load.
6. **The jaws** are lightly stressed (2 to 6 MPa away from corners), with one hot spot.
   - The square bottle's corner presses the pad at its palm end, and the bonded pad's end wall loads the sharp inner corner where the jaw's finger leaves the jaw.
   - That corner reaches 9.2 MPa von Mises at its sharpest point and 2.8 MPa a millimetre away (figure 6).

![Stress in the jaw and its bonded pad for the three loads](Results_PETG_pictures/06_jaw_stress_three_loads.png)

**Figure 6.** The right jaw with its bonded TPU 85A pad, cut through at the pad's bottom face (left) and at mid-height (right), for each container.

- Colour: von Mises stress on one 0–4 MPa scale, in the jaw and in the pad.
- The pad face is at the bottom of each panel, and the container (grey dots) presses on it from below.
- The label marks the jaw's highest stress on that cut, at the inner corner loaded by the olive-oil bottle.

## 4. The N20 motor at different loads

### 4.1 From motor torque to grip

The motor's torque reaches the pads in four steps:

1. The N20 turns the worm.
2. The worm turns both worm wheels 26 times slower. Each wheel gets half the motor torque, times the worm's efficiency, about 0.34 dry.
3. The four-bar linkage turns each wheel's torque into grip.
4. At the 2.2 kg·cm limit, that is 943 N·mm on each wheel and a 145 N axial push on the worm.

How much grip a kilogram-centimetre buys depends on where the container touches the pad. Near the palm end, the linkage gives more grip per unit of torque:

| | Can | Olive-oil bottle | Chartreuse |
|---|---:|---:|---:|
| grip per jaw at the 2.2 kg·cm limit, TPU 85A (N) | 13.0 | 23.9 | 15.5 |
| grip per kg·cm of motor torque (N) | 5.9 | 10.9 | 7.0 |
| where the container touches the pad | pad centre | its corner, 2 mm from the palm end | pad centre |

### 4.2 Torque needed for each load

To hold a container, the friction on each pad must carry two things: half the weight, and the push that would squeeze the container out toward the jaw tips. The grip and the squeeze-out push both grow in proportion to the motor torque; the weight does not. So the torque needed grows in a straight line with the payload's mass.

![Motor torque needed against payload, for the three container shapes](Results_PETG_pictures/07_motor_torque_needed_vs_payload.png)

**Figure 7.** The N20 output torque needed to hold a payload of the same shape and size as each container, with a pad friction coefficient of 0.5.

- Dots: the real containers.
- Dashed line: the 2.2 kg·cm current limit. Dotted line: the motor's rated (continuous) torque, 0.97 kg·cm.
- Each line is scaled from that case's 2.2 kg·cm solution. That ignores the small change in contact point with grip, so it is a first estimate.

### 4.3 How the motor behaves

![N20 speed and current against torque, with the load cases](Results_PETG_pictures/08_n20_motor_curve_operating_points.png)

**Figure 8.** Output speed (**a**) and current (**b**) of the 12 V 60 RPM N20 against its output torque, as straight lines between no load and stall.

- Coloured bars: the torque each container needs (figure 7), over the three pad grades.
- Dashed line: the 2.2 kg·cm current limit. Red band: torques at which the PETG worm's D-bore would fail.
- Motor data: 60 RPM (taken as the no-load speed), 3.0 kg·cm and 0.75 A at stall (robu.in listing), 0.06 A with no load.

A grip goes like this:

1. **Closing.** With nothing between the jaws, the motor runs at about 60 RPM and draws about 0.06 A. The worm wheels turn at about 14° per second, so the full stroke takes about 5.4 s. From wide open (pad centres 126 mm apart) the pads reach the can after about 4.0 s, the Chartreuse after 3.6 s and the olive-oil bottle after 3.0 s.
2. **Squeezing.** Once the pads touch, the torque rises and the motor slows. It closes the jaws another 0.5 to 1.2° (TPU 85A; 1.3 to 2.9° with 60A), which takes a fraction of a second.
3. **Stalling at the limit.** At 2.2 kg·cm the current limit stops the motor. By the listing's numbers that is about **0.57 A** at 12 V; the motor would be turning at 16 RPM at that torque if it were not stopped.
4. **Holding.** The dry worm is self-locking, so the jaws keep their grip with the motor switched off. Holding draws no current.

Whatever the load, the motor ends at the same 2.2 kg·cm. What changes from load to load is how much of that torque the grip really needs:

| | Can | Olive-oil bottle | Chartreuse |
|---|---:|---:|---:|
| mass (kg) | 0.394 | 1.495 | 1.350 |
| torque needed to hold, 95A / 85A / 60A (kg·cm) | 0.77 / 0.75 / 0.74 | **2.51** / 2.06 / 1.64 | **2.39 / 2.33 / 2.27** |
| current at that torque, 95A / 85A / 60A (A) | 0.24 / 0.23 / 0.23 | 0.64 / 0.53 / 0.44 | 0.61 / 0.60 / 0.58 |
| speed at that torque, TPU 85A (RPM) | 45 | 19 | 13 |
| heaviest container of this shape held at 2.2 kg·cm, 95A / 85A / 60A (kg) | 1.13 / 1.16 / 1.17 | 1.31 / 1.60 / 2.01 | 1.24 / 1.27 / 1.31 |
| time from wide open to touching (s) | 4.0 | 3.0 | 3.6 |

Bold: more than the 2.2 kg·cm the motor is allowed. These containers slip at a friction coefficient of 0.5.

**What this means for the motor:**

1. **Light objects use a fraction of the motor.** The can needs about 0.75 kg·cm, less than the motor's rated torque. At the 2.2 kg·cm limit, a can-shaped object could weigh up to about 1.15 kg. For light objects only, a lower current limit would still hold them with a gentler squeeze: for example about 0.3 A, which gives about 1.0 kg·cm.
2. **Heavy bottles need all of it or more.**
   - The olive-oil bottle needs 2.06 kg·cm with 85A pads and 1.64 with 60A, so it holds. With 95A pads it needs 2.51 kg·cm: more than the limit, and more than the 2.26 kg·cm the worm's D-bore can take.
   - The Chartreuse needs 2.27 to 2.39 kg·cm with every grade, so it slips just. A grippier pad surface would fix it; more motor torque would not, because the PETG worm is already at its limit.
3. **The current limit is the important setting.**
   - Without it, the motor would stall at up to 3.0 kg·cm and the PETG worm would fail first.
   - The listing's numbers put the limit at about 0.57 A at 12 V. Stall current varies from motor to motor, so measure yours: for example, a lever on the output shaft pressing on a kitchen scale at a few currents. Then set the limit for 2.2 kg·cm.
4. **Keep the worm dry.** The worm self-locks while its friction coefficient stays above about 0.13. Dry PETG on PETG is well above that, but grease could bring it close and let the jaws back-drive.

## 5. Recommendations

1. **Print the pads in TPU 85A**, and confirm with a slip test. Use 60A only after testing printed 60A pads.
2. **Strengthen the links** if the gripper will hold bottles from the side. Thicker links, or front and back links set further apart along the pins, would lower their 28 MPa.
3. **Give the worm's neck a fillet** of 0.5 mm or more. Also give the worm's thrust a shoulder or bearing, so that the 145 N push does not pass through the thin neck and into the N20 gearbox.
4. **Round the inner corner at the pad's palm end**, about 1 mm in both the jaw and the pad. That would remove the jaw's hot spot and relieve the bond's most loaded point.
5. **Keep beam interlocking on.** If pads peel in use, lower the slicer's interlocking boundary avoidance, or let the pad wrap a little over the finger's top and bottom edges.
6. **Set and measure the motor current limit** (section 4.3). Keep the worm dry.

## 6. Limitations and simple tests

**Limitations:**

- **Materials.** Every material is linear elastic. That is fair for TPU 95A, a fair guide for 85A on round containers, and only a rough guide for 60A. PETG is treated as isotropic, but real prints are weaker across their layers and creep under a constant load, so a self-locked grip relaxes over hours.
- **Friction.** The pad friction coefficient of 0.5 is assumed. Whether a bottle holds depends on it more than on anything else here.
- **Motor.** The motor numbers come from shop listings, and the motor is modelled with straight speed and current lines. The torque needed for each load (figure 7) is scaled from the 2.2 kg·cm solutions.
- **Model scope.** The analysis is static at 1 g: no shocks, no fatigue, no gripper self-weight. Joints are idealised, and each frame plate is solved on its own.

**Simple tests:**

- **Payload test:** add weight to a container until it slips, held from the side. This measures the real pad friction.
- **Current-limit test:** measure the motor's stall torque at a few current settings (section 4.3).
- **Squeeze test:** press a pad against a can with a known force and measure how far it squeezes. This checks the TPU stiffness.
- **Peel test:** print a short strip of jaw with its interlocked pad and pull the pad off. This checks the bond.

**Full reports.** Each pad grade has its own full 3D report, with data tables, scripts and a FreeCAD FEM set-up, in [`PETG Version/3D Simulation and Analysis`](PETG%20Version/3D%20Simulation%20and%20Analysis/README.md):

- [TPU 95A](PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2095A/README.md)
- [TPU 85A](PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2085A/README.md)
- [TPU 60A](PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2060A/README.md)

The ParaView result files are in the separate `Gripper_3D_FEA_ParaView` package, one folder per grade.

## 7. Sources

- N20 12 V 60 RPM gear motor: rated torque 0.97 kg·cm, stall torque 3 kg·cm, stall current 0.75 A ([robu.in](https://robu.in/?p=75037)); no-load current 0.06 A ([TNTE](https://www.tntecomp.com/products/n20-12v-60-rpm-micro-metal-gear-motor)).
- Ultimaker TPU 95A technical data sheet: tensile modulus 26 MPa, yield stress 8.6 MPa (ASTM D638): <https://www.utwente.nl/en/rpl/Data%20sheets/Ultimaker%203/TPU%2095A.pdf>
- AzureFilm Flexible 85A data sheet: tensile modulus 12 MPa, yield stress 4 MPa at 65 % elongation (ASTM D638): <https://azurefilm.com/wp-content/uploads/2023/10/Flexible_85A_TDS-2.pdf>
- 3DXFLEX TPU 85A data sheet: tensile modulus 12 MPa (ASTM D638): <https://cdn.shopify.com/s/files/1/0625/4185/6821/files/3DXFLEX_TPU_85A_TDS_v1.0.pdf>
- Gent's relation between Shore A hardness and Young's modulus, used for TPU 60A: <https://en.wikipedia.org/wiki/Shore_durometer>
- Bambu Studio beam interlocking: <https://wiki.bambulab.com/en/software/bambu-studio/beam-interlocking>
