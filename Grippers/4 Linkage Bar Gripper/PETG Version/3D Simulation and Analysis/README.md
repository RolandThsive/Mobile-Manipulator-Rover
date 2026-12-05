# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6)

The 3D finite-element study of the gripper holding three containers from the side (a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle), done once for each of three TPU pad grades. It follows on from an earlier 2D study of the kinematics and the drive train.

| Folder | Pads | |
|---|---|---|
| [`TPU 95A/`](TPU%2095A/README.md) | TPU 95A, E = 26 MPa | the stiffest pad: short contact, strains near 10 %, where the linear model is reliable |
| [`TPU 85A/`](TPU%2085A/README.md) | TPU 85A, E = 12 MPa | a contact 1.5 to 1.8 times longer and nearly twice the squeeze, at 15 to 27 % strain |
| [`TPU 60A/`](TPU%2060A/README.md) | TPU 60A, E = 3.6 MPa | the softest pad: a contact 2.5 to 3.1 times longer and 4.5 to 5.3 times the squeeze, at 36 to 78 % strain, far past the range of the linear model: its pad numbers are rough indications only |

Each folder is a complete report on its own: README, figures, data tables, the scripts and the FreeCAD set-up, all for that grade. In each, the jaws' angle and the grip force come from that grade's pad contact, the jaw and its bonded pad are solved as one part with two materials, and every other PETG part (links, gear arms, worm wheels, worm, frame plates) is solved again with that grade's grip. The ParaView files are in `Gripper_3D_FEA_ParaView`, in the same three folders.

## The three grades side by side

Can / oil bottle / Chartreuse, from each folder's report:

| | TPU 95A | TPU 85A | TPU 60A |
|---|---|---|---|
| grip per jaw (N) | 13.1 / 24.4 / 15.6 | 13.0 / 23.9 / 15.5 | 12.6 / 22.5 / 14.9 |
| friction coefficient needed | 0.29 / 0.52 / 0.53 | 0.27 / 0.48 / 0.52 | 0.24 / 0.40 / 0.51 |
| jaws close past first touch (°) | 0.29 / 0.64 / 0.35 | 0.53 / 1.19 / 0.63 | 1.33 / 2.85 / 1.55 |
| pad squeeze at mid-height, 3D (mm) | 0.42 / 0.66 / 0.45 | 0.76 / 1.27 / 0.81 | 1.93 / 3.50 / 2.01 |
| contact length along the pad (mm) | 4.9 / 3.2 / 6.3 | 7.7 / 5.6 / 9.2 | 13.5 / 9.9 / 15.8 |
| peak contact pressure (MPa) | 0.57 / 1.38 / 0.54 | 0.37 / 1.09 / 0.37 | 0.27 / 0.79 / 0.27 |
| largest compressive strain in the pad, 3D (%) | 9 / 13 / 10 | 15 / 27 / 18 | 36 / 78 / 43 |
| jaw: peak von Mises (MPa) | 2.6 / 9.4 / 5.0 | 2.5 / 9.2 / 5.0 | 2.5 / 7.6 / 5.0 |
| bond: largest tension / shear (MPa), oil bottle | 0.51 / 1.37 | 0.46 / 1.29 | 0.37 / 1.05 |
| links: max principal (MPa) | 8.8 / 23.8 / 28.1 | 8.8 / 24.0 / 28.2 | 8.8 / 24.3 / 28.3 |

## What the pad grade changes

- **The PETG parts hardly change.** The motor sets the grip force and the container's weight sets the load across the plates, whatever the pad's stiffness. The links, the most stressed finger parts, reach 28.1 MPa (95A), 28.2 MPa (85A) and 28.3 MPa (60A) max principal with the Chartreuse. Only the jaw's sharp-corner peak at the oil bottle's corner falls with the softer pads: 9.4, 9.2 and 7.6 MPa.
- **Softer pads grip the oil bottle better.** The jaws close further past first touch (0.3 to 0.6° with 95A, 0.5 to 1.2° with 85A, 1.3 to 2.9° with 60A), so the pads lean a little less and touch over a longer length, and less friction is lost to the squeeze-out. At a friction coefficient of 0.5 the oil bottle just slips with 95A (0.52 needed) and holds with 85A (0.48) and 60A (0.40). The Chartreuse needs 0.51 to 0.53 with every grade and stays on the edge.
- **The pads work harder.** Squeeze, contact length and strain grow as the modulus falls, and the peak contact pressure drops. The friction that carries the weight rolls the softer pads further, so the pressure grows toward the top edge of the pad; with 60A the bottles' pads would lift off along their bottom edge.
- **The bond stays lightly loaded.** Its largest tension and shear fall a little as the pad softens (oil bottle, tension / shear: 0.51 / 1.37 MPa with 95A, 0.46 / 1.29 MPa with 85A, 0.37 / 1.05 MPa with 60A). With every grade the peaks sit on the bond's edges at the pad's top and bottom faces, where the slicer leaves no beams.

The 3D models are linear elastic. That is fair for TPU 95A, still a fair guide for TPU 85A on the round containers, and only a rough guide where the strains above pass about 20 %; a slip test and a squeeze test with printed pads (section 7.2 of each report) should decide between the grades.
