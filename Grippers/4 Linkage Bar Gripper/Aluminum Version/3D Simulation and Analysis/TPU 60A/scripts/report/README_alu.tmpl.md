# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6), Aluminium Version, TPU {G} pads

This folder is the 3D finite-element study of the aluminium build of the gripper, `Assembly_GripperV5d6_N20_AluminumSheet.step` (in [`../../CAD/Step Files/Assemblies`](../../CAD/Step%20Files/Assemblies)), with TPU {G} pads. It repeats the study of the 3D-printed build ([`PETG Version`](../../../PETG%20Version/3D%20Simulation%20and%20Analysis/README.md)) with the same containers, the same method and the same scripts, and answers:

1. What happens when the aluminium gripper holds a real container from the side, now that the motor may push up to its stall torque?
2. How far do the TPU pads squeeze, and where do they touch the container?
3. The pads are separate parts that wrap the tips of the jaws and are glued on. How does the load pass from pad to jaw, and how hard is the glue line worked?
4. Which part is the most stressed in 3D, and how far is it from yielding?

> **Status:** an engineering estimate from 3D finite-element analysis (FEA) of three containers held from the side. Nothing has been load-tested yet. **No safety factor is applied anywhere**; the safety factors quoted are the 6061-T6 yield strength divided by the computed stress.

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

The gripper holds three containers from the side, front plate up, so the weight acts along −z. Every designed part is 6061-T6 aluminium, the 60 RPM N20 pushes up to its stall torque of 3.0 kg·cm, and the pads are TPU {G}, glued to the jaws.

| | Can 355 mL | Olive-oil bottle 1 L | Chartreuse 70 cl |
|---|---:|---:|---:|
| grip per jaw (N) | {c.grip:.1f} | {o.grip:.1f} | {h.grip:.1f} |
| friction coefficient needed (TPU gives about 0.5) | {c.mu:.2f} | {o.mu:.2f} | {h.mu:.2f} |
| links: peak von Mises (MPa) / safety factor against yield | {P[Can355_Side][links][0]:.1f} / {D.sf_links[0]:.0f} | {P[OliveOil1L_Side][links][0]:.1f} / {D.sf_links[1]:.0f} | {P[Chartreuse700_Side][links][0]:.1f} / {D.sf_links[2]:.0f} |
| frame plates, at their M3 screws: peak von Mises (MPa) / safety factor | {P[Can355_Side][plates][0]:.1f} / {D.sf_plates[0]:.0f} | {P[OliveOil1L_Side][plates][0]:.1f} / {D.sf_plates[1]:.0f} | {P[Chartreuse700_Side][plates][0]:.1f} / {D.sf_plates[2]:.0f} |
| jaw (aluminium): peak von Mises (MPa) / safety factor | {c.jaw_vm:.1f} / {D.sf_jaw[0]:.0f} | {o.jaw_vm:.1f} / {D.sf_jaw[1]:.0f} | {h.jaw_vm:.1f} / {D.sf_jaw[2]:.0f} |
| pad (TPU {G}): squeeze at mid-height, 3D / 2D plane strain (mm) | {c.sq_mid:.2f} / {c.sq_2d_strain:.2f} | {o.sq_mid:.2f} / {o.sq_2d_strain:.2f} | {h.sq_mid:.2f} / {h.sq_2d_strain:.2f} |
| pad: largest compressive strain, 3D (%) | {c.tpu_e3:.0f} | {o.tpu_e3:.0f} | {h.tpu_e3:.0f} |
| glue line between pad and jaw: largest tension / shear (MPa) | {c.bond_t:.2f} / {c.bond_s:.2f} | {o.bond_t:.2f} / {o.bond_s:.2f} | {h.bond_t:.2f} / {h.bond_s:.2f} |
| PETG Version with TPU {G} pads (2.2 kg·cm): grip per jaw (N) / friction coefficient needed | {qc[grip]:.1f} / {qc[mu]:.2f} | {qo[grip]:.1f} / {qo[mu]:.2f} | {qh[grip]:.1f} / {qh[mu]:.2f} |{X.row_summary_vs95}

The main findings:

{X.summary}

## 2. Load cases

The three containers of the PETG Version's study, held from the side as loads:

| Container | Model | Mass | Held at |
|---|---|---|---|
| US 12 oz can, 355 mL | 211 body, 202 end, double seam, stay-on tab | 0.394 kg | body, Ø66.1, 61 mm up |
| 1 L Marasca olive-oil bottle | square 74.5 mm glass (corners R 13), ROPP 31.5 aluminium cap | 1.495 kg | flats, 74.5, at its centre of gravity |
| Chartreuse 70 cl | Ø82 glass, bar-top cork stopper, capsule | 1.350 kg | body, Ø82, at its centre of gravity |

The ParaView package `Aluminum_Gripper_3D_FEA_ParaView/TPU {G}/containers/` has them placed between the jaws for every case.

**Side grip.** The gripper is horizontal with its front plate up, and the jaws close on the container. The weight acts along −z, across the plates. Each pad carries half of it by friction, and that friction bends the jaws, links and arms out of their plane.

**Where the pads touch.** The linkage is the same as in the PETG Version, and the four-bar is not a parallelogram, so the pads lean as the jaws open: by 13 to 19° at these openings. Two things follow.

- A round container touches a leaning pad where the pad face is tangent to it, and the contact force points at the container's axis. The two pads' forces then push the container toward the jaw tips. The container stays put only if pad friction also holds that, so the total force on each pad is horizontal (along x).
- A flat face cannot touch a leaning pad at its centre. The square bottle touches each pad first with its rounded vertical edge (R 13 mm), near the pad's palm end, and the jaws stop further open than the flat-to-flat width suggests.

The round containers are placed so that they first touch each pad at its centre, the design contact point. The square bottle is centred on the pads.

**Grip force.** In the PETG Version the N20 had to be current-limited to 2.2 kg·cm, because the printed worm's D-bore would crush on the motor shaft at 2.26 kg·cm. An aluminium worm takes the motor's torque easily: its D-bore would start to yield in bearing at about {M.dbore_kgcm:.0f} kg·cm. So here the motor pushes until it stalls, at **3.0 kg·cm**, the stall torque of the 60 RPM N20 (shop listing, section 10). The worm drive is taken with the same friction coefficient as the PETG Version's, 0.25 (efficiency η = 0.336); it turns the motor torque into {M.gear_Nmm:.0f} N·mm on each gear (943 N·mm in the PETG Version) and pushes the worm along its axis with {M.thrust_N:.0f} N. The four-bar statics, applied at the actual contact point, turn the gear torque into the horizontal grip force on each pad. The jaws close past first touch until the squeezed TPU {G} pads push back with that force, so the jaw angle, the contact point and the grip force all follow from the pad grade.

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
| holds with TPU pads (μ ≈ 0.5)? | {D.holds[0]} | {D.holds[1]} | {D.holds[2]} |{X.row_loads_vs95}
| PETG Version, TPU {G}, 2.2 kg·cm: gear angle (°) / grip (N) / friction coefficient | {qc[theta]:.2f} / {qc[grip]:.1f} / {qc[mu]:.2f} | {qo[theta]:.2f} / {qo[grip]:.1f} / {qo[mu]:.2f} | {qh[theta]:.2f} / {qh[grip]:.1f} / {qh[mu]:.2f} |

{X.grip_note}

## 3. Method

### 3.1 Parts and load path

Fifteen aluminium parts (6061-T6) are analysed: both jaws (each with its TPU pad glued on), all four links, all four gear arms, both worm wheels, the worm and both frame plates. Each is meshed with quadratic tetrahedra and solved on its own (scikit-fem, AMG-preconditioned conjugate gradients). The joint forces found on one part are passed on to the next:

1. **Jaw with its pad** (section 3.2). The container presses on the pad face. A first pass holds the jaw like its pins do: radially and axially at the bearing pockets of joint A, and along the link and axially at joint C, free to tilt about the link.
   - That pass splits the out-of-plane load between A and C. Its in-plane joint forces match the four-bar statics to within {D.statics_max:.1f} %.
   - A second pass gives the stress field: every joint force goes on as a distributed load and the jaw floats on a 3-2-1 point support that carries nothing.
2. **Links**, front and back. Each takes half the link force. The jaw's tilting moment at C becomes opposite axial forces in the two links. The E-clips tie the C pin to both links, so each takes half the out-of-plane force. Each link is held fixed at pivot B.
3. **Gear arms**, front and back. Each takes half the joint-A force, plus the jaw's tilting moment as opposite forces and half the out-of-plane force. Each arm is held radially at its hub on the Ø6 axle and fully at its four M2 screws.
4. **Worm wheels.** Each takes the screw forces from both its arms. The tooth in mesh carries the worm's force: the tangential part balances the screw torque, and the separating and axial parts come from the worm geometry. The bore is held radially and axially.
5. **Worm.** It takes the tooth forces of both wheels. The D-bore is fixed to the motor shaft and the 688 journal is held radially.
6. **Frame plates.** The loads on the axle and the pivot rod go to the 626 and 625 bearing pockets in proportion to their position along the rod. The worm's reaction goes into the motor-holder and spacer screws. Each plate is held at its six M3 screws into the motor cover.

As in the PETG Version, the parts after the jaw take the joint forces of the earlier jaw model, in which the pad force went straight onto the pad seat. {X.link_drop}

### 3.2 The jaw and its glued pad

**The pad.** A TPU pad cannot be printed onto an aluminium jaw, so in this version the pad is a part of its own: it slides over the tip of the jaw's finger like a glove and is glued on (figure 5, section 4.4). Its working part, with the 11 cells behind the 1.6 mm skin, has the same section as the PETG Version's pad, but the pad now also covers the finger's top and bottom faces with 2 mm flanges, so it is 13 mm tall instead of 9 mm and its face is 806 mm² instead of 558 mm². The cells run through the full 13 mm.

**Model.** The jaw and its pad are meshed together as one part with two materials (gmsh, OpenCASCADE fragments of the jaw and pad solids of the assembly), so the mesh is continuous across the interface and the two materials share their nodes there. That is a perfect glue line over the whole contact between pad and jaw, {c.bond_area:.0f} mm²: the finger's front wall ({D.glue_area[front]:.0f} mm²), where the working part sits, its back wall ({D.glue_area[back]:.0f} mm²), its rounded end ({D.glue_area[tip]:.0f} mm²) and its top and bottom faces under the flanges ({D.glue_area[flanges]:.0f} mm²). The PETG Version's printed bond covered the first three, 953 mm². The pad's outer top and bottom faces are free. The glue layer itself is not modelled: it is thin, and stiffer than the TPU.

| | |
|---|---|
| mesh | gmsh, {M.tets} tetrahedra: {M.tets_jaw} in the jaw, {M.tets_pad} in the pad. 0.45 mm in the pad's skin and 0.6 mm in its ribs where the containers touch, 1.1 mm in the rest of the pad, 0.8 mm at the pin pockets, up to 2.5 mm in the jaw (`scripts/jawpad_alu.geo`) |
| elements | quadratic tetrahedra, {M.dofs} unknowns |
| aluminium 6061-T6 (jaw) | E = 68 900 MPa, ν = 0.33 |
| TPU {G} (pad) | E = {E:.2f} MPa, ν = 0.47 (section 3.3) |

**Loads.** The container's contact with the pad comes from the pad contact model of section 3.3, solved with TPU {G}: the pressure along the pad face, the in-plane friction that keeps the container from being squeezed out, and the vertical friction that carries the weight, both in proportion to the pressure. These act on the pad's outer face, over its full 13 mm height. {X.corr_text} The joint loads and the two passes are those of section 3.1.

**Pressure over the pad's height.** The contact model gives the pressure along the pad, the same at every height. In 3D, the friction that carries the weight bends the pad's working part downward, and the face tilts: with an even pressure, the bottom edge of the contact squeezes in {c.tilt_even_mm:.2f} mm (can), {o.tilt_even_mm:.2f} mm (oil bottle) and {h.tilt_even_mm:.2f} mm (Chartreuse) more than the top edge. A rigid, upright container cannot follow that tilt, so the pressure grows toward the top edge until the face stays straight. A second solve, with a pressure that grows linearly from the bottom edge to the top edge and has no net force, gives that gradient by superposition. The stress pass uses the pressure p(y)·(1 + a·(z − 23)/6.5) with a = {c.a:.2f} (can), {o.a:.2f} (oil bottle) and {h.a:.2f} (Chartreuse): at the top edge the pressure is {D.top_pct[0]:.0f}, {D.top_pct[1]:.0f} and {D.top_pct[2]:.0f} % above its mean, at the bottom edge as much below. The contact force's line of action moves up by {c.shift:.1f}, {o.shift:.1f} and {h.shift:.1f} mm, which changes the jaw's tilting moments at its pins (section 4.2). {X.gradient_note}

**What comes out:**

- stresses in the jaw (aluminium) and in the pad (TPU), each averaged over its own elements at the nodes, so the two materials are not mixed at the interface;
- the pad's **squeeze**: its displacement toward the jaw relative to the glued interface, after the interface's best-fit rigid motion is taken out;
- the **glue-line stresses**: the normal (tension positive) and shear stress the pad passes to the jaw across the interface, from the stresses in the TPU next to it;
- how far the interface departs from a rigid motion, which checks the rigid-jaw assumption of the contact model.

TPU {G} is solved with both passes and with the pressure gradient. {X.grades_para}

### 3.3 TPU pad contact (2D section model)

The pad's working part is a prism: its section, with the cells and ribs, is the same through the full 13 mm height. A container standing upright touches it along lines parallel to z. So the contact is found on the pad's 2D mid-section, carrying the force of the full 13 mm face:

- in plane: quadratic triangles, plane strain. Plane stress, the soft limit, is solved too;
- out of plane: anti-plane shear for the friction that carries the weight;
- the pad is held where it is glued to the jaw, and the jaw and the container are rigid in this step. The 3D model checks the rigid jaw: where the jaw holds the pad, it departs from a rigid motion by at most {D.nonrigid_max:.3f} mm, {D.nonrigid_pct_max:.1f} % of the pad's squeeze or less. It also adds what the section cannot show: in the 2 mm flanges at the top and bottom, the working part is held by the flange instead of directly by the jaw's front wall.

The jaw closes past first touch until the horizontal pad force equals the grip force at the contact point. The contact is solved exactly: an active set of contact nodes, with the jaw angle as an extra unknown. The friction the container needs is spread over the contact in proportion to the pressure. Four TPU grades are compared, as in the PETG Version:

| Grade | E (MPa) | Source |
|---|---:|---|
| 95A | 26.0 | Ultimaker TPU 95A data sheet, ASTM D638. Other brands list 9 to 67 MPa. |
| 85A | 12.0 | 3DXFLEX TPU 85A and AzureFilm Flexible 85A data sheets, ASTM D638. BASF Ultrafuse 85A lists 20 to 27 MPa (ISO 527). |
| 80A | 9.35 | Gent's relation from the Shore A hardness. No filament data sheet found gives a modulus for 80A. |
| 60A | 3.61 | Gent's relation from the Shore A hardness. |

Poisson's ratio is taken as 0.47 for all four grades. In this folder the pads are TPU {G}: the structural parts and the ParaView scenes use its contact.

### 3.4 Simplifications

- The left jaw, left pad and left links carry the mirror image of the right-side result. The left gear arms and left worm wheel have their own meshes and solves.
- The frame plates are meshed whole: flat 6 mm plates with a 1 mm boss ring round each 626 pocket.
- The analysis is static at 1 g, with no shocks and no gripper self-weight.
- Aluminium is linear elastic. Every part except the worm's sharp neck corner stays far below yield (section 4.1), where that is exact.
- {X.linear_note}
- The contact is found with a rigid jaw (section 3.3), and its tractions are then put on the glued 3D model. This one-way coupling holds because the jaw stays close to rigid where it holds the pad: an aluminium jaw is 34 times stiffer than a PETG one.

## 4. Results

### 4.1 The gripper holding the three containers

![Gripper holding the three containers from the side, 3D FEA](pictures/01_fea3d_container_cases.png)

**Figure 1.** The gripper holding each container from the side, with TPU {G} pads.

- Colour is von Mises stress in the aluminium parts, on one 0–{M.vm_scale:.0f} MPa scale for all three panels.
- The aluminium shapes are drawn {M.k_text} times larger than the computed deformation. The pads, in their CAD colour, move with their jaws (their squeeze is in section 4.3). The containers are drawn faint.
- The front frame plate and its hardware are hidden so the links, arms and wheels can be seen.
- The worm's neck corner, at {D.worm_txt} MPa, is out of sight in this view.
- Each title gives the highest von Mises stress in the jaws, links and gear arms, and the pad friction coefficient that the case needs.

**Peak stresses.** Each cell gives von Mises / max principal stress in MPa, the highest over every part of the group, from [`data/fea3d_results_by_case.csv`](data/fea3d_results_by_case.csv).

| Part group | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaws (with their glued pads) | {P[Can355_Side][jaws][0]:.1f} / {P[Can355_Side][jaws][1]:.1f} | {P[OliveOil1L_Side][jaws][0]:.1f} / {P[OliveOil1L_Side][jaws][1]:.1f} | {P[Chartreuse700_Side][jaws][0]:.1f} / {P[Chartreuse700_Side][jaws][1]:.1f} |
| links | {P[Can355_Side][links][0]:.1f} / {P[Can355_Side][links][1]:.1f} | {P[OliveOil1L_Side][links][0]:.1f} / {P[OliveOil1L_Side][links][1]:.1f} | {P[Chartreuse700_Side][links][0]:.1f} / {P[Chartreuse700_Side][links][1]:.1f} |
| gear arms | {P[Can355_Side][arms][0]:.1f} / {P[Can355_Side][arms][1]:.1f} | {P[OliveOil1L_Side][arms][0]:.1f} / {P[OliveOil1L_Side][arms][1]:.1f} | {P[Chartreuse700_Side][arms][0]:.1f} / {P[Chartreuse700_Side][arms][1]:.1f} |
| worm wheels | {P[Can355_Side][wheels][0]:.1f} / {P[Can355_Side][wheels][1]:.1f} | {P[OliveOil1L_Side][wheels][0]:.1f} / {P[OliveOil1L_Side][wheels][1]:.1f} | {P[Chartreuse700_Side][wheels][0]:.1f} / {P[Chartreuse700_Side][wheels][1]:.1f} |
| worm (neck corner) | {P[Can355_Side][worm][0]:.1f} / {P[Can355_Side][worm][1]:.1f} | {P[OliveOil1L_Side][worm][0]:.1f} / {P[OliveOil1L_Side][worm][1]:.1f} | {P[Chartreuse700_Side][worm][0]:.1f} / {P[Chartreuse700_Side][worm][1]:.1f} |
| frame plates (at their screws) | {P[Can355_Side][plates][0]:.1f} / {P[Can355_Side][plates][1]:.1f} | {P[OliveOil1L_Side][plates][0]:.1f} / {P[OliveOil1L_Side][plates][1]:.1f} | {P[Chartreuse700_Side][plates][0]:.1f} / {P[Chartreuse700_Side][plates][1]:.1f} |
| TPU {G} pads (von Mises only) | {P[Can355_Side][pads]:.1f} | {P[OliveOil1L_Side][pads]:.1f} | {P[Chartreuse700_Side][pads]:.1f} |
| lowest safety factor against yield, every part but the worm | {D.sf_min[0]:.0f} | {D.sf_min[1]:.0f} | {D.sf_min[2]:.0f} |

{X.peak_note}

What the 3D analysis shows:

{X.overview}

### 4.2 The jaw and its glued pad

![The right jaw with its glued TPU pad, cut just above the jaw's bottom face and at mid-height](pictures/02_jaw_pad_bonded.png)

**Figure 2.** The right jaw with its glued TPU {G} pad, cut through just above the jaw's bottom face, under the pad's bottom flange (left), and at mid-height (right), for each container.

- Colour: von Mises stress, on a 0–{M.jaw_scale:.0f} MPa scale in the jaw (aluminium) and a 0–{M.pad_scale:.0f} MPa scale in the pad (TPU), each averaged over its own elements so that the two materials are not mixed at the glue line.
- The pad face is at x = 0, at the bottom of each panel, and the container presses on it from below. The horizontal axis runs from the palm end of the pad (0) to its tip.
- Grey dots: the container's outline at the jaws' final angle. The panels show only the part of the jaw that holds the pad.

**How the load gets into the jaw.** The container presses on the pad's 1.6 mm skin. The ribs right behind the contact carry the pressure to the finger's front wall, and the glue passes it into the jaw (figure 6). From there the jaw carries it to its pins.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv), TPU {G}, stress pass with the pressure gradient over the height:

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| jaw: peak von Mises / max principal (MPa) | {c.jaw_vm:.2f} / {c.jaw_s1:.2f} | {o.jaw_vm:.2f} / {o.jaw_s1:.2f} | {h.jaw_vm:.2f} / {h.jaw_s1:.2f} |
| where | {D.where_c} | {D.where_o} | {D.where_h} |
| jaw, 2 mm or more from the pin seats and 1 mm or more from the glue line's edges: von Mises / max principal (MPa) | {c.vm_far_edge:.2f} / {c.s1_far_edge:.2f} | {o.vm_far_edge:.2f} / {o.s1_far_edge:.2f} | {h.vm_far_edge:.2f} / {h.s1_far_edge:.2f} |
| jaw: safety factor against yield, at the peak | {D.sf_jaw[0]:.0f} | {D.sf_jaw[1]:.0f} | {D.sf_jaw[2]:.0f} |
| jaw: largest displacement relative to the pin pockets (mm) | {c.disp:.4f} | {o.disp:.4f} | {h.disp:.4f} |
| earlier jaw model at the same grip (pad force on the seat): von Mises / max principal (MPa), displacement (mm) | {c.old_vm:.2f} / {c.old_s1:.2f}, {c.old_disp:.4f} | {o.old_vm:.2f} / {o.old_s1:.2f}, {o.old_disp:.4f} | {h.old_vm:.2f} / {h.old_s1:.2f}, {h.old_disp:.4f} |{X.row_jaw_vs95}
| PETG Version, TPU {G}: jaw peak von Mises (MPa) / displacement (mm) | {qc[petg_vm]:.2f} / {qc[disp]:.3f} | {qo[petg_vm]:.2f} / {qo[disp]:.3f} | {qh[petg_vm]:.2f} / {qh[disp]:.3f} |
| pad: peak von Mises (MPa) / largest compressive strain (%) | {c.tpu_vm:.2f} / {c.tpu_e3:.1f} | {o.tpu_vm:.2f} / {o.tpu_e3:.1f} | {h.tpu_vm:.2f} / {h.tpu_e3:.1f} |
| same with an even pressure over the height: jaw peak von Mises (MPa) / pad strain (%) | {c.even_vm:.2f} / {c.tpu_e3_even:.1f} | {o.even_vm:.2f} / {o.tpu_e3_even:.1f} | {h.even_vm:.2f} / {h.tpu_e3_even:.1f} |

What the table shows:

{X.jaw}

**Joint forces.** From [`data/jaw_joint_forces.csv`](data/jaw_joint_forces.csv), first pass (pins held), in the jaw's own frame:

| | model | in-plane force at A / C (N) | out-of-plane force at A / C (N) | tilting moment at A / C (N·mm) |
|---|---|---:|---:|---:|
| Can | earlier | {c.joints.earlier.A_inplane:.2f} / {c.joints.earlier.C_inplane:.2f} | {c.joints.earlier.A_z:.2f} / {c.joints.earlier.C_z:.2f} | {c.joints.earlier.MA:.1f} / {c.joints.earlier.MC:.1f} |
| | glued, even pressure | {c.joints.even.A_inplane:.2f} / {c.joints.even.C_inplane:.2f} | {c.joints.even.A_z:.2f} / {c.joints.even.C_z:.2f} | {c.joints.even.MA:.1f} / {c.joints.even.MC:.1f} |
| | **glued, pressure gradient** | {c.joints.gradient.A_inplane:.2f} / {c.joints.gradient.C_inplane:.2f} | {c.joints.gradient.A_z:.2f} / {c.joints.gradient.C_z:.2f} | {c.joints.gradient.MA:.1f} / {c.joints.gradient.MC:.1f} |
| Oil bottle | earlier | {o.joints.earlier.A_inplane:.2f} / {o.joints.earlier.C_inplane:.2f} | {o.joints.earlier.A_z:.2f} / {o.joints.earlier.C_z:.2f} | {o.joints.earlier.MA:.1f} / {o.joints.earlier.MC:.1f} |
| | glued, even pressure | {o.joints.even.A_inplane:.2f} / {o.joints.even.C_inplane:.2f} | {o.joints.even.A_z:.2f} / {o.joints.even.C_z:.2f} | {o.joints.even.MA:.1f} / {o.joints.even.MC:.1f} |
| | **glued, pressure gradient** | {o.joints.gradient.A_inplane:.2f} / {o.joints.gradient.C_inplane:.2f} | {o.joints.gradient.A_z:.2f} / {o.joints.gradient.C_z:.2f} | {o.joints.gradient.MA:.1f} / {o.joints.gradient.MC:.1f} |
| Chartreuse | earlier | {h.joints.earlier.A_inplane:.2f} / {h.joints.earlier.C_inplane:.2f} | {h.joints.earlier.A_z:.2f} / {h.joints.earlier.C_z:.2f} | {h.joints.earlier.MA:.1f} / {h.joints.earlier.MC:.1f} |
| | glued, even pressure | {h.joints.even.A_inplane:.2f} / {h.joints.even.C_inplane:.2f} | {h.joints.even.A_z:.2f} / {h.joints.even.C_z:.2f} | {h.joints.even.MA:.1f} / {h.joints.even.MC:.1f} |
| | **glued, pressure gradient** | {h.joints.gradient.A_inplane:.2f} / {h.joints.gradient.C_inplane:.2f} | {h.joints.gradient.A_z:.2f} / {h.joints.gradient.C_z:.2f} | {h.joints.gradient.MA:.1f} / {h.joints.gradient.MC:.1f} |

{X.joints}

### 4.3 TPU pad squeeze

![Pad squeeze and contact pressure along the pad](pictures/03_pad_squeeze_profiles.png)

**Figure 3.** How far each container squeezes the pad (top row) and the pressure it puts on the pad face (bottom row), along the pad, for the four TPU grades.

- Solid lines: the 2D section model, plane strain. The shaded band runs to the plane-stress model, the soft limit.
- Black dashed line: the glued 3D model of the jaw and pad with TPU {G}, at the pad's mid-height (z = 23 mm).
- The dotted line is the pad centre, where the round containers first touch. The square bottle touches near the palm end of the pad (0 mm).
- Pressure is per unit area of pad face; the pad face is 13 mm tall.

![Pad sections squeezed against the containers](pictures/04_pad_squeeze_sections.png)

**Figure 4.** The pad section squeezed against each container (2D section model), at true scale, for the stiffest grade (95A, left) and the softest (60A, right). TPU 85A and 80A lie between them.

- Black: the squeezed pad outline. Grey dashes: the pad before it is squeezed. Blue: the container at the jaws' final angle, in the jaw's own frame.
- Colour: the largest compressive strain, on a separate scale for each grade.

**Results.** From [`data/fea3d_pad_squeeze.csv`](data/fea3d_pad_squeeze.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| squeeze, 2D plane strain, 95A / 85A / 80A / 60A (mm) | {D.T2[Can355_Side][95A][max_squeeze_mm]:.2f} / {D.T2[Can355_Side][85A][max_squeeze_mm]:.2f} / {D.T2[Can355_Side][80A][max_squeeze_mm]:.2f} / {D.T2[Can355_Side][60A][max_squeeze_mm]:.2f} | {D.T2[OliveOil1L_Side][95A][max_squeeze_mm]:.2f} / {D.T2[OliveOil1L_Side][85A][max_squeeze_mm]:.2f} / {D.T2[OliveOil1L_Side][80A][max_squeeze_mm]:.2f} / {D.T2[OliveOil1L_Side][60A][max_squeeze_mm]:.2f} | {D.T2[Chartreuse700_Side][95A][max_squeeze_mm]:.2f} / {D.T2[Chartreuse700_Side][85A][max_squeeze_mm]:.2f} / {D.T2[Chartreuse700_Side][80A][max_squeeze_mm]:.2f} / {D.T2[Chartreuse700_Side][60A][max_squeeze_mm]:.2f} |
| squeeze, 2D plane stress, {G} (mm) | {c.sq_2d_stress:.2f} | {o.sq_2d_stress:.2f} | {h.sq_2d_stress:.2f} |
| **squeeze, 3D glued, mid-height, {G} (mm)** | **{c.sq_mid:.2f}** | **{o.sq_mid:.2f}** | **{h.sq_mid:.2f}** |{X.row_sq_vs95}
| PETG Version, TPU {G}: squeeze, 3D, mid-height (mm) / contact length (mm) | {qc[sq_mid]:.2f} / {qc[contact_len]:.1f} | {qo[sq_mid]:.2f} / {qo[contact_len]:.1f} | {qh[sq_mid]:.2f} / {qh[contact_len]:.1f} |
| contact length along the pad, {G} (mm) | {c.contact_len:.1f} | {o.contact_len:.1f} | {h.contact_len:.1f} |
| peak contact pressure, {G} (MPa) | {c.peak_p:.2f} | {o.peak_p:.2f} | {h.peak_p:.2f} |
| largest compressive strain, 2D, 95A / 85A / 80A / 60A (%) | {D.T2[Can355_Side][95A][strain_compression_max_pct]:.0f} / {D.T2[Can355_Side][85A][strain_compression_max_pct]:.0f} / {D.T2[Can355_Side][80A][strain_compression_max_pct]:.0f} / {D.T2[Can355_Side][60A][strain_compression_max_pct]:.0f} | {D.T2[OliveOil1L_Side][95A][strain_compression_max_pct]:.0f} / {D.T2[OliveOil1L_Side][85A][strain_compression_max_pct]:.0f} / {D.T2[OliveOil1L_Side][80A][strain_compression_max_pct]:.0f} / {D.T2[OliveOil1L_Side][60A][strain_compression_max_pct]:.0f} | {D.T2[Chartreuse700_Side][95A][strain_compression_max_pct]:.0f} / {D.T2[Chartreuse700_Side][85A][strain_compression_max_pct]:.0f} / {D.T2[Chartreuse700_Side][80A][strain_compression_max_pct]:.0f} / {D.T2[Chartreuse700_Side][60A][strain_compression_max_pct]:.0f} |
| largest compressive strain, 3D glued, {G} (%) | {c.tpu_e3:.0f} | {o.tpu_e3:.0f} | {h.tpu_e3:.0f} |
| pressure over the height, {G}: top edge / bottom edge, against the mean | +{D.top_pct[0]:.0f} % / −{D.top_pct[0]:.0f} % | +{D.top_pct[1]:.0f} % / −{D.top_pct[1]:.0f} % | +{D.top_pct[2]:.0f} % / −{D.top_pct[2]:.0f} % |
| jaws close past first touch, {G} (°) | {c.closing:.2f} | {o.closing:.2f} | {h.closing:.2f} |
| friction coefficient needed, {G} | {c.mu:.2f} | {o.mu:.2f} | {h.mu:.2f} |

What the pad models show:

{X.squeeze}

### 4.4 The glue line between pad and jaw

![The wrap-around TPU pad on the jaw's finger, and where it is glued](pictures/05_pad_wraparound_glue.png)

**Figure 5.** How the pad sits on the jaw's finger, and where it is glued (red), from the mesh of section 3.2.

- a: a cut along the pad at mid-height. The working part with its 11 cells lies between the pad face (x = 0) and the finger's front wall; a thin back wall runs along the finger's other side, and the two meet round the finger's end.
- b: a cut through the pad's bottom flange, which covers the finger's bottom face. The top flange is the same.
- c: a cut across the pad at its centre: the pad wraps the finger on all four sides, and the cells run through its full height.

![Glue-line stresses along the pad](pictures/06_bond_stresses.png)

**Figure 6.** The stresses the pad passes to the jaw across the glue line, along the pad, TPU {G} (stress pass with the pressure gradient over the height).

- Top row: normal stress, tension (pulling the pad off the jaw) in red, compression in blue. Bottom row: shear along the glue line.
- Each line is the largest value at that position along the pad, over the face it names: the finger's front wall (solid), where the pad's working part is glued; its back wall (dashed); its rounded end (dotted); and its top and bottom faces, under the flanges (dash-dot).
- Grey band: where the container touches the pad. The vertical scales differ between the containers.

From [`data/jaw_pad_bonded.csv`](data/jaw_pad_bonded.csv):

| | Can | Oil bottle | Chartreuse |
|---|---:|---:|---:|
| glued area (mm²) | {c.bond_area:.0f} | {o.bond_area:.0f} | {h.bond_area:.0f} |
| largest tension across the glue line (MPa) | {c.bond_t:.2f} | {o.bond_t:.2f} | {h.bond_t:.2f} |
| largest shear along the glue line (MPa) | {c.bond_s:.2f} | {o.bond_s:.2f} | {h.bond_s:.2f} |
| largest compression (MPa) | {c.bond_c:.2f} | {o.bond_c:.2f} | {h.bond_c:.2f} |
| 99 % of the glued area stays below: tension / shear (MPa) | {c.bond_t99:.2f} / {c.bond_s99:.2f} | {o.bond_t99:.2f} / {o.bond_s99:.2f} | {h.bond_t99:.2f} / {h.bond_s99:.2f} |
| same with an even pressure over the height: largest tension / shear (MPa) | {c.bond_t_even:.2f} / {c.bond_s_even:.2f} | {o.bond_t_even:.2f} / {o.bond_s_even:.2f} | {h.bond_t_even:.2f} / {h.bond_s_even:.2f} |{X.row_bond_vs95}
| PETG Version, TPU {G}, printed bond: largest tension / shear (MPa) | {qc[bond_t]:.2f} / {qc[bond_s]:.2f} | {qo[bond_t]:.2f} / {qo[bond_s]:.2f} | {qh[bond_t]:.2f} / {qh[bond_s]:.2f} |

What the glue line carries:

{X.bond}

## 5. Checks

- **Solver.** A 3D plate with a hole gives a stress concentration of 3.08, against 3.03 from theory for that plate (Heywood).
- **Statics.** The glued model's in-plane joint forces at A and C match the four-bar statics within {D.statics_max:.1f} %.
- **Loads on the pad.** {X.corr_check} In the stress pass the applied loads balance: the three point supports that stop the jaw floating carry at most {D.point_txt} N.
- **Pad contact.** Every 2D pad solve converged with all contact nodes in compression and no node of the pad face inside the container. The horizontal pad force matches the motor's grip force at the converged contact point to 0.02 %.
- **Rigid jaw in the contact model.** The 2D contact model holds the pad on a rigid jaw. In the glued 3D model the glued faces move away from a rigid motion by at most {c.nonrigid:.4f} mm (can), {o.nonrigid:.4f} mm (oil bottle) and {h.nonrigid:.4f} mm (Chartreuse), {D.nonrigid_pct_max:.1f} % of the squeeze or less, so the rigid jaw is a fair simplification.
- **Pressure over the height.** With the pressure even over the pad's height, the face of the pad tilts: its squeeze differs by {c.tilt_even_mm:.2f} mm (can), {o.tilt_even_mm:.2f} mm (oil bottle) and {h.tilt_even_mm:.2f} mm (Chartreuse) between its bottom and top edges. {X.tilt_check}
- **Mesh.** {X.mesh_note}

{X.freecad}

## 6. Design findings and recommendations

{X.findings}

## 7. Limitations and what to check next

### 7.1 Limitations

- **Joints are idealised.** Pins act as rigid supports (first pass) or distributed loads (stress pass), the links are clamped at pivot B, and each frame plate is analysed on its own. Screw preload is not modelled.
- **Aluminium is linear elastic and isotropic.** That is exact below yield, where every part but the worm's neck corner stays. The grade is taken as 6061-T6 for every designed part; a softer alloy or temper (5052 sheet, 6061-T4) yields at a half to two-thirds of 276 MPa, which the margins here still cover.
- **Static strength only**, at 1 g. No fatigue, impact or wear, no gripper self-weight. Aluminium has no fatigue limit: 6061-T6 keeps 96.5 MPa for 5 × 10⁸ cycles in the data sheet's rotating-beam test, so every part but the worm's neck corner is far inside it.
- **TPU pads.** {X.tpu_limit}
- **Contact.** The contact is found on the pad's 2D section, with a rigid jaw and a rigid container, and the friction spread in proportion to the pressure; every grade is given the same friction coefficient (0.5). The 3D model takes that pressure along the pad and adds a linear gradient over the height that keeps the face straight. {X.contact_limit}
- **The glue line.** The pad and the jaw are perfectly bonded over their whole CAD interface. The glue layer, its thickness and its strength, which depend on the adhesive and on how the surfaces are prepared, are not modelled; the glue-line stresses are compared with an adhesive data sheet and with the TPU's own yield stress. Gaps where the glue does not reach would raise the stresses elsewhere.
- **Sharp corners.** The glue line's edges and the inner corners of the jaw and pad are sharp in the CAD, so their peak stresses grow with mesh refinement. Values a millimetre away are given beside them.
- **Mesh.** The jaw-and-pad model has {M.dofs_k:.0f} 000 unknowns, as many as the memory here allowed for the taller pad, with slightly coarser elements in the pad than the PETG Version's. The PETG Version's mesh study (TPU 95A) suggests the squeeze is probably 5 to 10 % below its converged value; the joint forces changed by less than 1 % between its meshes.
- **Downstream parts.** The links, gear arms, worm wheels, worm and frame plates take the joint forces of the earlier jaw model at the TPU {G} grip (section 4.2).
- **Worm-drive friction.** The worm drive is taken at a friction coefficient of 0.25 (efficiency 0.336), as in the PETG Version. Aluminium on aluminium is about 0.3 when greased and above 1 when clean and dry (section 6), so the real grip force depends on how the worm is finished and lubricated.

### 7.2 Simple physical tests

- **Payload test.** Increase the payload until it slips, at a few openings, held from the side. Measure the grip force at the same time (a thin load cell between the pads). Together they give the real pad friction coefficient and the real grip, which decide whether the bottles hold.
- **Grip-force test.** With the motor at stall, measure the grip force between the pads at one opening. It checks the worm drive's efficiency, which sets every load in this report.
- **Pad squeeze test.** Press a pad against a can with a known force and measure how far it squeezes. That calibrates the TPU modulus behind section 4.3.
- **Peel and shear test of the glued pad.** Glue a pad onto an aluminium strip as in production, and pull it off (peel) and along (shear) while measuring the force. Compare with the glue-line stresses of section 4.4.
- **Creep test.** Measure how much grip a held object loses over a few hours: TPU pads relax under a sustained squeeze.

## 8. How to reproduce

The scripts in [`scripts/`](scripts) are the exact ones behind this report and the ParaView package, the same for every pad grade, and the same as the PETG Version's with the aluminium settings in `fea_setup.py`. They need our CAD workspace to run as they stand: the parts of `Assembly_GripperV5d6_N20_AluminumSheet.step` cached as one BREP file per part with an `index.json`, and the motion library that poses the parts at any gear angle.

Order of a full run for TPU {G} (each step a fresh Python process, with `GRIP_GRADE={G}` and `FEA3D_CACHE` set to this grade's result folder; `scripts/README.md` lists the variables):

1. `fea_pad.py`: the pad contact for the three side grips and four TPU grades (2D section model, about 10 minutes).
2. `run_parts.py {G}`: the per-part solves of the earlier jaw model, the links, gear arms, worm wheels, worm and frame plates at the TPU {G} grip (about 35 minutes; `STEPS=` runs a subset).
3. gmsh on `jawpad_alu.geo` (the jaw and pad BREP files next to it), then `run_grade.py {G}`: the jaw with its glued pad, the first pass, the stress pass with even pressure, the pressure ramp and the stress pass with the gradient that keeps the pad face straight (about 50 minutes on 2 cores, with 6 GB of memory).
4. `post_jawpad.py` (with `GRIP_SA3` set to this folder): the tables in `data/`. `run_export_jawpad.py` (with `GRIP_PKG` set too): the ParaView package and the renders of figure 1. `report_numbers.py` reads the numbers this report quotes.

Tested with Python 3.13, CadQuery 2.8 (OCP 7.9), gmsh 4.15, scikit-fem 12.0, TetGen 0.8, triangle 20250106, pyamg 5.4, trimesh 5.2, meshio 5.3 and VTK 9.6.

**FreeCAD FEM:** run `freecad/GripperV5d6_FEM.FCMacro` in FreeCAD 1.0 or newer to rebuild the jaw (with its pad), link and gear-arm analyses in FreeCAD with the TPU {G} loads; see [`freecad/README.md`](freecad/README.md). It needs only the STEP files in `../../CAD/Step Files`.

## 9. Files in this folder

| Path | What it is |
|---|---|
| `README.md` | this report |
| `pictures/01_fea3d_container_cases.png` | the gripper holding a can and two bottles from the side, stress colours, TPU {G} pads |
| `pictures/02_jaw_pad_bonded.png` | the right jaw with its glued TPU {G} pad: stress in both materials |
| `pictures/03_pad_squeeze_profiles.png` | TPU pad squeeze and contact pressure along the pad, four grades in 2D and TPU {G} in 3D |
| `pictures/04_pad_squeeze_sections.png` | TPU pad section squeezed against each container, 95A and 60A (2D) |
| `pictures/05_pad_wraparound_glue.png` | how the wrap-around pad sits on the jaw's finger, and where it is glued |
| `pictures/06_bond_stresses.png` | the stresses the TPU {G} pad passes to the jaw across the glue line |
| `data/fea3d_load_cases.csv` | the three side-grip load cases with TPU {G} pads: contact point, jaw angle, grip force, friction needed, joint forces |
| `data/fea3d_results_by_case.csv` | peak stresses, safety factor against yield and displacement of every analysed part, per case |
| `data/jaw_pad_bonded.csv` | the jaw with its glued TPU {G} pad: jaw and pad stresses, squeeze, glue-line stresses, per case and pass |
| `data/jaw_joint_forces.csv` | the jaw's joint forces and moments, glued pad against the earlier model, and the four-bar statics |
| `data/fea3d_pad_squeeze.csv` | pad squeeze, contact length, pressure and strain per case and grade: 2D section model (plane strain and plane stress) and the glued 3D model where it was run |
| `scripts/` | the 3D FEA scripts, the gmsh script of the jaw-and-pad mesh and the scripts that build the FreeCAD folder (need our CAD part cache to run; see section 8 and `scripts/README.md`) |
| `freecad/README.md` | how to run the FreeCAD FEM set-up, and FreeCAD's results against this report |
| `freecad/GripperV5d6_FEM.FCMacro` | FreeCAD macro: builds, meshes and solves the jaw with its pad, both links and the four gear arms for the three side grips, TPU {G} loads |
| `freecad/LOAD_SHEET.md` | every load, support and face of every analysed part and grip, for FreeCAD |
| `freecad/load_sheet.csv`, `freecad/load_sheet.json` | the same loads as a table and as data |
| `freecad/freecad_check.csv` | FreeCAD against this report, per part and grip |

The ParaView package, `Aluminum_Gripper_3D_FEA_ParaView/TPU {G}`, is a separate folder: the whole gripper as meshes for each case, the result fields on the fifteen analysed aluminium parts, the two TPU {G} pads and their glue lines, stress- and squeeze-coloured GLB files, the four-grade pad comparison, the placed containers and three ParaView scripts. Its README explains how to open them.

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
