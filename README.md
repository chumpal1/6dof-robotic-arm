# Desktop Robotic Arm (6dof-robotic-arm)

A self-directed desktop robotic arm built from scratch: mechanical design, 3D printing, hardware integration, and planned autonomous pick-and-place with ROS2 and machine learning.

The project is on its second design. **[Mark 2](mark2/README.md)** is the current arm: every loaded joint drives through a 3D-printed 16:1 planetary gearbox, the whole arm prints without supports, and it assembles with nothing but M3/M2.5 screws. **[Mark 1](mark1/README.md)**, the original direct-drive 6-DOF design, was retired after the torque calculations showed its motors could never hold the arm up.

<img src="mark2/images/mark2_assembly_front.png" width="560">

---

## Mark 2 (current)

| | |
|---|---|
| Axes | base yaw, shoulder, elbow, wrist roll + parallel gripper |
| Drive | 4x NEMA 17 through printed 16:1 planetary gearboxes (2 at the shoulder), NEMA 11 wrist, SG90 gripper |
| Reach | ~455 mm from the shoulder axis to the fingertips; 100 g design payload |
| Range | base 360 deg, shoulder +/-105 deg, elbow +/-130 deg, wrist continuous |
| Material | ~1.6 kg PETG, no supports, no bearings or bought gearboxes |

**Start here:** [Mark 2 overview](mark2/README.md) · [calculations](mark2/docs/calculations.md) · [BOM, printing and assembly](mark2/docs/assembly.md) · [design log](mark2/docs/design-log.md) · [STL files](mark2/stl)

| Gearbox (printed, 16:1) | Base + shoulder (section) |
|:---:|:---:|
| <img src="mark2/images/gearbox_parts.png" width="400"> | <img src="mark2/images/base_shoulder_section.png" width="400"> |

## Mark 1 (retired)

The first design put a NEMA 17 directly on each of six joints. Working the loads back from the gripper showed the shoulder needed ~3-6 N·m (with a safety factor of 2) against ~0.2 N·m usable from a direct-drive NEMA 17: 11-25x short. Lighter parts and shorter links couldn't close that gap, so Mark 2 added gear reduction. [Details and the numbers](mark1/README.md).

<img src="mark2/images/shoulder_torque_history.png" width="640">

---

## Current status

| Phase | Status |
|-------|--------|
| Mark 1 CAD | Retired (torque) |
| Mark 2 CAD (Python, parametric) | Complete, fit-checked in software |
| Mark 2 printing and test fit | In progress (gearboxes, base, shoulder and forearm printed; fixes folded back into the CAD) |
| Motor wiring and Arduino control | Planned |
| ROS2 integration | Planned |
| Computer vision (YOLOv8) | Planned |
| Autonomous pick and place | Planned |

## Hardware stack (Mark 2)

### Mechanical
- **CAD:** Fusion 360 (Mark 1) and parametric Python with [manifold3d](https://github.com/elalish/manifold) (Mark 2: every part is generated, exported and fit-checked by script)
- **3D printer:** Bambu Lab P1S
- **Filament:** PETG for load-bearing parts
- **Fasteners:** M3 and M2.5 screws only

### Electronics and motion
- **Motors:** 4x NEMA 17 (0.38 N·m), 1x NEMA 11, 1x SG90 servo
- **Drivers:** 5x BIGTREETECH TMC2209 V1.3
- **Microcontroller:** Arduino Mega 2560
- **Power:** 12 V supply

### Phase 2: autonomy (planned)
- **Single-board computer:** Raspberry Pi 4 (4 GB)
- **Camera:** Raspberry Pi Camera Module v3
- **Position feedback:** rotary encoders (one per joint)
- **Grasp detection:** force-sensitive resistor (FSR402)

## Software stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| CAD | Python + manifold3d + trimesh | Parametric parts, STL export, interference and range-of-motion checks |
| Motor control | Arduino IDE (C++) | Step/direction signals to the TMC2209 drivers |
| Robot OS | ROS2 Humble | Joint state management, motion planning coordination |
| Motion planning | MoveIt2 | Inverse kinematics, collision-aware path planning |
| Computer vision | OpenCV + YOLOv8 | Real-time object detection and localization |
| ML inference | PyTorch | Custom object classification model |
| Simulation | Gazebo + RViz | Pre-deployment testing and visualization |
| RL training | Stable Baselines3 | Reinforcement learning for autonomous task learning |

## Autonomy architecture (planned)

```
Raspberry Pi 4 (high-level brain)
        |
        |- Camera -> YOLOv8 -> object detection + 3D localization
        |- MoveIt2 -> inverse kinematics + path planning
        |- Stable Baselines3 -> reinforcement learning policy
        |
        v
Arduino Mega (low-level)
        |
        |- 5x TMC2209 -> base, shoulder L/R, elbow (16:1 gearboxes), wrist
        |- SG90 gripper (PWM)
```

## Repository structure

```
6dof-robotic-arm/
├── README.md                 this file
├── mark2/                    current design
│   ├── README.md             overview, joints, parts
│   ├── stl/                  print-ready STLs (gearbox/, base_shoulder/, arm/, gripper/)
│   ├── cad/                  parametric Python source, export, fit checks, renders
│   ├── calculations/         torque_budget.py + torque_budget.csv
│   ├── docs/                 calculations.md, assembly.md, design-log.md
│   └── images/               renders, part sheets, charts
├── mark1/                    retired direct-drive design (renders + original build stages)
└── LICENSE                   MIT
```

## License

MIT. See [LICENSE](LICENSE).
