# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6), Aluminium Version, TPU 60A pads

This folder is the 3D finite-element study of the aluminium build of the gripper, `Assembly_GripperV5d6_N20_AluminumSheet.step` (in [`../../CAD/Step Files/Assemblies`](../../CAD/Step%20Files/Assemblies)), with TPU 60A pads. It repeats the study of the 3D-printed build ([`PETG Version`](../../../PETG%20Version/3D%20Simulation%20and%20Analysis/README.md)) with the same containers, the same method and the same scripts, and answers:

1. What happens when the aluminium gripper holds a real container from the side, now that the motor may push up to its stall torque?
2. How far do the TPU pads squeeze, and where do they touch the container?
3. The pads are separate parts that wrap the tips of the jaws and are glued on. How does the load pass from pad to jaw, and how hard is the glue line worked?
4. Which part is the most stressed in 3D, and how far is it from yielding?

> **Status:** an engineering estimate from 3D finite-element analysis (FEA) of three containers held from the side. Nothing has been load-tested yet. **No safety factor is applied anywhere**; the safety factors quoted are the 6061-T6 yield strength divided by the computed stress.

> **This version: TPU 60A pads (E = 3.61 MPa).** Everything in this folder is for pads moulded or printed in TPU 60A and glued to the aluminium jaws: the jaws' angle, the grip force, every part's stresses, the pads' squeeze and the glue line. The same study with TPU 95A pads is in [`../TPU 95A`](../TPU%2095A/README.md) and with TPU 85A pads in [`../TPU 85A`](../TPU%2085A/README.md); the method and the files are the same in all three. The PETG Version's report for the same pad grade is [here](../../../PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2060A/README.md).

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

The gripper holds three containers from the side, front plate up, so the weight acts along −z. Every designed part is 6061-T6 aluminium, the 60 RPM N20 pushes up to its stall torque of 3.0 kg·cm, and the pads are TPU 60A, glued to the jaws.

| | Can 355 mL | Olive-oil bottle 1 L | Chartreuse 70 cl |
|---|---:|---:|---:|
| grip per jaw (N) | 17.2 | 30.8 | 20.4 |
| friction coefficient needed (TPU gives about 0.5) | 0.22 | 0.33 | 0.41 |
| links: peak von Mises (MPa) / safety factor against yield | 5.7 / 49 | 15.2 / 18 | 17.6 / 16 |
| frame plates, at their M3 screws: peak von Mises (MPa) / safety factor | 18.9 / 15 | 28.5 / 10 | 30.4 / 9 |
| jaw (aluminium): peak von Mises (MPa) / safety factor | 4.5 / 62 | 12.0 / 23 | 5.7 / 48 |
| pad (TPU 60A): squeeze at mid-height, 3D / 2D plane strain (mm) | 1.81 / 1.72 | 3.38 / 2.34 | 1.88 / 1.76 |
| pad: largest compressive strain, 3D (%) | 32 | 48 | 36 |
| glue line between pad and jaw: largest tension / shear (MPa) | 0.67 / 0.16 | 1.22 / 0.56 | 0.91 / 0.21 |
| PETG Version with TPU 60A pads (2.2 kg·cm): grip per jaw (N) / friction coefficient needed | 12.6 / 0.24 | 22.5 / 0.40 | 14.9 / 0.51 |
| against TPU 95A: squeeze / contact length (times) | 4.7 / 2.7 | 5.4 / 3.3 | 4.5 / 2.5 |

The main findings:

- **The aluminium parts are far from yielding.** Apart from the worm, every part keeps a safety factor of 9 or more against the 276 MPa yield of 6061-T6; the most stressed are the frame plates (30.4 MPa von Mises at their M3 screws, section 4.1). The worm's sharp neck corner reaches 136 MPa, a stress singularity, and still stays below yield.
- **More grip than the PETG Version.** The aluminium worm lets the motor push to its 3.0 kg·cm stall torque, so each jaw grips 1.37 times as hard as with the PETG Version's 2.2 kg·cm limit (17.2, 30.8, 20.4 N). The friction coefficient needed drops to 0.22, 0.33, 0.41: every container holds at μ = 0.5 (section 2).
- **The pads squeeze 1.81 to 3.38 mm (TPU 60A)**, about as much as the PETG Version's printed pads (1.93 to 3.50 mm): the taller 13 mm pad face spreads the larger force (section 4.3).
- **The wrap-around pad rolls less under the weight.** The friction that carries the weight tilts each pad, so the contact pressure grows toward its top edge: by 18, 58, 55 % here, against 34, 100, 100 % for the PETG Version's printed pad.
- **Strain: 32 to 48 %.** Far beyond the linear model: the pad numbers are rough indications only.
- **The glue line is lightly loaded.** Its largest tension is 0.67 to 1.22 MPa and its largest shear 0.16 to 0.56 MPa, against 12 MPa for a cyanoacrylate lap joint on aluminium. The tension peaks where the squeezed pad pushes its flanges off the finger (section 4.4).
- **Mind the worm drive.** Every load here assumes the worm drive's friction coefficient is 0.25. Bare aluminium on aluminium galls and is far more grippy when dry; grease the worm, or make the wheels of bronze or brass (section 6).

## 2. Load cases

The three containers of the PETG Version's study, held from the side as loads:

| Container | Model | Mass | Held at |
|---|---|---|---|
| US 12 oz can, 355 mL | 211 body, 202 end, double seam, stay-on tab | 0.394 kg | body, Ø66.1, 61 mm up |
| 1 L Marasca olive-oil bottle | square 74.5 mm glass (corners R 13), ROPP 31.5 aluminium cap | 1.495 kg | flats, 74.5, at its centre of gravity |
| Chartreuse 70 cl | Ø82 glass, bar-top cork stopper, capsule | 1.350 kg | body, Ø82, at its centre of gravity |

The ParaView package `Aluminum_Gripper_3D_FEA_ParaView/TPU 60A/containers/` has them placed between the jaws for every case.

**Side grip.** The gripper is horizontal with its front plate up, and the jaws close on the container. The weight acts along −z, across the plates. Each pad carries half of it by friction, and that friction bends the jaws, links and arms out of their plane.

**Where the pads touch.** The linkage is the same as in the PETG Version, and the four-bar is not a parallelogram, so the pads lean as the jaws open: by 13 to 19° at these openings. Two things follow.

- A round container touches a leaning pad where the pad face is tangent to it, and the contact force points at the container's axis. The two pads' forces then push the container toward the jaw tips. The container stays put only if pad friction also holds that, so the total force on each pad is horizontal (along x).
- A flat face cannot touch a leaning pad at its centre. The square bottle touches each pad first with its rounded vertical edge (R 13 mm), near the pad's palm end, and the jaws stop further open than the flat-to-flat width suggests.

The round containers are placed so that they first touch each pad at its centre, the design contact point. The square bottle is centred on the pads.

**Grip force.** In the PETG Version the N20 had to be current-limited to 2.2 kg·cm, because the printed worm's D-bore would crush on the motor shaft at 2.26 kg·cm. An aluminium worm takes the motor's torque easily: its D-bore would start to yield in bearing at about 17 kg·cm. So here the motor pushes until it stalls, at **3.0 kg·cm**, the stall torque of the 60 RPM N20 (shop listing, section 10). The worm drive is taken with the same friction coefficient as the PETG Version's, 0.25 (efficiency η = 0.336); it turns the motor torque into 1285 N·mm on each gear (943 N·mm in the PETG Version) and pushes the worm along its axis with 198 N. The four-bar statics, applied at the actual contact point, turn the gear torque into the horizontal grip force on each pad. The jaws close past first touch until the squeezed TPU 60A pads push back with that force, so the jaw angle, the contact point and the grip force all follow from the pad grade.

From [`data/fea3d_load_cases.csv`](data/fea3d_load_cases.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| opening (mm) | 66.1 | 74.5 | 82.0 |
| where the container touches the pad | pad centre | 3.2 mm from the palm end | pad centre |
| gear angle at first touch / with TPU 60A pads (°) | 54.40 / 53.12 | 68.49 / 65.75 | 60.73 / 59.24 |
| pad lean (°) | 13.1 | 18.4 | 15.9 |
| grip per jaw (N) | 17.2 | 30.8 | 20.4 |
| link force (N) | 60.6 | 66.4 | 67.5 |
| friction needed per pad: against squeeze-out / weight (N) | 3.2 / 1.9 | 6.8 / 7.3 | 4.8 / 6.6 |
| friction coefficient needed | 0.22 | 0.33 | 0.41 |
| holds with TPU pads (μ ≈ 0.5)? | yes | yes | yes |
| with TPU 95A pads: gear angle (°) / grip (N) / friction coefficient | 54.12 / 17.9 / 0.27 | 67.89 / 33.4 / 0.47 | 60.39 / 21.3 / 0.44 |
| PETG Version, TPU 60A, 2.2 kg·cm: gear angle (°) / grip (N) / friction coefficient | 53.07 / 12.6 / 0.24 | 65.64 / 22.5 / 0.40 | 59.18 / 14.9 / 0.51 |

**What the stall torque changes in the grip.** With the motor pushing up to 3.0 kg·cm instead of the PETG Version's 2.2 kg·cm, each jaw grips 1.37 times as hard: 17.2, 30.8, 20.4 N, against 12.6, 22.5, 14.9 N in the PETG Version with the same pads. The push that tends to squeeze a round container out toward the jaw tips grows in proportion, but the weight does not, so the friction coefficient needed drops: 0.22, 0.33, 0.41, against 0.24, 0.40, 0.51. With TPU 60A pads all three containers hold at a friction coefficient of 0.5. The jaws close 1.28 to 2.75° past first touch, about as far as in the PETG Version (1.33 to 2.85°): the larger force is spread over a pad face 13 mm tall instead of 9 mm. Against TPU 95A pads in this version, the softer pads let the jaws close further (1.28 to 2.75° instead of 0.28 to 0.60°), lean a little less and touch over a longer stretch, so the friction needed changes from 0.27, 0.47, 0.44 to 0.22, 0.33, 0.41.

## 3. Method

### 3.1 Parts and load path

Fifteen aluminium parts (6061-T6) are analysed: both jaws (each with its TPU pad glued on), all four links, all four gear arms, both worm wheels, the worm and both frame plates. Each is meshed with quadratic tetrahedra and solved on its own (scikit-fem, AMG-preconditioned conjugate gradients). The joint forces found on one part are passed on to the next:

1. **Jaw with its pad** (section 3.2). The container presses on the pad face. A first pass holds the jaw like its pins do: radially and axially at the bearing pockets of joint A, and along the link and axially at joint C, free to tilt about the link.
   - That pass splits the out-of-plane load between A and C. Its in-plane joint forces match the four-bar statics to within 1.4 %.
   - A second pass gives the stress field: every joint force goes on as a distributed load and the jaw floats on a 3-2-1 point support that carries nothing.
2. **Links**, front and back. Each takes half the link force. The jaw's tilting moment at C becomes opposite axial forces in the two links. The E-clips tie the C pin to both links, so each takes half the out-of-plane force. Each link is held fixed at pivot B.
3. **Gear arms**, front and back. Each takes half the joint-A force, plus the jaw's tilting moment as opposite forces and half the out-of-plane force. Each arm is held radially at its hub on the Ø6 axle and fully at its four M2 screws.
4. **Worm wheels.** Each takes the screw forces from both its arms. The tooth in mesh carries the worm's force: the tangential part balances the screw torque, and the separating and axial parts come from the worm geometry. The bore is held radially and axially.
5. **Worm.** It takes the tooth forces of both wheels. The D-bore is fixed to the motor shaft and the 688 journal is held radially.
6. **Frame plates.** The loads on the axle and the pivot rod go to the 626 and 625 bearing pockets in proportion to their position along the rod. The worm's reaction goes into the motor-holder and spacer screws. Each plate is held at its six M3 screws into the motor cover.

As in the PETG Version, the parts after the jaw take the joint forces of the earlier jaw model, in which the pad force went straight onto the pad seat. The glued model gives the same in-plane joint forces to within 0.8 %; its out-of-plane forces and tilting moments differ more (table in section 4.2).

### 3.2 The jaw and its glued pad

**The pad.** A TPU pad cannot be printed onto an aluminium jaw, so in this version the pad is a part of its own: it slides over the tip of the jaw's finger like a glove and is glued on (figure 5, section 4.4). Its working part, with the 11 cells behind the 1.6 mm skin, has the same section as the PETG Version's pad, but the pad now also covers the finger's top and bottom faces with 2 mm flanges, so it is 13 mm tall instead of 9 mm and its face is 806 mm² instead of 558 mm². The cells run through the full 13 mm.

**Model.** The jaw and its pad are meshed together as one part with two materials (gmsh, OpenCASCADE fragments of the jaw and pad solids of the assembly), so the mesh is continuous across the interface and the two materials share their nodes there. That is a perfect glue line over the whole contact between pad and jaw, 1941 mm²: the finger's front wall (463 mm²), where the working part sits, its back wall (430 mm²), its rounded end (60 mm²) and its top and bottom faces under the flanges (988 mm²). The PETG Version's printed bond covered the first three, 953 mm². The pad's outer top and bottom faces are free. The glue layer itself is not modelled: it is thin, and stiffer than the TPU.

| | |
|---|---|
| mesh | gmsh, 141 068 tetrahedra: 37 820 in the jaw, 103 248 in the pad. 0.45 mm in the pad's skin and 0.6 mm in its ribs where the containers touch, 1.1 mm in the rest of the pad, 0.8 mm at the pin pockets, up to 2.5 mm in the jaw (`scripts/jawpad_alu.geo`) |
| elements | quadratic tetrahedra, 673 224 unknowns |
| aluminium 6061-T6 (jaw) | E = 68 900 MPa, ν = 0.33 |
| TPU 60A (pad) | E = 3.61 MPa, ν = 0.47 (section 3.3) |

**Loads.** The container's contact with the pad comes from the pad contact model of section 3.3, solved with TPU 60A: the pressure along the pad face, the in-plane friction that keeps the container from being squeezed out, and the vertical friction that carries the weight, both in proportion to the pressure. These act on the pad's outer face, over its full 13 mm height. Integrated over the 3D mesh, they match the contact model's total force to within 0.02 % (can), 5.32 % (oil bottle) and 0.03 % (Chartreuse); a small uniform-plus-linear correction then makes the force and moment exact. The oil bottle's larger mismatch comes from its corner, which squeezes the pad right up to the pad's rounded palm end: the last bit of the 2D contact has no flat face to act on in the 3D mesh, and the correction spreads it over the rest of the contact. The joint loads and the two passes are those of section 3.1.

**Pressure over the pad's height.** The contact model gives the pressure along the pad, the same at every height. In 3D, the friction that carries the weight bends the pad's working part downward, and the face tilts: with an even pressure, the bottom edge of the contact squeezes in 0.38 mm (can), 2.84 mm (oil bottle) and 1.18 mm (Chartreuse) more than the top edge. A rigid, upright container cannot follow that tilt, so the pressure grows toward the top edge until the face stays straight. A second solve, with a pressure that grows linearly from the bottom edge to the top edge and has no net force, gives that gradient by superposition. The stress pass uses the pressure p(y)·(1 + a·(z − 23)/6.5) with a = 0.18 (can), 0.58 (oil bottle) and 0.55 (Chartreuse): at the top edge the pressure is 18, 58 and 55 % above its mean, at the bottom edge as much below. The contact force's line of action moves up by 0.3, 0.9 and 0.8 mm, which changes the jaw's tilting moments at its pins (section 4.2). Every case needs a gradient below 1, so the pressure stays positive over the whole height. The PETG Version's 9 mm printed pad needed 0.34, 1.00, 1.00 with the same grade: here the flanges hold the working part to the finger's top and bottom faces, so the pad rolls less under the weight.

**What comes out:**

- stresses in the jaw (aluminium) and in the pad (TPU), each averaged over its own elements at the nodes, so the two materials are not mixed at the interface;
- the pad's **squeeze**: its displacement toward the jaw relative to the glued interface, after the interface's best-fit rigid motion is taken out;
- the **glue-line stresses**: the normal (tension positive) and shear stress the pad passes to the jaw across the interface, from the stresses in the TPU next to it;
- how far the interface departs from a rigid motion, which checks the rigid-jaw assumption of the contact model.

TPU 60A is solved with both passes and with the pressure gradient. The same steps were run for TPU 95A and TPU 85A, each in its own folder next to this one. The 2D section model gives the four grades side by side (section 4.3).

### 3.3 TPU pad contact (2D section model)

The pad's working part is a prism: its section, with the cells and ribs, is the same through the full 13 mm height. A container standing upright touches it along lines parallel to z. So the contact is found on the pad's 2D mid-section, carrying the force of the full 13 mm face:

- in plane: quadratic triangles, plane strain. Plane stress, the soft limit, is solved too;
- out of plane: anti-plane shear for the friction that carries the weight;
- the pad is held where it is glued to the jaw, and the jaw and the container are rigid in this step. The 3D model checks the rigid jaw: where the jaw holds the pad, it departs from a rigid motion by at most 0.002 mm, 0.1 % of the pad's squeeze or less. It also adds what the section cannot show: in the 2 mm flanges at the top and bottom, the working part is held by the flange instead of directly by the jaw's front wall.

The jaw closes past first touch until the horizontal pad force equals the grip force at the contact point. The contact is solved exactly: an active set of contact nodes, with the jaw angle as an extra unknown. The friction the container needs is spread over the contact in proportion to the pressure. Four TPU grades are compared, as in the PETG Version:

| Grade | E (MPa) | Source |
|---|---:|---|
| 95A | 26.0 | Ultimaker TPU 95A data sheet, ASTM D638. Other brands list 9 to 67 MPa. |
| 85A | 12.0 | 3DXFLEX TPU 85A and AzureFilm Flexible 85A data sheets, ASTM D638. BASF Ultrafuse 85A lists 20 to 27 MPa (ISO 527). |
| 80A | 9.35 | Gent's relation from the Shore A hardness. No filament data sheet found gives a modulus for 80A. |
| 60A | 3.61 | Gent's relation from the Shore A hardness. |

Poisson's ratio is taken as 0.47 for all four grades. In this folder the pads are TPU 60A: the structural parts and the ParaView scenes use its contact.

### 3.4 Simplifications

- The left jaw, left pad and left links carry the mirror image of the right-side result. The left gear arms and left worm wheel have their own meshes and solves.
- The frame plates are meshed whole: flat 6 mm plates with a 1 mm boss ring round each 626 pocket.
- The analysis is static at 1 g, with no shocks and no gripper self-weight.
- Aluminium is linear elastic. Every part except the worm's sharp neck corner stays far below yield (section 4.1), where that is exact.
- The pads are linear elastic, but TPU 60A reaches 32 to 48 % compressive strain, far beyond what a linear model describes: a real pad stiffens when squeezed this hard, and its thin ribs may buckle. Its squeeze and strain are rough indications only.
- The contact is found with a rigid jaw (section 3.3), and its tractions are then put on the glued 3D model. This one-way coupling holds because the jaw stays close to rigid where it holds the pad: an aluminium jaw is 34 times stiffer than a PETG one.

## 4. Results

### 4.1 The gripper holding the three containers

![Gripper holding the three containers from the side, 3D FEA](pictures/01_fea3d_container_cases.png)

**Figure 1.** The gripper holding each container from the side, with TPU 60A pads.

- Colour is von Mises stress in the aluminium parts, on one 0–40 MPa scale for all three panels.
- The aluminium shapes are drawn 100 or 500 times larger than the computed deformation. The pads, in their CAD colour, move with their jaws (their squeeze is in section 4.3). The containers are drawn faint.
- The front frame plate and its hardware are hidden so the links, arms and wheels can be seen.
- The worm's neck corner, at 134 to 136 MPa, is out of sight in this view.
- Each title gives the highest von Mises stress in the jaws, links and gear arms, and the pad friction coefficient that the case needs.

**Peak stresses.** Each cell gives von Mises / max principal stress in MPa, the highest over every part of the group, from [`data/fea3d_results_by_case.csv`](data/fea3d_results_by_case.csv).

| Part group | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaws (with their glued pads) | 4.5 / 2.7 | 12.0 / 6.0 | 5.7 / 5.3 |
| links | 5.7 / 8.4 | 15.2 / 22.6 | 17.6 / 26.1 |
| gear arms | 4.4 / 3.7 | 6.9 / 7.9 | 8.2 / 9.6 |
| worm wheels | 18.7 / 16.8 | 20.0 / 14.5 | 20.8 / 14.4 |
| worm (neck corner) | 135.8 / 140.2 | 134.3 / 138.4 | 134.8 / 139.0 |
| frame plates (at their screws) | 18.9 / 22.3 | 28.5 / 35.5 | 30.4 / 37.3 |
| TPU 60A pads (von Mises only) | 1.2 | 1.7 | 1.3 |
| lowest safety factor against yield, every part but the worm | 15 | 10 | 9 |

Every group but the worm stays below 31 MPa von Mises, a safety factor of 9 or more against the 276 MPa yield; the most stressed are the frame plates. Against the PETG Version with the same pads, the stresses are of the same order: the parts carry the same weight, the grip force is 1.37 times larger, and they are made of a material whose strength is six times that of printed PETG.

What the 3D analysis shows:

1. **The side grip loads the fingers across the plates.**
   - The weight hangs on the pad friction along −z, and the jaw's pins carry it to the links and gear arms as an out-of-plane couple.
   - The 5 mm links take it in out-of-plane bending: 17.6 MPa von Mises (26.1 MPa max principal) with the Chartreuse, a safety factor of 16, and 0.024 mm of deflection at joint C (0.81 mm in the PETG Version).
   - The link stress comes mostly from that bending, which the weight sets, not from the link force, which the grip sets. So it is about what it was in the PETG Version (28.3 MPa max principal there), while aluminium is six times as strong.
   - This assumes pivot B holds the links square to their rod. A looser pivot moves load to the gear arms through joint A.
2. **The worm's neck corner is the most stressed point in every case.** It sits at y = 9 mm, the sharp step from the Ø4.6 root to the Ø8 hub.
   - The motor shaft carries both the 294 N·mm stall torque and the 198 N axial thrust, so both pass through the thin neck.
   - The corner has no fillet, so its 135 MPa peak is a stress singularity and overstates the real stress. It is still a safety factor of about 2 against yield even there, and the stress a little away from the corner is far lower.
   - Give the step a fillet of 0.5 mm or more, and give the thrust a shoulder or bearing so that the neck and the N20 gearbox do not carry it.
3. **Grip.**
   - The pads lean 13 to 19°, so their push squeezes round containers toward the jaw tips. The friction must hold that as well as the weight.
   - At the 3.0 kg·cm stall torque the TPU 60A pads need 0.22, 0.33, 0.41 (can, oil bottle, Chartreuse): every container holds at μ = 0.5.
   - The oil bottle's grip force is the highest (30.8 N) because its corner touches near the palm end of the pad, where the linkage gives more grip per unit of motor torque.
4. **Frame plates** peak at the M3 screws that hold them to the motor cover: up to 30.4 MPa von Mises in the bottle cases, a safety factor of 9. Each plate is analysed alone, without the other plate, the motor cover and the spacers, so its 0.034 mm deflection is an upper bound (1.14 mm for the PETG Version's printed plates).
5. **The jaws, gear arms and worm wheels** stay at or below 21 MPa in every case. The worm-wheel peaks are at the tooth roots next to the mesh; their stress hardly changes from load to load, because the motor torque, not the weight, loads the teeth.

### 4.2 The jaw and its glued pad

![The right jaw with its glued TPU pad, cut just above the jaw's bottom face and at mid-height](pictures/02_jaw_pad_bonded.png)

**Figure 2.** The right jaw with its glued TPU 60A pad, cut through just above the jaw's bottom face, under the pad's bottom flange (left), and at mid-height (right), for each container.

- Colour: von Mises stress, on a 0–10 MPa scale in the jaw (aluminium) and a 0–3 MPa scale in the pad (TPU), each averaged over its own elements so that the two materials are not mixed at the glue line.
- The pad face is at x = 0, at the bottom of each panel, and the container presses on it from below. The horizontal axis runs from the palm end of the pad (0) to its tip.
- Grey dots: the container's outline at the jaws' final angle. The panels show only the part of the jaw that holds the pad.

**How the load gets into the jaw.** The container presses on the pad's 1.6 mm skin. The ribs right behind the contact carry the pressure to the finger's front wall, and the glue passes it into the jaw (figure 6). From there the jaw carries it to its pins.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv), TPU 60A, stress pass with the pressure gradient over the height:

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaw: peak von Mises / max principal (MPa) | 4.48 / 2.75 | 11.95 / 6.03 | 5.70 / 5.29 |
| where | the finger's bottom edge right behind the contact, under the pad's flange | inner corner at the pad's palm end, bottom face | edge of the bearing seat at C, top face |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the glue line's edges: von Mises / max principal (MPa) | 4.48 / 2.60 | 11.95 / 6.03 | 5.61 / 3.92 |
| jaw: safety factor against yield, at the peak | 62 | 23 | 48 |
| jaw: largest displacement relative to the pin pockets (mm) | 0.0136 | 0.0096 | 0.0221 |
| earlier jaw model at the same grip (pad force on the seat): von Mises / max principal (MPa), displacement (mm) | 3.12 / 2.80, 0.0141 | 4.45 / 4.01, 0.0087 | 5.85 / 5.48, 0.0229 |
| with TPU 95A pads: jaw peak von Mises / max principal (MPa) | 7.03 / 4.09 | 16.44 / 8.26 | 9.00 / 5.31 |
| PETG Version, TPU 60A: jaw peak von Mises (MPa) / displacement (mm) | 2.48 / 0.361 | 7.62 / 0.286 | 4.98 / 0.669 |
| pad: peak von Mises (MPa) / largest compressive strain (%) | 1.22 / 32.5 | 1.72 / 48.1 | 1.34 / 35.7 |
| same with an even pressure over the height: jaw peak von Mises (MPa) / pad strain (%) | 4.82 / 33.9 | 14.48 / 56.3 | 6.77 / 41.1 |

What the table shows:

1. **The aluminium jaw is lightly loaded.** Its peak von Mises stress is 4.5 MPa (can), 12.0 MPa (oil bottle) and 5.7 MPa (Chartreuse): safety factors of 62, 23, 48 against the 276 MPa yield. It moves at most 0.022 mm relative to its pins, about a thirtieth of the PETG jaw's movement with the same pads (0.29 to 0.67 mm): 6061-T6 is 34 times stiffer than PETG.
2. **Where.** For the can the peak is on the finger's bottom edge right behind the contact, which the pad's flange wraps (4.5 MPa), and for the Chartreuse on the edge of the bearing seat at C (5.7 MPa); a millimetre away they are 4.3 and 5.6 MPa. For the oil bottle it is on the sharp inner corner where the finger leaves the jaw, at the pad's palm end, where the bottle's corner presses the pad's end wall against the jaw: 12.0 MPa there (7.6 MPa in the PETG Version, at the same corner), 7.0 MPa a millimetre away. A sharp corner is a stress singularity: its peak grows as the mesh gets finer, so judge it by the value a millimetre away. A 1 mm round in that corner would take the peak out.
3. **The glued pad loads the jaw's corners.** With the pad force put straight on the pad seat (the earlier jaw model), the jaw reaches only 3.1, 4.4, 5.9 MPa. The glued pad passes the load in over the whole glue line, and its flanges pull and push on the finger's top and bottom edges, so the peaks are higher, though still far below yield. The jaw's displacement is the same in both models (0.014, 0.010, 0.022 against 0.014, 0.009, 0.023 mm).
4. **The pad.** TPU 60A reaches 32 to 48 % compressive strain in 3D, against 37 to 49 % in the 2D section model; the largest values sit in the ribs right behind the contact.

**Joint forces.** From [`data/jaw_joint_forces.csv`](data/jaw_joint_forces.csv), first pass (pins held), in the jaw's own frame:

| | model | in-plane force at A / C (N) | out-of-plane force at A / C (N) | tilting moment at A / C (N·mm) |
|---|---|---:|---:|---:|
| Can | earlier | 52.14 / 60.19 | −4.00 / 5.93 | 57.1 / 34.4 |
| | glued, even pressure | 52.09 / 60.13 | −3.82 / 5.75 | 54.1 / 37.2 |
| | **glued, pressure gradient** | 52.09 / 60.13 | −3.62 / 5.55 | 50.9 / 42.3 |
| Oil bottle | earlier | 45.40 / 65.32 | −11.16 / 18.49 | 153.9 / 60.0 |
| | glued, even pressure | 45.74 / 65.70 | −10.53 / 17.86 | 143.4 / 39.9 |
| | **glued, pressure gradient** | 45.70 / 65.64 | −9.58 / 16.90 | 129.0 / 12.8 |
| Chartreuse | earlier | 54.98 / 66.98 | −14.40 / 21.01 | 201.0 / 103.3 |
| | glued, even pressure | 54.96 / 66.96 | −13.83 / 20.45 | 191.3 / 111.6 |
| | **glued, pressure gradient** | 54.95 / 66.95 | −13.18 / 19.80 | 181.1 / 131.4 |

- In plane, the glued jaw's joint forces are within 0.8 % of the earlier model and within 1.4 % of the four-bar statics.
- The out-of-plane force at A drops by 8 to 14 % and the tilting moment at A by 10 to 16 %. The pressure gradient lifts the contact force's line of action, which partly offsets the moment of the friction that carries the weight.
- The tilting moment at C changes most (+23, −79, +27 %), but it is the smaller one: it becomes opposite axial forces in the front and back links.
- The links and the parts after them take the earlier model's joint forces. Its larger tilting moment at A puts slightly more load into the gear arms; the C moments of the oil bottle and the Chartreuse go both ways, so the link results are a fair estimate rather than a bound.

### 4.3 TPU pad squeeze

![Pad squeeze and contact pressure along the pad](pictures/03_pad_squeeze_profiles.png)

**Figure 3.** How far each container squeezes the pad (top row) and the pressure it puts on the pad face (bottom row), along the pad, for the four TPU grades.

- Solid lines: the 2D section model, plane strain. The shaded band runs to the plane-stress model, the soft limit.
- Black dashed line: the glued 3D model of the jaw and pad with TPU 60A, at the pad's mid-height (z = 23 mm).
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
| squeeze, 2D plane stress, 60A (mm) | 2.07 | 2.80 | 2.11 |
| **squeeze, 3D glued, mid-height, 60A (mm)** | **1.81** | **3.38** | **1.88** |
| squeeze, 3D glued, mid-height, 95A (mm) / contact length, 95A (mm) | 0.39 / 4.7 | 0.63 / 2.9 | 0.42 / 6.1 |
| PETG Version, TPU 60A: squeeze, 3D, mid-height (mm) / contact length (mm) | 1.93 / 13.5 | 3.50 / 9.9 | 2.01 / 15.8 |
| contact length along the pad, 60A (mm) | 12.7 | 9.6 | 15.6 |
| peak contact pressure, 60A (MPa) | 0.25 | 0.76 | 0.26 |
| largest compressive strain, 2D, 95A / 85A / 80A / 60A (%) | 9 / 15 / 18 / 37 | 9 / 19 / 23 / 49 | 9 / 16 / 19 / 40 |
| largest compressive strain, 3D glued, 60A (%) | 32 | 48 | 36 |
| pressure over the height, 60A: top edge / bottom edge, against the mean | +18 % / −18 % | +58 % / −58 % | +55 % / −55 % |
| jaws close past first touch, 60A (°) | 1.28 | 2.75 | 1.49 |
| friction coefficient needed, 60A | 0.22 | 0.33 | 0.41 |

What the pad models show:

1. **Squeeze.** The 3D model of the jaw and its TPU 60A pad squeezes 1.81 mm (can), 3.38 mm (oil bottle) and 1.88 mm (Chartreuse) at mid-height: 5, 44, 7 % more than the 2D plane-strain model, 25 to 35 % of the way to plane stress for the round containers. The jaw's own flexing under the pad adds less than 0.002 mm.
2. **About the same squeeze as the PETG Version, for more force.** The PETG Version's printed pad squeezed 1.93, 3.50, 2.01 mm with TPU 60A. Here the grip force is 1.37 times larger, but the pad face is 13 mm tall instead of 9 mm, so the force per millimetre of pad height, and with it the squeeze, stays about the same.
3. **The pads roll less under the weight.** The friction that carries the weight bends the pad's working part downward. With an even pressure over the height, the bottom edge of the contact squeezes 0.38, 2.84, 1.18 mm more than the top edge (0.66, 5.46, 2.06 mm in the PETG Version). The flanges glued to the finger's top and bottom faces stiffen the working part against that rolling. The upright container keeps the face straight, so the pressure grows toward the top edge, by 18, 58, 55 %; the PETG Version's pad needed 34, 100, 100 %.
4. **Contact.** With TPU 60A the contact is 12.7, 9.6, 15.6 mm long and the peak pressure 0.25, 0.76, 0.26 MPa (can, oil bottle, Chartreuse). The pressure peaks under the ribs behind the 1.6 mm skin and drops over the open cells between them (figure 3, bottom row). The square bottle's rounded corner presses over the first 9.6 mm from the palm end.
5. **Strain.** TPU 60A reaches 32 to 48 % compressive strain, far beyond the linear model; the real pad would stiffen and its ribs may buckle, so these numbers are rough indications.
6. **Grip.** All three containers need a friction coefficient below 0.5 (0.22, 0.33, 0.41). Softer TPU may also be grippier, which this analysis does not include; a payload test (section 7.2) measures the real value.

### 4.4 The glue line between pad and jaw

![The wrap-around TPU pad on the jaw's finger, and where it is glued](pictures/05_pad_wraparound_glue.png)

**Figure 5.** How the pad sits on the jaw's finger, and where it is glued (red), from the mesh of section 3.2.

- a: a cut along the pad at mid-height. The working part with its 11 cells lies between the pad face (x = 0) and the finger's front wall; a thin back wall runs along the finger's other side, and the two meet round the finger's end.
- b: a cut through the pad's bottom flange, which covers the finger's bottom face. The top flange is the same.
- c: a cut across the pad at its centre: the pad wraps the finger on all four sides, and the cells run through its full height.

![Glue-line stresses along the pad](pictures/06_bond_stresses.png)

**Figure 6.** The stresses the pad passes to the jaw across the glue line, along the pad, TPU 60A (stress pass with the pressure gradient over the height).

- Top row: normal stress, tension (pulling the pad off the jaw) in red, compression in blue. Bottom row: shear along the glue line.
- Each line is the largest value at that position along the pad, over the face it names: the finger's front wall (solid), where the pad's working part is glued; its back wall (dashed); its rounded end (dotted); and its top and bottom faces, under the flanges (dash-dot).
- Grey band: where the container touches the pad. The vertical scales differ between the containers.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| glued area (mm²) | 1941 | 1941 | 1941 |
| largest tension across the glue line (MPa) | 0.67 | 1.22 | 0.91 |
| largest shear along the glue line (MPa) | 0.16 | 0.56 | 0.21 |
| largest compression (MPa) | 1.55 | 2.91 | 1.96 |
| 99 % of the glued area stays below: tension / shear (MPa) | 0.07 / 0.09 | 0.06 / 0.17 | 0.08 / 0.10 |
| same with an even pressure over the height: largest tension / shear (MPa) | 0.72 / 0.17 | 1.49 / 0.66 | 1.07 / 0.24 |
| with TPU 95A pads: largest tension / shear (MPa) | 1.04 / 0.24 | 1.52 / 0.79 | 1.38 / 0.31 |
| PETG Version, TPU 60A, printed bond: largest tension / shear (MPa) | 0.22 / 0.24 | 0.37 / 1.05 | 0.31 / 0.36 |

What the glue line carries:

1. **Where.** The glue line works right behind the contact: on the finger's front wall, where the pad's working part sits, and on the finger's top and bottom faces under the flanges. The back wall and the rounded end carry almost nothing (figure 6).
2. **Mostly compression.** The container pushes the pad onto the finger: up to 1.5 MPa (can), 2.9 MPa (oil bottle) and 2.0 MPa (Chartreuse). Compression needs no glue at all.
3. **Tension and shear.** The largest tension is 0.67 MPa (can), 1.22 MPa (oil bottle) and 0.91 MPa (Chartreuse), on the finger's top or bottom face, under a flange, behind the contact; the largest shear 0.16, 0.56 and 0.21 MPa. The tension is 2.9 to 3.3 times the PETG Version's printed bond, because here the flanges are glued too: the squeezed working part bulges up and down and pushes the flanges off the finger's top and bottom faces right behind the contact. The shear is lower than the printed bond's (0.24, 1.05, 0.36 MPa): the larger glued area spreads it.
4. **The peaks are local.** Ninety-nine per cent of the glued area stays below 0.08 MPa tension and 0.17 MPa shear.
5. **Margin.** A cyanoacrylate made for plastics and rubbers, such as LOCTITE 406, reaches 12 MPa in lap shear on etched aluminium, and on rubbers the rubber itself tears first. No 60A data sheet found gives a yield stress, but soft TPU tears at well over the 1.22 MPa of the glue line's largest tension. How strong the joint really is depends on the glue and on how the surfaces are prepared (degreased, roughened, primed); a peel test of a glued pad answers it (section 7.2).
6. **The weak spot.** Peeling starts where tension meets an edge. Here that is the flanges' glue right behind the contact: glue the whole inside of the pad, flanges included, and let the glue fill the corners so that no edge of the glue line sits where the pad is pushed off.

## 5. Checks

- **Solver.** A 3D plate with a hole gives a stress concentration of 3.08, against 3.03 from theory for that plate (Heywood).
- **Statics.** The glued model's in-plane joint forces at A and C match the four-bar statics within 1.4 %.
- **Loads on the pad.** Mapped from the 2D contact solution onto the facets of the 3D pad face, the container's force and moment came within 0.02 % (can), 5.32 % (oil bottle) and 0.03 % (Chartreuse) of their targets before a small correction made them exact. In the stress pass the applied loads balance: the three point supports that stop the jaw floating carry at most 1 × 10⁻⁵ N.
- **Pad contact.** Every 2D pad solve converged with all contact nodes in compression and no node of the pad face inside the container. The horizontal pad force matches the motor's grip force at the converged contact point to 0.02 %.
- **Rigid jaw in the contact model.** The 2D contact model holds the pad on a rigid jaw. In the glued 3D model the glued faces move away from a rigid motion by at most 0.0010 mm (can), 0.0003 mm (oil bottle) and 0.0016 mm (Chartreuse), 0.1 % of the squeeze or less, so the rigid jaw is a fair simplification.
- **Pressure over the height.** With the pressure even over the pad's height, the face of the pad tilts: its squeeze differs by 0.38 mm (can), 2.84 mm (oil bottle) and 1.18 mm (Chartreuse) between its bottom and top edges. With the gradient of section 3.2, the re-solved stress pass leaves the face straight to within 0.006 mm over its 13 mm height.
- **Mesh.** The PETG Version's mesh study (TPU 95A, meshes of 355 000 and 612 000 unknowns) changed the joint forces by less than 1 % and the squeeze by 11 to 14 %, so the squeeze here is probably still 5 to 10 % below its converged value. This model's pad elements are a little coarser than the PETG Version's (the pad is 1.9 times larger), and every grade uses the same mesh.

**Against FreeCAD FEM.** The macro in [`freecad/`](freecad/README.md) builds the same jaw with its glued TPU 60A pad, the links and the gear arms in FreeCAD and solves them with CalculiX: another mesher, another solver and another way of applying the loads. A flat rigid strip pushes the pad, and rigid-body constraints carry the pin forces into the seats. FreeCAD averages each node's stress over all the elements around it, so on the glue line it mixes aluminium and TPU; the jaw's stresses below are therefore those of the aluminium nodes off the glue line, in both models (the jaw's own peaks, on the glue line, are in [section 4.2](#42-the-jaw-and-its-glued-pad)). For the jaw, FreeCAD / this report:

| | Can | Oil bottle | Chartreuse |
|---|---|---|---|
| jaw displacement (mm) | 0.0127 / 0.0136 | 0.0081 / 0.0096 | 0.0191 / 0.0221 |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the glue line's edges: von Mises (MPa) | 2.34 / 2.50 | 3.76 / 3.04 | 3.62 / 4.45 |
| the same, max principal (MPa) | 2.34 / 2.32 | 2.56 / 2.97 | 3.61 / 3.92 |
| jaw off the glue line: peak von Mises (MPa) | 2.43 / 3.08 | 3.76 / 4.23 | 4.77 / 5.70 |
| pad squeeze (mm) | 1.446 / 1.808 | 1.838 / 3.379 | 1.379 / 1.884 |

- **The jaw moves 7 to 16 % less in FreeCAD**, whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat; its von Mises stress away from the pin seats and the glue line's edges differs by −6, +24, −19 %.
- **The squeeze differs by −20, −46, −27 %.** FreeCAD's flat strip squeezes the pad evenly over the contact; the round container's contact squeezes it most at the middle, and this report gives that peak.
- **The largest differences are near pin C**, mostly for the oil bottle, where the pin moments enter the jaw: FreeCAD brings them in through rigid seats, this report spreads them over the seat walls as bearing pressure. Away from pin C the two agree more closely; the details are in [`freecad/README.md`](freecad/README.md).
- **The links and gear arms agree:** displacements within 0.1 % (links) and 3 % (gear arms), stresses 2 mm or more from the holes within 4 % and 15 %. The full table is in [`freecad/README.md`](freecad/README.md).

## 6. Design findings and recommendations

1. **Grease the worm drive, or change one of its materials.** Every load in this report assumes a friction coefficient of 0.25 in the worm mesh (efficiency 0.34). Clean, dry aluminium on aluminium has 1.05 to 1.35: the efficiency would fall to 0.07 to 0.10, leaving 21 to 28 % of the grip computed here, and the flanks would gall. Greased it is about 0.3 (efficiency 0.30, 12 % less grip than here), and the drive stays self-locking as long as the friction coefficient is above about 0.13. A bronze or brass worm wheel, or a hard-anodised worm, is the usual way to make a worm drive run well.
2. **Switch the motor off once the jaws stop.** With an aluminium worm nothing limits the motor before it stalls, at 3.0 kg·cm and about 0.75 A. Held at stall, a small motor heats up quickly. The worm self-locks, so the jaws keep their grip with the motor off: detect the stall (current rise or speed drop) and cut the power, or keep a current limit just above what the heaviest object needs.
3. **The bottles now hold.** At the stall torque the TPU 60A pads need 0.22, 0.33, 0.41. The PETG Version, limited to 2.2 kg·cm, needed 0.24, 0.40, 0.51 with the same pads.
4. **Round the worm's neck.** The sharp step from the Ø4.6 root to the Ø8 hub is the most stressed point of the gripper (136 MPa at the corner, a singularity). A fillet of 0.5 mm or more, and a thrust shoulder or bearing for the worm's 198 N axial push, fix it.
5. **Round the inner corner at the pad's palm end.** The oil bottle's corner presses the pad's end wall against the sharp corner where the finger leaves the jaw: 12.0 MPa at the corner, 7.0 MPa a millimetre away. Far from yield, but a 1 mm round in the jaw and the pad would take the peak out and relieve the glue there.
6. **Glue the whole inside of the pad.** The pad is held only by its glue. The glue line is lightly loaded (largest tension 1.22 MPa, largest shear 0.56 MPa), but it is pulled hardest under the flanges, right behind the contact. Degrease and roughen the aluminium, use a glue made for TPU or rubber on metal (a cyanoacrylate for plastics and rubbers with a primer, or a flexible polyurethane or MS-polymer glue), and let it fill the corners. A peel test of one glued pad shows whether it is enough.
7. **The structure has margin to spare.** With every part far from yield, the aluminium build could carry heavier objects or a stronger motor; the limit is then the pads' friction and the worm drive, not the metal. If the parts are cut from a softer alloy or temper (5052 sheet, 6061-T4), with a yield strength a half to two-thirds of 276 MPa, the margins are still ample.

## 7. Limitations and what to check next

### 7.1 Limitations

- **Joints are idealised.** Pins act as rigid supports (first pass) or distributed loads (stress pass), the links are clamped at pivot B, and each frame plate is analysed on its own. Screw preload is not modelled.
- **Aluminium is linear elastic and isotropic.** That is exact below yield, where every part but the worm's neck corner stays. The grade is taken as 6061-T6 for every designed part; a softer alloy or temper (5052 sheet, 6061-T4) yields at a half to two-thirds of 276 MPa, which the margins here still cover.
- **Static strength only**, at 1 g. No fatigue, impact or wear, no gripper self-weight. Aluminium has no fatigue limit: 6061-T6 keeps 96.5 MPa for 5 × 10⁸ cycles in the data sheet's rotating-beam test, so every part but the worm's neck corner is far inside it.
- **TPU pads.** Linear elastic, with E = 3.61 MPa from Gent's Shore A relation (no data sheet found gives one) and Poisson's ratio 0.47. At the strains reached here a real 60A pad is much stiffer than linear and its thin ribs may buckle, so the pad's squeeze, strain and contact are rough indications only.
- **Contact.** The contact is found on the pad's 2D section, with a rigid jaw and a rigid container, and the friction spread in proportion to the pressure; every grade is given the same friction coefficient (0.5). The 3D model takes that pressure along the pad and adds a linear gradient over the height that keeps the face straight. A full 3D contact solve could shape the pressure over the height differently, mostly for the oil bottle, whose contact runs to the pad's rounded palm end.
- **The glue line.** The pad and the jaw are perfectly bonded over their whole CAD interface. The glue layer, its thickness and its strength, which depend on the adhesive and on how the surfaces are prepared, are not modelled; the glue-line stresses are compared with an adhesive data sheet and with the TPU's own yield stress. Gaps where the glue does not reach would raise the stresses elsewhere.
- **Sharp corners.** The glue line's edges and the inner corners of the jaw and pad are sharp in the CAD, so their peak stresses grow with mesh refinement. Values a millimetre away are given beside them.
- **Mesh.** The jaw-and-pad model has 673 000 unknowns, as many as the memory here allowed for the taller pad, with slightly coarser elements in the pad than the PETG Version's. The PETG Version's mesh study (TPU 95A) suggests the squeeze is probably 5 to 10 % below its converged value; the joint forces changed by less than 1 % between its meshes.
- **Downstream parts.** The links, gear arms, worm wheels, worm and frame plates take the joint forces of the earlier jaw model at the TPU 60A grip (section 4.2).
- **Worm-drive friction.** The worm drive is taken at a friction coefficient of 0.25 (efficiency 0.336), as in the PETG Version. Aluminium on aluminium is about 0.3 when greased and above 1 when clean and dry (section 6), so the real grip force depends on how the worm is finished and lubricated.

### 7.2 Simple physical tests

- **Payload test.** Increase the payload until it slips, at a few openings, held from the side. Measure the grip force at the same time (a thin load cell between the pads). Together they give the real pad friction coefficient and the real grip, which decide whether the bottles hold.
- **Grip-force test.** With the motor at stall, measure the grip force between the pads at one opening. It checks the worm drive's efficiency, which sets every load in this report.
- **Pad squeeze test.** Press a pad against a can with a known force and measure how far it squeezes. That calibrates the TPU modulus behind section 4.3.
- **Peel and shear test of the glued pad.** Glue a pad onto an aluminium strip as in production, and pull it off (peel) and along (shear) while measuring the force. Compare with the glue-line stresses of section 4.4.
- **Creep test.** Measure how much grip a held object loses over a few hours: TPU pads relax under a sustained squeeze.

## 8. How to reproduce

The scripts in [`scripts/`](scripts) are the exact ones behind this report and the ParaView package, the same for every pad grade, and the same as the PETG Version's with the aluminium settings in `fea_setup.py`. They need our CAD workspace to run as they stand: the parts of `Assembly_GripperV5d6_N20_AluminumSheet.step` cached as one BREP file per part with an `index.json`, and the motion library that poses the parts at any gear angle.

Order of a full run for TPU 60A (each step a fresh Python process, with `GRIP_GRADE=60A` and `FEA3D_CACHE` set to this grade's result folder; `scripts/README.md` lists the variables):

1. `fea_pad.py`: the pad contact for the three side grips and four TPU grades (2D section model, about 10 minutes).
2. `run_parts.py 60A`: the per-part solves of the earlier jaw model, the links, gear arms, worm wheels, worm and frame plates at the TPU 60A grip (about 35 minutes; `STEPS=` runs a subset).
3. gmsh on `jawpad_alu.geo` (the jaw and pad BREP files next to it), then `run_grade.py 60A`: the jaw with its glued pad, the first pass, the stress pass with even pressure, the pressure ramp and the stress pass with the gradient that keeps the pad face straight (about 50 minutes on 2 cores, with 6 GB of memory).
4. `post_jawpad.py` (with `GRIP_SA3` set to this folder): the tables in `data/`. `run_export_jawpad.py` (with `GRIP_PKG` set too): the ParaView package and the renders of figure 1. `report_numbers.py` reads the numbers this report quotes.

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8, triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6.

**FreeCAD FEM:** run `freecad/GripperV5d6_FEM.FCMacro` in FreeCAD 1.0 or newer to rebuild the jaw (with its pad), link and gear-arm analyses in FreeCAD with the TPU 60A loads; see [`freecad/README.md`](freecad/README.md). It needs only the STEP files in `../../CAD/Step Files`.

## 9. Files in this folder

| Path | What it is |
|---|---|
| `README.md` | this report |
| `pictures/01_fea3d_container_cases.png` | the gripper holding a can and two bottles from the side, stress colours, TPU 60A pads |
| `pictures/02_jaw_pad_bonded.png` | the right jaw with its glued TPU 60A pad: stress in both materials |
| `pictures/03_pad_squeeze_profiles.png` | TPU pad squeeze and contact pressure along the pad, four grades in 2D and TPU 60A in 3D |
| `pictures/04_pad_squeeze_sections.png` | TPU pad section squeezed against each container, 95A and 60A (2D) |
| `pictures/05_pad_wraparound_glue.png` | how the wrap-around pad sits on the jaw's finger, and where it is glued |
| `pictures/06_bond_stresses.png` | the stresses the TPU 60A pad passes to the jaw across the glue line |
| `data/fea3d_load_cases.csv` | the three side-grip load cases with TPU 60A pads: contact point, jaw angle, grip force, friction needed, joint forces |
| `data/fea3d_results_by_case.csv` | peak stresses, safety factor against yield and displacement of every analysed part, per case |
| `data/jaw_pad_bonded.csv` | the jaw with its glued TPU 60A pad: jaw and pad stresses, squeeze, glue-line stresses, per case and pass |
| `data/jaw_joint_forces.csv` | the jaw's joint forces and moments, glued pad against the earlier model, and the four-bar statics |
| `data/fea3d_pad_squeeze.csv` | pad squeeze, contact length, pressure and strain per case and grade: 2D section model (plane strain and plane stress) and the glued 3D model where it was run |
| `scripts/` | the 3D FEA scripts, the gmsh script of the jaw-and-pad mesh and the scripts that build the FreeCAD folder (need our CAD part cache to run; see section 8 and `scripts/README.md`) |
| `freecad/README.md` | how to run the FreeCAD FEM set-up, and FreeCAD's results against this report |
| `freecad/GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and solves the jaw with its pad, both links and the four gear arms for the three side grips, TPU 60A loads |
| `freecad/LOAD_SHEET.md` | every load, support and face of every analysed part and grip, for FreeCAD |
| `freecad/load_sheet.csv`, `freecad/load_sheet.json` | the same loads as a table and as data |
| `freecad/freecad_check.csv` | FreeCAD against this report, per part and grip |

The ParaView package, `Aluminum_Gripper_3D_FEA_ParaView/TPU 60A`, is a separate folder: the whole gripper as meshes for each case, the result fields on the fifteen analysed aluminium parts, the two TPU 60A pads and their glue lines, stress- and squeeze-coloured GLB files, the four-grade pad comparison, the placed containers and three ParaView scripts. Its README explains how to open them.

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
