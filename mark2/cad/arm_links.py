"""Mark 2 upper arm + forearm (+ elbow keeper) for the printed 16:1 gearboxes.
Arm frame: shoulder axis = x-axis through origin, arm points +z. Elbow axis at z = L1.
Forearm frame: elbow axis = x-axis through origin, forearm points +z, wrist face at z = L2.
Print orientation for both links: lying flat, y vertical.
"""
import math, numpy as np
from manifold3d import Manifold, CrossSection
import gearbox as G
from gearbox import cyl, extrude, box, hexagon_cs
from base_shoulder import pocket_local, LID_TOP

SEG = 128
L1 = 190.0      # shoulder -> elbow
L2 = 159.0      # elbow -> wrist face
HEX_SOCK = G.HEX_AF + 0.25

# ---------- shape helpers ----------
def xcyl(r, x0, x1, seg=SEG):
    return Manifold.cylinder(x1 - x0, r, r, seg).rotate((0, 90, 0)).translate((x0, 0, 0))

def rdisc_x(r, x0, x1, rr, seg=SEG, steps=4):
    """Disc along x with rounded edges (radius rr)."""
    parts = []
    for i in range(steps + 1):
        t = math.radians(90 * i / steps)
        rad = r - rr + rr * math.cos(t)
        dx = rr - rr * math.sin(t)
        parts.append(xcyl(rad, x0 + dx, x1 - dx, seg))
    return Manifold.batch_hull(parts)

def rbox(x0, x1, y0, y1, z0, z1, rr):
    pts = []
    s = Manifold.sphere(rr, 24)
    for x in (x0 + rr, x1 - rr):
        for y in (y0 + rr, y1 - rr):
            for z in (z0 + rr, z1 - rr):
                pts.append(s.translate((x, y, z)))
    return Manifold.batch_hull(pts)

def xhex(af, x0, x1, vertex_up=True):
    h = hexagon_cs(af)                       # vertices at 30+60k deg in its plane
    m = Manifold.extrude(h, x1 - x0).rotate((0, 90, 0))   # plane (x,y)->(.., y), z-> x ; local x -> -z
    # after rotation: hexagon local x -> world -z, local y -> world y ; vertex at 90deg (local y) -> world y
    return m.translate((x0, 0, 0))

def stadium_y(x_half, z0, z1, y0=-60, y1=60):
    """Through-window along y, stadium outline in x-z."""
    r = x_half
    return Manifold.batch_hull([
        Manifold.cylinder(y1 - y0, r, r, 64).rotate((-90, 0, 0)).translate((0, y0, z0 + r)),
        Manifold.cylinder(y1 - y0, r, r, 64).rotate((-90, 0, 0)).translate((0, y0, z1 - r))])

# ---------- elbow gearbox placement (arm frame) ----------
X_MF_E = -30.0          # elbow motor face (motor on -x side)
def to_elbow(m):        # gearbox local (motor face z=0, output +z, flats at local y) -> arm frame
    return m.rotate((0, 90, 0)).translate((X_MF_E, 0, L1))
U_LIP1 = LID_TOP + 2.0
X_SLEEVE1 = X_MF_E + U_LIP1      # 19.0  sleeve end (lip outer face)
SLEEVE_R = 39.0
KEEP_HOLE_R = 35.6

# ================= UPPER ARM =================
HUB_R = 30.0
HUB_W = 16.0             # half width
NECK_R = 22.0

hub = rdisc_x(HUB_R, -HUB_W, HUB_W, 3.0)
neck = rdisc_x(NECK_R, -HUB_W, HUB_W, 3.0).translate((0, 0, L1))
ua = Manifold.batch_hull([hub, neck])
sleeve = rdisc_x(SLEEVE_R, X_MF_E, X_SLEEVE1, 2.0).translate((0, 0, L1))
ua = ua + sleeve
# lightening windows (vertical when printed)
ua -= stadium_y(8.5, 38, 92)
ua -= stadium_y(7.0, 104, 150)
# shoulder hex sockets both faces + axial M3 hole
ua -= xhex(HEX_SOCK, HUB_W - 7.0, HUB_W + 1)
ua -= xhex(HEX_SOCK, -HUB_W - 1, -HUB_W + 7.0)
ua -= xcyl(1.7, -HUB_W - 1, HUB_W + 1, 32)
# elbow gearbox pocket + lip hole (teardrop pointing +y = up when printed)
tear = CrossSection.circle(10.0, 64) + CrossSection([[(-7.07, 7.07), (7.07, 7.07), (0, 14.14)]])
pocket = pocket_local(-10, LID_TOP) + extrude(tear, LID_TOP - 0.5, U_LIP1 + 1)
ua -= to_elbow(pocket)
for k in range(4):
    a = math.radians(90 * k)
    ua -= (xcyl(1.4, X_MF_E - 1, X_MF_E + 12, 24)
           .translate((0, KEEP_HOLE_R * math.cos(a), KEEP_HOLE_R * math.sin(a) + L1)))
upper_arm = ua

# ================= ELBOW KEEPER =================
KEEP_R = 43.0
keeper_e = rdisc_x(KEEP_R, X_MF_E - 3.0, X_MF_E, 1.0).translate((0, 0, L1)) - box(X_MF_E - 4, X_MF_E + 1, -21.75, 21.75, L1 - 21.75, L1 + 21.75)
for k in range(4):
    a = math.radians(90 * k)
    keeper_e -= xcyl(1.7, X_MF_E - 4, X_MF_E + 1, 24).translate((0, KEEP_HOLE_R * math.cos(a), KEEP_HOLE_R * math.sin(a) + L1))

# ================= FOREARM (forearm frame) =================
ARM_R = 47.0
HEXARM = (X_SLEEVE1 + 0.5, X_SLEEVE1 + 11.5)       # 19.5 .. 30.5
RINGARM = (X_MF_E + 0.5, X_MF_E + 10.5)             # -29.5 .. -19.5
RING_BORE = SLEEVE_R + 0.4
GAP_R = 48.0
TIP = 20.0               # wrist housing half size
hexdisc = rdisc_x(ARM_R, *HEXARM, 3.0)
ringdisc = rdisc_x(ARM_R, *RINGARM, 3.0)
wrist = rbox(-TIP, TIP, -TIP, TIP, L2 - 40, L2, 5.0)
mid = rbox(-21, 21, -18, 18, 72, 88, 6.0)
fa = Manifold.batch_hull([hexdisc, ringdisc, mid]) + Manifold.batch_hull([mid, wrist])
# open the middle so it clears the elbow knuckle + upper-arm neck
fa -= xcyl(GAP_R, HEXARM[0] - 39.0, HEXARM[0], SEG)        # x from -19.5 to 19.5
# ring bore riding on the sleeve, flat-topped (prints without support)
_t = RING_BORE / math.sqrt(2); _top = SLEEVE_R + 0.6; _w = RING_BORE * math.sqrt(2) - _top
_tear = CrossSection.circle(RING_BORE, SEG) + CrossSection([[(-_t, _t), (_t, _t), (_w, _top), (-_w, _top)]])
# CrossSection is (x,y) -> we need it in the (z? y) plane: extrude along local z then rotate so local z -> world x, local y -> world y
bore = Manifold.extrude(_tear, RINGARM[1] - RINGARM[0] + 2).rotate((0, 90, 0)).translate((RINGARM[0] - 1, 0, 0))
fa -= bore
# hex socket for elbow output
fa -= xhex(HEX_SOCK, HEXARM[0] - 0.01, HEXARM[0] + 7.0)
fa -= xcyl(1.7, HEXARM[0], HEXARM[1] + 1, 32)
# NEMA 11 pocket (motor face at wrist end plate), insertion window behind it
END_T = 3.0
POCKET = 28.4
fa -= box(-POCKET / 2, POCKET / 2, -POCKET / 2, POCKET / 2, L2 - END_T - 44, L2 - END_T)
# window: NEMA 11 (body up to ~46 mm + boss + shaft up to ~24 mm) goes in sideways, then slides
# forward through the face plate. Square-cornered (r=3) so the full 30.6 mm width is usable.
WIN_X = 15.3; WIN_Z1 = L2 - END_T; WIN_Z0 = WIN_Z1 - 74.0
fa -= Manifold.batch_hull([Manifold.cylinder(120, 3.0, 3.0, 24).rotate((-90, 0, 0)).translate((sx * (WIN_X - 3.0), -60, z))
                           for sx in (-1, 1) for z in (WIN_Z0 + 3.0, WIN_Z1 - 3.0)])
fa -= stadium_y(8.0, 52, WIN_Z0 - 7.0)
pilot = CrossSection.circle(11.25, 64) + CrossSection([[(-7.95, 7.95), (7.95, 7.95), (0, 15.9)]])
fa -= extrude(pilot, L2 - END_T - 1, L2 + 1)
for sx in (-11.5, 11.5):
    for sy in (-11.5, 11.5):
        fa -= cyl(1.35, L2 - END_T - 1, L2 + 1, 24).translate((sx, sy, 0))
# carve clearance so the elbow can fold to +/-ELBOW_MAX against the upper-arm neck
ELBOW_MAX = 130
_body = Manifold.batch_hull([rdisc_x(HUB_R + 1, -HUB_W - 1, HUB_W + 1, 3.0), rdisc_x(NECK_R + 1, -HUB_W - 1, HUB_W + 1, 3.0).translate((0, 0, L1))]).translate((0, 0, -L1))
_sweep = [ _body.rotate((-th, 0, 0)) for th in list(range(88, ELBOW_MAX + 1, 3)) + list(range(-ELBOW_MAX, -87, 3)) ]
fa -= Manifold.batch_boolean(_sweep, __import__('manifold3d').OpType.Add)
forearm = fa

def nema11_local(length=34.0):
    return box(-14.1, 14.1, -14.1, 14.1, L2 - END_T - length, L2 - END_T) + cyl(11.0, L2 - END_T - 0.01, L2 - END_T + 1.5) + cyl(2.5, L2 - 1, L2 + 20, 24)

if __name__ == '__main__':
    for n, m in [('upper_arm', upper_arm), ('forearm', forearm), ('keeper_e', keeper_e)]:
        print(n, m.status(), round(m.volume() / 1000, 1), 'cm3', np.round(m.bounding_box(), 1), 'genus', m.genus())
