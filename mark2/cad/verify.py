"""Fit checks for Mark 2 (run after changing any dimension).

    python verify.py

Every check is a boolean intersection of the real part meshes (manifold3d), so 0.000 mm^3
means the parts do not touch. Motors are modelled as plain blocks (NEMA 17: 48 mm body, the
longest common size; NEMA 11: 34 mm).
"""
import itertools, math, numpy as np
from manifold3d import Manifold
import gearbox as G
import base_shoulder as B
import arm_links as A
from gearbox import box, cyl

def vol(a, b): return (a ^ b).volume()
def ok(v, tol=0.01): return 'OK ' if v < tol else 'FAIL'

P = G.parts_assembled
print('== Gearbox ==')
bad = [(a, b) for a, b in itertools.combinations(P, 2) if vol(P[a], P[b]) > 1e-3]
print(ok(len(bad)), 'no part overlaps in the assembled gearbox', bad or '')
for stage, z0, sun in (('1', G.Z_S1, P['sun1']), ('2', G.Z_P2, P['sun2'])):
    worst = 0
    for c in np.linspace(0, 30, 31):      # carrier angle; sun = 4c, planet spin -3c in carrier frame
        s = sun.rotate((0, 0, 4 * c))
        for i in range(3):
            x, y = G.planet_xy(i)
            pl = G.planet(z0).rotate((0, 0, -3 * c)).translate((x, y, 0)).rotate((0, 0, c))
            worst = max(worst, vol(s, pl) + vol(pl, P['housing']))
    print(ok(worst), f'stage {stage} gears mesh through a full tooth cycle (worst overlap {worst:.3f} mm3)')

print('== Base + shoulder ==')
GBA = P['housing'] + P['lid'] + P['output']
MOT = B.motor_local(48.0)
top = B.tt + B.to_right(GBA + MOT) + B.to_left(GBA + MOT) + B.keeper_r + B.keeper_l
fixed = B.base + (P['housing'] + P['lid'] + MOT).translate((0, 0, B.Z_M))
print(ok(vol(top, fixed)), 'turntable, shoulder gearboxes and keepers clear the base')
placed = Manifold()
for a, s in zip(B.LUG_ANG, B.retainer_segments):
    u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    w = max(vol(s.translate((u[0] * d, u[1] * d, 0)), top + fixed + placed) for d in np.arange(0, 80, 2.0))
    print(ok(w), f'retainer segment at {a} deg slides in from the side ({w:.3f})')
    placed = placed + s
twist = [vol(B.retainer.rotate((0, 0, -t)), top + fixed) for t in range(0, 46, 3)]
print('    twist path overlap by angle (detent click expected mid-way):', [round(t, 1) for t in twist])
locked = B.retainer.rotate((0, 0, -B.TURN))
print(ok(max(vol(top.rotate((0, 0, ang)), locked) for ang in range(0, 360, 10))), 'turntable turns 360 deg under the locked ring')
print(ok(0 if vol(top.translate((0, 0, 1.0)), locked + B.base) > 0.01 else 1), 'turntable cannot lift once the ring is locked')

print('== Arm ==')
W = lambda m: m.translate((0, 0, B.Z_A))
ua = W(A.upper_arm); ke = W(A.keeper_e)
gbe = W(A.to_elbow(P['housing'] + P['lid'] + MOT)); eout = W(A.to_elbow(P['output']))
def fa_at(th):
    piv = (0, 0, B.Z_A + A.L1)
    return (A.forearm.rotate((th, 0, 0)).translate(piv) + eout.translate((0, 0, -B.Z_A - A.L1)).rotate((th, 0, 0)).translate(piv)
            + A.nema11_local().rotate((th, 0, 0)).translate(piv))
blocked = [th for th in range(-150, 151, 5) if vol(fa_at(th), ua + gbe + ke) > 0.01]
free = [th for th in range(-150, 151, 5) if th not in blocked]
print('    elbow free range:', min(t for t in free if t <= 0), 'to', max(t for t in free if t >= 0), 'deg')
sout = B.to_right(P['output'].rotate((0, 0, 30))) + B.to_left(P['output'].rotate((0, 0, 30)))
arm = ua + ke + gbe + fa_at(0) + sout
fix_sh = B.tt + B.base + B.keeper_r + B.keeper_l + B.to_right(P['housing'] + P['lid'] + MOT) + B.to_left(P['housing'] + P['lid'] + MOT)
sb = [th for th in range(-180, 181, 5) if vol(arm.translate((0, 0, -B.Z_A)).rotate((th, 0, 0)).translate((0, 0, B.Z_A)), fix_sh) > 0.01]
sfree = [t for t in range(-180, 181, 5) if t not in sb]
print('    shoulder free range:', min(t for t in sfree if t <= 0 and all(u not in sb for u in range(t, 1, 5))),
      'to', max(t for t in sfree if t >= 0 and all(u not in sb for u in range(0, t + 1, 5))), 'deg from vertical (forearm straight)')
# NEMA 11 install path through the forearm window
def n11(body, shaft, zf):
    return box(-14.1, 14.1, -14.1, 14.1, zf - body, zf) + cyl(11.0, zf - 0.01, zf + 1.5) + cyl(2.5, zf, zf + shaft, 24)
for body, shaft in ((32, 20), (46, 24)):
    back = (A.WIN_Z1 - 0.2) - 1.5 - shaft
    side = max(vol(n11(body, shaft, back).translate((0, y, 0)), A.forearm) for y in range(0, 80, 2))
    fwd = max(vol(n11(body, shaft, back + dz), A.forearm) for dz in np.arange(0, A.L2 - A.END_T - back + 0.01, 1.0))
    print(ok(side + fwd), f'NEMA 11 ({body} mm body, {shaft} mm shaft) goes in sideways and slides forward')
