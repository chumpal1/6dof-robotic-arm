# Mark 2: Bill of Materials, Printing and Assembly

<img src="../images/structure_parts.png" width="760">

## Bill of materials

### Printed parts

| File | Qty | Filament (est.) | Settings |
|---|---:|---:|---|
| `stl/gearbox/housing.stl` | 4 | 60 g each | PETG, 4 walls, 30 % infill |
| `stl/gearbox/lid.stl` | 4 | 17 g | PETG, 4 walls, 30 % infill |
| `stl/gearbox/sun1_motor.stl` | 4 | 3 g | PETG, 100 % infill, 0.12-0.16 mm layers |
| `stl/gearbox/sun2.stl` | 4 | 4 g | as above |
| `stl/gearbox/planet_print6.stl` | **24** | 2.6 g | as above |
| `stl/gearbox/carrier1.stl` | 4 | 10 g | as above |
| `stl/gearbox/carrier2.stl` | 4 | 9 g | as above |
| `stl/gearbox/output.stl` | 4 | 5.5 g | as above |
| `stl/base_shoulder/base.stl` | 1 | ~320 g | PETG, 4 walls, 20 % gyroid, 0.2 mm |
| `stl/base_shoulder/shoulder_turntable.stl` | 1 | ~290 g | as above |
| `stl/base_shoulder/retainer_segment_print3.stl` | 3 | 25 g | as above |
| `stl/base_shoulder/shoulder_keeper_print2.stl` | 2 | 16 g | as above |
| `stl/arm/upper_arm.stl` | 1 | ~150 g | PETG, **3 walls, 15 % gyroid** (keep links light) |
| `stl/arm/forearm.stl` | 1 | ~115 g | as above |
| `stl/arm/elbow_keeper.stl` | 1 | 15 g | 4 walls, 20 % |
| `stl/gripper/*` | 1 set | ~60 g | as previously printed. These are exported in their assembled positions, so lay each one flat in the slicer |

**Total ≈ 1.6 kg.** Every file is already in its print orientation and needs **no supports**: the gearbox pockets have flat bridged roofs, small horizontal holes are teardrop-shaped, and the forearm's bearing ring has a pointed roof. `upper_arm.stl` is 259 mm long, so it is saved rotated 45 deg to fit the 256 mm P1S bed; don't let the slicer auto-orient it back.

Keep elephant-foot compensation on (Bambu default 0.15 mm), and print one gearbox before the rest to confirm the clearances on your printer.

### Bought parts

| Item | Qty | Notes |
|---|---:|---|
| NEMA 17 stepper, 0.38 N·m | 4 | base, shoulder x2, elbow |
| NEMA 11 stepper | 1 | wrist roll, 80 g, 23 mm M2.5 bolt pattern, 22 mm pilot boss |
| SG90 servo | 1 | gripper |
| M3 x 10 socket screws | 16 | 4 per gearbox, motor to housing (**not M3 x 12**: too long for the motor's threads) |
| M3 x 10 or x 12 screws | 12 | keepers: 8 shoulder + 4 elbow, self-tapping into 2.8 mm holes |
| M2.5 screws | 4 | NEMA 11 to the wrist face |
| Wood screws, #8 / 4 mm | 4 | base to bench |
| TMC2209 drivers | 5 | base, shoulder L, shoulder R, elbow, wrist |
| Arduino Mega 2560, 12 V supply | 1 each | |
| Grease (optional) | - | a little PTFE or silicone grease on the gear teeth helps efficiency |

No bearings, shafts, belts or heat-set inserts are needed.

---

## Assembly

### 1. Gearboxes (x4), motor face down

<img src="../images/gearbox_section_exploded.png" width="760">

1. Screw the **housing** to the NEMA 17 with 4x M3 x 10 (the counterbores are inside the housing).
2. Press **sun1** onto the motor shaft, matching the D-flat, until it sits on the floor. *Print sun1 first as a fit test.*
3. Drop 3 **planets** in around sun1 and push **carrier1**'s pins down into them.
4. Drop **sun2**'s hex into carrier1's hex hole, gear up. The motor shaft tip passes through sun2's 6 mm centre hole.
5. Drop 3 planets in around sun2 and push **carrier2**'s pins into them.
6. Drop the **output**'s hex key into carrier2.
7. **Lid:** line up its 3 lugs with the slots (the arrow marks lug 1), push down, twist ~45 deg clockwise until it clicks.

Turn the motor shaft by hand: the output should turn smoothly, 1 turn per 16 motor turns.

### 2. Base and turntable

1. Lower a gearbox, motor first, into the **base** from the top until the housing sits on the internal ledge (the flats line up). The cable leaves through the slot at the bottom.
2. Set the **turntable** on so its hex socket drops onto the gearbox output and its flange sits on the bearing track. The shoulder can already be built (step 3).
3. **Retainer ring:** take each of the 3 pieces, hold it level at its final height with its tab lined up with one of the 3 notches in the base rim, and slide it straight in so its lip passes over the turntable flange. With all 3 in place they form a full ring. Twist the whole ring ~45 deg clockwise (arrows on top) until it clicks.

<img src="../images/retainer_ring_locked.png" width="520">

### 3. Shoulder

1. Hold the **upper arm** hub between the two cheeks.
2. Slide each shoulder gearbox (motor attached) into its pocket from the outside, output hex first, flats horizontal, until the lid seats on the inner lip. With the motor unpowered, turn its shaft by hand until the hex lines up with the hub socket.
3. Screw a **shoulder keeper** over each motor face (4x M3 each).

### 4. Elbow and forearm

1. Slide the elbow gearbox (motor attached) into the upper arm's knuckle from the motor side, flats horizontal, until the lid seats on the lip.
2. Slide the **forearm**'s ring onto the knuckle from the output end (it passes over the hex) until its hex socket engages the gearbox output.
3. Screw on the **elbow keeper** (4x M3). Its rim also stops the forearm ring sliding off.

### 5. Wrist and gripper

1. Put the **NEMA 11** in sideways through the forearm's long window with the shaft toward the wrist, slide it forward so the shaft passes through the wrist face, and screw it on (4x M2.5). Bodies up to ~46 mm with shafts up to ~24 mm fit. The cable leaves through the window.
2. Fit the gripper's wrist hub to the NEMA 11 shaft.

> `gripper_servo_housing.stl` has a few small mesh gaps from the original export; Bambu Studio repairs them automatically on import.

---

## Firmware numbers

| Joint | Steps per output revolution (1.8 deg motor, 16 microsteps) | Steps per degree |
|---|---:|---:|
| Base, shoulder, elbow (16:1) | 200 x 16 x 16 = 51 200 | **142.2** |
| Wrist (direct NEMA 11) | 200 x 16 = 3 200 | **8.89** |

- The two shoulder motors face each other, so for the arm to move one way they must turn **opposite** ways: give each its own TMC2209, drive both STEP pins from the same Arduino pin, and invert one DIR (or swap one coil pair on that motor).
- Software limits from the fit checks: shoulder +/-105 deg from vertical, elbow +/-130 deg. Limit the base to whatever your cable routing allows.
- Each geared joint turns 16x slower than its motor: at 1 000 full steps/s (5 motor rev/s) the joint turns ~112 deg/s. Start slower while testing.
- Close the gripper only until it touches the object. Holding an SG90 at stall heats it and strips its plastic gears.
