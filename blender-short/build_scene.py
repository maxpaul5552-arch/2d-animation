"""Vertical Short test: a flat 2D puppet (the ricksclips-short-style demo rig) inside a real Blender 3D set.

blender -b -P build_scene.py -- --stills 40,100      two check frames at half size
blender -b -P build_scene.py -- --anim               all frames to frames/ (then ffmpeg makes the MP4)
Always saves cart_short.blend next to this file, with the images packed, so the scene can be opened and changed.
"""
import json, math, os, sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS, END = 24, 144
S = 1.7 / 1000  # metres per puppet pixel: the puppet stands 1.7 m tall

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, END
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
try:
    scene.eevee.taa_render_samples = 24
    scene.eevee.use_shadows = True
except Exception:
    pass
scene.view_settings.view_transform = 'Standard'
# the ink outline on the 3D set (the puppet art already carries its own lines)
scene.render.use_freestyle = True
scene.render.line_thickness_mode = 'ABSOLUTE'
scene.render.line_thickness = 2.4
_ls = scene.view_layers[0].freestyle_settings.linesets[0] if scene.view_layers[0].freestyle_settings.linesets else scene.view_layers[0].freestyle_settings.linesets.new('Ink')
_ls.select_by_visibility = True
_ls.select_silhouette = _ls.select_border = _ls.select_crease = True
if _ls.linestyle is None:
    _ls.linestyle = bpy.data.linestyles.new('Ink')
_ls.linestyle.color = (0.10, 0.08, 0.16)


def image_mat(name, path, alpha=False, emit=False, tile=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(path, check_existing=True)
    if tile:
        co = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (tile, tile, tile)
        nt.links.new(co.outputs['UV'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], tex.inputs['Vector'])
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 1.0
    for k in ('Specular IOR Level', 'Specular'):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = 0.0
    if emit:
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 1.0
        bsdf.inputs['Base Color'].default_value = (0, 0, 0, 1)
        nt.links.remove(bsdf.inputs['Base Color'].links[0])
    if alpha:
        tex.extension = 'CLIP'
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            m.blend_method = 'HASHED'
    return m


def flat_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = 1.0
    return m


def card(name, x0, x1, z0, z1, mat, parent=None, loc=(0, 0, 0)):
    """An upright picture plane in XZ, facing -Y (the camera side). Its origin is its own (0, 0)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.parent = parent
    ob.location = loc
    return ob


def box(name, size, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=3.0)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.data.materials.append(mat)
    return ob


def roof(name, w, d, h, loc, mat):
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1, depth=1, location=loc, rotation=(0, 0, math.pi / 4))
    ob = bpy.context.object
    ob.name = name
    ob.scale = (w * 0.74, d * 0.74, h)
    ob.data.materials.append(mat)
    return ob


# ------------------------------------------------------------------ the set
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 8, 0))
ground = bpy.context.object
ground.name = 'Ground'
ground.data.materials.append(image_mat('Cobble', os.path.join(A, 'cobble.jpg'), tile=26))
plaster = image_mat('Plaster', os.path.join(A, 'plaster.jpg'))
red, navy, wood = flat_mat('Roof', (0.55, 0.16, 0.10)), flat_mat('Door', (0.10, 0.13, 0.28)), flat_mat('Wood', (0.36, 0.22, 0.12))
for i, (x, w, h) in enumerate([(-4.6, 4.2, 4.4), (0.4, 4.8, 5.4), (5.6, 4.0, 4.0)]):
    box(f'House{i}', (w, 4, h), (x, 5.2, h / 2), plaster)
    roof(f'Roof{i}', w + 0.5, 4.5, 1.8, (x, 5.2, h + 0.9), red)
    box(f'Door{i}', (0.9, 0.1, 1.9), (x - 0.6, 3.17, 0.95), navy)
    box(f'Window{i}', (0.9, 0.1, 0.9), (x + 0.9, 3.17, h * 0.62), navy)
for i, x in enumerate((-2.9, 3.4)):
    box(f'Crate{i}', (0.7, 0.7, 0.7), (x, 2.4, 0.35), wood)
sky = card('Backdrop', -40, 40, 0, 34, image_mat('Town', os.path.join(A, 'town.jpg'), emit=True), loc=(0, 32, -4))

bpy.ops.import_scene.gltf(filepath=os.path.join(A, 'cart.glb'))
parts = list(bpy.context.selected_objects)
cart = bpy.data.objects.new('Cart', None)
scene.collection.objects.link(cart)
pts = [ob.matrix_world @ Vector(c) for ob in parts if ob.type == 'MESH' for c in ob.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
k = 2.4 / max(hi.x - lo.x, hi.y - lo.y)
for ob in parts:
    if ob.parent is None:
        ob.parent = cart
cart.scale = (k, k, k)
cart_home = Vector((1.5 - (lo.x + hi.x) / 2 * k, 1.1 - (lo.y + hi.y) / 2 * k, -lo.z * k))
cart.location = cart_home

# ------------------------------------------------------------------ light
world = bpy.data.worlds.new('Sky')
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.20, 0.30, 0.62, 1)  # blue fill: the shadows turn navy, never black
bg.inputs['Strength'].default_value = 1.1
scene.world = world
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
scene.collection.objects.link(sun)
sun.data.energy = 5.0
sun.data.color = (1.0, 0.86, 0.66)
sun.data.angle = math.radians(2)
sun.rotation_euler = (math.radians(52), 0, math.radians(-38))

# ------------------------------------------------------------------ the puppet
rig = json.load(open(os.path.join(A, 'puppet', 'rig.json'), encoding='utf-8'))
CX, FEET = rig['size'][0] / 2, rig['feetY']
px = lambda x, y: ((x - CX) * S, (FEET - y) * S)  # rig pixel -> metres from the feet
root = bpy.data.objects.new('Puppet', None)
scene.collection.objects.link(root)
bone = {}
depth = {'legL': 0.02, 'legR': 0.02, 'armL': 0.01, 'armR': 0.01, 'body': 0.0, 'head': -0.01}
for name in sorted(rig['order'], key=lambda n: n != 'body'):  # body first: the arms and head hang from it
    L = rig['layers'][name]
    bx, by, bw, bh = L['box']
    pvx, pvz = px(*L['pivot'])
    x0, z1 = px(bx, by)
    x1, z0 = px(bx + bw, by + bh)
    par = root if name in ('legL', 'legR', 'body') else bone['body']
    if par is root:
        loc = (pvx, depth[name], pvz)
    else:
        bpx, bpz = px(*rig['layers']['body']['pivot'])
        loc = (pvx - bpx, depth[name], pvz - bpz)
    mat = image_mat('P_' + name, os.path.join(A, 'puppet', L['file']), alpha=True)
    bone[name] = card('P_' + name, x0 - pvx, x1 - pvx, z0 - pvz, z1 - pvz, mat, par, loc)
F = rig['faces']['shocked']
fw, fh = F['size']
fpx, fpy = F['pivot']
shock = card('P_face_shocked', -fpx * S, (fw - fpx) * S, -(fh - fpy) * S, fpy * S,
             image_mat('P_shocked', os.path.join(A, 'puppet', F['file']), alpha=True), bone['body'], bone['head'].location.copy())

# ------------------------------------------------------------------ animation: walk in, stop, the cart rolls off, shock
STOP, GO = 60, 84  # he stops at frame 60; the cart leaves at 84


def key(ob, path, f):
    ob.keyframe_insert(path, frame=f)


ease = lambda u: u * u * (3 - 2 * u)
for f in range(1, END + 1):
    u = min(1.0, (f - 1) / (STOP - 1))
    walking = f < STOP
    ph = (f - 1) / FPS * 2 * math.pi * 1.9
    sw = math.sin(ph) if walking else 0.0
    root.location = (-3.4 + 3.1 * ease(u), 0.9, (abs(math.sin(ph)) * 0.05 if walking else 0.0))
    v = max(0.0, min(1.0, (f - GO) / 5))  # shock pose
    jump = math.sin(min(1.0, max(0.0, (f - GO) / 9)) * math.pi) * 0.22
    root.location.z += jump
    bone['legL'].rotation_euler.y, bone['legR'].rotation_euler.y = 0.5 * sw, -0.5 * sw
    # +Y rotation swings a hanging arm toward +X, so the left arm goes up with +, the right one with -
    bone['armL'].rotation_euler.y = -0.45 * sw + 2.3 * v + 0.12 * v * math.sin(f * 1.3)
    bone['armR'].rotation_euler.y = 0.45 * sw - 2.3 * v + 0.12 * v * math.sin(f * 1.3 + 1)
    bone['body'].rotation_euler.y = 0.05 * sw - 0.10 * v
    bone['body'].scale = (1 + 0.03 * v * math.sin(f * 0.9), 1, 1 - 0.03 * v * math.sin(f * 0.9))
    for h in (bone['head'], shock):
        h.rotation_euler.y = 0.06 * math.sin(ph * 0.5) + 0.05 * v * math.sin(f * 1.1)
        key(h, 'rotation_euler', f)
    key(root, 'location', f)
    for n in ('legL', 'legR', 'armL', 'armR', 'body'):
        key(bone[n], 'rotation_euler', f)
    key(bone['body'], 'scale', f)
    g = max(0.0, (f - GO) / FPS)
    cart.location = cart_home + Vector((2.2 * g * g + 0.4 * g, 0, 0))
    cart.rotation_euler.y = 0.03 * math.sin(f * 0.8) if f > GO else 0.0
    key(cart, 'location', f)
    key(cart, 'rotation_euler', f)
for f, on in ((1, False), (GO, False), (GO + 1, True)):
    shock.hide_render = shock.hide_viewport = not on
    bone['head'].hide_render = bone['head'].hide_viewport = on
    for ob in (shock, bone['head']):
        key(ob, 'hide_render', f)
        key(ob, 'hide_viewport', f)

# ------------------------------------------------------------------ camera: it glides, it never cuts
aim = bpy.data.objects.new('CameraAim', None)
scene.collection.objects.link(aim)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 32
tr = cam.constraints.new('TRACK_TO')
tr.target = aim
tr.track_axis, tr.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
for f, c, a in ((1, (-2.0, -6.2, 1.9), (-1.4, 0.9, 1.5)), (STOP, (0.0, -4.6, 1.7), (0.0, 0.9, 1.35)),
                (GO + 4, (0.3, -4.0, 1.6), (0.5, 0.9, 1.3)), (END, (1.2, -5.6, 1.9), (1.6, 0.9, 1.4))):
    cam.location, aim.location = c, a
    key(cam, 'location', f)
    key(aim, 'location', f)

# ------------------------------------------------------------------ no ink around picture planes (their art has its own lines)
flat = bpy.data.collections.new('FlatArt')
scene.collection.children.link(flat)
for ob in [sky, shock] + list(bone.values()):
    flat.objects.link(ob)
    scene.collection.objects.unlink(ob)
_ls.select_by_collection = True
_ls.collection = flat
_ls.collection_negation = 'EXCLUSIVE'

# ------------------------------------------------------------------ save and render
try:
    bpy.ops.file.pack_all()
except Exception as e:
    print('pack_all:', e)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'cart_short.blend'))
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 93
if '--stills' in argv:
    scene.render.resolution_percentage = 50
    for f in [int(x) for x in argv[argv.index('--stills') + 1].split(',')]:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(HERE, 'stills', f'f{f:03d}.jpg')
        bpy.ops.render.render(write_still=True)
if '--anim' in argv:
    scene.render.filepath = os.path.join(HERE, 'frames', 'f')
    bpy.ops.render.render(animation=True)
print('DONE')
