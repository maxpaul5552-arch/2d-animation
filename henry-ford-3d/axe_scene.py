"""Henry Ford, June 4 1896, 2 a.m. (narration 60.5-83.5 s of the pilot): the Quadricycle is wider than the shed door.

Rendered by the Freudix runner. The car is INSIDE the shed and has to get OUT, so the joke reads. The wall is the plane
y = 0: the shed is at y < 0, the rainy alley at y > 0. Seconds below are seconds of the clip.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ford_cast import *  # noqa: E402,F403

W, H = globals().get('FREUDIX_WIDTH', 1920), globals().get('FREUDIX_HEIGHT', 1080)
FPS, FRAMES = globals().get('FREUDIX_FPS', 24), globals().get('FREUDIX_FRAMES', 23 * 24)
rnd = random.Random(4)
sc = setup(W, H, FPS, 16)
sc.view_settings.exposure = 0.55
HIT1, HIT2 = 17.45, 18.25          # first axe blow, seen inside; the wall gives way, seen outside

# ------------------------------------------------------------------ materials
def brickmat(name, a, b, scale=1.0):
    m = mat(name, a, 0.85)
    nt = m.node_tree
    co, br = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeTexBrick')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0)
    br.inputs['Color1'].default_value, br.inputs['Color2'].default_value = (*a, 1), (*b, 1)
    br.inputs['Mortar'].default_value = (0.09, 0.08, 0.07, 1)
    br.inputs['Scale'].default_value, br.inputs['Brick Width'].default_value, br.inputs['Row Height'].default_value = scale, 0.3, 0.1
    br.inputs['Mortar Size'].default_value = 0.008
    nt.links.new(co.outputs['Object'], mp.inputs[0])
    nt.links.new(mp.outputs[0], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m


wood = mat('Wood', (0.2, 0.105, 0.05), 0.7, bump=0.6, scale=14)
wood2 = mat('WoodDark', (0.085, 0.045, 0.025), 0.75, bump=0.6, scale=14)
iron = mat('Iron', (0.09, 0.09, 0.1), 0.35, 0.9)
steel = mat('Steel', (0.42, 0.44, 0.47), 0.3, 1.0)
rubber = mat('Rubber', (0.045, 0.042, 0.04), 0.8)
paint = mat('CarPaint', (0.29, 0.045, 0.025), 0.32)
seatm = mat('Seat', (0.075, 0.03, 0.018), 0.45, bump=0.3)
brass2 = mat('Brass', (0.85, 0.55, 0.16), 0.28, 1.0)
mortar = mat('Mortar', (0.1, 0.09, 0.08), 0.95)
bricks3 = [mat(f'Brick{i}', c, 0.9, bump=0.5, scale=22) for i, c in enumerate(((0.27, 0.075, 0.045), (0.21, 0.055, 0.035), (0.32, 0.1, 0.06)))]
cobble = mat('Cobble', (0.045, 0.05, 0.06), 0.16, bump=1.0, scale=5)
glowm = mat('Flame', (1.0, 0.55, 0.16), emit=14)
warmwin = mat('WarmWindow', (1.0, 0.6, 0.22), emit=2.2)
night = mat('NightGlass', (0.05, 0.09, 0.17), 0.1, emit=0.35)

# ------------------------------------------------------------------ the brick wall, brick by brick
DW, DH = 0.47, 2.02                # half width and height of the door opening
WX, WZ = 3.1, 2.9
static, loose = [[] for _ in bricks3], []


def hole(x, z):                    # the opening the axe makes: everything around the door up to a ragged arch
    return abs(x) < 1.08 + 0.1 * math.sin(z * 7) and z < 2.3 + 0.12 * math.sin(x * 9)


for row in range(29):
    z = 0.05 + row * 0.1
    x = -WX + (0.15 if row % 2 else 0)
    while x <= WX:
        if not (abs(x) < DW + 0.13 and z < DH + 0.1) and not (1.66 < x < 2.74 and 0.98 < z < 2.02):
            k = rnd.randrange(3)
            if hole(x, z):
                b = box(f'Loose{len(loose)}', (0.285, 0.2, 0.086), bricks3[k], None, (x, 0, z), bevel=0.01)
                loose.append((b, Vector((x, 0, z)), rnd.random(), rnd.random(), rnd.random()))
            else:
                static[k].append(Matrix.Translation((x, rnd.uniform(-0.006, 0.006), z)) @ Matrix.Diagonal((0.285, 0.2, 0.086, 1)))
        x += 0.3
for k, ms in enumerate(static):
    stamp(f'Wall{k}', lambda b: bmesh.ops.create_cube(b, size=1), ms, bricks3[k], False)
for nm, sx in (('L', -1), ('R', 1)):  # mortar behind the bricks that stay
    if sx < 0:
        box(f'Mortar{nm}', (WX - 1.18, 0.17, 2.9), mortar, None, (sx * (WX + 1.18) / 2, 0, 1.45), bevel=0)
    else:
        box('MortarRa', (0.55, 0.17, 2.9), mortar, None, (1.18 + 0.275, 0, 1.45), bevel=0)
        box('MortarRb', (0.5, 0.17, 2.9), mortar, None, (2.9, 0, 1.45), bevel=0)
        box('MortarRc', (0.95, 0.17, 1.02), mortar, None, (2.2, 0, 0.51), bevel=0)
        box('MortarRd', (0.95, 0.17, 0.92), mortar, None, (2.2, 0, 2.44), bevel=0)
box('MortarT', (2.4, 0.17, 0.46), mortar, None, (0, 0, 2.67), bevel=0)
soft = [box(f'MortarS{sx}', (0.7, 0.16, 2.3), mortar, None, (sx * 0.86, 0, 1.15), bevel=0) for sx in (-1, 1)]
frame = [box('JambL', (0.1, 0.3, DH), wood2, None, (-DW - 0.05, 0, DH / 2)), box('JambR', (0.1, 0.3, DH), wood2, None, (DW + 0.05, 0, DH / 2)),
         box('Lintel', (1.3, 0.32, 0.13), wood2, None, (0, 0, DH + 0.06))]
door = empty('Door', None, (-DW, 0.14, 0))   # opens outwards, already open
for i in range(5):
    box(f'Plank{i}', (0.18, 0.045, 1.98), wood, door, (0.095 + i * 0.187, 0, 1.0), bevel=0.008)
for z in (0.4, 1.6):
    box(f'Batten{z}', (0.9, 0.03, 0.11), wood2, door, (0.47, 0.035, z))
door.rotation_euler.z = math.radians(112)
# window
box('WinGlass', (0.86, 0.03, 0.86), night, None, (2.2, 0, 1.5), bevel=0)
for a in (-1, 0, 1):
    box(f'WinV{a}', (0.05, 0.16, 0.95), wood2, None, (2.2 + a * 0.44, 0, 1.5))
    box(f'WinH{a}', (0.95, 0.16, 0.05), wood2, None, (2.2, 0, 1.5 + a * 0.44))

# ------------------------------------------------------------------ the shed inside
for i in range(26):
    box(f'Floor{i}', (0.238, 6.2, 0.05), wood if i % 3 else wood2, None, (-3.0 + i * 0.24, -3.2, -0.025), bevel=0.006)
side = brickmat('SideBrick', (0.2, 0.06, 0.04), (0.15, 0.045, 0.03))
for sx in (-1, 1):
    w = box(f'Side{sx}', (6.3, 0.2, 2.9), side, None, (sx * 3.2, -3.1, 1.45), (0, 0, math.pi / 2), bevel=0)
for i in range(5):
    y = -0.35 - i * 1.25
    box(f'Tie{i}', (6.4, 0.13, 0.16), wood2, None, (0, y, 2.82))
    for sx in (-1, 1):
        box(f'Raft{i}{sx}', (3.6, 0.11, 0.13), wood2, None, (sx * 1.62, y, 3.5), (0, sx * 0.42, 0))
for sx in (-1, 1):
    box(f'Roof{sx}', (3.9, 6.9, 0.07), wood2, None, (sx * 1.7, -2.85, 3.62), (0, sx * 0.42, 0), bevel=0)
box('BackWall', (6.6, 0.1, 4.4), side, None, (0, -6.25, 2.1), bevel=0)
gable = brickmat('GableBrick', (0.24, 0.068, 0.042), (0.18, 0.05, 0.034))
bm = bmesh.new()
vs = [bm.verts.new((x, y, z)) for y in (-0.1, 0.1) for x, z in ((-3.2, 2.88), (3.2, 2.88), (0, 4.28))]
for q in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
    bm.faces.new([vs[i] for i in q])
finish('Gable', bm, gable, None, smooth=False)
# workbench on the left with tools, shelf, vise, papers
box('BenchTop', (0.8, 3.2, 0.09), wood, None, (-2.65, -2.1, 0.9))
for y in (-3.5, -2.1, -0.7):
    for x in (-2.95, -2.35):
        box(f'BLeg{x}{y}', (0.09, 0.09, 0.86), wood2, None, (x, y, 0.43))
box('BShelf', (0.7, 3.0, 0.05), wood2, None, (-2.65, -2.1, 0.3))
box('Vise', (0.16, 0.24, 0.16), iron, None, (-2.35, -1.1, 1.02))
rod('ViseBar', 0.013, 0.34, steel, None, (-2.22, -1.1, 1.02), (math.pi / 2, 0, 0))
for i in range(4):
    box(f'Sheet{i}', (0.3, 0.42, 0.004), mat('Paper', (0.75, 0.7, 0.58), 0.9), None, (-2.62 + 0.04 * i, -2.0 + 0.08 * i, 0.95 + i * 0.005), (0, 0, 0.3 * i - 0.4), bevel=0)
for i, (y, l) in enumerate(((-0.8, 0.34), (-1.15, 0.42), (-1.5, 0.3), (-1.85, 0.46), (-2.3, 0.36), (-2.7, 0.4))):
    rod(f'Tool{i}', 0.014, l, wood if i % 2 else steel, None, (-3.05, y, 1.72 - l / 2))
    box(f'ToolH{i}', (0.045, 0.13 if i % 2 else 0.07, 0.06), iron if i % 2 else steel, None, (-3.05, y, 1.72 - l))
box('ToolRail', (0.05, 2.4, 0.08), wood2, None, (-3.08, -1.75, 1.74))
for i in range(5):
    rod(f'Can{i}', 0.055 + 0.012 * (i % 2), 0.14 + 0.03 * (i % 3), (brass2, iron, paint, steel, wood)[i], None, (-2.8, -2.9 - i * 0.15, 1.02))
for i, (x, y, z, r) in enumerate(((2.75, -1.0, 0.36, 0.35), (2.9, -1.12, 0.36, 0.35))):
    ring(f'Spare{i}', 0.33, 0.026, rubber, None, (x, y, z), (0.0, 1.35, 0.1))
for i, (y, z, a) in enumerate(((-2.2, 0.3, 0.1), (-2.95, 0.3, -0.2), (-2.5, 0.85, 0.3))):
    box(f'Crate{i}', (0.55, 0.6, 0.54), wood, None, (2.72, y, z - 0.03), (0, 0, a))
# wall clock: two in the morning
ck = empty('Clock', None, (-1.72, -0.13, 1.92))
rod('ClockCase', 0.2, 0.08, wood2, ck, rot=(math.pi / 2, 0, 0), seg=40)
rod('ClockFace', 0.17, 0.09, mat('ClockFace', (0.85, 0.8, 0.66), 0.5), ck, rot=(math.pi / 2, 0, 0), seg=40)
for i in range(12):
    a = i / 12 * math.tau
    box(f'Tick{i}', (0.012, 0.004, 0.032 if i % 3 == 0 else 0.018), rubber, ck, (0.14 * math.sin(a), -0.047, 0.14 * math.cos(a)), (0, a, 0), 0)
box('Hour', (0.018, 0.006, 0.1), rubber, ck, (0.045 * math.sin(math.pi / 3), -0.052, 0.045 * math.cos(math.pi / 3)), (0, math.pi / 3, 0), 0)
box('Minute', (0.012, 0.006, 0.145), rubber, ck, (0, -0.056, 0.065), bevel=0)


def lantern(n, loc):
    e = empty(n, None, loc)
    rod(n + 'b', 0.075, 0.05, iron, e, (0, 0, -0.12))
    rod(n + 't', 0.07, 0.05, iron, e, (0, 0, 0.12), r2=0.03)
    ball(n + 'f', (0.026, 0.026, 0.055), glowm, e, (0, 0, -0.03))
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        rod(f'{n}w{i}', 0.006, 0.22, iron, e, (0.068 * math.cos(a), 0.068 * math.sin(a), 0))
    ring(n + 'h', 0.06, 0.006, iron, e, (0, 0, 0.18), (math.pi / 2, 0, 0))
    return e


hang = lantern('Hang', (0.35, -1.9, 2.3))
rod('HangCord', 0.006, 0.4, rubber, hang, (0, 0, 0.4))
lantern('BenchL', (-2.75, -1.6, 1.09))

# ------------------------------------------------------------------ the alley outside
box('Ground', (40, 26, 0.1), cobble, None, (0, 13.1, -0.06), bevel=0)
stones = []
for i in range(26):
    for j in range(46):
        x, y = -7 + j * 0.31 + (0.15 if i % 2 else 0), 0.35 + i * 0.27
        stones.append(Matrix.Translation((x + rnd.uniform(-0.02, 0.02), y, -0.03)) @ Matrix.Diagonal((0.15, 0.125, 0.05 + rnd.random() * 0.012, 1)))
stamp('Cobbles', lambda b: bmesh.ops.create_uvsphere(b, u_segments=10, v_segments=6, radius=1), stones, mat('Stone', (0.07, 0.075, 0.09), 0.22))
puddle = mat('Puddle', (0.012, 0.018, 0.03), 0.03)
for i, (x, y, a, b) in enumerate(((-1.7, 2.3, 0.7, 0.4), (1.9, 1.6, 0.55, 0.3), (0.5, 4.3, 0.8, 0.5))):
    ball(f'Pud{i}', (a, b, 0.008), puddle, None, (x, y, 0.018), seg=32)
for sx in (-1, 1):
    for i in range(14):
        box(f'Fence{sx}{i}', (0.2, 0.045, 1.75 + 0.1 * rnd.random()), wood2, None, (sx * (3.45 + i * 0.22), 0.0, 0.88), (0, rnd.uniform(-0.02, 0.02), 0))
box('Step', (1.5, 0.5, 0.05), mat('Stone', (0.1, 0.1, 0.11), 0.4), None, (0, 0.36, 0.0))
lampx = Vector((-2.35, 0.32, 2.35))
lantern('OutL', lampx)
rod('OutArm', 0.012, 0.36, iron, None, lampx + Vector((0, -0.16, 0.2)), (math.pi / 2, 0, 0))
# rain: two stacked sheets of streaks falling in a loop
rainm = mat('Rain', (0.62, 0.74, 0.95), 0.2, emit=0.35)
sheets = []
for k in range(2):
    drops = []
    for _ in range(620):
        m = Matrix.Translation((rnd.uniform(-5, 5), rnd.uniform(0.45, 8.5), rnd.uniform(0, 6))) @ Matrix.Rotation(0.08, 4, 'Y')
        drops.append(m @ Matrix.Diagonal((1, 1, rnd.uniform(0.16, 0.34), 1)))
    sheets.append(stamp(f'Rain{k}', lambda b: bmesh.ops.create_cone(b, cap_ends=False, segments=3, radius1=0.0024, radius2=0.001, depth=1), drops, rainm))

# ------------------------------------------------------------------ the Quadricycle: 1.36 m wide, the door is 0.94
car = empty('Car')
TR, WR = 0.62, 0.36
wheels = []
for sx in (-1, 1):
    for y in (-0.62, 0.62):
        w = empty(f'Wheel{sx}{y}', car, (sx * TR, y, WR))
        ring(f'Tyre{sx}{y}', WR - 0.028, 0.028, rubber, w, rot=(0, math.pi / 2, 0), seg=56)
        ring(f'Rim{sx}{y}', WR - 0.062, 0.011, steel, w, rot=(0, math.pi / 2, 0), seg=56)
        rod(f'Hub{sx}{y}', 0.034, 0.1, steel, w, rot=(0, math.pi / 2, 0))
        for i in range(14):
            a = i / 14 * math.tau
            rod(f'Sp{sx}{y}{i}', 0.0032, WR - 0.07, steel, w, (0, math.sin(a) * (WR - 0.07) / 2, math.cos(a) * (WR - 0.07) / 2), (-a, 0, 0), seg=6)
        wheels.append(w)
for y in (-0.62, 0.62):
    rod(f'Axle{y}', 0.018, TR * 2, iron, car, (0, y, WR), (0, math.pi / 2, 0))
for sx in (-1, 1):
    tube(f'Rail{sx}', [(sx * 0.3, -0.72, 0.42), (sx * 0.3, 0.3, 0.42), (sx * 0.26, 0.72, 0.47)], 0.024, iron, car)
box('Body', (0.68, 1.12, 0.22), paint, car, (0, -0.1, 0.55), bevel=0.03)
box('Dash', (0.66, 0.05, 0.3), paint, car, (0, 0.5, 0.64), (-0.25, 0, 0), bevel=0.02)
box('SeatB', (0.7, 0.42, 0.13), seatm, car, (0, -0.18, 0.74), bevel=0.05)
box('SeatBack', (0.7, 0.1, 0.36), seatm, car, (0, -0.42, 0.93), (0.15, 0, 0), bevel=0.04)
for sx in (-1, 1):
    tube(f'ArmR{sx}', [(sx * 0.36, -0.42, 0.98), (sx * 0.37, -0.2, 0.95), (sx * 0.36, -0.02, 0.8)], 0.013, brass2, car)
    rod(f'Cyl{sx}', 0.068, 0.34, iron, car, (sx * 0.12, -0.72, 0.46), (math.pi / 2, 0, 0))
    for i in range(5):
        rod(f'Fin{sx}{i}', 0.083, 0.012, steel, car, (sx * 0.12, -0.62 - i * 0.05, 0.46), (math.pi / 2, 0, 0))
ring('Fly', 0.2, 0.02, iron, car, (0.4, -0.62, 0.5), (0, math.pi / 2, 0))
tiller = empty('Tiller', car, (0, 0.5, 0.6))
tube('TillerRod', [(0, 0, 0), (0, -0.02, 0.36), (0, -0.16, 0.46), (0, -0.32, 0.47)], 0.014, steel, tiller)
ball('TillerKnob', (0.022, 0.045, 0.022), wood2, tiller, (0, -0.34, 0.47))
rod('HeadL', 0.075, 0.1, brass2, car, (0, 0.62, 0.7), (math.pi / 2, 0, 0))
rod('HeadG', 0.062, 0.012, glowm, car, (0, 0.677, 0.7), (math.pi / 2, 0, 0))
rod('Bell', 0.03, 0.03, brass2, car, (0.2, 0.52, 0.82))
beam = lamp('Beam', 'SPOT', (0, 0.72, 0.7), 60, (1, 0.75, 0.42), 0.05)
beam.parent, beam.rotation_euler = car, (math.radians(83), 0, 0)
beam.data.spot_size = math.radians(70)

# the axe: origin at the middle of the grip, +Z to the head, +X the way the blade cuts
axe = empty('Axe')
axe.rotation_mode = 'QUATERNION'
tube('Haft', [(0.012, 0, -0.38), (0, 0, -0.2), (0.006, 0, 0.1), (0, 0, 0.45)], 0.0165, wood, axe, [1.25, 1, 0.95, 1.05])
bm = bmesh.new()
pr = [(-0.05, 0.36), (0.03, 0.365), (0.1, 0.33), (0.17, 0.27), (0.185, 0.38), (0.17, 0.5), (0.09, 0.45), (0.03, 0.44), (-0.05, 0.44)]
pr = [(x * 0.72, 0.4 + (z - 0.4) * 0.72) for x, z in pr]
half = [0.026, 0.026, 0.013, 0.0015, 0.0015, 0.0015, 0.013, 0.026, 0.026]
a_, b_ = [bm.verts.new((x, -h, z)) for (x, z), h in zip(pr, half)], [bm.verts.new((x, h, z)) for (x, z), h in zip(pr, half)]
bm.faces.new(a_)
bm.faces.new(b_[::-1])
for i in range(len(pr)):
    j = (i + 1) % len(pr)
    bm.faces.new((a_[i], b_[i], b_[j], a_[j]))
finish('AxeHead', bm, steel, axe, smooth=False)

# ------------------------------------------------------------------ dust and chips
def soft_mat(name, rgb, alpha):
    m = mat(name, rgb, 1.0)
    nt = m.node_tree                                     # dense in the middle, nothing at the rim: no bubble outline
    lw, inv, pw, mu = nt.nodes.new('ShaderNodeLayerWeight'), nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeMath')
    inv.operation, pw.operation, mu.operation = 'SUBTRACT', 'POWER', 'MULTIPLY'
    inv.inputs[0].default_value, pw.inputs[1].default_value, mu.inputs[1].default_value = 1.0, 2.4, alpha
    lw.inputs['Blend'].default_value = 0.5
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    nt.links.new(inv.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mu.inputs[0])
    nt.links.new(mu.outputs[0], nt.nodes['Principled BSDF'].inputs['Alpha'])
    m.surface_render_method = 'DITHERED'
    return m


dustm = soft_mat('Dust', (0.36, 0.27, 0.21), 0.5)
puffs = []
for i in range(90):
    a = rnd.uniform(0, math.tau)
    puffs.append((ball(f'Puff{i}', 1, dustm, None, seg=12), Vector((rnd.uniform(-0.95, 0.95), 0.1, rnd.uniform(0.1, 2.2))), Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(0.5, 1.7), rnd.uniform(0.0, 0.6))), rnd.uniform(0.09, 0.2)))
chips = [(box(f'Chip{i}', (0.05, 0.04, 0.035), bricks3[i % 3]), rnd.random(), rnd.random(), rnd.random()) for i in range(16)]
smoke = [ball(f'Smoke{i}', 1, soft_mat('Smoke', (0.4, 0.42, 0.46), 0.45), None, seg=12) for i in range(12)]

for o in [q[0] for q in puffs] + smoke + sheets:
    o.visible_shadow = False
# ------------------------------------------------------------------ light
w = bpy.data.worlds.new('Night')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.045, 0.11, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sc.world = w
lamp('HangLight', 'POINT', (0.35, -1.9, 2.08), 150, (1, 0.66, 0.34), 0.1)
lamp('BenchLight', 'POINT', (-2.5, -1.6, 1.4), 40, (1, 0.58, 0.25), 0.08)
lamp('InFill', 'AREA', (1.2, -5.4, 2.5), 95, (1.0, 0.86, 0.7), 2.5, (0, -1, 1))
lamp('Moon', 'SUN', (0, 0, 9), 0.9, (0.5, 0.68, 1.0), 0.06, (-2.2, -3.0, 0))
lamp('OutLight', 'POINT', lampx + Vector((0, 0.3, -0.1)), 95, (1, 0.62, 0.28), 0.1)
lamp('OutKey', 'AREA', (3.4, 5.4, 3.6), 330, (0.5, 0.68, 1.0), 1.6, (0, 0.2, 1.1))

lamp('FaceFill', 'AREA', (1.0, 2.6, 2.4), 45, (0.7, 0.8, 1.0), 1.2, (0, -1.6, 1.3))

for n_ in ('InFill', 'FaceFill', 'BenchLight', 'Beam'):
    bpy.data.objects[n_].data.use_shadow = False
sc.eevee.shadow_pool_size = '1024'

# ------------------------------------------------------------------ cast
henry, bishop = build('henry32', 'Henry'), build('bishop', 'Bishop')
SPEAK = {'Bishop': ((11.32, 'E'), (11.56, 'C'), (11.68, 'B'), (11.82, 'D'), (12.02, 'C'), (12.14, 'D'), (12.28, 'B'), (12.42, 'X')),
         'Henry': ((14.96, 'C'), (15.03, 'E'), (15.13, 'F'), (15.22, 'X'), (15.54, 'D'), (15.7, 'C'), (15.8, 'A'), (15.88, 'C'), (15.96, 'B'), (16.08, 'D'), (16.2, 'C'), (16.3, 'X'))}
VIS = {'A': None, 'B': (0.22, 1.0), 'C': (0.5, 1.0), 'D': (0.95, 1.05), 'E': (0.65, 0.72), 'F': (0.35, 0.55), 'X': None}


def talk(who, s, rest):
    cur = 'X'
    for t, v in SPEAK[who]:
        if s >= t:
            cur = v
    return dict(mouth='open', gape=VIS[cur][0], wide=VIS[cur][1]) if VIS[cur] else dict(mouth=rest)


UPAX = lambda d, blade: Matrix((blade, d.cross(blade), d)).transposed().to_quaternion()


def set_axe(f, grip, d, blade):
    """d: towards the head; blade: the cutting side. Returns the two hand points on the haft."""
    d = Vector(d).normalized()
    blade = Vector(blade)
    blade = (blade - d * blade.dot(d)).normalized()
    axe.location, axe.rotation_quaternion = grip, UPAX(d, blade)
    rec(axe, 'location', f)
    rec(axe, 'rotation_quaternion', f)
    return Vector(grip) - d * 0.24, Vector(grip) + d * 0.1


lerp = lambda a, b, u: Vector(a).lerp(Vector(b), u)
cam = camera()
key_loc = lambda ob, f: rec(ob, 'location', f)
OFF = Vector((0, 0, -30))

for f in range(1, FRAMES + 1):
    s = (f - 1) / FPS
    B, HN = dict(seed=1.7), dict(seed=0.4)
    cary, carz, roll, shake = -2.35, 0.0, 0.0, 0.0
    axpose = ((-2.05, -0.35, 0.42), (0.1, 0.12, 1), (1, 0, 0))           # leaning on the bench
    bl, by, hl_, hy = (1.05, -2.6, 0), facing(-1, 0.25), (-1.0, -2.75, 0), facing(1, 0.3)

    if s < 3.95:                                                         # A: 2 a.m., the last bolts
        t = s * 5.2
        wr = Vector((-0.66, -2.98, 0.42)) + Vector((0, 0.05 * math.cos(t), 0.05 * math.sin(t)))
        HN.update(drop=0.36, lean=0.5, head=(0.05, 0.1, 0.05), hands={1: Vector((-0.63, -2.75, 0.62)), -1: wr}, feet={1: Vector((-0.98, -2.5, 0.06)), -1: Vector((-1.12, -3.0, 0.06))}, brow=0.4, mouth='smirk')
        hl_, hy = (-1.12, -2.78, 0), facing(1, -0.1)
        up = ramp(s, 1.2, 1.9) * (1 - ramp(s, 3.0, 3.6))
        B.update(lean=0.12, head=(0.12 - 0.2 * up, 0.75 * up, 0.05), look=(0.2 * up, 0), brow=-0.4, lift=0.5, mouth='flat', lid=0.55,
                 hands={-1: Vector((0.42, -2.42, 0.98)), 1: ('L', 0.12, -0.24, 0.12)})
        c0, c1, a0, a1, lens, u = (2.1, -5.7, 1.75), (1.55, -5.0, 1.5), (-0.25, -1.6, 1.1), (-0.2, -1.8, 1.0), 27, s / 3.95
    elif s < 6.0:                                                        # B: finished
        u = (s - 3.95) / 2.05
        pr_ = ramp(s, 4.1, 4.6)
        hl_, hy = (-0.98, -2.35, 0), facing(0.9, -0.9)
        HN.update(lean=-0.05 * pr_, head=(-0.08 * pr_, -0.1, -0.04), hands={-1: ('L', -0.21, -0.13, 0.03), 1: Vector((-0.4, -2.5, 0.99))}, pole={-1: (-1, 0.5, 0.1)}, brow=-0.15, lift=0.7 * pr_, mouth='smile')
        bl, by = (1.12, -2.15, 0), facing(-0.8, -0.6)
        clap = 0.07 * abs(math.sin(s * 9))
        B.update(head=(0, 0.1, 0.06), hands={-1: ('L', -0.02 - clap, -0.3, 0.27), 1: ('L', 0.02 + clap, -0.3, 0.27)}, brow=-0.3, lift=0.8, mouth='smile')
        c0, c1, a0, a1, lens = (0.45, -5.5, 1.35), (0.25, -5.0, 1.35), (-0.05, -2.2, 1.18), (-0.05, -2.2, 1.2), 40
    elif s < 8.3:                                                        # C: push... and BONK
        go = ramp(s, 6.15, 7.95)
        cary = -2.35 + 1.24 * go * (0.55 + 0.45 * go)
        hit = clamp(1 - (s - 7.95) / 0.35) if s > 7.95 else 0
        cary -= 0.1 * ramp(s, 7.97, 8.1)
        roll, shake = 0.03 * hit * math.sin(s * 60), 0.03 * hit
        ph = (s - 6.15) * 6.2 if 6.15 < s < 7.95 else None
        for D, sx in ((HN, -1), (B, 1)):
            D.update(lean=0.42 - 0.14 * hit, walk=ph, drop=0.03, brow=0.5 if s < 7.95 else -0.5, lift=1.2 * (s > 7.95), mouth='flat' if s < 7.95 else 'open', gape=0.6, head=(-0.25 - 0.2 * hit, 0, 0),
                     hands={k: Vector((sx * 0.2 + k * 0.14 if sx > 0 else sx * 0.2 + k * 0.14, cary - 0.47, 0.98)) for k in (-1, 1)})
            D['hands'] = {k: Vector((sx * 0.2 - k * 0.13, cary - 0.47, 0.98)) for k in (-1, 1)}
        hl_, hy, bl, by = (-0.24, cary - 0.98, 0), facing(0, 1), (0.26, cary - 0.98, 0), facing(0, 1)
        u = (s - 6.0) / 2.3
        c0, c1, a0, a1, lens = (2.75, -3.6, 1.45), (2.6, -2.9, 1.3), (-0.1, -1.7, 0.85), (-0.1, -0.7, 0.85), 26
    elif s < 10.45:                                                      # D: from the alley, wedged in the doorway
        u = (s - 8.3) / 2.15
        cary = -1.13 - 0.04 * abs(math.sin(max(0, s - 8.5) * 7)) * (8.5 < s < 9.3)
        roll = 0.012 * math.sin(s * 40) * (8.5 < s < 9.3)
        pk = ramp(s, 9.2, 9.6)
        hl_, hy = (-0.12, -1.98, 0), facing(0, 1)
        HN.update(lean=0.3 - 0.1 * pk, hands={1: Vector((-0.25, -1.6, 0.98)), -1: Vector((0.02, -1.6, 0.98))}, head=(0.02, 0.55 * math.sin((s - 9.2) * 3.2) * pk, 0.1 * pk), look=(0.35 * math.sin((s - 9.2) * 3.2) * pk, -0.1), brow=0.5 - 0.9 * pk, lift=0.6 * pk, mouth='flat')
        bl, by = (0.36, -2.3, 0), facing(0, 1)
        B.update(lean=0.05, tilt=0.12 * pk, head=(-0.02, 0, -0.18 * pk), brow=-0.9, lift=0.9, mouth='frown', lid=0.25)
        c0, c1, a0, a1, lens = (0.5, 2.5, 1.2), (0.3, 1.7, 1.25), (0, -0.6, 1.05), (0, -1.0, 1.2), 34
        if s < 9.5:                                                      # D1: from above, both tyres against the bricks
            hl_, hy, bl, by = (-1.05, -2.0, 0), facing(0.75, 0.6), (1.1, -2.05, 0), facing(-0.75, 0.6)
            HN.update(hands={}, lean=0.18, head=(0.2, 0, 0), look=(0, -0.15), brow=0.2, lift=0.8)
            B.update(lean=0.18, head=(0.2, 0, 0))
            u, c0, c1, a0, a1, lens = (s - 8.3) / 1.2, (0.0, -4.3, 2.75), (0.0, -3.9, 2.7), (0, -0.6, 0.75), (0, -0.45, 0.8), 28
    elif s < 13.05:                                                      # E: Bishop asks
        u = (s - 10.45) / 2.6
        cary = -1.2
        bl, by = (0.62, -1.75, 0), facing(-0.75, -0.75)
        hl_, hy = (-0.42, -1.95, 0), facing(0.9, 0.55)
        ask = ramp(s, 11.2, 11.55) * (1 - ramp(s, 12.6, 13.0))
        B.update(head=(0.02 - 0.06 * ask, -0.05 - 0.3 * (s < 11.1) * ramp(s, 10.5, 10.7), 0.12 * ask), look=(-0.1, 0), brow=-0.9, lift=0.5 + 0.7 * ask, lid=0.2,
                 hands={k: ('L', k * (0.2 + 0.08 * ask), -0.12 - 0.22 * ask, -0.02 + 0.26 * ask) for k in (-1, 1)}, **talk('Bishop', s, 'frown'))
        HN.update(head=(0, 0, 0), brow=0.3, mouth='flat')
        c0, c1, a0, a1, lens = (-0.62, -3.3, 1.55), (-0.5, -3.1, 1.52), (0.5, -1.75, 1.34), (0.5, -1.75, 1.36), 44
    elif s < 16.85:                                                      # F: "No. Hand me the axe."
        u = (s - 13.05) / 3.8
        cary = -1.2
        hl_, hy = (-0.55, -1.9, 0), facing(0.75, -0.7)
        bl, by = (0.72, -2.2, 0), facing(-1, 0.1)
        lookd = ramp(s, 13.15, 13.4) * (1 - ramp(s, 14.35, 14.65))
        no = math.sin((s - 14.9) * 13) * ramp(s, 14.88, 14.98) * (1 - ramp(s, 15.3, 15.45))
        ask, take = ramp(s, 15.4, 15.75), ramp(s, 16.15, 16.5)
        HN.update(head=(0, 1.25 * lookd + 0.22 * no, 0), look=(0.35 * lookd + 0.1 * (1 - lookd), 0), brow=0.35 + 0.5 * ask, lid=0.42, lean=0.05 * ask, twist=0.25 * lookd,
                  **talk('Henry', s, 'flat' if s < 16.3 else 'smirk'))
        give = lerp((0.62, -2.38, 0.72), (-0.02, -2.3, 1.0), ease((s - 15.55) / 0.65))
        give = lerp(give, (-0.26, -2.28, 1.06), take)
        lo, hi = set_axe(f, give, (0.12 - 0.02 * take, 0.0, 1), (1, 0.2, 0))
        axpose = None
        HN['hands'] = {1: lerp((-0.18, -2.35, 0.98), (-0.06, -2.4, 1.1), ask).lerp(hi, ramp(s, 16.0, 16.2)) if ask > 0.02 else None, -1: ('L', -0.21, -0.13, 0.03)}
        HN['pole'] = {-1: (-1, 0.5, 0.1)}
        B.update(head=(0.05, 0.1, 0), brow=-0.8, lift=0.6, mouth='frown', hands={-1: lerp(lo, (0.5, -2.3, 0.95), take), 1: lerp(give, (0.7, -2.45, 0.75), take)})
        c0, c1, a0, a1, lens = (0.32, -3.75, 1.5), (0.18, -3.45, 1.5), (-0.38, -1.95, 1.33), (-0.36, -2.0, 1.36), 42
    elif s < 17.85:                                                      # G: the first blow, from inside
        u = (s - 16.85) / 1.0
        cary = -4.7
        hl_, hy = (-1.42, -1.02, 0), facing(0.72, 0.7)
        back, fwd = ramp(s, 16.85, 17.2), ease((s - 17.27) / (HIT1 - 17.27))
        reb = ramp(s, HIT1 + 0.08, 17.85)
        ang = 0.5 + 0.75 * back - 2.25 * fwd + 0.35 * reb                # swing in a tilted plane, wall side = -
        piv = Vector((-1.18, -0.68, 1.22)) + Vector((-0.06 * back + 0.1 * fwd, -0.12 * back + 0.02 * fwd, 0.18 * back - 0.06 * fwd))
        d = Vector((0.4 * math.sin(ang), -0.75 * math.sin(ang), math.cos(ang))) if ang > 0 else Vector((0.45 * -math.sin(ang), 0.8 * -math.sin(ang), max(0.05, math.cos(ang))))
        lo, hi = set_axe(f, piv + d.normalized() * 0.05, d, (0.4, 0.8, -0.35))
        axpose = None
        HN.update(lean=0.12 - 0.2 * back + 0.38 * fwd, twist=-0.5 * back + 0.75 * fwd, drop=0.03 + 0.06 * fwd, hands={1: lo, -1: hi}, brow=1.0, mouth='open' if fwd > 0.1 else 'flat', gape=0.7, lid=0.4, head=(0, 0.1, 0),
                  feet={1: Vector((-1.12, -0.86, 0.06)), -1: Vector((-1.6, -1.28, 0.06))})
        bl, by = (0.75, -1.5, 0), facing(-0.9, 0.4)
        flinch = ramp(s, 17.3, 17.5)
        B.update(head=(0.1 * flinch, 0, 0.15), tilt=0.08 * flinch, brow=-1, lift=1.0, lid=0.3 + 0.6 * flinch, mouth='frown', hands={k: ('L', k * 0.17, -0.16, 0.2 + 0.42 * flinch) for k in (-1, 1)})
        shake = 0.035 * clamp(1 - (s - HIT1) / 0.25) if s > HIT1 else 0
        c0, c1, a0, a1, lens = (0.9, -3.4, 1.3), (0.75, -3.2, 1.3), (-0.8, -0.6, 1.2), (-0.8, -0.6, 1.2), 32
    else:                                                                # H + I: outside
        drive = clamp((s - 20.35) / 2.5)
        cary = -3.0 + 7.6 * drive ** 1.35
        carz = 0.014 * math.sin(s * 31) * (drive > 0)
        roll = 0.012 * math.sin(s * 23) * (drive > 0)
        if s < 20.3:
            u = (s - 17.85) / 2.45
            stand = ramp(s, 18.9, 19.5)
            ph = (s - 18.9) * 7 if 18.9 < s < 19.5 else None
            hl_, hy = (-0.86 * (1 - stand), -1.0 + 0.3 * stand, 0), facing(0, 1)
            sw = ease((s - 18.02) / (HIT2 - 18.02)) if s < HIT2 else 1
            rest = ramp(s, 18.9, 19.4)
            piv = lerp(lerp((-0.93, -0.8, 1.5), (-0.88, -0.5, 1.15), sw), (hl_[0] - 0.16, hl_[1] + 0.06, 1.42), rest)
            d = lerp(lerp((0.1, -0.6, 0.9), (0.05, 1.0, 0.1), sw), (-0.45, -0.72, 0.5), rest)
            lo, hi = set_axe(f, piv, d, lerp((0, 0.9, -0.3), (0, 0.2, 1), rest))
            axpose = None
            HN.update(lean=-0.05 + 0.25 * sw * (1 - rest), walk=ph, hands={-1: hi if rest < 0.5 else ('L', -0.21, -0.13, 0.03), 1: lo}, brow=0.9 * (1 - rest) - 0.1 * rest, lift=0.5 * rest, mouth='smirk' if s > 19.3 else 'flat', head=(-0.04, 0, 0.05 * rest))
            if rest >= 0.5:
                HN['pole'] = {-1: (-1, 0.5, 0.1)}
            bl, by = (0.8, -1.7, 0), facing(-0.1, 1)
            B.update(lean=0.06, head=(0, -0.1, -0.2 * stand), brow=-1, lift=1.2, lid=0.12, mouth='open', gape=0.75, wide=0.85)
            shake = 0.05 * clamp(1 - (s - HIT2) / 0.4) if s > HIT2 else 0
            c0, c1, a0, a1, lens = (0.7, 4.7, 1.0), (0.4, 3.9, 1.12), (0, 0, 1.15), (0, -0.2, 1.2), 32
        else:
            u = (s - 20.3) / 2.7
            hl_, hy = (0.0, cary - 0.13, carz), facing(0, 1)
            seat = Vector((0, cary, carz))
            HN.update(drop=0.03, lean=0.08 - 0.08 * drive, hands={1: seat + Vector((0.0, 0.14, 1.08)), -1: seat + Vector((0.52, 0.0, 1.78 + 0.05 * math.sin(s * 9))) if s > 21.3 else seat + Vector((0.2, 0.05, 0.9))},
                      feet={1: seat + Vector((-0.13, 0.36, 0.72)), -1: seat + Vector((0.13, 0.36, 0.72))}, head=(-0.05, 0, 0.05 * math.sin(s * 4)), brow=-0.3, lift=0.8, mouth='open', gape=0.6, wide=1.15)
            HN['sit'] = True
            HN['pole'] = {-1: (-1, -0.2, -0.2)} if s > 21.3 else None
            run = ramp(s, 21.2, 22.4)
            bl, by = (1.12 - 0.3 * run, -2.0 + 2.5 * run, 0), facing(-0.15 , 1)
            ph = (s - 21.2) * 8 if 21.2 < s < 22.35 else None
            cheer = ramp(s, 22.0, 22.4)
            B.update(walk=ph, hands={k: ('L', k * 0.27, -0.1, 0.3 + 0.5 * cheer + 0.04 * cheer * math.sin(s * 12 + k)) for k in (-1, 1)}, brow=-0.3, lift=1, mouth='open', gape=0.7, wide=1.1)
            c0, c1, a0, a1, lens = (1.95, 5.3, 0.72), (2.35, 6.4, 0.95), (0.0, 0.4, 0.95), (0.35, 3.3, 0.95), 30

    # --- actors
    sit = HN.pop('sit', False)
    if sit:
        HN['drop'] = HN.get('drop', 0) - 0.05        # hips on the cushion: the seat top is at 0.8
    pose(henry, f, s, hl_, hy, **HN)
    pose(bishop, f, s, bl, by, **B)
    if axpose:
        set_axe(f, OFF if s > 20.3 else axpose[0], axpose[1], axpose[2])
    # --- car
    car.location, car.rotation_euler = (0, cary, carz), (0, roll, 0)
    rec(car, 'location', f)
    rec(car, 'rotation_euler', f)
    for w_ in wheels:
        w_.rotation_euler.x = -cary / WR
        rec(w_, 'rotation_euler', f)
    # --- bricks: a crack at the first blow, then the whole opening bursts into the alley
    if f == 1 or s > HIT1 - 0.05:
        t = s - HIT2
        for b, o, r1, r2, r3 in loose:
            if t <= 0:
                kk = clamp((s - HIT1) / 0.05) * math.exp(-((o.x + 0.85) ** 2 + (o.z - 1.2) ** 2) / 0.12)
                b.location, b.rotation_euler = o + Vector((0, 0.07 * kk, 0)), (0.2 * kk * r1, 0.15 * kk * r2, 0)
            else:
                tt = max(0, t - 0.1 * r3 - 0.03 * abs(o.z - 1.2))
                v = Vector(((o.x * 1.3 + (r1 - 0.5) * 1.6), 1.6 + 2.6 * r2, 0.4 + 1.9 * r3))
                zz = o.z + v.z * tt - 4.9 * tt * tt
                land = 0.05 + 0.05 * (r1 > 0.6)
                if zz < land:                        # solve the landing time, then lie still
                    tl = (v.z + math.sqrt(v.z ** 2 + 19.6 * max(0, o.z - land))) / 9.8
                    tt, zz = tl, land
                pos = o + Vector((v.x * tt, v.y * tt, 0))
                if abs(pos.x) < 0.85 and pos.y > 0.2:    # the way out is clear for the wheels
                    pos.x += math.copysign(0.75, o.x) * clamp(tt / 0.6)
                pos.z = zz
                b.location, b.rotation_euler = pos, ((r1 * 9 - 4) * tt, (r2 * 7 - 3) * tt, (r3 * 8 - 4) * tt)
            key_loc(b, f)
            rec(b, 'rotation_euler', f)
        gone = t > 0
        for m_ in soft:
            m_.scale = (0.0001,) * 3 if gone else (1, 1, 1)
            rec(m_, 'scale', f)
        for i, m_ in enumerate(frame):
            o = m_.get('o') or tuple(m_.location)
            m_['o'] = o
            tt = max(0, t)
            m_.location = (o[0] + (i * 2 - 1) * 0.9 * min(tt, 0.5) * (i < 2), 2.2 * min(tt, 0.55), max(0.07, o[2] - 4.9 * tt * tt))
            m_.rotation_euler = (-math.pi / 2 * clamp(tt / 0.45) * (i < 2), 0, 0.5 * clamp(tt / 0.5) * (1 if i == 2 else 0.3))
            if i < 2:
                m_.location.x = math.copysign(1.35, o[0]) if tt > 0.5 else o[0] + (math.copysign(1.35, o[0]) - o[0]) * tt / 0.5
            else:
                m_.location.x = -1.75 * clamp(tt / 0.5)
            key_loc(m_, f)
            rec(m_, 'rotation_euler', f)
        dt = max(0, t)
        door.location = (-DW - 1.0 * clamp(dt / 0.5), 0.14 + 0.5 * clamp(dt / 0.5), 0)
        door.rotation_euler = (0, -0.25 * clamp(dt / 0.5), math.radians(112 + 40 * clamp(dt / 0.5)))
        key_loc(door, f)
        rec(door, 'rotation_euler', f)
        for pb, o, v, r in puffs:
            tt = t - 0.02
            g = (0.3 + 1.6 * clamp(tt / 0.5)) * r * (1 - ramp(tt, 0.45, 1.35)) if tt > 0 else 0
            pb.location, pb.scale = o + v * (1 - math.exp(-2.2 * max(0, tt))) * 0.8, (max(g, 1e-4),) * 3
            key_loc(pb, f)
            rec(pb, 'scale', f)
    for ch, r1, r2, r3 in chips:                         # chips off the first blow fly into the room
        tt = s - HIT1
        ch.location = Vector((-0.85, -0.15, 1.2)) + Vector(((r1 - 0.5) * 2.4 * tt, -(0.6 + 1.8 * r2) * tt, (0.4 + 2 * r3) * tt - 4.9 * tt * tt)) if 0 < tt < 0.55 else OFF
        ch.rotation_euler = (9 * tt * r1, 7 * tt * r2, 0)
        key_loc(ch, f)
        rec(ch, 'rotation_euler', f)
    for i, sm in enumerate(smoke):                       # exhaust once the engine runs
        age = (s * 1.6 + i / 12 * 1.0) % 1.0
        ok = s > 20.3
        sm.location = Vector((0.1 * math.sin(i * 2.4), cary - 1.0 - 0.9 * age, 0.45 + 0.6 * age)) if ok else OFF
        sm.scale = (0.03 + 0.12 * age * (1 - age) * 2.2,) * 3
        key_loc(sm, f)
        rec(sm, 'scale', f)
    # --- rain, lantern, camera
    for k, sh_ in enumerate(sheets):
        sh_.location = (0, 0, (k * 6 - s * 9.5) % 12 - 6)
        key_loc(sh_, f)
    hang.rotation_euler = (0.05 * math.sin(s * 1.7) + shake * 3, 0.03 * math.sin(s * 1.3), 0)
    rec(hang, 'rotation_euler', f)
    j = Vector((math.sin(s * 71), 0, math.sin(s * 93))) * shake
    drift = Vector((0.01 * math.sin(s * 1.1), 0, 0.008 * math.sin(s * 1.6)))
    shoot(cam, f, lerp(c0, c1, ease(u)) + j + drift, lerp(a0, a1, ease(u)) + j * 0.5, lens)

flush()
sc.frame_set(1)
