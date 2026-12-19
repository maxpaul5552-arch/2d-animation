"""The sentencing scene of the Binance video (narration 311.9-333.5 s), built from an empty Blender scene.

Rendered by the Freudix runner (runtime/blender/render_scene.py), which passes FREUDIX_WIDTH, FREUDIX_HEIGHT,
FREUDIX_FPS, FREUDIX_DURATION and FREUDIX_FRAMES. Everything is modelled here: a courtroom, the prison outside, five
cartoon people (big round heads, thick ink outline, cel shading) and a camera in six shots that glides inside a shot.
Shots, in seconds of the narration clip: A 0 wide courtroom, B 6.0 the prosecutor, C 8.0 the lawyer and CZ,
D 10.0 the judge (gavel on "four months", 12.8), E 13.8 the prison, F 17.2 CZ walks out of the gate.
"""
import math

import bmesh
import bpy
from mathutils import Vector

W = globals().get('FREUDIX_WIDTH', 1920)
H = globals().get('FREUDIX_HEIGHT', 1080)
FPS = globals().get('FREUDIX_FPS', 24)
FRAMES = globals().get('FREUDIX_FRAMES', 22 * 24)
X0 = 70.0  # the prison exterior sits 70 m to the side of the courtroom
scene = bpy.context.scene
F = lambda s: int(round(s * FPS)) + 1  # seconds of the clip -> Blender frame
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
ease = lambda u: (lambda c: c * c * (3 - 2 * c))(clamp(u))
ramp = lambda s, a, b: ease((s - a) / max(1e-6, b - a))

# ------------------------------------------------------------------ render look
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
try:
    scene.eevee.taa_render_samples = 12
    scene.eevee.use_shadows = True
except Exception:
    pass
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.fps = FPS

# ------------------------------------------------------------------ materials: cel shading and an ink hull
OUT = bpy.data.materials.new('Ink')
OUT.use_nodes = True
_n = OUT.node_tree.nodes
_n.clear()
_e = _n.new('ShaderNodeEmission')
_e.inputs['Color'].default_value = (0.05, 0.045, 0.08, 1)
_o = _n.new('ShaderNodeOutputMaterial')
OUT.node_tree.links.new(_e.outputs[0], _o.inputs[0])
OUT.use_backface_culling = True
SHADE_TINT = (0.84, 0.86, 0.97)
OUT_SOLID = bpy.data.materials.new('InkSolid')
OUT_SOLID.use_nodes = True
_n2 = OUT_SOLID.node_tree.nodes
_n2.clear()
_e2 = _n2.new('ShaderNodeEmission')
_e2.inputs['Color'].default_value = (0.05, 0.045, 0.08, 1)
_o2 = _n2.new('ShaderNodeOutputMaterial')
OUT_SOLID.node_tree.links.new(_e2.outputs[0], _o2.inputs[0])  # shadows go cool blue, never black


def toon(name, rgb, tex=None):
    """Two-band cel shading: lit colour and a blue-tinted shadow colour, switched by the real light (sun shadows)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nd = nt.nodes
    nd.clear()
    out = nd.new('ShaderNodeOutputMaterial')
    dif = nd.new('ShaderNodeBsdfDiffuse')
    s2r = nd.new('ShaderNodeShaderToRGB')
    bw = nd.new('ShaderNodeRGBToBW')
    rp = nd.new('ShaderNodeValToRGB')
    rp.color_ramp.interpolation = 'CONSTANT'
    rp.color_ramp.elements[0].color = (0, 0, 0, 1)
    rp.color_ramp.elements[1].position = 0.3
    el = rp.color_ramp.elements.new(0.95)
    el.color = (1, 1, 1, 1)
    rp.color_ramp.elements[1].color = (0.82, 0.82, 0.82, 1)
    mix = nd.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    dark = nd.new('ShaderNodeMix')
    dark.data_type, dark.blend_type = 'RGBA', 'MULTIPLY'
    dark.inputs[0].default_value = 1.0
    dark.inputs[7].default_value = (*SHADE_TINT, 1)
    lift = nd.new('ShaderNodeMix')
    lift.data_type, lift.blend_type = 'RGBA', 'MULTIPLY'
    emi = nd.new('ShaderNodeEmission')
    L = nt.links.new
    L(dif.outputs[0], s2r.inputs[0])
    L(s2r.outputs[0], bw.inputs[0])
    L(bw.outputs[0], rp.inputs[0])
    if tex is not None:
        col = tex(nd, L)
    else:
        rgbn = nd.new('ShaderNodeRGB')
        rgbn.outputs[0].default_value = (*rgb, 1)
        col = rgbn.outputs[0]
    L(col, dark.inputs[6])
    L(col, lift.inputs[6])
    L(rp.outputs[0], lift.inputs[7])
    lift.inputs[0].default_value = 1.0
    # shadow band -> dark tint; lit bands -> the colour times the band (0.82 / 1.0)
    L(bw.outputs[0], mix.inputs[0])
    step = nd.new('ShaderNodeMath')
    step.operation = 'GREATER_THAN'
    step.inputs[1].default_value = 0.38
    L(bw.outputs[0], step.inputs[0])
    L(step.outputs[0], mix.inputs[0])
    L(dark.outputs[2], mix.inputs[6])
    L(col, mix.inputs[7])
    L(mix.outputs[2], emi.inputs[0])
    L(emi.outputs[0], out.inputs[0])
    return m


def brick(c1, c2, scale, size=(0.9, 0.2), mortar=0.01, coord='Object'):
    def make(nd, L):
        b = nd.new('ShaderNodeTexBrick')
        b.inputs['Color1'].default_value = (*c1, 1)
        b.inputs['Color2'].default_value = (*c2, 1)
        b.inputs['Mortar'].default_value = (c1[0] * 0.55, c1[1] * 0.55, c1[2] * 0.55, 1)
        b.inputs['Scale'].default_value = scale
        b.inputs['Mortar Size'].default_value = mortar
        b.inputs['Brick Width'].default_value, b.inputs['Row Height'].default_value = size
        co = nd.new('ShaderNodeTexCoord')
        L(co.outputs[coord], b.inputs['Vector'])
        return b.outputs['Color']
    return make


def glow(name, rgb, k=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd = m.node_tree.nodes
    nd.clear()
    e = nd.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*rgb, 1)
    e.inputs[1].default_value = k
    o = nd.new('ShaderNodeOutputMaterial')
    m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


M = {
    'skinA': toon('SkinA', (0.98, 0.84, 0.66)), 'skinB': toon('SkinB', (0.97, 0.97, 0.96)), 'skinC': toon('SkinC', (0.97, 0.97, 0.96)),
    'skinD': toon('SkinD', (0.97, 0.97, 0.96)), 'white': toon('White', (0.97, 0.97, 0.95)), 'black': toon('Black', (0.09, 0.09, 0.12)),
    'navy': toon('BlackSuit', (0.13, 0.13, 0.16)), 'grey': toon('CharcoalSuit', (0.22, 0.22, 0.26)), 'brown': toon('BrownSuit', (0.46, 0.31, 0.2)),
    'robe': toon('Robe', (0.1, 0.1, 0.13)), 'guardBlue': toon('GuardBlue', (0.32, 0.46, 0.7)), 'red': toon('Red', (0.78, 0.15, 0.16)),
    'gold': toon('Gold', (0.93, 0.7, 0.2)), 'blue': toon('Blue', (0.2, 0.42, 0.8)), 'hairBlack': toon('HairBlack', (0.08, 0.07, 0.09)),
    'hairBrown': toon('HairBrown', (0.33, 0.22, 0.14)), 'hairGrey': toon('HairGrey', (0.78, 0.78, 0.8)), 'mouth': toon('Mouth', (0.16, 0.04, 0.06)),
    'eye': toon('Eye', (0.04, 0.04, 0.06)), 'shoe': toon('Shoe', (0.12, 0.1, 0.1)), 'cheek': toon('Cheek', (0.95, 0.55, 0.5)),
    'floor': toon('FloorWood', None, brick((0.6, 0.38, 0.2), (0.54, 0.33, 0.17), 2.2, (1.2, 0.12))),
    'panel': toon('Panel', None, brick((0.4, 0.22, 0.11), (0.36, 0.2, 0.1), 1.4, (0.55, 0.5), 0.02)),
    'wood': toon('Wood', (0.52, 0.31, 0.15)), 'woodDark': toon('WoodDark', (0.34, 0.19, 0.09)),
    'cream': toon('Cream', (0.95, 0.88, 0.72)), 'green': toon('Leather', (0.2, 0.36, 0.28)), 'paper': toon('Paper', (0.98, 0.97, 0.92)),
    'laptop': toon('Laptop', (0.6, 0.62, 0.66)), 'concrete': toon('Concrete', None, brick((0.9, 0.82, 0.68), (0.85, 0.77, 0.63), 0.8, (1.6, 0.6), 0.008)),
    'asphalt': toon('Asphalt', (0.66, 0.6, 0.52)), 'grass': toon('Grass', (0.46, 0.66, 0.3)), 'hill': toon('Hill', (0.62, 0.7, 0.42)),
    'hillFar': toon('HillFar', (0.66, 0.72, 0.8)), 'steel': toon('Steel', (0.5, 0.53, 0.58)), 'trunk': toon('Trunk', (0.45, 0.3, 0.18)),
    'leaf': toon('Leaf', (0.3, 0.55, 0.28)), 'roof': toon('Roof', (0.62, 0.3, 0.24)), 'flagRed': toon('FlagRed', (0.75, 0.16, 0.18)),
    'yellow': toon('Line', (0.95, 0.8, 0.25)), 'propNavy': toon('PropNavy', (0.16, 0.24, 0.46)),
}
GLASS = glow('Window', (0.82, 0.93, 1.0), 1.6)
LAMP = glow('LampGlow', (1.0, 0.9, 0.7), 3.0)


# ------------------------------------------------------------------ mesh helpers
def link(ob, parent=None, loc=(0, 0, 0)):
    if ob.name not in scene.collection.objects:
        scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    return ob


def ink(ob, w):
    if w:
        ob.data.materials.append(OUT)
        mod = ob.modifiers.new('Ink', 'SOLIDIFY')
        mod.thickness = w
        mod.offset = 1
        mod.use_flip_normals = True
        mod.material_offset = len(ob.data.materials) - 1
        mod.use_rim = False


def _mesh_from_bm(name, bm, mat, smooth):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    return ob


def sphere(name, r, mat, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), w=0.012, seg=32, cut=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    if cut is not None:  # keep only the part above a height (hair caps)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut], context='VERTS')
    ob = _mesh_from_bm(name, bm, mat, True)
    link(ob, parent, loc)
    ink(ob, w)
    return ob


def cyl(name, r, depth, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), w=0.012, seg=20, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    ob = _mesh_from_bm(name, bm, mat, True)
    link(ob, parent, loc)
    ob.rotation_euler = rot
    ink(ob, w)
    return ob


def box(name, size, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), w=0.015, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES')
    ob = _mesh_from_bm(name, bm, mat, False)
    link(ob, parent, loc)
    ob.rotation_euler = rot
    ink(ob, w)
    return ob


def torus(name, R, r, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), w=0.0, half=False):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=10)
    ob = bpy.context.object
    ob.name = name
    if half:  # a U: keep the lower half (a smile)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.004], context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    scene.collection.objects.unlink(ob) if False else None
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    ink(ob, w)
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    return link(e, parent, loc)


def poly(name, pts, mat, parent=None, loc=(0, 0, 0), w=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], [list(range(len(pts)))])
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    link(ob, parent, loc)
    ink(ob, w)
    return ob


def text(name, body, mat, loc, size, rot=(math.pi / 2, 0, 0), parent=None):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body, cu.size, cu.extrude = body, size, 0.01
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    link(ob, parent, loc)
    ob.rotation_euler = rot
    return ob


# ------------------------------------------------------------------ the cartoon people
R = 0.33  # head radius: as wide as the torso, the genre's proportion


def person(name, skin, suit, hair='short', hairmat=None, tie=None, robe=False, glasses=False, cap=False, older=False):
    p = {'name': name}
    root = empty(name)
    hips = empty(name + '_hips', root, (0, 0, 0.55))
    p['root'], p['hips'] = root, hips
    # torso: an egg, the shirt V and the tie on its front
    sphere(name + '_torso', 0.3, M[suit], hips, (0, 0, 0.3), (0.82, 0.62, 1.08), 0.016)
    if robe:
        cyl(name + '_robe', 0.36, 0.62, M[suit], hips, (0, 0, -0.18), w=0.014, r2=0.27)
    fy = -0.182
    poly(name + '_shirt', [(-0.09, fy, 0.6), (0.09, fy, 0.6), (0, fy - 0.03, 0.36)], M['white'], hips, w=0.0)
    if tie:
        poly(name + '_tie', [(-0.028, fy - 0.025, 0.58), (0.028, fy - 0.025, 0.58), (0.04, fy - 0.03, 0.4), (0, fy - 0.035, 0.34), (-0.04, fy - 0.03, 0.4)], M[tie], hips)
    if cap:
        poly(name + '_badge', [(0.09, fy - 0.03, 0.52), (0.15, fy - 0.03, 0.52), (0.15, fy - 0.03, 0.45), (0.12, fy - 0.035, 0.42), (0.09, fy - 0.03, 0.45)], M['gold'], hips)
    # head
    neck = empty(name + '_neck', hips, (0, 0, 0.64))
    head = empty(name + '_head', neck, (0, 0, 0.02))
    p['neck'], p['head'] = neck, head
    sphere(name + '_skull', R, M[skin], head, (0, 0, R), w=0.016)
    if older:
        for sx in (-1, 1):
            sphere(f'{name}_cheek{sx}', 0.035, M['cheek'], head, (sx * 0.15, -R * 0.9, R * 0.8), (1, 0.4, 0.7), 0.0)
    hm = M[hairmat or 'hairBlack']
    if hair == 'short':
        sphere(name + '_hair', R * 1.06, hm, head, (0, 0.02, R + 0.02), (1, 1, 1), 0.014, cut=R * 0.32)
    elif hair == 'parted':
        sphere(name + '_hair', R * 1.06, hm, head, (0, 0.03, R + 0.01), (1, 1, 1), 0.014, cut=R * 0.26)
        sphere(name + '_quiff', 0.12, hm, head, (-0.12, -0.16, R * 1.82), (1.4, 1, 0.55), 0.012)
    elif hair == 'bald':
        for sx in (-1, 1):
            sphere(f'{name}_tuft{sx}', 0.13, hm, head, (sx * R * 0.9, 0.06, R * 1.05), (0.55, 1, 0.85), 0.012)
    if cap:
        cyl(name + '_cap', R * 1.02, 0.16, M['propNavy'], head, (0, 0.02, R * 1.72), w=0.014)
        box(name + '_brim', (0.4, 0.2, 0.03), M['black'], head, (0, -R * 0.95, R * 1.6), (-0.15, 0, 0), 0.01)
        box(name + '_capbadge', (0.08, 0.02, 0.07), M['gold'], head, (0, -R * 1.02, R * 1.76), w=0.006)
    # face parts sit on the sphere and face out along its normal; each hangs from its own control empty
    def on_head(x, z, out=0.0):
        y = -math.sqrt(max(0.0, R * R - x * x - z * z))
        n = Vector((x, y, z)).normalized()
        return Vector((x, y, z + R)) + n * out, Vector((0, -1, 0)).rotation_difference(n)

    eyes = []
    for sx in (-1, 1):
        pos, q = on_head(sx * 0.115, 0.06, 0.004)
        e = empty(f'{name}_eyeCtl{sx}', head, pos)
        e.rotation_mode = 'QUATERNION'
        e.rotation_quaternion = q
        sphere(f'{name}_eye{sx}', 0.05, M['eye'], e, (0, 0, 0), (0.78, 0.35, 1.0), 0.0, seg=20)
        sphere(f'{name}_glint{sx}', 0.014, M['white'], e, (0.016, -0.018, 0.022), (1, 1, 1), 0.0, seg=10)
        eyes.append(e)
        b = empty(f'{name}_browCtl{sx}', head, on_head(sx * 0.12, 0.165, 0.012)[0])
        box(f'{name}_brow{sx}', (0.11, 0.02, 0.026), M['hairGrey' if older else 'hairBlack'], b, w=0.0)
        p[f'brow{sx}'] = b
        if glasses:
            torus(f'{name}_lens{sx}', 0.075, 0.009, M['black'], head, on_head(sx * 0.115, 0.06, 0.03)[0], (math.pi / 2, 0, 0))
    if glasses:
        box(name + '_bridge', (0.08, 0.01, 0.012), M['black'], head, on_head(0, 0.07, 0.045)[0], w=0.0)
    p['eyes'] = eyes
    mpos, mq = on_head(0, -0.12, 0.004)
    mc = empty(name + '_mouthCtl', head, mpos)
    mc.rotation_mode = 'QUATERNION'
    mc.rotation_quaternion = mq
    mo = empty(name + '_mouthOpen', mc)
    sphere(name + '_mouth', 0.075, M['mouth'], mo, (0, 0, 0), (1, 0.1, 0.55), 0.0, seg=20)
    sm = empty(name + '_mouthSmile', mc)
    torus(name + '_smile', 0.07, 0.012, M['eye'], sm, (0, 0, 0.02), (math.pi / 2, 0, 0), half=True)
    fl = empty(name + '_mouthFlat', mc)
    box(name + '_flat', (0.1, 0.01, 0.018), M['eye'], fl, w=0.0)
    p['mouthOpen'], p['mouthSmile'], p['mouthFlat'] = mo, sm, fl
    # arms: shoulder -> elbow -> hand; rest pose hangs down
    for sx in (-1, 1):
        sh = empty(f'{name}_sh{sx}', hips, (sx * 0.2, 0, 0.5))
        cyl(f'{name}_upper{sx}', 0.019, 0.27, OUT_SOLID, sh, (0, 0, -0.135), w=0.0, seg=10)
        sphere(f'{name}_elbow{sx}', 0.019, OUT_SOLID, sh, (0, 0, -0.27), w=0.0, seg=10)
        el = empty(f'{name}_el{sx}', sh, (0, 0, -0.27))
        cyl(f'{name}_fore{sx}', 0.019, 0.25, OUT_SOLID, el, (0, 0, -0.125), w=0.0, seg=10)
        hand = empty(f'{name}_hand{sx}', el, (0, 0, -0.27))
        sphere(f'{name}_handball{sx}', 0.052, M[skin], hand, (0, 0, 0), (1, 0.8, 1), 0.012, seg=16)
        p[f'sh{sx}'], p[f'el{sx}'], p[f'hand{sx}'] = sh, el, hand
    # legs
    for sx in (-1, 1):
        hp = empty(f'{name}_hip{sx}', hips, (sx * 0.09, 0, 0.04))
        cyl(f'{name}_leg{sx}', 0.021, 0.54, OUT_SOLID, hp, (0, 0, -0.27), w=0.0, seg=10)
        sphere(f'{name}_shoe{sx}', 0.06, OUT_SOLID, hp, (sx * 0.02, -0.04, -0.55), (1.0, 1.5, 0.55), 0.0, seg=16)
        p[f'hip{sx}'] = hp
    return p


def set_face(p, brow_in=0.0, brow_up=0.0, mouth='flat', open_=0.0, eye=1.0, wide=1.0):
    """brow_in > 0 angry (inner ends down), < 0 worried; mouth: flat / smile / open (open_ 0..1)."""
    for sx in (-1, 1):
        b = p[f'brow{sx}']
        b.rotation_euler.y = sx * brow_in * 0.5
        b.location.z = b.get('z0', b.location.z) + brow_up * 0.03
        if 'z0' not in b:
            b['z0'] = b.location.z - brow_up * 0.03
    for e in p['eyes']:
        e.scale = (wide, 1, max(0.06, eye) * wide)
    tiny = (0.001, 0.001, 0.001)
    p['mouthOpen'].scale = (1, 1, max(0.05, open_)) if mouth == 'open' else tiny
    p['mouthSmile'].scale = (1, 1, 1) if mouth == 'smile' else tiny
    p['mouthFlat'].scale = (1, 1, 1) if mouth == 'flat' else tiny


def arm(p, sx, out=0.0, fwd=0.0, bend=0.0):
    """out: raise sideways (radians, + is away from the body on its own side); fwd: raise toward the front; bend: elbow."""
    p[f'sh{sx}'].rotation_euler = (-fwd, -sx * out, 0)
    p[f'el{sx}'].rotation_euler = (-bend, 0, 0)


def key_person(p, f):
    for k in ('root', 'hips', 'neck', 'head'):
        p[k].keyframe_insert('location', frame=f)
        p[k].keyframe_insert('rotation_euler', frame=f)
    for sx in (-1, 1):
        for k in ('sh', 'el', 'hip'):
            p[f'{k}{sx}'].keyframe_insert('rotation_euler', frame=f)
        p[f'brow{sx}'].keyframe_insert('rotation_euler', frame=f)
        p[f'brow{sx}'].keyframe_insert('location', frame=f)
    for e in p['eyes']:
        e.keyframe_insert('scale', frame=f)
    for k in ('mouthOpen', 'mouthSmile', 'mouthFlat'):
        p[k].keyframe_insert('scale', frame=f)


def idle(p, s, seed, base=0.0):
    """Breathing, a slow sway and blinks: nobody is ever a statue."""
    p['hips'].location.z = 0.55 + 0.008 * math.sin(s * 2.4 + seed)
    p['hips'].rotation_euler.y = 0.025 * math.sin(s * 1.1 + seed)
    p['neck'].rotation_euler.x = 0.03 * math.sin(s * 1.7 + seed * 2)
    blink = ((s * 1.0 + seed * 0.37) % 3.3) < 0.12
    return 0.08 if blink else 1.0


# ------------------------------------------------------------------ the courtroom
def courtroom():
    floor = box('CourtFloor', (17, 15, 0.1), M['floor'], loc=(0, 3, -0.05), w=0.0)
    box('BackWainscot', (17, 0.3, 1.3), M['panel'], loc=(0, 9.2, 0.65), w=0.02)
    box('BackWall', (17, 0.3, 5.0), M['cream'], loc=(0, 9.25, 3.8), w=0.0)
    box('Crown', (17, 0.5, 0.18), M['woodDark'], loc=(0, 9.05, 6.2), w=0.02)
    box('Chair rail', (17, 0.42, 0.1), M['woodDark'], loc=(0, 9.0, 1.33), w=0.015)
    for sx in (-1, 1):
        box(f'SideWainscot{sx}', (0.3, 15, 1.3), M['panel'], loc=(sx * 8.5, 3, 0.65), w=0.02)
        box(f'SideWall{sx}', (0.3, 15, 5.0), M['cream'], loc=(sx * 8.55, 3, 3.8), w=0.0)
        for i, y in enumerate((1.5, 5.5)):
            box(f'SideWin{sx}{i}', (0.06, 1.4, 2.6), GLASS, loc=(sx * 8.38, y, 3.2), w=0.0)
            box(f'SideWinFrame{sx}{i}', (0.08, 1.6, 2.8), M['woodDark'], loc=(sx * 8.42, y, 3.2), w=0.02)
            for k in (-1, 1):
                box(f'Mullion{sx}{i}{k}', (0.1, 0.05, 2.6), M['woodDark'], loc=(sx * 8.33, y + k * 0.25, 3.2), w=0.0)
        cyl(f'Pillar{sx}', 0.3, 6.3, M['cream'], loc=(sx * 3.2, 8.85, 3.15), w=0.02, seg=24)
        cyl(f'PillarBase{sx}', 0.4, 0.3, M['woodDark'], loc=(sx * 3.2, 8.85, 0.15), w=0.015, seg=24)
        # flags on gold poles either side of the bench
        cyl(f'FlagPole{sx}', 0.03, 3.0, M['gold'], loc=(sx * 2.4, 8.4, 1.5), w=0.008)
        sphere(f'FlagTop{sx}', 0.07, M['gold'], loc=(sx * 2.4, 8.4, 3.05), w=0.008)
        flag = box(f'Flag{sx}', (0.04, 0.9, 1.3), M['navy' if sx < 0 else 'flagRed'], loc=(sx * 2.4, 8.0, 2.3), w=0.012)
        flag.rotation_euler.z = sx * 0.25
    # the bench
    box('Platform', (5.0, 2.6, 0.5), M['panel'], loc=(0, 7.0, 0.25), w=0.02)
    box('Bench', (5.2, 1.0, 1.25), M['panel'], loc=(0, 5.6, 0.63), w=0.022)
    box('BenchTop', (5.5, 1.25, 0.12), M['wood'], loc=(0, 5.65, 1.3), w=0.02, bevel=0.03)
    for i in range(4):
        box(f'BenchPanel{i}', (1.0, 0.06, 0.7), M['woodDark'], loc=(-1.8 + i * 1.2, 5.08, 0.6), w=0.015)
    box('NamePlate', (1.2, 0.05, 0.22), M['gold'], loc=(0, 5.0, 1.1), w=0.01)
    text('NamePlateText', 'THE COURT', M['black'], (0, 4.97, 1.1), 0.13)
    cyl('SealRing', 0.85, 0.08, M['gold'], loc=(0, 9.05, 4.0), rot=(math.pi / 2, 0, 0), w=0.02, seg=48)
    cyl('SealInner', 0.65, 0.1, M['propNavy'], loc=(0, 9.02, 4.0), rot=(math.pi / 2, 0, 0), w=0.0, seg=48)
    for k in range(5):
        a = k / 5 * math.tau + math.pi / 2
        sphere(f'SealStar{k}', 0.07, M['gold'], loc=(math.cos(a) * 0.42, 8.95, 4.0 + math.sin(a) * 0.42), w=0.0, seg=12)
    sphere('SealCentre', 0.2, M['gold'], loc=(0, 8.95, 4.0), scale=(1, 0.3, 1), w=0.01)
    # witness stand and clerk
    box('Witness', (1.4, 1.2, 1.15), M['panel'], loc=(-3.6, 6.0, 0.58), w=0.02)
    box('WitnessTop', (1.55, 1.35, 0.1), M['wood'], loc=(-3.6, 6.0, 1.2), w=0.015)
    box('Clerk', (1.8, 1.0, 1.0), M['panel'], loc=(3.7, 6.2, 0.5), w=0.02)
    box('ClerkTop', (1.95, 1.15, 0.1), M['wood'], loc=(3.7, 6.2, 1.05), w=0.015)
    # tables with papers, a laptop, water and microphones
    for sx, nm in ((-1, 'Defense'), (1, 'Prosecution')):
        cx = sx * 2.9
        box(f'{nm}Top', (2.8, 1.1, 0.1), M['wood'], loc=(cx, 3.6, 0.8), w=0.018, bevel=0.02)
        box(f'{nm}Front', (2.7, 0.08, 0.7), M['panel'], loc=(cx, 4.12, 0.42), w=0.015)
        for k in (-1, 1):
            box(f'{nm}Leg{k}', (0.1, 1.0, 0.76), M['woodDark'], loc=(cx + k * 1.3, 3.6, 0.38), w=0.012)
        box(f'{nm}Papers', (0.5, 0.36, 0.02), M['paper'], loc=(cx - 0.6, 3.5, 0.86), rot=(0, 0, 0.25), w=0.006)
        box(f'{nm}Papers2', (0.5, 0.36, 0.02), M['paper'], loc=(cx - 0.5, 3.45, 0.88), rot=(0, 0, -0.1), w=0.006)
        cyl(f'{nm}Glass', 0.05, 0.16, M['paper'], loc=(cx + 0.9, 3.7, 0.93), w=0.006)
        cyl(f'{nm}MicBase', 0.07, 0.03, M['black'], loc=(cx + 0.4, 3.8, 0.87), w=0.005)
        cyl(f'{nm}MicStem', 0.012, 0.3, M['black'], loc=(cx + 0.4, 3.72, 1.0), rot=(0.5, 0, 0), w=0.0)
        for k in (-1, 1):  # chairs pushed back
            box(f'{nm}Chair{k}', (0.5, 0.5, 0.08), M['green'], loc=(cx + k * 0.6, 2.4, 0.5), w=0.012)
            box(f'{nm}ChairBack{k}', (0.5, 0.08, 0.6), M['green'], loc=(cx + k * 0.6, 2.15, 0.85), w=0.012)
    box('LaptopBase', (0.42, 0.3, 0.02), M['laptop'], loc=(-2.3, 3.55, 0.86), w=0.008)
    box('LaptopLid', (0.42, 0.02, 0.28), M['laptop'], loc=(-2.3, 3.72, 1.0), rot=(-0.3, 0, 0), w=0.008)
    # the bar and the public gallery
    box('BarRail', (13, 0.14, 0.1), M['wood'], loc=(0, 1.0, 1.0), w=0.015)
    for i in range(27):
        x = -6.5 + i * 0.5
        if abs(x) > 0.6:
            cyl(f'Baluster{i}', 0.04, 0.95, M['woodDark'], loc=(x, 1.0, 0.48), w=0.008, seg=10)
    for row in range(3):
        y = -0.4 - row * 1.4
        for sx in (-1, 1):
            box(f'Pew{row}{sx}', (4.6, 0.5, 0.1), M['wood'], loc=(sx * 3.4, y, 0.5), w=0.015)
            box(f'PewBack{row}{sx}', (4.6, 0.1, 0.55), M['woodDark'], loc=(sx * 3.4, y - 0.28, 0.75), w=0.015)
    # pendant lamps
    for x in (-4, 0, 4):
        for y in (0.5, 5.0):
            cyl(f'Cord{x}{y}', 0.01, 1.2, M['black'], loc=(x, y, 5.9), w=0.0)
            sphere(f'Lamp{x}{y}', 0.22, LAMP, loc=(x, y, 5.2), scale=(1, 1, 0.7), w=0.012)
    return floor


def prison():
    box('Yard', (90, 60, 0.1), M['asphalt'], loc=(X0, 10, -0.05), w=0.0)
    box('Verge', (90, 14, 0.12), M['grass'], loc=(X0, -10, -0.04), w=0.0)
    for k in range(12):
        box(f'RoadLine{k}', (1.4, 0.12, 0.01), M['yellow'], loc=(X0 - 22 + k * 4, -2.2, 0.01), w=0.0)
    box('PrisonWall', (50, 0.8, 4.6), M['concrete'], loc=(X0, 15, 2.3), w=0.03)
    box('WallCap', (50, 1.0, 0.25), M['steel'], loc=(X0, 15, 4.7), w=0.02)
    box('CellBlock', (16, 6, 8), M['concrete'], loc=(X0 - 7, 20, 4), w=0.03)
    box('CellRoof', (16.6, 6.6, 0.3), M['roof'], loc=(X0 - 7, 20, 8.1), w=0.02)
    for i in range(7):
        for j in range(2):
            box(f'CellWin{i}{j}', (0.45, 0.05, 1.0), M['black'], loc=(X0 - 13.5 + i * 2.1, 16.96, 5.0 + j * 1.6), w=0.0)
    box('Tower', (1.9, 1.9, 7.6), M['concrete'], loc=(X0 + 10, 13, 3.8), w=0.025)
    box('TowerCab', (3.2, 3.2, 1.8), M['concrete'], loc=(X0 + 10, 13, 8.5), w=0.025)
    box('TowerGlass', (3.25, 3.25, 0.8), GLASS, loc=(X0 + 10, 13, 8.6), w=0.0)
    cyl('TowerRoof', 2.6, 1.0, M['roof'], loc=(X0 + 10, 13, 9.9), w=0.02, seg=4, r2=0.2).rotation_euler.z = math.pi / 4
    sphere('HillA', 22, M['hill'], loc=(X0 - 20, 70, -7), scale=(2.2, 1, 0.75), w=0.03)
    sphere('HillB', 26, M['hillFar'], loc=(X0 + 25, 95, -8), scale=(2.4, 1, 0.8), w=0.0)
    for i, (x, y, s) in enumerate(((X0 - 16, 6, 1.0), (X0 + 15, 7, 1.2), (X0 - 22, -4, 0.9), (X0 + 20, -5, 1.1))):
        cyl(f'Trunk{i}', 0.18 * s, 3.0 * s, M['trunk'], loc=(x, y, 1.5 * s), w=0.015, seg=10)
        for k, (dx, dz, r) in enumerate(((0, 3.4, 1.3), (-0.8, 2.8, 0.9), (0.8, 2.9, 0.95))):
            sphere(f'Leaves{i}{k}', r * s, M['leaf'], loc=(x + dx * s, y, dz * s), w=0.02, seg=20)
    # chain-link fence: a grid turned to wire, on posts, with a coil on top
    def fence(name, xa, xb, y=4.0, h=3.2, parent=None, loc=None):
        L_, cell = abs(xb - xa), 0.16
        bm = bmesh.new()
        nx, nz = max(1, int(L_ / cell)), max(1, int(h / cell))
        vs = [[bm.verts.new((-L_ / 2 + i * L_ / nx, 0, -h / 2 + j * h / nz)) for j in range(nz + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(nz):
                bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        me_ob = _mesh_from_bm(name, bm, M['steel'], False)
        link(me_ob, parent, loc if loc is not None else ((xa + xb) / 2, y, h / 2))
        wire = me_ob.modifiers.new('Wire', 'WIREFRAME')
        wire.thickness = 0.012
        return me_ob
    fence('FenceL', X0 - 16, X0 - 1.6)
    fence('FenceR', X0 + 1.6, X0 + 16)
    for i in range(13):
        x = X0 - 16 + i * 2.6
        if abs(x - X0) > 1.4:
            cyl(f'Post{i}', 0.07, 3.6, M['steel'], loc=(x, 4.0, 1.8), w=0.01, seg=10)
    cyl('Coil', 0.18, 32, M['steel'], loc=(X0, 4.0, 3.5), rot=(0, math.pi / 2, 0), w=0.008, seg=10)
    gates = []
    for sx in (-1, 1):
        cyl(f'GatePost{sx}', 0.1, 3.8, M['steel'], loc=(X0 + sx * 1.6, 4.0, 1.9), w=0.012, seg=12)
        hinge = empty(f'GateHinge{sx}', loc=(X0 + sx * 1.6, 4.0, 0))
        fence(f'Gate{sx}', 0, 1.5, h=3.0, parent=hinge, loc=(-sx * 0.78, 0, 1.6))
        box(f'GateTop{sx}', (1.55, 0.07, 0.08), M['steel'], hinge, (-sx * 0.78, 0, 3.1), w=0.008)
        box(f'GateBottom{sx}', (1.55, 0.07, 0.08), M['steel'], hinge, (-sx * 0.78, 0, 0.1), w=0.008)
        gates.append((hinge, sx))
    box('Sign', (3.0, 0.1, 1.0), M['propNavy'], loc=(X0 + 4.4, 3.0, 2.2), w=0.02)
    for k in (-1, 1):
        cyl(f'SignPost{k}', 0.06, 2.2, M['steel'], loc=(X0 + 4.4 + k * 1.2, 3.05, 1.1), w=0.008, seg=10)
    text('SignText', 'FEDERAL PRISON', M['white'], (X0 + 4.4, 2.93, 2.3), 0.3)
    text('SignText2', 'LOMPOC, CALIFORNIA', M['gold'], (X0 + 4.4, 2.93, 1.95), 0.16)
    return gates


courtroom()
gates = prison()

# ------------------------------------------------------------------ cast
judge = person('Judge', 'skinB', 'robe', hair='bald', hairmat='hairGrey', older=True)
judge['root'].location = (0, 6.4, 0.72)
cz = person('CZ', 'skinA', 'navy', hair='parted', hairmat='hairBlack', tie='gold')
cz['root'].location = (-2.4, 2.75, 0)
lawyer = person('Lawyer', 'skinC', 'brown', hair='short', hairmat='hairBrown', tie='blue', glasses=True)
lawyer['root'].location = (-3.6, 2.85, 0)
pros = person('Prosecutor', 'skinD', 'grey', hair='short', hairmat='hairBlack', tie='red')
pros['root'].location = (3.0, 2.75, 0)
gallery = []
for i, (x, y, sk, su, hr) in enumerate(((-4.4, -0.05, 'skinC', 'grey', 'hairBrown'), (3.0, -0.05, 'skinB', 'brown', 'hairBlack'), (-1.9, -1.45, 'skinD', 'navy', 'hairGrey'), (4.6, -1.45, 'skinA', 'grey', 'hairBrown'))):
    g = person(f'Gallery{i}', sk, su, hair='short', hairmat=hr, tie='red')
    g['root'].location = (x, y, -0.15)
    g['root'].rotation_euler.z = math.pi
    gallery.append(g)
cz2 = person('CZ_out', 'skinA', 'navy', hair='parted', hairmat='hairBlack', tie='gold')
cz2['root'].location = (X0 - 0.2, 8.0, 0)
guard = person('Guard', 'skinB', 'guardBlue', hair='short', hairmat='hairBlack', tie='navy', cap=True)
guard['root'].location = (X0 + 2.5, 3.1, 0)

# the gavel in the judge's screen-right hand, and its sound block on the bench
gavel = empty('Gavel', judge['hand1'], (0, 0, 0))
cyl('GavelHandle', 0.025, 0.42, M['wood'], gavel, (0, 0, -0.18), w=0.008, seg=10)
cyl('GavelHead', 0.07, 0.24, M['woodDark'], gavel, (0, 0, -0.4), rot=(0, math.pi / 2, 0), w=0.012, seg=16)
for sx in (-1, 1):
    cyl(f'GavelBand{sx}', 0.074, 0.03, M['gold'], gavel, (sx * 0.07, 0, -0.4), rot=(0, math.pi / 2, 0), w=0.0, seg=16)

# ------------------------------------------------------------------ light
world = bpy.data.worlds.new('Sky')
world.use_nodes = True
wn = world.node_tree.nodes
bg = wn['Background']
bg.inputs['Color'].default_value = (0.9, 0.93, 1.0, 1)
bg.inputs['Strength'].default_value = 1.05
sky = wn.new('ShaderNodeBackground')
sky.inputs['Color'].default_value = (0.55, 0.76, 1.0, 1)
sky.inputs['Strength'].default_value = 1.0
lp = wn.new('ShaderNodeLightPath')
mx = wn.new('ShaderNodeMixShader')
world.node_tree.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
world.node_tree.links.new(bg.outputs[0], mx.inputs[1])
world.node_tree.links.new(sky.outputs[0], mx.inputs[2])
world.node_tree.links.new(mx.outputs[0], wn['World Output'].inputs[0])
scene.world = world
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
link(sun)
sun.data.energy, sun.data.color, sun.data.angle = 4.0, (1.0, 0.9, 0.74), math.radians(2)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
for i, (x, y) in enumerate(((-4, 0.5), (0, 0.5), (4, 0.5), (-4, 5), (0, 5), (4, 5))):
    l = bpy.data.objects.new(f'CourtLight{i}', bpy.data.lights.new(f'CourtLight{i}', 'POINT'))
    link(l, loc=(x, y, 4.6))
    l.data.energy, l.data.color, l.data.shadow_soft_size = 700, (1.0, 0.86, 0.66), 0.4

# ------------------------------------------------------------------ the performance, frame by frame
GAVEL = 12.8
for f in range(1, FRAMES + 1):
    s = (f - 1) / FPS
    # --- judge: listens left and right, raises the gavel, strikes on "four months"
    e = idle(judge, s, 1.0)
    lk = 0.25 * ramp(s, 6.1, 6.6) - 0.5 * ramp(s, 8.1, 8.6) + 0.25 * ramp(s, 10.0, 10.6)
    judge['head'].rotation_euler = (0, 0, lk)
    up = ramp(s, 11.7, 12.45)
    down = ramp(s, 12.55, GAVEL)
    raise_ = up * (1 - down)
    arm(judge, 1, out=0.5 + 1.9 * raise_ + 0.75 * down, fwd=0.2 + 0.2 * raise_, bend=0.9 - 0.5 * raise_ + 0.4 * down)
    arm(judge, -1, out=0.25, fwd=0.6, bend=1.2)
    judge['hips'].rotation_euler.y += -0.06 * raise_ + 0.05 * down
    hit = clamp(1 - abs(s - GAVEL) / 0.15)
    judge['hips'].location.z -= 0.025 * hit
    stern = 0.5 + 0.4 * ramp(s, 10.2, 11.0)
    set_face(judge, brow_in=stern, mouth='open' if 12.6 < s < 13.5 else 'flat', open_=0.5 + 0.4 * abs(math.sin(s * 14)), eye=e * (0.75 if s > GAVEL else 0.85))
    key_person(judge, f)
    gavel.rotation_euler = (0, 0, 0)
    # --- prosecutor: rises to it and points at CZ on "three years"
    e = idle(pros, s, 2.0)
    pt = ramp(s, 6.0, 6.35) * (1 - ramp(s, 8.2, 8.7))
    pros['root'].rotation_euler.z = math.pi + 0.55 * pt
    pros['hips'].rotation_euler.x = -0.06 * pt
    arm(pros, 1, out=1.45 * pt, fwd=0.25 * pt, bend=0.05)
    arm(pros, -1, out=0.12, fwd=0.1 + 0.4 * pt, bend=0.6 * pt)
    talking = 6.1 < s < 7.6
    set_face(pros, brow_in=0.9 * pt, mouth='open' if talking else ('smile' if s > 12.9 else 'flat'), open_=0.35 + 0.6 * abs(math.sin(s * 15)), eye=e)
    key_person(pros, f)
    # --- lawyer: arms out, pleading, on "no prison time at all"
    e = idle(lawyer, s, 3.0)
    pl = ramp(s, 8.0, 8.35) * (1 - ramp(s, 10.0, 10.5))
    lawyer['root'].rotation_euler.z = math.pi - 0.15 + 0.35 * pl
    for sx in (-1, 1):
        arm(lawyer, sx, out=0.2 + 0.9 * pl + 0.08 * pl * math.sin(s * 6 + sx), fwd=0.4 * pl, bend=0.6 * pl)
    lawyer['head'].rotation_euler = (0.1 * pl, 0, 0.1 * math.sin(s * 3) * pl)
    talking = 8.1 < s < 9.9
    worried = s > GAVEL + 0.1
    set_face(lawyer, brow_in=-0.8 * pl - 0.6 * worried, brow_up=0.6 * pl, mouth='open' if talking else 'flat', open_=0.3 + 0.6 * abs(math.sin(s * 13 + 1)), eye=e)
    key_person(lawyer, f)
    # --- CZ in court: looks to each speaker, jumps at the gavel
    e = idle(cz, s, 4.0)
    look = 0.45 * ramp(s, 6.2, 6.7) - 0.75 * ramp(s, 8.1, 8.6) + 0.3 * ramp(s, 10.0, 10.6)
    cz['root'].rotation_euler.z = math.pi
    cz['head'].rotation_euler = (0.08 * ramp(s, 10.0, 10.6), 0, look)
    jolt = clamp(1 - abs(s - GAVEL - 0.08) / 0.22)
    cz['hips'].location.z += 0.06 * jolt
    for sx in (-1, 1):
        arm(cz, sx, out=0.12 + 0.6 * jolt, fwd=0.05, bend=0.15 + 0.5 * jolt)
    if s < 6.0:
        set_face(cz, mouth='flat', eye=e)
    elif s < 8.0:
        set_face(cz, brow_in=-0.7, brow_up=0.4, mouth='flat', eye=e)
    elif s < GAVEL:
        set_face(cz, brow_in=-0.3, mouth='smile', eye=e)
    else:
        set_face(cz, brow_in=-0.5, brow_up=1.0, mouth='open', open_=0.9, eye=e, wide=1.25)
    key_person(cz, f)
    # --- the gallery: they whisper and turn
    for i, g in enumerate(gallery):
        e = idle(g, s, 5.0 + i)
        g['head'].rotation_euler = (0, 0, 0.25 * math.sin(s * 0.7 + i * 2))
        for sx in (-1, 1):
            arm(g, sx, out=0.1, fwd=0.3, bend=1.2)
        set_face(g, mouth='open' if (i % 2 and 3 < s < 4) else 'flat', open_=0.4, eye=e)
        key_person(g, f)
    # --- outside: CZ waits, head down, then walks out through the gate
    e = idle(cz2, s, 7.0)
    wk = ramp(s, 17.4, 21.6)
    cz2['root'].location = (X0 - 0.2 + 0.2 * wk, 8.0 - 7.0 * wk, 0)
    walking = 17.4 < s < 21.6
    ph = (s - 17.4) * 7.5
    sw = math.sin(ph) if walking else 0.0
    cz2['hips'].location.z += 0.03 * abs(math.cos(ph)) if walking else 0.0
    cz2['head'].rotation_euler = (0.3 * (1 - ramp(s, 16.6, 17.6)), 0, 0.15 * math.sin(s * 0.8))
    for sx in (-1, 1):
        cz2[f'hip{sx}'].rotation_euler = (0.55 * sw * sx, 0, 0)
        arm(cz2, sx, out=0.12, fwd=-0.45 * sw * sx, bend=0.3)
    if s < 17.0:
        set_face(cz2, brow_in=-0.8, brow_up=0.2, mouth='flat', eye=e * 0.8)
    else:
        set_face(cz2, brow_in=-0.2, brow_up=0.3, mouth='smile', eye=e)
    key_person(cz2, f)
    # --- the guard opens up and waves him through
    e = idle(guard, s, 8.0)
    wv = ramp(s, 17.2, 17.6)
    guard['root'].rotation_euler.z = -0.5 * wv
    arm(guard, -1, out=1.2 * wv + 0.25 * wv * math.sin(s * 9), fwd=0.2, bend=0.5 * wv)
    arm(guard, 1, out=0.15, fwd=0.1, bend=0.2)
    set_face(guard, brow_in=0.3, mouth='smile' if s > 17.6 else 'flat', eye=e)
    key_person(guard, f)
    # --- the gate swings open
    o = ramp(s, 16.9, 17.9)
    for hinge, sx in gates:
        hinge.rotation_euler.z = -sx * math.radians(105) * o
        hinge.keyframe_insert('rotation_euler', frame=f)

# the sound block sits where the gavel lands
scene.frame_set(F(GAVEL))
tip = gavel.matrix_world @ Vector((0, 0, -0.4))
cyl('SoundBlock', 0.12, 0.06, M['woodDark'], loc=(tip.x, tip.y, 1.39), w=0.01, seg=20)

# ------------------------------------------------------------------ camera: six shots that glide, cut on the beats
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
link(cam)
aim = empty('CameraAim')
scene.camera = cam
tr = cam.constraints.new('TRACK_TO')
tr.target, tr.track_axis, tr.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
SHOTS = [  # start s, end s, cam from, cam to, aim from, aim to, lens
    (0.0, 6.0, (0.9, -7.6, 3.2), (0.3, -5.0, 2.7), (0.0, 6.0, 1.7), (-0.3, 6.0, 1.75), 24),
    (6.0, 8.0, (1.5, 5.0, 1.55), (1.75, 4.6, 1.55), (2.75, 2.75, 1.4), (2.8, 2.75, 1.45), 30),
    (8.0, 10.0, (-2.0, 5.0, 1.5), (-2.25, 4.6, 1.5), (-3.05, 2.8, 1.4), (-3.1, 2.8, 1.45), 30),
    (10.0, 13.8, (0.8, 0.6, 1.0), (0.3, 1.9, 1.1), (0.0, 6.4, 2.15), (0.2, 6.4, 2.2), 30),
    (13.8, 17.2, (X0 - 3.6, -8.6, 2.6), (X0 - 1.8, -7.0, 2.2), (X0, 6.5, 2.4), (X0, 6.5, 2.1), 26),
    (17.2, FRAMES / FPS, (X0 + 1.8, -4.6, 1.7), (X0 + 0.8, -3.4, 1.6), None, None, 30),
]
for f in range(1, FRAMES + 1):
    s = (f - 1) / FPS
    for a, b, c0, c1, a0, a1, lens in SHOTS:
        if a <= s < b or (b == SHOTS[-1][1] and s >= a):
            u = ease((s - a) / (b - a))
            cam.location = Vector(c0).lerp(Vector(c1), u)
            if a0 is None:  # the last shot follows CZ's head out of the gate
                aim.location = cz2['root'].location + Vector((0, 0, 1.45))
            else:
                aim.location = Vector(a0).lerp(Vector(a1), u)
            cam.data.lens = lens
            break
    cam.location += Vector((0.012 * math.sin(s * 1.3), 0.0, 0.01 * math.sin(s * 1.7 + 1)))  # a hand-held breath
    if abs(s - GAVEL - 0.1) < 0.3:  # the strike shakes the frame
        k = 1 - abs(s - GAVEL - 0.1) / 0.3
        cam.location += Vector((0.03 * k * math.sin(s * 80), 0, 0.03 * k * math.sin(s * 95)))
    cam.keyframe_insert('location', frame=f)
    aim.keyframe_insert('location', frame=f)
    cam.data.keyframe_insert('lens', frame=f)


def linear(ob):
    ad = ob.animation_data
    if not (ad and ad.action):
        return
    try:
        curves = list(ad.action.fcurves)
    except AttributeError:
        curves = [c for l in ad.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
    for c in curves:
        for kp in c.keyframe_points:
            kp.interpolation = 'LINEAR'


for ob in list(scene.objects) + [cam.data]:
    linear(ob)
scene.frame_set(1)
