# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6), Aluminium Version, TPU 85A pads

This folder is the 3D finite-element study of the aluminium build of the gripper, `Assembly_GripperV5d6_N20_AluminumSheet.step` (in [`../../CAD/Step Files/Assemblies`](../../CAD/Step%20Files/Assemblies)), with TPU 85A pads. It repeats the study of the 3D-printed build ([`PETG Version`](../../../PETG%20Version/3D%20Simulation%20and%20Analysis/README.md)) with the same containers, the same method and the same scripts, and answers:

1. What happens when the aluminium gripper holds a real container from the side, now that the motor may push up to its stall torque?
2. How far do the TPU pads squeeze, and where do they touch the container?
3. The pads are separate parts that wrap the tips of the jaws and are glued on. How does the load pass from pad to jaw, and how hard is the glue line worked?
4. Which part is the most stressed in 3D, and how far is it from yielding?

> **Status:** an engineering estimate from 3D finite-element analysis (FEA) of three containers held from the side. Nothing has been load-tested yet. **No safety factor is applied anywhere**; the safety factors quoted are the 6061-T6 yield strength divided by the computed stress.

> **This version: TPU 85A pads (E = 12.00 MPa).** Everything in this folder is for pads moulded or printed in TPU 85A and glued to the aluminium jaws: the jaws' angle, the grip force, every part's stresses, the pads' squeeze and the glue line. The same study with TPU 95A pads is in [`../TPU 95A`](../TPU%2095A/README.md) and with TPU 60A pads in [`../TPU 60A`](../TPU%2060A/README.md); the method and the files are the same in all three. The PETG Version's report for the same pad grade is [here](../../../PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2085A/README.md).

## Contents

1. [Summary](#1-summary)
2. [Load cases](#2-load-cases)
3. [Method](#3-method)
4. [Results](#4-results)
5. [Checks](#5-checks)
6. [Design findings and recommendations](#6-design-findings-and-recommendations)
7. [Limitations and what to check next](#7-limitations-and-what-to-check-next)
8. [How to reproduce](#8-how-to-reproduce)
9. [Files in this folder](#9-files-in-this-folder)
10. [Sources](#10-sources)
11. [Glossary](#11-glossary)

## 1. Summary

The gripper holds three containers from the side, front plate up, so the weight acts along −z. Every designed part is 6061-T6 aluminium, the 60 RPM N20 pushes up to its stall torque of 3.0 kg·cm, and the pads are TPU 85A, glued to the jaws.

| | Can 355 mL | Olive-oil bottle 1 L | Chartreuse 70 cl |
|---|---:|---:|---:|
| grip per jaw (N) | 17.7 | 32.7 | 21.1 |
| friction coefficient needed (TPU gives about 0.5) | 0.25 | 0.44 | 0.43 |
| links: peak von Mises (MPa) / safety factor against yield | 5.7 / 49 | 15.1 / 18 | 17.5 / 16 |
| frame plates, at their M3 screws: peak von Mises (MPa) / safety factor | 18.8 / 15 | 28.2 / 10 | 30.2 / 9 |
| jaw (aluminium): peak von Mises (MPa) / safety factor | 5.8 / 47 | 15.3 / 18 | 7.5 / 37 |
| pad (TPU 85A): squeeze at mid-height, 3D / 2D plane strain (mm) | 0.71 / 0.67 | 1.23 / 0.96 | 0.75 / 0.70 |
| pad: largest compressive strain, 3D (%) | 14 | 18 | 15 |
| glue line between pad and jaw: largest tension / shear (MPa) | 0.86 / 0.20 | 1.43 / 0.73 | 1.14 / 0.26 |
| PETG Version with TPU 85A pads (2.2 kg·cm): grip per jaw (N) / friction coefficient needed | 13.0 / 0.27 | 23.9 / 0.48 | 15.5 / 0.52 |
| against TPU 95A: squeeze / contact length (times) | 1.8 / 1.6 | 1.9 / 1.9 | 1.8 / 1.5 |

The main findings:

- **The aluminium parts are far from yielding.** Apart from the worm, every part keeps a safety factor of 9 or more against the 276 MPa yield of 6061-T6; the most stressed are the frame plates (30.2 MPa von Mises at their M3 screws, section 4.1). The worm's sharp neck corner reaches 136 MPa, a stress singularity, and still stays below yield.
- **More grip than the PETG Version.** The aluminium worm lets the motor push to its 3.0 kg·cm stall torque, so each jaw grips 1.37 times as hard as with the PETG Version's 2.2 kg·cm limit (17.7, 32.7, 21.1 N). The friction coefficient needed drops to 0.25, 0.44, 0.43: every container holds at μ = 0.5 (section 2).
- **The pads squeeze 0.71 to 1.23 mm (TPU 85A)**, about as much as the PETG Version's printed pads (0.76 to 1.27 mm): the taller 13 mm pad face spreads the larger force (section 4.3).
- **The wrap-around pad rolls less under the weight.** The friction that carries the weight tilts each pad, so the contact pressure grows toward its top edge: by 15, 52, 48 % here, against 31, 100, 95 % for the PETG Version's printed pad.
- **Strain: 14 to 18 %.** A linear model is a fair guide below about 20 %, an approximation above.
- **The glue line is lightly loaded.** Its largest tension is 0.86 to 1.43 MPa and its largest shear 0.20 to 0.73 MPa, against 12 MPa for a cyanoacrylate lap joint on aluminium and 4 MPa at which TPU 85A yields. The tension peaks where the squeezed pad pushes its flanges off the finger (section 4.4).
- **Mind the worm drive.** Every load here assumes the worm drive's friction coefficient is 0.25. Bare aluminium on aluminium galls and is far more grippy when dry; grease the worm, or make the wheels of bronze or brass (section 6).

## 2. Load cases

The three containers of the PETG Version's study, held from the side as loads:

| Container | Model | Mass | Held at |
|---|---|---|---|
| US 12 oz can, 355 mL | 211 body, 202 end, double seam, stay-on tab | 0.394 kg | body, Ø66.1, 61 mm up |
| 1 L Marasca olive-oil bottle | square 74.5 mm glass (corners R 13), ROPP 31.5 aluminium cap | 1.495 kg | flats, 74.5, at its centre of gravity |
| Chartreuse 70 cl | Ø82 glass, bar-top cork stopper, capsule | 1.350 kg | body, Ø82, at its centre of gravity |

The ParaView package `Aluminum_Gripper_3D_FEA_ParaView/TPU 85A/containers/` has them placed between the jaws for every case.

**Side grip.** The gripper is horizontal with its front plate up, and the jaws close on the container. The weight acts along −z, across the plates. Each pad carries half of it by friction, and that friction bends the jaws, links and arms out of their plane.

**Where the pads touch.** The linkage is the same as in the PETG Version, and the four-bar is not a parallelogram, so the pads lean as the jaws open: by 13 to 19° at these openings. Two things follow.

- A round container touches a leaning pad where the pad face is tangent to it, and the contact force points at the container's axis. The two pads' forces then push the container toward the jaw tips. The container stays put only if pad friction also holds that, so the total force on each pad is horizontal (along x).
- A flat face cannot touch a leaning pad at its centre. The square bottle touches each pad first with its rounded vertical edge (R 13 mm), near the pad's palm end, and the jaws stop further open than the flat-to-flat width suggests.

The round containers are placed so that they first touch each pad at its centre, the design contact point. The square bottle is centred on the pads.

**Grip force.** In the PETG Version the N20 had to be current-limited to 2.2 kg·cm, because the printed worm's D-bore would crush on the motor shaft at 2.26 kg·cm. An aluminium worm takes the motor's torque easily: its D-bore would start to yield in bearing at about 17 kg·cm. So here the motor pushes until it stalls, at **3.0 kg·cm**, the stall torque of the 60 RPM N20 (shop listing, section 10). The worm drive is taken with the same friction coefficient as the PETG Version's, 0.25 (efficiency η = 0.336); it turns the motor torque into 1285 N·mm on each gear (943 N·mm in the PETG Version) and pushes the worm along its axis with 198 N. The four-bar statics, applied at the actual contact point, turn the gear torque into the horizontal grip force on each pad. The jaws close past first touch until the squeezed TPU 85A pads push back with that force, so the jaw angle, the contact point and the grip force all follow from the pad grade.

From [`data/fea3d_load_cases.csv`](data/fea3d_load_cases.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| opening (mm) | 66.1 | 74.5 | 82.0 |
| where the container touches the pad | pad centre | 1.8 mm from the palm end | pad centre |
| gear angle at first touch / with TPU 85A pads (°) | 54.40 / 53.89 | 68.49 / 67.35 | 60.73 / 60.13 |
| pad lean (°) | 13.5 | 19.0 | 16.3 |
| grip per jaw (N) | 17.7 | 32.7 | 21.1 |
| link force (N) | 61.2 | 68.3 | 68.4 |
| friction needed per pad: against squeeze-out / weight (N) | 3.9 / 1.9 | 11.2 / 7.3 | 5.6 / 6.6 |
| friction coefficient needed | 0.25 | 0.44 | 0.43 |
| holds with TPU pads (μ ≈ 0.5)? | yes | yes | yes |
| with TPU 95A pads: gear angle (°) / grip (N) / friction coefficient | 54.12 / 17.9 / 0.27 | 67.89 / 33.4 / 0.47 | 60.39 / 21.3 / 0.44 |
| PETG Version, TPU 85A, 2.2 kg·cm: gear angle (°) / grip (N) / friction coefficient | 53.87 / 13.0 / 0.27 | 67.30 / 23.9 / 0.48 | 60.10 / 15.5 / 0.52 |

**What the stall torque changes in the grip.** With the motor pushing up to 3.0 kg·cm instead of the PETG Version's 2.2 kg·cm, each jaw grips 1.37 times as hard: 17.7, 32.7, 21.1 N, against 13.0, 23.9, 15.5 N in the PETG Version with the same pads. The push that tends to squeeze a round container out toward the jaw tips grows in proportion, but the weight does not, so the friction coefficient needed drops: 0.25, 0.44, 0.43, against 0.27, 0.48, 0.52. With TPU 85A pads all three containers hold at a friction coefficient of 0.5. The jaws close 0.51 to 1.14° past first touch, about as far as in the PETG Version (0.53 to 1.19°): the larger force is spread over a pad face 13 mm tall instead of 9 mm. Against TPU 95A pads in this version, the softer pads let the jaws close further (0.51 to 1.14° instead of 0.28 to 0.60°), lean a little less and touch over a longer stretch, so the friction needed changes from 0.27, 0.47, 0.44 to 0.25, 0.44, 0.43.

## 3. Method

### 3.1 Parts and load path

Fifteen aluminium parts (6061-T6) are analysed: both jaws (each with its TPU pad glued on), all four links, all four gear arms, both worm wheels, the worm and both frame plates. Each is meshed with quadratic tetrahedra and solved on its own (scikit-fem, AMG-preconditioned conjugate gradients). The joint forces found on one part are passed on to the next:

1. **Jaw with its pad** (section 3.2). The container presses on the pad face. A first pass holds the jaw like its pins do: radially and axially at the bearing pockets of joint A, and along the link and axially at joint C, free to tilt about the link.
   - That pass splits the out-of-plane load between A and C. Its in-plane joint forces match the four-bar statics to within 1.3 %.
   - A second pass gives the stress field: every joint force goes on as a distributed load and the jaw floats on a 3-2-1 point support that carries nothing.
2. **Links**, front and back. Each takes half the link force. The jaw's tilting moment at C becomes opposite axial forces in the two links. The E-clips tie the C pin to both links, so each takes half the out-of-plane force. Each link is held fixed at pivot B.
3. **Gear arms**, front and back. Each takes half the joint-A force, plus the jaw's tilting moment as opposite forces and half the out-of-plane force. Each arm is held radially at its hub on the Ø6 axle and fully at its four M2 screws.
4. **Worm wheels.** Each takes the screw forces from both its arms. The tooth in mesh carries the worm's force: the tangential part balances the screw torque, and the separating and axial parts come from the worm geometry. The bore is held radially and axially.
5. **Worm.** It takes the tooth forces of both wheels. The D-bore is fixed to the motor shaft and the 688 journal is held radially.
6. **Frame plates.** The loads on the axle and the pivot rod go to the 626 and 625 bearing pockets in proportion to their position along the rod. The worm's reaction goes into the motor-holder and spacer screws. Each plate is held at its six M3 screws into the motor cover.

As in the PETG Version, the parts after the jaw take the joint forces of the earlier jaw model, in which the pad force went straight onto the pad seat. The glued model gives the same in-plane joint forces to within 1.6 %; its out-of-plane forces and tilting moments differ more (table in section 4.2).

### 3.2 The jaw and its glued pad

**The pad.** A TPU pad cannot be printed onto an aluminium jaw, so in this version the pad is a part of its own: it slides over the tip of the jaw's finger like a glove and is glued on (figure 5, section 4.4). Its working part, with the 11 cells behind the 1.6 mm skin, has the same section as the PETG Version's pad, but the pad now also covers the finger's top and bottom faces with 2 mm flanges, so it is 13 mm tall instead of 9 mm and its face is 806 mm² instead of 558 mm². The cells run through the full 13 mm.

**Model.** The jaw and its pad are meshed together as one part with two materials (gmsh, OpenCASCADE fragments of the jaw and pad solids of the assembly), so the mesh is continuous across the interface and the two materials share their nodes there. That is a perfect glue line over the whole contact between pad and jaw, 1941 mm²: the finger's front wall (463 mm²), where the working part sits, its back wall (430 mm²), its rounded end (60 mm²) and its top and bottom faces under the flanges (988 mm²). The PETG Version's printed bond covered the first three, 953 mm². The pad's outer top and bottom faces are free. The glue layer itself is not modelled: it is thin, and stiffer than the TPU.

| | |
|---|---|
| mesh | gmsh, 141 068 tetrahedra: 37 820 in the jaw, 103 248 in the pad. 0.45 mm in the pad's skin and 0.6 mm in its ribs where the containers touch, 1.1 mm in the rest of the pad, 0.8 mm at the pin pockets, up to 2.5 mm in the jaw (`scripts/jawpad_alu.geo`) |
| elements | quadratic tetrahedra, 673 224 unknowns |
| aluminium 6061-T6 (jaw) | E = 68 900 MPa, ν = 0.33 |
| TPU 85A (pad) | E = 12.00 MPa, ν = 0.47 (section 3.3) |

**Loads.** The container's contact with the pad comes from the pad contact model of section 3.3, solved with TPU 85A: the pressure along the pad face, the in-plane friction that keeps the container from being squeezed out, and the vertical friction that carries the weight, both in proportion to the pressure. These act on the pad's outer face, over its full 13 mm height. Integrated over the 3D mesh, they match the contact model's total force to within 0.08 % (can), 4.33 % (oil bottle) and 0.04 % (Chartreuse); a small uniform-plus-linear correction then makes the force and moment exact. The oil bottle's larger mismatch comes from its corner, which squeezes the pad right up to the pad's rounded palm end: the last bit of the 2D contact has no flat face to act on in the 3D mesh, and the correction spreads it over the rest of the contact. The joint loads and the two passes are those of section 3.1.

**Pressure over the pad's height.** The contact model gives the pressure along the pad, the same at every height. In 3D, the friction that carries the weight bends the pad's working part downward, and the face tilts: with an even pressure, the bottom edge of the contact squeezes in 0.13 mm (can), 1.11 mm (oil bottle) and 0.44 mm (Chartreuse) more than the top edge. A rigid, upright container cannot follow that tilt, so the pressure grows toward the top edge until the face stays straight. A second solve, with a pressure that grows linearly from the bottom edge to the top edge and has no net force, gives that gradient by superposition. The stress pass uses the pressure p(y)·(1 + a·(z − 23)/6.5) with a = 0.15 (can), 0.52 (oil bottle) and 0.48 (Chartreuse): at the top edge the pressure is 15, 52 and 48 % above its mean, at the bottom edge as much below. The contact force's line of action moves up by 0.2, 0.8 and 0.7 mm, which changes the jaw's tilting moments at its pins (section 4.2). Every case needs a gradient below 1, so the pressure stays positive over the whole height. The PETG Version's 9 mm printed pad needed 0.31, 1.00, 0.95 with the same grade: here the flanges hold the working part to the finger's top and bottom faces, so the pad rolls less under the weight.

**What comes out:**

- stresses in the jaw (aluminium) and in the pad (TPU), each averaged over its own elements at the nodes, so the two materials are not mixed at the interface;
- the pad's **squeeze**: its displacement toward the jaw relative to the glued interface, after the interface's best-fit rigid motion is taken out;
- the **glue-line stresses**: the normal (tension positive) and shear stress the pad passes to the jaw across the interface, from the stresses in the TPU next to it;
- how far the interface departs from a rigid motion, which checks the rigid-jaw assumption of the contact model.

TPU 85A is solved with both passes and with the pressure gradient. The same steps were run for TPU 95A and TPU 60A, each in its own folder next to this one. The 2D section model gives the four grades side by side (section 4.3).

### 3.3 TPU pad contact (2D section model)

The pad's working part is a prism: its section, with the cells and ribs, is the same through the full 13 mm height. A container standing upright touches it along lines parallel to z. So the contact is found on the pad's 2D mid-section, carrying the force of the full 13 mm face:

- in plane: quadratic triangles, plane strain. Plane stress, the soft limit, is solved too;
- out of plane: anti-plane shear for the friction that carries the weight;
- the pad is held where it is glued to the jaw, and the jaw and the container are rigid in this step. The 3D model checks the rigid jaw: where the jaw holds the pad, it departs from a rigid motion by at most 0.001 mm, 0.2 % of the pad's squeeze or less. It also adds what the section cannot show: in the 2 mm flanges at the top and bottom, the working part is held by the flange instead of directly by the jaw's front wall.

The jaw closes past first touch until the horizontal pad force equals the grip force at the contact point. The contact is solved exactly: an active set of contact nodes, with the jaw angle as an extra unknown. The friction the container needs is spread over the contact in proportion to the pressure. Four TPU grades are compared, as in the PETG Version:

| Grade | E (MPa) | Source |
|---|---:|---|
| 95A | 26.0 | Ultimaker TPU 95A data sheet, ASTM D638. Other brands list 9 to 67 MPa. |
| 85A | 12.0 | 3DXFLEX TPU 85A and AzureFilm Flexible 85A data sheets, ASTM D638. BASF Ultrafuse 85A lists 20 to 27 MPa (ISO 527). |
| 80A | 9.35 | Gent's relation from the Shore A hardness. No filament data sheet found gives a modulus for 80A. |
| 60A | 3.61 | Gent's relation from the Shore A hardness. |

Poisson's ratio is taken as 0.47 for all four grades. In this folder the pads are TPU 85A: the structural parts and the ParaView scenes use its contact.

### 3.4 Simplifications

- The left jaw, left pad and left links carry the mirror image of the right-side result. The left gear arms and left worm wheel have their own meshes and solves.
- The frame plates are meshed whole: flat 6 mm plates with a 1 mm boss ring round each 626 pocket.
- The analysis is static at 1 g, with no shocks and no gripper self-weight.
- Aluminium is linear elastic. Every part except the worm's sharp neck corner stays far below yield (section 4.1), where that is exact.
- The pads are linear elastic. TPU 85A reaches 14 to 18 % compressive strain: a linear model is still a fair guide up to about 20 %, and real TPU is already stiffer than linear beyond that.
- The contact is found with a rigid jaw (section 3.3), and its tractions are then put on the glued 3D model. This one-way coupling holds because the jaw stays close to rigid where it holds the pad: an aluminium jaw is 34 times stiffer than a PETG one.

## 4. Results

### 4.1 The gripper holding the three containers

![Gripper holding the three containers from the side, 3D FEA](pictures/01_fea3d_container_cases.png)

**Figure 1.** The gripper holding each container from the side, with TPU 85A pads.

- Colour is von Mises stress in the aluminium parts, on one 0–40 MPa scale for all three panels.
- The aluminium shapes are drawn 100 or 500 times larger than the computed deformation. The pads, in their CAD colour, move with their jaws (their squeeze is in section 4.3). The containers are drawn faint.
- The front frame plate and its hardware are hidden so the links, arms and wheels can be seen.
- The worm's neck corner, at 135 to 136 MPa, is out of sight in this view.
- Each title gives the highest von Mises stress in the jaws, links and gear arms, and the pad friction coefficient that the case needs.

**Peak stresses.** Each cell gives von Mises / max principal stress in MPa, the highest over every part of the group, from [`data/fea3d_results_by_case.csv`](data/fea3d_results_by_case.csv).

| Part group | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaws (with their glued pads) | 5.8 / 3.4 | 15.3 / 7.7 | 7.5 / 5.3 |
| links | 5.7 / 8.4 | 15.1 / 22.4 | 17.5 / 26.0 |
| gear arms | 4.4 / 3.7 | 6.9 / 7.7 | 8.2 / 9.5 |
| worm wheels | 20.4 / 17.2 | 19.2 / 14.8 | 20.6 / 14.4 |
| worm (neck corner) | 135.6 / 140.1 | 135.4 / 139.9 | 135.1 / 139.6 |
| frame plates (at their screws) | 18.8 / 22.3 | 28.2 / 35.2 | 30.2 / 37.2 |
| TPU 85A pads (von Mises only) | 1.7 | 2.2 | 1.8 |
| lowest safety factor against yield, every part but the worm | 14 | 10 | 9 |

Every group but the worm stays below 31 MPa von Mises, a safety factor of 9 or more against the 276 MPa yield; the most stressed are the frame plates. Against the PETG Version with the same pads, the stresses are of the same order: the parts carry the same weight, the grip force is 1.37 times larger, and they are made of a material whose strength is six times that of printed PETG.

What the 3D analysis shows:

1. **The side grip loads the fingers across the plates.**
   - The weight hangs on the pad friction along −z, and the jaw's pins carry it to the links and gear arms as an out-of-plane couple.
   - The 5 mm links take it in out-of-plane bending: 17.5 MPa von Mises (26.0 MPa max principal) with the Chartreuse, a safety factor of 16, and 0.024 mm of deflection at joint C (0.81 mm in the PETG Version).
   - The link stress comes mostly from that bending, which the weight sets, not from the link force, which the grip sets. So it is about what it was in the PETG Version (28.2 MPa max principal there), while aluminium is six times as strong.
   - This assumes pivot B holds the links square to their rod. A looser pivot moves load to the gear arms through joint A.
2. **The worm's neck corner is the most stressed point in every case.** It sits at y = 9 mm, the sharp step from the Ø4.6 root to the Ø8 hub.
   - The motor shaft carries both the 294 N·mm stall torque and the 198 N axial thrust, so both pass through the thin neck.
   - The corner has no fillet, so its 135 MPa peak is a stress singularity and overstates the real stress. It is still a safety factor of about 2 against yield even there, and the stress a little away from the corner is far lower.
   - Give the step a fillet of 0.5 mm or more, and give the thrust a shoulder or bearing so that the neck and the N20 gearbox do not carry it.
3. **Grip.**
   - The pads lean 13 to 19°, so their push squeezes round containers toward the jaw tips. The friction must hold that as well as the weight.
   - At the 3.0 kg·cm stall torque the TPU 85A pads need 0.25, 0.44, 0.43 (can, oil bottle, Chartreuse): every container holds at μ = 0.5.
   - The oil bottle's grip force is the highest (32.7 N) because its corner touches near the palm end of the pad, where the linkage gives more grip per unit of motor torque.
4. **Frame plates** peak at the M3 screws that hold them to the motor cover: up to 30.2 MPa von Mises in the bottle cases, a safety factor of 9. Each plate is analysed alone, without the other plate, the motor cover and the spacers, so its 0.034 mm deflection is an upper bound (1.14 mm for the PETG Version's printed plates).
5. **The jaws, gear arms and worm wheels** stay at or below 21 MPa in every case. The worm-wheel peaks are at the tooth roots next to the mesh; their stress hardly changes from load to load, because the motor torque, not the weight, loads the teeth.

### 4.2 The jaw and its glued pad

![The right jaw with its glued TPU pad, cut just above the jaw's bottom face and at mid-height](pictures/02_jaw_pad_bonded.png)

**Figure 2.** The right jaw with its glued TPU 85A pad, cut through just above the jaw's bottom face, under the pad's bottom flange (left), and at mid-height (right), for each container.

- Colour: von Mises stress, on a 0–10 MPa scale in the jaw (aluminium) and a 0–3 MPa scale in the pad (TPU), each averaged over its own elements so that the two materials are not mixed at the glue line.
- The pad face is at x = 0, at the bottom of each panel, and the container presses on it from below. The horizontal axis runs from the palm end of the pad (0) to its tip.
- Grey dots: the container's outline at the jaws' final angle. The panels show only the part of the jaw that holds the pad.

**How the load gets into the jaw.** The container presses on the pad's 1.6 mm skin. The ribs right behind the contact carry the pressure to the finger's front wall, and the glue passes it into the jaw (figure 6). From there the jaw carries it to its pins.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv), TPU 85A, stress pass with the pressure gradient over the height:

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaw: peak von Mises / max principal (MPa) | 5.85 / 3.39 | 15.33 / 7.72 | 7.49 / 5.32 |
| where | the finger's bottom edge right behind the contact, under the pad's flange | inner corner at the pad's palm end, bottom face | the finger's bottom edge right behind the contact, under the pad's flange |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the glue line's edges: von Mises / max principal (MPa) | 5.85 / 3.39 | 15.33 / 7.72 | 7.49 / 4.39 |
| jaw: safety factor against yield, at the peak | 47 | 18 | 37 |
| jaw: largest displacement relative to the pin pockets (mm) | 0.0135 | 0.0096 | 0.0219 |
| earlier jaw model at the same grip (pad force on the seat): von Mises / max principal (MPa), displacement (mm) | 3.15 / 2.82, 0.0142 | 4.46 / 3.99, 0.0080 | 5.88 / 5.49, 0.0227 |
| with TPU 95A pads: jaw peak von Mises / max principal (MPa) | 7.03 / 4.09 | 16.44 / 8.26 | 9.00 / 5.31 |
| PETG Version, TPU 85A: jaw peak von Mises (MPa) / displacement (mm) | 2.51 / 0.358 | 9.16 / 0.280 | 5.00 / 0.658 |
| pad: peak von Mises (MPa) / largest compressive strain (%) | 1.66 / 13.5 | 2.16 / 17.7 | 1.84 / 15.1 |
| same with an even pressure over the height: jaw peak von Mises (MPa) / pad strain (%) | 6.17 / 14.3 | 18.10 / 21.5 | 8.64 / 16.7 |

What the table shows:

1. **The aluminium jaw is lightly loaded.** Its peak von Mises stress is 5.8 MPa (can), 15.3 MPa (oil bottle) and 7.5 MPa (Chartreuse): safety factors of 47, 18, 37 against the 276 MPa yield. It moves at most 0.022 mm relative to its pins, about a thirtieth of the PETG jaw's movement with the same pads (0.28 to 0.66 mm): 6061-T6 is 34 times stiffer than PETG.
2. **Where.** For the can and the Chartreuse the peak is on the finger's bottom edge right behind the contact, which the pad's flange wraps (5.8 MPa and 7.5 MPa); a millimetre away it is 4.0 and 5.7 MPa. For the oil bottle it is on the sharp inner corner where the finger leaves the jaw, at the pad's palm end, where the bottle's corner presses the pad's end wall against the jaw: 15.3 MPa there (9.2 MPa in the PETG Version, at the same corner), 8.9 MPa a millimetre away. A sharp corner is a stress singularity: its peak grows as the mesh gets finer, so judge it by the value a millimetre away. A 1 mm round in that corner would take the peak out.
3. **The glued pad loads the jaw's corners.** With the pad force put straight on the pad seat (the earlier jaw model), the jaw reaches only 3.1, 4.5, 5.9 MPa. The glued pad passes the load in over the whole glue line, and its flanges pull and push on the finger's top and bottom edges, so the peaks are higher, though still far below yield. The jaw's displacement is the same in both models (0.014, 0.010, 0.022 against 0.014, 0.008, 0.023 mm).
4. **The pad.** TPU 85A reaches 14 to 18 % compressive strain in 3D, against 15 to 19 % in the 2D section model; the largest values sit in the ribs right behind the contact.

**Joint forces.** From [`data/jaw_joint_forces.csv`](data/jaw_joint_forces.csv), first pass (pins held), in the jaw's own frame:

| | model | in-plane force at A / C (N) | out-of-plane force at A / C (N) | tilting moment at A / C (N·mm) |
|---|---|---:|---:|---:|
| Can | earlier | 52.53 / 61.06 | −4.00 / 5.93 | 56.8 / 32.2 |
| | glued, even pressure | 52.25 / 60.78 | −3.87 / 5.80 | 54.3 / 34.3 |
| | **glued, pressure gradient** | 52.25 / 60.78 | −3.69 / 5.62 | 51.5 / 38.9 |
| Oil bottle | earlier | 45.15 / 67.09 | −10.89 / 18.22 | 149.9 / 67.5 |
| | glued, even pressure | 45.85 / 67.87 | −10.25 / 17.58 | 139.2 / 47.3 |
| | **glued, pressure gradient** | 45.81 / 67.81 | −9.40 / 16.72 | 126.3 / 17.6 |
| Chartreuse | earlier | 55.13 / 67.85 | −14.35 / 20.97 | 199.6 / 95.4 |
| | glued, even pressure | 54.96 / 67.67 | −14.03 / 20.65 | 192.1 / 100.3 |
| | **glued, pressure gradient** | 54.95 / 67.65 | −13.44 / 20.06 | 183.0 / 118.5 |

- In plane, the glued jaw's joint forces are within 1.6 % of the earlier model and within 1.3 % of the four-bar statics.
- The out-of-plane force at A drops by 6 to 14 % and the tilting moment at A by 8 to 16 %. The pressure gradient lifts the contact force's line of action, which partly offsets the moment of the friction that carries the weight.
- The tilting moment at C changes most (+21, −74, +24 %), but it is the smaller one: it becomes opposite axial forces in the front and back links.
- The links and the parts after them take the earlier model's joint forces. Its larger tilting moment at A puts slightly more load into the gear arms; the C moments of the oil bottle and the Chartreuse go both ways, so the link results are a fair estimate rather than a bound.

### 4.3 TPU pad squeeze

![Pad squeeze and contact pressure along the pad](pictures/03_pad_squeeze_profiles.png)

**Figure 3.** How far each container squeezes the pad (top row) and the pressure it puts on the pad face (bottom row), along the pad, for the four TPU grades.

- Solid lines: the 2D section model, plane strain. The shaded band runs to the plane-stress model, the soft limit.
- Black dashed line: the glued 3D model of the jaw and pad with TPU 85A, at the pad's mid-height (z = 23 mm).
- The dotted line is the pad centre, where the round containers first touch. The square bottle touches near the palm end of the pad (0 mm).
- Pressure is per unit area of pad face; the pad face is 13 mm tall.

![Pad sections squeezed against the containers](pictures/04_pad_squeeze_sections.png)

**Figure 4.** The pad section squeezed against each container (2D section model), at true scale, for the stiffest grade (95A, left) and the softest (60A, right). TPU 85A and 80A lie between them.

- Black: the squeezed pad outline. Grey dashes: the pad before it is squeezed. Blue: the container at the jaws' final angle, in the jaw's own frame.
- Colour: the largest compressive strain, on a separate scale for each grade.

**Results.** From [`data/fea3d_pad_squeeze.csv`](data/fea3d_pad_squeeze.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| squeeze, 2D plane strain, 95A / 85A / 80A / 60A (mm) | 0.37 / 0.67 / 0.81 / 1.72 | 0.50 / 0.96 / 1.16 / 2.34 | 0.39 / 0.70 / 0.85 / 1.76 |
| squeeze, 2D plane stress, 85A (mm) | 0.82 | 1.18 | 0.85 |
| **squeeze, 3D glued, mid-height, 85A (mm)** | **0.71** | **1.23** | **0.75** |
| squeeze, 3D glued, mid-height, 95A (mm) / contact length, 95A (mm) | 0.39 / 4.7 | 0.63 / 2.9 | 0.42 / 6.1 |
| PETG Version, TPU 85A: squeeze, 3D, mid-height (mm) / contact length (mm) | 0.76 / 7.7 | 1.27 / 5.6 | 0.81 / 9.2 |
| contact length along the pad, 85A (mm) | 7.5 | 5.5 | 9.0 |
| peak contact pressure, 85A (MPa) | 0.36 | 1.05 | 0.36 |
| largest compressive strain, 2D, 95A / 85A / 80A / 60A (%) | 9 / 15 / 18 / 37 | 9 / 19 / 23 / 49 | 9 / 16 / 19 / 40 |
| largest compressive strain, 3D glued, 85A (%) | 14 | 18 | 15 |
| pressure over the height, 85A: top edge / bottom edge, against the mean | +15 % / −15 % | +52 % / −52 % | +48 % / −48 % |
| jaws close past first touch, 85A (°) | 0.51 | 1.14 | 0.60 |
| friction coefficient needed, 85A | 0.25 | 0.44 | 0.43 |

What the pad models show:

1. **Squeeze.** The 3D model of the jaw and its TPU 85A pad squeezes 0.71 mm (can), 1.23 mm (oil bottle) and 0.75 mm (Chartreuse) at mid-height: 5, 28, 7 % more than the 2D plane-strain model, 25 to 35 % of the way to plane stress for the round containers. The jaw's own flexing under the pad adds less than 0.002 mm.
2. **About the same squeeze as the PETG Version, for more force.** The PETG Version's printed pad squeezed 0.76, 1.27, 0.81 mm with TPU 85A. Here the grip force is 1.37 times larger, but the pad face is 13 mm tall instead of 9 mm, so the force per millimetre of pad height, and with it the squeeze, stays about the same.
3. **The pads roll less under the weight.** The friction that carries the weight bends the pad's working part downward. With an even pressure over the height, the bottom edge of the contact squeezes 0.13, 1.11, 0.44 mm more than the top edge (0.24, 2.11, 0.78 mm in the PETG Version). The flanges glued to the finger's top and bottom faces stiffen the working part against that rolling. The upright container keeps the face straight, so the pressure grows toward the top edge, by 15, 52, 48 %; the PETG Version's pad needed 31, 100, 95 %.
4. **Contact.** With TPU 85A the contact is 7.5, 5.5, 9.0 mm long and the peak pressure 0.36, 1.05, 0.36 MPa (can, oil bottle, Chartreuse). The pressure peaks under the ribs behind the 1.6 mm skin and drops over the open cells between them (figure 3, bottom row). The square bottle's rounded corner presses over the first 5.5 mm from the palm end.
5. **Strain.** TPU 85A reaches 14 to 18 % compressive strain: a linear model is still a fair guide for the round containers, and only an approximation above about 20 %.
6. **Grip.** All three containers need a friction coefficient below 0.5 (0.25, 0.44, 0.43). Softer TPU may also be grippier, which this analysis does not include; a payload test (section 7.2) measures the real value.

### 4.4 The glue line between pad and jaw

![The wrap-around TPU pad on the jaw's finger, and where it is glued](pictures/05_pad_wraparound_glue.png)

**Figure 5.** How the pad sits on the jaw's finger, and where it is glued (red), from the mesh of section 3.2.

- a: a cut along the pad at mid-height. The working part with its 11 cells lies between the pad face (x = 0) and the finger's front wall; a thin back wall runs along the finger's other side, and the two meet round the finger's end.
- b: a cut through the pad's bottom flange, which covers the finger's bottom face. The top flange is the same.
- c: a cut across the pad at its centre: the pad wraps the finger on all four sides, and the cells run through its full height.

![Glue-line stresses along the pad](pictures/06_bond_stresses.png)

**Figure 6.** The stresses the pad passes to the jaw across the glue line, along the pad, TPU 85A (stress pass with the pressure gradient over the height).

- Top row: normal stress, tension (pulling the pad off the jaw) in red, compression in blue. Bottom row: shear along the glue line.
- Each line is the largest value at that position along the pad, over the face it names: the finger's front wall (solid), where the pad's working part is glued; its back wall (dashed); its rounded end (dotted); and its top and bottom faces, under the flanges (dash-dot).
- Grey band: where the container touches the pad. The vertical scales differ between the containers.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| glued area (mm²) | 1941 | 1941 | 1941 |
| largest tension across the glue line (MPa) | 0.86 | 1.43 | 1.14 |
| largest shear along the glue line (MPa) | 0.20 | 0.73 | 0.26 |
| largest compression (MPa) | 2.10 | 3.73 | 2.63 |
| 99 % of the glued area stays below: tension / shear (MPa) | 0.08 / 0.10 | 0.08 / 0.19 | 0.09 / 0.12 |
| same with an even pressure over the height: largest tension / shear (MPa) | 0.89 / 0.22 | 1.63 / 0.84 | 1.28 / 0.31 |
| with TPU 95A pads: largest tension / shear (MPa) | 1.04 / 0.24 | 1.52 / 0.79 | 1.38 / 0.31 |
| PETG Version, TPU 85A, printed bond: largest tension / shear (MPa) | 0.22 / 0.31 | 0.46 / 1.29 | 0.42 / 0.46 |

What the glue line carries:

1. **Where.** The glue line works right behind the contact: on the finger's front wall, where the pad's working part sits, and on the finger's top and bottom faces under the flanges. The back wall and the rounded end carry almost nothing (figure 6).
2. **Mostly compression.** The container pushes the pad onto the finger: up to 2.1 MPa (can), 3.7 MPa (oil bottle) and 2.6 MPa (Chartreuse). Compression needs no glue at all.
3. **Tension and shear.** The largest tension is 0.86 MPa (can), 1.43 MPa (oil bottle) and 1.14 MPa (Chartreuse), on the finger's top or bottom face, under a flange, behind the contact; the largest shear 0.20, 0.73 and 0.26 MPa. The tension is 2.7 to 3.8 times the PETG Version's printed bond, because here the flanges are glued too: the squeezed working part bulges up and down and pushes the flanges off the finger's top and bottom faces right behind the contact. The shear is lower than the printed bond's (0.31, 1.29, 0.46 MPa): the larger glued area spreads it.
4. **The peaks are local.** Ninety-nine per cent of the glued area stays below 0.09 MPa tension and 0.19 MPa shear.
5. **Margin.** A cyanoacrylate made for plastics and rubbers, such as LOCTITE 406, reaches 12 MPa in lap shear on etched aluminium, and on rubbers the rubber itself tears first. The TPU itself yields at about 4.0 MPa (AzureFilm Flexible 85A data sheet): the glue line's largest tension is about a third of that, its largest shear about a sixth. How strong the joint really is depends on the glue and on how the surfaces are prepared (degreased, roughened, primed); a peel test of a glued pad answers it (section 7.2).
6. **The weak spot.** Peeling starts where tension meets an edge. Here that is the flanges' glue right behind the contact: glue the whole inside of the pad, flanges included, and let the glue fill the corners so that no edge of the glue line sits where the pad is pushed off.

## 5. Checks

- **Solver.** A 3D plate with a hole gives a stress concentration of 3.08, against 3.03 from theory for that plate (Heywood).
- **Statics.** The glued model's in-plane joint forces at A and C match the four-bar statics within 1.3 %.
- **Loads on the pad.** Mapped from the 2D contact solution onto the facets of the 3D pad face, the container's force and moment came within 0.08 % (can), 4.33 % (oil bottle) and 0.04 % (Chartreuse) of their targets before a small correction made them exact. In the stress pass the applied loads balance: the three point supports that stop the jaw floating carry at most 2 × 10⁻⁵ N.
- **Pad contact.** Every 2D pad solve converged with all contact nodes in compression and no node of the pad face inside the container. The horizontal pad force matches the motor's grip force at the converged contact point to 0.02 %.
- **Rigid jaw in the contact model.** The 2D contact model holds the pad on a rigid jaw. In the glued 3D model the glued faces move away from a rigid motion by at most 0.0010 mm (can), 0.0003 mm (oil bottle) and 0.0015 mm (Chartreuse), 0.2 % of the squeeze or less, so the rigid jaw is a fair simplification.
- **Pressure over the height.** With the pressure even over the pad's height, the face of the pad tilts: its squeeze differs by 0.13 mm (can), 1.11 mm (oil bottle) and 0.44 mm (Chartreuse) between its bottom and top edges. With the gradient of section 3.2, the re-solved stress pass leaves the face straight to within 0.003 mm over its 13 mm height.
- **Mesh.** The PETG Version's mesh study (TPU 95A, meshes of 355 000 and 612 000 unknowns) changed the joint forces by less than 1 % and the squeeze by 11 to 14 %, so the squeeze here is probably still 5 to 10 % below its converged value. This model's pad elements are a little coarser than the PETG Version's (the pad is 1.9 times larger), and every grade uses the same mesh.

**Against FreeCAD FEM.** The macro in [`freecad/`](freecad/README.md) builds the same jaw with its glued TPU 85A pad, the links and the gear arms in FreeCAD and solves them with CalculiX: another mesher, another solver and another way of applying the loads. A flat rigid strip pushes the pad, and rigid-body constraints carry the pin forces into the seats. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the jaw's stresses below are therefore those of the aluminium nodes off the glue line, in both models (the jaw's own peaks, on the glue line, are in [section 4.2](#42-the-jaw-and-its-glued-pad)). For the jaw, FreeCAD / this report:

| | Can | Oil bottle | Chartreuse |
|---|---|---|---|
| jaw displacement (mm) | 0.0126 / 0.0135 | 0.0081 / 0.0096 | 0.0188 / 0.0219 |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the glue line's edges: von Mises (MPa) | 2.34 / 2.51 | 3.10 / 3.05 | 3.60 / 4.46 |
| the same, max principal (MPa) | 2.34 / 2.32 | 2.09 / 3.03 | 3.58 / 3.93 |
| jaw off the glue line: peak von Mises (MPa) | 2.45 / 3.11 | 3.86 / 4.27 | 4.75 / 5.77 |
| pad squeeze (mm) | 0.569 / 0.709 | 0.904 / 1.228 | 0.578 / 0.752 |

- **The jaw moves 7 to 16 % less in FreeCAD**, whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat; its von Mises stress away from the pin seats and the glue line's edges differs by −7, +2, −19 %.
- **The squeeze differs by −20, −26, −23 %.** FreeCAD's flat strip squeezes the pad evenly over the contact; the round container's contact squeezes it most at the middle, and this report gives that peak.
- **The largest differences are near pin C**, mostly for the oil bottle, where the pin moments enter the jaw: FreeCAD brings them in through rigid seats, this report spreads them over the seat walls as bearing pressure. Away from pin C the two agree more closely; the details are in [`freecad/README.md`](freecad/README.md).
- **The links and gear arms agree:** displacements within 0.1 % (links) and 3 % (gear arms), stresses 2 mm or more from the holes within 5 % and 15 %. The full table is in [`freecad/README.md`](freecad/README.md).

## 6. Design findings and recommendations

1. **Grease the worm drive, or change one of its materials.** Every load in this report assumes a friction coefficient of 0.25 in the worm mesh (efficiency 0.34). Clean, dry aluminium on aluminium has 1.05 to 1.35: the efficiency would fall to 0.07 to 0.10, leaving 21 to 28 % of the grip computed here, and the flanks would gall. Greased it is about 0.3 (efficiency 0.30, 12 % less grip than here), and the drive stays self-locking as long as the friction coefficient is above about 0.13. A bronze or brass worm wheel, or a hard-anodised worm, is the usual way to make a worm drive run well.
2. **Switch the motor off once the jaws stop.** With an aluminium worm nothing limits the motor before it stalls, at 3.0 kg·cm and about 0.75 A. Held at stall, a small motor heats up quickly. The worm self-locks, so the jaws keep their grip with the motor off: detect the stall (current rise or speed drop) and cut the power, or keep a current limit just above what the heaviest object needs.
3. **The bottles now hold.** At the stall torque the TPU 85A pads need 0.25, 0.44, 0.43. The PETG Version, limited to 2.2 kg·cm, needed 0.27, 0.48, 0.52 with the same pads.
4. **Round the worm's neck.** The sharp step from the Ø4.6 root to the Ø8 hub is the most stressed point of the gripper (136 MPa at the corner, a singularity). A fillet of 0.5 mm or more, and a thrust shoulder or bearing for the worm's 198 N axial push, fix it.
5. **Round the inner corner at the pad's palm end.** The oil bottle's corner presses the pad's end wall against the sharp corner where the finger leaves the jaw: 15.3 MPa at the corner, 8.9 MPa a millimetre away. Far from yield, but a 1 mm round in the jaw and the pad would take the peak out and relieve the glue there.
6. **Glue the whole inside of the pad.** The pad is held only by its glue. The glue line is lightly loaded (largest tension 1.43 MPa, largest shear 0.73 MPa), but it is pulled hardest under the flanges, right behind the contact. Degrease and roughen the aluminium, use a glue made for TPU or rubber on metal (a cyanoacrylate for plastics and rubbers with a primer, or a flexible polyurethane or MS-polymer glue), and let it fill the corners. A peel test of one glued pad shows whether it is enough.
7. **The structure has margin to spare.** With every part far from yield, the aluminium build could carry heavier objects or a stronger motor; the limit is then the pads' friction and the worm drive, not the metal. If the parts are cut from a softer alloy or temper (5052 sheet, 6061-T4), with a yield strength a half to two-thirds of 276 MPa, the margins are still ample.

## 7. Limitations and what to check next

### 7.1 Limitations

- **Joints are idealised.** Pins act as rigid supports (first pass) or distributed loads (stress pass), the links are clamped at pivot B, and each frame plate is analysed on its own. Screw preload is not modelled.
- **Aluminium is linear elastic and isotropic.** That is exact below yield, where every part but the worm's neck corner stays. The grade is taken as 6061-T6 for every designed part; a softer alloy or temper (5052 sheet, 6061-T4) yields at a half to two-thirds of 276 MPa, which the margins here still cover.
- **Static strength only**, at 1 g. No fatigue, impact or wear, no gripper self-weight. Aluminium has no fatigue limit: 6061-T6 keeps 96.5 MPa for 5 × 10⁸ cycles in the data sheet's rotating-beam test, so every part but the worm's neck corner is far inside it.
- **TPU pads.** Linear elastic, with E = 12 MPa from two data sheets (BASF lists 20 to 27 MPa for its 85A, so the squeeze could be up to about half as large) and Poisson's ratio 0.47. The squeeze scales roughly with 1/E. Real TPU is nonlinear and creeps.
- **Contact.** The contact is found on the pad's 2D section, with a rigid jaw and a rigid container, and the friction spread in proportion to the pressure; every grade is given the same friction coefficient (0.5). The 3D model takes that pressure along the pad and adds a linear gradient over the height that keeps the face straight. A full 3D contact solve could shape the pressure over the height differently, mostly for the oil bottle, whose contact runs to the pad's rounded palm end.
- **The glue line.** The pad and the jaw are perfectly bonded over their whole CAD interface. The glue layer, its thickness and its strength, which depend on the adhesive and on how the surfaces are prepared, are not modelled; the glue-line stresses are compared with an adhesive data sheet and with the TPU's own yield stress. Gaps where the glue does not reach would raise the stresses elsewhere.
- **Sharp corners.** The glue line's edges and the inner corners of the jaw and pad are sharp in the CAD, so their peak stresses grow with mesh refinement. Values a millimetre away are given beside them.
- **Mesh.** The jaw-and-pad model has 673 000 unknowns, as many as the memory here allowed for the taller pad, with slightly coarser elements in the pad than the PETG Version's. The PETG Version's mesh study (TPU 95A) suggests the squeeze is probably 5 to 10 % below its converged value; the joint forces changed by less than 1 % between its meshes.
- **Downstream parts.** The links, gear arms, worm wheels, worm and frame plates take the joint forces of the earlier jaw model at the TPU 85A grip (section 4.2).
- **Worm-drive friction.** The worm drive is taken at a friction coefficient of 0.25 (efficiency 0.336), as in the PETG Version. Aluminium on aluminium is about 0.3 when greased and above 1 when clean and dry (section 6), so the real grip force depends on how the worm is finished and lubricated.

### 7.2 Simple physical tests

- **Payload test.** Increase the payload until it slips, at a few openings, held from the side. Measure the grip force at the same time (a thin load cell between the pads). Together they give the real pad friction coefficient and the real grip, which decide whether the bottles hold.
- **Grip-force test.** With the motor at stall, measure the grip force between the pads at one opening. It checks the worm drive's efficiency, which sets every load in this report.
- **Pad squeeze test.** Press a pad against a can with a known force and measure how far it squeezes. That calibrates the TPU modulus behind section 4.3.
- **Peel and shear test of the glued pad.** Glue a pad onto an aluminium strip as in production, and pull it off (peel) and along (shear) while measuring the force. Compare with the glue-line stresses of section 4.4.
- **Creep test.** Measure how much grip a held object loses over a few hours: TPU pads relax under a sustained squeeze.

## 8. How to reproduce

The scripts in [`scripts/`](scripts) are the exact ones behind this report and the ParaView package, the same for every pad grade, and the same as the PETG Version's with the aluminium settings in `fea_setup.py`. They need our CAD workspace to run as they stand: the parts of `Assembly_GripperV5d6_N20_AluminumSheet.step` cached as one BREP file per part with an `index.json`, and the motion library that poses the parts at any gear angle.

Order of a full run for TPU 85A (each step a fresh Python process, with `GRIP_GRADE=85A` and `FEA3D_CACHE` set to this grade's result folder; `scripts/README.md` lists the variables):

1. `fea_pad.py`: the pad contact for the three side grips and four TPU grades (2D section model, about 10 minutes).
2. `run_parts.py 85A`: the per-part solves of the earlier jaw model, the links, gear arms, worm wheels, worm and frame plates at the TPU 85A grip (about 35 minutes; `STEPS=` runs a subset).
3. gmsh on `jawpad_alu.geo` (the jaw and pad BREP files next to it), then `run_grade.py 85A`: the jaw with its glued pad, the first pass, the stress pass with even pressure, the pressure ramp and the stress pass with the gradient that keeps the pad face straight (about 50 minutes on 2 cores, with 6 GB of memory).
4. `post_jawpad.py` (with `GRIP_SA3` set to this folder): the tables in `data/`. `run_export_jawpad.py` (with `GRIP_PKG` set too): the ParaView package and the renders of figure 1. `report_numbers.py` reads the numbers this report quotes.

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8, triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6.

**FreeCAD FEM:** run `freecad/GripperV5d6_FEM.FCMacro` in FreeCAD 1.0 or newer to rebuild the jaw (with its pad), link and gear-arm analyses in FreeCAD with the TPU 85A loads; see [`freecad/README.md`](freecad/README.md). It needs only the STEP files in `../../CAD/Step Files`.

## 9. Files in this folder

| Path | What it is |
|---|---|
| `README.md` | this report |
| `pictures/01_fea3d_container_cases.png` | the gripper holding a can and two bottles from the side, stress colours, TPU 85A pads |
| `pictures/02_jaw_pad_bonded.png` | the right jaw with its glued TPU 85A pad: stress in both materials |
| `pictures/03_pad_squeeze_profiles.png` | TPU pad squeeze and contact pressure along the pad, four grades in 2D and TPU 85A in 3D |
| `pictures/04_pad_squeeze_sections.png` | TPU pad section squeezed against each container, 95A and 60A (2D) |
| `pictures/05_pad_wraparound_glue.png` | how the wrap-around pad sits on the jaw's finger, and where it is glued |
| `pictures/06_bond_stresses.png` | the stresses the TPU 85A pad passes to the jaw across the glue line |
| `data/fea3d_load_cases.csv` | the three side-grip load cases with TPU 85A pads: contact point, jaw angle, grip force, friction needed, joint forces |
| `data/fea3d_results_by_case.csv` | peak stresses, safety factor against yield and displacement of every analysed part, per case |
| `data/jaw_pad_bonded.csv` | the jaw with its glued TPU 85A pad: jaw and pad stresses, squeeze, glue-line stresses, per case and pass |
| `data/jaw_joint_forces.csv` | the jaw's joint forces and moments, glued pad against the earlier model, and the four-bar statics |
| `data/fea3d_pad_squeeze.csv` | pad squeeze, contact length, pressure and strain per case and grade: 2D section model (plane strain and plane stress) and the glued 3D model where it was run |
| `scripts/` | the 3D FEA scripts, the gmsh script of the jaw-and-pad mesh and the scripts that build the FreeCAD folder (need our CAD part cache to run; see section 8 and `scripts/README.md`) |
| `freecad/README.md` | how to run the FreeCAD FEM set-up, and FreeCAD's results against this report |
| `freecad/GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and solves the jaw with its pad, both links and the four gear arms for the three side grips, TPU 85A loads |
| `freecad/LOAD_SHEET.md` | every load, support and face of every analysed part and grip, for FreeCAD |
| `freecad/load_sheet.csv`, `freecad/load_sheet.json` | the same loads as a table and as data |
| `freecad/freecad_check.csv` | FreeCAD against this report, per part and grip |

The ParaView package, `Aluminum_Gripper_3D_FEA_ParaView/TPU 85A`, is a separate folder: the whole gripper as meshes for each case, the result fields on the fifteen analysed aluminium parts, the two TPU 85A pads and their glue lines, stress- and squeeze-coloured GLB files, the four-grade pad comparison, the placed containers and three ParaView scripts. Its README explains how to open them.

## 10. Sources

**Aluminium, adhesive and friction:**

- ASM / Aerospace Specification Metals data sheet, aluminium 6061-T6: tensile yield strength 276 MPa, ultimate 310 MPa, modulus 68.9 GPa, Poisson's ratio 0.33, bearing yield 386 MPa, fatigue strength 96.5 MPa at 5 × 10⁸ cycles: <https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf>
- LOCTITE 406 technical data sheet (cyanoacrylate for plastics and rubbers): lap shear strength 12 MPa on etched aluminium (ISO 4587): <https://hydraquip.co.uk/wp-content/uploads/techsheets/Hydraquip_Technical_Data_Sheet_TS67936.pdf>
- Engineering ToolBox, friction coefficients: aluminium on aluminium 1.05 to 1.35 clean and dry, 0.3 lubricated: <https://engineeringtoolbox.com/friction-coefficients-d_778.html>

**Motor:**

- N20 12 V 60 RPM gear motor: stall torque 3 kg·cm, stall current 0.75 A (robu.in): <https://robu.in/?p=75037>

**TPU pads:**

- Ultimaker TPU 95A technical data sheet: tensile modulus 26 MPa, yield stress 8.6 MPa, stress at break 39 MPa (ASTM D638): <https://www.utwente.nl/en/rpl/Data%20sheets/Ultimaker%203/TPU%2095A.pdf>
- Polymaker PolyFlex TPU95, Young's modulus 33.6 MPa: <https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/tpu/polyflex-tm-tpu95>
- MatterHackers PRO Series TPU (95A), tensile modulus 22.75 MPa: <https://matterhackers.com/r/XNT7Rt>
- 3DXFLEX TPU 85A data sheet, tensile modulus 12 MPa (ASTM D638): <https://cdn.shopify.com/s/files/1/0625/4185/6821/files/3DXFLEX_TPU_85A_TDS_v1.0.pdf>
- AzureFilm Flexible 85A data sheet, tensile modulus 12 MPa, tensile stress at yield 4 MPa at 65 % elongation (ASTM D638): <https://azurefilm.com/wp-content/uploads/2023/10/Flexible_85A_TDS-2.pdf>
- BASF Ultrafuse TPU 85A, tensile modulus 20 MPa flat and 27 MPa upright (ISO 527): <https://materialdatacenter.com/ms/en/Ultrafuse/BASF+SE/Ultrafuse+TPU+85A/d0925b1f/7654>
- Gent's relation between Shore A hardness and Young's modulus (used for 60A and 80A): <https://en.wikipedia.org/wiki/Shore_durometer>

**Methods.** Standard elasticity and machine-design results, as in Shigley's *Mechanical Engineering Design* and *Peterson's Stress Concentration Factors*: the stress concentration at a hole (Heywood), bearing stress on a D-flat, the worm-drive efficiency.

## 11. Glossary

- **FEA**: finite-element analysis, which splits a part into small elements and solves for stress and deformation.
- **Quadratic tetrahedron**: a four-cornered element with nodes at its corners and edge midpoints, so stress can vary linearly inside it.
- **Von Mises stress**: a single number combining all the stress components; a ductile metal such as aluminium yields when it reaches the yield strength.
- **Maximum principal stress**: the largest tensile stress at a point.
- **Yield strength**: the stress at which a metal starts to deform permanently; 276 MPa for 6061-T6.
- **Safety factor** (here): the yield strength divided by the peak von Mises stress. Below 1 the part would bend permanently.
- **Plane strain / plane stress**: the two 2D limits for a prism. Plane strain stops the material stretching along the prism (the stiff limit); plane stress lets it stretch freely (the soft limit).
- **Squeeze**: how far the pad's contact face moves toward the jaw under the container's pressure, relative to the jaw.
- **Glue-line stress**: the stress the pad passes to the jaw across their glued interface: normal (pulling the pad off the jaw when positive) and shear (sliding it along the jaw).
- **Shore A**: the indentation hardness scale for rubbers and soft plastics; TPU filaments run from about 60A (soft) to 98A.
- **3-2-1 support**: three point supports that stop a part's rigid-body motion and carry nothing when the loads on it balance.
- **Stall torque**: the torque at which a motor stops turning; it then draws its largest current.
