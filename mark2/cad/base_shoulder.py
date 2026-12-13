"""Mark 2 base, 3-piece retainer ring, turntable+shoulder and keeper plates for the 16:1 gearbox arm.
World frame: table at z=0, base yaw axis = z, shoulder axis parallel to x.
"""
import math, numpy as np
from manifold3d import Manifold, CrossSection
import gearbox as G
from gearbox import cyl, extrude, box, sector_cs, hexagon_cs

SEG = 160
def rbox(x0, x1, y0, y1, z0, z1, rr):
    s_ = Manifold.sphere(rr, 24)
    return Manifold.batch_hull([s_.translate((x, y, z)) for x in (x0 + rr, x1 - rr) for y in (y0 + rr, y1 - rr) for z in (z0 + rr, z1 - rr)])
# ---- gearbox interface (local frame: motor face z=0, output +z) ----
GB_R = G.HOUSING_R          # 32
GB_FLAT = G.FLAT            # 31
GB_TOP = G.Z_TOP            # 44.5 housing top
LID_TOP = G.Z_TOP + G.LID_FLANGE   # 47.0
HEX_AF = G.HEX_AF           # 12
FIT = 0.3                   # radial clearance for pockets

def pocket_local(u0, u_lip):
    """Pocket that receives a gearbox (+ lid), in gearbox local coords. u0: outer open end."""
    body = (cyl(GB_R + FIT, u0, GB_TOP - 3, SEG) ^ box(-60, 60, -(GB_FLAT + 0.15), GB_FLAT + 0.15, u0 - 1, GB_TOP))
    lidz = (cyl(GB_R + FIT, GB_TOP - 3.01, u_lip, SEG) ^ box(-60, 60, -(GB_FLAT + 0.8), GB_FLAT + 0.8, GB_TOP - 4, u_lip + 1))
    return body + lidz

# ============ BASE (fixed) ============
Z_M = 55.0                    # motor face height in base
Z_TRACK = Z_M + LID_TOP + 1.0 # 103: turntable underside / bearing track
TT_R = 70.0                   # turntable flange radius
RIM_R0, RIM_R1 = TT_R + 0.4, 75.0
Z_RIM = Z_TRACK + 2.0         # 105
FOOT_R, FOOT_T = 85.0, 5.0

base = cyl(FOOT_R, 0, FOOT_T, SEG)
base += cyl(40, 0, 60, SEG)
base += Manifold.cylinder(35, 40, 75, SEG).translate((0, 0, 60))          # 45 deg flare
base += cyl(RIM_R1, 95, Z_RIM, SEG)
# motor cavity below ledge, ledge, gearbox pocket above
base -= cyl(33.0, -1, Z_M - 4, SEG)
base -= cyl(30.6, Z_M - 4.1, Z_M + 0.1, SEG)                             # ledge hole (motor corners r=29.9)
base -= pocket_local(0, LID_TOP + 0.6).translate((0, 0, Z_M))
base -= cyl(GB_R + FIT, Z_M + LID_TOP, Z_RIM + 1, SEG)                     # clearance above lid
# bearing recess (track) for turntable flange
base -= cyl(RIM_R0, Z_TRACK, Z_RIM + 1, SEG)
# cable exit slot and bench screw holes
base -= box(-11, 11, 25, 90, -1, 18)
for k in range(4):
    a = math.radians(45 + 90 * k)
    base -= cyl(2.4, -1, FOOT_T + 1, 32).translate((78 * math.cos(a), 78 * math.sin(a), 0))
    base -= cyl(4.6, FOOT_T - 0.01, 60, 48).translate((78 * math.cos(a), 78 * math.sin(a), 0)) ^ (cyl(FOOT_R + 5, FOOT_T - 0.02, 61) - cyl(40.5, 0, 62))
# bayonet for retainer on rim outer wall
LUG_ANG = [90, 210, 330]; LUG_W = 24.0; TURN = 45.0
R_LUG_IN = RIM_R1 - 2.2             # 72.8: lug inner tip radius
R_SLOT = R_LUG_IN - 0.4             # 72.4
GZ0, GZ1 = 96.5, 99.8               # groove (lugs 96.8..99.5)
for a in LUG_ANG:
    base -= extrude(sector_cs(R_SLOT, RIM_R1 + 1, a - 14, a + 14), GZ0, Z_RIM + 1)
    base -= extrude(sector_cs(R_SLOT, RIM_R1 + 1, a - 14 - TURN, a + 12), GZ0, GZ1)
    b = a - TURN + LUG_W / 2 + 4
    base += extrude(sector_cs(R_SLOT - 0.1, R_LUG_IN + 0.15, b - 1.5, b + 1.5), GZ0, GZ1)

# ============ RETAINER RING (3 pieces) ============
# The shoulder cheeks are part of the turntable print, so a one-piece ring could never be
# lowered over them. Instead the ring is 3 identical 120-deg pieces. Each one slides in
# horizontally at its final height (its lug enters a notch in the base rim, its lip passes
# over the turntable flange), then the assembled ring is twisted TURN deg clockwise to lock.
LIP_R0 = 62.0
Z_LIP0 = Z_TRACK + 6.0 + 0.3        # turntable flange is 6 thick
RET_T = 3.0
SEG_HALF = 60.0 - 0.25              # leaves ~0.5 mm seams

def retainer_segment(a):
    lip = extrude(sector_cs(LIP_R0, 80, a - SEG_HALF, a + SEG_HALF, n=96), Z_LIP0, Z_LIP0 + RET_T)
    skirt = extrude(sector_cs(RIM_R1 + 0.4, 80, a - SEG_HALF, a + SEG_HALF, n=96), 93, Z_LIP0 + 0.01)
    lug = extrude(sector_cs(R_LUG_IN, RIM_R1 + 0.5, a - LUG_W / 2 + 0.6, a + LUG_W / 2 - 0.6), GZ0 + 0.3, GZ1 - 0.3)
    s_ = lip + skirt + lug
    for k in range(24):                 # grip ribs on one absolute grid -> continuous look
        s_ -= cyl(1.6, 92, Z_LIP0 + RET_T + 1, 24).translate((80, 0, 0)).rotate((0, 0, 7.5 + 15 * k))
    s_ -= extrude(CrossSection([[(68.5, 3.0), (71.5, -3.0), (74.5, 3.0)]]), Z_LIP0 + RET_T - 0.6, Z_LIP0 + RET_T + 1).rotate((0, 0, a))
    return s_

retainer_segments = [retainer_segment(a) for a in LUG_ANG]   # as inserted (unlocked)
retainer = retainer_segments[0] + retainer_segments[1] + retainer_segments[2]

# ============ TURNTABLE + SHOULDER ============
Z_A = 165.0                 # shoulder axis height
X_MF = 65.5                 # motor face |x|
U_LIP0, U_LIP1 = LID_TOP, LID_TOP + 2.0   # lip in gearbox local u
X_IN = X_MF - U_LIP1        # 16.5 inner face of cheek
CH_Y = 38.0; CH_Z = 41.5

def to_right(m):   # gearbox-local -> right side (output pointing -x), flats -> world z
    return m.rotate((0, 0, 90)).rotate((0, -90, 0)).translate((X_MF, 0, Z_A))
def to_left(m):
    return m.rotate((0, 0, 90)).rotate((0, 90, 0)).translate((-X_MF, 0, Z_A))

tt = cyl(TT_R, Z_TRACK, Z_TRACK + 6.0, SEG)
# pedestal tying both cheeks together, kept inside the retainer lip until clear of it
fp = box(-X_MF, X_MF, -CH_Y, CH_Y, Z_TRACK, Z_A + CH_Z)
Z_PED0 = Z_LIP0 + RET_T + 0.3       # 112.6
Z_BLK = Z_A - CH_Z                  # 123.5
ped = cyl(60, Z_TRACK + 5.9, Z_PED0, SEG) + Manifold.cylinder(Z_BLK - Z_PED0 + 0.01, 60, 60 + (Z_BLK - Z_PED0), SEG).translate((0, 0, Z_PED0))
tt += ped ^ fp
for sgn in (1, -1):
    blk = rbox(X_IN, X_MF, -CH_Y, CH_Y, Z_BLK - 6.0, Z_A + CH_Z, 6.0) ^ box(X_IN, X_MF, -CH_Y, CH_Y, Z_BLK - 0.01, Z_A + CH_Z + 1)
    tt += blk if sgn > 0 else blk.mirror((1, 0, 0))
# hub-swing clearance between cheeks above pedestal is open by construction (block only at |x|>16.5)
# gearbox pockets + lip holes (teardrop, point up) + keeper pilot holes
tear = CrossSection.circle(10.0, 64) + CrossSection([[(-7.07, -7.07 * 0 + 7.07), (7.07, 7.07), (0, 14.14)]])
# teardrop in local frame: world +z == local -y, so point along -y
tear_local = extrude(tear.mirror((0, 1)), U_LIP0 - 0.5, U_LIP1 + 1)
for T in (to_right, to_left):
    tt -= T(pocket_local(-30, U_LIP0) + tear_local)
for sx in (1, -1):
    for (yy, zz) in [(32, 36), (-32, 36), (32, -36), (-32, -36)]:
        tt -= Manifold.cylinder(14, 1.4, 1.4, 24).rotate((0, 90, 0)).translate((sx * X_MF - (14 if sx > 0 else 0), yy, Z_A + zz))
# base gearbox output socket (hex) from underside
SOCK = 8.6
tt -= extrude(hexagon_cs(HEX_AF + 0.25), Z_TRACK - 1, Z_TRACK + SOCK)
tt -= cyl(1.7, Z_TRACK - 1, Z_BLK, 24)
# cable pass-through slots in pedestal (front/back of the motors)
for sy in (1, -1):
    tt -= box(-8, 8, sy * 44 - 6, sy * 44 + 6, Z_TRACK - 1, Z_TRACK + 7) if False else Manifold()

# ============ KEEPER PLATE (x2) ============
KT = 3.0
keeper = (rbox(-6, KT, -CH_Y, CH_Y, -CH_Z, CH_Z, 6.0) ^ box(0, KT, -CH_Y, CH_Y, -CH_Z, CH_Z)) - box(-1, KT + 1, -21.75, 21.75, -21.75, 21.75)
for (yy, zz) in [(32, 36), (-32, 36), (32, -36), (-32, -36)]:
    keeper -= Manifold.cylinder(KT + 2, 1.7, 1.7, 24).rotate((0, 90, 0)).translate((-1, yy, zz))
keeper_r = keeper.translate((X_MF, 0, Z_A))
keeper_l = keeper.mirror((1, 0, 0)).translate((-X_MF, 0, Z_A))

# ============ placeholders for checking ============
def motor_local(length=40.0):
    body = box(-21.15, 21.15, -21.15, 21.15, -length, 0)
    boss = cyl(11.0, -0.01, 2.0)
    shaft = cyl(2.5, 0, 24.0, 32)
    return body + boss + shaft

def gearbox_assembly_local():
    P = G.parts_assembled
    return Manifold.batch_boolean([P['housing'], P['lid'], P['output']], 0) if False else (P['housing'] + P['lid'] + P['output'])

if __name__ == '__main__':
    for n, m in [('base', base), ('retainer (3 pcs)', retainer), ('shoulder_turntable', tt), ('keeper', keeper)]:
        print(n, m.status(), round(m.volume() / 1000, 1), 'cm3', np.round(m.bounding_box(), 1), 'genus', m.genus())
