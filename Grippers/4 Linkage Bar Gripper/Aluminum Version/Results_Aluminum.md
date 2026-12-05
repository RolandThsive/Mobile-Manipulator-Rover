# Simulation results: 4 linkage bar gripper, aluminium version

This page sums up the 3D finite-element analysis (FEA) of the aluminium build of the gripper, [`Assembly_GripperV5d6_N20_AluminumSheet.step`](CAD/Step%20Files/Assemblies/Assembly_GripperV5d6_N20_AluminumSheet.step) (Gripper V5.6, N20 motor). It repeats the [PETG Version's analysis](../PETG%20Version/Results_PETG.md) with the same containers and the same method, and answers four questions:

1. **Which TPU should the pads be: 95A, 85A or 60A?** ([section 2](#2-tpu-pad-grades-95a-85a-and-60a-compared))
2. **How hard do different loads work the aluminium parts?** ([section 3](#3-the-aluminium-parts-under-different-loads))
3. **How does the N20 motor behave with different loads?** ([section 4](#4-the-n20-motor-at-different-loads))
4. **What changes against the PETG Version?** ([section 5](#5-petg-and-aluminium-compared))

> **Status:** an engineering estimate from simulation. Nothing has been load-tested yet, and no safety factor is applied to any number on this page; the safety factors quoted are the aluminium's yield strength divided by the computed stress.

## Contents

1. [The set-up in brief](#1-the-set-up-in-brief)
2. [TPU pad grades 95A, 85A and 60A compared](#2-tpu-pad-grades-95a-85a-and-60a-compared)
3. [The aluminium parts under different loads](#3-the-aluminium-parts-under-different-loads)
4. [The N20 motor at different loads](#4-the-n20-motor-at-different-loads)
5. [PETG and aluminium compared](#5-petg-and-aluminium-compared)
6. [Recommendations](#6-recommendations)
7. [Limitations and simple tests](#7-limitations-and-simple-tests)
8. [Sources](#8-sources)

## Main findings

- **The aluminium parts are far from yielding.** Apart from the worm, every part keeps a safety factor of 9 or more against the 276 MPa yield of 6061-T6, with every pad grade and load. The links, the most stressed finger parts, reach 17.5 to 17.6 MPa with the Chartreuse; the frame plates 30.2 to 30.4 MPa at their screws.
- **The motor can push to stall, and the bottles hold.** The aluminium worm takes the N20's full 3.0 kg·cm, where the PETG Version's printed worm limited it to 2.2 kg·cm. Each jaw grips 1.36 to 1.37 times as hard, and every container holds at a pad friction coefficient of 0.5 with every grade.
- **TPU 85A is the pad to start with.** It holds all three containers with more friction margin than 95A, at strains a linear model still describes fairly on round containers.
- **The pads are glued, and the glue line is lightly loaded.** Each pad wraps the tip of its jaw and is glued over 1941 mm². The largest tension across the glue is 1.52 MPa and the largest shear 0.79 MPa, against 12 MPa for a cyanoacrylate lap joint on aluminium.
- **Mind the worm drive and the motor.** Every load here assumes a worm friction coefficient of 0.25. Bare, dry aluminium on aluminium galls and would waste most of the motor's torque, so the worm needs grease or a bronze or brass wheel. And nothing stops the motor before it stalls at 0.75 A: switch it off once the jaws stop; the self-locking worm keeps the grip.

## 1. The set-up in brief

**The gripper.** The same linkage as the PETG Version: each finger is a four-bar linkage (a jaw, a front and a back link, a front and a back gear arm), driven by a 12 V N20 gear motor (60 RPM) through a single-start worm and two 26-tooth worm wheels. Every designed part is taken as **6061-T6 aluminium**, the worm and worm wheels included; the frame plates are flat 6 mm plates. The worm drive is self-locking as long as its friction coefficient stays above about 0.13, so the jaws keep their grip when the motor stops.

**The motor setting.** The PETG Version had to limit the motor to 2.2 kg·cm, because its printed worm's D-bore would crush on the motor shaft at 2.26 kg·cm. An aluminium worm's D-bore would only start to yield at about 17 kg·cm, so here the motor pushes until it stalls, at **3.0 kg·cm**. Through the worm (taken with a friction coefficient of 0.25, efficiency 0.34, as in the PETG Version) that gives 1285 N·mm on each worm wheel and pushes the worm along its axis with 198 N.

**The pads.** TPU cannot be printed onto aluminium, so each pad is a part of its own: it slides over the tip of the jaw's finger like a glove and is glued on. Its working part has the same 11 cells behind a 1.6 mm skin as the PETG Version's pad, but it also covers the finger's top and bottom faces with 2 mm flanges, so it is 13 mm tall instead of 9 mm, and it is glued over 1941 mm² (the printed bond covered 953 mm²).

**The loads.** The PETG Version's three containers, held from the side with the gripper horizontal and its front plate up, so the weight pulls across the plates:

| Load | Shape | Mass | Jaw opening |
|---|---|---:|---:|
| US 12 oz can, 355 mL | round, Ø66.1 mm | 0.394 kg | 66 mm |
| Marasca olive-oil bottle, 1 L | square, 74.5 mm, corners R 13 mm | 1.495 kg | 74.5 mm |
| Chartreuse bottle, 70 cl | round, Ø82 mm | 1.350 kg | 82 mm |

**How it was solved.**

- Fifteen aluminium parts were meshed with quadratic tetrahedra and solved one by one, each with the joint forces of the part before it: jaws, links, gear arms, worm wheels, worm and frame plates.
- Each jaw and its pad were meshed together as one part with two materials, joined where they are glued.
- The pad's contact with the container was solved on the pad's section, with the jaw angle as an unknown. The jaws close past first touch until the squeezed pads push back with the motor's grip force.
- All materials are linear elastic: aluminium E = 68 900 MPa (yield 276 MPa); TPU 95A E = 26 MPa, 85A 12 MPa and 60A 3.61 MPa. The pads' friction coefficient is taken as **0.5**, a typical value for TPU on dry glass or aluminium, assumed, not measured.

![The gripper holding the three containers, stress colours](Results_Aluminum_pictures/04_gripper_holding_three_containers.png)

**Figure 1.** The gripper holding the can, the olive-oil bottle and the Chartreuse bottle from the side, with TPU 85A pads. Colour is von Mises stress in the aluminium parts. The shapes are drawn many times larger than the deformation, which is tiny in aluminium (the factor is in the colour key). The front frame plate is hidden so that the links, arms and wheels can be seen.

## 2. TPU pad grades 95A, 85A and 60A compared

The same gripper, motor setting and loads were solved three times, once for each pad grade.

![Key numbers for the three pad grades](Results_Aluminum_pictures/01_grade_comparison.png)

**Figure 2.** The key numbers for each pad grade and container.

- **a, b, c:** how far the pad squeezes, how long the contact is and how high the contact pressure gets.
- **d:** the largest compressive strain in the pad. The dashed line, at about 20 %, is roughly where a linear model stops describing TPU well.
- **e:** the friction coefficient the pads need to hold the container. The dashed line is the 0.5 assumed for TPU: above it, the container slips.
- **f:** the largest shear stress the pad passes to the jaw across the glue line.

Each cell below gives can / olive-oil bottle / Chartreuse:

| | TPU 95A | TPU 85A | TPU 60A |
|---|---|---|---|
| TPU modulus E (MPa) | 26 | 12 | 3.61 |
| grip per jaw (N) | 17.9 / 33.4 / 21.3 | 17.7 / 32.7 / 21.1 | 17.2 / 30.8 / 20.4 |
| friction coefficient needed | 0.27 / 0.47 / 0.44 | 0.25 / 0.44 / 0.43 | 0.22 / 0.33 / 0.41 |
| holds at a friction coefficient of 0.5? | yes / yes / yes | yes / yes / yes | yes / yes / yes |
| jaws close past first touch (°) | 0.28 / 0.60 / 0.33 | 0.51 / 1.14 / 0.60 | 1.28 / 2.75 / 1.49 |
| pad squeeze at mid-height (mm) | 0.39 / 0.63 / 0.42 | 0.71 / 1.23 / 0.75 | 1.81 / 3.38 / 1.88 |
| contact length along the pad (mm) | 4.7 / 2.9 / 6.1 | 7.5 / 5.5 / 9.0 | 12.7 / 9.6 / 15.6 |
| peak contact pressure (MPa) | 0.56 / 1.33 / 0.53 | 0.36 / 1.05 / 0.36 | 0.25 / 0.76 / 0.26 |
| largest compressive strain in the pad (%) | 8 / 9 / 9 | 14 / 18 / 15 | 32 / 48 / 36 |
| pressure at the pad's top edge, above the mean (%) | 14 / 51 / 44 | 15 / 52 / 48 | 18 / 58 / 55 |
| glue line: largest tension (MPa) | 1.04 / 1.52 / 1.38 | 0.86 / 1.43 / 1.14 | 0.67 / 1.22 / 0.91 |
| glue line: largest shear (MPa) | 0.24 / 0.79 / 0.31 | 0.20 / 0.73 / 0.26 | 0.16 / 0.56 / 0.21 |
| jaw: peak von Mises (MPa) | 7.0 / 16.4 / 9.0 | 5.8 / 15.3 / 7.5 | 4.5 / 12.0 / 5.7 |
| links: peak von Mises (MPa) | 5.6 / 15.0 / 17.5 | 5.7 / 15.1 / 17.5 | 5.7 / 15.2 / 17.6 |

![The squeezed pad sections for the three grades, at true scale](Results_Aluminum_pictures/02_pad_sections_three_grades.png)

**Figure 3.** A section through each pad, squeezed by each container, at true scale. Nothing is magnified.

- Colour: compressive strain in the TPU, on one scale for all nine panels.
- Blue: the container's outline. Grey dashes: the pad before it is squeezed.
- The olive-oil bottle is square: its rounded corner presses on the end of the pad nearest the gripper's palm (the left edge of the middle row).

![Pad squeeze along the pad in 3D, three grades](Results_Aluminum_pictures/03_pad_squeeze_3d_three_grades.png)

**Figure 4.** How far each pad squeezes along its length, at mid-height, from the 3D model of the jaw with its glued pad.

**What the softer pads change:**

1. **Squeeze and contact.** TPU 95A squeezes 0.39 to 0.63 mm, 85A 0.71 to 1.23 mm and 60A 1.81 to 3.38 mm. The contact becomes 1.5 to 1.9 times as long with 85A and 2.5 to 3.3 times with 60A, and the peak pressure drops. The soft pad wraps the container instead of pressing on it at one rib (figure 3).
2. **Grip.**
   - Softer pads let the jaws close further past first touch. Because the four-bar is not a parallelogram, the pads lean 13 to 19° at these openings, and their push tends to squeeze a container out toward the jaw tips. Closing further makes the pads lean a little less, so less of the friction is spent stopping the container from squeezing out.
   - The olive-oil bottle then needs a friction coefficient of 0.47, 0.44, 0.33 and the Chartreuse 0.44, 0.43, 0.41 (95A, 85A, 60A); the can needs 0.22 to 0.27.
   - With the motor at its stall torque every grade holds every container at 0.5; the stiffest pad has the least margin.
   - Softer TPU may also be grippier, which this analysis does not include.
3. **Strain, and how far to trust the pad numbers.**
   - TPU 95A stays at 8 to 9 %, where a linear model is reliable.
   - TPU 85A reaches 14 to 18 %, still a fair guide on the round containers.
   - TPU 60A reaches 32 to 48 %, far beyond what a linear model can describe. A real 60A pad stiffens when squeezed hard, and its thin ribs may buckle and let the cells close up, so its squeeze and strain numbers are rough indications only.
4. **The pads roll less than the PETG Version's.** The friction that carries the weight tilts each pad's working part downward, so the contact pressure grows toward the pad's top edge: by 14 to 51 % with 95A, 15 to 52 % with 85A and 18 to 58 % with 60A (can to bottles). The PETG Version's printed pads, without flanges, needed 28 to 100 % with 95A.
5. **The glue line is lightly loaded with every grade.** Its largest tension is 1.52, 1.43, 1.22 MPa (95A, 85A, 60A, oil bottle) and its largest shear 0.79, 0.73, 0.56 MPa. The tension peaks where the squeezed working part pushes the flanges off the finger's top and bottom faces. TPU 95A itself yields at 8.6 MPa and AzureFilm 85A at 4 MPa.
6. **The aluminium parts hardly notice the grade.** The motor sets the grip force and the weight sets the load across the plates. The links reach 17.5, 17.5, 17.6 MPa with the Chartreuse (95A, 85A, 60A).

**Which grade?**

| Grade | For | Against |
|---|---|---|
| TPU 95A | the most predictable: strains near 10 %, smallest squeeze; holds every container | the least friction margin on the oil bottle (0.47 needed) |
| **TPU 85A** | more friction margin (oil bottle 0.44); strains of 14 to 18 % | larger squeeze than 95A |
| TPU 60A | grips best on paper; gentlest contact | squeezed to 32 to 48 %, far beyond the model; untested |

On these numbers TPU 85A is a fair choice. A slip test with real pads ([section 7](#7-limitations-and-simple-tests)) should confirm it.

## 3. The aluminium parts under different loads

This section uses the TPU 85A results. With the other two grades every aluminium part's peak stress changes by no more than a few per cent, except the jaw's sharp-corner peak (section 2).

![Peak stresses and displacements of the aluminium parts for the three loads](Results_Aluminum_pictures/05_aluminium_stress_and_deflection_by_load.png)

**Figure 5.** The aluminium parts for each load.

- **a:** the highest von Mises stress in each part group. Aluminium 6061-T6 yields at 276 MPa, far off this scale.
- **b:** the largest displacement in each part group.
- Bars are for TPU 85A pads; the whiskers span the three pad grades.
- The worm is left out: see item 5 below.

| Part group | Can (0.39 kg) | Olive-oil bottle (1.50 kg) | Chartreuse (1.35 kg) |
|---|---:|---:|---:|
| links: von Mises (MPa) / safety factor | 5.7 / 49 | 15.1 / 18 | 17.5 / 16 |
| links: max principal (MPa) | 8.4 | 22.4 | 26.0 |
| links: displacement at the jaw end (mm) | 0.007 | 0.021 | 0.024 |
| frame plates, at their M3 screws: von Mises (MPa) / safety factor | 18.8 / 15 | 28.2 / 10 | 30.2 / 9 |
| frame plates: displacement (mm) | 0.014 | 0.031 | 0.034 |
| gear arms: von Mises (MPa) | 4.4 | 6.9 | 8.2 |
| worm wheels: von Mises (MPa) | 20.4 | 19.2 | 20.6 |
| jaws: von Mises (MPa) | 5.8 | 15.3 | 7.5 |
| jaws: displacement relative to their pins (mm) | 0.014 | 0.010 | 0.022 |
| worm neck corner: von Mises (MPa) | 136 | 135 | 135 |

Safety factors are against the 276 MPa yield strength of 6061-T6 (von Mises).

**What the loads do:**

1. **The links carry the weight across the plates.**
   - Each pad holds half the container's weight by friction, along the pad face. The jaw's two pins pass that load to the links and gear arms as an out-of-plane couple.
   - The 5 mm links take it in bending: 17.5 MPa von Mises with the Chartreuse, a safety factor of 16, with 0.024 mm of deflection at the jaw end (0.81 mm in the PETG Version).
   - The link stress grows with the weight, not with the grip force, so it is about the same as in the PETG Version (28.2 MPa max principal there, 26.0 here); aluminium is six times as strong.
2. **Where an object sits on the pads matters as much as its weight.** The round Chartreuse touches the pad at its centre, 33 mm from its palm end; the square bottle's corner touches about 1.8 mm from the palm end, close to the jaw's pins. So the lighter Chartreuse bends the links more than the heavier olive-oil bottle (17.5 against 15.1 MPa).
3. **The frame plates** peak where they are screwed to the motor cover: up to 30.2 MPa, a safety factor of 9. Each plate was solved on its own, without the other plate, the motor cover and the spacers, so its 0.034 mm deflection is an upper bound.
4. **The gear arms and worm wheels** stay below 21 MPa in every case. The worm-wheel stress is nearly the same for all three loads: the motor's torque, not the weight, loads the teeth, and the torque is the same 3.0 kg·cm every time.
5. **The worm's neck corner** is the most stressed point of the whole gripper in every case, at about 135 MPa von Mises.
   - It is the sharp step from the worm's Ø4.6 mm root to its Ø8 mm hub. The motor shaft passes both the 294 N·mm stall torque and the worm's 198 N axial thrust through it.
   - A sharp corner has no finite peak stress in a model, so the number overstates the real stress; even so it stays below the 276 MPa yield. A fillet would take it out.
6. **The jaws** are lightly stressed, with two hot spots.
   - For the round containers the peak sits on the finger's bottom edge right behind the contact, which the pad's flange wraps: 5.8 MPa (can) and 7.5 MPa (Chartreuse).
   - The square bottle's corner presses the pad's end wall against the sharp inner corner where the jaw's finger leaves the jaw: 15.3 MPa at its sharpest point and 8.9 MPa a millimetre away (figure 6).

![Stress in the jaw and its glued pad for the three loads](Results_Aluminum_pictures/06_jaw_stress_three_loads.png)

**Figure 6.** The right jaw with its glued TPU 85A pad, cut just above the jaw's bottom face (left) and at mid-height (right), for each container.

- Colour: von Mises stress, on separate scales in the jaw (aluminium) and in the pad (TPU).
- The pad face is at the bottom of each panel, and the container (grey dots) presses on it from below.

## 4. The N20 motor at different loads

### 4.1 From motor torque to grip

The motor's torque reaches the pads in four steps:

1. The N20 turns the worm.
2. The worm turns both worm wheels 26 times slower. Each wheel gets half the motor torque, times the worm's efficiency, about 0.34 with the friction coefficient assumed here.
3. The four-bar linkage turns each wheel's torque into grip.
4. At the 3.0 kg·cm stall torque, that is 1285 N·mm on each wheel and a 198 N axial push on the worm.

How much grip a kilogram-centimetre buys depends on where the container touches the pad. Near the palm end, the linkage gives more grip per unit of torque:

| | Can | Olive-oil bottle | Chartreuse |
|---|---:|---:|---:|
| grip per jaw at the 3.0 kg·cm stall torque, TPU 85A (N) | 17.7 | 32.7 | 21.1 |
| grip per kg·cm of motor torque (N) | 5.9 | 10.9 | 7.0 |
| where the container touches the pad | pad centre | its corner, 1.8 mm from the palm end | pad centre |

### 4.2 Torque needed for each load

To hold a container, the friction on each pad must carry two things: half the weight, and the push that would squeeze the container out toward the jaw tips. The grip and the squeeze-out push both grow in proportion to the motor torque; the weight does not. So the torque needed grows in a straight line with the payload's mass.

![Motor torque needed against payload, for the three container shapes](Results_Aluminum_pictures/07_motor_torque_needed_vs_payload.png)

**Figure 7.** The N20 output torque needed to hold a payload of the same shape and size as each container, with a pad friction coefficient of 0.5.

- Dots: the real containers.
- Dashed line: the 3.0 kg·cm stall torque. Red dotted line: the PETG Version's 2.2 kg·cm limit, for comparison. Grey dotted line: the motor's rated (continuous) torque, 0.97 kg·cm.
- Each line is scaled from that case's 3.0 kg·cm solution. That ignores the small change in contact point with grip, so it is a first estimate.

### 4.3 How the motor behaves

![N20 speed and current against torque, with the load cases](Results_Aluminum_pictures/08_n20_motor_curve_operating_points.png)

**Figure 8.** Output speed (**a**) and current (**b**) of the 12 V 60 RPM N20 against its output torque, as straight lines between no load and stall.

- Coloured bars: the torque each container needs (figure 7), over the three pad grades.
- Motor data: 60 RPM (taken as the no-load speed), 3.0 kg·cm and 0.75 A at stall (robu.in listing), 0.06 A with no load.

A grip goes like this:

1. **Closing.** With nothing between the jaws, the motor runs at about 60 RPM and draws about 0.06 A. The worm wheels turn at about 14° per second, so the full stroke takes about 5.4 s. From wide open (pad centres 126 mm apart) the pads reach the can after about 4.0 s, the Chartreuse after 3.6 s and the olive-oil bottle after 3.0 s.
2. **Squeezing.** Once the pads touch, the torque rises and the motor slows. It closes the jaws another 0.5 to 1.1° (TPU 85A), which takes a fraction of a second.
3. **Stalling.** The motor stops when it reaches its stall torque, 3.0 kg·cm, drawing its stall current, about **0.75 A** at 12 V. Nothing in the aluminium build needs a lower limit.
4. **Holding.** The worm is self-locking (with the friction coefficient assumed here), so the jaws keep their grip with the motor switched off. Holding then draws no current. Left on at stall, the motor keeps drawing 0.75 A and heats up: switch it off.

Whatever the load, the motor ends at the same 3.0 kg·cm. What changes from load to load is how much of that torque the grip really needs:

| | Can | Olive-oil bottle | Chartreuse |
|---|---:|---:|---:|
| mass (kg) | 0.394 | 1.495 | 1.350 |
| torque needed to hold, 95A / 85A / 60A (kg·cm) | 0.77 / 0.75 / 0.74 | 2.51 / 2.10 / 1.64 | 2.40 / 2.34 / 2.28 |
| current at that torque, 95A / 85A / 60A (A) | 0.24 / 0.23 / 0.23 | 0.64 / 0.54 / 0.44 | 0.61 / 0.60 / 0.58 |
| speed at that torque, TPU 85A (RPM) | 45 | 18 | 13 |
| heaviest container of this shape held at 3.0 kg·cm, 95A / 85A / 60A (kg) | 1.54 / 1.58 / 1.60 | 1.79 / 2.14 / 2.73 | 1.69 / 1.73 / 1.78 |
| time from wide open to touching (s) | 4.0 | 3.0 | 3.6 |

Every container needs less than the 3.0 kg·cm stall torque, so every one holds at a friction coefficient of 0.5.

**What this means for the motor:**

1. **Light objects use a fraction of the motor.** The can needs about 0.75 kg·cm, less than the motor's rated torque. At the stall torque, a can-shaped object could weigh up to about 1.5 to 1.6 kg.
2. **The bottles use most of it.** The olive-oil bottle needs 2.51, 2.10, 1.64 kg·cm and the Chartreuse 2.40, 2.34, 2.28 kg·cm (95A, 85A, 60A), against the 3.0 kg·cm stall torque: both hold, with a margin of 20 to 32 %.
3. **Stop the motor at stall.** The motor runs on until it stalls on the object, at 0.75 A. Measure the stall current of your motor (it varies from motor to motor), detect the stall (the current jumps, the speed drops) and switch the motor off: the self-locking worm keeps the grip. Or set a current limit a little above what the heaviest object needs.
4. **Keep the worm drive well lubricated, and self-locking.** The worm self-locks while its friction coefficient stays above about 0.13. Greased aluminium on aluminium is about 0.3, which keeps it self-locking and gives 12 % less grip than computed here; clean, dry aluminium on aluminium (1.05 to 1.35) would leave only 21 to 28 % of the grip and gall the flanks.

## 5. PETG and aluminium compared

![PETG and aluminium compared, same pad grade](Results_Aluminum_pictures/09_petg_vs_aluminium.png)

**Figure 9.** The two builds with TPU 85A pads: grip per jaw (**a**), friction coefficient needed (**b**), and the highest stress over the three loads as a share of the material's strength (**c**): PETG max principal stress against its 45 MPa tensile strength, aluminium von Mises stress against its 276 MPa yield.

With TPU 85A pads, can / olive-oil bottle / Chartreuse:

| | PETG Version | Aluminium Version |
|---|---|---|
| motor torque at the end of the grip (kg·cm) | 2.2 (current limit, printed worm) | 3.0 (stall) |
| grip per jaw (N) | 13.0 / 23.9 / 15.5 | 17.7 / 32.7 / 21.1 |
| friction coefficient needed | 0.27 / 0.48 / **0.52** | 0.25 / 0.44 / 0.43 |
| pad squeeze at mid-height (mm) | 0.76 / 1.27 / 0.81 | 0.71 / 1.23 / 0.75 |
| pressure at the pad's top edge, above the mean (%) | 31 / 100 / 95 | 15 / 52 / 48 |
| pad bond: area (mm²), largest tension / shear (MPa) | 953 printed: 0.22 / 0.31 · 0.46 / 1.29 · 0.42 / 0.46 | 1941 glued: 0.86 / 0.20 · 1.43 / 0.73 · 1.14 / 0.26 |
| jaw: displacement relative to its pins (mm) | 0.36 / 0.28 / 0.66 | 0.014 / 0.010 / 0.022 |
| links: peak stress (MPa) and share of strength | 8.8 / 24.0 / 28.2 (max principal), 63 % of 45 MPa | 5.7 / 15.1 / 17.5 (von Mises), 6 % of 276 MPa |
| frame plates: peak stress (MPa) and share of strength | 17.5 / 31.8 / 34.0, 75 % | 18.8 / 28.2 / 30.2, 11 % |
| frame plates: displacement (mm) | 0.40 / 1.01 / 1.14 | 0.014 / 0.031 / 0.034 |
| worm neck corner (MPa) | 98 / 99 / 99 | 136 / 135 / 135 |

**What changes:**

1. **The aluminium build can use the whole motor.** That is 1.36 to 1.37 times the grip, so the bottles that slipped in the PETG Version hold here.
2. **The structure stops being the limit.** The printed links used 63 % of PETG's strength, and the printed frame plates 75 % right at their screws; the aluminium parts use at most 11 % of the aluminium's yield. The stresses themselves are of the same order, because the weight, not the grip, bends the fingers.
3. **It is about 30 times stiffer.** Every part deflects a few hundredths of a millimetre at most.
4. **The pads are glued, not printed on.** The wrap-around pad rolls less under the weight; its glue line sees more tension than the printed bond, but far less than a glue joint can take.
5. **New things to watch:** the worm drive's lubrication (aluminium on aluminium), the motor sitting at stall, and the quality of the glue joint.

## 6. Recommendations

1. **Make the pads in TPU 85A**, glue them over their whole inside (flanges included), and confirm the grip with a slip test. Use 60A only after testing real 60A pads.
2. **Lubricate the worm drive, or make the worm wheels of bronze or brass.** Dry aluminium on aluminium galls and wastes most of the motor's torque; greased, the drive keeps about 88 % of the grip computed here and stays self-locking.
3. **Switch the motor off once it stalls on the object**, or limit its current a little above what the heaviest object needs; the self-locking worm holds the grip.
4. **Give the worm's neck a fillet** of 0.5 mm or more, and give the worm's 198 N axial push a shoulder or bearing so that it does not pass through the neck and into the N20 gearbox.
5. **Round the inner corner at the pad's palm end**, about 1 mm in both the jaw and the pad, to remove the jaw's hot spot under the square bottle's corner and relieve the glue there.
6. **Prepare the glue joint:** degrease and roughen the aluminium, and use a glue made for TPU or rubber on metal (a cyanoacrylate for plastics and rubbers with a primer, or a flexible polyurethane or MS-polymer glue).

## 7. Limitations and simple tests

**Limitations:**

- **Materials.** Every material is linear elastic. That is exact for the aluminium parts, which all stay far below yield, fair for TPU 95A, a fair guide for 85A on round containers, and only a rough guide for 60A. Every designed part is taken as 6061-T6; if the worm and wheels are printed instead, the PETG Version's 2.2 kg·cm limit applies again.
- **Friction.** The pad friction coefficient of 0.5 and the worm drive's 0.25 are assumed. Whether a bottle holds depends on the first, and the grip force itself on the second.
- **Glue.** The pads are taken as perfectly glued over their whole inside. The real joint depends on the glue and the surface preparation, and gaps in it would raise the stresses elsewhere.
- **Motor.** The motor numbers come from shop listings, and the motor is modelled with straight speed and current lines. The torque needed for each load (figure 7) is scaled from the 3.0 kg·cm solutions.
- **Model scope.** The analysis is static at 1 g: no shocks, no fatigue, no gripper self-weight. Joints are idealised, and each frame plate is solved on its own.

**Simple tests:**

- **Payload test:** add weight to a container until it slips, held from the side. This measures the real pad friction.
- **Grip-force test:** with the motor at stall, measure the force between the pads (a thin load cell). This checks the worm drive's efficiency, which sets every load here.
- **Squeeze test:** press a pad against a can with a known force and measure how far it squeezes. This checks the TPU stiffness.
- **Peel test:** glue a pad onto an aluminium strip as in production and pull it off. This checks the glue joint.

**Full reports.** Each pad grade has its own full 3D report, with data tables, scripts and a FreeCAD FEM set-up, in [`3D Simulation and Analysis`](3D%20Simulation%20and%20Analysis/README.md):

- [TPU 95A](3D%20Simulation%20and%20Analysis/TPU%2095A/README.md)
- [TPU 85A](3D%20Simulation%20and%20Analysis/TPU%2085A/README.md)
- [TPU 60A](3D%20Simulation%20and%20Analysis/TPU%2060A/README.md)

The ParaView result files are in the separate `Aluminum_Gripper_3D_FEA_ParaView` package, one folder per grade.

## 8. Sources

- Aluminium 6061-T6 (ASM data sheet, via Aerospace Specification Metals): yield strength 276 MPa, modulus 68.9 GPa, Poisson's ratio 0.33, bearing yield 386 MPa: <https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf>
- LOCTITE 406 technical data sheet: lap shear strength 12 MPa on etched aluminium (ISO 4587): <https://hydraquip.co.uk/wp-content/uploads/techsheets/Hydraquip_Technical_Data_Sheet_TS67936.pdf>
- Engineering ToolBox, friction coefficients: aluminium on aluminium 1.05 to 1.35 clean and dry, 0.3 lubricated: <https://engineeringtoolbox.com/friction-coefficients-d_778.html>
- N20 12 V 60 RPM gear motor: rated torque 0.97 kg·cm, stall torque 3 kg·cm, stall current 0.75 A ([robu.in](https://robu.in/?p=75037)); no-load current 0.06 A ([TNTE](https://www.tntecomp.com/products/n20-12v-60-rpm-micro-metal-gear-motor)).
- Ultimaker TPU 95A technical data sheet: tensile modulus 26 MPa, yield stress 8.6 MPa (ASTM D638): <https://www.utwente.nl/en/rpl/Data%20sheets/Ultimaker%203/TPU%2095A.pdf>
- AzureFilm Flexible 85A data sheet: tensile modulus 12 MPa, yield stress 4 MPa at 65 % elongation (ASTM D638): <https://azurefilm.com/wp-content/uploads/2023/10/Flexible_85A_TDS-2.pdf>
- 3DXFLEX TPU 85A data sheet: tensile modulus 12 MPa (ASTM D638): <https://cdn.shopify.com/s/files/1/0625/4185/6821/files/3DXFLEX_TPU_85A_TDS_v1.0.pdf>
- Gent's relation between Shore A hardness and Young's modulus, used for TPU 60A: <https://en.wikipedia.org/wiki/Shore_durometer>
