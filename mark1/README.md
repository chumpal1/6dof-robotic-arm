# Mark 1 (retired): Direct-Drive 6-DOF Arm

Mark 1 was the first design: a 6-axis arm in Fusion 360 with a NEMA 17 (17HS4401) bolted directly to every joint, 608-2RS bearings in the joints, heat-set inserts for the fasteners, and the whole model scaled to 0.55 to fit the Bambu P1S bed.

| Full assembly | Base, top view | Arm link detail |
|:---:|:---:|:---:|
| <img src="images/full-assembly-front.png" width="240"> | <img src="images/base-top-view.png" width="240"> | <img src="images/arm-link-detail.png" width="180"> |

## Why it was retired: torque

Every joint was **direct drive**, with no gear reduction between motor and link. A NEMA 17 is rated around 0.4 N·m of holding torque, and only about half of that can be relied on while moving. Working the numbers from the gripper back to the base (each joint has to hold everything outboard of it, with the arm stretched out) showed the shoulder needed **roughly 3-6 N·m** with a safety factor of 2, against **~0.2 N·m** available: **11-25x short**, depending on the iteration.

The follow-up iterations tried shorter links, lighter parts and a second shoulder motor. None of them closed the gap. Even with zero printed mass, the motors themselves weighed more than the joints behind them could hold. The full numbers are in [Mark 2's calculations](../mark2/docs/calculations.md#4-why-mark-1-could-not-work-direct-drive).

<img src="../mark2/images/shoulder_torque_history.png" width="700">

That led to [Mark 2](../mark2/README.md): the same NEMA 17s, each driving its joint through a 3D-printed 16:1 planetary gearbox.

## Files

- [`build-stages.md`](build-stages.md): the original Mark 1 print settings, parts lists and post-print checklists (kept for reference).
