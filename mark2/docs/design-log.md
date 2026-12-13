# Mark 2 Design Log

How the design got here, the decisions behind it, and the problems found when real prints were test-fitted.

## Starting point: torque before geometry

The design process starts at the **gripper and works back toward the base**: each joint has to hold everything outboard of it, so the shoulder can't be sized until the gripper, forearm and elbow masses are known. A torque budget (now [`calculations/torque_budget.py`](../calculations/torque_budget.py)) was kept up to date with every CAD iteration, using slicer weights and weighed motors as they became available.

## Decisions

| Decision | Why |
|---|---|
| **Add a 16:1 gearbox at every loaded joint** | Direct-drive NEMA 17s were 11-25x short at the shoulder in every Mark 1-era layout. Even with zero printed mass, the motors alone exceeded what the joints could hold. See [calculations §4](calculations.md#4-why-mark-1-could-not-work-direct-drive). |
| **Print the gearbox instead of buying geared steppers** | No extra hardware (no bearings, screws only for the motor), one design reused 4 times, and full control of the output interface. Bought planetary steppers add ~150-250 g and backlash. |
| **Two identical 4:1 stages sharing one ring gear** | 16:1 can't be done in one printable stage (with a 36-tooth ring it would need a 2-3 tooth sun). Identical stages mean one set of gear STLs and one continuous internal ring in the housing. |
| **25 deg pressure angle, shortened addendum** | 12-tooth gears undercut at 20 deg; a 0.85 m addendum keeps the tooth tips 0.85 mm thick, printable with a 0.4 mm nozzle. Contact ratio stays above 1 (1.14 / 1.39). |
| **Hex outputs and hex keys everywhere** | Print cleanly, transfer torque without set screws, and let the stages split into flat-printable parts (sun2 and the output key into their carriers). |
| **Two shoulder motors, one each side** | Halves the load per gearbox and supports the upper arm at both ends of its hub, so no gearbox output carries a cantilevered arm. |
| **Upper arm shortened 235 to 190 mm** | The elbow motor and gearbox (~440 g) at the end of the upper arm is the biggest shoulder load. 190 mm brings the shoulder back to SF ~1.8-2. |
| **Elbow gearbox inside a "knuckle", forearm as a fork around it** | The forearm's second side rides on the knuckle's outside as a 79 mm plain bearing, so the elbow gearbox isn't the only support. The elbow motor sits on the elbow axis, so it loads only the shoulder. |
| **Elbow range carved into the forearm** | The forearm is relieved where the upper-arm neck sweeps through, which raised the elbow range from +/-90 to +/-130 deg. |
| **Everything supportless** | Pocket roofs are flat bridges (the gearbox flats are oriented to the print's top and bottom), horizontal holes are teardrops, big bearing bores have pointed roofs. |
| **Rounded, tapered links with lightening windows** | Lighter and stiffer than flat plates (which flex sideways and twist, causing gripper wobble), and they look like a finished arm. |
| **Rack-and-pinion gripper kept from Mark 1 era** | Its small pinion radius means the SG90 needs only 0.41 kg·cm for a 100 g object (2.4x margin). |

## Problems found while test-fitting, and fixes

| # | Problem | Cause | Fix (already in the files) |
|---|---|---|---|
| 1 | Sun2 wouldn't seat; the NEMA 17 shaft tip hit it | Sun1 is only 10 mm tall, so the 24 mm motor shaft sticks out above it into sun2's 3.4 mm hole | Sun2 now has a **6 mm through-hole** (clears the spinning shaft for shafts up to ~34 mm). Drilling an old sun2 to 6 mm does the same. |
| 2 | The one-piece retainer ring couldn't be fitted | The shoulder cheeks are part of the turntable print and much wider than the ring's opening, so a ring could never be lowered over them | The ring is now **3 segments** that slide in horizontally under the shoulder, then twist-lock together. They cover the full circle, so it reads as one ring with fine seams. Checked: each piece's slide-in path, the twist, 360 deg rotation under the ring, and that the turntable can't lift. |
| 3 | The NEMA 11 couldn't be fed into the forearm: it went in sideways, but the shaft couldn't reach the wrist hole | The insertion window had rounded ends, so the full 28 mm width existed for only ~13 mm of its length. The motor body plus shaft never fit inside it | The window is now a **74 mm rounded rectangle**, full width along its whole length. Checked for 32-46 mm bodies with 20-24 mm shafts, sideways and then forward. |

Each fix added a check to [`cad/verify.py`](../cad/verify.py) so it can't come back.

## Alternatives kept on file

- **Lug-locked turntable (no retainer):** three unevenly spaced lugs on the turntable lock under a lip on the base after a 180 deg turn. Cleaner, but needs the base and turntable reprinted, and the base must stay within +/-170 deg of home. The geometry is easy to regenerate if the base is ever reprinted.
- **Belt reduction at the elbow:** moving the elbow motor down the upper arm and driving the elbow by belt would cut the shoulder load by ~0.4 N·m, at the cost of a belt tensioner and bearings.

## Next steps

- Weigh each printed part and update the masses in `calculations/torque_budget.py`.
- Measure the real gearbox efficiency (hang a known weight on the output and find the current/microstep where it slips) and replace the 65 % assumption.
- Firmware: homing, joint limits, coordinated moves; then ROS2 and MoveIt2 as planned in the top-level README.
