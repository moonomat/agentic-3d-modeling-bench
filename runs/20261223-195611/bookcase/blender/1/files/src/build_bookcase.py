"""Parametric X-side bookcase.   blender -b --factory-startup -P src/build_bookcase.py [-- key=json_value ...]
All dimensions in millimetres.  Blender axes: X width, -Y front, Z up  (glTF: Y up, front +Z)."""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import textures as T

# ------------------------------------------------------------------ parameters
P = dict(
    width=805, height=1905, depth=335,          # overall envelope
    # crown / top board
    crown_h=18, crown_side=21.5, crown_front=22, crown_lip=5, crown_fillet_h=2.5, crown_fillet_out=4.5, crown_steps=8,
    # legs
    leg=40, leg_round=1.8, groove_z=56, groove_h=3.5, groove_d=1.4, foot_taper=12.5, foot_curve=2.0,
    # shelves: top surface of the lowest one, pitch, count
    shelf_z0=94, shelf_pitch=360, shelf_n=5, shelf_board=16,
    nosing_h=34, nosing_t=18, nosing_recess=8, nosing_round=1.8,
    # side frames
    side_recess=7, side_t=20, side_rail_h=44, side_top_rail_h=31, railed_shelves=(0, 2, 3),
    brace_w=21, brace_bays=((0, 2), (3, 'top')),
    # top frame
    apron_h=24, apron_t=18, apron_recess=4, back_rail_h=20, back_rail_t=12,
    cleat_h=20, cleat_proud=3, cleat_screw_inset=19, brass_d=9,
    # back panels
    back_t=5, back_inset=1.2, back_rabbet=13, back_z0=80, back_gap=0.8,
    screw_d=7, screw_edge=5.5, screw_proud=0.9, screw_rows=(.145, .50, .862), back_seam_drop=1.5,
    out='',                                     # output folder; '' = working folder (blend goes to src/)
    # texture tile sizes (along grain, across grain)
    solid_tile=(2000, 300), ply_tile=(900, 1900),
)
for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []):
    k, v = a.split('=', 1); assert k in P, k; P[k] = json.loads(v)
p = type('P', (), P)
MM = .001

# ------------------------------------------------------------------ derived
CB = p.height - p.crown_h                       # underside of top board = top of legs
HX = p.width / 2 - p.crown_side                 # outer face of legs
YF = -p.depth / 2 + p.crown_front               # front face of legs
YB = p.depth / 2                                # rear face of legs and crown
IX = HX - p.leg                                 # inner face of legs
SX = HX - p.side_recess - p.side_t              # inner face of side frames
OF, OB = YF + p.leg, YB - p.leg                 # side opening front / back
YP = YB - p.back_inset - p.back_t               # front face of back panel
SHELF = [p.shelf_z0 + i * p.shelf_pitch for i in range(p.shelf_n)]
UNDER = [z - p.nosing_h for z in SHELF]

# ------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
root = bpy.data.objects.new('Bookcase', None); scn.collection.objects.link(root)
tools = bpy.data.collections.new('Cutters'); scn.collection.children.link(tools)

def srgb(c): return tuple(((v / 255) / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)
def wood_mat(name, imgs, tint=None, nstr=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    def tex(i):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = i; return n
    c, o, n = (tex(i) for i in imgs)
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1
        L(c.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = tuple(tint) + (1,)
        L(mx.outputs[2], b.inputs['Base Color'])
    else: L(c.outputs['Color'], b.inputs['Base Color'])
    s = nt.nodes.new('ShaderNodeSeparateColor'); L(o.outputs['Color'], s.inputs[0])
    L(s.outputs['Green'], b.inputs['Roughness']); L(s.outputs['Blue'], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstr
    L(n.outputs['Color'], nm.inputs['Color']); L(nm.outputs['Normal'], b.inputs['Normal'])
    return m
def plain_mat(name, col, rough, metal):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; return m

SOLID = T.make_set('solid_wood', T.solid_wood, (1024, 4096),
    dict(base=(132, 94, 64), light=(152, 111, 77), dark=(107, 74, 50), pore=(60, 39, 27)), .55)
PLY = T.make_set('veneer', T.plywood, (4096, 2048),
    dict(base=(136, 100, 73), light=(150, 106, 69), dark=(112, 83, 64), line=(182, 138, 92), pore=(64, 43, 31)), .45)
WOOD = wood_mat('Stained solid wood', SOLID)
VENEER = wood_mat('Stained plywood veneer', PLY)
DARK = wood_mat('Stained shelf board', SOLID, tint=(.44, .39, .37))
BRASS = plain_mat('Brass screw', (205, 164, 84), .3, 1)
BLACK = plain_mat('Black oxide screw', (38, 34, 32), .45, .8)

# ------------------------------------------------------------------ modelling helpers
PARTS = []
def obj(name, verts, faces, mat, grain, bevel=0, seg=2, coll=None, tile='solid', shift=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([Vector(v) * MM for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (coll or scn.collection).objects.link(o)
    if coll: o.hide_render = True; o.display_type = 'WIRE'; return o
    o.parent = root
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
    o['grain'] = tuple(Vector(grain).normalized()) if grain else (0, 0, 0)
    o['tile'] = tile
    i = len(PARTS); o['shift'] = shift or ((i * 617.3) % 2000, (i * 113.7) % 300)
    PARTS.append(o)
    if bevel:
        b = o.modifiers.new('Edge', 'BEVEL'); b.width = bevel * MM; b.segments = seg
        b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); b.harden_normals = True
    for f in me.polygons: f.use_smooth = True
    return o
def cut(o, cutter):
    m = o.modifiers.new('Cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = cutter
    if o.modifiers.find('Edge') >= 0: o.modifiers.move(len(o.modifiers) - 1, 0)
def prism(poly, axis, a, b):
    """Extrude a 2-D polygon along axis; polygon coordinates are the two remaining axes in xyz order."""
    n = len(poly); i = 'xyz'.index(axis)
    def P3(q, h): q = list(q); q.insert(i, h); return q
    return ([P3(q, a) for q in poly] + [P3(q, b) for q in poly],
            [list(range(n)), list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)])
def box(x0, x1, y0, y1, z0, z1): return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'z', z0, z1)
def loft(rings, close_first=True):
    n = len(rings[0]); v = [q for r in rings for q in r]; f = [list(range(n)), list(range(len(v) - n, len(v)))]
    for i in range(len(rings) - 1):
        f += [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for k in range(n)]
    return v, f

# ------------------------------------------------------------------ legs
def leg(name, sx, front):
    """Loft of rounded squares; the foot tapers on its two inner faces, a V-groove runs round above it."""
    ox, oy = sx * HX, (YF if front else YB); dx, dy = -sx, (1 if front else -1)
    def ring(z, tap=0, ins=0, r=p.leg_round):
        a, b = ins, p.leg - tap - ins; pts = []
        for cx, cy, q in ((a + r, a + r, 180), (b - r, a + r, 270), (b - r, b - r, 0), (a + r, b - r, 90)):
            for k in range(4):
                t = math.radians(q + 30 * k); pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        return [(ox + dx * u, oy + dy * v, z) for u, v in pts]
    gz, gh = p.groove_z, p.groove_h; top = gz - gh / 2
    rings = [ring(0, p.foot_taper, 1.5)]
    for i in range(11):
        z = 1.5 + (top - 1.5) * i / 10; rings.append(ring(z, p.foot_taper * (1 - z / top) ** p.foot_curve))
    rings += [ring(gz - .5, 0, p.groove_d), ring(gz + .5, 0, p.groove_d), ring(gz + gh / 2), ring(CB)]
    o = obj(name, *loft(rings), WOOD, (0, 0, 1))
    if not front:                                # stopped rabbet that receives the back panel
        i0, i1 = sx * (IX - 5), sx * (IX + p.back_rabbet)
        c = obj(name + ' rabbet', *box(min(i0, i1), max(i0, i1), YP, YB + 5, p.back_z0, CB + 5), None, None, coll=tools)
        cut(o, c)
for sx, s in ((-1, 'left'), (1, 'right')):
    leg(f'Leg front {s}', sx, True); leg(f'Leg back {s}', sx, False)

# ------------------------------------------------------------------ crown: moulding profile run round front and sides
def crown():
    fo, fh = p.crown_fillet_out, p.crown_fillet_h; r = p.crown_lip / 2; F = p.crown_front
    prof = [(0, 0), (fo, 0), (fo, fh)]           # (projection from legs, height above underside)
    x0, h0, x1, h1 = fo + .8, fh, F - r * .9, p.crown_h - p.crown_lip
    for i in range(p.crown_steps + 1):           # shallow cove
        t = i / p.crown_steps; bow = .13 * math.sin(math.pi * t)
        prof.append((x0 + (x1 - x0) * (t - bow), h0 + (h1 - h0) * (t + bow)))
    for i in range(1, 8):                        # rounded lip
        t = math.radians(-90 + 180 * i / 8); prof.append((F - r + r * math.cos(t), p.crown_h - r + r * math.sin(t)))
    prof.append((F - r, p.crown_h))
    k = p.crown_side / F
    rings = [[(-HX - o * k, YF - o, CB + h), (HX + o * k, YF - o, CB + h), (HX + o * k, YB, CB + h), (-HX - o * k, YB, CB + h)] for o, h in prof]
    return loft(rings)
obj('Crown top', *crown(), WOOD, (1, 0, 0))

# ------------------------------------------------------------------ shelves
def shelf_board():
    y0 = YF + p.nosing_recess + p.nosing_t
    r = [(IX, y0), (IX, OF), (SX, OF), (SX, OB), (IX, OB), (IX, YP)]
    return [(-x, y) for x, y in r[::-1]] + r
for i, z in enumerate(SHELF):
    obj(f'Shelf {i+1} board', *prism(shelf_board()[::-1], 'z', z - p.shelf_board, z), DARK, (1, 0, 0), .4, 1)
    y0 = YF + p.nosing_recess
    n = obj(f'Shelf {i+1} nosing', *box(-IX, IX, y0, y0 + p.nosing_t, UNDER[i], z), [WOOD, DARK], (1, 0, 0), p.nosing_round, 3)
    for f in n.data.polygons:                    # shelf surface colour continues over the nosing
        if abs(f.normal.z) > .9: f.material_index = 1

# ------------------------------------------------------------------ side frames
def brace_poly(a, b, z0, z1): return [(a, z1), (a + (p.brace_w if b > a else -p.brace_w), z1), (b, z0), (b - (p.brace_w if b > a else -p.brace_w), z0)]
for sx, s in ((-1, 'left'), (1, 'right')):
    xo, xi = sx * (HX - p.side_recess), sx * SX; xm = (xo + xi) / 2; X = lambda a, b: (min(a, b), max(a, b))
    for i in p.railed_shelves:
        obj(f'Side rail {i+1} {s}', *box(*X(xo, xi), OF, OB, UNDER[i], UNDER[i] + p.side_rail_h), WOOD, (0, 1, 0), 1)
    obj(f'Side rail top {s}', *box(*X(xo, xi), OF, OB, CB - p.side_top_rail_h, CB), WOOD, (0, 1, 0), 1)
    for n, (lo, hi) in enumerate(p.brace_bays):
        z0 = UNDER[lo] + p.side_rail_h; z1 = CB - p.side_top_rail_h if hi == 'top' else UNDER[hi]
        # brace A: back-top to front-bottom (through on the outside); B: front-top to back-bottom - half-lapped
        for tag, (a, b) in (('A', (OB, OF)), ('B', (OF, OB))):
            o = obj(f'Brace {n+1}{tag} {s}', *prism(brace_poly(a, b, z0, z1), 'x', *X(xo, xi)), WOOD, (0, b - a, z0 - z1), .8, 2)
            half = X(xm, xi + sx * -5) if tag == 'A' else X(xo + sx * 5, xm)
            c = obj(f'{o.name} lap', *prism(brace_poly(b, a, z0, z1), 'x', *half), None, None, coll=tools)
            cut(o, c)

# ------------------------------------------------------------------ top frame, cleats, screws
y0 = YF + p.apron_recess; YA = y0 + p.apron_t; YR = YP - p.back_rail_t
obj('Top apron', *box(-IX, IX, y0, YA, CB - p.apron_h, CB), WOOD, (1, 0, 0), 1.2)
CX = IX - p.cleat_proud
obj('Top back rail', *box(-IX, IX, YR, YP, CB - p.back_rail_h, CB), WOOD, (1, 0, 0), .8)
def screw(name, d, proud, mat):
    """Low domed head with a cross recess, axis +Z, seat at z=0."""
    r = d / 2; rings = []
    for rr, h in ((1, -.6), (1, .25), (.93, .6), (.75, .85), (.5, .97), (.3, 1)):
        rings.append([(r * rr * math.cos(math.tau * k / 24), r * rr * math.sin(math.tau * k / 24), h * proud) for k in range(24)])
    a, b = r * .16, r * .56
    cross = [(a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a), (-a, -b), (a, -b), (a, -a), (b, -a), (b, a)]
    c = obj(name + ' recess', *prism(cross, 'z', -.35 * proud, proud * 3), None, None, coll=tools)
    o = obj(name, *loft(rings), mat, None); cut(o, c); PARTS.remove(o)
    return o
def place(proto, name, pts, rot):
    for k, q in enumerate(pts):
        o = bpy.data.objects.new(f'{name} {k+1}', proto.data); scn.collection.objects.link(o); o.parent = root
        o.matrix_local = Matrix.Translation(Vector(q) * MM) @ rot
        SCREWS.append(o)
SCREWS = []
def bake(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
brass = screw('Brass screw', p.brass_d, 1.0, BRASS); black = screw('Back screw', p.screw_d, p.screw_proud, BLACK)
bake(brass); bake(black)
zc = CB - p.cleat_h / 2
for sx, s in ((-1, 'left'), (1, 'right')):
    poly = [(CX, YA), (IX, YA), (IX, OF), (SX, OF), (SX, OB), (IX, OB), (IX, YR), (CX, YR)]
    obj(f'Top cleat {s}', *prism([(sx * x, y) for x, y in poly], 'z', CB - p.cleat_h, CB), WOOD, (0, 1, 0), .6, 1)
    place(brass, f'Cleat screw {s}', [(sx * CX, OF + p.cleat_screw_inset, zc), (sx * CX, OB - p.cleat_screw_inset, zc)],
          Matrix.Rotation(-sx * math.pi / 2, 4, 'Y'))

# ------------------------------------------------------------------ back: one veneer panel per bay, seams at shelf tops
edges = [p.back_z0] + [z - p.back_seam_drop for z in SHELF[1:]] + [CB]; bx = IX + p.back_rabbet; pts = []
for i, (z0, z1) in enumerate(zip(edges, edges[1:])):
    g0, g1 = (p.back_gap / 2 if i else 0), (p.back_gap / 2 if i < len(edges) - 2 else 0)
    obj(f'Back panel {i+1}', *box(-bx + .4, bx - .4, YP, YP + p.back_t, z0 + g0, z1 - g1), VENEER, (1, 0, 0), .5, 1, tile='ply', shift=(450 + i * 233, i * 97))
    n = z1 - z0; e = p.screw_edge
    pts += [(sx * (bx - e), z0 + n * t) for sx in (-1, 1) for t in (p.screw_rows)]
    pts.append((0, z1 - e))
pts += [(sx * (bx - q), z) for sx in (-1, 1) for q, z in ((53, CB - p.screw_edge), (32, p.back_z0 + p.screw_edge))] + [(0, p.back_z0 + p.screw_edge)]
place(black, 'Back panel screw', [(x, YP + p.back_t, z) for x, z in pts], Matrix.Rotation(-math.pi / 2, 4, 'X'))
for o in (brass, black): bpy.data.objects.remove(o)

# ------------------------------------------------------------------ keep an editable copy (live bevels / booleans)
bpy.context.view_layer.layer_collection.children['Cutters'].hide_viewport = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(p.out or HERE, 'bookcase_parametric.blend'), compress=True)

# ------------------------------------------------------------------ apply modifiers, grain-aligned UVs, export
def uv_map(o):
    me = o.data; g = Vector(o['grain']); tl = P[o['tile'] + '_tile']; sh = o['shift']
    uv = (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data
    ax = [Vector(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    for f in me.polygons:
        # dominant axis in the part's own frame (grain, two cross axes)
        c1 = min(ax, key=lambda a: abs(a.dot(g))); c1 = (c1 - g * c1.dot(g)).normalized(); c2 = g.cross(c1)
        n = max((g, c1, c2), key=lambda a: abs(a.dot(f.normal)))
        if n is g: u, v = c1, c2; k = 1
        else: u, v = g, (c2 if n is c1 else c1); k = 1
        # right-handed tangent frame so the normal map is never mirrored
        s = 1 if u.cross(v).dot(f.normal) > 0 else -1
        off = 60 * (1 + [g, c1, c2].index(n)) + (30 if n.dot(f.normal) > 0 else 0)
        for li in f.loop_indices:
            q = me.vertices[me.loops[li].vertex_index].co / MM
            uv[li].uv = ((q.dot(u) + sh[0] + (off * 7 if o['tile'] == 'ply' else 0)) / tl[0], (s * q.dot(v) + sh[1] + off) / tl[1])
for o in PARTS:
    bake(o); uv_map(o)
for o in list(tools.objects): bpy.data.objects.remove(o)
bpy.data.collections.remove(tools)
for o in SCREWS: 
    for f in o.data.polygons: f.use_smooth = False if len(f.vertices) > 8 else True
for o in PARTS + SCREWS:
    if not o.data.get('sm'): o.data.set_sharp_from_angle(angle=math.radians(35)); o.data['sm'] = 1
for o in PARTS + SCREWS:
    for k in ('grain', 'tile', 'shift'):
        if k in o: del o[k]
    if 'sm' in o.data: del o.data['sm']
bpy.context.view_layer.update()
co = np.array([o.matrix_world @ v.co for o in PARTS + SCREWS for v in o.data.vertices]) * 1000
print('BBOX mm', co.min(0).round(2), co.max(0).round(2), 'size', np.ptp(co, 0).round(2))
print('TRIS', sum(len(f.vertices) - 2 for o in PARTS + SCREWS for f in o.data.polygons), 'OBJECTS', len(PARTS + SCREWS))
bpy.ops.export_scene.gltf(filepath=os.path.join(p.out or ROOT, 'result.glb'), export_format='GLB', export_yup=True, export_apply=True,
    export_image_format='JPEG', export_image_quality=92, export_extras=False, export_cameras=False, export_lights=False, export_animations=False)
