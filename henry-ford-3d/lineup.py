"""Character sheet: the six people of the script side by side, then a face close-up of each (one frame per view)."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ford_cast import *  # noqa: E402,F403

sc = setup(1920, 1080, 24, 32)
sc.render.film_transparent = False
w = bpy.data.worlds.new('W')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.47, 0.55, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
sc.world = w
bg = mat('Backdrop', (0.16, 0.2, 0.24), 0.95)
box('Floor', (30, 30, 0.1), bg, None, (0, 0, -0.05), bevel=0)
box('Wall', (30, 0.1, 14), bg, None, (0, 5, 5), bevel=0)
lamp('Key', 'AREA', (-3.2, -4.5, 4.2), 430, (1, 0.88, 0.74), 2.2, (0, 0, 1))
lamp('Fill', 'AREA', (4.5, -4, 2.2), 110, (0.65, 0.78, 1), 3, (0, 0, 1))
lamp('Rim', 'AREA', (2.5, 3.4, 4), 330, (0.8, 0.88, 1), 2, (0, 0, 1.2))
keys = ['father', 'henry12', 'henry32', 'bishop', 'henry55', 'edison']
moods = [dict(brow=0.35, mouth='flat'), dict(brow=-0.2, lift=0.6, mouth='smirk'), dict(brow=0.35, mouth='smirk'), dict(brow=-0.7, lift=0.5, mouth='frown'),
         dict(brow=0.5, mouth='flat', lid=0.28), dict(brow=0.1, mouth='open', gape=0.5)]
people = [build(k) for k in keys]
cam = camera()
for f in range(1, 9):
    for i, p in enumerate(people):
        x = (i - 2.5) * 0.78
        yaw = -0.1 * (i - 2.5) + (0.5 if f == 8 else 0)
        hands = {}
        if keys[i] == 'henry55':
            hands = {-1: ('L', -0.1, -0.2, 0.12)}
        if keys[i] == 'edison':
            hands = {1: ('L', 0.2, -0.36, 0.3)}
        if keys[i] == 'father':
            hands = {1: ('L', 0.13, -0.22, 0.1)}
        pose(p, f, 1.0, (x, 0, 0), yaw, hands=hands, seed=i, look=(0.05, 0), **moods[i])
    if f in (1, 8):
        shoot(cam, f, (0, -6.4, 1.35), (0, 0, 0.92), 44)
    else:
        i = f - 2
        x, z = (i - 2.5) * 0.78, (HIP + 0.8) * people[i]['scale']
        shoot(cam, f, (x * 1.12 - 0.35, -1.75, z + 0.05), (x, 0, z - 0.02), 62)
flush()
