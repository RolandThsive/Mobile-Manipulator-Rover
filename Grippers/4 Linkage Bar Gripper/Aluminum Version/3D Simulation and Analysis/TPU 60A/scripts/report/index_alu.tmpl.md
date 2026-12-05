# 3D Simulation and Analysis: N20 worm-drive linkage gripper (V5.6), Aluminium Version

The 3D finite-element study of the aluminium build of the gripper holding three containers from the side (a US 12 oz can, a 1 L Marasca olive-oil bottle and a Chartreuse 70 cl bottle), done once for each of three TPU pad grades. It repeats the [PETG Version's study](../../PETG%20Version/3D%20Simulation%20and%20Analysis/README.md) with the same containers, method and scripts. What changes: every designed part is 6061-T6 aluminium, the N20 pushes up to its 3.0 kg·cm stall torque (the PETG Version's printed worm limited it to 2.2 kg·cm), and the pads wrap the tips of the jaws and are glued on instead of being printed onto them.

| Folder | Pads | |
|---|---|---|
| [`TPU 95A/`](TPU%2095A/README.md) | TPU 95A, E = 26 MPa | {X.short_95} |
| [`TPU 85A/`](TPU%2085A/README.md) | TPU 85A, E = 12 MPa | {X.short_85} |
| [`TPU 60A/`](TPU%2060A/README.md) | TPU 60A, E = 3.6 MPa | {X.short_60} |

Each folder is a complete report on its own: README, figures, data tables, the scripts and the FreeCAD set-up, all for that grade. In each, the jaws' angle and the grip force come from that grade's pad contact, the jaw and its glued pad are solved as one part with two materials, and every other aluminium part (links, gear arms, worm wheels, worm, frame plates) is solved again with that grade's grip. The ParaView files are in `Aluminum_Gripper_3D_FEA_ParaView`, in the same three folders.

## The three grades side by side

Can / oil bottle / Chartreuse, from each folder's report:

| | TPU 95A | TPU 85A | TPU 60A |
|---|---|---|---|
| grip per jaw (N) | {a[Can355_Side][grip]:.1f} / {a[OliveOil1L_Side][grip]:.1f} / {a[Chartreuse700_Side][grip]:.1f} | {b[Can355_Side][grip]:.1f} / {b[OliveOil1L_Side][grip]:.1f} / {b[Chartreuse700_Side][grip]:.1f} | {s[Can355_Side][grip]:.1f} / {s[OliveOil1L_Side][grip]:.1f} / {s[Chartreuse700_Side][grip]:.1f} |
| friction coefficient needed | {a[Can355_Side][mu]:.2f} / {a[OliveOil1L_Side][mu]:.2f} / {a[Chartreuse700_Side][mu]:.2f} | {b[Can355_Side][mu]:.2f} / {b[OliveOil1L_Side][mu]:.2f} / {b[Chartreuse700_Side][mu]:.2f} | {s[Can355_Side][mu]:.2f} / {s[OliveOil1L_Side][mu]:.2f} / {s[Chartreuse700_Side][mu]:.2f} |
| jaws close past first touch (°) | {a[Can355_Side][closing]:.2f} / {a[OliveOil1L_Side][closing]:.2f} / {a[Chartreuse700_Side][closing]:.2f} | {b[Can355_Side][closing]:.2f} / {b[OliveOil1L_Side][closing]:.2f} / {b[Chartreuse700_Side][closing]:.2f} | {s[Can355_Side][closing]:.2f} / {s[OliveOil1L_Side][closing]:.2f} / {s[Chartreuse700_Side][closing]:.2f} |
| pad squeeze at mid-height, 3D (mm) | {a[Can355_Side][sq_mid]:.2f} / {a[OliveOil1L_Side][sq_mid]:.2f} / {a[Chartreuse700_Side][sq_mid]:.2f} | {b[Can355_Side][sq_mid]:.2f} / {b[OliveOil1L_Side][sq_mid]:.2f} / {b[Chartreuse700_Side][sq_mid]:.2f} | {s[Can355_Side][sq_mid]:.2f} / {s[OliveOil1L_Side][sq_mid]:.2f} / {s[Chartreuse700_Side][sq_mid]:.2f} |
| contact length along the pad (mm) | {a[Can355_Side][contact_len]:.1f} / {a[OliveOil1L_Side][contact_len]:.1f} / {a[Chartreuse700_Side][contact_len]:.1f} | {b[Can355_Side][contact_len]:.1f} / {b[OliveOil1L_Side][contact_len]:.1f} / {b[Chartreuse700_Side][contact_len]:.1f} | {s[Can355_Side][contact_len]:.1f} / {s[OliveOil1L_Side][contact_len]:.1f} / {s[Chartreuse700_Side][contact_len]:.1f} |
| peak contact pressure (MPa) | {a[Can355_Side][peak_p]:.2f} / {a[OliveOil1L_Side][peak_p]:.2f} / {a[Chartreuse700_Side][peak_p]:.2f} | {b[Can355_Side][peak_p]:.2f} / {b[OliveOil1L_Side][peak_p]:.2f} / {b[Chartreuse700_Side][peak_p]:.2f} | {s[Can355_Side][peak_p]:.2f} / {s[OliveOil1L_Side][peak_p]:.2f} / {s[Chartreuse700_Side][peak_p]:.2f} |
| largest compressive strain in the pad, 3D (%) | {a[Can355_Side][tpu_e3]:.0f} / {a[OliveOil1L_Side][tpu_e3]:.0f} / {a[Chartreuse700_Side][tpu_e3]:.0f} | {b[Can355_Side][tpu_e3]:.0f} / {b[OliveOil1L_Side][tpu_e3]:.0f} / {b[Chartreuse700_Side][tpu_e3]:.0f} | {s[Can355_Side][tpu_e3]:.0f} / {s[OliveOil1L_Side][tpu_e3]:.0f} / {s[Chartreuse700_Side][tpu_e3]:.0f} |
| jaw: peak von Mises (MPa) | {a[Can355_Side][jaw_vm]:.1f} / {a[OliveOil1L_Side][jaw_vm]:.1f} / {a[Chartreuse700_Side][jaw_vm]:.1f} | {b[Can355_Side][jaw_vm]:.1f} / {b[OliveOil1L_Side][jaw_vm]:.1f} / {b[Chartreuse700_Side][jaw_vm]:.1f} | {s[Can355_Side][jaw_vm]:.1f} / {s[OliveOil1L_Side][jaw_vm]:.1f} / {s[Chartreuse700_Side][jaw_vm]:.1f} |
| glue line: largest tension / shear (MPa), oil bottle | {a[OliveOil1L_Side][bond_t]:.2f} / {a[OliveOil1L_Side][bond_s]:.2f} | {b[OliveOil1L_Side][bond_t]:.2f} / {b[OliveOil1L_Side][bond_s]:.2f} | {s[OliveOil1L_Side][bond_t]:.2f} / {s[OliveOil1L_Side][bond_s]:.2f} |
| links: peak von Mises (MPa) | {pa[Can355_Side][links][0]:.1f} / {pa[OliveOil1L_Side][links][0]:.1f} / {pa[Chartreuse700_Side][links][0]:.1f} | {pb[Can355_Side][links][0]:.1f} / {pb[OliveOil1L_Side][links][0]:.1f} / {pb[Chartreuse700_Side][links][0]:.1f} | {ps[Can355_Side][links][0]:.1f} / {ps[OliveOil1L_Side][links][0]:.1f} / {ps[Chartreuse700_Side][links][0]:.1f} |
| frame plates, at their screws: peak von Mises (MPa) | {pa[Can355_Side][plates][0]:.1f} / {pa[OliveOil1L_Side][plates][0]:.1f} / {pa[Chartreuse700_Side][plates][0]:.1f} | {pb[Can355_Side][plates][0]:.1f} / {pb[OliveOil1L_Side][plates][0]:.1f} / {pb[Chartreuse700_Side][plates][0]:.1f} | {ps[Can355_Side][plates][0]:.1f} / {ps[OliveOil1L_Side][plates][0]:.1f} / {ps[Chartreuse700_Side][plates][0]:.1f} |

## What the pad grade changes

{X.changes}

## Against the PETG Version

{X.petg}

The 3D models are linear elastic. That is exact for the aluminium parts, fair for TPU 95A, still a fair guide for TPU 85A on the round containers, and only a rough guide where the pad strains above pass about 20 %; a slip test and a squeeze test with real pads (section 7.2 of each report) should decide between the grades.
