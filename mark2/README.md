# Mark 2: Geared Desktop Robotic Arm

Mark 2 is a full redesign of the arm around one idea: **every loaded joint gets a 3D-printed 16:1 planetary gearbox**. Mark 1 used direct-drive steppers, and the torque math showed that no amount of weight-trimming could make that work (see [Mark 1](../mark1/README.md) and [the calculations](docs/calculations.md)). Everything in Mark 2 is designed to print on a Bambu Lab P1S with **no supports**, and assembles with **only M3/M2.5 screws**: no bearings, shafts or other bought hardware.

| | |
|:---:|:---:|
| <img src="images/mark2_assembly_front.png" width="420"> | <img src="images/mark2_assembly_back.png" width="420"> |

> **Status:** CAD complete and fit-checked in software. Gearboxes, base, shoulder and forearm have been printed and test-fitted, and the fixes from that are already in these files (see the [design log](docs/design-log.md)). Fits are checked against the real part meshes (`cad/verify.py`); part masses are CAD estimates until weighed.

---

## At a glance

| | |
|---|---|
| Axes | 4 joints + gripper: base yaw, shoulder pitch, elbow pitch, wrist roll, parallel gripper |
| Reach | shoulder axis to wrist face 349 mm; ~455 mm to the fingertips |
| Shoulder height | 165 mm above the bench |
| Design payload | 100 g at the fingertips, safety factor ~1.8 (shoulder), ~3.7 (elbow) |
| Gear reduction | 16:1 two-stage printed planetary on base, shoulder (x2) and elbow |
| Range of motion | base 360 deg (limit for cable wrap), shoulder +/-105 deg from vertical, elbow +/-130 deg, wrist roll continuous |
| Printed weight | ~1.6 kg of filament for the whole arm (4 gearboxes ~125 g each) |
| Bought hardware | 4x NEMA 17 (0.38 N·m), 1x NEMA 11, 1x SG90, M3 + M2.5 screws, 4 bench screws |

## Joints

| Joint | Actuator | Reduction | Static load (arm horizontal) | Can deliver* | Safety factor |
|---|---|---|---|---|---|
| J1 base yaw | NEMA 17 | 16:1 gearbox | inertia only | 1.98 N·m | - |
| J2 shoulder | **2x** NEMA 17, one each side | 16:1 gearbox each | 2.16 N·m | 3.95 N·m | 1.83 |
| J3 elbow | NEMA 17 | 16:1 gearbox | 0.54 N·m | 1.98 N·m | 3.67 |
| J4 wrist roll | NEMA 11 (80 g) | direct | ~0 (rolls about its own axis) | - | - |
| Gripper | SG90 servo, rack and pinion | - | needs 0.41 kg·cm | ~1 kg·cm | 2.4 |

\* 50 % of rated holding torque x 16 x 65 % assumed printed-gearbox efficiency. Full derivation: [docs/calculations.md](docs/calculations.md).

## How it works

**Gearbox.** Two identical 4:1 planetary stages share one internal ring gear (module 1.5, 25 deg pressure angle, sun/planet 12T, ring 36T). Planets turn on printed 6 mm pins; the lid twist-locks with no screws; the output is a 12 mm hex. The same gearbox is used at all four geared joints.

<img src="images/gearbox_section_exploded.png" width="820">

**Base and shoulder.** The base gearbox drops in from the top and turns the turntable through its hex. The turntable runs on a 140 mm printed bearing ring and is held down by a 3-piece retainer ring that slides in from the sides under the shoulder and twist-locks. The shoulder is two cheeks, each holding a gearbox whose output faces inward and grips the upper arm from both sides.

| | |
|:---:|:---:|
| <img src="images/base_shoulder.png" width="400"> | <img src="images/base_shoulder_section.png" width="400"> |

**Upper arm and elbow.** The upper arm is a 190 mm tapered link with a hex-socket hub at the shoulder and a cylindrical "knuckle" at the elbow that houses the elbow gearbox. The forearm's fork wraps the knuckle: one side keys onto the gearbox hex, the other rides on the knuckle's outside as a large plain bearing, so the gearbox does not carry the forearm on its own.

**Forearm and wrist.** The NEMA 11 slides in sideways through a long window, then forward through the wrist face, and drives the gripper directly.

## Parts

| Gearbox (print 4 sets) | Structure |
|:---:|:---:|
| <img src="images/gearbox_parts.png" width="420"> | <img src="images/structure_parts.png" width="420"> |

Every STL is one part, already oriented for printing. Counts in the file name (`_print6`, `_print3`, `_print2`) mean "print this many".

| Folder | Files |
|---|---|
| [`stl/gearbox/`](stl/gearbox) | housing, lid, sun1_motor, sun2, carrier1, carrier2, output, planet_print6 (**x4 sets**) |
| [`stl/base_shoulder/`](stl/base_shoulder) | base, shoulder_turntable, retainer_segment_print3, shoulder_keeper_print2 |
| [`stl/arm/`](stl/arm) | upper_arm (pre-rotated 45 deg to fit the bed), forearm, elbow_keeper |
| [`stl/gripper/`](stl/gripper) | the SG90 rack-and-pinion gripper (frame plate, 2 jaws, servo housing, pinion, wrist hub) |

Print settings, hardware list and step-by-step assembly: **[docs/assembly.md](docs/assembly.md)**.

## Documentation

| Doc | What's in it |
|---|---|
| [docs/calculations.md](docs/calculations.md) | Torque budget, motor and gear-ratio sizing, gearbox geometry and stress checks, gripper force, why Mark 1 failed |
| [docs/assembly.md](docs/assembly.md) | Bill of materials, print settings, assembly order, firmware numbers |
| [docs/design-log.md](docs/design-log.md) | Design decisions, iterations, and the problems found while test-fitting and how they were fixed |
| [calculations/](calculations) | `torque_budget.py` (reproduces every torque number and chart) and `torque_budget.csv` |
| [cad/](cad) | The parametric source: every part is generated from Python (manifold3d). `export_all.py` rebuilds all STLs, `verify.py` re-runs the fit checks, `render_images.py` makes these images |

<img src="images/torque_breakdown.png" width="720">

## Rebuilding the CAD

```bash
cd mark2/cad
pip install -r requirements.txt
python export_all.py      # regenerates every STL in ../stl
python verify.py          # interference, gear-mesh, range-of-motion and install-path checks
```

Change a dimension at the top of `gearbox.py`, `base_shoulder.py` or `arm_links.py`, then run both scripts.
