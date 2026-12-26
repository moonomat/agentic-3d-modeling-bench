"""Parametric X-brace bookcase.   blender -b -P build_bookcase.py [-- key=value ...]
All lengths in centimetres. Blender axes: X = width, -Y = front, Z = up
(the glTF export turns this into Y up, front = +Z)."""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import textures as T

P = dict(
    width=80.5, height=190.5, depth=33.5,          # overall
    # top
    top_t=2.0, top_overhang=2.1,                   # overhang on front and both sides, rear is flush
    top_nose=0.95, top_nose_r=0.42, top_foot=0.30, top_fillet=0.22,
    # posts
    post_w=4.0, post_d=3.8, post_r=0.17,
    foot_h=5.6, foot_taper=0.32, foot_curve_h=0.86, # taper = share of the width lost at the floor
    groove_h=0.34, groove_d=0.16,
    # shelves
    n_shelves=5, shelf_first=9.7, shelf_pitch=35.93, # top faces
    board_t=1.6, lip_h=3.45, lip_t=1.8, lip_recess=0.55, board_inset=2.15,
    # side frames
    rail_t=1.5, rail_recess=0.5, rail_h=4.5, rail_above=1.05, rail_shelves=(0, 2, 3),
    top_rail_h=3.2, top_rail_t=3.0, top_rail_recess=0.35,
    brace_w=1.95,
    # carcass cleats under the top
    cleat_h=2.3, cleat_t=1.9, cleat_screw_inset=2.1,
    # back
    back_t=0.6, back_recess=0.12, back_visible_post=2.7, back_bottom=8.1, back_seam=0.06, seam_drop=0.25,
    screw_d=0.62, screw_h=0.10, screw_edge=0.65, screw_rows=(5.1, 17.8, 30.9),
    screw_top_x=30.5, screw_bottom_x=32.1, brass_d=0.75,
    edge_r=0.14,
    # finish (sRGB 0-255)
    col_wood=(145, 108, 79), col_shelf=(90, 66, 50), col_back=(141, 108, 83),
)
OUT = HERE                                         # out=<folder> writes elsewhere
for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []):
    k, v = a.split('=', 1)
    if k == 'out': OUT = os.path.abspath(v)
    else: P[k] = type(P[k])(eval(v))
class NS: pass
p = NS(); p.__dict__.update(P)

# ---------- derived dimensions ----------
fw = p.width - 2 * p.top_overhang                  # frame width / depth
yF = -p.depth / 2 + p.top_overhang; yB = p.depth / 2
xO = fw / 2; xI = xO - p.post_w                    # post outer / inner faces
yFi, yBi = yF + p.post_d, yB - p.post_d            # post inner faces
zT = p.height - p.top_t                            # underside of top
shelf = [p.shelf_first + i * p.shelf_pitch for i in range(p.n_shelves)]
lip_z0 = [z - p.lip_h for z in shelf]
xRo = xO - p.rail_recess; xRi = xRo - p.rail_t     # side rail outer / inner faces
yP0 = yB - p.back_recess - p.back_t                # front face of the back panel
back_hw = xO - p.back_visible_post

# ---------- scene, materials ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'; scene.unit_settings.length_unit = 'CENTIMETERS'
root = bpy.data.objects.new('Bookcase', None); scene.collection.objects.link(root)

def image(name, arr, data=False):
    h, w = arr.shape[:2]
    if arr.ndim == 2:                               # glTF: G = roughness, B = metallic
        arr = np.dstack([np.ones_like(arr), arr, np.zeros_like(arr)])
    im = bpy.data.images.new(name, w, h, alpha=False)
    if data: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.dstack([arr, np.ones((h, w))]).astype(np.float32).ravel())
    im.pack(); im.update()
    return im

def material(name, maps=None, colour=None, rough=.4, metal=0.0, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if maps:
        def tex(im):
            n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; return n
        c, r, n = maps
        nt.links.new(tex(image(name + '_color', c)).outputs[0], b.inputs['Base Color'])
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(tex(image(name + '_rough', r, True)).outputs[0], sep.inputs[0])
        nt.links.new(sep.outputs['Green'], b.inputs['Roughness'])
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(tex(image(name + '_normal', n, True)).outputs[0], nm.inputs['Color'])
        nt.links.new(nm.outputs[0], b.inputs['Normal'])
    else:
        lin = [((v / 255 + .055) / 1.055) ** 2.4 for v in colour]
        b.inputs['Base Color'].default_value = (*lin, 1)
    return m

TILE = (1.2, 0.3)                                  # metres covered by the solid wood maps
seams = [p.back_bottom] + [z - p.seam_drop for z in shelf[1:]] + [zT]
bh = (seams[-1] - seams[0]) / 100; bw = 2 * back_hw / 100
rel = [(s - seams[0]) / 100 for s in seams]
M_wood = material('Wood_Stained', T.solid_wood(p.col_wood, size=TILE, seed=1))
M_shelf = material('Wood_Shelf_Dark', T.solid_wood(p.col_shelf, size=TILE, seed=5, contrast=.7))
M_bf = material('Plywood_Back_Inside', T.plywood(p.col_back, (bw, bh), rel, seed=7))
M_br = material('Plywood_Back_Rear', T.plywood(p.col_back, (bw, bh), rel, seed=11, with_knots=True))
M_black = material('Screw_Black', colour=(38, 36, 36), rough=.42, metal=.8)
M_brass = material('Screw_Brass', colour=(205, 160, 84), rough=.28, metal=1.0)

# ---------- modelling operations ----------
def new_object(name, bm, mats, bevel=0.0, segs=2, sharp=35, cut=None, parent=root, weighted=False):
    """bmesh (cm) -> object (m): optional boolean cutter, bevel, clean shading. Modifiers applied."""
    bmesh.ops.scale(bm, vec=(.01,) * 3, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    if cut:
        m = ob.modifiers.new('Cut', 'BOOLEAN'); m.object = cut; m.solver = 'EXACT'; m.operation = 'DIFFERENCE'
    if bevel:
        m = ob.modifiers.new('Edge', 'BEVEL'); m.width = bevel / 100; m.segments = segs
        m.limit_method = 'ANGLE'; m.angle_limit = math.radians(40); m.use_clamp_overlap = True
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me2.name = name
    ob.modifiers.clear(); ob.data = me2; bpy.data.meshes.remove(me)
    me2.shade_smooth(); me2.set_sharp_from_angle(angle=math.radians(sharp))
    if bevel or weighted:
        m = ob.modifiers.new('WN', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 90
        dg = bpy.context.evaluated_depsgraph_get()
        me3 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me3.name = name
        ob.modifiers.clear(); ob.data = me3; bpy.data.meshes.remove(me2)
    ob.parent = parent
    return ob

_seed = [0]
def grain_uv(ob, axis, up=(0, 0, 1)):
    """Box-projected UVs in real scale, U along the grain axis; random offset per part."""
    _seed[0] += 1; r = np.random.default_rng(_seed[0]); ou, ov = r.random(2)
    g = Vector(axis).normalized(); e1 = Vector(up)
    if abs(g.dot(e1)) > .9: e1 = Vector((1, 0, 0))
    e1 = (e1 - g * g.dot(e1)).normalized(); e2 = g.cross(e1)
    me = ob.data; uv = (me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]).data
    for f in me.polygons:
        n = f.normal; d = [abs(n.dot(a)) for a in (g, e1, e2)]; k = d.index(max(d))
        for li in f.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            a, b, h = c.dot(g), c.dot(e1), c.dot(e2)
            u, v = ((b, h) if k == 0 else (a, h + .07) if k == 1 else (a, b))
            if k == 0: u, v = v, u
            uv[li].uv = (u / TILE[0] + ou, v / TILE[1] + ov)
    return ob

def loft(sections):
    """Close a stack of equal-length rings (lists of xyz) into a solid."""
    bm = bmesh.new(); R = [[bm.verts.new(q) for q in s] for s in sections]
    n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    return bm

def extrude(poly, place, a, b):
    """Extrude polygon [(u,v)] between a and b; place(u,v,w) -> xyz."""
    return loft([[place(u, v, w) for u, v in poly] for w in (a, b)])

def box(x0, x1, y0, y1, z0, z1):
    return extrude([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], lambda u, v, w: (u, v, w), z0, z1)

def round_rect(x0, x1, y0, y1, r, z, seg=3):
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(seg + 1):
            t = math.radians(a0 + 90 * i / seg); out.append((cx + r * math.cos(t), cy + r * math.sin(t), z))
    return out

# ---------- posts with grooved, tapered feet ----------
def foot_offset(z):
    """Share of the width removed from the inner faces at height z: convex curve running into a straight cut."""
    h = p.foot_h * p.foot_curve_h
    t = max(0.0, 1 - z / h)
    knee = .62
    f = lambda s: s * s / (2 * knee) if s < knee else s - knee / 2
    return p.foot_taper * f(t) / f(1.0)

def make_post(name, sx, front):
    g, gd = p.groove_h, p.groove_d; zg = p.foot_h
    levels = [(0, .10), (.10, 0)] + [(p.foot_h * k / 10, 0) for k in range(1, 9)]
    levels += [(zg - g * .70, 0), (zg - g * .52, gd * .30), (zg - g * .40, gd * .85), (zg - g * .1, gd),
               (zg + g * .15, gd * .85), (zg + g * .38, gd * .35), (zg + g * .55, 0), (zT, 0)]
    secs = []
    for z, ins in levels:
        k = foot_offset(z)
        xa, xb = xI + k * p.post_w + ins, xO - ins
        ya, yb = yF + ins, yFi - k * p.post_d - ins
        ring = round_rect(xa, xb, ya, yb, p.post_r, z)
        if not front: ring = [(x, yF + yB - y, zz) for x, y, zz in ring]
        secs.append([(sx * x, y, zz) for x, y, zz in ring])
    cut = None
    if not front:                                  # rebate for the back panel
        c = back_hw + .03
        cut = new_object('cut', box(*sorted((sx * c, sx * (xI - 1))), yP0, yB + 1, p.back_bottom, zT + 1), [])
    ob = new_object(name, loft(secs), [M_wood], cut=cut, sharp=32, weighted=True)
    if cut: bpy.data.objects.remove(cut)
    return grain_uv(ob, (0, 0, 1))

for sx, s in ((-1, 'L'), (1, 'R')):
    make_post(f'Post_Front_{s}', sx, True); make_post(f'Post_Rear_{s}', sx, False)

# ---------- moulded top ----------
def top_profile():
    """(inset from the outer edge, height) from underside to top face."""
    H, r = p.height, p.top_nose_r; ov = p.top_overhang - p.top_foot
    pts = [(ov, zT), (ov, zT + p.top_fillet)]
    z1 = H - p.top_nose; x1 = r * .45              # cove between fillet and bull nose
    for i in range(1, 8):
        t = math.radians(90 * i / 8)
        pts.append((ov - (ov - x1) * (1 - math.cos(t)) * 1.0, zT + p.top_fillet + (z1 - zT - p.top_fillet) * math.sin(t)))
    pts.append((x1, z1))
    for a in (-35, -18): pts.append((r * (1 - math.cos(math.radians(a))), H - p.top_nose / 2 - .02 + r * math.sin(math.radians(a))))
    for a in (0, 22, 45, 68, 90): pts.append((r * (1 - math.cos(math.radians(a))), H - r + r * math.sin(math.radians(a))))
    return pts
secs = []
for d, z in top_profile():
    x, y = p.width / 2 - d, -p.depth / 2 + d
    secs.append([(-x, y, z), (x, y, z), (x, yB, z), (-x, yB, z)])
top = grain_uv(new_object('Top_Moulded', loft(secs), [M_wood, M_shelf], sharp=38, weighted=True), (1, 0, 0))
for f in top.data.polygons: f.material_index = int(f.normal.z < -.99)   # dark stained underside

# ---------- shelves: notched board + front lip ----------
yL0 = yF + p.lip_recess; yL1 = yL0 + p.lip_t
for i, z in enumerate(shelf):
    e = xRi if i in p.rail_shelves else xO - p.board_inset
    g = .02
    c = [(-xI + g, yL1 + .02), (xI - g, yL1 + .02), (xI - g, yFi + g), (e - g, yFi + g), (e - g, yBi - g), (xI - g, yBi - g),
         (xI - g, yP0 - g), (-xI + g, yP0 - g), (-xI + g, yBi - g), (-e + g, yBi - g), (-e + g, yFi + g), (-xI + g, yFi + g)]
    grain_uv(new_object(f'Shelf_{i+1}_Board', extrude(c, lambda u, v, w: (u, v, w), z - p.board_t, z), [M_shelf], bevel=.05, segs=1), (1, 0, 0))
    grain_uv(new_object(f'Shelf_{i+1}_Lip', box(-xI + g, xI - g, yL0, yL1, z - p.lip_h, z), [M_wood], bevel=p.edge_r), (1, 0, 0))

# ---------- side frames ----------
def rail_z(i): return shelf[i] + p.rail_above - p.rail_h, shelf[i] + p.rail_above
zTr = zT - p.top_rail_h
bays = [(rail_z(0)[1], rail_z(2)[0]), (rail_z(3)[1], zTr)]
rails = [(f'Rail_{i+1}', *rail_z(i)) for i in p.rail_shelves] + [('Rail_Top', zTr, zT)]
if p.rail_shelves != (0, 2, 3):                    # generic: brace every second gap between rails
    zz = sorted(r[1:] for r in rails); bays = [(zz[k][1], zz[k + 1][0]) for k in range(0, len(zz) - 1, 2)]

def clip(poly, q, n):
    """Keep the part of a polygon where (pt-q).n >= 0."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = (Vector(a) - q).dot(n), (Vector(b) - q).dot(n)
        if da >= 0: out.append(a)
        if da * db < 0: t = da / (da - db); out.append(tuple(Vector(a).lerp(Vector(b), t)))
    return out

for sx, s in ((-1, 'L'), (1, 'R')):
    side = lambda u, v, w, sx=sx: (sx * w, u, v)
    for n, z0, z1 in rails:
        ob = new_object(f'Side_{s}_{n}', extrude([(yFi + .01, z0), (yBi - .01, z0), (yBi - .01, z1), (yFi + .01, z1)], side, xRi, xRo), [M_wood], bevel=.08)
        grain_uv(ob, (0, 1, 0))
    for bi, (z0, z1) in enumerate(bays):
        D, H = yBi - yFi, z1 - z0
        hw = p.brace_w                              # horizontal cut width so that the bar is brace_w wide
        for _ in range(20): hw = p.brace_w * math.hypot(D - hw, H) / H
        # through bar: rear top corner -> front bottom corner
        A = [(yFi, z0), (yFi + hw, z0), (yBi, z1), (yBi - hw, z1)]
        B = [(yBi - hw, z0), (yBi, z0), (yFi + hw, z1), (yFi, z1)]
        dA = (Vector(A[3]) - Vector(A[0])).normalized(); nA = Vector((dA.y, -dA.x)); dB = Vector((-dA.x, dA.y))
        parts = [('A', A, dA), ('B1', clip(B, Vector(A[1]), nA), dB), ('B2', clip(B, Vector(A[0]), -nA), dB)]
        for n, poly, d in parts:
            ob = new_object(f'Side_{s}_Brace_{bi+1}{n}', extrude(poly, side, xRi, xRo), [M_wood], bevel=.07)
            grain_uv(ob, (0, d.x, d.y), up=(1, 0, 0))

# ---------- rails and cleats under the top ----------
g = .02; yTR = yF + p.top_rail_recess
grain_uv(new_object('Top_Rail_Front', box(-xI + g, xI - g, yTR, yTR + p.top_rail_t, zTr, zT), [M_wood], bevel=.1), (1, 0, 0))
grain_uv(new_object('Top_Rail_Rear', box(-xI + g, xI - g, yP0 - p.cleat_t, yP0 - .01, zT - p.cleat_h, zT), [M_wood], bevel=.1), (1, 0, 0))
xC = xRi - p.cleat_t
for sx, s in ((-1, 'L'), (1, 'R')):
    grain_uv(new_object(f'Top_Cleat_{s}', box(*sorted((sx * xC, sx * (xRi - .01))), yFi + g, yBi - g, zT - p.cleat_h, zT), [M_wood], bevel=.08), (0, 1, 0))

# ---------- back panel, one veneered sheet per bay ----------
z00 = seams[0]
for i, (a, b) in enumerate(zip(seams, seams[1:])):
    a2 = a + (p.back_seam / 2 if i else 0); b2 = b - (p.back_seam / 2 if i < len(seams) - 2 else 0)
    ob = new_object(f'Back_Panel_{i+1}', box(-back_hw, back_hw, yP0, yP0 + p.back_t, a2, b2), [M_bf, M_br])
    me = ob.data; uv = me.uv_layers.new(name='UVMap').data
    for f in me.polygons:
        rear = f.normal.y > .5; f.material_index = int(rear)
        for li in f.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co * 100
            u = (c.x + back_hw) / (2 * back_hw)
            uv[li].uv = ((1 - u) if rear else u, (c.z - z00) / (seams[-1] - z00))

# ---------- cross-recess screws ----------
def screw_mesh(name, d, h, mat, seg=20):
    r = d / 2
    prof = [(r * .97, -.05), (r, h * .25), (r * .93, h * .65), (r * .72, h)]
    bm = loft([[(q * math.cos(2 * math.pi * i / seg), q * math.sin(2 * math.pi * i / seg), z) for i in range(seg)] for q, z in prof])
    a, b = r * .50, r * .13                         # Phillips cross
    cross = [(a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b), (-b, -a), (b, -a), (b, -b), (a, -b)]
    cut = new_object('cut', extrude(cross, lambda u, v, w: (u, v, w), -.03, 1), [])
    ob = new_object(name, bm, [mat], cut=cut, sharp=40); me = ob.data
    bpy.data.objects.remove(cut); bpy.data.objects.remove(ob)
    return me
def put(me, name, loc, normal):
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); ob.parent = root
    ob.matrix_basis = Matrix.Translation(Vector(loc) / 100) @ Vector((0, 0, 1)).rotation_difference(Vector(normal)).to_matrix().to_4x4()
blk = screw_mesh('Screw_Black', p.screw_d, p.screw_h, M_black); brs = screw_mesh('Screw_Brass', p.brass_d, .12, M_brass)
yS = yP0 + p.back_t; k = 0; pts = []
xs = back_hw - p.screw_edge
for a, b in zip(seams, seams[1:]):
    pts += [(sx * xs, b - o) for o in p.screw_rows if b - o > a for sx in (-1, 1)] + [(0, b - p.screw_edge)]
pts += [(sx * p.screw_top_x, zT - p.screw_edge) for sx in (-1, 1)]
pts += [(x, seams[0] + p.screw_edge) for x in (-p.screw_bottom_x, 0, p.screw_bottom_x)]
for k, (x, z) in enumerate(pts): put(blk, f'Screw_Back_{k+1:02d}', (x, yS, z), (0, 1, 0))
for sx, s in ((-1, 'L'), (1, 'R')):
    for j, y in enumerate((yFi + p.cleat_screw_inset, yBi - p.cleat_screw_inset)):
        put(brs, f'Screw_Cleat_{s}{j+1}', (sx * xC, y, zT - p.cleat_h / 2), (-sx, 0, 0))

# ---------- save ----------
bpy.ops.outliner.orphans_purge(do_recursive=True)
for ob in scene.objects:
    if ob.type == 'MESH' and ob.data.users == 1: ob.data.name = ob.name
bpy.context.view_layer.update()
co = np.array([ob.matrix_world @ v.co for ob in scene.objects if ob.type == 'MESH' for v in ob.data.vertices])
print('SIZE cm  x,y,z:', (co.max(0) - co.min(0)) * 100, 'min', co.min(0) * 100, 'max', co.max(0) * 100)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'bookcase.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', export_yup=True,
                          export_apply=True, export_image_format='JPEG', export_image_quality=90, export_tangents=False)
