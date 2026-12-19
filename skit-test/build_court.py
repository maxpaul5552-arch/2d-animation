"""The sentencing skit (Binance video, narration 311.9-333.5 s) as a 3D Blender set with our 2D rig characters on flat cards.

blender -b -P build_court.py -- --stills 60,200,262,390,450,600     check frames at half size (skit frame numbers)
blender -b -P build_court.py -- --anim                              all 648 frames to frames/
The characters are PNG sequences rendered by Remotion (what-if-studio/src/SkitActors.tsx -> seq/<who>/). Shots, in skit
frames at 30 fps: A 0 wide courtroom, B 180 the prosecutor, C 240 the lawyer and CZ, D 300 the judge (gavel at 384),
E 414 the prison outside, F 516 CZ walks out. Always saves court_skit.blend next to this file.
"""
import glob, math, os, sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS, N = 30, 648
PX = 1.8 / 707  # metres per sprite pixel: the rig stands 707 px tall on its 800x900 canvas
SPRITE_W, SPRITE_H, FEET = 800, 900, 880
X0 = 60.0  # the prison exterior is built 60 m to the side of the courtroom

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, N
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
try:
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_shadows = True
except Exception:
    pass
scene.view_settings.view_transform = 'Standard'
scene.render.use_freestyle = True
scene.render.line_thickness_mode = 'ABSOLUTE'
scene.render.line_thickness = 2.2
fs = scene.view_layers[0].freestyle_settings
ink = fs.linesets[0] if fs.linesets else fs.linesets.new('Ink')
if ink.linestyle is None:
    ink.linestyle = bpy.data.linestyles.new('Ink')
ink.linestyle.color = (0.11, 0.12, 0.2)
ink.select_by_visibility = True
ink.select_silhouette = ink.select_border = ink.select_crease = True
flat = bpy.data.collections.new('FlatArt')  # picture planes: no ink around them
scene.collection.children.link(flat)


def bsdf_mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    return m


def planks(name, a, b, scale=6.0, brick=(0.9, 0.18)):
    """Wood planks from Blender's brick texture: two tones and a dark seam."""
    m = bsdf_mat(name, a)
    nt = m.node_tree
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = (*a, 1)
    br.inputs['Color2'].default_value = (*b, 1)
    br.inputs['Mortar'].default_value = (a[0] * 0.45, a[1] * 0.45, a[2] * 0.45, 1)
    br.inputs['Scale'].default_value = scale
    br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Brick Width'].default_value, br.inputs['Row Height'].default_value = brick
    co = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(co.outputs['Object'], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m


def emit_mat(name, rgb, k=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.inputs['Emission Color'].default_value = (*rgb, 1)
    b.inputs['Emission Strength'].default_value = k
    return m


def box(name, size, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat)
    return ob


def cyl(name, r, h, loc, mat, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(mat)
    return ob


def text(name, body, loc, size, mat, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body, cu.size, cu.extrude = body, size, 0.01
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    ob = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = loc, rot
    ob.data.materials.append(mat)
    return ob


def sprite_mat(who):
    files = sorted(glob.glob(os.path.join(HERE, 'seq', who, '*.png')))
    m = bpy.data.materials.new('Sprite_' + who)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    img = bpy.data.images.load(files[0])
    img.source = 'SEQUENCE'
    tex.image = img
    tex.extension = 'CLIP'
    first = int(''.join(c for c in os.path.splitext(os.path.basename(files[0]))[0].split('-')[-1] if c.isdigit()) or 0)
    tex.image_user.frame_duration = len(files)
    tex.image_user.frame_start = 1
    tex.image_user.frame_offset = first - 1  # scene frame 1 shows the first file
    tex.image_user.use_auto_refresh = True
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 1.0
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        m.blend_method = 'HASHED'
    return m


def actor(name, who, loc):
    """A flat card with the character's sequence, origin at the feet, facing the camera side (-Y)."""
    x0, x1 = -SPRITE_W / 2 * PX, SPRITE_W / 2 * PX
    z0, z1 = -(SPRITE_H - FEET) * PX, FEET * PX
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    ob = bpy.data.objects.new(name, me)
    flat.objects.link(ob)
    ob.data.materials.append(sprite_mats[who])
    ob.location = loc
    return ob


# ------------------------------------------------------------------ materials
floor_wood = planks('FloorWood', (0.55, 0.34, 0.18), (0.48, 0.29, 0.15), 3.0, (0.9, 0.16))
panel = planks('Panel', (0.36, 0.2, 0.1), (0.31, 0.17, 0.08), 2.0, (0.5, 0.5))
desk = planks('Desk', (0.45, 0.27, 0.13), (0.41, 0.24, 0.12), 3.0, (1.2, 0.3))
cream = bsdf_mat('Cream', (0.93, 0.86, 0.7))
gold, navy = bsdf_mat('Gold', (0.85, 0.62, 0.16), 0.5), bsdf_mat('Navy', (0.12, 0.17, 0.36))
window = emit_mat('Window', (0.78, 0.9, 1.0), 1.4)
concrete = planks('Concrete', (0.66, 0.66, 0.68), (0.61, 0.61, 0.64), 1.2, (1.5, 0.6))
asphalt = bsdf_mat('Ground', (0.55, 0.52, 0.47))
steel, white, dark = bsdf_mat('Steel', (0.42, 0.45, 0.5), 0.5), bsdf_mat('White', (0.96, 0.96, 0.94)), bsdf_mat('Dark', (0.14, 0.15, 0.2))
grass = bsdf_mat('Grass', (0.36, 0.52, 0.24))
sprite_mats = {w: sprite_mat(w) for w in ('cz', 'judge', 'pros', 'lawyer', 'guard')}

# ------------------------------------------------------------------ the courtroom
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3, 0))
fl = bpy.context.object
fl.name, fl.scale = 'CourtFloor', (16, 14, 1)
fl.data.materials.append(floor_wood)
box('BackWallLow', (16, 0.3, 1.3), (0, 9.2, 0.65), panel)
box('BackWall', (16, 0.3, 4.9), (0, 9.2, 3.75), cream)
for sx in (-1, 1):
    box(f'SideWallLow{sx}', (0.3, 14, 1.3), (sx * 8, 3, 0.65), panel)
    box(f'SideWall{sx}', (0.3, 14, 4.9), (sx * 8, 3, 3.75), cream)
    box(f'Window{sx}', (1.5, 0.08, 2.8), (sx * 5.2, 9.02, 3.3), window)
    box(f'WindowFrame{sx}', (1.75, 0.12, 3.05), (sx * 5.2, 9.08, 3.3), panel)
    cyl(f'Pillar{sx}', 0.28, 6.2, (sx * 2.9, 8.85, 3.1), cream)
box('Platform', (4.6, 2.4, 0.5), (0, 6.9, 0.25), panel)
box('Bench', (4.8, 0.9, 1.55), (0, 5.55, 0.78), panel)
box('BenchTop', (5.1, 1.1, 0.12), (0, 5.6, 1.6), desk)
box('BenchSign', (1.6, 0.05, 0.34), (0, 5.07, 1.05), gold)
cyl('Seal', 0.75, 0.08, (0, 9.0, 3.7), gold, rot=(math.pi / 2, 0, 0), verts=48)
cyl('SealInner', 0.55, 0.1, (0, 8.98, 3.7), navy, rot=(math.pi / 2, 0, 0), verts=48)
for sx, nm in ((-1, 'Defense'), (1, 'Prosecution')):
    box(f'{nm}Table', (2.6, 0.95, 0.08), (sx * 2.9, 2.2, 0.78), desk)
    box(f'{nm}TableFront', (2.6, 0.06, 0.7), (sx * 2.9, 1.75, 0.38), panel)
    box(f'{nm}Papers', (0.5, 0.36, 0.02), (sx * 2.6, 2.15, 0.83), white, rot=(0, 0, 0.2))
box('Rail', (12, 0.12, 0.08), (0, 0.4, 0.95), desk)
for i in range(13):
    box(f'RailPost{i}', (0.08, 0.08, 0.95), (-6 + i, 0.4, 0.48), desk)
judge = actor('Judge', 'judge', (0, 6.35, 0.5))
cz_in = actor('CZ_court', 'cz', (-2.45, 2.85, 0))
lawyer = actor('Lawyer', 'lawyer', (-3.65, 2.95, 0))
pros = actor('Prosecutor', 'pros', (2.9, 2.85, 0))

# ------------------------------------------------------------------ the prison outside (Lompoc)
bpy.ops.mesh.primitive_plane_add(size=1, location=(X0, 6, 0))
g = bpy.context.object
g.name, g.scale = 'Yard', (60, 40, 1)
g.data.materials.append(asphalt)
bpy.ops.mesh.primitive_plane_add(size=1, location=(X0, -9, 0.002))
g2 = bpy.context.object
g2.name, g2.scale = 'Verge', (60, 10, 1)
g2.data.materials.append(grass)
box('PrisonWall', (44, 0.8, 4.6), (X0, 14, 2.3), concrete)
box('Block', (14, 6, 7), (X0 - 6, 19, 3.5), concrete)
for i in range(6):
    box(f'BlockWin{i}', (0.5, 0.05, 1.0), (X0 - 11 + i * 2, 15.97, 5.2), dark)
box('Tower', (1.8, 1.8, 7.5), (X0 + 9, 12.5, 3.75), concrete)
box('TowerCab', (3.0, 3.0, 1.6), (X0 + 9, 12.5, 8.3), concrete)
box('TowerGlass', (3.05, 3.05, 0.7), (X0 + 9, 12.5, 8.4), window)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.5, depth=1.1, location=(X0 + 9, 12.5, 9.65), rotation=(0, 0, math.pi / 4))
bpy.context.object.data.materials.append(dark)


def fence(name, xa, xb, y, h=3.2):
    """Chain link: a subdivided plane turned into wire with the wireframe modifier, on steel posts."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=int(abs(xb - xa) * 7), y_subdivisions=int(h * 7), size=1)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (abs(xb - xa), h, 1)
    ob.rotation_euler = (math.pi / 2, 0, math.pi / 4 * 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    for v in ob.data.vertices:  # turn the square grid into diamonds
        v.co.x, v.co.z = v.co.x + v.co.z * 0.0, v.co.z
    ob.location = ((xa + xb) / 2, y, h / 2)
    w = ob.modifiers.new('Wire', 'WIREFRAME')
    w.thickness = 0.012
    ob.data.materials.append(steel)
    flat.objects.link(ob)  # no ink: the wire is drawn by itself
    scene.collection.objects.unlink(ob)
    return ob


fence('FenceL', X0 - 14, X0 - 1.5, 4.0)
fence('FenceR', X0 + 1.5, X0 + 14, 4.0)
for i, x in enumerate([X0 - 14 + k * 2.5 for k in range(12)]):
    if abs(x - X0) > 1.3:
        cyl(f'Post{i}', 0.06, 3.5, (x, 4.0, 1.75), steel, verts=10)
cyl('GatePostL', 0.09, 3.6, (X0 - 1.5, 4.0, 1.8), steel, verts=12)
cyl('GatePostR', 0.09, 3.6, (X0 + 1.5, 4.0, 1.8), steel, verts=12)
gates = []
for sx in (-1, 1):
    hinge = bpy.data.objects.new(f'GateHinge{sx}', None)
    scene.collection.objects.link(hinge)
    hinge.location = (X0 + sx * 1.5, 4.0, 0)
    leaf = fence(f'Gate{sx}', -1.45 if sx > 0 else 0.05, -0.05 if sx > 0 else 1.45, 0.0, 3.0)
    leaf.location = ((-0.75 if sx > 0 else 0.75), 0, 1.55)
    leaf.parent = hinge
    frame_bar = box(f'GateBar{sx}', (1.4, 0.06, 0.08), ((-0.75 if sx > 0 else 0.75), 0, 3.0), steel)
    frame_bar.parent = hinge
    gates.append((hinge, sx))
for z in (3.35, 3.55):
    cyl(f'Wire{z}', 0.03, 28, (X0, 4.0, z), steel, rot=(0, math.pi / 2, 0), verts=8)
box('SignBoard', (2.6, 0.08, 0.9), (X0 + 3.6, 3.2, 2.0), navy)
cyl('SignPostL', 0.05, 2.0, (X0 + 2.6, 3.24, 1.0), steel, verts=8)
cyl('SignPostR', 0.05, 2.0, (X0 + 4.6, 3.24, 1.0), steel, verts=8)
text('SignText', 'FEDERAL PRISON', (X0 + 3.6, 3.14, 2.0), 0.3, white)
cz_out = actor('CZ_prison', 'cz', (X0 - 0.3, 7.0, 0))
guard = actor('Guard', 'guard', (X0 + 2.4, 3.3, 0))

# ------------------------------------------------------------------ light
world = bpy.data.worlds.new('Sky')
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.36, 0.52, 0.85, 1)
bg.inputs['Strength'].default_value = 0.9
scene.world = world
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
scene.collection.objects.link(sun)
sun.data.energy, sun.data.color, sun.data.angle = 4.2, (1.0, 0.88, 0.7), math.radians(3)
sun.rotation_euler = (math.radians(48), 0, math.radians(-32))
lamp = bpy.data.objects.new('CourtLamp', bpy.data.lights.new('CourtLamp', 'AREA'))
scene.collection.objects.link(lamp)
lamp.data.energy, lamp.data.size, lamp.data.color = 900, 9, (1.0, 0.92, 0.8)
lamp.location = (0, 3, 6.5)

# ------------------------------------------------------------------ animation
ease = lambda u: u * u * (3 - 2 * u)


def key(ob, path, f):
    ob.keyframe_insert(path, frame=f + 1)


for f in range(N):
    u = ease(min(1.0, max(0.0, (f - 516) / 132)))
    cz_out.location = (X0 - 0.3 + 0.3 * u, 7.0 - 6.2 * u, 0)
    key(cz_out, 'location', f)
    o = ease(min(1.0, max(0.0, (f - 512) / 26)))
    for hinge, sx in gates:
        hinge.rotation_euler.z = sx * math.radians(-100) * o * -1
        key(hinge, 'rotation_euler', f)

# camera: six shots; within a shot it glides from one framing to the next, between shots it cuts
SHOTS = [  # (first frame, last frame, cam from, cam to, aim from, aim to, lens)
    (0, 180, (0, -7.2, 2.7), (0.2, -5.2, 2.3), (0, 4.5, 1.7), (-0.4, 4.5, 1.6), 26),
    (180, 240, (1.0, -0.9, 1.75), (1.25, -0.4, 1.7), (2.0, 2.85, 1.45), (2.15, 2.85, 1.45), 30),
    (240, 300, (-2.0, -1.0, 1.7), (-2.3, -0.5, 1.7), (-3.05, 2.9, 1.4), (-3.1, 2.9, 1.4), 30),
    (300, 414, (0.4, 1.4, 0.95), (0.05, 2.5, 1.05), (0, 6.3, 2.0), (0, 6.3, 2.1), 30),
    (414, 516, (X0 - 3.2, -7.5, 2.4), (X0 - 1.6, -6.2, 2.1), (X0, 6.5, 2.0), (X0, 6.5, 1.9), 26),
    (516, N, (X0 + 1.4, -3.8, 1.6), (X0 + 0.6, -3.0, 1.55), (X0, 6.0, 1.35), (X0, 1.5, 1.3), 30),
]
aim = bpy.data.objects.new('CameraAim', None)
scene.collection.objects.link(aim)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
scene.collection.objects.link(cam)
scene.camera = cam
tr = cam.constraints.new('TRACK_TO')
tr.target, tr.track_axis, tr.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
for a, b, c0, c1, a0, a1, lens in SHOTS:
    for f in range(a, b):
        u = ease((f - a) / max(1, b - a - 1))
        cam.location = Vector(c0).lerp(Vector(c1), u)
        aim.location = Vector(a0).lerp(Vector(a1), u)
        if 384 <= f < 394:  # the gavel shakes the frame
            k = (394 - f) / 10
            cam.location.z += 0.03 * k * math.sin(f * 2.7)
            cam.location.x += 0.02 * k * math.sin(f * 3.9)
        if b == N and a == 516:  # the last shot follows CZ out of the gate
            aim.location.y = min(aim.location.y, cz_out.location.y if False else aim.location.y)
        cam.data.lens = lens
        key(cam, 'location', f)
        key(aim, 'location', f)
        cam.data.keyframe_insert('lens', frame=f + 1)
for ob in (cam, aim, cam.data, cz_out) + tuple(h for h, _ in gates):
    ad = ob.animation_data
    if ad and ad.action:
        try:
            curves = ad.action.fcurves
        except AttributeError:
            curves = [c for l in ad.action.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
        for c in curves:
            for kp in c.keyframe_points:
                kp.interpolation = 'LINEAR'

ink.select_by_collection = True
ink.collection = flat
ink.collection_negation = 'EXCLUSIVE'

# ------------------------------------------------------------------ save and render
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'court_skit.blend'))
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 92
if '--stills' in argv:
    scene.render.resolution_percentage = 50
    for f in [int(x) for x in argv[argv.index('--stills') + 1].split(',')]:
        scene.frame_set(f + 1)
        scene.render.filepath = os.path.join(HERE, 'stills', f'f{f:03d}.jpg')
        bpy.ops.render.render(write_still=True)
if '--anim' in argv:
    scene.render.filepath = os.path.join(HERE, 'frames', 'f')
    bpy.ops.render.render(animation=True)
print('DONE')
