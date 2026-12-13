"""Fully printed 16:1 two-stage planetary gearbox for NEMA 17.
Units: mm. Motor face at z=0, gearbox grows in +z.
"""
import math, numpy as np
import manifold3d as mf
from manifold3d import Manifold, CrossSection

SEG = 128
# ---------------- parameters ----------------
M = 1.5            # module
PA = math.radians(25)
HA = 0.85          # addendum coefficient (shortened for thicker tips)
HF = 1.25          # dedendum coefficient
ZS, ZP, ZR = 12, 12, 36
BACKLASH = 0.25    # total arc backlash per mesh at pitch circle (mm)
FACE = 10.0        # gear face width
AX = 0.4           # axial running clearance
PIN_D = 6.0
PIN_HOLE = 6.5
CARRIER_R = 25.0
A = (ZS + ZP) * M / 2          # centre distance = 18
RING_R = ZR * M / 2            # 27
HOUSING_R = 32.0
FLAT = 31.0                     # anti-rotation flats at y = +/-31
BORE_R = 26.0                   # smooth bore above ring

# z stack
Z_FLOOR = 9.5
Z_S1 = Z_FLOOR + AX              # 9.9  stage-1 gears bottom
Z_C1 = Z_S1 + FACE + AX          # 20.3 carrier-1 plate bottom
C_T = 4.0                        # carrier plate thickness
Z_S2 = Z_C1 + C_T                # 24.3 sun-2 bottom (on carrier 1)
Z_P2 = Z_S2 + AX                 # 24.7 planets-2 bottom
Z_C2 = Z_P2 + FACE + AX          # 35.1 carrier-2 plate bottom
Z_RING_TOP = Z_C2 + 0.5          # ring teeth stop
Z_LID = Z_C2 + C_T + AX          # 39.5 lid plug bottom
Z_TOP = Z_LID + 5.0              # 44.5 housing top
LID_FLANGE = 2.5
HUB_R = 9.0
HEX_AF = 12.0
HEX_LEN = 8.0


def inv(a):
    return math.tan(a) - a


def gear_poly(z, m, add_c, ded_c, thick_adj, pa=PA, npts=12, rot=0.0):
    """External involute gear outline (CCW). thick_adj: change of tooth arc thickness at pitch (mm)."""
    r = z * m / 2
    rb = r * math.cos(pa)
    ra = r + add_c * m
    rf = r - ded_c * m
    psi_p = math.pi / (2 * z) + thick_adj / (2 * r)
    def half(rho):
        rho = max(rho, rb)
        return psi_p + inv(pa) - inv(math.acos(min(1.0, rb / rho)))
    r0 = max(rf, rb)
    radii = [r0 + (ra - r0) * i / npts for i in range(npts + 1)]
    pts = []
    for k in range(z):
        c = 2 * math.pi * k / z + rot
        right = [(rho, c - half(rho)) for rho in radii]          # lower-angle flank, root->tip
        if rf < rb:
            right = [(rf, c - half(rb))] + right
        th = half(ra)
        tip = [(ra, c - th + 2 * th * t / 4) for t in range(1, 4)]
        left = [(rho, c + half(rho)) for rho in reversed(radii)]  # tip->root
        if rf < rb:
            left = left + [(rf, c + half(rb))]
        a0 = c + half(r0)
        a1 = c + 2 * math.pi / z - half(r0)
        root = [(rf, a0 + (a1 - a0) * t / 6) for t in range(1, 6)]
        for rho, a in right + tip + left + root:
            pts.append((rho * math.cos(a), rho * math.sin(a)))
    return pts


def gear_cs(z, m, add_c, ded_c, thick_adj, rot=0.0):
    return CrossSection([gear_poly(z, m, add_c, ded_c, thick_adj, rot=rot)])


def cyl(r, z0, z1, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, r, seg).translate((0, 0, z0))


def extrude(cs, z0, z1):
    return Manifold.extrude(cs, z1 - z0).translate((0, 0, z0))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def sector_cs(r_in, r_out, a0_deg, a1_deg, n=24):
    a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
    outer = [(r_out * math.cos(a0 + (a1 - a0) * i / n), r_out * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    inner = [(r_in * math.cos(a1 - (a1 - a0) * i / n), r_in * math.sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)]
    return CrossSection([outer + inner])


def hexagon_cs(af):
    R = af / math.sqrt(3)
    return CrossSection([[(R * math.cos(math.radians(30 + 60 * i)), R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]])


def chamfer_cut(r_out, z_face, depth, up=True):
    """Ring-shaped 45 deg chamfer cutter for a cylinder edge (removes material outside a cone)."""
    big = r_out + 5
    if up:   # bottom edge chamfer
        cone = Manifold.cylinder(depth + 5, r_out - depth, r_out + 5, SEG).translate((0, 0, z_face))
    else:
        cone = Manifold.cylinder(depth + 5, r_out + 5, r_out - depth, SEG).translate((0, 0, z_face - depth - 5))
    return cyl(big, cone.bounding_box()[2], cone.bounding_box()[5]) - cone


half_bl = BACKLASH / 2
EXT = dict(add_c=HA, ded_c=HF, thick_adj=-half_bl)

# ---------------- sun 1 (on motor shaft) ----------------
def d_bore(z0, z1):
    c = CrossSection.circle(2.6, 64) ^ CrossSection.square((10, 10)).translate((-7.9, -5))  # flat at x=2.1
    return extrude(c, z0 - 1, z1 + 1)

sun1 = extrude(gear_cs(ZS, M, **EXT), Z_S1, Z_S1 + FACE) - d_bore(Z_S1, Z_S1 + FACE)

# ---------------- planet ----------------
def planet(z0):
    g = extrude(gear_cs(ZP, M, **EXT, rot=math.pi / ZP), z0, z0 + FACE)
    return g - cyl(PIN_HOLE / 2, z0 - 1, z0 + FACE + 1, 48)

PLANET_ANG = [90, 210, 330]
def planet_xy(i):
    a = math.radians(PLANET_ANG[i]); return (A * math.cos(a), A * math.sin(a))

# ---------------- carriers ----------------
def carrier_pins(z_plate):
    pins = []
    for i in range(3):
        x, y = planet_xy(i)
        p = cyl(PIN_D / 2, z_plate - FACE, z_plate + 0.01, 48)
        # small fillet-ish collar at pin root
        p += Manifold.cylinder(1.2, PIN_D / 2, PIN_D / 2 + 1.2, 48).mirror((0, 0, 1)).translate((0, 0, z_plate)) if False else Manifold()
        # tip chamfer
        tip = Manifold.cylinder(0.6, PIN_D / 2 - 0.6, PIN_D / 2, 48).translate((0, 0, z_plate - FACE))
        p = (p - cyl(PIN_D, z_plate - FACE - 1, z_plate - FACE + 0.6)) + tip
        pins.append(p.translate((x, y, 0)))
    return Manifold.batch_boolean(pins, mf.OpType.Add)

HEX_FIT = 0.25   # added to across-flats of hex sockets
S2_HEX = 16.0    # sun-2 key into carrier-1
OUT_HEX = 20.0   # output key into carrier-2 (bigger than lid hole -> captive)

carrier1 = cyl(CARRIER_R, Z_C1, Z_C1 + C_T) + carrier_pins(Z_C1)
carrier1 -= extrude(hexagon_cs(S2_HEX + HEX_FIT), Z_C1 - 1, Z_C1 + C_T + 1)

sun2 = extrude(hexagon_cs(S2_HEX), Z_C1 + 0.0, Z_S2 + 0.01) + extrude(gear_cs(ZS, M, **EXT), Z_S2, Z_S2 + FACE + AX)
sun2 -= cyl(3.0, Z_C1 - 1, Z_S2 + FACE + 2, 48)   # 6 mm clearance for motor shaft tip (shafts up to ~34 mm long)

carrier2 = cyl(CARRIER_R, Z_C2, Z_C2 + C_T) + carrier_pins(Z_C2)
carrier2 -= extrude(hexagon_cs(OUT_HEX + HEX_FIT), Z_C2 - 1, Z_C2 + C_T + 1)

Z_HEX0 = Z_TOP + LID_FLANGE + 0.6
Z_OUT_TOP = Z_HEX0 + HEX_LEN
output = extrude(hexagon_cs(OUT_HEX), Z_C2, Z_C2 + C_T) \
    + cyl(HUB_R, Z_C2 + C_T - 0.01, Z_HEX0 + 0.01) \
    + extrude(hexagon_cs(HEX_AF), Z_HEX0, Z_OUT_TOP)
output -= cyl(1.7, Z_C2 - 1, Z_OUT_TOP + 1, 32)   # through hole, optional M3 retention screw
output -= chamfer_cut(HEX_AF / math.sqrt(3), Z_OUT_TOP, 0.8, up=False)

# ---------------- housing ----------------
LUG_ANG = [90, 210, 330]
LUG_W = 24.0
LUG_R = 28.2
SLOT_R = 28.6
SLOT_W = 28.0
LUG_Z0, LUG_Z1 = Z_LID + 1.5, Z_LID + 4.0     # 41.0 .. 43.5
GROOVE_Z0, GROOVE_Z1 = LUG_Z0 - 0.3, LUG_Z1 + 0.3
TURN = 45.0     # degrees of twist to lock (clockwise seen from top)

housing = cyl(HOUSING_R, 0, Z_TOP) ^ box(-40, 40, -FLAT, FLAT, -1, Z_TOP + 1)
# motor pilot recess + shaft hole
housing -= cyl(11.3, -1, 2.3)
housing -= cyl(4.75, -1, Z_FLOOR + 1)
# motor screws M3 on 31 mm square, counterbored from inside
for sx in (-15.5, 15.5):
    for sy in (-15.5, 15.5):
        housing -= cyl(1.7, -1, Z_FLOOR + 1, 32).translate((sx, sy, 0))
        housing -= cyl(3.1, Z_FLOOR - 3.5, Z_FLOOR + 1, 48).translate((sx, sy, 0))
# ring gear cavity: shape of an external gear with ZR teeth, addendum=HF (out), dedendum=HA (in), teeth thickened
ring_cav = gear_cs(ZR, M, add_c=HF, ded_c=HA, thick_adj=+half_bl, rot=math.pi / ZR)
housing -= extrude(ring_cav, Z_FLOOR, Z_RING_TOP)
# smooth bore above ring
housing -= cyl(BORE_R, Z_RING_TOP - 0.01, Z_TOP + 1)
# bayonet: entry slots + locking groove + detent bump
for a in LUG_ANG:
    housing -= extrude(sector_cs(BORE_R - 0.5, SLOT_R, a - SLOT_W / 2, a + SLOT_W / 2), GROOVE_Z0, Z_TOP + 1)
    housing -= extrude(sector_cs(BORE_R - 0.5, SLOT_R, a - SLOT_W / 2 - TURN, a + SLOT_W / 2 - 2), GROOVE_Z0, GROOVE_Z1)
    # detent bump the lug clicks past just before the end of travel
    b = a - TURN + LUG_W / 2 + 4
    housing += extrude(sector_cs(LUG_R - 0.15, SLOT_R + 0.1, b - 1.5, b + 1.5), GROOVE_Z0, GROOVE_Z1)

# ---------------- lid ----------------
lid = cyl(BORE_R - 0.3, Z_LID, Z_TOP) + (cyl(HOUSING_R - 0.5, Z_TOP, Z_TOP + LID_FLANGE) ^ box(-40, 40, -FLAT + 0.5, FLAT - 0.5, Z_TOP - 1, Z_TOP + LID_FLANGE + 1))
for a in LUG_ANG:
    lid += extrude(sector_cs(BORE_R - 0.6, LUG_R, a - LUG_W / 2, a + LUG_W / 2), LUG_Z0, LUG_Z1)
lid -= cyl(HUB_R + 0.35, Z_LID - 1, Z_TOP + LID_FLANGE + 1)
# grip notches on flange
for k in range(18):
    ang = 360 / 18 * k
    lid -= cyl(1.4, Z_TOP - 0.5, Z_TOP + LID_FLANGE + 1, 24).translate((HOUSING_R - 0.5, 0, 0)).rotate((0, 0, ang))
# arrow mark aligned with lug 0
lid -= extrude(CrossSection([[(0, 21), (-2, 17), (2, 17)]]), Z_TOP + LID_FLANGE - 0.6, Z_TOP + LID_FLANGE + 1)

parts_assembled = {
    'housing': housing,
    'sun1': sun1,
    'planet_s1_a': planet(Z_S1).translate((*planet_xy(0), 0)),
    'planet_s1_b': planet(Z_S1).translate((*planet_xy(1), 0)),
    'planet_s1_c': planet(Z_S1).translate((*planet_xy(2), 0)),
    'carrier1': carrier1,
    'sun2': sun2,
    'planet_s2_a': planet(Z_P2).translate((*planet_xy(0), 0)),
    'planet_s2_b': planet(Z_P2).translate((*planet_xy(1), 0)),
    'planet_s2_c': planet(Z_P2).translate((*planet_xy(2), 0)),
    'carrier2': carrier2,
    'output': output,
    'lid': lid,
}

if __name__ == '__main__':
    for k, p in parts_assembled.items():
        print(f'{k:18s} status={p.status()} vol={p.volume()/1000:.2f}cm3 bbox={np.round(p.bounding_box(),2)} genus={p.genus()}')
