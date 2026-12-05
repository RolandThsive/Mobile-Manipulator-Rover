# 4 Linkage Bar Gripper

A two-finger gripper for the rover's arm. Each finger is a four-bar linkage driven by a 12 V N20 gear motor through a self-locking worm and two worm wheels. TPU pads on the jaws grip the load: printed onto the jaws in the PETG Version, separate wrap-around pads glued on in the Aluminum Version.

The gripper comes in two builds of the same design (Gripper V5.6, N20 motor): a 3D-printed **PETG Version** and an **Aluminum Version** with aluminium-sheet parts.

<p align="center">
  <img src="GripperV1_N20_PETG.png" alt="PETG Version: the frame plate with its pockets and bearings (yellow), the gear arms, links and jaws (grey), and the TPU pads (black)" width="49%">
  <img src="GripperV1_N20_Aluminum.png" alt="Aluminum Version, same view: the flat frame plate with its bearings (yellow), the gear arms, links and jaws (grey), and the TPU pads (black)" width="49%">
</p>

<p align="center"><b>Left:</b> PETG Version &nbsp;·&nbsp; <b>Right:</b> Aluminum Version (same view and pose)</p>

## Results

| File | What it explains |
|---|---|
| [`PETG Version/Results_PETG.md`](PETG%20Version/Results_PETG.md) | The simulation results for the **PETG Version**: the three TPU pad grades (95A, 85A, 60A) compared, the PETG parts under three different loads, and how the N20 motor behaves with those loads |
| [`Aluminum Version/Results_Aluminum.md`](Aluminum%20Version/Results_Aluminum.md) | The simulation results for the **Aluminum Version**: the same three TPU pad grades and three loads, the 6061-T6 parts with the N20 motor pushing up to its stall torque, the glue line between pad and jaw, and how the two versions compare |

## How to browse this folder

```text
4 Linkage Bar Gripper/
├── README.md                          ← this guide
├── GripperV1_N20_PETG.png             ← picture of the PETG Version (top of this guide)
├── GripperV1_N20_Aluminum.png         ← picture of the Aluminum Version (top of this guide)
├── PETG Version/
│   ├── Results_PETG.md                ← simulation results, PETG Version
│   ├── Results_PETG_pictures/         ← the pictures used in Results_PETG.md
│   ├── CAD/
│   │   └── Step Files/
│   │       ├── Assemblies/            ← the whole gripper and its sub-assemblies
│   │       ├── Parts/                 ← every designed part, grouped
│   │       └── Hardware/              ← bearings and fasteners
│   └── 3D Simulation and Analysis/    ← full 3D reports, one folder per TPU pad grade
└── Aluminum Version/
    ├── Results_Aluminum.md            ← simulation results, Aluminum Version
    ├── Results_Aluminum_pictures/     ← the pictures used in Results_Aluminum.md
    ├── CAD/
    │   └── Step Files/                ← same layout as the PETG Version
    └── 3D Simulation and Analysis/    ← full 3D reports, one folder per TPU pad grade
```

### Step 1: read the results

Start with the results page of your version: [`PETG Version/Results_PETG.md`](PETG%20Version/Results_PETG.md) or [`Aluminum Version/Results_Aluminum.md`](Aluminum%20Version/Results_Aluminum.md). Each sums up its simulations on one page, with pictures, and recommends which TPU grade to use for the pads. The aluminium page also compares the two versions.

For the full detail of one pad grade, open its report in the version's `3D Simulation and Analysis` folder:

| Pad grade | PETG Version | Aluminum Version |
|---|---|---|
| TPU 95A | [report](PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2095A/README.md) | [report](Aluminum%20Version/3D%20Simulation%20and%20Analysis/TPU%2095A/README.md) |
| TPU 85A | [report](PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2085A/README.md) | [report](Aluminum%20Version/3D%20Simulation%20and%20Analysis/TPU%2085A/README.md) |
| TPU 60A | [report](PETG%20Version/3D%20Simulation%20and%20Analysis/TPU%2060A/README.md) | [report](Aluminum%20Version/3D%20Simulation%20and%20Analysis/TPU%2060A/README.md) |

Each grade folder holds the report itself (`README.md`), its `pictures/` and `data/` tables, the `scripts/` that produced it, and a `freecad/` folder. The `freecad/` folder has a FreeCAD FEM macro that rebuilds the jaw, link and gear-arm analyses from the STEP files in the version's own `CAD` folder. The macro finds those files by itself, as long as `3D Simulation and Analysis` stays next to `CAD`.

### Step 2: pick a version and open the whole gripper

GitHub cannot preview STEP files. Download them, and open them in any CAD program, such as FreeCAD, Fusion 360, Onshape or SolidWorks.

| Version | Whole gripper |
|---|---|
| PETG (3D-printed) | [`PETG Version/CAD/Step Files/Assemblies/Assembly_GripperV5d6_N20_3DPrinted.step`](PETG%20Version/CAD/Step%20Files/Assemblies/Assembly_GripperV5d6_N20_3DPrinted.step) |
| Aluminium sheet | [`Aluminum Version/CAD/Step Files/Assemblies/Assembly_GripperV5d6_N20_AluminumSheet.step`](Aluminum%20Version/CAD/Step%20Files/Assemblies/Assembly_GripperV5d6_N20_AluminumSheet.step) |

### Step 3: go down the assembly levels

Each version's `Assemblies/` folder splits the gripper into smaller and smaller groups. Every file is a complete STEP assembly that opens on its own.

| Level | Folder | Files | What is inside |
|---|---|---|---|
| 1 | `Assemblies/` | `Assembly_GripperV5d6_N20_*.step` | the whole gripper: frame, drive train and both fingers |
| 2 | `Sub_Assemblies/` | `SubAssembly_Frame` | both frame plates, the N20 motor holder and cover, the frame spacer, the worm's 688 bearing, and the frame screws |
| | | `SubAssembly_DriveTrain` | the motor unit and both gear stacks |
| | | `SubAssembly_Finger_L`, `_R` | one finger each: the jaw and its link pair |
| 3 | `SubSub_Assemblies/` | `SubSubAssembly_MotorUnit` | the N20 motor with its gearbox, and the worm on its shaft |
| | | `SubSubAssembly_GearStack_L`, `_R` | a worm wheel, its front and back gear arms, eight M2 screws, and the gear axle on two 626 bearings |
| | | `SubSubAssembly_Jaw_L`, `_R` | a jaw with its TPU pad and the bearings of its two joints, 694 to the gear arms and 684 to the links |
| | | `SubSubAssembly_LinkPair_L`, `_R` | the front and back links, the spacer between them, and the pivot rod on two 625 bearings |
| 4 | `SubSubSub_Assemblies/` | `SubSubSubAssembly_6xx_BearingStack` | one joint each: its shaft, bearings, spacers, washers and E-clips |

Where each bearing stack sits:

| Bearing stack | Joint |
|---|---|
| 625 | the links' pivot on the frame (Ø5 × 38 rod) |
| 626 | the worm-wheel and gear-arm axle (Ø6 × 40 shaft) |
| 684 | jaw to links (Ø4 × 24 pin) |
| 688 | the worm's outer end, in the frame |
| 694 | jaw to gear arms (Ø4 × 24 pin) |

### Step 4: find a single part

`Parts/` holds every designed part as its own STEP file, for printing, machining or editing. Left and right parts that are mirror images have their own files.

| Folder | Parts |
|---|---|
| `Parts/Finger Parts/` | `Jaw`, `Link_L`, `Link_R`, `TPU_Pad_Dome_L`, `TPU_Pad_Dome_R` |
| `Parts/DriveTrain Parts/` | the four gear arms (`GearArm_R_Driven_Front`/`_Back`, `GearArm_L_Idler_Front`/`_Back`), the two worm wheels (`WormWheel_m1d0_26T_L`/`_R`) and the worm (`Worm_m1d0_1start_N20`) |
| `Parts/Frame Parts/` | `Frame_Plate` (used front and back), `N20_MotorHolder`, `N20_MotorCover`, `Spacer_3d0x10x21` |
| `Parts/Spacer Parts/` | the spacers at the arm joints, link joints, link pivot and gear axle, and the spacer between the links |
| `Parts/Motor/` | `MicroMotor_N20`, a model of the motor, for fit checks |

`Hardware/` holds the bought parts:

- **Bearings:** 625, 626, 684, 688 and 694.
- **Fasteners:** E-clips (DIN 6799, 3.2 and 4), countersunk Torx screws (M2 × 8, M2 × 12, M3 × 12), shafts (Ø4 × 24, Ø5 × 38, Ø6 × 40) and washers. The PETG Version also has M3 nuts.

**Reading the file names.** A `d` stands for a decimal point, and `x` separates the dimensions in mm. For example, `Spacer_6d2x8d8x1d5_GearAxis` is a 6.2 × 8.8 × 1.5 mm spacer on the gear axle, and `WormWheel_m1d0_26T` is a module 1.0 worm wheel with 26 teeth.

### What differs between the two versions

Both versions have the same folders and the same part names. The differences are:

- the material of the designed parts: printed PETG against aluminium sheet (the simulations take 6061-T6);
- the pads: printed onto the PETG jaws, against separate wrap-around pads that slip over the aluminium jaws' tips (the simulations take them as glued on);
- the top assembly's name: `..._3DPrinted.step` against `..._AluminumSheet.step`;
- the M3 nuts, which only the PETG Version has (`Hardware/Fasteners/Nuts/`);
- the simulation results, in [`PETG Version/Results_PETG.md`](PETG%20Version/Results_PETG.md) and [`Aluminum Version/Results_Aluminum.md`](Aluminum%20Version/Results_Aluminum.md).
