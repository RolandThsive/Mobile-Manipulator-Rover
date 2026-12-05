# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6), Aluminium Version

The 3D finite-element study of the aluminium build of the gripper holding three containers from the side (a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle), done once for each of three TPU pad grades. It repeats the [PETG Version's study](../../PETG%20Version/3D%20Simulation%20and%20Analysis/README.md) with the same containers, method and scripts. What changes: every designed part is 6061-T6 aluminium, the N20 pushes up to its 3.0 kg·cm stall torque (the PETG Version's printed worm limited it to 2.2 kg·cm), and the pads wrap the tips of the jaws and are glued on instead of being printed onto them.

| Folder | Pads | |
|---|---|---|
| [`TPU 95A/`](TPU%2095A/README.md) | TPU 95A, E = 26 MPa | the stiffest pad: short contact, strains of 8 to 9 %, where the linear model is reliable |
| [`TPU 85A/`](TPU%2085A/README.md) | TPU 85A, E = 12 MPa | a contact 1.5 to 1.9 times longer and 1.8 to 1.9 times the squeeze of 95A, at 14 to 18 % strain |
| [`TPU 60A/`](TPU%2060A/README.md) | TPU 60A, E = 3.6 MPa | a contact 2.5 to 3.3 times longer and 4.5 to 5.4 times the squeeze of 95A, at 32 to 48 % strain, far past the range of the linear model: its pad numbers are rough indications only |

Each folder is a complete report on its own: README, figures, data tables, the scripts and the FreeCAD set-up, all for that grade. In each, the jaws' angle and the grip force come from that grade's pad contact, the jaw and its glued pad are solved as one part with two materials, and every other aluminium part (links, gear arms, worm wheels, worm, frame plates) is solved again with that grade's grip. The ParaView files are in `Aluminum_Gripper_3D_FEA_ParaView`, in the same three folders.

## The three grades side by side

Can / oil bottle / Chartreuse, from each folder's report:

| | TPU 95A | TPU 85A | TPU 60A |
|---|---|---|---|
| grip per jaw (N) | 17.9 / 33.4 / 21.3 | 17.7 / 32.7 / 21.1 | 17.2 / 30.8 / 20.4 |
| friction coefficient needed | 0.27 / 0.47 / 0.44 | 0.25 / 0.44 / 0.43 | 0.22 / 0.33 / 0.41 |
| jaws close past first touch (°) | 0.28 / 0.60 / 0.33 | 0.51 / 1.14 / 0.60 | 1.28 / 2.75 / 1.49 |
| pad squeeze at mid-height, 3D (mm) | 0.39 / 0.63 / 0.42 | 0.71 / 1.23 / 0.75 | 1.81 / 3.38 / 1.88 |
| contact length along the pad (mm) | 4.7 / 2.9 / 6.1 | 7.5 / 5.5 / 9.0 | 12.7 / 9.6 / 15.6 |
| peak contact pressure (MPa) | 0.56 / 1.33 / 0.53 | 0.36 / 1.05 / 0.36 | 0.25 / 0.76 / 0.26 |
| largest compressive strain in the pad, 3D (%) | 8 / 9 / 9 | 14 / 18 / 15 | 32 / 48 / 36 |
| jaw: peak von Mises (MPa) | 7.0 / 16.4 / 9.0 | 5.8 / 15.3 / 7.5 | 4.5 / 12.0 / 5.7 |
| glue line: largest tension / shear (MPa), oil bottle | 1.52 / 0.79 | 1.43 / 0.73 | 1.22 / 0.56 |
| links: peak von Mises (MPa) | 5.6 / 15.0 / 17.5 | 5.7 / 15.1 / 17.5 | 5.7 / 15.2 / 17.6 |
| frame plates, at their screws: peak von Mises (MPa) | 18.8 / 28.1 / 30.2 | 18.8 / 28.2 / 30.2 | 18.9 / 28.5 / 30.4 |

## What the pad grade changes

- **The aluminium parts hardly change.** The motor sets the grip force and the container's weight sets the load across the plates, whatever the pad's stiffness. The links reach 17.5, 17.5, 17.6 MPa von Mises with the Chartreuse (95A, 85A, 60A), a safety factor of about 16 against the 276 MPa yield. The jaw's sharp-corner peak at the oil bottle's corner changes most: 16.4, 15.3, 12.0 MPa.
- **Softer pads need less friction.** The jaws close further past first touch (0.3 to 0.6° with 95A; 0.5 to 1.1° with 85A; 1.3 to 2.7° with 60A), so the pads lean a little less and touch over a longer length, and less friction is lost to the squeeze-out. The oil bottle needs a friction coefficient of 0.47, 0.44, 0.33 and the Chartreuse 0.44, 0.43, 0.41 (95A, 85A, 60A). Every grade holds every container at 0.5.
- **The pads work harder.** Squeeze, contact length and strain grow as the modulus falls, and the peak contact pressure drops. The friction that carries the weight rolls the softer pads further, so the pressure grows more toward the pad's top edge.
- **The glue line stays lightly loaded.** Its largest tension and shear (oil bottle) are 1.52 / 0.79, 1.43 / 0.73, 1.22 / 0.56 MPa (95A, 85A, 60A), against 12 MPa for a cyanoacrylate lap joint on aluminium.

## Against the PETG Version

- **More grip.** The aluminium worm takes the N20's full stall torque, 3.0 kg·cm, where the PETG Version's printed worm limited it to 2.2 kg·cm. Each jaw grips 1.36 to 1.37 times as hard with the same pads.
- **Bottles that slipped now hold.** With TPU 95A pads the friction coefficient needed is 0.27, 0.47, 0.44 here (can, oil bottle, Chartreuse), against 0.29, 0.52, 0.53 in the PETG Version, where both bottles slipped at 0.5.
- **Far stiffer and stronger parts.** The links' stress is about the same in both builds (the weight sets it), but aluminium yields at 276 MPa against the 45 MPa strength of printed PETG, and it is 34 times stiffer: the jaws move 0.010 to 0.022 mm relative to their pins instead of 0.28 to 0.65 mm (TPU 95A).
- **A glued, wrap-around pad.** The pads cannot be printed onto aluminium, so they wrap the jaw tips and are glued on, over 1941 mm² instead of the printed bond's 953 mm². The flanges make the pad roll less under the weight, but the squeezed pad pushes them off the finger, so the glue line sees more tension than the printed bond (up to 1.52 MPa, against 0.51 MPa), still far below what a glue joint takes.

The 3D models are linear elastic. That is exact for the aluminium parts, fair for TPU 95A, still a fair guide for TPU 85A on the round containers, and only a rough guide where the pad strains above pass about 20 %; a slip test and a squeeze test with real pads (section 7.2 of each report) should decide between the grades.
