# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6), TPU {G} pads

This folder is the 3D finite-element study of the gripper in `Assembly_GripperV5d6_N20_3DPrinted.step` (in [`../../CAD/Step Files/Assemblies`](../../CAD/Step%20Files/Assemblies)), with TPU {G} pads. It follows on from an earlier 2D study of the kinematics, the drive train and the carrying capacity, and answers what a 2D model cannot:

1. What happens when the gripper holds a real container from the side, with the weight acting across the plates?
2. How far do the TPU pads squeeze, and where do they touch the container?
3. The pads are printed onto the jaws with beam interlocking. How does the load pass from pad to jaw, and how hard is that bond worked?
4. Which part is the most stressed in 3D?

> **Status:** an engineering estimate from 3D finite-element analysis (FEA) of three containers held from the side. Nothing has been load-tested yet. **No safety factor is applied anywhere.**

> **This version: TPU {G} pads (E = {E:.2f} MPa).** {X.version_note}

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

The gripper holds three containers from the side, front plate up, so the weight acts along −z. The 60 RPM N20 is current-limited to 2.2 kg·cm and the pads are TPU {G}.

| | Can 355 mL | Olive-oil bottle 1 L | Chartreuse 70 cl |
|---|---:|---:|---:|
| grip per jaw (N) | {c.grip:.1f} | {o.grip:.1f} | {h.grip:.1f} |
| friction coefficient needed (TPU gives about 0.5) | {c.mu:.2f} | {o.mu:.2f} | {h.mu:.2f} |
| links, the most stressed finger part: max principal (MPa) | {P[Can355_Side][links][1]:.1f} | {P[OliveOil1L_Side][links][1]:.1f} | {P[Chartreuse700_Side][links][1]:.1f} |
| jaw (PETG): peak von Mises / away from the pin seats and the bond's edges (MPa) | {c.petg_vm:.1f} / {c.vm_far_edge:.1f} | {o.petg_vm:.1f} / {o.vm_far_edge:.1f} | {h.petg_vm:.1f} / {h.vm_far_edge:.1f} |
| pad (TPU {G}): squeeze at mid-height, 3D / 2D plane strain (mm) | {c.sq_mid:.2f} / {c.sq_2d_strain:.2f} | {o.sq_mid:.2f} / {o.sq_2d_strain:.2f} | {h.sq_mid:.2f} / {h.sq_2d_strain:.2f} |
| pad: largest compressive strain, 3D (%) | {c.tpu_e3:.0f} | {o.tpu_e3:.0f} | {h.tpu_e3:.0f} |
| bond between pad and jaw: largest tension / shear (MPa) | {c.bond_t:.2f} / {c.bond_s:.2f} | {o.bond_t:.2f} / {o.bond_s:.2f} | {h.bond_t:.2f} / {h.bond_s:.2f} |
| against TPU 95A: squeeze / contact length (times) | {D.sq_vs_95[0]:.1f} / {D.len_vs_95[0]:.1f} | {D.sq_vs_95[1]:.1f} / {D.len_vs_95[1]:.1f} | {D.sq_vs_95[2]:.1f} / {D.len_vs_95[2]:.1f} |

The main findings:

{X.summary}

## 2. Load cases

The 2D model cannot see loads that act across the plates. The 3D analysis adds them, using three real containers held from the side as loads:

| Container | Model | Mass | Held at |
|---|---|---|---|
| US 12 oz can, 355 mL | 211 body, 202 end, double seam, stay-on tab | 0.394 kg | body, Ø66.1, 61 mm up |
| 1 L Marasca olive-oil bottle | square 74.5 mm glass (corners R 13), ROPP 31.5 aluminium cap | 1.495 kg | flats, 74.5, at its centre of gravity |
| Chartreuse 70 cl | Ø82 glass, bar-top cork stopper, capsule | 1.350 kg | body, Ø82, at its centre of gravity |

The three container models are STEP assemblies (`Container_*.step`), each with a step-by-step sheet. The ParaView package `Gripper_3D_FEA_ParaView/TPU {G}/containers/` has them placed between the jaws for every case.

**Side grip.** The gripper is horizontal with its front plate up, and the jaws close on the container. The weight acts along −z, across the plates. Each pad carries half of it by friction, and that friction bends the jaws, links and arms out of their plane.

**Where the pads touch.** The four-bar is not a parallelogram, so the pads lean as the jaws open: by 13 to 19° at these openings (2D report, section 4.1). Two things follow.

- A round container touches a leaning pad where the pad face is tangent to it, and the contact force points at the container's axis. The two pads' forces then push the container toward the jaw tips, as for the round objects of the 2D report. The container stays put only if pad friction also holds that, so the total force on each pad is horizontal (along x).
- A flat face cannot touch a leaning pad at its centre. The square bottle touches each pad first with its rounded vertical edge (R 13 mm), near the pad's palm end, and the jaws stop further open than the flat-to-flat width suggests.

The round containers are placed so that they first touch each pad at its centre, the design contact point. The square bottle is centred on the pads.

**Grip force.** The 60 RPM N20 is current-limited to 2.2 kg·cm, just under the PETG worm D-bore limit of 2.26 kg·cm (2D report, section 5.4). The dry worm drive (η = 0.336) turns that into 943 N·mm on each gear. The four-bar statics (2D report, section 4.1), applied at the actual contact point, turn the gear torque into the horizontal grip force on each pad. The jaws close past first touch until the squeezed TPU {G} pads push back with that force, so the jaw angle, the contact point and the grip force all follow from the pad grade.

From [`data/fea3d_load_cases.csv`](data/fea3d_load_cases.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| opening (mm) | 66.1 | 74.5 | 82.0 |
| where the container touches the pad | pad centre | {o.contact_from_palm:.1f} mm from the palm end | pad centre |
| gear angle at first touch / with TPU {G} pads (°) | {c.theta_first:.2f} / {c.theta:.2f} | {o.theta_first:.2f} / {o.theta:.2f} | {h.theta_first:.2f} / {h.theta:.2f} |
| pad lean (°) | {c.lean:.1f} | {o.lean:.1f} | {h.lean:.1f} |
| grip per jaw (N) | {c.grip:.1f} | {o.grip:.1f} | {h.grip:.1f} |
| link force (N) | {c.link:.1f} | {o.link:.1f} | {h.link:.1f} |
| friction needed per pad: against squeeze-out / weight (N) | {c.f_inplane:.1f} / {c.f_weight:.1f} | {o.f_inplane:.1f} / {o.f_weight:.1f} | {h.f_inplane:.1f} / {h.f_weight:.1f} |
| friction coefficient needed | {c.mu:.2f} | {o.mu:.2f} | {h.mu:.2f} |
| holds with TPU pads (μ ≈ 0.5)? | {D.holds[0]} | {D.holds[1]} | {D.holds[2]} |
| with TPU 95A pads: gear angle (°) / grip (N) / friction coefficient | {rc[theta]:.2f} / {rc[grip]:.1f} / {rc[mu]:.2f} | {ro[theta]:.2f} / {ro[grip]:.1f} / {ro[mu]:.2f} | {rh[theta]:.2f} / {rh[grip]:.1f} / {rh[mu]:.2f} |
| first run: gear angle (°) / grip (N) / friction coefficient / link force (N) | {c.first_run.theta:.1f} / {c.first_run.F:.1f} / {c.first_run.mu:.2f} / {c.first_run.link:.1f} | {o.first_run.theta:.1f} / {o.first_run.F:.1f} / {o.first_run.mu:.2f} / {o.first_run.link:.1f} | {h.first_run.theta:.1f} / {h.first_run.F:.1f} / {h.first_run.mu:.2f} / {h.first_run.link:.1f} |

> The first 3D run put the grip force along the pad normal at the pad centre for every container, without the friction that keeps the container from being squeezed out. With the pads' squeeze and the container's balance included, the link force rises by {D.link_rise[0]:.0f} % (can), {D.link_rise[2]:.0f} % (Chartreuse) and {D.link_rise[1]:.0f} % (oil bottle). The oil bottle's jaws stop at a gear angle of {o.theta:.1f}° instead of {o.first_run.theta:.1f}°.

{X.grip_note}

## 3. Method

### 3.1 Parts and load path

Fifteen PETG parts are analysed: both jaws (each with its TPU pad bonded on), all four links, all four gear arms, both worm wheels, the worm and both frame plates. Each is meshed with quadratic tetrahedra and solved on its own (scikit-fem, AMG-preconditioned conjugate gradients). The joint forces found on one part are passed on to the next:

1. **Jaw with its pad** (section 3.2). The container presses on the pad face. A first pass holds the jaw like its pins do: radially and axially at the bearing pockets of joint A, and along the link and axially at joint C, free to tilt about the link.
   - That pass splits the out-of-plane load between A and C. Its in-plane joint forces match the four-bar statics to within {D.statics_max:.1f} %.
   - A second pass gives the stress field: every joint force goes on as a distributed load and the jaw floats on a 3-2-1 point support that carries nothing, as in the 2D model.
2. **Links**, front and back. Each takes half the link force. The jaw's tilting moment at C becomes opposite axial forces in the two links. The E-clips tie the C pin to both links, so each takes half the out-of-plane force. Each link is held fixed at pivot B.
3. **Gear arms**, front and back. Each takes half the joint-A force, plus the jaw's tilting moment as opposite forces and half the out-of-plane force. Each arm is held radially at its hub on the Ø6 axle and fully at its four M2 screws.
4. **Worm wheels.** Each takes the screw forces from both its arms. The tooth in mesh carries the worm's force: the tangential part balances the screw torque, and the separating and axial parts come from the worm geometry. The bore is held radially and axially.
5. **Worm.** It takes the tooth forces of both wheels. The D-bore is fixed to the motor shaft and the 688 journal is held radially.
6. **Frame plates.** The loads on the axle and the pivot rod go to the 626 and 625 bearing pockets in proportion to their position along the rod. The worm's reaction goes into the motor-holder and spacer screws. Each plate is held at its six M3 screws into the motor cover.

All of these were solved again for the TPU {G} grip (its jaw angle, contact point and grip force). As for TPU 95A, the parts after the jaw take the joint forces of the earlier jaw model, in which the pad force went straight onto the pad seat. {X.link_drop}

### 3.2 The jaw and its bonded pad

**Beam interlocking.** TPU does not stick to PETG well enough on its own, so the slicer weaves the two materials into each other where they meet (figure 5, section 4.4). Within a band about 0.8 to 2.5 mm deep on each side of the CAD interface, 0.8 mm wide beams of each material alternate in a 1.6 mm grid. Two layers run one way, the next two turn by 90°, and the pattern repeats, so the materials lock in three directions. The top two and bottom two layers of the pad have no beams. Once printed, the pad is part of the jaw.

**Model.** The jaw and its pad are meshed together as one part with two materials (gmsh, OpenCASCADE fragments of `Jaw.step` and `TPU_Pad_Dome_R.step`), so the mesh is continuous across the interface and the two materials share their nodes there. That is a perfect bond over the whole contact between pad and jaw, 953 mm². The pad wraps a finger of the jaw like a glove: its working part, with the 11 cells, is bonded along the finger's front wall, a thin back wall along the other side, and the two meet round the finger's end (figure 2). The pad's top and bottom faces are free. The interlocked band, where the materials mix in 0.8 mm beams, is not modelled: it is a detail smaller than the pad's 1.6 mm walls, and it is stiffer than the TPU alone.

| | |
|---|---|
| mesh | gmsh, 127 729 tetrahedra: 35 989 in the jaw, 91 740 in the pad. 0.4 mm in the pad's skin and 0.55 mm in its ribs where the containers touch, 0.9 mm in the rest of the pad, 0.8 mm at the pin pockets, up to 2.5 mm in the jaw (`scripts/jawpad4.geo`) |
| elements | quadratic tetrahedra, 611 646 unknowns |
| PETG (jaw) | E = 2000 MPa, ν = 0.38 |
| TPU {G} (pad) | E = {E:.2f} MPa, ν = 0.47 (section 3.3) |

**Loads.** The container's contact with the pad comes from the pad contact model of section 3.3, solved with TPU {G}: the pressure along the pad face, the in-plane friction that keeps the container from being squeezed out, and the vertical friction that carries the weight, both in proportion to the pressure. These act on the pad's outer face. {X.corr_text} The joint loads and the two passes are those of section 3.1.

**Pressure over the pad's height.** The contact model gives the pressure along the pad, the same at every height. In 3D, the friction that carries the weight bends the pad's working part (the cells between its face and the jaw) downward, and the face tilts: with an even pressure, the bottom edge of the contact squeezes in {c.tilt_even_mm:.2f} mm (can), {o.tilt_even_mm:.2f} mm (oil bottle) and {h.tilt_even_mm:.2f} mm (Chartreuse) more than the top edge. A rigid, upright container cannot follow that tilt, so the pressure grows toward the top edge until the face stays straight. A second solve, with a pressure that grows linearly from the bottom edge to the top edge and has no net force, gives that gradient by superposition. The stress pass uses the pressure p(y)·(1 + a·(z − 23)/4.5) with a = {c.a:.2f} (can), {o.a:.2f} (oil bottle) and {h.a:.2f} (Chartreuse): at the top edge the pressure is {D.top_pct[0]:.0f}, {D.top_pct[1]:.0f} and {D.top_pct[2]:.0f} % above its mean, at the bottom edge as much below. The contact force's line of action moves up by {c.shift:.1f}, {o.shift:.1f} and {h.shift:.1f} mm, which changes the jaw's tilting moments at its pins (section 4.2). {X.gradient_note}

**What comes out:**

- stresses in the jaw (PETG) and in the pad (TPU), each averaged over its own elements at the nodes, so the two materials are not mixed at the interface;
- the pad's **squeeze**: its displacement toward the jaw relative to the bonded interface, after the interface's best-fit rigid motion is taken out;
- the **bond stresses**: the normal (tension positive) and shear stress the pad passes to the jaw across the interface, from the stresses in the TPU next to it;
- how far the interface departs from a rigid motion, which checks the rigid-jaw assumption of the contact model.

TPU {G} is solved with both passes and with the pressure gradient. {X.grades_para}

### 3.3 TPU pad contact (2D section model)

The pad is a prism: its section is the same through its 9 mm height. A container standing upright touches it along lines parallel to z. So the contact is found on the pad's 2D section, which is exact for a long prism:

- in plane: quadratic triangles (45 000 of them), plane strain. Plane stress, the soft limit for a 9 mm thick pad, is solved too;
- out of plane: anti-plane shear for the friction that carries the weight;
- the pad is held where it is bonded to the jaw, and the jaw and the container are rigid in this step. The 3D model checks the rigid jaw: where the jaw holds the pad, it departs from a rigid motion by at most {D.nonrigid_max:.3f} mm, {D.nonrigid_pct_max:.0f} % of the pad's squeeze or less.

The jaw closes past first touch until the horizontal pad force equals the grip force at the contact point. The contact is solved exactly: an active set of contact nodes, with the jaw angle as an extra unknown. The friction the container needs is spread over the contact in proportion to the pressure. Four TPU grades are compared:

| Grade | E (MPa) | Source |
|---|---:|---|
| 95A | 26.0 | Ultimaker TPU 95A data sheet, ASTM D638. Other brands list 9 to 67 MPa. |
| 85A | 12.0 | 3DXFLEX TPU 85A and AzureFilm Flexible 85A data sheets, ASTM D638. BASF Ultrafuse 85A lists 20 to 27 MPa (ISO 527). |
| 80A | 9.35 | Gent's relation from the Shore A hardness. No filament data sheet found gives a modulus for 80A. |
| 60A | 3.61 | Gent's relation from the Shore A hardness. |

Poisson's ratio is taken as 0.47 for all four grades. In this folder the pads are TPU {G}: the structural parts and the ParaView scenes use its contact.

### 3.4 Simplifications

- The left jaw, left pad and left links carry the mirror image of the right-side result. The left gear arms and left worm wheel have their own meshes and solves.
- The 1 mm raised ribs on the plates' outer faces are left out of the mesh. This makes the plates slightly weaker, so their stresses err on the high side.
- The analysis is static at 1 g, with no shocks and no gripper self-weight.
- {X.linear_note}
- The contact is found with a rigid jaw (section 3.3), and its tractions are then put on the bonded 3D model. This one-way coupling holds because the jaw stays close to rigid where it holds the pad.

## 4. Results

### 4.1 The gripper holding the three containers

![Gripper holding the three containers from the side, 3D FEA](pictures/01_fea3d_container_cases.png)

**Figure 1.** The gripper holding each container from the side, with TPU {G} pads.

- Colour is von Mises stress in the PETG parts, on one 0–30 MPa scale for all three panels.
- The PETG shapes are drawn 5 times larger than the computed deformation. The pads, in their CAD colour, move with their jaws (their squeeze is in section 4.3). The containers are drawn faint.
- The front frame plate and its hardware are hidden so the links, arms and wheels can be seen.
- The worm's neck corner, at {P[Can355_Side][worm][0]:.0f} MPa in every case, is out of sight in this view.
- Each title gives the highest stress in the jaws, links and gear arms, and the pad friction coefficient that the case needs.

**Peak stresses.** Each cell gives von Mises / max principal stress in MPa, the highest over every part of the group, from [`data/fea3d_results_by_case.csv`](data/fea3d_results_by_case.csv).

| Part group | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaws (with their bonded pads) | {P[Can355_Side][jaws][0]:.1f} / {P[Can355_Side][jaws][1]:.1f} | {P[OliveOil1L_Side][jaws][0]:.1f} / {P[OliveOil1L_Side][jaws][1]:.1f} | {P[Chartreuse700_Side][jaws][0]:.1f} / {P[Chartreuse700_Side][jaws][1]:.1f} |
| links | {P[Can355_Side][links][0]:.1f} / {P[Can355_Side][links][1]:.1f} | {P[OliveOil1L_Side][links][0]:.1f} / {P[OliveOil1L_Side][links][1]:.1f} | {P[Chartreuse700_Side][links][0]:.1f} / {P[Chartreuse700_Side][links][1]:.1f} |
| gear arms | {P[Can355_Side][arms][0]:.1f} / {P[Can355_Side][arms][1]:.1f} | {P[OliveOil1L_Side][arms][0]:.1f} / {P[OliveOil1L_Side][arms][1]:.1f} | {P[Chartreuse700_Side][arms][0]:.1f} / {P[Chartreuse700_Side][arms][1]:.1f} |
| worm wheels | {P[Can355_Side][wheels][0]:.1f} / {P[Can355_Side][wheels][1]:.1f} | {P[OliveOil1L_Side][wheels][0]:.1f} / {P[OliveOil1L_Side][wheels][1]:.1f} | {P[Chartreuse700_Side][wheels][0]:.1f} / {P[Chartreuse700_Side][wheels][1]:.1f} |
| worm (neck corner) | {P[Can355_Side][worm][0]:.1f} / {P[Can355_Side][worm][1]:.1f} | {P[OliveOil1L_Side][worm][0]:.1f} / {P[OliveOil1L_Side][worm][1]:.1f} | {P[Chartreuse700_Side][worm][0]:.1f} / {P[Chartreuse700_Side][worm][1]:.1f} |
| frame plates (at their screws) | {P[Can355_Side][plates][0]:.1f} / {P[Can355_Side][plates][1]:.1f} | {P[OliveOil1L_Side][plates][0]:.1f} / {P[OliveOil1L_Side][plates][1]:.1f} | {P[Chartreuse700_Side][plates][0]:.1f} / {P[Chartreuse700_Side][plates][1]:.1f} |
| TPU {G} pads (von Mises only) | {P[Can355_Side][pads]:.1f} | {P[OliveOil1L_Side][pads]:.1f} | {P[Chartreuse700_Side][pads]:.1f} |

{X.peak_note}

What the 3D analysis shows:

{X.overview}

### 4.2 The jaw and its bonded pad

![The right jaw with its bonded TPU pad, cut at the bottom face and at mid-height](pictures/02_jaw_pad_bonded.png)

**Figure 2.** The right jaw with its bonded TPU {G} pad, cut through at the pad's bottom face (left) and at mid-height (right), for each container.

- Colour: von Mises stress on one 0–4 MPa scale, in the jaw (PETG) and in the pad (TPU), each averaged over its own elements so that the two materials are not mixed at the bond.
- The pad face is at x = 0, at the bottom of each panel, and the container presses on it from below. The horizontal axis runs from the palm end of the pad (0) to its tip.
- The pad wraps a finger of the jaw: the cells lie between the pad face and the finger's front wall, and a thin back wall runs along the finger's other side.
- Grey dots: the container's outline at the jaws' final angle. The panels show only the part of the jaw that holds the pad.

**How the load gets into the jaw.** The container presses on the pad's 1.6 mm skin. The ribs right behind the contact carry the pressure to the finger's front wall, and the bond passes it into the jaw along the finger (figure 6). From there the jaw carries it to its pins, with the stress band along its inner edge toward joint C.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv), TPU {G}, stress pass with the pressure gradient over the height:

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaw: peak von Mises / max principal (MPa) | {c.petg_vm:.2f} / {c.petg_s1:.2f} | {o.petg_vm:.2f} / {o.petg_s1:.2f} | {h.petg_vm:.2f} / {h.petg_s1:.2f} |
| where | {D.where_c} | {D.where_o} | {D.where_h} |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the bond's edges: von Mises / max principal (MPa) | {c.vm_far_edge:.2f} / {c.s1_far_edge:.2f} | {o.vm_far_edge:.2f} / {o.s1_far_edge:.2f} | {h.vm_far_edge:.2f} / {h.s1_far_edge:.2f} |
| jaw: largest displacement relative to the pin pockets (mm) | {c.disp:.3f} | {o.disp:.3f} | {h.disp:.3f} |
| earlier jaw model at the same grip (pad force on the seat): von Mises / max principal (MPa), displacement (mm) | {c.old_vm:.2f} / {c.old_s1:.2f}, {c.old_disp:.3f} | {o.old_vm:.2f} / {o.old_s1:.2f}, {o.old_disp:.3f} | {h.old_vm:.2f} / {h.old_s1:.2f}, {h.old_disp:.3f} |
| with TPU 95A pads: jaw peak von Mises / away from the corners (MPa) | {rc[petg_vm]:.2f} / {rc[vm_far_edge]:.2f} | {ro[petg_vm]:.2f} / {ro[vm_far_edge]:.2f} | {rh[petg_vm]:.2f} / {rh[vm_far_edge]:.2f} |
| pad: peak von Mises (MPa) / largest compressive strain (%) | {c.tpu_vm:.2f} / {c.tpu_e3:.1f} | {o.tpu_vm:.2f} / {o.tpu_e3:.1f} | {h.tpu_vm:.2f} / {h.tpu_e3:.1f} |
| same with an even pressure over the height: jaw peak von Mises (MPa) / pad strain (%) | {c.even_vm:.2f} / {c.tpu_e3_even:.1f} | {o.even_vm:.2f} / {o.tpu_e3_even:.1f} | {h.even_vm:.2f} / {h.tpu_e3_even:.1f} |

What the table shows:

{X.jaw}

**Joint forces.** From [`data/jaw_joint_forces.csv`](data/jaw_joint_forces.csv), first pass (pins held), in the jaw's own frame:

| | model | in-plane force at A / C (N) | out-of-plane force at A / C (N) | tilting moment at A / C (N·mm) |
|---|---|---:|---:|---:|
| Can | earlier | {c.joints.earlier.A_inplane:.2f} / {c.joints.earlier.C_inplane:.2f} | {c.joints.earlier.A_z:.2f} / {c.joints.earlier.C_z:.2f} | {c.joints.earlier.MA:.1f} / {c.joints.earlier.MC:.1f} |
| | bonded, even pressure | {c.joints.even.A_inplane:.2f} / {c.joints.even.C_inplane:.2f} | {c.joints.even.A_z:.2f} / {c.joints.even.C_z:.2f} | {c.joints.even.MA:.1f} / {c.joints.even.MC:.1f} |
| | **bonded, pressure gradient** | {c.joints.gradient.A_inplane:.2f} / {c.joints.gradient.C_inplane:.2f} | {c.joints.gradient.A_z:.2f} / {c.joints.gradient.C_z:.2f} | {c.joints.gradient.MA:.1f} / {c.joints.gradient.MC:.1f} |
| Oil bottle | earlier | {o.joints.earlier.A_inplane:.2f} / {o.joints.earlier.C_inplane:.2f} | {o.joints.earlier.A_z:.2f} / {o.joints.earlier.C_z:.2f} | {o.joints.earlier.MA:.1f} / {o.joints.earlier.MC:.1f} |
| | bonded, even pressure | {o.joints.even.A_inplane:.2f} / {o.joints.even.C_inplane:.2f} | {o.joints.even.A_z:.2f} / {o.joints.even.C_z:.2f} | {o.joints.even.MA:.1f} / {o.joints.even.MC:.1f} |
| | **bonded, pressure gradient** | {o.joints.gradient.A_inplane:.2f} / {o.joints.gradient.C_inplane:.2f} | {o.joints.gradient.A_z:.2f} / {o.joints.gradient.C_z:.2f} | {o.joints.gradient.MA:.1f} / {o.joints.gradient.MC:.1f} |
| Chartreuse | earlier | {h.joints.earlier.A_inplane:.2f} / {h.joints.earlier.C_inplane:.2f} | {h.joints.earlier.A_z:.2f} / {h.joints.earlier.C_z:.2f} | {h.joints.earlier.MA:.1f} / {h.joints.earlier.MC:.1f} |
| | bonded, even pressure | {h.joints.even.A_inplane:.2f} / {h.joints.even.C_inplane:.2f} | {h.joints.even.A_z:.2f} / {h.joints.even.C_z:.2f} | {h.joints.even.MA:.1f} / {h.joints.even.MC:.1f} |
| | **bonded, pressure gradient** | {h.joints.gradient.A_inplane:.2f} / {h.joints.gradient.C_inplane:.2f} | {h.joints.gradient.A_z:.2f} / {h.joints.gradient.C_z:.2f} | {h.joints.gradient.MA:.1f} / {h.joints.gradient.MC:.1f} |

{X.joints}

### 4.3 TPU pad squeeze

![Pad squeeze and contact pressure along the pad](pictures/03_pad_squeeze_profiles.png)

**Figure 3.** How far each container squeezes the pad (top row) and the pressure it puts on the pad face (bottom row), along the pad, for the four TPU grades.

- Solid lines: the 2D section model, plane strain. The shaded band runs to the plane-stress model, the soft limit for the 9 mm thick pad.
- Black dashed line: the bonded 3D model of the jaw and pad with TPU {G}, at the pad's mid-height (z = 23 mm).
- The dotted line is the pad centre, where the round containers first touch. The square bottle touches near the palm end of the pad (0 mm).
- Pressure is per unit area of pad face; the pad is 9 mm tall.

![Pad sections squeezed against the containers](pictures/04_pad_squeeze_sections.png)

**Figure 4.** The pad section squeezed against each container (2D section model), at true scale, for the stiffest grade (95A, left) and the softest (60A, right). TPU 85A and 80A lie between them.

- Black: the squeezed pad outline. Grey dashes: the pad before it is squeezed. Blue: the container at the jaws' final angle, in the jaw's own frame.
- Colour: the largest compressive strain, on a separate scale for each grade.

**Results.** From [`data/fea3d_pad_squeeze.csv`](data/fea3d_pad_squeeze.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| squeeze, 2D plane strain, 95A / 85A / 80A / 60A (mm) | {D.T2[Can355_Side][95A][max_squeeze_mm]:.2f} / {D.T2[Can355_Side][85A][max_squeeze_mm]:.2f} / {D.T2[Can355_Side][80A][max_squeeze_mm]:.2f} / {D.T2[Can355_Side][60A][max_squeeze_mm]:.2f} | {D.T2[OliveOil1L_Side][95A][max_squeeze_mm]:.2f} / {D.T2[OliveOil1L_Side][85A][max_squeeze_mm]:.2f} / {D.T2[OliveOil1L_Side][80A][max_squeeze_mm]:.2f} / {D.T2[OliveOil1L_Side][60A][max_squeeze_mm]:.2f} | {D.T2[Chartreuse700_Side][95A][max_squeeze_mm]:.2f} / {D.T2[Chartreuse700_Side][85A][max_squeeze_mm]:.2f} / {D.T2[Chartreuse700_Side][80A][max_squeeze_mm]:.2f} / {D.T2[Chartreuse700_Side][60A][max_squeeze_mm]:.2f} |
| squeeze, 2D plane stress, {G} (mm) | {c.sq_2d_stress:.2f} | {o.sq_2d_stress:.2f} | {h.sq_2d_stress:.2f} |
| **squeeze, 3D bonded, mid-height, {G} (mm)** | **{c.sq_mid:.2f}** | **{o.sq_mid:.2f}** | **{h.sq_mid:.2f}** |
| squeeze, 3D bonded, mid-height, 95A (mm) | {rc[sq_mid]:.2f} | {ro[sq_mid]:.2f} | {rh[sq_mid]:.2f} |
| contact length along the pad, {G} / 95A (mm) | {c.contact_len:.1f} / {rc[contact_len]:.1f} | {o.contact_len:.1f} / {ro[contact_len]:.1f} | {h.contact_len:.1f} / {rh[contact_len]:.1f} |
| peak contact pressure, {G} / 95A (MPa) | {c.peak_p:.2f} / {rc[peak_p]:.2f} | {o.peak_p:.2f} / {ro[peak_p]:.2f} | {h.peak_p:.2f} / {rh[peak_p]:.2f} |
| largest compressive strain, 2D, 95A / 85A / 80A / 60A (%) | {D.T2[Can355_Side][95A][strain_compression_max_pct]:.0f} / {D.T2[Can355_Side][85A][strain_compression_max_pct]:.0f} / {D.T2[Can355_Side][80A][strain_compression_max_pct]:.0f} / {D.T2[Can355_Side][60A][strain_compression_max_pct]:.0f} | {D.T2[OliveOil1L_Side][95A][strain_compression_max_pct]:.0f} / {D.T2[OliveOil1L_Side][85A][strain_compression_max_pct]:.0f} / {D.T2[OliveOil1L_Side][80A][strain_compression_max_pct]:.0f} / {D.T2[OliveOil1L_Side][60A][strain_compression_max_pct]:.0f} | {D.T2[Chartreuse700_Side][95A][strain_compression_max_pct]:.0f} / {D.T2[Chartreuse700_Side][85A][strain_compression_max_pct]:.0f} / {D.T2[Chartreuse700_Side][80A][strain_compression_max_pct]:.0f} / {D.T2[Chartreuse700_Side][60A][strain_compression_max_pct]:.0f} |
| largest compressive strain, 3D bonded, {G} (%) | {c.tpu_e3:.0f} | {o.tpu_e3:.0f} | {h.tpu_e3:.0f} |
| pressure over the height, {G}: top edge / bottom edge, against the mean | +{D.top_pct[0]:.0f} % / −{D.top_pct[0]:.0f} % | +{D.top_pct[1]:.0f} % / −{D.top_pct[1]:.0f} % | +{D.top_pct[2]:.0f} % / −{D.top_pct[2]:.0f} % |
| jaws close past first touch, {G} / 95A (°) | {c.closing:.2f} / {rc[closing]:.2f} | {o.closing:.2f} / {ro[closing]:.2f} | {h.closing:.2f} / {rh[closing]:.2f} |
| friction coefficient needed, {G} / 95A | {c.mu:.2f} / {rc[mu]:.2f} | {o.mu:.2f} / {ro[mu]:.2f} | {h.mu:.2f} / {rh[mu]:.2f} |

What the pad models show:

{X.squeeze}

### 4.4 The bond between pad and jaw

![Beam interlocking between the TPU pad and the PETG jaw](pictures/05_pad_jaw_beam_interlock.png)

**Figure 5.** How the slicer interlocks the pad with the jaw: one horizontal slice through the pad and the jaw, layer by layer (Bambu Studio's beam interlocking, rebuilt from the same rules). Green: TPU. Black: PETG.

- a and b: a slice through the middle of the pad in each of the two layer patterns. In a, beams run along the bonded wall; in b, they cross it as teeth.
- c and d: the layers through the pad's height along two cuts across the wall. Two layers of one pattern alternate with two of the other, and the top two and bottom two layers have no beams.
- e: close-up of b. TPU teeth run up to 2.5 mm into the PETG, and PETG teeth cross the TPU wall.

![Bond stresses along the pad](pictures/06_bond_stresses.png)

**Figure 6.** The stresses the pad passes to the jaw across their bond, along the pad, TPU {G} (stress pass with the pressure gradient over the height).

- Top row: normal stress, tension (pulling the pad off the jaw) in red, compression in blue. Bottom row: shear along the bond.
- Each line is the largest value over the pad's 9 mm height at that position. Solid: the finger's front wall, where the pad's working part is bonded. Dashed: the back wall. Dotted: the rounded end of the finger.
- Grey band: where the container touches the pad. The vertical scales differ between the containers.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| bonded area (mm²) | {c.bond_area:.0f} | {o.bond_area:.0f} | {h.bond_area:.0f} |
| largest tension across the bond (MPa) | {c.bond_t:.2f} | {o.bond_t:.2f} | {h.bond_t:.2f} |
| largest shear along the bond (MPa) | {c.bond_s:.2f} | {o.bond_s:.2f} | {h.bond_s:.2f} |
| largest compression (MPa) | {c.bond_c:.2f} | {o.bond_c:.2f} | {h.bond_c:.2f} |
| 99 % of the bond area stays below: tension / shear (MPa) | {c.bond_t99:.2f} / {c.bond_s99:.2f} | {o.bond_t99:.2f} / {o.bond_s99:.2f} | {h.bond_t99:.2f} / {h.bond_s99:.2f} |
| same with an even pressure over the height: largest tension / shear (MPa) | {c.bond_t_even:.2f} / {c.bond_s_even:.2f} | {o.bond_t_even:.2f} / {o.bond_s_even:.2f} | {h.bond_t_even:.2f} / {h.bond_s_even:.2f} |
| with TPU 95A pads: largest tension / shear (MPa) | {rc[bond_t]:.2f} / {rc[bond_s]:.2f} | {ro[bond_t]:.2f} / {ro[bond_s]:.2f} | {rh[bond_t]:.2f} / {rh[bond_s]:.2f} |

What the bond carries:

{X.bond}

## 5. Checks

- **Solver.** A 3D plate with a hole gives a stress concentration of 3.08, against 3.03 from theory for that plate (Heywood); the 2D solver gave 3.09 (2D report, section 4.4).
- **Statics.** The bonded model's in-plane joint forces at A and C match the four-bar statics within {D.statics_max:.1f} %.
- **Loads on the pad.** {X.corr_check} In the stress pass the applied loads balance: the three point supports that stop the jaw floating carry at most {D.point_max:.0e} N.
- **Pad contact.** Every 2D pad solve converged with all contact nodes in compression and no node of the pad face inside the container. The horizontal pad force matches the motor's grip force at the converged contact point to 0.02 %.
- **Rigid jaw in the contact model.** The 2D contact model holds the pad on a rigid jaw. In the bonded 3D model the bonded face moves away from a rigid motion by at most {c.nonrigid:.3f} mm (can), {o.nonrigid:.3f} mm (oil bottle) and {h.nonrigid:.3f} mm (Chartreuse), {D.nonrigid_pct_max:.0f} % of the squeeze or less, so the rigid jaw is a fair simplification.
- **Pressure over the height.** With the pressure even over the pad's height, the face of the pad tilts: its squeeze differs by {c.tilt_even_mm:.2f} mm (can), {o.tilt_even_mm:.2f} mm (oil bottle) and {h.tilt_even_mm:.2f} mm (Chartreuse) between its bottom and top edges. {X.tilt_check}
- **Mesh.** {X.mesh_note}
- **Against the 2D model** (first 3D run, from [`data/fea3d_vs_2d.csv`](data/fea3d_vs_2d.csv)). With in-plane loads only (the can held from the top), the 3D peak stresses were 1.10 times the 2D values in the jaw, 1.04 times in the link and 1.35 times in the gear arm. The 2D model is therefore sound for in-plane loading. The side grip is what it misses: in the can's side grip the link reached 4.88 times its 2D stress.

{X.freecad}

## 6. Design findings and recommendations

These add to the recommendations of the 2D report (its section 7), which still hold: the thrust shoulder for the worm, a stronger worm-to-motor joint, the motor-current limit, the dry worm, the countersinks and the aluminium-build notes.

{X.findings}

## 7. Limitations and what to check next

### 7.1 Limitations

- **Joints are idealised.** Pins act as rigid supports (first pass) or distributed loads (stress pass), the links are clamped at pivot B, and each frame plate is analysed on its own. Screw preload is not modelled.
- **PETG is treated as isotropic and linear-elastic.** Real prints are weaker across the layers and creep under a sustained load: a self-locked grip relaxes over hours.
- **Static strength only**, at 1 g. No fatigue, impact or wear, no gripper self-weight.
- **TPU pads.** {X.tpu_limit}
- **Contact.** The contact is found on the pad's 2D section, with a rigid jaw and a rigid container, and the friction spread in proportion to the pressure; every grade is given the same friction coefficient (0.5). The 3D model takes that pressure along the pad and adds a linear gradient over the height that keeps the face straight. {X.contact_limit}
- **The bond.** The pad and the jaw are perfectly bonded at their CAD interface. The interlocked band and the beam-free layers at the pad's top and bottom faces are not modelled, and the strength of the printed bond is not known. Its stresses are compared only with a TPU data sheet's yield stress.
- **Sharp corners.** The bond's edges and the inner corner at the pad's palm end are sharp in the CAD, so their peak stresses grow with mesh refinement. Values a millimetre away are given beside them.
- **Mesh.** The jaw-and-pad model has 612 000 unknowns, as many as the 7 GB of memory here allowed. The mesh study (with TPU 95A) suggests the squeeze is probably 5 to 10 % below its converged value; the joint forces changed by less than 1 % between the meshes.
- **Downstream parts.** The links, gear arms, worm wheels, worm and frame plates take the joint forces of the earlier jaw model at the TPU {G} grip, which put slightly more stress in the links than the bonded model's (section 4.2).

### 7.2 Simple physical tests

- **Payload test.** Increase the payload until it slips, at a few openings, held from the side. Measure the grip force at the same time (a thin load cell between the pads). Together they give the real pad friction coefficient, which decides whether the bottles hold.
- **Pad squeeze test.** Press a pad against a can with a known force and measure how far it squeezes. That calibrates the TPU modulus behind section 4.3.
- **Peel and shear test of the bond.** Print a short strip of jaw with its pad, interlocked as in production, and pull the pad off (peel) and along (shear) while measuring the force. Compare with the bond stresses of section 4.4; try it with and without the beam-free edge layers.
- **Creep test.** Measure how much grip a held object loses over a few hours.

The 2D report's list of 3D cases (its section 8.2) is covered here for F3, F4, F5, F7 and F8 under the three side grips, F2 and the neck part of F1 at the 2.2 kg·cm motor limit, and partly F10 (the pad's contact, with linear TPU). Still open: the D-flat contact of F1, F6, F9, and a full 3D contact model of the pad with hyperelastic TPU.

## 8. How to reproduce

The scripts in [`scripts/`](scripts) are the exact ones behind this report and the ParaView package, the same for every pad grade. They need our CAD workspace to run as they stand: the parts of `Assembly_GripperV5d6_N20_3DPrinted.step` cached as one BREP file per part with an `index.json`, and the motion library that poses the parts at any gear angle.

Order of a full run for TPU {G} (each step a fresh Python process, with `GRIP_GRADE={G}` and `FEA3D_CACHE` set to this grade's result folder; `scripts/README.md` lists the variables):

1. `fea_pad.py`: the pad contact for the three side grips and four TPU grades (2D section model, about 10 minutes).
2. `run_parts.py {G}`: the per-part solves of the earlier jaw model, the links, gear arms, worm wheels, worm and frame plates at the TPU {G} grip (about 35 minutes).
3. gmsh on `jawpad4.geo` (the jaw and pad BREP files next to it), then `run_grade.py {G}`: the jaw with its bonded pad, the first pass, the stress pass with even pressure, the pressure ramp and the stress pass with the gradient that keeps the pad face straight (about 35 minutes on 2 cores, with 5 GB of memory).
4. `post_jawpad.py` (with `GRIP_SA3` set to this folder): the tables in `data/`. `run_export_jawpad.py` (with `GRIP_PKG` set too): the ParaView package and the renders of figure 1. `report_numbers.py` reads the numbers this report quotes.

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8, triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6.

**FreeCAD FEM:** run `freecad/GripperV5d6_FEM.FCMacro` in FreeCAD 1.0 or newer to rebuild the jaw (with its pad), link and gear-arm analyses in FreeCAD with the TPU {G} loads; see [`freecad/README.md`](freecad/README.md). It needs only the STEP files in `../../CAD/Step Files`.

## 9. Files in this folder

| Path | What it is |
|---|---|
| `README.md` | this report |
| `pictures/01_fea3d_container_cases.png` | the gripper holding a can and two bottles from the side, stress colours, TPU {G} pads |
| `pictures/02_jaw_pad_bonded.png` | the right jaw with its bonded TPU {G} pad: stress in both materials |
| `pictures/03_pad_squeeze_profiles.png` | TPU pad squeeze and contact pressure along the pad, four grades in 2D and TPU {G} in 3D |
| `pictures/04_pad_squeeze_sections.png` | TPU pad section squeezed against each container, 95A and 60A (2D) |
| `pictures/05_pad_jaw_beam_interlock.png` | how the slicer interlocks the TPU pad with the PETG jaw, layer by layer |
| `pictures/06_bond_stresses.png` | the stresses the TPU {G} pad passes to the jaw across their bond |
| `data/fea3d_load_cases.csv` | the three side-grip load cases with TPU {G} pads: contact point, jaw angle, grip force, friction needed, joint forces, and the first run's values |
| `data/fea3d_results_by_case.csv` | peak stresses, safety factor and displacement of every analysed part, per case |
| `data/jaw_pad_bonded.csv` | the jaw with its bonded TPU {G} pad: jaw and pad stresses, squeeze, bond stresses, per case and pass |
| `data/jaw_joint_forces.csv` | the jaw's joint forces and moments, bonded pad against the earlier model, and the four-bar statics |
| `data/fea3d_pad_squeeze.csv` | pad squeeze, contact length, pressure and strain per case and grade: 2D section model (plane strain and plane stress) and the bonded 3D model where it was run |
| `data/fea3d_vs_2d.csv` | 3D against 2D peak stresses for the can (first 3D run) |
| `scripts/` | the 3D FEA scripts, the gmsh script of the jaw-and-pad mesh and the scripts that build the FreeCAD folder (need our CAD part cache to run; see section 8 and `scripts/README.md`) |
| `freecad/README.md` | how to run the FreeCAD FEM set-up, and FreeCAD's results against this report |
| `freecad/GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and solves the jaw with its pad, both links and the four gear arms for the three side grips, TPU {G} loads |
| `freecad/LOAD_SHEET.md` | every load, support and face of every analysed part and grip, for FreeCAD |
| `freecad/load_sheet.csv`, `freecad/load_sheet.json` | the same loads as a table and as data |
| `freecad/freecad_check.csv` | FreeCAD against this report, per part and grip |

The ParaView package, `Gripper_3D_FEA_ParaView/TPU {G}`, is a separate folder: the whole gripper as meshes for each case, the result fields on the fifteen analysed PETG parts, the two TPU {G} pads and their bonds, stress- and squeeze-coloured GLB files, the four-grade pad comparison, the placed containers and three ParaView scripts. Its README explains how to open them.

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
