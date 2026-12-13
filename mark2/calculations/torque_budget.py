"""Mark 2 static torque budget (worst case: arm stretched out horizontally).

    python torque_budget.py        # prints the tables and writes torque_budget.csv + ../images/torque_*.png

Method: tau_joint = sum(m_i * g * d_i) over every part outboard of the joint, where d_i is the
horizontal distance from the joint axis to that part's centre of mass with the arm horizontal.
Required torque = static torque x safety factor (SF). A stepper is only trusted for 50 % of its
rated holding torque (torque falls with speed and with driver current), and a printed planetary
gearbox is assumed to pass ~65 % of the ideal ratio (friction), so 16:1 behaves like ~10.4:1.
"""
import csv, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
g = 9.81
SF = 2.0
USABLE = 0.5            # fraction of holding torque trusted
L1, L2 = 190.0, 159.0   # mm, shoulder->elbow, elbow->wrist face
WRIST_TO_GRIPPER = 5.0
OBJECT_G = 100.0

# name, mass (g), CoM from elbow (mm, None = not outboard of elbow), CoM from shoulder (mm), source
parts = [
    ('Upper arm link',                 150.0, None,                          0.463 * L1, 'CAD estimate, PETG 3 walls / 15 % infill'),
    ('Elbow NEMA 17 + gearbox + keeper', 442.0, 0.0,                         L1,         'motor ~305 g (3-pack weight / 3) + gearbox ~123 g + keeper ~14 g'),
    ('Forearm link',                   114.0, 0.308 * L2,                    None,       'CAD estimate'),
    ('Wrist NEMA 11',                   80.0, L2 - 20,                       None,       'weighed'),
    ('Gripper + SG90 + screws',         65.0, L2 + WRIST_TO_GRIPPER + 50,    None,       'CAD estimate'),
    ('Object (payload)',          OBJECT_G, L2 + WRIST_TO_GRIPPER + 79,    None,       'design payload, held mid-finger'),
]
rows = []
for name, mass, d_el, d_sh, src in parts:
    if d_sh is None:
        d_sh = L1 + d_el
    t_el = mass / 1000 * g * (d_el or 0) / 1000 if d_el is not None else 0.0
    t_sh = mass / 1000 * g * d_sh / 1000
    rows.append(dict(part=name, mass_g=mass, com_from_elbow_mm=d_el, com_from_shoulder_mm=round(d_sh, 1),
                     elbow_Nm=round(t_el, 3), shoulder_Nm=round(t_sh, 3), source=src))
T_el = sum(r['elbow_Nm'] for r in rows)
T_sh = sum(r['shoulder_Nm'] for r in rows)

joints = [
    # joint, motor, holding torque N.m (total), gear ratio, efficiency, static torque
    ('Elbow',    'NEMA 17 + 16:1',      0.38, 16, 0.65, T_el),
    ('Shoulder', '2x NEMA 17 + 16:1',   0.76, 16, 0.65, T_sh),
]

def report():
    print(f'{"part":36s} {"mass g":>7s} {"d_el mm":>8s} {"d_sh mm":>8s} {"elbow":>7s} {"shoulder":>8s}')
    for r in rows:
        d = '-' if r['com_from_elbow_mm'] is None else f"{r['com_from_elbow_mm']:.0f}"
        print(f"{r['part']:36s} {r['mass_g']:7.0f} {d:>8s} {r['com_from_shoulder_mm']:8.0f} {r['elbow_Nm']:7.3f} {r['shoulder_Nm']:8.3f}")
    print(f'{"TOTAL static torque (N.m)":36s} {"":7s} {"":8s} {"":8s} {T_el:7.3f} {T_sh:8.3f}\n')
    for j, mot, hold, ratio, eff, T in joints:
        need = T * SF
        avail = hold * USABLE * ratio * eff
        print(f'{j:9s} {mot:20s} needs {need:5.2f} N.m (SF {SF:g}); delivers {avail:5.2f} N.m '
              f'-> effective SF {avail / T:4.2f}; min. effective ratio {need / (hold * USABLE):4.1f}:1')
    # gripper
    mu, r_pitch = 0.4, 8.2
    F = OBJECT_G / 1000 * g * SF / (2 * mu)
    tau = 2 * F * r_pitch / 1000
    print(f'\nGripper: grip force per jaw {F:.2f} N; servo torque {tau:.3f} N.m = {tau * 10.197:.2f} kg.cm '
          f'(SG90 ~1 kg.cm usable -> margin {1 / (tau * 10.197):.1f}x)')

def write_csv():
    with open(os.path.join(HERE, 'torque_budget.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

def charts():
    img = os.path.join(HERE, '..', 'images')
    names = [r['part'] for r in rows]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    y = range(len(rows))
    ax.barh([i + 0.2 for i in y], [r['shoulder_Nm'] for r in rows], height=0.38, color='#5684b0', label='shoulder')
    ax.barh([i - 0.2 for i in y], [r['elbow_Nm'] for r in rows], height=0.38, color='#e6a03c', label='elbow')
    ax.set_yticks(list(y)); ax.set_yticklabels(names); ax.invert_yaxis()
    ax.set_xlabel('static torque contribution, arm horizontal (N·m)')
    ax.set_title(f'Where the torque goes  (shoulder total {T_sh:.2f} N·m, elbow total {T_el:.2f} N·m)')
    ax.legend(frameon=False); ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); fig.savefig(os.path.join(img, 'torque_breakdown.png'), dpi=110); plt.close(fig)

    # design history: shoulder static torque vs what the motor(s) can deliver
    hist = [  # label, shoulder static N.m, deliverable N.m (with 50 % usable)
        ('Mark 1 era\nlong links, direct', 2.89, 0.45 * 0.5),
        ('Mark 1 era\nshorter links, direct', 1.38, 0.45 * 0.5),
        ('Mark 1 era, last CAD\n2x NEMA 17, direct', 2.09, 0.76 * 0.5),
        ('Mark 2\n2x NEMA 17 + 16:1', T_sh, 0.76 * 0.5 * 16 * 0.65),
    ]
    fig, ax = plt.subplots(figsize=(9, 4))
    x = range(len(hist))
    ax.bar([i - 0.2 for i in x], [h[1] * SF for h in hist], width=0.38, color='#c8553d', label='needed (static x SF 2)')
    ax.bar([i + 0.2 for i in x], [h[2] for h in hist], width=0.38, color='#5684b0', label='motor(s) can deliver')
    ax.set_xticks(list(x)); ax.set_xticklabels([h[0] for h in hist])
    ax.set_ylabel('shoulder torque (N·m)'); ax.set_title('Shoulder: why the gearbox was needed')
    ax.legend(frameon=False); ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); fig.savefig(os.path.join(img, 'shoulder_torque_history.png'), dpi=110); plt.close(fig)

if __name__ == '__main__':
    report(); write_csv(); charts()
