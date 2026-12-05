# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6)

This folder is the 3D finite-element study of the gripper in `Assembly_GripperV5d6_N20_3DPrinted.step` (in [`../../CAD/Step Files/Assemblies`](../../CAD/Step%20Files/Assemblies)). It follows on from an earlier 2D study of the kinematics, the drive train and the carrying capacity, and answers what a 2D model cannot:

1. What happens when the gripper holds a real container from the side, with the weight acting across the plates?
2. How far do the TPU pads squeeze, and where do they touch the container?
3. The pads are printed onto the jaws with beam interlocking. How does the load pass from pad to jaw, and how hard is that bond worked?
4. Which part is the most stressed in 3D?

> **Status:** an engineering estimate from 3D finite-element analysis (FEA) of three containers held from the side. Nothing has been load-tested yet. **No safety factor is applied anywhere.**

> **What changed in this version.** The TPU pads are printed onto the jaws with beam interlocking (Bambu Studio), so each pad is part of its jaw. The jaw and its pad are now one 3D model with two materials, bonded over their whole contact (section 3.2). The container presses on the pad, and its force reaches the jaw only through the pad. Before, the pad force went straight onto the jaw's pad seat, and the pad was solved on its own against a rigid jaw. In plane, the joint forces at the jaw's pins changed by less than 1.6 %. Their tilting moments changed more, which would lower the links' stress by 3 to 5 %, so the links, gear arms, worm wheels, worm and frame plates keep their earlier results, on the safe side. The FreeCAD macro and load sheet in [`freecad/`](freecad/README.md) carry the new jaw loads, and FreeCAD's results for the bonded jaw are compared with this report in section 5. The same study with TPU 85A and TPU 60A pads is in [`../TPU 85A`](../TPU%2085A/README.md) and [`../TPU 60A`](../TPU%2060A/README.md), with every part solved again for that grade's grip.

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

The gripper holds three containers from the side, front plate up, so the weight acts along −z. The 60 RPM N20 is current-limited to 2.2 kg·cm and the pads are TPU 95A.

| | Can 355 mL | Olive-oil bottle 1 L | Chartreuse 70 cl |
|---|---:|---:|---:|
| grip per jaw (N) | 13.1 | 24.4 | 15.6 |
| friction coefficient needed (TPU gives about 0.5) | 0.29 | **0.52** | **0.53** |
| links, the most stressed finger part: max principal (MPa) | 8.8 | 23.8 | **28.1** |
| jaw (PETG): peak von Mises / away from the pin seats and the bond's edges (MPa) | 2.6 / 2.0 | **9.4** / 3.0 | 5.0 / 3.8 |
| pad (TPU 95A): squeeze at mid-height, 3D / 2D plane strain (mm) | 0.42 / 0.39 | 0.66 / 0.53 | 0.45 / 0.41 |
| pad: largest compressive strain (%) | 8.9 | 13.4 | 10.3 |
| bond between pad and jaw: largest tension / shear (MPa) | 0.21 / 0.37 | 0.51 / 1.37 | 0.47 / 0.54 |

The main findings:

- **The links are still the finger parts to watch.** Held from the side, the weight bends the 5 mm links across the plates: 28.1 MPa max principal with the Chartreuse, a safety factor of about 1.6 against 45 MPa (section 4.1). The bonded pad leaves the jaw's in-plane joint forces within 1.6 % of the earlier model and would lower the links' stress by 3 to 5 %, so the earlier link, gear-arm, wheel, worm and plate results are kept, on the safe side.
- **The jaw carries the bonded pad easily.** Away from the pad, its stresses stay within about 10 % of the earlier model. The one new hot spot is the sharp inner corner where the pad's palm end meets the jaw's finger: the oil bottle's corner presses there and puts 9.4 MPa von Mises on the very edge, 3.0 MPa a millimetre away, still a safety factor of about 5 against 45 MPa. A 1 mm round in that corner would remove it (section 4.2). FreeCAD, run independently on the same jaw and pad, finds the same hot spot and agrees within 1 % a millimetre from it (section 5).
- **The pads squeeze 0.42 to 0.66 mm (TPU 95A).** That is 8 to 24 % more than the 2D plane-strain section model gave, inside its plane-strain to plane-stress band (section 4.3).
- **The weight makes the pads roll.** The friction that carries the weight bends each pad's working part downward, so the contact pressure grows toward the top edge of the pad: by 28 % (can), 87 % (Chartreuse) and 100 % (oil bottle, which then barely touches the pad's bottom edge).
- **The beam-interlocked bond is lightly loaded.** It is mostly pressed together. Its largest tension is 0.2 to 0.5 MPa and its largest shear 0.4 to 1.4 MPa, against 8.6 MPa at which TPU 95A yields. These peaks sit at the bond's edges on the pad's top and bottom faces, where the slicer leaves two layers without beams (section 4.4).
- **The worm's neck corner is the most stressed point in every case** (99 MPa at a sharp step, a stress singularity), and **the two bottles need a pad friction coefficient just above 0.5**: grippier pads or a little more motor torque.

## 2. Load cases

The 2D model cannot see loads that act across the plates. The 3D analysis adds them, using three real containers held from the side as loads:

| Container | Model | Mass | Held at |
|---|---|---|---|
| US 12 oz can, 355 mL | 211 body, 202 end, double seam, stay-on tab | 0.394 kg | body, Ø66.1, 61 mm up |
| 1 L Marasca olive-oil bottle | square 74.5 mm glass (corners R 13), ROPP 31.5 aluminium cap | 1.495 kg | flats, 74.5, at its centre of gravity |
| Chartreuse 70 cl | Ø82 glass, bar-top cork stopper, capsule | 1.350 kg | body, Ø82, at its centre of gravity |

The three container models are STEP assemblies (`Container_*.step`), each with a step-by-step sheet. The ParaView package `Gripper_3D_FEA_ParaView/TPU 95A/containers/` has them placed between the jaws for every case.

**Side grip.** The gripper is horizontal with its front plate up, and the jaws close on the container. The weight acts along −z, across the plates. Each pad carries half of it by friction, and that friction bends the jaws, links and arms out of their plane.

**Where the pads touch.** The four-bar is not a parallelogram, so the pads lean as the jaws open: by 14 to 19° at these openings (2D report, section 4.1). Two things follow.

- A round container touches a leaning pad where the pad face is tangent to it, and the contact force points at the container's axis. The two pads' forces then push the container toward the jaw tips, as for the round objects of the 2D report. The container stays put only if pad friction also holds that, so the total force on each pad is horizontal (along x).
- A flat face cannot touch a leaning pad at its centre. The square bottle touches each pad first with its rounded vertical edge (R 13 mm), near the pad's palm end, and the jaws stop further open than the flat-to-flat width suggests.

The round containers are placed so that they first touch each pad at its centre, the design contact point. The square bottle is centred on the pads.

**Grip force.** The 60 RPM N20 is current-limited to 2.2 kg·cm, just under the PETG worm D-bore limit of 2.26 kg·cm (2D report, section 5.4). The dry worm drive (η = 0.336) turns that into 943 N·mm on each gear. The four-bar statics (2D report, section 4.1), applied at the actual contact point, turn the gear torque into the horizontal grip force on each pad.

From [`data/fea3d_load_cases.csv`](data/fea3d_load_cases.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| opening (mm) | 66.1 | 74.5 | 82.0 |
| where the container touches the pad | pad centre | 1.5 mm from the palm end | pad centre |
| gear angle at first touch / with TPU 95A pads (°) | 54.40 / 54.11 | 68.49 / 67.85 | 60.73 / 60.38 |
| pad lean (°) | 13.6 | 19.1 | 16.4 |
| grip per jaw (N) | 13.1 | 24.4 | 15.6 |
| link force (N) | 44.9 | 50.6 | 50.3 |
| friction needed per pad: against squeeze-out / weight (N) | 3.1 / 1.9 | 9.3 / 7.3 | 4.4 / 6.6 |
| friction coefficient needed | 0.29 | **0.52** | **0.53** |
| holds with TPU pads (μ ≈ 0.5)? | yes | **just no** | **just no** |
| first run: gear angle (°) / grip (N) / friction coefficient / link force (N) | 55.2 / 12.7 / 0.15 / 39.5 | 58.8 / 13.7 / 0.54 / 40.7 | 62.4 / 14.7 / 0.45 / 42.0 |

> The first 3D run put the grip force along the pad normal at the pad centre for every container, without the friction that keeps the container from being squeezed out. With the pads' squeeze and the container's balance included, the link force rises by 14 % (can), 20 % (Chartreuse) and 24 % (oil bottle). The oil bottle's jaws stop at a gear angle of 67.9° instead of 58.8°.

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

The parts after the jaw were solved with the joint forces of the earlier jaw model, in which the pad force went straight onto the pad seat. The bonded model gives the same in-plane joint forces to within 1.6 %; its tilting moments differ more (table in section 4.2). Solving the links again with the bonded model's joint forces lowers their peak stress by 3 to 5 %, so the earlier results of the links and the parts after them are kept: they are slightly on the safe side.

### 3.2 The jaw and its bonded pad

**Beam interlocking.** TPU does not stick to PETG well enough on its own, so the slicer weaves the two materials into each other where they meet (figure 5, section 4.4). Within a band about 0.8 to 2.5 mm deep on each side of the CAD interface, 0.8 mm wide beams of each material alternate in a 1.6 mm grid. Two layers run one way, the next two turn by 90°, and the pattern repeats, so the materials lock in three directions. The top two and bottom two layers of the pad have no beams. Once printed, the pad is part of the jaw.

**Model.** The jaw and its pad are meshed together as one part with two materials (gmsh, OpenCASCADE fragments of `Jaw.step` and `TPU_Pad_Dome_R.step`), so the mesh is continuous across the interface and the two materials share their nodes there. That is a perfect bond over the whole contact between pad and jaw, 953 mm². The pad wraps a finger of the jaw like a glove: its working part, with the 11 cells, is bonded along the finger's front wall, a thin back wall along the other side, and the two meet round the finger's end (figure 2). The pad's top and bottom faces are free. The interlocked band, where the materials mix in 0.8 mm beams, is not modelled: it is a detail smaller than the pad's 1.6 mm walls, and it is stiffer than the TPU alone.

| | |
|---|---|
| mesh | gmsh, 127 729 tetrahedra: 35 989 in the jaw, 91 740 in the pad. 0.4 mm in the pad's skin and 0.55 mm in its ribs where the containers touch, 0.9 mm in the rest of the pad, 0.8 mm at the pin pockets, up to 2.5 mm in the jaw (`scripts/jawpad4.geo`) |
| elements | quadratic tetrahedra, 611 646 unknowns |
| PETG (jaw) | E = 2000 MPa, ν = 0.38 |
| TPU (pad) | E from the grade table of section 3.3, ν = 0.47 |

**Loads.** The container's contact with the pad comes from the pad contact model of section 3.3: the pressure along the pad face, the in-plane friction that keeps the container from being squeezed out, and the vertical friction that carries the weight, both in proportion to the pressure. These act on the pad's outer face, the same through its 9 mm height. Integrated over the 3D mesh, they match the contact model's total force to within 0.13 %; a small uniform-plus-linear correction then makes the force and moment exact. The joint loads and the two passes are those of section 3.1.

**Pressure over the pad's height.** The contact model gives the pressure along the pad, the same at every height. In 3D, the friction that carries the weight bends the pad's working part (the cells between its face and the jaw) downward, and the face tilts: with an even pressure, the bottom edge of the contact squeezes in 0.13 mm (can), 1.07 mm (oil bottle) and 0.43 mm (Chartreuse) more than the top edge. A rigid, upright container cannot follow that tilt, so the pressure grows toward the top edge until the face stays straight. A second solve, with a pressure that grows linearly from the bottom edge to the top edge and has no net force, gives that gradient by superposition. The stress pass of TPU 95A uses the pressure p(y)·(1 + a·(z − 23)/4.5) with a = 0.28 (can), 1.00 (oil bottle) and 0.87 (Chartreuse): at the top edge the pressure is 28, 100 and 87 % above its mean, at the bottom edge as much below. The contact force's line of action moves up by 0.4, 1.5 and 1.3 mm, which changes the jaw's tilting moments at its pins (section 4.2).

**What comes out:**

- stresses in the jaw (PETG) and in the pad (TPU), each averaged over its own elements at the nodes, so the two materials are not mixed at the interface;
- the pad's **squeeze**: its displacement toward the jaw relative to the bonded interface, after the interface's best-fit rigid motion is taken out;
- the **bond stresses**: the normal (tension positive) and shear stress the pad passes to the jaw across the interface, from the stresses in the TPU next to it;
- how far the interface departs from a rigid motion, which checks the rigid-jaw assumption of the contact model.

TPU 95A is solved with both passes and with the pressure gradient. The same steps were run for TPU 85A and TPU 60A, each in its own folder next to this one ([`../TPU 85A`](../TPU%2085A/README.md), [`../TPU 60A`](../TPU%2060A/README.md)); the 2D section model gives the four grades side by side (section 4.3).

### 3.3 TPU pad contact (2D section model)

The pad is a prism: its section is the same through its 9 mm height. A container standing upright touches it along lines parallel to z. So the contact is found on the pad's 2D section, which is exact for a long prism:

- in plane: quadratic triangles (45 000 of them), plane strain. Plane stress, the soft limit for a 9 mm thick pad, is solved too;
- out of plane: anti-plane shear for the friction that carries the weight;
- the pad is held where it is bonded to the jaw, and the jaw and the container are rigid in this step. The 3D model checks the rigid jaw: where the jaw holds the pad, it departs from a rigid motion by at most 0.04 mm, under 10 % of the pad's squeeze.

The jaw closes past first touch until the horizontal pad force equals the grip force at the contact point. The contact is solved exactly: an active set of contact nodes, with the jaw angle as an extra unknown. The friction the container needs is spread over the contact in proportion to the pressure. Four TPU grades are compared:

| Grade | E (MPa) | Source |
|---|---:|---|
| 95A | 26.0 | Ultimaker TPU 95A data sheet, ASTM D638. Other brands list 9 to 67 MPa. |
| 85A | 12.0 | 3DXFLEX TPU 85A and AzureFilm Flexible 85A data sheets, ASTM D638. BASF Ultrafuse 85A lists 20 to 27 MPa (ISO 527). |
| 80A | 9.35 | Gent's relation from the Shore A hardness. No filament data sheet found gives a modulus for 80A. |
| 60A | 3.61 | Gent's relation from the Shore A hardness. |

Poisson's ratio is taken as 0.47 for all four grades. In this folder the pads are TPU 95A: the structural parts and the ParaView scenes use its contact.

### 3.4 Simplifications

- The left jaw, left pad and left links carry the mirror image of the right-side result. The left gear arms and left worm wheel have their own meshes and solves.
- The 1 mm raised ribs on the plates' outer faces are left out of the mesh. This makes the plates slightly weaker, so their stresses err on the high side.
- The analysis is static at 1 g, with no shocks and no gripper self-weight.
- The pads are linear elastic. That is fair for TPU 95A (strains near 10 %) and only a guide for the softer grades (section 4.3).
- The contact is found with a rigid jaw (section 3.3), and its tractions are then put on the bonded 3D model. This one-way coupling holds because the jaw stays close to rigid where it holds the pad.

## 4. Results

### 4.1 The gripper holding the three containers

![Gripper holding the three containers from the side, 3D FEA](pictures/01_fea3d_container_cases.png)

**Figure 1.** The gripper holding each container from the side, with TPU 95A pads.

- Colour is von Mises stress in the PETG parts, on one 0–30 MPa scale for all three panels.
- The PETG shapes are drawn 5 times larger than the computed deformation. The pads, in their CAD colour, move with their jaws (their squeeze is in section 4.3). The containers are drawn faint.
- The front frame plate and its hardware are hidden so the links, arms and wheels can be seen.
- The worm's neck corner, at 99 MPa in every case, is out of sight in this view.
- Each title gives the highest stress in the jaws, links and gear arms, and the pad friction coefficient that the case needs.

**Peak stresses.** Each cell gives von Mises / max principal stress in MPa, the highest over every part of the group, from [`data/fea3d_results_by_case.csv`](data/fea3d_results_by_case.csv).

| Part group | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaws (with their bonded pads) | 2.6 / 2.2 | **9.4** / 6.4 | 5.0 / 4.7 |
| links | 5.5 / 8.8 | 14.8 / 23.8 | **17.4 / 28.1** |
| gear arms | 3.5 / 3.6 | 5.9 / 7.5 | 7.2 / 9.7 |
| worm wheels | 14.9 / 12.9 | 14.1 / 11.2 | 14.8 / 10.5 |
| worm (neck corner) | 99.2 / 103.8 | 98.8 / 103.6 | 99.3 / 103.6 |
| frame plates (at their screws) | 14.9 / 17.5 | 24.5 / 31.7 | 26.8 / 33.9 |
| TPU 95A pads (von Mises only) | 2.3 | 3.5 | 2.7 |

The jaw's 9.4 MPa with the oil bottle is a sharp-corner peak at the pad's palm end; a millimetre away it is 3.0 MPa (section 4.2).

What the 3D analysis shows:

1. **The side grip loads the fingers across the plates.**
   - The weight hangs on the pad friction along −z, and the jaw's pins carry it to the links and gear arms as an out-of-plane couple.
   - The 5 mm links take it in out-of-plane bending: 28.1 MPa max principal with the Chartreuse, a safety factor of about 1.6 against 45 MPa, and 0.8 mm of deflection at joint C.
   - The link stress comes mostly from that bending, not from the link force. The oil bottle presses near the palm end of the pad, close to the joints, so its links see 23.8 MPa (30.5 MPa in the first run) although its link force rose by 24 %.
   - So **on a robot arm that holds bottles from the side, the links are the finger parts to watch**, not the jaws. Thicker links, or links set further apart along the pins, would help.
   - This result assumes pivot B holds the links square to their rod. A looser pivot moves load to the gear arms through joint A.
2. **The worm's neck corner is the most stressed point in every case.** It sits at y = 9 mm, the sharp step from the Ø4.6 root to the Ø8 hub.
   - In this model the motor shaft carries both the 220 N·mm torque and the 145 N thrust, so both pass through the thin neck.
   - The corner has no fillet, so its 99 MPa peak is a stress singularity and overstates the real stress. It still points at the same weak spot as the torsion check of the 2D report (section 5.3), with the thrust added on top.
   - Give the step a fillet, and give the thrust a shoulder (2D report, recommendation 1) so that the neck is not also in tension.
3. **Grip.**
   - The pads lean 14 to 19°, so their push squeezes round containers toward the jaw tips. The friction must hold that as well as the weight.
   - With the 60 RPM motor limited to 2.2 kg·cm, TPU pads hold the can (0.29 needed). The Chartreuse (0.53) and the olive-oil bottle (0.52) are just above μ = 0.5, so they would slip unless the pads are a little grippier or the motor pushes harder.
   - The oil bottle's grip force is the highest (24.4 N) because its corner touches near the palm end of the pad, where the linkage gives more grip per unit of motor torque.
4. **Frame plates** peak at the M3 screws that hold them to the motor cover: up to 34 MPa max principal in the bottle cases, below 9 MPa more than 5 mm from those screws. Each plate is analysed alone, without the other plate, the motor cover and the spacers, so its 1.1 mm deflection is an upper bound.
5. **The jaws, gear arms and worm wheels** stay below 15 MPa in every case. The worm-wheel peaks are at the tooth roots next to the mesh. The Lewis formula gives a higher value, 12.4 MPa per kg·cm (2D report, section 8.2, F2) or about 27 MPa at 2.2 kg·cm, because it puts the whole tooth load at one tooth tip.

### 4.2 The jaw and its bonded pad

![The right jaw with its bonded TPU pad, cut at the bottom face and at mid-height](pictures/02_jaw_pad_bonded.png)

**Figure 2.** The right jaw with its bonded TPU 95A pad, cut through at the pad's bottom face (left) and at mid-height (right), for each container.

- Colour: von Mises stress on one 0–4 MPa scale, in the jaw (PETG) and in the pad (TPU), each averaged over its own elements so that the two materials are not mixed at the bond.
- The pad face is at x = 0, at the bottom of each panel, and the container presses on it from below. The horizontal axis runs from the palm end of the pad (0) to its tip.
- The pad wraps a finger of the jaw: the cells lie between the pad face and the finger's front wall, and a thin back wall runs along the finger's other side.
- Grey dots: the container's outline at the jaws' final angle. The panels show only the part of the jaw that holds the pad.

**How the load gets into the jaw.** The container presses on the pad's 1.6 mm skin. The ribs right behind the contact carry the pressure to the finger's front wall, and the bond passes it into the jaw over the next 10 to 15 mm of the finger (figure 6). From there the jaw carries it to its pins as before, with the stress band along its inner edge toward joint C at 2 to 4 MPa.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv), TPU 95A, stress pass with the pressure gradient over the height:

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaw: peak von Mises / max principal (MPa) | 2.62 / 2.23 | **9.40** / 6.41 | 4.98 / 4.67 |
| where | bond edge behind the contact, bottom face | inner corner at the pad's palm end, bottom face | edge of the bearing seat at C |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the bond's edges: von Mises / max principal (MPa) | 2.00 / 1.79 | 2.98 / 2.50 | 3.83 / 3.33 |
| jaw: largest displacement relative to the pin pockets (mm) | 0.352 | 0.281 | 0.649 |
| earlier model (pad force on the seat): von Mises / max principal (MPa), displacement (mm) | 2.51 / 2.28, 0.375 | 3.86 / 3.52, 0.231 | 5.11 / 4.83, 0.677 |
| pad: peak von Mises (MPa) / largest compressive strain (%) | 2.32 / 8.9 | 3.47 / 13.4 | 2.69 / 10.3 |
| same with an even pressure over the height: jaw peak von Mises (MPa) / pad strain (%) | 2.77 / 9.0 | 11.22 / 16.7 | 5.09 / 12.4 |

What changes with the pad bonded on:

1. **Away from the pad the jaw is loaded as before.** For the can and the Chartreuse, the jaw's peak stresses and its deflection stay within about 6 % of the earlier model; those peaks sit at the bearing seat of C or on the bond's edge behind the contact.
2. **The oil bottle loads the corner at the pad's palm end.** The bottle's rounded corner presses the pad 1.5 mm from its palm end. There, the pad's end wall runs straight into the sharp inner corner where the jaw's finger leaves the jaw, and the bonded pad pushes and pulls on that corner as the bottle's weight drags the pad's end down. On the edge of the corner, at the pad's bottom face, the jaw reaches 9.4 MPa von Mises; 1 mm away it is 3.0 MPa.
   - A sharp inner corner between two materials is a stress singularity: its peak grows as the mesh gets finer, so judge it by the value a millimetre away.
   - Even the peak is a safety factor of about 4.8 against 45 MPa.
   - A 1 mm round in that corner, in both the jaw and the pad, would remove the peak.
3. **The jaw deflects as before.** Relative to its pin pockets it moves 0.35, 0.28 and 0.65 mm, against 0.38, 0.23 and 0.68 mm in the earlier model. The oil bottle's 0.05 mm more comes from its load now entering the jaw at the finger's root through the pad.
4. **The pad.** TPU 95A reaches 9 to 13 % compressive strain, close to the 2D section model for the round containers (9.1 and 9.6 %) and higher for the oil bottle (9.8 % in 2D), at the bottom of the pad's end wall.

**Joint forces.** From [`data/jaw_joint_forces.csv`](data/jaw_joint_forces.csv), first pass (pins held), in the jaw's own frame:

| | model | in-plane force at A / C (N) | out-of-plane force at A / C (N) | tilting moment at A / C (N·mm) |
|---|---|---:|---:|---:|
| Can | earlier | 38.17 / 44.53 | −3.92 / 5.85 | 55.6 / 31.9 |
| | bonded, even pressure | 38.14 / 44.50 | −3.84 / 5.77 | 53.8 / 33.1 |
| | **bonded, pressure gradient** | 38.15 / 44.51 | −3.68 / 5.61 | 51.2 / 37.4 |
| Oil bottle | earlier | 33.23 / 49.82 | −10.49 / 17.82 | 142.7 / 69.7 |
| | bonded, even pressure | 33.70 / 50.34 | −10.22 / 17.55 | 137.6 / 50.9 |
| | **bonded, pressure gradient** | 33.70 / 50.34 | −9.42 / 16.75 | 125.6 / 20.9 |
| Chartreuse | earlier | 40.25 / 49.73 | −14.13 / 20.75 | 195.3 / 92.8 |
| | bonded, even pressure | 40.24 / 49.72 | −13.95 / 20.57 | 190.4 / 96.4 |
| | **bonded, pressure gradient** | 40.25 / 49.73 | −13.42 / 20.04 | 182.2 / 113.6 |

- In plane, the bonded jaw's joint forces are within 1.6 % of the earlier model and within 1.3 % of the four-bar statics.
- The out-of-plane forces drop by 3 to 10 % and the tilting moment at A by 7 to 12 %. The pressure gradient lifts the contact force's line of action, which partly offsets the moment of the friction that carries the weight.
- The tilting moment at C changes most, but it is the smaller one: it becomes opposite axial forces in the front and back links.
- **Effect on the links.** Solving the links again with these joint forces gives a front-link max principal stress of 8.50 MPa (can), 22.65 MPa (oil bottle) and 27.29 MPa (Chartreuse), against 8.79, 23.82 and 28.12 MPa in the earlier results: 3 to 5 % lower. The tables in this report keep the earlier, slightly higher values for the links and the parts after them.

### 4.3 TPU pad squeeze

![Pad squeeze and contact pressure along the pad](pictures/03_pad_squeeze_profiles.png)

**Figure 3.** How far each container squeezes the pad (top row) and the pressure it puts on the pad face (bottom row), along the pad, for the four TPU grades.

- Solid lines: the 2D section model, plane strain. The shaded band runs to the plane-stress model, the soft limit for the 9 mm thick pad.
- Black dashed line: the bonded 3D model of the jaw and pad with TPU 95A, at the pad's mid-height (z = 23 mm).
- The dotted line is the pad centre, where the round containers first touch. The square bottle touches near the palm end of the pad (0 mm).
- Pressure is per unit area of pad face; the pad is 9 mm tall.

![Pad sections squeezed against the containers](pictures/04_pad_squeeze_sections.png)

**Figure 4.** The pad section squeezed against each container (2D section model), at true scale, for the stiffest grade (95A, left) and the softest (60A, right).

- Black: the squeezed pad outline. Grey dashes: the pad before it is squeezed. Blue: the container at the jaws' final angle, in the jaw's own frame.
- Colour: the largest compressive strain, on a separate scale for each grade.

**Results.** From [`data/fea3d_pad_squeeze.csv`](data/fea3d_pad_squeeze.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| squeeze, 2D plane strain, 95A / 85A / 80A / 60A (mm) | 0.39 / 0.70 / 0.85 / 1.80 | 0.53 / 1.00 / 1.22 / 2.43 | 0.41 / 0.73 / 0.88 / 1.84 |
| squeeze, 2D plane stress, 95A (mm) | 0.47 | 0.66 | 0.50 |
| **squeeze, 3D bonded, mid-height, 95A (mm)** | **0.42** | **0.66** | **0.45** |
| contact length along the pad, 95A / 60A (mm) | 4.9 / 13.5 | 3.2 / 9.9 | 6.3 / 15.8 |
| peak contact pressure, 95A / 60A (MPa) | 0.57 / 0.27 | 1.38 / 0.79 | 0.54 / 0.27 |
| largest compressive strain, 2D, 95A / 85A / 80A / 60A (%) | 9 / 16 / 19 / 39 | 10 / 20 / 25 / 53 | 10 / 17 / 20 / 42 |
| largest compressive strain, 3D bonded, 95A (%) | 9 | 13 | 10 |
| pressure over the height, 95A: top edge / bottom edge, against the mean | +28 % / −28 % | +100 % / −100 % | +87 % / −87 % |
| jaws close past first touch, 95A / 60A (°) | 0.29 / 1.33 | 0.64 / 2.85 | 0.35 / 1.55 |
| friction coefficient needed, 95A / 60A | 0.29 / 0.24 | 0.52 / 0.40 | 0.53 / 0.51 |

What the pad models show:

1. **Squeeze.** In the 2D section model TPU 95A squeezes 0.39 to 0.53 mm. The softer grades squeeze roughly in inverse proportion to their modulus: 0.70 to 1.00 mm for 85A, 0.85 to 1.22 mm for 80A and 1.80 to 2.43 mm for 60A. Plane stress, the soft limit, gives 20 to 25 % more.
2. **3D, bonded to the jaw.** The 3D model of the jaw and its pad squeezes 0.42, 0.66 and 0.45 mm at mid-height with 95A: 8, 24 and 11 % more than plane strain. For the round containers that is a third to a half of the way to plane stress. The oil bottle presses near the pad's free palm end, where the TPU can bulge out of plane, and lands at the plane-stress value. With TPU 85A pads the same 3D model squeezes 0.76, 1.27 and 0.81 mm, and with TPU 60A 1.93, 3.50 and 2.01 mm (their own folders, next to this one). The jaw's own flexing under the pad adds less than 0.04 mm.
3. **The pads roll under the weight.** The friction that carries the weight bends the pad's working part downward. With an even pressure over the height, the bottom edge of the contact squeezes 0.13, 1.07 and 0.43 mm more than the top edge. The container is rigid and upright, so in reality the pressure grows toward the top edge until the face stays straight: by 28 % for the can, 87 % for the Chartreuse and 100 % for the oil bottle, whose pressure falls to nothing at the pad's bottom edge. With that gradient the squeeze is the same over the contact's height.
4. **The pad's ribs carry the load.** The pressure is not one smooth bump. It peaks where a rib stands under the 1.6 mm skin and drops over the open cells between the ribs (figure 3, bottom row). With 60A the contact is two and a half to three times longer than with 95A, and the peak pressure about half.
5. **The square bottle loads the end of the pad.** Its rounded corner presses 1.5 mm from the palm end with 1.4 MPa (95A), two and a half times the peak on the round containers. With 60A the contact runs over the pad's end corner.
6. **Strain.** 95A stays near 10 % (13 % at the oil bottle's corner in 3D), where a linear model is fair. In the 2D model 85A reaches 16 to 20 %, 80A 19 to 25 % and 60A 39 to 53 %. At those strains real TPU is no longer linear and the thin ribs bend far, so the soft-grade numbers are a guide only; a large-deformation model with a measured TPU curve would be needed to firm them up.
7. **Grip.** Softer pads let the jaws close further past first touch (up to 2.9° with 60A, against 0.3 to 0.6° with 95A), so the pads lean less and less friction is needed against the squeeze-out. The oil bottle needs a friction coefficient of 0.40 with 60A and 0.52 with 95A. The Chartreuse needs 0.51 to 0.53 with every grade. Softer TPU may also be grippier, which this analysis does not include. A payload test (section 7.2) measures the real value.
8. **Which grade.** 95A keeps the strain near 10 % and the jaw travel small, but the square bottle's corner presses into it at 1.4 MPa. 85A makes the contact 1.5 to 1.8 times longer at 15 to 27 % strain in 3D, and the oil bottle then holds (it needs 0.48). 60A and 80A wrap the containers best but work the thin ribs hard (36 to 78 % strain in 3D for 60A). On these numbers 85A is a fair compromise; a slip test with the real pads should decide between 85A and 95A.

### 4.4 The bond between pad and jaw

![Beam interlocking between the TPU pad and the PETG jaw](pictures/05_pad_jaw_beam_interlock.png)

**Figure 5.** How the slicer interlocks the pad with the jaw: one horizontal slice through the pad and the jaw, layer by layer (Bambu Studio's beam interlocking, rebuilt from the same rules). Green: TPU. Black: PETG.

- a and b: a slice through the middle of the pad in each of the two layer patterns. In a, beams run along the bonded wall; in b, they cross it as teeth.
- c and d: the layers through the pad's height along two cuts across the wall. Two layers of one pattern alternate with two of the other, and the top two and bottom two layers have no beams.
- e: close-up of b. TPU teeth run up to 2.5 mm into the PETG, and PETG teeth cross the TPU wall.

![Bond stresses along the pad](pictures/06_bond_stresses.png)

**Figure 6.** The stresses the pad passes to the jaw across their bond, along the pad, TPU 95A (stress pass with the pressure gradient over the height).

- Top row: normal stress, tension (pulling the pad off the jaw) in red, compression in blue. Bottom row: shear along the bond.
- Each line is the largest value over the pad's 9 mm height at that position. Solid: the finger's front wall, where the pad's working part is bonded. Dashed: the back wall. Dotted: the rounded end of the finger.
- Grey band: where the container touches the pad. The vertical scales differ between the containers.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| bonded area (mm²) | 953 | 953 | 953 |
| largest tension across the bond (MPa) | 0.21 | 0.51 | 0.47 |
| largest shear along the bond (MPa) | 0.37 | 1.37 | 0.54 |
| largest compression (MPa) | 1.07 | 4.72 | 1.58 |
| 99 % of the bond area stays below: tension / shear (MPa) | 0.08 / 0.14 | 0.13 / 0.29 | 0.12 / 0.18 |
| same with an even pressure over the height: largest tension / shear (MPa) | 0.22 / 0.39 | 1.20 / 1.65 | 0.56 / 0.62 |

What the bond carries:

1. **Where.** The bond works right behind the contact, on the finger's front wall, over 10 to 15 mm. The back wall and the rounded end carry almost nothing.
2. **Mostly compression.** The container pushes the pad onto the finger: up to 1.1 MPa (can), 1.6 MPa (Chartreuse) and 4.7 MPa (oil bottle, where the pad's end wall bears on the corner at the finger's root). Compression needs no bond at all.
3. **Tension and shear are small.** They stay below 0.6 MPa for the round containers. The oil bottle's corner, at the pad's palm end, gives 1.4 MPa shear and 0.5 MPa tension at the corner where the pad's end wall meets the finger.
4. **The peaks sit on the bond's edges**, where it meets the pad's top and bottom faces. Ninety-nine per cent of the bond area stays below 0.13 MPa tension and 0.29 MPa shear.
5. **Margin.** Ultimaker's TPU 95A yields at 8.6 MPa in tension and breaks at 39 MPa. How strong the interlocked bond is depends on the print and has not been tested. It would have to drop to about a sixth of the TPU's yield stress before the oil bottle's corner could tear it, and to about a fifteenth before the round containers could.
6. **The weak spot.** The slicer leaves the top two and bottom two layers of the pad without beams (figure 5), and keeps beams away from the outer faces ("interlocking boundary avoidance"). Those beam-free strips are exactly where the bond's stresses peak, at its edges on the top and bottom faces. There, only the TPU's own adhesion to PETG holds the pad. The likeliest place for a pad to start peeling is its palm end, on the bottom face, under a heavy bottle held from the side. A peel test of a printed pad would show whether the adhesion is enough (section 7.2).

## 5. Checks

- **Solver.** A 3D plate with a hole gives a stress concentration of 3.08, against 3.03 from theory for that plate (Heywood); the 2D solver gave 3.09 (2D report, section 4.4).
- **Statics.** The bonded model's in-plane joint forces at A and C match the four-bar statics within 1.1 % (can), 0.8 % (oil bottle) and 1.3 % (Chartreuse).
- **Loads on the pad.** Mapped from the 2D contact solution onto the facets of the 3D pad face, the container's force and moment came within 0.13 % of their targets before a small correction made them exact. In the stress pass the applied loads balance: the three point supports that stop the jaw floating carry at most 3 × 10⁻⁵ N.
- **Pad contact.** Every 2D pad solve converged with all contact nodes in compression and no node of the pad face inside the container. The horizontal pad force matches the motor's grip force at the converged contact point to 0.02 %.
- **Rigid jaw in the contact model.** The 2D contact model holds the pad on a rigid jaw. In the bonded 3D model the bonded face moves away from a rigid motion by at most 0.025 mm (can), 0.010 mm (oil bottle) and 0.040 mm (Chartreuse), 1.4 to 9 % of the squeeze, so the rigid jaw is a fair simplification.
- **Pressure over the height.** With the pressure even over the pad's height, the face of the pad tilts: its squeeze differs by 0.13 mm (can), 1.07 mm (oil bottle) and 0.43 mm (Chartreuse) between its bottom and top edges. With the gradient of section 3.2, the re-solved stress pass leaves the face straight to within 0.003 mm over its 9 mm height.
- **Mesh.** Two meshes, with 355 000 and 612 000 unknowns (elements at the pad face 0.6 and 0.4 mm): the joint forces changed by less than 1 % and the squeeze grew by 11 to 14 %. A finer mesh did not fit in the 7 GB of memory here. With quadratic elements and face elements 1.5 times smaller, the squeeze is probably still 5 to 10 % below its converged value.
- **Against the 2D model** (first 3D run, from [`data/fea3d_vs_2d.csv`](data/fea3d_vs_2d.csv)). With in-plane loads only (the can held from the top), the 3D peak stresses were 1.10 times the 2D values in the jaw, 1.04 times in the link and 1.35 times in the gear arm. The 2D model is therefore sound for in-plane loading. The side grip is what it misses: in the can's side grip the link reached 4.88 times its 2D stress.

**Against FreeCAD FEM.** The macro in [`freecad/`](freecad/README.md) builds the same jaw with its bonded pad, the links and the gear arms in FreeCAD and solves them with CalculiX: another mesher, another solver and another way of applying the loads. A flat rigid strip pushes the pad, and rigid-body constraints carry the pin forces into the seats. For the jaw, FreeCAD / this report:

| | Can | Oil bottle | Chartreuse |
|---|---|---|---|
| jaw displacement (mm) | 0.322 / 0.352 | 0.217 / 0.281 | 0.528 / 0.649 |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the bond's edges: von Mises (MPa) | 1.79 / 2.00 | 2.97 / 2.98 | 2.94 / 3.83 |
| the same, max principal (MPa) | 1.78 / 1.79 | 1.50 / 2.50 | 2.89 / 3.33 |
| jaw peak von Mises (MPa) | 2.01 / 2.62 | 5.54 / 9.40 | 4.29 / 4.98 |
| where the peak is | edge of the C seat / edge of the bond | both at the inner corner at the pad's palm end | both at the edge of the C seat |
| pad squeeze (mm) | 0.351 / 0.417 | 0.497 / 0.660 | 0.358 / 0.450 |

- **The jaw moves 9 to 23 % less in FreeCAD,** whose rigid-body constraints keep the pin seats perfectly round and the contact strip flat. Its von Mises stress away from the corners is lower by about as much for the can (10 %) and the Chartreuse (23 %).
- **The oil bottle's hot spot is confirmed.** Both models put the oil jaw's peak at the same sharp corner. Its value depends on the mesh there: 5.5 MPa in FreeCAD, with elements of 1.1 mm at the corner, and 9.4 MPa here, with 0.9 mm. A millimetre or more away, the two agree within 1 % (von Mises).
- **Where they differ most** is the oil jaw's largest tension away from the corners, on the jaw's top face 10 mm from pin C: 1.5 MPa in FreeCAD, 2.5 MPa here. That is where the pin moments enter the jaw, so the difference most likely comes from how each model brings them in (rigid seats in FreeCAD, spread over the seat walls here). A real pin, with clearance in a printed hole, lies somewhere between.
- **The squeeze is 16 to 25 % lower in FreeCAD.** Its flat strip squeezes the pad evenly; the round container's contact squeezes it most at the middle, and this report gives that peak. Against the 2D plane-strain values FreeCAD is 6 to 12 % lower.
- The links and gear arms keep their earlier loads, so their comparison is unchanged: displacements within 4 %, stresses 2 mm or more from the holes within about 5 % (links) and 15 % (gear arms). The full table is in [`freecad/README.md`](freecad/README.md).

## 6. Design findings and recommendations

These add to the recommendations of the 2D report (its section 7), which still hold: the thrust shoulder for the worm, a stronger worm-to-motor joint, the motor-current limit, the dry worm, the countersinks and the aluminium-build notes.

1. **On a robot arm, watch the links.** Held from the side, a 1.35 kg bottle bends the 5 mm links to 28 MPa, a safety factor of about 1.6 (section 4.1). Thicker links, or front and back links set further apart along the pins, would cut this.
2. **Round the worm's neck.** The sharp step from the Ø4.6 root to the Ø8 hub at y = 9 mm is the most stressed point of the 3D model in every case. A fillet of 0.5 mm or more is the fix, together with the thrust shoulder of the 2D report (recommendation 1), so that the neck is not also in tension.
3. **Mind the pads' lean.** At openings of 66 to 82 mm the pads lean 14 to 19°, because the four-bar is not a parallelogram. Round containers are pushed toward the jaw tips, so the friction must hold that as well as the weight: the Chartreuse needs 0.53 and the olive-oil bottle 0.52, just above the 0.5 assumed for TPU. A square bottle touches each pad only at the pad's palm end, with its rounded corner. A grippier pad surface, a pad that can tilt on the jaw, or a linkage closer to a parallelogram would help.
4. **Round the inner corner at the pad's palm end.** Where the pad's end wall meets the jaw's finger, the corner is sharp in both parts. The oil bottle's corner loads it through the bonded pad: 9.4 MPa at the edge, 3.0 MPa a millimetre away (section 4.2). A 1 mm round there, in the jaw and in the pad, would take out the peak and relieve the bond's most loaded spot.
5. **Keep beam interlocking on.** The bond is lightly loaded: its largest tension is 0.5 MPa and its largest shear 1.4 MPa, both at the oil bottle's corner, against 8.6 MPa at which TPU 95A yields (section 4.4). Its weak spot is its edges on the pad's top and bottom faces, which the slicer leaves without beams. If pads peel in service, lower the "interlocking boundary avoidance", or let the pad wrap a little over the finger's top and bottom edges so that the edge of the bond is not at a free face.
6. **The pads roll under heavy bottles.** The friction that carries the weight tilts the pad's working part, and the contact moves toward the top edge of the pad: with the oil bottle, the lower half of the pad hardly touches (section 4.3). Stiffer TPU, or ribs that slope less, would keep more of the pad in contact.
7. **Choose the pad grade with a slip test.** TPU 95A squeezes 0.42 to 0.66 mm in 3D and stays near 10 % strain. 85A makes the contact 1.5 to 1.8 times longer at 15 to 27 % strain (its own report, `../TPU 85A`). 60A and 80A work the pad's thin ribs to 19 to 53 % strain in 2D (36 to 78 % in 3D for 60A, `../TPU 60A`). On the computed numbers 85A is a fair compromise; the real choice between 85A and 95A depends on how grippy each is on glass and aluminium.

## 7. Limitations and what to check next

### 7.1 Limitations

- **Joints are idealised.** Pins act as rigid supports (first pass) or distributed loads (stress pass), the links are clamped at pivot B, and each frame plate is analysed on its own. Screw preload is not modelled.
- **PETG is treated as isotropic and linear-elastic.** Real prints are weaker across the layers and creep under a sustained load: a self-locked grip relaxes over hours.
- **Static strength only**, at 1 g. No fatigue, impact or wear, no gripper self-weight.
- **TPU pads.** Linear elastic, with E from data sheets (85A, 95A) or Gent's Shore A relation (60A, 80A) and Poisson's ratio 0.47. Data sheets for the same grade differ by a factor of two to seven, and the squeeze scales roughly with 1/E. Real TPU is nonlinear and creeps, and the strains of 80A and 60A (19 to 53 % in 2D) are beyond the linear range.
- **Contact.** The contact is found on the pad's 2D section, with a rigid jaw and a rigid container, and the friction spread in proportion to the pressure; every grade is given the same friction coefficient (0.5). The 3D model takes that pressure along the pad and adds a linear gradient over the height that keeps the face straight. A full 3D contact solve could shape the pressure over the height differently, mostly for the oil bottle, whose pressure reaches zero at the pad's bottom edge.
- **The bond.** The pad and the jaw are perfectly bonded at their CAD interface. The interlocked band and the beam-free layers at the pad's top and bottom faces are not modelled, and the strength of the printed bond is not known. Its stresses are compared with the TPU's yield stress only.
- **Sharp corners.** The bond's edges and the inner corner at the pad's palm end are sharp in the CAD, so their peak stresses grow with mesh refinement. Values a millimetre away are given beside them.
- **Mesh.** The jaw-and-pad model has 612 000 unknowns, as many as the 7 GB of memory here allowed. From two meshes (355 000 and 612 000 unknowns), the pad's squeeze is probably 5 to 10 % below its converged value; the joint forces changed by less than 1 % between the meshes (section 5).
- **Downstream parts.** The links, gear arms, worm wheels, worm and frame plates keep the joint forces of the earlier jaw model, which put 3 to 5 % more stress in the links (section 4.2).

### 7.2 Simple physical tests

- **Payload test.** Increase the payload until it slips, at a few openings, held from the side. Measure the grip force at the same time (a thin load cell between the pads). Together they give the real pad friction coefficient, which decides whether the bottles hold.
- **Pad squeeze test.** Press a pad against a can with a known force and measure how far it squeezes. That calibrates the TPU modulus behind section 4.3.
- **Peel and shear test of the bond.** Print a short strip of jaw with its pad, interlocked as in production, and pull the pad off (peel) and along (shear) while measuring the force. Compare with the bond stresses of section 4.4; try it with and without the beam-free edge layers.
- **Creep test.** Measure how much grip a held object loses over a few hours.

The 2D report's list of 3D cases (its section 8.2) is covered here for F3, F4, F5, F7 and F8 under the three side grips, F2 and the neck part of F1 at the 2.2 kg·cm motor limit, and partly F10 (the pad's contact, with linear TPU). Still open: the D-flat contact of F1, F6, F9, and a full 3D contact model of the pad with hyperelastic TPU.

## 8. How to reproduce

The scripts in [`scripts/`](scripts) are the exact ones behind this report and the ParaView package. They need our CAD workspace to run as they stand: the parts of `Assembly_GripperV5d6_N20_3DPrinted.step` cached as one BREP file per part with an `index.json`, and the motion library that poses the parts at any gear angle.

Order of a full run:

1. `fea_pad.py`: the pad contact for the three side grips and four TPU grades (2D section model, about 10 minutes).
2. `fea_solve.py` with `fea_pad.side_cases_with_contact()`: the per-part solves of the links, gear arms, worm wheels, worm and frame plates.
3. gmsh on `jawpad4.geo` (the jaw and pad BREP files next to it), then `run_jawpad.py`: the jaw with its bonded pad, the first pass and the stress pass with the pressure even over the height, for TPU 95A. The other grades are in their own folders, run with `run_grade.py` and `run_parts.py`.
4. `run_ramp.py`: the pressure ramp over the height for each grip, from which `post_jawpad.ramp_analysis` finds the gradient that keeps the pad face straight. Then `run_tiltfree.py`: the stress pass with that gradient, the results of this report. Steps 3 and 4 take about an hour on 2 cores, with 5 GB of memory.
5. `post_jawpad.py`: the tables in `data/`. `run_export_jawpad.py`: the ParaView package and the renders of figure 1.

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8, triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6.

**FreeCAD FEM:** run `freecad/GripperV5d6_FEM.FCMacro` in FreeCAD 1.0 or newer to rebuild the jaw (with its pad), link and gear-arm analyses in FreeCAD; see [`freecad/README.md`](freecad/README.md). It needs only the STEP files in `../../CAD/Step Files`.

## 9. Files in this folder

| Path | What it is |
|---|---|
| `README.md` | this report |
| `pictures/01_fea3d_container_cases.png` | the gripper holding a can and two bottles from the side, stress colours |
| `pictures/02_jaw_pad_bonded.png` | the right jaw with its bonded pad: stress in both materials |
| `pictures/03_pad_squeeze_profiles.png` | TPU pad squeeze and contact pressure along the pad, four grades, 2D and 3D |
| `pictures/04_pad_squeeze_sections.png` | TPU pad section squeezed against each container, 95A and 60A |
| `pictures/05_pad_jaw_beam_interlock.png` | how the slicer interlocks the TPU pad with the PETG jaw, layer by layer |
| `pictures/06_bond_stresses.png` | the stresses the pad passes to the jaw across their bond |
| `data/fea3d_load_cases.csv` | the three side-grip load cases: contact point, jaw angle, grip force, friction needed, joint forces, and the first run's values |
| `data/fea3d_results_by_case.csv` | peak stresses, safety factor and displacement of every analysed part, per case |
| `data/jaw_pad_bonded.csv` | the jaw with its bonded TPU 95A pad: jaw and pad stresses, squeeze, bond stresses, per case and pass |
| `data/jaw_joint_forces.csv` | the jaw's joint forces and moments, bonded pad against the earlier model, and the four-bar statics |
| `data/fea3d_pad_squeeze.csv` | pad squeeze, contact length, pressure and strain per case and grade: 2D section model (plane strain and plane stress) and the bonded 3D model |
| `data/fea3d_vs_2d.csv` | 3D against 2D peak stresses for the can (first 3D run) |
| `scripts/` | the 3D FEA scripts, the gmsh script of the jaw-and-pad mesh and the scripts that build the FreeCAD folder (need our CAD part cache to run; see section 8 and `scripts/README.md`) |
| `freecad/README.md` | how to run the FreeCAD FEM set-up, and FreeCAD's results against this report |
| `freecad/GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and solves the jaw with its pad, both links and the four gear arms for the three side grips |
| `freecad/LOAD_SHEET.md` | every load, support and face of every analysed part and grip, for FreeCAD |
| `freecad/load_sheet.csv`, `freecad/load_sheet.json` | the same loads as a table and as data |
| `freecad/freecad_check.csv` | FreeCAD against this report, per part and grip |

The ParaView package, `Gripper_3D_FEA_ParaView/TPU 95A`, is a separate folder: the whole gripper as meshes for each case, the result fields on the fifteen analysed PETG parts, the two TPU pads and their bonds, stress- and squeeze-coloured GLB files, the four-grade pad comparison, the placed containers and three ParaView scripts. Its README explains how to open them.

## 10. Sources

**TPU pads:**

- Ultimaker TPU 95A technical data sheet: tensile modulus 26 MPa, yield stress 8.6 MPa, stress at break 39 MPa (ASTM D638): <https://www.utwente.nl/en/rpl/Data%20sheets/Ultimaker%203/TPU%2095A.pdf>
- Polymaker PolyFlex TPU95, Young's modulus 33.6 MPa: <https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/tpu/polyflex-tm-tpu95>
- MatterHackers PRO Series TPU (95A), tensile modulus 22.75 MPa: <https://matterhackers.com/r/XNT7Rt>
- 3DXFLEX TPU 85A data sheet, tensile modulus 12 MPa (ASTM D638): <https://cdn.shopify.com/s/files/1/0625/4185/6821/files/3DXFLEX_TPU_85A_TDS_v1.0.pdf>
- AzureFilm Flexible 85A data sheet, tensile modulus 12 MPa (ASTM D638): <https://azurefilm.com/wp-content/uploads/2023/10/Flexible_85A_TDS-2.pdf>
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
