# Mark 2 Calculations

All numbers here are reproduced by [`../calculations/torque_budget.py`](../calculations/torque_budget.py) (torques, charts, CSV) and [`../cad/verify.py`](../cad/verify.py) (fits and ranges). Masses marked "CAD estimate" are computed from the part meshes at the recommended print settings and should be replaced with weighed values as parts come off the printer.

---

## 1. Method: static joint torque

The worst case for every pitch joint is the arm stretched out horizontally, because every lever arm is at its longest. For a joint:

$$\tau_{joint} = \sum_i m_i \, g \, d_i$$

- $m_i$: mass of each part **outboard** of the joint (links, motors, gearboxes, gripper, payload)
- $d_i$: horizontal distance from the joint axis to that part's centre of mass
- motors and gearboxes count as payload for every joint behind them

Then:

- **Required torque** = static torque x **SF 2** (covers acceleration, uncertain masses and friction)
- **Stepper torque you can count on** = **50 %** of rated holding torque (torque falls with step rate and with the driver current setting)
- **Printed gearbox** = 16:1 ideal, assumed **65 % efficient** (two printed stages, lightly greased), so it behaves like ~10.4:1

The base (J1) is a vertical axis, so gravity does not load it; it only has to accelerate the arm's inertia. The wrist (J4) rolls about the forearm's own axis, so it is also essentially unloaded.

## 2. Torque budget (arm horizontal)

L1 = 190 mm (shoulder to elbow), L2 = 159 mm (elbow to wrist face), payload 100 g.

| Part | Mass (g) | CoM from elbow (mm) | CoM from shoulder (mm) | Elbow τ (N·m) | Shoulder τ (N·m) | Source |
|---|---:|---:|---:|---:|---:|---|
| Upper arm link | 150 | - | 88 | 0.000 | 0.129 | CAD estimate (CoM at 46 % of L1) |
| Elbow NEMA 17 + gearbox + keeper | 442 | 0 (on axis) | 190 | 0.000 | 0.824 | motor ~305 g, gearbox ~123 g, keeper ~14 g |
| Forearm link | 114 | 49 | 239 | 0.055 | 0.267 | CAD estimate (CoM at 31 % of L2) |
| Wrist NEMA 11 | 80 | 139 | 329 | 0.109 | 0.258 | weighed |
| Gripper + SG90 + screws | 65 | 214 | 404 | 0.136 | 0.258 | CAD estimate |
| Object (payload) | 100 | 243 | 433 | 0.238 | 0.425 | design payload |
| **Total** | **951** | | | **0.538** | **2.161** | |

<img src="../images/torque_breakdown.png" width="760">

The biggest single load on the shoulder is the elbow motor and gearbox (442 g sitting 190 mm out). That is why the upper arm was shortened from 235 mm to 190 mm (each 10 mm saves ~0.04 N·m at the shoulder from that block alone) and why the elbow motor sits right on the elbow axis, where it loads only the shoulder and not the elbow.

## 3. Joint check

| Joint | Motor(s) | Holding (N·m) | Needed, static x SF 2 (N·m) | Delivers: hold x 50 % x 16 x 0.65 (N·m) | Effective SF | Minimum effective ratio |
|---|---|---:|---:|---:|---:|---:|
| Elbow | NEMA 17 + 16:1 | 0.38 | 1.08 | 1.98 | **3.67** | 5.7:1 |
| Shoulder | 2x NEMA 17 + 16:1 | 0.76 | 4.32 | 3.95 | **1.83** | 11.4:1 |

The shoulder sits just under the SF 2 target. It reaches 2.0 with any one of: a lighter elbow gearbox housing (3 walls / 15 % saves ~25 g), an 80 g design payload, or a gearbox that turns out more efficient than the assumed 65 %. Holding still is easier than lifting: friction in the gearbox helps hold, so the static SF is higher than the lifting SF shown.

**Why two shoulder motors.** One NEMA 17 would need an effective reduction of ~23:1 (~35:1 printed). With one motor on each side, each gearbox handles half the load and the upper arm is supported at both ends of its hub, so nothing cantilevers off a single gearbox output.

## 4. Why Mark 1 could not work (direct drive)

Every Mark 1-era layout put the motor directly on the joint. A NEMA 17 at ~0.4 N·m holding gives about 0.2 N·m you can rely on. The shoulder loads computed from the CAD at each iteration were far beyond that:

| Iteration | Layout | Shoulder static (N·m) | Needed with SF 2 (N·m) | Motor(s) deliver (N·m) | Short by |
|---|---|---:|---:|---:|---:|
| Mark 1 era, long links | ~300 mm + 207 mm links, 1x NEMA 17 | 2.89 | 5.8 | 0.23 | ~25x |
| Mark 1 era, shortened | 174 mm + 147 mm, 1x NEMA 17 | 1.38 | 2.8 | 0.23 | ~12x |
| Mark 1 era, last CAD | 235 mm + 159 mm, 2x NEMA 17 | 2.09 | 4.2 | 0.38 | ~11x |
| **Mark 2** | 190 mm + 159 mm, 2x NEMA 17 + 16:1 | 2.16 | 4.3 | 3.95 | ~1.1x |

<img src="../images/shoulder_torque_history.png" width="760">

Weight-trimming alone could not close this gap: with the links shortened and the motors at the fixed distances, **the motors alone** already needed more torque than they could make (e.g. the wrist motor alone needed 0.094 N·m at the elbow against a NEMA 11's 0.065 N·m total). A reduction was unavoidable, and a printed gearbox was chosen so the arm needs no bought gearboxes, belts or bearings.

## 5. Gearbox design

| Parameter | Value |
|---|---|
| Type | 2-stage planetary, both stages identical, shared fixed ring |
| Ratio per stage | 1 + Z_ring / Z_sun = 1 + 36/12 = **4:1**; total **16:1** (input and output turn the same way) |
| Module, pressure angle | m = 1.5, 25 deg (25 deg avoids undercut on 12-tooth gears) |
| Teeth | sun 12, planets 3 x 12, ring 36. Assembly condition (36+12)/3 = 16, an integer, so 3 equally spaced planets fit |
| Addendum / dedendum | 0.85 m / 1.25 m (shortened addendum gives a 0.85 mm tip, printable with a 0.4 mm nozzle) |
| Centre distance | (12+12) x 1.5 / 2 = 18 mm |
| Contact ratio | sun-planet 1.14, planet-ring 1.39 (above 1, so a tooth pair is always in mesh) |
| Backlash | 0.25 mm of arc per mesh, built into the tooth thickness |
| Face width | 10 mm |
| Planet pins | 6 mm printed pins in 6.5 mm bores (0.25 mm radial running clearance) |
| Output | 12 mm hex, 8 mm long, through-hole for an optional M3 retaining screw |
| Envelope | 64 mm round housing with 62 mm flats (anti-rotation), 56 mm long past the motor face |
| Mass | ~124 g printed (housing/lid 4 walls, gears and carriers 100 % infill) |

**Load check at the worst case** (one shoulder gearbox at SF 2: 4.32 / 2 = 2.16 N·m output):

- Stage-2 carrier: 2.16 N·m at an 18 mm planet radius = 120 N, shared by 3 planets = 40 N per planet, ~20 N tangential per mesh.
- Tooth bending (Lewis): σ = F / (b·m·Y) = 20 / (10 x 1.5 x 0.28) ≈ **4.8 MPa** against ~40-50 MPa for PLA/PETG.
- Planet pin bending: 40 N at mid-face (5 mm) = 200 N·mm on a 6 mm pin (Z = 21.2 mm³) ≈ **9.4 MPa**. Pins print upright, so layer adhesion is the weak direction; this is why the carriers should be printed at 100 % infill in PETG.

**Verified in software** (`cad/verify.py`): no part overlaps when assembled, and both stages turn through a full tooth cycle with the correct planetary kinematics (sun 4c, carrier c, planet spin -3c) with zero interference.

## 6. Gripper (SG90, rack and pinion)

The servo does not lift the object; the arm does. The servo only has to squeeze hard enough that friction holds the object:

$$F_{jaw} = \frac{m\,g\,SF}{2\mu} \qquad \tau_{servo} = 2\,F_{jaw}\,r_{pinion}$$

| Input | Value |
|---|---|
| Object mass m | 100 g (whole object; the 2μ already splits it between the jaws) |
| Friction μ | 0.4 (bare PLA on plastic; rubber/TPU pads ≈ 0.8-1.0) |
| SF | 2 |
| Pinion pitch radius r | 8.2 mm (measured from the CAD) |
| **Grip force per jaw** | **2.45 N** |
| **Servo torque** | **0.040 N·m = 0.41 kg·cm** |
| SG90 usable torque | ~1 kg·cm (rated 1.8) -> **margin 2.4x** |

A rack and pinion uses the small pinion radius as its lever arm, which is why it needs so little torque. The same object with 28 mm swinging fingers would need ~1.4 kg·cm.

## 7. Units used

Torque in N·m throughout. Hobby servo ratings are kg·cm (strictly kgf·cm): 1 N·m ≈ 10.2 kg·cm. Always plug mass in kg, g = 9.81 m/s² and distance in metres to get N·m.

## 8. Range of motion (checked against the meshes)

| Joint | Free range | Limited by |
|---|---|---|
| Base | 360 deg | cables only (limit in firmware) |
| Shoulder | +/-105 deg from vertical | upper arm reaching the turntable pedestal |
| Elbow | +/-130 deg | forearm fork reaching the upper-arm neck (the forearm is relieved to allow this) |
| Wrist roll | continuous | cable |
