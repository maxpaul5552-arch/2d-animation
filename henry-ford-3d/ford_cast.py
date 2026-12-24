"""The Henry Ford cast, modelled and rigged in Blender from primitives (original designs, no downloaded assets).

Everyone faces -Y at yaw 0. A character is a dict of control empties; `pose()` places it for one frame. Hands and feet
are driven by two-bone IK to WORLD points, so a hand that should hold something is really on it.
"""
import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

DOWN = Vector((0, 0, -1))
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
ease = lambda u: (lambda c: c * c * (3 - 2 * c))(clamp(u))
ramp = lambda s, a, b: ease((s - a) / max(1e-6, b - a))
facing = lambda dx, dy: math.atan2(dx, -dy)
MATS = {}


# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.75, metal=0.0, bump=0.0, scale=60.0, emit=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    if bump:
        co = nt.nodes.new('ShaderNodeTexCoord')
        no = nt.nodes.new('ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = scale
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.01
        nt.links.new(co.outputs['Object'], no.inputs['Vector'])
        nt.links.new(no.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs[0], b.inputs['Normal'])
    MATS[name] = m
    return m


# ------------------------------------------------------------------ mesh helpers
def link(ob, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location, ob.rotation_euler = parent, loc, rot
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    return link(bpy.data.objects.new(name, None), parent, loc)


def finish(name, bm, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    return link(bpy.data.objects.new(name, me), parent, loc, rot)


def ball(name, size, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=24):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    bmesh.ops.scale(bm, vec=Vector(size if hasattr(size, '__len__') else (size,) * 3), verts=bm.verts)
    return finish(name, bm, m, parent, loc, rot)


def box(name, size, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.01):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.4), segments=2, affect='EDGES')
    return finish(name, bm, m, parent, loc, rot, False)


def rod(name, r, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, seg=20):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    ob = finish(name, bm, m, parent, loc, rot)
    for p in ob.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return ob


def ring(name, R, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=40):
    bm = bmesh.new()
    rows = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
             for b in (j / 8 * math.tau for j in range(8))] for a in (i / seg * math.tau for i in range(seg))]
    for i in range(seg):
        for j in range(8):
            bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % 8], rows[i][(j + 1) % 8]))
    return finish(name, bm, m, parent, loc, rot)


def stamp(name, make, mats, m, smooth=True):
    """Many copies of one small shape in one mesh. bmesh.ops on a growing mesh is quadratic, so copy arrays instead."""
    bm = bmesh.new()
    make(bm)
    bm.verts.index_update()
    vs, fs = [v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    V, F = [], []
    for M in mats:
        k = len(V)
        V += [(M @ v)[:] for v in vs]
        F += [[k + i for i in f] for f in fs]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.polygons.foreach_set('use_smooth', [smooth] * len(F))
    me.materials.append(m)
    return link(bpy.data.objects.new(name, me))


def tube(name, pts, r, m, parent=None, taper=None):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', r, 3, True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = taper[i] if taper else 1
    cu.materials.append(m)
    return link(bpy.data.objects.new(name, cu), parent)


def loft(name, rings, m, parent=None, loc=(0, 0, 0), seg=40, sub=8):
    """Body of revolution with elliptical sections. rings: (z, rx, ry, y offset), smoothed with Catmull-Rom."""
    def cr(a, b, c, d, t):
        return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
    fine = []
    for i in range(len(rings) - 1):
        q = [rings[max(0, i - 1)], rings[i], rings[i + 1], rings[min(len(rings) - 1, i + 2)]]
        for k in range(sub):
            fine.append([cr(*(w[c] for w in q), k / sub) for c in range(4)])
    fine.append(list(rings[-1]))
    bm = bmesh.new()
    rows = [[bm.verts.new((max(0.001, rx) * math.sin(a), yo - max(0.001, ry) * math.cos(a), z))
             for a in (j / seg * math.tau for j in range(seg))] for z, rx, ry, yo in fine]
    for a, b in zip(rows, rows[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    return finish(name, bm, m, parent, loc)


def shell(name, src, off, keep, m, thick=0.008, wave=None):
    """Clothing and hair: a patch of `src` pushed out along its normals where keep(co) is true."""
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * (off + (wave(v.co) if wave else 0))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context='VERTS')
    for _ in range(14):                          # relax the cut edge: a seam, not a staircase
        new = {}
        for v in bm.verts:
            e = [x for x in v.link_edges if x.is_boundary]
            if len(e) == 2:
                new[v] = v.co * 0.4 + (e[0].other_vert(v).co + e[1].other_vert(v).co) * 0.3
        for v, co in new.items():
            v.co = co
    ob = finish(name, bm, m, src.parent, src.location)
    mod = ob.modifiers.new('Thick', 'SOLIDIFY')
    mod.thickness, mod.offset = thick, 0
    return ob


# ------------------------------------------------------------------ the cast sheet
CAST = {
    # head: (half width, half depth, half height, jaw taper); body: (width, depth) factors
    'henry12': dict(scale=0.74, head=(0.175, 0.178, 0.2, 0.22), body=(0.9, 0.9), skin=(0.78, 0.44, 0.29), hair=(0.2, 0.1, 0.045),
                    cut='boy', eye=1.18, nose=(0.02, 0.032, 0.026), outfit='farmboy', freckles=True),
    'henry32': dict(scale=1.0, head=(0.142, 0.162, 0.21, 0.36), body=(0.92, 0.92), skin=(0.74, 0.41, 0.27), hair=(0.17, 0.085, 0.04),
                    cut='side', eye=1.0, nose=(0.021, 0.05, 0.05), outfit='overalls', moustache=0.9, grease=True),
    'henry55': dict(scale=1.02, head=(0.14, 0.16, 0.215, 0.4), body=(0.9, 0.9), skin=(0.72, 0.43, 0.31), hair=(0.55, 0.55, 0.56),
                    cut='side', eye=0.92, nose=(0.022, 0.054, 0.054), outfit='suit', cloth=(0.17, 0.19, 0.23), tie=(0.12, 0.03, 0.04),
                    chain=True, wrinkles=True),
    'father': dict(scale=1.05, head=(0.165, 0.17, 0.205, 0.12), body=(1.16, 1.18), skin=(0.62, 0.31, 0.19), hair=(0.3, 0.27, 0.24),
                   cut='side', eye=0.9, nose=(0.032, 0.045, 0.04), outfit='waistcoat', beard=True, hat='straw', wrinkles=True),
    'bishop': dict(scale=0.94, head=(0.175, 0.172, 0.185, 0.08), body=(1.22, 1.25), skin=(0.8, 0.45, 0.33), hair=(0.42, 0.17, 0.06),
                   cut='side', eye=1.12, nose=(0.034, 0.04, 0.034), outfit='apron', hat='cap', cheeks=True),
    'edison': dict(scale=0.98, head=(0.17, 0.172, 0.2, 0.14), body=(1.14, 1.16), skin=(0.78, 0.48, 0.36), hair=(0.86, 0.85, 0.82),
                   cut='swept', eye=0.92, nose=(0.03, 0.044, 0.042), outfit='suit', cloth=(0.12, 0.11, 0.11), bow=True, wrinkles=True, bushy=True),
}
LEG, SHIN, UP, FORE = 0.40, 0.38, 0.255, 0.245
HIP = 0.83


def build(key, name=None):
    c = CAST[key]
    n = name or key
    p = dict(name=n, spec=c, scale=c['scale'])
    root = empty(n + '_root')
    root.scale = (c['scale'],) * 3
    hips = empty(n + '_hips', root, (0, 0, HIP))
    p['root'], p['hips'] = root, hips
    bw, bd = c['body']
    skin = mat(n + '_skin', c['skin'], 0.55)
    hairm = mat(n + '_hair', c['hair'], 0.6, bump=0.5, scale=35)
    dark = mat('EyeDark', (0.012, 0.009, 0.008), 0.15)
    white = mat('EyeWhite', (0.9, 0.89, 0.86), 0.25)
    boot = mat('Boot', (0.045, 0.027, 0.018), 0.5)
    brass = mat('Brass', (0.85, 0.55, 0.16), 0.28, 1.0)
    fit = c['outfit']
    shirt = {'overalls': mat('ShirtCream', (0.66, 0.58, 0.44), 0.9, bump=0.25), 'farmboy': mat('ShirtCheck', (0.62, 0.2, 0.13), 0.9, bump=0.25),
             'waistcoat': mat('ShirtLinen', (0.72, 0.68, 0.58), 0.9, bump=0.25), 'apron': mat('ShirtStripe', (0.4, 0.5, 0.56), 0.9, bump=0.25),
             'suit': mat(n + '_cloth', c.get('cloth', (0.2, 0.2, 0.2)), 0.85, bump=0.2)}[fit]
    pants = {'overalls': mat('Denim', (0.09, 0.17, 0.3), 0.9, bump=0.35), 'farmboy': mat('BrownWool', (0.2, 0.12, 0.065), 0.9, bump=0.3),
             'waistcoat': mat('GreyWool', (0.15, 0.14, 0.13), 0.9, bump=0.3), 'apron': mat('DarkWool', (0.11, 0.1, 0.1), 0.9, bump=0.3),
             'suit': shirt}[fit]
    linen = mat('Linen', (0.88, 0.86, 0.8), 0.8)

    # --- torso
    belly = 0.03 if bw > 1.1 else 0.0
    T = [(-0.215, 0.05, 0.045, 0), (-0.195, 0.115 * bw, 0.09 * bd, 0), (-0.11, 0.158 * bw, 0.118 * bd + belly * 0.7, -belly * 0.4), (0.03, 0.163 * bw, 0.122 * bd + belly, -belly * 0.6),
         (0.15, 0.158 * bw, 0.118 * bd + belly, -belly * 0.7), (0.29, 0.183 * bw, 0.128 * bd, -0.004), (0.4, 0.192 * bw, 0.112 * bd, 0.006),
         (0.465, 0.15 * bw, 0.09 * bd, 0.012), (0.515, 0.066, 0.066, 0.012)]
    torso = loft(n + '_torso', T, shirt, hips, seg=88, sub=12)
    bv = _bvh(torso)

    def chest(x, z, out=0.012):
        hit = bv.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]
        return (hit if hit else Vector((x, -0.1, z))) + Vector((0, -out, 0))

    if fit == 'overalls':
        shell(n + '_waist', torso, 0.012, lambda v: v.z < 0.09, pants)
        shell(n + '_bib', torso, 0.014, lambda v: 0.05 < v.z < 0.36 and v.y < 0 and abs(v.x) < 0.118, pants)
        shell(n + '_pocket', torso, 0.024, lambda v: 0.2 < v.z < 0.31 and v.y < 0 and abs(v.x) < 0.055, pants, 0.006)
        for sx in (-1, 1):
            tube(f'{n}_strap{sx}', [chest(sx * 0.095, 0.34, 0.02), chest(sx * 0.1, 0.42, 0.018), (sx * 0.1, 0.0, 0.487), (sx * 0.085, 0.09, 0.43),
                                    (sx * 0.05, 0.135, 0.28), (sx * 0.03, 0.135, 0.08)], 0.014, pants, hips)
            ball(f'{n}_button{sx}', (0.014, 0.007, 0.014), brass, hips, chest(sx * 0.095, 0.335, 0.032), seg=12)
        shell(n + '_rag', torso, 0.03, lambda v: -0.03 < v.z < 0.06 and v.x > 0.1 and v.y > 0.02, mat('Rag', (0.55, 0.1, 0.07), 0.95), 0.02)
    elif fit == 'farmboy':
        shell(n + '_waist', torso, 0.012, lambda v: v.z < 0.08, pants)
        for sx in (-1, 1):
            tube(f'{n}_strap{sx}', [chest(sx * 0.085, 0.06, 0.012), chest(sx * 0.09, 0.25, 0.012), chest(sx * 0.09, 0.42, 0.014), (sx * 0.09, 0.0, 0.485),
                                    (sx * 0.07, 0.09, 0.42), (sx * 0.02, 0.13, 0.08)], 0.011, mat('Strap', (0.07, 0.045, 0.03), 0.8), hips)
    elif fit in ('waistcoat', 'apron'):
        shell(n + '_waist', torso, 0.01, lambda v: v.z < 0.05, pants)
        if fit == 'waistcoat':
            vest = mat('Vest', (0.23, 0.13, 0.07), 0.85, bump=0.3)
            shell(n + '_vest', torso, 0.016, lambda v: 0.0 < v.z < 0.455 and not (v.y < 0 and v.z > 0.25 and abs(v.x) < (v.z - 0.25) * 0.42) and abs(v.x) < 0.182 * bw, vest)
            for i in range(4):
                ball(f'{n}_vb{i}', (0.01, 0.006, 0.01), brass, hips, chest(0, 0.05 + i * 0.055, 0.03), seg=12)
        else:
            leather = mat('Leather', (0.24, 0.115, 0.045), 0.6, bump=0.3, scale=25)
            shell(n + '_apron', torso, 0.02, lambda v: v.y < 0.02 and v.z < 0.36 and abs(v.x) < (0.12 if v.z > 0.2 else 0.23), leather)
            bm = bmesh.new()
            rows = []
            for i in range(7):
                z = 0.05 - i * 0.068
                rows.append([bm.verts.new(((0.19 * bw + 0.007 * i) * math.sin(x * 1.3), -0.018 - (0.142 * bd + belly + 0.011 * i) * math.cos(x * 1.3) + 0.0012 * i * math.sin(x * 9 + i), z))
                             for x in (k / 8 - 1 for k in range(17))])
            for a, b in zip(rows, rows[1:]):
                for j in range(16):
                    bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
            sk = finish(n + '_skirt', bm, leather, hips)
            sk.modifiers.new('T', 'SOLIDIFY').thickness = 0.01
            tube(n + '_loop', [chest(-0.1, 0.35, 0.02), chest(-0.085, 0.43, 0.018), (-0.07, 0.03, 0.51), (0, 0.075, 0.525), (0.07, 0.03, 0.51), chest(0.085, 0.43, 0.018), chest(0.1, 0.35, 0.02)], 0.009, leather, hips)
    else:  # suit: shirt front, jacket with a real V opening, lapels, skirt
        shell(n + '_front', torso, 0.004, lambda v: v.y < 0 and v.z > 0.16 and abs(v.x) < 0.09, linen, 0.004)
        vy = lambda z: max(0.0, (z - 0.2) * 0.33)
        shell(n + '_jacket', torso, 0.018, lambda v: v.z < 0.485 and not (v.y < 0 and abs(v.x) < vy(v.z)), shirt, 0.012)
        loft(n + '_tails', [(-0.24, 0.185 * bw, 0.145 * bd + belly, 0), (-0.1, 0.18 * bw, 0.14 * bd + belly, 0), (0.02, 0.178 * bw, 0.137 * bd + belly, -belly * 0.4)], shirt, hips)
        for sx in (-1, 1):
            tube(f'{n}_lapel{sx}', [chest(sx * 0.006, 0.2, 0.026), chest(sx * 0.052, 0.31, 0.028), chest(sx * 0.082, 0.42, 0.026), (sx * 0.075, 0.0, 0.5)], 0.02, shirt, hips, [0.4, 1.25, 1.1, 0.6])
        if c.get('bow'):
            for sx in (-1, 1):
                ball(f'{n}_bow{sx}', (0.034, 0.012, 0.02), dark, hips, chest(sx * 0.032, 0.465, 0.026), (0, sx * 0.25, 0), 16)
            ball(n + '_bowk', 0.013, dark, hips, chest(0, 0.465, 0.034), seg=12)
        else:
            tm = mat(n + '_tie', c.get('tie', (0.3, 0.05, 0.05)), 0.6)
            tube(n + '_tie', [chest(0, 0.465, 0.02), chest(0, 0.44, 0.016), chest(0, 0.33, 0.016), chest(0, 0.22, 0.014)], 0.017, tm, hips, [1, 0.6, 1.1, 1.2])
        for i in range(3):
            ball(f'{n}_jb{i}', (0.012, 0.007, 0.012), dark, hips, chest(0, 0.03 + i * 0.06, 0.036), seg=12)
        if c.get('chain'):
            tube(n + '_chain', [chest(-0.1 + i * 0.02, 0.12 - 0.035 * math.sin(i / 8 * math.pi), 0.036) for i in range(9)], 0.0045, brass, hips)
    if fit != 'suit' or True:  # collar
        ring(n + '_collar', 0.07, 0.014, linen if fit == 'suit' else shirt, hips, (0, 0.008, 0.518), (0.12, 0, 0))
    if fit == 'overalls':
        km = mat('Kerchief', (0.5, 0.05, 0.035), 0.9, bump=0.3)
        shell(n + '_kerch', torso, 0.018, lambda v: v.z > 0.395 and (v.y > 0 and v.z > 0.47 or v.y <= 0 and abs(v.x) < (v.z - 0.39) * 1.1), km, 0.012)
        ring(n + '_kerchr', 0.071, 0.02, km, hips, (0, 0.006, 0.515), (0.14, 0, 0))

    # --- neck and head
    neck = empty(n + '_neck', hips, (0, 0.01, 0.5))
    rod(n + '_neckm', 0.06, 0.16, skin, neck, (0, 0, 0.04))
    head = empty(n + '_head', neck, (0, 0, 0.085))
    p['neck'], p['head'] = neck, head
    hw, hd, hh, jaw = c['head']
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=112, v_segments=80, radius=1)
    for v in bm.verts:
        z = v.co.z
        low = max(0.0, -z)
        k = 1 - jaw * low ** 2.1
        v.co.x *= k * hw * (1 + 0.07 * math.exp(-((z + 0.12) / 0.22) ** 2))      # cheekbones
        v.co.y = v.co.y * hd * (1 - 0.18 * low ** 2) - (0.02 * low if v.co.y < 0 else -0.012 * max(0, z))
        v.co.z = z * hh
    skull = finish(n + '_skull', bm, skin, head, (0, 0, hh * 0.9))
    fv = _bvh(skull)
    H0 = hh * 0.9

    def on(x, z, out=0.0):
        """A point on the face, in head space. x, z are measured from the middle of the head."""
        hit = fv.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
        q = hit[0] if hit[0] else Vector((x, -hd * 0.8, z))
        nn = hit[1] if hit[0] else Vector((0, -1, 0))
        if nn.y > 0:
            nn = -nn
        return q + nn * out + Vector((0, 0, H0))
    for sx in (-1, 1):
        ear = ball(f'{n}_ear{sx}', (0.018, 0.033, 0.048), skin, head, (sx * (hw + 0.008), 0.012, H0 - 0.012), (0.1, sx * 0.18, sx * -0.35), 16)
        ball(f'{n}_ear2{sx}', (0.008, 0.02, 0.032), mat(n + '_skinD', tuple(v * 0.72 for v in c['skin']), 0.6), ear, (sx * 0.013, -0.004, 0.002), seg=12)
    nx, ny, nz = c['nose']
    npos = on(0, -0.022)
    ball(n + '_nose', (nx * 0.8, ny * 0.62, nz), skin, head, npos + Vector((0, -ny * 0.12, 0.012)), (-0.28, 0, 0), 20)
    ball(n + '_nosetip', (nx * 1.12, ny * 0.6, nx * 1.0), skin, head, npos + Vector((0, -ny * 0.62, -nz * 0.55)), seg=20)
    for sx in (-1, 1):
        ball(f'{n}_nostril{sx}', (nx * 0.55, ny * 0.35, nx * 0.6), skin, head, npos + Vector((sx * nx * 0.95, -ny * 0.18, -nz * 0.62)), seg=14)
    # eyes: ball, iris, pupil, glint, and a lid that really closes
    ek = c['eye']
    ex, ez, er = hw * 0.42, 0.03, 0.031 * ek
    p['eyes'], p['lids'] = [], []
    for sx in (-1, 1):
        pos = on(sx * ex, ez, -er * 0.55)
        sock = empty(f'{n}_socket{sx}', head, pos)
        ball(f'{n}_eyeball{sx}', er, white, sock)
        look = empty(f'{n}_look{sx}', sock)
        ball(f'{n}_iris{sx}', (er * 0.56, er * 0.16, er * 0.56), mat('Iris', (0.12, 0.2, 0.27), 0.2), look, (0, -er * 0.9, 0), seg=20)
        ball(f'{n}_pupil{sx}', (er * 0.33, er * 0.1, er * 0.33), dark, look, (0, -er * 1.02, 0), seg=16)
        ball(f'{n}_glint{sx}', er * 0.11, mat('Glint', (1, 1, 1), 0.1, emit=2.0), look, (er * 0.2, -er * 1.08, er * 0.22), seg=8)
        lids = []
        for up in (1, -1):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=er * 1.2)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * up < -1e-4], context='VERTS')
            lids.append(finish(f'{n}_lid{sx}{up}', bm, skin, sock))
        p['eyes'].append(look)
        p['lids'].append(lids)
        # brow on its own control
        b = empty(f'{n}_brow{sx}', head, on(sx * ex, ez + er * 1.75, 0.006))
        bz = 1.5 if c.get('bushy') else 1.0
        tube(f'{n}_browm{sx}', [(sx * t * 0.034 * ek, 0.012 * (t * 0.5 + 0.5) ** 2 * 0.9, 0.006 * (1 - t * t)) for t in (-1, -0.5, 0, 0.5, 1)], 0.0095 * bz, hairm, b, [0.8, 1.1, 1, 0.75, 0.3])
        p[f'brow{sx}'] = b
        b['z0'] = b.location.z
    # mouth: an opening with teeth, and closed lines for each mood
    mz = -hh * (0.52 if not c.get('moustache') else 0.54)
    ctl = empty(n + '_mouth', head, on(0, mz, -0.004))
    opn = empty(n + '_mopen', ctl)
    ball(n + '_mhole', (0.036, 0.013, 0.03), mat('MouthDark', (0.06, 0.008, 0.01), 0.5), opn, (0, 0, 0), seg=24)
    ball(n + '_teeth', (0.027, 0.012, 0.009), white, opn, (0, -0.004, 0.017), seg=16)
    ball(n + '_tongue', (0.02, 0.012, 0.01), mat('Tongue', (0.5, 0.12, 0.12), 0.4), opn, (0, -0.004, -0.017), seg=16)
    p['mouth'] = {'open': opn}
    lip = mat(n + '_lip', tuple(v * k for v, k in zip(c['skin'], (0.5, 0.33, 0.33))), 0.6)
    for mood, k in (('flat', 0.0), ('smile', 1.0), ('frown', -0.8), ('smirk', 0.6)):
        pts = []
        for t in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1):
            up = k * 0.014 * t * t + (0.01 * t if mood == 'smirk' else 0)
            pts.append(on(t * 0.04, mz + up, 0.001) - ctl.location)
        p['mouth'][mood] = tube(f'{n}_m{mood}', pts, 0.0055, lip, ctl, [0.4, 0.9, 1, 1, 1, 0.9, 0.4])
    # hair
    grain = lambda v: 0.006 * math.sin(v.x * 120 + v.y * 25) + 0.004 * math.sin(v.y * 90)
    cut = c['cut']
    side = lambda v: 0.2 * hh + 0.42 * hh * clamp((-v.y) / hd + 0.1) if cut != 'boy' else 0.12 * hh + 0.33 * hh * clamp((-v.y) / hd + 0.1)

    def hairline(v):
        if c.get('hat') and v.z > 0.62 * hh:
            return False
        if v.y > hd * 0.1:                       # back and sides run down behind the ears
            return v.z > -0.42 * hh * clamp((v.y / hd - 0.1) * 2.2)
        return v.z > side(v) + (0.05 * hh * math.sin(v.x * 40) if cut == 'boy' else 0)
    shell(n + '_hairm', skull, 0.013 if cut != 'swept' else 0.017, hairline, hairm, 0.02, grain)
    if c.get('hat'):
        pass
    elif cut in ('side', 'swept'):                 # a parting: locks combed across the brow
        for i in range(7):
            t = i / 6
            x0 = hw * (0.5 - 0.1 * t)
            pts = []
            for u in (0, 0.33, 0.66, 1):
                x = x0 - u * hw * (1.15 + 0.1 * t)
                y = -hd * (0.86 - 0.62 * t) * math.sqrt(max(0.05, 1 - (x / hw * 0.86) ** 2 * 0.8))
                r2 = clamp(1 - (x / hw) ** 2 * 0.72 - (y / hd) ** 2 * 0.86, 0.02)
                pts.append((x, y, H0 + hh * math.sqrt(r2) + 0.016 + 0.012 * math.sin(u * math.pi)))
            tube(f'{n}_lock{i}', pts, 0.022, hairm, head, [0.7, 1.05, 0.95, 0.45])
    else:                                        # the boy: a short tousled fringe
        for i in range(9):
            t = i / 8 * 2 - 1
            a = on(t * hw * 0.72, hh * (0.62 - 0.1 * abs(t)), 0.016)
            b = on(t * hw * 0.8 + 0.012, hh * (0.4 + 0.05 * math.sin(i * 2.3) - 0.06 * abs(t)), 0.016)
            tube(f'{n}_fr{i}', [a, (a + b) / 2 + Vector((0, -0.006, 0)), b], 0.02, hairm, head, [1, 0.95, 0.2])
        for i, (x, y) in enumerate(((0.02, 0.05), (-0.03, 0.03), (0.05, 0.02))):
            tube(f'{n}_tuft{i}', [(x, y, H0 + hh * 0.97), (x + 0.015, y + 0.01, H0 + hh * 1.12), (x + 0.045, y + 0.015, H0 + hh * 1.17)], 0.014, hairm, head, [1.2, 0.8, 0.2])
    if c.get('moustache'):
        k = c['moustache']
        for sx in (-1, 1):
            tube(f'{n}_mou{sx}', [on(sx * x * k, mz + z, o) for x, z, o in ((0.002, 0.036, 0.008), (0.02, 0.034, 0.012), (0.042, 0.022, 0.01), (0.058, 0.012, 0.006))], 0.0125, hairm, head, [0.9, 1.15, 0.85, 0.2])
    if c.get('beard'):
        def full(v):
            t = clamp((-v.y) / hd)
            mouth = (v.x / 0.052) ** 2 + ((v.z - mz) / 0.026) ** 2 < 1 and v.y < 0
            return v.z < (-0.1 - 0.26 * t) * hh and v.y < hd * 0.35 and not mouth
        shell(n + '_beard', skull, 0.017, full, hairm, 0.024, grain)
        ball(n + '_chin', (0.07, 0.045, 0.06), hairm, head, on(0, -hh * 0.86, 0.004))
        for sx in (-1, 1):
            tube(f'{n}_mou{sx}', [on(sx * x, mz + z, 0.014) for x, z in ((0.002, 0.034), (0.03, 0.032), (0.056, 0.012), (0.066, -0.012))], 0.013, hairm, head, [0.9, 1.1, 1, 0.6])
    deep = mat(n + '_crease', tuple(v * 0.7 for v in c['skin']), 0.65)
    if c.get('wrinkles'):
        for i, z in enumerate((0.4, 0.49)):
            tube(f'{n}_wr{i}', [on(t * hw * 0.42, hh * z + 0.004 * math.cos(t * 3), 0.0) for t in (-1, -0.5, 0, 0.5, 1)], 0.0032, deep, head, [0.2, 1, 1, 1, 0.2])
        for sx in (-1, 1):
            tube(f'{n}_na{sx}', [on(sx * 0.036, -hh * 0.27, 0), on(sx * 0.052, -hh * 0.38, 0), on(sx * 0.056, -hh * 0.5, 0)], 0.0034, deep, head, [0.3, 1, 0.3])
    if c.get('cheeks'):
        for sx in (-1, 1):
            shell(f'{n}_blush{sx}', skull, 0.0015, lambda v, sx=sx: v.y < 0 and (v.x - sx * hw * 0.6) ** 2 + (v.z + hh * 0.24) ** 2 < 0.028 ** 2, mat('Blush', (0.86, 0.36, 0.28), 0.6), 0.001)
    if c.get('freckles'):
        for i in range(12):
            sx = -1 if i % 2 else 1
            ball(f'{n}_frk{i}', (0.0042, 0.002, 0.0042), deep, head, on(sx * (0.05 + 0.014 * (i % 5)), -0.034 - 0.011 * (i % 3), 0.0), seg=8)
    if c.get('grease'):
        g = mat('Grease', (0.05, 0.035, 0.03), 0.4)
        for i, (x, z, a, b) in enumerate(((0.088, -0.05, 0.026, 0.009), (0.078, -0.072, 0.018, 0.007), (-0.05, 0.115, 0.024, 0.008))):
            shell(f'{n}_gr{i}', skull, 0.0015, lambda v, x=x, z=z, a=a, b=b: v.y < 0 and ((v.x - x) / a) ** 2 + ((v.z - z - (v.x - x) * 0.3) / b) ** 2 < 1, g, 0.001)
    if c.get('hat') == 'cap':
        cm = mat('Tweed', (0.2, 0.19, 0.17), 0.95, bump=0.5, scale=45)
        capg = empty(n + '_hat', head, (0, 0, 0))
        ball(n + '_cap', (hw * 1.24, hd * 1.26, 0.075), cm, capg, (0, 0.004, H0 + hh * 0.72), (0.1, 0, 0), 32)
        rod(n + '_band', hw * 1.07, 0.05, cm, capg, (0, 0.0, H0 + hh * 0.56), (0.08, 0, 0), seg=40)
        ball(n + '_peak', (hw * 0.86, 0.085, 0.011), cm, capg, (0, -hd * 1.12, H0 + hh * 0.53), (0.2, 0, 0), 28)
        ball(n + '_capbtn', 0.012, cm, capg, (0, 0.0, H0 + hh * 0.72 + 0.075), seg=12)
        p['hat'] = capg
    elif c.get('hat') == 'straw':
        sm = mat('Straw', (0.72, 0.52, 0.24), 0.9, bump=0.8, scale=70)
        hg = empty(n + '_hat', head)
        loft(n + '_hatm', [(0, hw * 1.95, hd * 1.95, 0), (0.012, hw * 1.95, hd * 1.95, 0), (0.02, hw * 1.12, hd * 1.12, 0), (0.09, hw * 1.02, hd * 1.02, 0), (0.125, hw * 0.75, hd * 0.75, 0), (0.13, 0.01, 0.01, 0)], sm, hg, (0, 0.01, H0 + hh * 0.5), 48).rotation_euler.x = 0.06
        rod(n + '_hatband', hw * 1.13, 0.026, mat('HatBand', (0.12, 0.05, 0.03), 0.8), hg, (0, 0.008, H0 + hh * 0.5 + 0.034), (0.06, 0, 0), seg=40).scale = (1, hd / hw, 1)
        p['hat'] = hg

    # --- stick-man limbs, as in the 2D version: one black line per arm and leg, round ends, a short dash for the foot
    ink = mat('Ink', (0.012, 0.012, 0.014), 0.45)
    r = 0.0155 / c['scale'] ** 0.5
    for sx in (-1, 1):
        sh = empty(f'{n}_sh{sx}', hips, (sx * 0.166 * bw, 0.006, 0.408))
        el = empty(f'{n}_el{sx}', sh, (0, 0, -UP))
        hand = empty(f'{n}_hand{sx}', el, (0, 0, -FORE - 0.055))
        rod(f'{n}_uarm{sx}', r, UP, ink, sh, (0, 0, -UP / 2))
        ball(f'{n}_elb{sx}', r, ink, el, seg=16)
        rod(f'{n}_farm{sx}', r, FORE + 0.055, ink, el, (0, 0, -(FORE + 0.055) / 2))
        ball(f'{n}_tip{sx}', r * 1.25, ink, hand, seg=16)
        hp = empty(f'{n}_hp{sx}', hips, (sx * 0.082 * bw, 0, -0.02))
        kn = empty(f'{n}_kn{sx}', hp, (0, 0, -LEG))
        ft = empty(f'{n}_ft{sx}', kn, (0, 0, -SHIN))
        rod(f'{n}_thigh{sx}', r, LEG, ink, hp, (0, 0, -LEG / 2))
        ball(f'{n}_knee{sx}', r, ink, kn, seg=16)
        rod(f'{n}_shin{sx}', r, SHIN + 0.04, ink, kn, (0, 0, -(SHIN + 0.04) / 2))
        tube(f'{n}_foot{sx}', [(0, 0.004, -0.043), (sx * 0.022, -0.055, -0.044), (sx * 0.04, -0.1, -0.044)], r * 1.05, ink, ft)
        for e in (sh, el, hp, kn, ft):
            e.rotation_mode = 'QUATERNION'
        p[f'sh{sx}'], p[f'el{sx}'], p[f'hand{sx}'], p[f'hp{sx}'], p[f'kn{sx}'], p[f'ft{sx}'] = sh, el, hand, hp, kn, ft
    return p


def _bvh(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


# ------------------------------------------------------------------ posing
def _two_bone(S, T, a, b, pole):
    d = T - S
    L = clamp(d.length, abs(a - b) + 1e-3, a + b - 1e-3)
    u = d.normalized() if d.length > 1e-6 else DOWN
    x = (a * a - b * b + L * L) / (2 * L)
    h = math.sqrt(max(0.0, a * a - x * x))
    side = pole - u * pole.dot(u)
    side = side.normalized() if side.length > 1e-5 else Vector((0, 1, 0))
    E = S + u * x + side * h
    return E, S + u * L


def _aim(joint_up, joint_low, S, E, T):
    q = DOWN.rotation_difference((E - S).normalized())
    joint_up.rotation_quaternion = q
    joint_low.rotation_quaternion = DOWN.rotation_difference((q.inverted() @ (T - E)).normalized())
    return q @ joint_low.rotation_quaternion


def pose(p, f, s, loc, yaw, lean=0.0, twist=0.0, tilt=0.0, drop=0.0, head=(0, 0, 0), hands=None, feet=None, walk=None, look=(0, 0),
         brow=0.0, lift=0.0, mouth='flat', gape=0.5, wide=1.0, lid=0.36, seed=0.0, pole=None):
    """One frame of one actor. hands/feet: {side: world point}. Local hand points can be given as ('L', x, y, z).
    brow > 0 is stern, < 0 worried. walk: phase in radians, for a stride along the facing direction."""
    k = p['scale']
    breathe = math.sin(s * 2.3 + seed)
    p['root'].location, p['root'].rotation_euler = loc, (0, 0, yaw)
    bob = 0.02 * abs(math.cos(walk)) if walk is not None else 0.0
    hl = Vector((0.006 * math.sin(s * 0.9 + seed), 0, HIP - 0.012 - drop + bob + 0.003 * breathe))
    p['hips'].location = hl
    he = Euler((lean, tilt, twist))
    p['hips'].rotation_euler = he
    R = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(k, 4)
    inv = (R @ Matrix.Translation(hl) @ he.to_matrix().to_4x4()).inverted()
    bw = p['spec']['body'][0]
    for sx in (-1, 1):
        # arms
        S = Vector((sx * 0.166 * bw, 0.006, 0.408))
        t = (hands or {}).get(sx)
        if t is None:
            sw = 0.16 * math.sin(walk) * sx if walk is not None else 0.012 * math.sin(s * 1.3 + seed + sx)
            t = ('L', sx * (0.235 * max(1.0, bw * 0.97)), -0.045 + sw, -0.05 + 0.4 * abs(sw) * (walk is not None))
        T = Vector(t[1:]) if isinstance(t, tuple) and t[0] == 'L' else inv @ Vector(t)
        E, T = _two_bone(S, T, UP, FORE + 0.055, Vector(pole[sx]) if pole and sx in pole else Vector((sx * 0.55, 0.6, -0.5)))
        _aim(p[f'sh{sx}'], p[f'el{sx}'], S, E, T)
        # legs
        S = Vector((sx * 0.082 * bw, 0, -0.02))
        ftw = (feet or {}).get(sx)
        if ftw is None:
            fy, fz = 0.0, 0.0
            if walk is not None:
                fy, fz = -0.2 * math.sin(walk) * -sx, 0.07 * max(0.0, math.cos(walk) * -sx)
            ftw = R @ Vector((sx * 0.095, fy, 0.06 + fz))
        T = inv @ Vector(ftw)
        E, T = _two_bone(S, T, LEG, SHIN, Vector((sx * 0.12, -1, 0)))
        q = _aim(p[f'hp{sx}'], p[f'kn{sx}'], S, E, T)
        p[f'ft{sx}'].rotation_quaternion = (he.to_quaternion() @ q).inverted()    # soles stay flat
    p['neck'].rotation_euler = (-lean * 0.55 + 0.4 * head[0], 0.4 * head[2], 0.4 * head[1] - twist * 0.5)
    p['head'].rotation_euler = (0.6 * head[0] + 0.012 * breathe, 0.6 * head[2], 0.6 * head[1])
    # face
    blink = ((s + seed * 0.71) % 3.1) < 0.11
    close = 1.0 if blink else clamp(lid)
    for look_e, lids in zip(p['eyes'], p['lids']):
        look_e.rotation_euler = (look[1], 0, look[0])
        lids[0].rotation_euler.x = -1.15 + 1.2 * close + 0.25
        lids[1].rotation_euler.x = 0.95 - 0.45 * close
    for sx in (-1, 1):
        b = p[f'brow{sx}']
        b.rotation_euler.y = -sx * 0.5 * brow
        b.location.z = b['z0'] + 0.018 * lift - 0.007 * max(0, brow)
    for m, ob in p['mouth'].items():
        on = m == mouth
        ob.scale = ((wide, 1, max(0.12, gape)) if m == 'open' else (1, 1, 1)) if on else (0.0001,) * 3
    key(p, f)


KEYS = {}


def rec(ob, path, f):
    """Remember one key; flush() writes them all at once (keyframe_insert is far too slow for 200 bricks x 550 frames)."""
    v = getattr(ob, path)
    KEYS.setdefault((ob, path), []).append((f, tuple(v) if hasattr(v, '__len__') else (v,)))


def flush():
    for (ob, path), ks in KEYS.items():
        ad = ob.animation_data or ob.animation_data_create()
        if not ad.action:
            ad.action = bpy.data.actions.new(ob.name)
        scalar = not hasattr(getattr(ob, path), '__len__')
        for i in range(len(ks[0][1])):
            fc = ad.action.fcurve_ensure_for_datablock(ob, path, index=0 if scalar else i)
            fc.keyframe_points.add(len(ks))
            fc.keyframe_points.foreach_set('co', [c for f, v in ks for c in (f, v[i])])
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
            fc.update()
    KEYS.clear()


def key(p, f):
    for k in ('root', 'hips'):
        rec(p[k], 'location', f)
        rec(p[k], 'rotation_euler', f)
    for k in ('neck', 'head'):
        rec(p[k], 'rotation_euler', f)
    for sx in (-1, 1):
        for k in ('sh', 'el', 'hp', 'kn', 'ft'):
            rec(p[f'{k}{sx}'], 'rotation_quaternion', f)
        rec(p[f'brow{sx}'], 'rotation_euler', f)
        rec(p[f'brow{sx}'], 'location', f)
    for e, lids in zip(p['eyes'], p['lids']):
        rec(e, 'rotation_euler', f)
        for l in lids:
            rec(l, 'rotation_euler', f)
    for ob in p['mouth'].values():
        rec(ob, 'scale', f)


# ------------------------------------------------------------------ render setup shared by the scenes
def setup(W, H, FPS, samples=16):
    sc = bpy.context.scene
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            sc.render.engine = e
            break
        except TypeError:
            pass
    sc.eevee.taa_render_samples = samples
    try:
        sc.eevee.use_raytracing = False
    except AttributeError:
        pass
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = W, H, FPS
    return sc


def lamp(name, kind, loc, energy, color, size=0.3, aim=None):
    l = bpy.data.lights.new(name, kind)
    l.energy, l.color = energy, color
    if kind == 'AREA':
        l.size = size
    elif kind == 'SUN':
        l.angle = size
    else:
        l.shadow_soft_size = size
    ob = link(bpy.data.objects.new(name, l), None, loc)
    if aim is not None:
        ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def camera(lens=50):
    cam = link(bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')))
    cam.data.lens = lens
    bpy.context.scene.camera = cam
    return cam


def shoot(cam, f, loc, aim, lens, roll=0.0):
    cam.location = loc
    cam.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.rotation_euler.rotate_axis('Z', roll)
    cam.data.lens = lens
    rec(cam, 'location', f)
    rec(cam, 'rotation_euler', f)
    rec(cam.data, 'lens', f)
