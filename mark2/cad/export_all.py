"""Regenerate every Mark 2 STL in print orientation.

    pip install -r requirements.txt
    python export_all.py

Writes to ../stl/{gearbox,base_shoulder,arm}/. Each file is ONE part; the file name says how
many to print when it is more than one (e.g. planet_print6 = 6 per gearbox).
"""
import os, numpy as np, trimesh
import gearbox as G
import base_shoulder as B
import arm_links as A

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'stl')


def save(sub, name, m):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    bb = m.bounding_box()
    m = m.translate((-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]))   # centred, on the bed
    mesh = m.to_mesh()
    t = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=False)
    assert t.is_watertight, name
    t.export(os.path.join(OUT, sub, name + '.stl'))
    print(f'{sub}/{name}.stl'.ljust(46), 'size', np.round(t.extents, 1), 'mm')


# gearbox (print 4 sets: base, shoulder L, shoulder R, elbow)
save('gearbox', 'housing', G.housing)
save('gearbox', 'lid', G.lid.rotate((180, 0, 0)))
save('gearbox', 'sun1_motor', G.sun1)
save('gearbox', 'sun2', G.sun2)
save('gearbox', 'carrier1', G.carrier1.rotate((180, 0, 0)))
save('gearbox', 'carrier2', G.carrier2.rotate((180, 0, 0)))
save('gearbox', 'output', G.output)
save('gearbox', 'planet_print6', G.planet(G.Z_S1))

# base + shoulder
save('base_shoulder', 'base', B.base)
save('base_shoulder', 'shoulder_turntable', B.tt)
save('base_shoulder', 'retainer_segment_print3', B.retainer_segments[0].rotate((180, 0, 0)))
save('base_shoulder', 'shoulder_keeper_print2', B.keeper.rotate((0, -90, 0)))

# arm links (lying flat; upper arm angled 45 deg to fit a 256 mm bed)
save('arm', 'upper_arm', A.upper_arm.rotate((90, 0, 0)).rotate((0, 0, 45)))
save('arm', 'forearm', A.forearm.rotate((90, 0, 0)))
save('arm', 'elbow_keeper', A.keeper_e.rotate((0, 90, 0)))
