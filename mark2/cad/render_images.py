"""Render the Mark 2 images used in the docs (software z-buffer, no GPU needed).

    python render_images.py            # writes ../images/
"""
import os, math, numpy as np, trimesh
from PIL import Image, ImageDraw, ImageFont
from manifold3d import Manifold
import gearbox as G
import base_shoulder as B
import arm_links as A
from gearbox import cyl
from zrender import render

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', 'images')
PARTS = os.path.join(IMG, 'parts')
os.makedirs(PARTS, exist_ok=True)

PRINT = (86, 132, 176)     # printed structure
GEAR = (230, 160, 60)      # gearbox internals
LIGHT = (205, 210, 216)    # gearbox housing / lid
DARK = (55, 58, 66)        # motors
ACCENT = (235, 150, 40)    # keepers / retainer
GRIP = (120, 170, 130)

# ---- gripper (from the user's own design, loaded from the STLs) ----
def gripper_meshes():
    out = []
    d = os.path.join(HERE, '..', 'stl', 'gripper')
    for f in sorted(os.listdir(d)):
        t = trimesh.load(os.path.join(d, f))
        V = t.vertices.copy()
        # gripper frame: x 0..60 (centre 30), fingers toward +y, hub at y=-54, z centre 20
        V = np.c_[V[:, 0] - 30.0, V[:, 2] - 20.0, V[:, 1] + 54.0 + A.L2 + 5.0]
        out.append((V[t.faces], f))
    return out

class TriSet:
    """Minimal stand-in for a Manifold in zrender: carries triangles."""
    def __init__(self, tris): self.tris = tris
    def to_mesh(self):
        class M: pass
        m = M(); n = len(self.tris)
        m.vert_properties = self.tris.reshape(-1, 3); m.tri_verts = np.arange(n * 3).reshape(n, 3)
        return m
    def rot_x(self, deg, about_z):
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        V = self.tris.reshape(-1, 3).copy(); V[:, 2] -= about_z
        y, z = V[:, 1].copy(), V[:, 2].copy()
        V[:, 1] = c * y - s * z; V[:, 2] = s * y + c * z; V[:, 2] += about_z
        return TriSet(V.reshape(-1, 3, 3))
    def translate(self, v): return TriSet(self.tris + np.array(v))

def full_arm(sh=-35, el=-70, with_gripper=True):
    P = G.parts_assembled
    gba = P['housing'] + P['lid'] + P['output']
    mot17 = B.motor_local(40)
    Z_A, L1 = B.Z_A, A.L1
    W = lambda m: m.translate((0, 0, Z_A))
    def at_sh(m, th): return m.translate((0, 0, -Z_A)).rotate((th, 0, 0)).translate((0, 0, Z_A))
    def fa_pose(m): return m.rotate((el, 0, 0)).translate((0, 0, Z_A + L1))
    arm = [(W(A.upper_arm), PRINT), (W(A.keeper_e), ACCENT), (W(A.to_elbow(gba)), LIGHT), (W(A.to_elbow(mot17)), DARK),
           (fa_pose(A.forearm), PRINT), (fa_pose(A.nema11_local()), DARK)]
    arm = [(at_sh(m, sh), c) for m, c in arm]
    if with_gripper:
        for tris, _ in gripper_meshes():
            ts = TriSet(tris).rot_x(el, 0).translate((0, 0, Z_A + L1))   # forearm pose (tris already in forearm frame)
            arm.append((ts.rot_x(sh, Z_A), GRIP))
    fixed = [(B.base, PRINT), (B.retainer.rotate((0, 0, -B.TURN)), ACCENT), (B.tt, PRINT),
             (B.keeper_r, ACCENT), (B.keeper_l, ACCENT),
             (gba.translate((0, 0, B.Z_M)), LIGHT), (mot17.translate((0, 0, B.Z_M)), DARK),
             (B.to_right(gba), LIGHT), (B.to_left(gba), LIGHT), (B.to_right(mot17), DARK), (B.to_left(mot17), DARK)]
    return fixed + arm

def part(name, m, color=PRINT, az=-40, el=25, size=520):
    p = os.path.join(PARTS, name + '.png')
    render([(m, color)], out=p, az=az, el=el, W=size, H=size)
    return p

def label_grid(paths, labels, cols, out, cell=520):
    rows = math.ceil(len(paths) / cols)
    sheet = Image.new('RGB', (cols * cell, rows * (cell + 40)), 'white')
    d = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype('DejaVuSans.ttf', 24)
    except Exception: font = ImageFont.load_default()
    for i, (p, l) in enumerate(zip(paths, labels)):
        r, c = divmod(i, cols)
        sheet.paste(Image.open(p).resize((cell, cell)), (c * cell, r * (cell + 40)))
        d.text((c * cell + 16, r * (cell + 40) + cell + 6), l, fill=(30, 30, 30), font=font)
    sheet.save(out)

if __name__ == '__main__':
    items = full_arm()
    render(items, out=os.path.join(IMG, 'mark2_assembly_front.png'), az=-40, el=15, W=1000, H=1000)
    render(items, out=os.path.join(IMG, 'mark2_assembly_back.png'), az=50, el=20, W=1000, H=1000)
    # base + shoulder close-up and cutaway
    fixed = full_arm(with_gripper=False)[:11]
    render(fixed, out=os.path.join(IMG, 'base_shoulder.png'), az=-30, el=18, W=900, H=900)
    cut = Manifold.cube((400, 200, 400)).translate((-200, -200, -10))
    render([(m - cut, c) for m, c in fixed], out=os.path.join(IMG, 'base_shoulder_section.png'), az=-15, el=12, W=900, H=900)

    P = G.parts_assembled
    gp = []
    gp.append(part('gb_housing', G.housing, LIGHT))
    gp.append(part('gb_lid', G.lid, LIGHT, el=40))
    gp.append(part('gb_sun1_motor', G.sun1, GEAR, el=45))
    gp.append(part('gb_sun2', G.sun2, GEAR, el=35))
    gp.append(part('gb_planet', G.planet(G.Z_S1), GEAR, el=45))
    gp.append(part('gb_carrier1', G.carrier1.rotate((180, 0, 0)), GEAR, el=35))
    gp.append(part('gb_carrier2', G.carrier2.rotate((180, 0, 0)), GEAR, el=35))
    gp.append(part('gb_output', G.output, GEAR, el=30))
    label_grid(gp, ['housing (ring gear)', 'lid (twist-lock)', 'sun 1 (motor shaft)', 'sun 2', 'planet (x6)', 'carrier 1', 'carrier 2', 'output (12 mm hex)'],
               4, os.path.join(IMG, 'gearbox_parts.png'), cell=400)

    ap = []
    ap.append(part('base', B.base, az=-30, el=30))
    ap.append(part('shoulder_turntable', B.tt, az=-35, el=20))
    ap.append(part('retainer_segment', B.retainer_segments[0], ACCENT, az=90, el=35))
    ap.append(part('shoulder_keeper', B.keeper.rotate((0, -90, 0)), ACCENT, el=60))
    ap.append(part('upper_arm', A.upper_arm, az=-55, el=20))
    ap.append(part('forearm', A.forearm, az=-55, el=20))
    ap.append(part('forearm_back', A.forearm, az=125, el=25))
    ap.append(part('elbow_keeper', A.keeper_e, ACCENT, az=-60, el=10))
    label_grid(ap, ['base', 'turntable + shoulder', 'retainer segment (x3)', 'shoulder keeper (x2)', 'upper arm', 'forearm', 'forearm (other side)', 'elbow keeper'],
               4, os.path.join(IMG, 'structure_parts.png'), cell=400)

    gm = gripper_meshes()
    render([(TriSet(t).translate((0, 0, -A.L2)), GRIP) for t, _ in gm], out=os.path.join(PARTS, 'gripper.png'), az=-40, el=25, W=600, H=600)
    print('done')
