# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6), TPU 85A pads

This folder is the 3D finite-element study of the gripper in `Assembly_GripperV5d6_N20_3DPrinted.step` (in [`../../CAD/Step Files/Assemblies`](../../CAD/Step%20Files/Assemblies)), with TPU 85A pads. It follows on from an earlier 2D study of the kinematics, the drive train and the carrying capacity, and answers what a 2D model cannot:

1. What happens when the gripper holds a real container from the side, with the weight acting across the plates?
2. How far do the TPU pads squeeze, and where do they touch the container?
3. The pads are printed onto the jaws with beam interlocking. How does the load pass from pad to jaw, and how hard is that bond worked?
4. Which part is the most stressed in 3D?

> **Status:** an engineering estimate from 3D finite-element analysis (FEA) of three containers held from the side. Nothing has been load-tested yet. **No safety factor is applied anywhere.**

> **This version: TPU 85A pads (E = 12.00 MPa).** Everything in this folder is for pads printed in TPU 85A: the jaws' angle, the grip force, every part's stresses, the pads' squeeze and the bond. The same study with TPU 95A pads is in [`../TPU 95A`](../TPU%2095A/README.md) and with TPU 60A pads in [`../TPU 60A`](../TPU%2060A/README.md); the method and the files are the same in all three.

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

The gripper holds three containers from the side, front plate up, so the weight acts along −z. The 60 RPM N20 is current-limited to 2.2 kg·cm and the pads are TPU 85A.

| | Can 355 mL | Olive-oil bottle 1 L | Chartreuse 70 cl |
|---|---:|---:|---:|
| grip per jaw (N) | 13.0 | 23.9 | 15.5 |
| friction coefficient needed (TPU gives about 0.5) | 0.27 | 0.48 | 0.52 |
| links, the most stressed finger part: max principal (MPa) | 8.8 | 24.0 | 28.2 |
| jaw (PETG): peak von Mises / away from the pin seats and the bond's edges (MPa) | 2.5 / 2.0 | 9.2 / 2.8 | 5.0 / 3.9 |
| pad (TPU 85A): squeeze at mid-height, 3D / 2D plane strain (mm) | 0.76 / 0.70 | 1.27 / 1.00 | 0.81 / 0.73 |
| pad: largest compressive strain, 3D (%) | 15 | 27 | 18 |
| bond between pad and jaw: largest tension / shear (MPa) | 0.22 / 0.31 | 0.46 / 1.29 | 0.42 / 0.46 |
| against TPU 95A: squeeze / contact length (times) | 1.8 / 1.6 | 1.9 / 1.8 | 1.8 / 1.5 |

The main findings:

- **The softer pad changes the pads, not the structure.** The peak stresses of the links, gear arms, worm wheels, worm and frame plates stay within about 2 % of the TPU 95A results; the jaw's are up to 5 % lower (9.2 against 9.4 MPa at the oil bottle's corner). The links are still the finger parts to watch: 28.2 MPa max principal with the Chartreuse, a safety factor of about 1.6 against 45 MPa (section 4.1).
- **The pads squeeze 0.76 to 1.27 mm (TPU 85A)**, 1.8 to 1.9 times as much as TPU 95A, over a contact 1.5 to 1.8 times as long, at 65 to 80 % of 95A's peak pressure (section 4.3).
- **The grip gets a little better.** The jaws close further past first touch, the pads lean a little less, and less friction is needed against the squeeze-out. The oil bottle now needs a friction coefficient of 0.48 and holds at μ = 0.5; the Chartreuse needs 0.52 and still just slips (section 2).
- **The pads roll about twice as much as 95A under the weight.** The friction that carries the weight tilts each pad, so the contact pressure grows toward the top edge of the pad: by 31 % (can), 95 % (Chartreuse) and 100 % (oil bottle, whose pressure falls to nothing at the pad's bottom edge).
- **Strain: 15 to 18 % for the round containers, 27 % at the oil bottle's corner.** A linear model is a fair guide for the first and only an approximation for the second (section 4.3).
- **The beam-interlocked bond is lightly loaded.** Its largest tension is 0.2 to 0.5 MPa and its largest shear 0.3 to 1.3 MPa, mostly a little below 95A's, against 4 MPa at which TPU 85A yields. The peaks sit at the bond's edges on the pad's top and bottom faces, where the slicer leaves two layers without beams (section 4.4).
- **The worm's neck corner is the most stressed point in every case** (99 MPa at a sharp step, a stress singularity), as with 95A.

## 2. Load cases

The 2D model cannot see loads that act across the plates. The 3D analysis adds them, using three real containers held from the side as loads:

| Container | Model | Mass | Held at |
|---|---|---|---|
| US 12 oz can, 355 mL | 211 body, 202 end, double seam, stay-on tab | 0.394 kg | body, Ø66.1, 61 mm up |
| 1 L Marasca olive-oil bottle | square 74.5 mm glass (corners R 13), ROPP 31.5 aluminium cap | 1.495 kg | flats, 74.5, at its centre of gravity |
| Chartreuse 70 cl | Ø82 glass, bar-top cork stopper, capsule | 1.350 kg | body, Ø82, at its centre of gravity |

The three container models are STEP assemblies (`Container_*.step`), each with a step-by-step sheet. The ParaView package `Gripper_3D_FEA_ParaView/TPU 85A/containers/` has them placed between the jaws for every case.

**Side grip.** The gripper is horizontal with its front plate up, and the jaws close on the container. The weight acts along −z, across the plates. Each pad carries half of it by friction, and that friction bends the jaws, links and arms out of their plane.

**Where the pads touch.** The four-bar is not a parallelogram, so the pads lean as the jaws open: by 13 to 19° at these openings (2D report, section 4.1). Two things follow.

- A round container touches a leaning pad where the pad face is tangent to it, and the contact force points at the container's axis. The two pads' forces then push the container toward the jaw tips, as for the round objects of the 2D report. The container stays put only if pad friction also holds that, so the total force on each pad is horizontal (along x).
- A flat face cannot touch a leaning pad at its centre. The square bottle touches each pad first with its rounded vertical edge (R 13 mm), near the pad's palm end, and the jaws stop further open than the flat-to-flat width suggests.

The round containers are placed so that they first touch each pad at its centre, the design contact point. The square bottle is centred on the pads.

**Grip force.** The 60 RPM N20 is current-limited to 2.2 kg·cm, just under the PETG worm D-bore limit of 2.26 kg·cm (2D report, section 5.4). The dry worm drive (η = 0.336) turns that into 943 N·mm on each gear. The four-bar statics (2D report, section 4.1), applied at the actual contact point, turn the gear torque into the horizontal grip force on each pad. The jaws close past first touch until the squeezed TPU 85A pads push back with that force, so the jaw angle, the contact point and the grip force all follow from the pad grade.

From [`data/fea3d_load_cases.csv`](data/fea3d_load_cases.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| opening (mm) | 66.1 | 74.5 | 82.0 |
| where the container touches the pad | pad centre | 1.9 mm from the palm end | pad centre |
| gear angle at first touch / with TPU 85A pads (°) | 54.40 / 53.87 | 68.49 / 67.30 | 60.73 / 60.10 |
| pad lean (°) | 13.4 | 18.9 | 16.3 |
| grip per jaw (N) | 13.0 | 23.9 | 15.5 |
| link force (N) | 44.9 | 50.1 | 50.1 |
| friction needed per pad: against squeeze-out / weight (N) | 2.8 / 1.9 | 8.1 / 7.3 | 4.1 / 6.6 |
| friction coefficient needed | 0.27 | 0.48 | 0.52 |
| holds with TPU pads (μ ≈ 0.5)? | yes | yes | just no |
| with TPU 95A pads: gear angle (°) / grip (N) / friction coefficient | 54.11 / 13.1 / 0.29 | 67.85 / 24.4 / 0.52 | 60.38 / 15.6 / 0.53 |
| first run: gear angle (°) / grip (N) / friction coefficient / link force (N) | 55.2 / 12.7 / 0.15 / 39.5 | 58.8 / 13.7 / 0.54 / 40.7 | 62.4 / 14.7 / 0.45 / 42.0 |

> The first 3D run put the grip force along the pad normal at the pad centre for every container, without the friction that keeps the container from being squeezed out. With the pads' squeeze and the container's balance included, the link force rises by 14 % (can), 19 % (Chartreuse) and 23 % (oil bottle). The oil bottle's jaws stop at a gear angle of 67.3° instead of 58.8°.

**What the softer pad changes in the grip.** With TPU 85A the jaws close 0.53° (can), 1.19° (oil bottle) and 0.63° (Chartreuse) past first touch, about twice as far as with 95A (0.29°, 0.64° and 0.35°). The pads then lean a little less and touch over a longer stretch, so less friction is needed against the squeeze-out: 2.8, 8.1 and 4.1 N per pad, against 3.1, 9.3 and 4.4 N with 95A. The oil bottle then needs a friction coefficient of 0.48 instead of 0.52 and holds at μ = 0.5. The Chartreuse needs 0.52 (0.53 with 95A) and still just slips; the can needs 0.27. The grip force is 1 to 2 % lower than with 95A, because the jaws stop at a slightly different angle.

## 3. Method

### 3.1 Parts and load path

Fifteen PETG parts are analysed: both jaws (each with its TPU pad bonded on), all four links, all four gear arms, both worm wheels, the worm and both frame plates. Each is meshed with quadratic tetrahedra and solved on its own (scikit-fem, AMG-preconditioned conjugate gradients). The joint forces found on one part are passed on to the next:

1. **Jaw with its pad** (section 3.2). The container presses on the pad face. A first pass holds the jaw like its pins do: radially and axially at the bearing pockets of joint A, and along the link and axially at joint C, free to tilt about the link.
   - That pass splits the out-of-plane load between A and C. Its in-plane joint forces match the four-bar statics to within 1.3 %.
   - A second pass gives the stress field: every joint force goes on as a distributed load and the jaw floats on a 3-2-1 point support that carries nothing, as in the 2D model.
2. **Links**, front and back. Each takes half the link force. The jaw's tilting moment at C becomes opposite axial forces in the two links. The E-clips tie the C pin to both links, so each takes half the out-of-plane force. Each link is held fixed at pivot B.
3. **Gear arms**, front and back. Each takes half the joint-A force, plus the jaw's tilting moment as opposite forces and half the out-of-plane force. Each arm is held radially at its hub on the Ø6 axle and fully at its four M2 screws.
4. **Worm wheels.** Each takes the screw forces from both its arms. The tooth in mesh carries the worm's force: the tangential part balances the screw torque, and the separating and axial parts come from the worm geometry. The bore is held radially and axially.
5. **Worm.** It takes the tooth forces of both wheels. The D-bore is fixed to the motor shaft and the 688 journal is held radially.
6. **Frame plates.** The loads on the axle and the pivot rod go to the 626 and 625 bearing pockets in proportion to their position along the rod. The worm's reaction goes into the motor-holder and spacer screws. Each plate is held at its six M3 screws into the motor cover.

All of these were solved again for the TPU 85A grip (its jaw angle, contact point and grip force). As for TPU 95A, the parts after the jaw take the joint forces of the earlier jaw model, in which the pad force went straight onto the pad seat. The bonded model gives the same in-plane joint forces to within 1.3 %; its tilting moments differ more (table in section 4.2). Solving the links again with the bonded model's joint forces lowers their peak stress by 3 to 6 %, so the results of the links and the parts after them are slightly on the safe side.

### 3.2 The jaw and its bonded pad

**Beam interlocking.** TPU does not stick to PETG well enough on its own, so the slicer weaves the two materials into each other where they meet (figure 5, section 4.4). Within a band about 0.8 to 2.5 mm deep on each side of the CAD interface, 0.8 mm wide beams of each material alternate in a 1.6 mm grid. Two layers run one way, the next two turn by 90°, and the pattern repeats, so the materials lock in three directions. The top two and bottom two layers of the pad have no beams. Once printed, the pad is part of the jaw.

**Model.** The jaw and its pad are meshed together as one part with two materials (gmsh, OpenCASCADE fragments of `Jaw.step` and `TPU_Pad_Dome_R.step`), so the mesh is continuous across the interface and the two materials share their nodes there. That is a perfect bond over the whole contact between pad and jaw, 953 mm². The pad wraps a finger of the jaw like a glove: its working part, with the 11 cells, is bonded along the finger's front wall, a thin back wall along the other side, and the two meet round the finger's end (figure 2). The pad's top and bottom faces are free. The interlocked band, where the materials mix in 0.8 mm beams, is not modelled: it is a detail smaller than the pad's 1.6 mm walls, and it is stiffer than the TPU alone.

| | |
|---|---|
| mesh | gmsh, 127 729 tetrahedra: 35 989 in the jaw, 91 740 in the pad. 0.4 mm in the pad's skin and 0.55 mm in its ribs where the containers touch, 0.9 mm in the rest of the pad, 0.8 mm at the pin pockets, up to 2.5 mm in the jaw (`scripts/jawpad4.geo`) |
| elements | quadratic tetrahedra, 611 646 unknowns |
| PETG (jaw) | E = 2000 MPa, ν = 0.38 |
| TPU 85A (pad) | E = 12.00 MPa, ν = 0.47 (section 3.3) |

**Loads.** The container's contact with the pad comes from the pad contact model of section 3.3, solved with TPU 85A: the pressure along the pad face, the in-plane friction that keeps the container from being squeezed out, and the vertical friction that carries the weight, both in proportion to the pressure. These act on the pad's outer face. Integrated over the 3D mesh, they match the contact model's total force to within 0.08 % for the can and 0.05 % for the Chartreuse; a small uniform-plus-linear correction then makes the force and moment exact. For the oil bottle the mismatch is 5.5 %. With TPU 85A its corner squeezes the pad right up to the pad's palm end (y = −89.2 mm, where 95A stops 0.3 mm short), where the flat pad face meets the pad's rounded end edge, and the last bit of the 2D contact has no face to act on in the 3D mesh. The correction puts that 5.5 % back over the rest of the contact, so the force and moment are exact, but the pressure at the very end of the pad is spread a little. The joint loads and the two passes are those of section 3.1.

**Pressure over the pad's height.** The contact model gives the pressure along the pad, the same at every height. In 3D, the friction that carries the weight bends the pad's working part (the cells between its face and the jaw) downward, and the face tilts: with an even pressure, the bottom edge of the contact squeezes in 0.24 mm (can), 2.11 mm (oil bottle) and 0.78 mm (Chartreuse) more than the top edge. A rigid, upright container cannot follow that tilt, so the pressure grows toward the top edge until the face stays straight. A second solve, with a pressure that grows linearly from the bottom edge to the top edge and has no net force, gives that gradient by superposition. The stress pass uses the pressure p(y)·(1 + a·(z − 23)/4.5) with a = 0.31 (can), 1.00 (oil bottle) and 0.95 (Chartreuse): at the top edge the pressure is 31, 100 and 95 % above its mean, at the bottom edge as much below. The contact force's line of action moves up by 0.5, 1.5 and 1.4 mm, which changes the jaw's tilting moments at its pins (section 4.2). For the oil bottle the gradient that would keep the face perfectly straight is a = 1.01: slightly more than 1, which would make the pressure pull at the pad's bottom edge. The stress pass uses a = 1, the most a contact can give (zero pressure at the bottom edge); the face is then left leaning by 0.02 mm over its height, which is negligible. In reality the lowest strip of the pad would just stop touching.

**What comes out:**

- stresses in the jaw (PETG) and in the pad (TPU), each averaged over its own elements at the nodes, so the two materials are not mixed at the interface;
- the pad's **squeeze**: its displacement toward the jaw relative to the bonded interface, after the interface's best-fit rigid motion is taken out;
- the **bond stresses**: the normal (tension positive) and shear stress the pad passes to the jaw across the interface, from the stresses in the TPU next to it;
- how far the interface departs from a rigid motion, which checks the rigid-jaw assumption of the contact model.

TPU 85A is solved with both passes and with the pressure gradient. The same steps were run for TPU 95A and TPU 60A, each in its own folder next to this one. The 2D section model gives the four grades side by side (section 4.3).

### 3.3 TPU pad contact (2D section model)

The pad is a prism: its section is the same through its 9 mm height. A container standing upright touches it along lines parallel to z. So the contact is found on the pad's 2D section, which is exact for a long prism:

- in plane: quadratic triangles (45 000 of them), plane strain. Plane stress, the soft limit for a 9 mm thick pad, is solved too;
- out of plane: anti-plane shear for the friction that carries the weight;
- the pad is held where it is bonded to the jaw, and the jaw and the container are rigid in this step. The 3D model checks the rigid jaw: where the jaw holds the pad, it departs from a rigid motion by at most 0.042 mm, 5 % of the pad's squeeze or less.

The jaw closes past first touch until the horizontal pad force equals the grip force at the contact point. The contact is solved exactly: an active set of contact nodes, with the jaw angle as an extra unknown. The friction the container needs is spread over the contact in proportion to the pressure. Four TPU grades are compared:

| Grade | E (MPa) | Source |
|---|---:|---|
| 95A | 26.0 | Ultimaker TPU 95A data sheet, ASTM D638. Other brands list 9 to 67 MPa. |
| 85A | 12.0 | 3DXFLEX TPU 85A and AzureFilm Flexible 85A data sheets, ASTM D638. BASF Ultrafuse 85A lists 20 to 27 MPa (ISO 527). |
| 80A | 9.35 | Gent's relation from the Shore A hardness. No filament data sheet found gives a modulus for 80A. |
| 60A | 3.61 | Gent's relation from the Shore A hardness. |

Poisson's ratio is taken as 0.47 for all four grades. In this folder the pads are TPU 85A: the structural parts and the ParaView scenes use its contact.

### 3.4 Simplifications

- The left jaw, left pad and left links carry the mirror image of the right-side result. The left gear arms and left worm wheel have their own meshes and solves.
- The 1 mm raised ribs on the plates' outer faces are left out of the mesh. This makes the plates slightly weaker, so their stresses err on the high side.
- The analysis is static at 1 g, with no shocks and no gripper self-weight.
- The pads are linear elastic. TPU 85A reaches 15 to 18 % compressive strain for the round containers, where a linear model is still a fair guide, and 27 % at the oil bottle's corner, where real TPU is already stiffer than linear (section 4.3).
- The contact is found with a rigid jaw (section 3.3), and its tractions are then put on the bonded 3D model. This one-way coupling holds because the jaw stays close to rigid where it holds the pad.

## 4. Results

### 4.1 The gripper holding the three containers

![Gripper holding the three containers from the side, 3D FEA](pictures/01_fea3d_container_cases.png)

**Figure 1.** The gripper holding each container from the side, with TPU 85A pads.

- Colour is von Mises stress in the PETG parts, on one 0–30 MPa scale for all three panels.
- The PETG shapes are drawn 5 times larger than the computed deformation. The pads, in their CAD colour, move with their jaws (their squeeze is in section 4.3). The containers are drawn faint.
- The front frame plate and its hardware are hidden so the links, arms and wheels can be seen.
- The worm's neck corner, at 98 MPa in every case, is out of sight in this view.
- Each title gives the highest stress in the jaws, links and gear arms, and the pad friction coefficient that the case needs.

**Peak stresses.** Each cell gives von Mises / max principal stress in MPa, the highest over every part of the group, from [`data/fea3d_results_by_case.csv`](data/fea3d_results_by_case.csv).

| Part group | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaws (with their bonded pads) | 2.5 / 2.2 | 9.2 / 6.3 | 5.0 / 4.7 |
| links | 5.5 / 8.8 | 14.9 / 24.0 | 17.5 / 28.2 |
| gear arms | 3.5 / 3.6 | 5.9 / 7.6 | 7.3 / 9.7 |
| worm wheels | 14.8 / 12.9 | 14.0 / 11.0 | 15.1 / 10.6 |
| worm (neck corner) | 98.5 / 103.2 | 99.2 / 103.6 | 98.8 / 103.3 |
| frame plates (at their screws) | 14.9 / 17.5 | 24.7 / 31.8 | 26.9 / 34.0 |
| TPU 85A pads (von Mises only) | 1.8 | 3.2 | 2.1 |

The jaw's 9.2 MPa with the oil bottle is a sharp-corner peak at the pad's palm end; a millimetre away it is 2.8 MPa (section 4.2). The jaws' peaks are up to 5 % below the TPU 95A results and every other part group is within about 2 %: the structural parts carry the same weight and almost the same grip force.

What the 3D analysis shows:

1. **The side grip loads the fingers across the plates.**
   - The weight hangs on the pad friction along −z, and the jaw's pins carry it to the links and gear arms as an out-of-plane couple.
   - The 5 mm links take it in out-of-plane bending: 28.2 MPa max principal with the Chartreuse, a safety factor of about 1.6 against 45 MPa, and 0.8 mm of deflection at joint C.
   - The link stress comes mostly from that bending, not from the link force, so the softer pad, which changes the grip force by only 1 to 2 %, leaves it as it was with 95A.
   - So **on a robot arm that holds bottles from the side, the links are the finger parts to watch**, not the jaws. Thicker links, or links set further apart along the pins, would help.
   - This result assumes pivot B holds the links square to their rod. A looser pivot moves load to the gear arms through joint A.
2. **The worm's neck corner is the most stressed point in every case.** It sits at y = 9 mm, the sharp step from the Ø4.6 root to the Ø8 hub.
   - In this model the motor shaft carries both the 220 N·mm torque and the 145 N thrust, so both pass through the thin neck.
   - The corner has no fillet, so its 99 MPa peak is a stress singularity and overstates the real stress. It still points at the same weak spot as the torsion check of the 2D report (section 5.3), with the thrust added on top.
   - Give the step a fillet, and give the thrust a shoulder (2D report, recommendation 1) so that the neck is not also in tension.
3. **Grip.**
   - The pads lean 13 to 19°, so their push squeezes round containers toward the jaw tips. The friction must hold that as well as the weight.
   - With the 60 RPM motor limited to 2.2 kg·cm, TPU 85A pads hold the can (0.27 needed) and, just, the olive-oil bottle (0.48). The Chartreuse (0.52) is just above μ = 0.5, so it would slip unless the pads are a little grippier or the motor pushes harder.
   - The oil bottle's grip force is the highest (24.0 N) because its corner touches near the palm end of the pad, where the linkage gives more grip per unit of motor torque.
4. **Frame plates** peak at the M3 screws that hold them to the motor cover: up to 34 MPa max principal in the bottle cases, below 9 MPa more than 5 mm from those screws. Each plate is analysed alone, without the other plate, the motor cover and the spacers, so its 1.1 mm deflection is an upper bound.
5. **The jaws, gear arms and worm wheels** stay at or below 15 MPa in every case. The worm-wheel peaks are at the tooth roots next to the mesh. The Lewis formula gives a higher value, 12.4 MPa per kg·cm (2D report, section 8.2, F2) or about 27 MPa at 2.2 kg·cm, because it puts the whole tooth load at one tooth tip.

### 4.2 The jaw and its bonded pad

![The right jaw with its bonded TPU pad, cut at the bottom face and at mid-height](pictures/02_jaw_pad_bonded.png)

**Figure 2.** The right jaw with its bonded TPU 85A pad, cut through at the pad's bottom face (left) and at mid-height (right), for each container.

- Colour: von Mises stress on one 0–4 MPa scale, in the jaw (PETG) and in the pad (TPU), each averaged over its own elements so that the two materials are not mixed at the bond.
- The pad face is at x = 0, at the bottom of each panel, and the container presses on it from below. The horizontal axis runs from the palm end of the pad (0) to its tip.
- The pad wraps a finger of the jaw: the cells lie between the pad face and the finger's front wall, and a thin back wall runs along the finger's other side.
- Grey dots: the container's outline at the jaws' final angle. The panels show only the part of the jaw that holds the pad.

**How the load gets into the jaw.** The container presses on the pad's 1.6 mm skin. The ribs right behind the contact carry the pressure to the finger's front wall, and the bond passes it into the jaw along the finger (figure 6). From there the jaw carries it to its pins, with the stress band along its inner edge toward joint C.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv), TPU 85A, stress pass with the pressure gradient over the height:

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaw: peak von Mises / max principal (MPa) | 2.51 / 2.24 | 9.16 / 6.33 | 5.00 / 4.69 |
| where | edge of the bearing seat at C | inner corner at the pad's palm end, bottom face | edge of the bearing seat at C |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the bond's edges: von Mises / max principal (MPa) | 2.01 / 1.80 | 2.81 / 2.48 | 3.85 / 3.35 |
| jaw: largest displacement relative to the pin pockets (mm) | 0.358 | 0.280 | 0.658 |
| earlier jaw model at the same grip (pad force on the seat): von Mises / max principal (MPa), displacement (mm) | 2.52 / 2.29, 0.379 | 3.86 / 3.52, 0.237 | 5.13 / 4.85, 0.684 |
| with TPU 95A pads: jaw peak von Mises / away from the corners (MPa) | 2.62 / 2.00 | 9.40 / 2.98 | 4.98 / 3.83 |
| pad: peak von Mises (MPa) / largest compressive strain (%) | 1.85 / 15.4 | 3.24 / 27.0 | 2.13 / 17.6 |
| same with an even pressure over the height: jaw peak von Mises (MPa) / pad strain (%) | 2.53 / 16.3 | 11.07 / 33.8 | 5.10 / 22.8 |

What the table shows:

1. **The softer pad hardly changes the jaw.** Its peak stresses, its stresses away from the corners and its deflection stay within a few per cent of the TPU 95A jaw (last rows of the table). The jaw's PETG is 80 to 170 times stiffer than either TPU, so the jaw is loaded by the container's force, whatever the pad's stiffness.
2. **The oil bottle's corner is still the hot spot.** The bottle's rounded corner presses the pad at its palm end, and the bonded pad's end wall pushes and pulls on the sharp inner corner where the jaw's finger leaves the jaw. The jaw reaches 9.2 MPa von Mises on the edge of that corner (9.4 MPa with 95A) and 2.8 MPa a millimetre away (3.0 MPa). The softer pad spreads the corner's load a little.
   - A sharp inner corner between two materials is a stress singularity: its peak grows as the mesh gets finer, so judge it by the value a millimetre away.
   - Even the peak is a safety factor of about 4.9 against 45 MPa.
   - A 1 mm round in that corner, in both the jaw and the pad, would remove the peak.
3. **The pad.** TPU 85A reaches 15 % (can) and 18 % (Chartreuse) compressive strain, close to the 2D section model (16 and 17 %). At the oil bottle's corner it reaches 27 % in 3D (20 % in 2D), at the bottom of the pad's end wall, where the bottle's corner and the weight's drag meet.

**Joint forces.** From [`data/jaw_joint_forces.csv`](data/jaw_joint_forces.csv), first pass (pins held), in the jaw's own frame:

| | model | in-plane force at A / C (N) | out-of-plane force at A / C (N) | tilting moment at A / C (N·mm) |
|---|---|---:|---:|---:|
| Can | earlier | 38.43 / 44.67 | −3.96 / 5.89 | 55.9 / 32.4 |
| | bonded, even pressure | 38.30 / 44.55 | −3.87 / 5.80 | 54.1 / 33.9 |
| | **bonded, pressure gradient** | 38.31 / 44.55 | −3.70 / 5.63 | 51.3 / 38.7 |
| Oil bottle | earlier | 33.22 / 49.28 | −10.62 / 17.95 | 144.9 / 65.7 |
| | bonded, even pressure | 33.61 / 49.71 | −10.28 / 17.61 | 138.5 / 49.0 |
| | **bonded, pressure gradient** | 33.62 / 49.71 | −9.43 / 16.77 | 125.9 / 18.7 |
| Chartreuse | earlier | 40.29 / 49.60 | −14.21 / 20.83 | 196.5 / 96.2 |
| | bonded, even pressure | 40.29 / 49.59 | −14.05 / 20.66 | 191.6 / 99.0 |
| | **bonded, pressure gradient** | 40.29 / 49.60 | −13.46 / 20.08 | 182.6 / 117.5 |

- In plane, the bonded jaw's joint forces are within 1.3 % of the earlier model and within 1.3 % of the four-bar statics.
- The out-of-plane forces drop by 4 to 11 % and the tilting moment at A by 7 to 13 %. The pressure gradient lifts the contact force's line of action, which partly offsets the moment of the friction that carries the weight.
- The tilting moment at C changes most, but it is the smaller one: it becomes opposite axial forces in the front and back links.
- **Effect on the links.** Solving the links again with these joint forces gives a front-link max principal stress of 8.52 MPa (can), 22.66 MPa (oil bottle) and 27.35 MPa (Chartreuse), against 8.84, 23.98 and 28.23 MPa with the earlier model's joint forces: 3 to 6 % lower. The tables in this report keep the earlier, slightly higher values for the links and the parts after them.

### 4.3 TPU pad squeeze

![Pad squeeze and contact pressure along the pad](pictures/03_pad_squeeze_profiles.png)

**Figure 3.** How far each container squeezes the pad (top row) and the pressure it puts on the pad face (bottom row), along the pad, for the four TPU grades.

- Solid lines: the 2D section model, plane strain. The shaded band runs to the plane-stress model, the soft limit for the 9 mm thick pad.
- Black dashed line: the bonded 3D model of the jaw and pad with TPU 85A, at the pad's mid-height (z = 23 mm).
- The dotted line is the pad centre, where the round containers first touch. The square bottle touches near the palm end of the pad (0 mm).
- Pressure is per unit area of pad face; the pad is 9 mm tall.

![Pad sections squeezed against the containers](pictures/04_pad_squeeze_sections.png)

**Figure 4.** The pad section squeezed against each container (2D section model), at true scale, for the stiffest grade (95A, left) and the softest (60A, right). TPU 85A and 80A lie between them.

- Black: the squeezed pad outline. Grey dashes: the pad before it is squeezed. Blue: the container at the jaws' final angle, in the jaw's own frame.
- Colour: the largest compressive strain, on a separate scale for each grade.

**Results.** From [`data/fea3d_pad_squeeze.csv`](data/fea3d_pad_squeeze.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| squeeze, 2D plane strain, 95A / 85A / 80A / 60A (mm) | 0.39 / 0.70 / 0.85 / 1.80 | 0.53 / 1.00 / 1.22 / 2.43 | 0.41 / 0.73 / 0.88 / 1.84 |
| squeeze, 2D plane stress, 85A (mm) | 0.85 | 1.23 | 0.89 |
| **squeeze, 3D bonded, mid-height, 85A (mm)** | **0.76** | **1.27** | **0.81** |
| squeeze, 3D bonded, mid-height, 95A (mm) | 0.42 | 0.66 | 0.45 |
| contact length along the pad, 85A / 95A (mm) | 7.7 / 4.9 | 5.6 / 3.2 | 9.2 / 6.3 |
| peak contact pressure, 85A / 95A (MPa) | 0.37 / 0.57 | 1.09 / 1.38 | 0.37 / 0.54 |
| largest compressive strain, 2D, 95A / 85A / 80A / 60A (%) | 9 / 16 / 19 / 39 | 10 / 20 / 25 / 53 | 10 / 17 / 20 / 42 |
| largest compressive strain, 3D bonded, 85A (%) | 15 | 27 | 18 |
| pressure over the height, 85A: top edge / bottom edge, against the mean | +31 % / −31 % | +100 % / −100 % | +95 % / −95 % |
| jaws close past first touch, 85A / 95A (°) | 0.53 / 0.29 | 1.19 / 0.64 | 0.63 / 0.35 |
| friction coefficient needed, 85A / 95A | 0.27 / 0.29 | 0.48 / 0.52 | 0.52 / 0.53 |

What the pad models show:

1. **Squeeze.** The 3D model of the jaw and its TPU 85A pad squeezes 0.76 mm (can), 1.27 mm (oil bottle) and 0.81 mm (Chartreuse) at mid-height: 1.8 to 1.9 times as much as TPU 95A, roughly in proportion to the moduli (26/12 = 2.2) but a little less, because the softer pad also spreads the load over a longer contact. Against the 2D plane-strain model that is 8, 27 and 10 % more. For the round containers that is a third to a half of the way to plane stress. The oil bottle presses right up to the pad's free palm end, where the TPU can bulge out of plane, and squeezes in a little more than even the plane-stress model gives (1.23 mm). The jaw's own flexing under the pad adds less than 0.05 mm.
2. **The pads roll under the weight, about twice as much as 95A.** The friction that carries the weight bends the pad's working part downward. With an even pressure over the height, the bottom edge of the contact squeezes 0.24, 2.11 and 0.78 mm more than the top edge (0.13, 1.07 and 0.43 mm with 95A). The container is rigid and upright, so in reality the pressure grows toward the top edge until the face stays straight: by 31 % for the can, 95 % for the Chartreuse and 100 % for the oil bottle, whose pressure falls to nothing at the pad's bottom edge.
3. **A longer, gentler contact.** With 85A the contact is 7.7, 5.6 and 9.2 mm long, 1.6, 1.8 and 1.5 times as long as with 95A, and the peak pressure drops from 0.57, 1.38 and 0.54 MPa to 0.37, 1.10 and 0.37 MPa. The pressure still peaks under the ribs behind the 1.6 mm skin and drops over the open cells between them (figure 3, bottom row).
4. **The square bottle loads the end of the pad.** Its rounded corner presses over the first 5.6 mm from the palm end, now right up to the pad's end, at up to 1.1 MPa.
5. **Strain.** 85A stays at 15 to 18 % for the round containers, where a linear model is still a fair guide, and reaches 27 % at the oil bottle's corner, where real TPU is already stiffer than linear and the true squeeze there is likely a little smaller.
6. **Grip.** The softer pads let the jaws close about twice as far past first touch as 95A, so the pads lean a little less and less friction is needed against the squeeze-out (section 2). Softer TPU may also be grippier, which this analysis does not include. A payload test (section 7.2) measures the real value.

### 4.4 The bond between pad and jaw

![Beam interlocking between the TPU pad and the PETG jaw](pictures/05_pad_jaw_beam_interlock.png)

**Figure 5.** How the slicer interlocks the pad with the jaw: one horizontal slice through the pad and the jaw, layer by layer (Bambu Studio's beam interlocking, rebuilt from the same rules). Green: TPU. Black: PETG.

- a and b: a slice through the middle of the pad in each of the two layer patterns. In a, beams run along the bonded wall; in b, they cross it as teeth.
- c and d: the layers through the pad's height along two cuts across the wall. Two layers of one pattern alternate with two of the other, and the top two and bottom two layers have no beams.
- e: close-up of b. TPU teeth run up to 2.5 mm into the PETG, and PETG teeth cross the TPU wall.

![Bond stresses along the pad](pictures/06_bond_stresses.png)

**Figure 6.** The stresses the pad passes to the jaw across their bond, along the pad, TPU 85A (stress pass with the pressure gradient over the height).

- Top row: normal stress, tension (pulling the pad off the jaw) in red, compression in blue. Bottom row: shear along the bond.
- Each line is the largest value over the pad's 9 mm height at that position. Solid: the finger's front wall, where the pad's working part is bonded. Dashed: the back wall. Dotted: the rounded end of the finger.
- Grey band: where the container touches the pad. The vertical scales differ between the containers.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| bonded area (mm²) | 953 | 953 | 953 |
| largest tension across the bond (MPa) | 0.22 | 0.46 | 0.42 |
| largest shear along the bond (MPa) | 0.31 | 1.29 | 0.46 |
| largest compression (MPa) | 0.90 | 4.40 | 1.35 |
| 99 % of the bond area stays below: tension / shear (MPa) | 0.08 / 0.12 | 0.12 / 0.27 | 0.10 / 0.17 |
| same with an even pressure over the height: largest tension / shear (MPa) | 0.23 / 0.34 | 1.13 / 1.57 | 0.50 / 0.54 |
| with TPU 95A pads: largest tension / shear (MPa) | 0.21 / 0.37 | 0.51 / 1.37 | 0.47 / 0.54 |

What the bond carries:

1. **Where.** The bond works right behind the contact, on the finger's front wall. The back wall and the rounded end carry almost nothing.
2. **Mostly compression.** The container pushes the pad onto the finger: up to 0.9 MPa (can), 1.3 MPa (Chartreuse) and 4.4 MPa (oil bottle, where the pad's end wall bears on the corner at the finger's root), 7 to 16 % less than with 95A. Compression needs no bond at all.
3. **Tension and shear are small.** They stay below 0.5 MPa for the round containers. The oil bottle's corner gives 1.3 MPa shear and 0.46 MPa tension at the corner where the pad's end wall meets the finger. Apart from the can's tension (0.23 against 0.21 MPa) they are 6 to 14 % lower than with 95A: the softer pad spreads the load.
4. **The peaks sit on the bond's edges**, where it meets the pad's top and bottom faces. Ninety-nine per cent of the bond area stays below 0.12 MPa tension and 0.27 MPa shear.
5. **Margin.** TPU 85A is weaker than 95A: AzureFilm's Flexible 85A yields at 4 MPa, at 65 % strain (ASTM D638). How strong the interlocked bond is depends on the print and has not been tested. Against the 85A's own yield stress, the bond's largest shear (oil bottle) is about a third of it, and the round containers' largest bond stress about an eighth.
6. **The weak spot.** The slicer leaves the top two and bottom two layers of the pad without beams (figure 5), and keeps beams away from the outer faces ("interlocking boundary avoidance"). Those beam-free strips are exactly where the bond's stresses peak, at its edges on the top and bottom faces. There, only the TPU's own adhesion to PETG holds the pad. The likeliest place for a pad to start peeling is its palm end, on the bottom face, under a heavy bottle held from the side. A peel test of a printed pad would show whether the adhesion is enough (section 7.2).

## 5. Checks

- **Solver.** A 3D plate with a hole gives a stress concentration of 3.08, against 3.03 from theory for that plate (Heywood); the 2D solver gave 3.09 (2D report, section 4.4).
- **Statics.** The bonded model's in-plane joint forces at A and C match the four-bar statics within 1.3 %.
- **Loads on the pad.** Mapped from the 2D contact solution onto the facets of the 3D pad face, the container's force and moment came within 0.08 % (can) and 0.05 % (Chartreuse) of their targets before a small correction made them exact; for the oil bottle 5.5 % had to be added back, because its 2D contact reaches the pad's rounded palm end (section 3.2). In the stress pass the applied loads balance: the three point supports that stop the jaw floating carry at most 1e-05 N.
- **Pad contact.** Every 2D pad solve converged with all contact nodes in compression and no node of the pad face inside the container. The horizontal pad force matches the motor's grip force at the converged contact point to 0.02 %.
- **Rigid jaw in the contact model.** The 2D contact model holds the pad on a rigid jaw. In the bonded 3D model the bonded face moves away from a rigid motion by at most 0.027 mm (can), 0.008 mm (oil bottle) and 0.042 mm (Chartreuse), 5 % of the squeeze or less, so the rigid jaw is a fair simplification.
- **Pressure over the height.** With the pressure even over the pad's height, the face of the pad tilts: its squeeze differs by 0.24 mm (can), 2.11 mm (oil bottle) and 0.78 mm (Chartreuse) between its bottom and top edges. With the gradient of section 3.2, the re-solved stress pass leaves the face straight to within 0.024 mm over its 9 mm height.
- **Mesh.** The mesh study was run with TPU 95A (two meshes, 355 000 and 612 000 unknowns): the joint forces changed by less than 1 % and the squeeze grew by 11 to 14 %, so the squeeze is probably still 5 to 10 % below its converged value. Every grade uses the same mesh; the softer pad's longer contacts span more of its elements.
- **Against the 2D model** (first 3D run, from [`data/fea3d_vs_2d.csv`](data/fea3d_vs_2d.csv)). With in-plane loads only (the can held from the top), the 3D peak stresses were 1.10 times the 2D values in the jaw, 1.04 times in the link and 1.35 times in the gear arm. The 2D model is therefore sound for in-plane loading. The side grip is what it misses: in the can's side grip the link reached 4.88 times its 2D stress.

**Against FreeCAD FEM.** The macro in [`freecad/`](freecad/README.md) builds the same jaw with its bonded TPU 85A pad, the links and the gear arms in FreeCAD and solves them with CalculiX: another mesher, another solver and another way of applying the loads. A flat rigid strip pushes the pad, and rigid-body constraints carry the pin forces into the seats. For the jaw, FreeCAD / this report:

| | Can | Oil bottle | Chartreuse |
|---|---|---|---|
| jaw displacement (mm) | 0.328 / 0.358 | 0.217 / 0.280 | 0.537 / 0.658 |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the bond's edges: von Mises (MPa) | 1.81 / 2.01 | 2.58 / 2.81 | 2.96 / 3.85 |
| the same, max principal (MPa) | 1.80 / 1.80 | 1.51 / 2.48 | 2.92 / 3.35 |
| jaw peak von Mises (MPa) | 2.02 / 2.51 | 4.29 / 9.16 | 4.31 / 5.00 |
| where the peak is | edge of the C seat / edge of the C seat | both on the bond's edge at the inner corner at the pad's palm end | both at the edge of the C seat |
| pad squeeze (mm) | 0.606 / 0.757 | 0.856 / 1.274 | 0.614 / 0.806 |

- **The jaw moves 8 to 23 % less in FreeCAD,** whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat. Its von Mises stress away from the corners is lower by about as much (8 to 23 %).
- **The oil bottle's hot spot is at the same place in both.** Its value depends on the mesh at the sharp corner: 4.3 MPa in FreeCAD, with coarser elements there, and 9.2 MPa here. A millimetre or more away the two give 2.6 and 2.8 MPa von Mises.
- **Where they differ most** is the oil jaw's largest tension away from the corners, on the jaw's top face near pin C: 1.5 MPa in FreeCAD, 2.5 MPa here. That is where the pin moments enter the jaw, so the difference most likely comes from how each model brings them in (rigid seats in FreeCAD, spread over the seat walls here). A real pin, with clearance in a printed hole, lies somewhere between.
- **The squeeze is 20 to 33 % lower in FreeCAD.** Its flat strip squeezes the pad evenly; the round container's contact squeezes it most at the middle, and this report gives that peak. The gap is wider than with 95A (16 to 25 %), probably because the softer pad's longer contact follows the container's curve more, which a flat strip cannot.
- **The links and gear arms agree as with 95A:** displacements within 4 %, stresses 2 mm or more from the holes within about 5 % (links) and 15 % (gear arms). The full table is in [`freecad/README.md`](freecad/README.md).

## 6. Design findings and recommendations

These add to the recommendations of the 2D report (its section 7), which still hold: the thrust shoulder for the worm, a stronger worm-to-motor joint, the motor-current limit, the dry worm, the countersinks and the aluminium-build notes.

1. **On a robot arm, watch the links.** Held from the side, a 1.35 kg bottle bends the 5 mm links to 28 MPa, a safety factor of about 1.6, whatever the pad grade (section 4.1). Thicker links, or front and back links set further apart along the pins, would cut this.
2. **Round the worm's neck.** The sharp step from the Ø4.6 root to the Ø8 hub at y = 9 mm is the most stressed point of the 3D model in every case. A fillet of 0.5 mm or more is the fix, together with the thrust shoulder of the 2D report (recommendation 1), so that the neck is not also in tension.
3. **TPU 85A grips the oil bottle; the Chartreuse is still on the edge.** At openings of 66 to 82 mm the pads lean 13 to 19°, because the four-bar is not a parallelogram, and round containers are pushed toward the jaw tips. With 85A the jaws close further and the pads lean a little less: the oil bottle needs 0.48 (0.52 with 95A) and the Chartreuse 0.52 (0.53). A grippier pad surface, a pad that can tilt on the jaw, or a linkage closer to a parallelogram would help the Chartreuse.
4. **Round the inner corner at the pad's palm end.** Where the pad's end wall meets the jaw's finger, the corner is sharp in both parts. The oil bottle's corner loads it through the bonded pad: 9.2 MPa at the edge, 2.8 MPa a millimetre away (section 4.2). A 1 mm round there, in the jaw and in the pad, would take out the peak and relieve the bond's most loaded spot.
5. **Keep beam interlocking on.** The bond is lightly loaded: its largest tension is 0.46 MPa and its largest shear 1.3 MPa, both at the oil bottle's corner, against 4 MPa at which TPU 85A yields (section 4.4). Its weak spot is its edges on the pad's top and bottom faces, which the slicer leaves without beams. If pads peel in service, lower the "interlocking boundary avoidance", or let the pad wrap a little over the finger's top and bottom edges so that the edge of the bond is not at a free face.
6. **The pads roll under heavy bottles, about twice as much as 95A.** The friction that carries the weight tilts the pad's working part, and the contact moves toward the top edge of the pad: with the oil bottle the pressure falls to nothing at the pad's bottom edge (section 4.3). Ribs that slope less would keep more of the pad in contact.
7. **85A or 95A: decide with a slip test.** TPU 85A squeezes 0.76 to 1.27 mm and stays at 15 to 18 % strain on the round containers (27 % at the oil bottle's corner); 95A squeezes 0.42 to 0.66 mm at about 10 %. 85A holds the oil bottle at μ = 0.5 where 95A just slips, and it may also be grippier, which this analysis does not include. On the computed numbers 85A is a fair choice; a slip test with real printed pads should confirm it.

## 7. Limitations and what to check next

### 7.1 Limitations

- **Joints are idealised.** Pins act as rigid supports (first pass) or distributed loads (stress pass), the links are clamped at pivot B, and each frame plate is analysed on its own. Screw preload is not modelled.
- **PETG is treated as isotropic and linear-elastic.** Real prints are weaker across the layers and creep under a sustained load: a self-locked grip relaxes over hours.
- **Static strength only**, at 1 g. No fatigue, impact or wear, no gripper self-weight.
- **TPU pads.** Linear elastic, with E = 12 MPa from two data sheets (BASF lists 20 to 27 MPa for its 85A, so the squeeze could be up to about half as large) and Poisson's ratio 0.47. The squeeze scales roughly with 1/E. Real TPU is nonlinear and creeps; at the 27 % strain of the oil bottle's corner the linear model overstates the squeeze there.
- **Contact.** The contact is found on the pad's 2D section, with a rigid jaw and a rigid container, and the friction spread in proportion to the pressure; every grade is given the same friction coefficient (0.5). The 3D model takes that pressure along the pad and adds a linear gradient over the height that keeps the face straight. A full 3D contact solve could shape the pressure over the height differently, mostly for the oil bottle, whose pressure reaches zero at the pad's bottom edge and whose 2D contact runs to the pad's rounded palm end.
- **The bond.** The pad and the jaw are perfectly bonded at their CAD interface. The interlocked band and the beam-free layers at the pad's top and bottom faces are not modelled, and the strength of the printed bond is not known. Its stresses are compared only with a TPU data sheet's yield stress.
- **Sharp corners.** The bond's edges and the inner corner at the pad's palm end are sharp in the CAD, so their peak stresses grow with mesh refinement. Values a millimetre away are given beside them.
- **Mesh.** The jaw-and-pad model has 612 000 unknowns, as many as the 7 GB of memory here allowed. The mesh study (with TPU 95A) suggests the squeeze is probably 5 to 10 % below its converged value; the joint forces changed by less than 1 % between the meshes.
- **Downstream parts.** The links, gear arms, worm wheels, worm and frame plates take the joint forces of the earlier jaw model at the TPU 85A grip, which put slightly more stress in the links than the bonded model's (section 4.2).

### 7.2 Simple physical tests

- **Payload test.** Increase the payload until it slips, at a few openings, held from the side. Measure the grip force at the same time (a thin load cell between the pads). Together they give the real pad friction coefficient, which decides whether the bottles hold.
- **Pad squeeze test.** Press a pad against a can with a known force and measure how far it squeezes. That calibrates the TPU modulus behind section 4.3.
- **Peel and shear test of the bond.** Print a short strip of jaw with its pad, interlocked as in production, and pull the pad off (peel) and along (shear) while measuring the force. Compare with the bond stresses of section 4.4; try it with and without the beam-free edge layers.
- **Creep test.** Measure how much grip a held object loses over a few hours.

The 2D report's list of 3D cases (its section 8.2) is covered here for F3, F4, F5, F7 and F8 under the three side grips, F2 and the neck part of F1 at the 2.2 kg·cm motor limit, and partly F10 (the pad's contact, with linear TPU). Still open: the D-flat contact of F1, F6, F9, and a full 3D contact model of the pad with hyperelastic TPU.

## 8. How to reproduce

The scripts in [`scripts/`](scripts) are the exact ones behind this report and the ParaView package, the same for every pad grade. They need our CAD workspace to run as they stand: the parts of `Assembly_GripperV5d6_N20_3DPrinted.step` cached as one BREP file per part with an `index.json`, and the motion library that poses the parts at any gear angle.

Order of a full run for TPU 85A (each step a fresh Python process, with `GRIP_GRADE=85A` and `FEA3D_CACHE` set to this grade's result folder; `scripts/README.md` lists the variables):

1. `fea_pad.py`: the pad contact for the three side grips and four TPU grades (2D section model, about 10 minutes).
2. `run_parts.py 85A`: the per-part solves of the earlier jaw model, the links, gear arms, worm wheels, worm and frame plates at the TPU 85A grip (about 35 minutes).
3. gmsh on `jawpad4.geo` (the jaw and pad BREP files next to it), then `run_grade.py 85A`: the jaw with its bonded pad, the first pass, the stress pass with even pressure, the pressure ramp and the stress pass with the gradient that keeps the pad face straight (about 35 minutes on 2 cores, with 5 GB of memory).
4. `post_jawpad.py` (with `GRIP_SA3` set to this folder): the tables in `data/`. `run_export_jawpad.py` (with `GRIP_PKG` set too): the ParaView package and the renders of figure 1. `report_numbers.py` reads the numbers this report quotes.

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8, triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6.

**FreeCAD FEM:** run `freecad/GripperV5d6_FEM.FCMacro` in FreeCAD 1.0 or newer to rebuild the jaw (with its pad), link and gear-arm analyses in FreeCAD with the TPU 85A loads; see [`freecad/README.md`](freecad/README.md). It needs only the STEP files in `../../CAD/Step Files`.

## 9. Files in this folder

| Path | What it is |
|---|---|
| `README.md` | this report |
| `pictures/01_fea3d_container_cases.png` | the gripper holding a can and two bottles from the side, stress colours, TPU 85A pads |
| `pictures/02_jaw_pad_bonded.png` | the right jaw with its bonded TPU 85A pad: stress in both materials |
| `pictures/03_pad_squeeze_profiles.png` | TPU pad squeeze and contact pressure along the pad, four grades in 2D and TPU 85A in 3D |
| `pictures/04_pad_squeeze_sections.png` | TPU pad section squeezed against each container, 95A and 60A (2D) |
| `pictures/05_pad_jaw_beam_interlock.png` | how the slicer interlocks the TPU pad with the PETG jaw, layer by layer |
| `pictures/06_bond_stresses.png` | the stresses the TPU 85A pad passes to the jaw across their bond |
| `data/fea3d_load_cases.csv` | the three side-grip load cases with TPU 85A pads: contact point, jaw angle, grip force, friction needed, joint forces, and the first run's values |
| `data/fea3d_results_by_case.csv` | peak stresses, safety factor and displacement of every analysed part, per case |
| `data/jaw_pad_bonded.csv` | the jaw with its bonded TPU 85A pad: jaw and pad stresses, squeeze, bond stresses, per case and pass |
| `data/jaw_joint_forces.csv` | the jaw's joint forces and moments, bonded pad against the earlier model, and the four-bar statics |
| `data/fea3d_pad_squeeze.csv` | pad squeeze, contact length, pressure and strain per case and grade: 2D section model (plane strain and plane stress) and the bonded 3D model where it was run |
| `data/fea3d_vs_2d.csv` | 3D against 2D peak stresses for the can (first 3D run) |
| `scripts/` | the 3D FEA scripts, the gmsh script of the jaw-and-pad mesh and the scripts that build the FreeCAD folder (need our CAD part cache to run; see section 8 and `scripts/README.md`) |
| `freecad/README.md` | how to run the FreeCAD FEM set-up, and FreeCAD's results against this report |
| `freecad/GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and solves the jaw with its pad, both links and the four gear arms for the three side grips, TPU 85A loads |
| `freecad/LOAD_SHEET.md` | every load, support and face of every analysed part and grip, for FreeCAD |
| `freecad/load_sheet.csv`, `freecad/load_sheet.json` | the same loads as a table and as data |
| `freecad/freecad_check.csv` | FreeCAD against this report, per part and grip |

The ParaView package, `Gripper_3D_FEA_ParaView/TPU 85A`, is a separate folder: the whole gripper as meshes for each case, the result fields on the fifteen analysed PETG parts, the two TPU 85A pads and their bonds, stress- and squeeze-coloured GLB files, the four-grade pad comparison, the placed containers and three ParaView scripts. Its README explains how to open them.

## 10. Sources

**TPU pads:**

- Ultimaker TPU 95A technical data sheet: tensile modulus 26 MPa, yield stress 8.6 MPa, stress at break 39 MPa (ASTM D638): <https://www.utwente.nl/en/rpl/Data%20sheets/Ultimaker%203/TPU%2095A.pdf>
- Polymaker PolyFlex TPU95, Young's modulus 33.6 MPa: <https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/tpu/polyflex-tm-tpu95>
- MatterHackers PRO Series TPU (95A), tensile modulus 22.75 MPa: <https://matterhackers.com/r/XNT7Rt>
- 3DXFLEX TPU 85A data sheet, tensile modulus 12 MPa (ASTM D638): <https://cdn.shopify.com/s/files/1/0625/4185/6821/files/3DXFLEX_TPU_85A_TDS_v1.0.pdf>
- AzureFilm Flexible 85A data sheet, tensile modulus 12 MPa, tensile stress at yield 4 MPa at 65 % elongation (ASTM D638): <https://azurefilm.com/wp-content/uploads/2023/10/Flexible_85A_TDS-2.pdf>
- BASF Ultrafuse TPU 85A, tensile modulus 20 MPa flat and 27 MPa upright (ISO 527): <https://materialdatacenter.com/ms/en/Ultrafuse/BASF+SE/Ultrafuse+TPU+85A/d0925b1f/7654>
- Gent's relation between Shore A hardness and Young's modulus (used for 60A and 80A): <https://en.wikipedia.org/wiki/Shore_durometer>

**Beam interlocking:**

- Bambu Lab wiki, Bambu Studio beam interlocking: <https://wiki.bambulab.com/en/software/bambu-studio/beam-interlocking>
- Bambu Lab wiki, soft and hard filament multi-material printing guide (H2D): <https://wiki.bambulab.com/en/h2/manual/soft-and-hard-filament-multi-material-printing-guide>
- CuraEngine source, the interlocking generator that the slicers' beam interlocking follows: <https://github.com/Ultimaker/CuraEngine/tree/main/src/interlocking>

**Methods.** Standard elasticity and machine-design results, as in Shigley's *Mechanical Engineering Design* and *Peterson's Stress Concentration Factors*: the stress concentration at a hole (Heywood), the Lewis tooth-bending formula.

## 11. Glossary

- **FEA**: finite-element analysis, which splits a part into small elements and solves for stress and deformation.
- **Quadratic tetrahedron**: a four-cornered element with nodes at its corners and edge midpoints, so stress can vary linearly inside it.
- **Von Mises stress**: a single number combining all the stress components, used for ductile failure.
- **Maximum principal stress**: the largest tensile stress at a point, used for brittle failure.
- **Plane strain / plane stress**: the two 2D limits for a prism. Plane strain stops the material stretching along the prism (the stiff limit for the 9 mm pad); plane stress lets it stretch freely (the soft limit).
- **Squeeze**: how far the pad's contact face moves toward the jaw under the container's pressure, relative to the jaw.
- **Bond stress**: the stress the pad passes to the jaw across their interface: normal (pulling the pad off the jaw when positive) and shear (sliding it along the jaw).
- **Beam interlocking**: a slicer feature that weaves two materials into each other with alternating beams where they meet, so that they lock mechanically.
- **Shore A**: the indentation hardness scale for rubbers and soft plastics; TPU filaments run from about 60A (soft) to 98A.
- **3-2-1 support**: three point supports that stop a part's rigid-body motion and carry nothing when the loads on it balance.
