"""Parametric open bookcase with X-braced sides.

Run:   blender -b --python build_bookcase.py [-- --set shelf_count=5 --set width=0.9 ...]
Out :  result.glb (metres, Y up, front = +Z) and build/bookcase.blend (live bevel modifiers)

Blender axes used here: X = width, -Y = front, Z = up.  All lengths in metres.
"""
import bpy, bmesh, json, math, os, random, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ parameters
P = dict(
    width=0.805, height=1.905, depth=0.335,      # overall, including crown
    # crown moulding (front + both sides; flush at the back)
    crown_h=0.019, crown_overhang=0.022, crown_round=0.0070, crown_fillet=0.0035,
    crown_step=0.0045,
    # posts / feet
    post=0.038, post_bevel=0.0022,
    foot_groove_z=0.0535, foot_groove_h=0.0032, foot_groove_d=0.0016,
    foot_taper=0.0125, foot_taper_start=0.041,
    # shelves
    shelf_count=5, bottom_shelf_top=0.0960, top_shelf_top=1.5340,
    board_t=0.018,
    front_rail_h=0.034, bottom_rail_h=0.031, front_rail_t=0.020, front_recess=0.0035,
    top_rail_h=0.026, rear_rail_h=0.024, rear_rail_t=0.015,
    # side frames
    side_recess=0.007, side_t=0.020,
    side_top_rail_h=0.029, side_rail_h=0.043, side_rail_lip=0.0095,
    framed_shelves=(0, 2, 3),                    # shelves that carry a side rail
    braces=((0, 2), (3, 'top')),                 # X between these side rails
    brace_w=0.020,
    # screw cleats under the top
    cleat_h=0.020, cleat_t=0.014, cleat_screws=(0.10, 0.80), cleat_screw_r=0.0036,
    # back
    back_t=0.005, back_rebate=0.011, back_inset=0.0006, back_joint_drop=0.003,
    back_gap=0.0006, back_screw_r=0.0028, back_side_screws=(0.14, 0.49, 0.86),
    back_screw_edge=0.006, back_top_screws=(0.07, 0.5, 0.93), back_mid_screws=(0.5,),
    back_bottom_screws=(0.045, 0.5, 0.95),
    small_bevel=0.0012, segments=2,
    # finish (sRGB 0-255)
    col_solid=(136, 100, 74), col_ply=(135, 105, 83), col_board=(88, 63, 47),
    tex_scale=1.0, seed=7,
)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for i, a in enumerate(argv):
    if a == '--set':
        k, v = argv[i + 1].split('=', 1)
        assert k in P, k
        P[k] = json.loads(v)
p = type('Params', (), P)

# ------------------------------------------------------------------ derived
rng = random.Random(p.seed)
HW = p.width / 2 - p.crown_overhang              # half width of carcase
YB = p.depth / 2                                 # back plane
YF = -p.depth / 2 + p.crown_overhang             # post front plane
ZT = p.height - p.crown_h                        # underside of crown
XI = HW - p.post                                 # inner faces of the posts
XR = HW - p.side_recess                          # outer face of side rails
XRI = XR - p.side_t                              # inner face of side rails
YRB = YF + p.front_recess + p.front_rail_t       # back of the front rails
Y1, Y2 = YF + p.post, YB - p.post                # clear depth between posts
YP = YB - p.back_inset - p.back_t                # inner face of back panel
SHELF = [p.bottom_shelf_top + i * (p.top_shelf_top - p.bottom_shelf_top) / (p.shelf_count - 1)
         for i in range(p.shelf_count)]
BOTTOM = SHELF[0] - p.bottom_rail_h              # underside of bottom rails

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
root = bpy.data.objects.new('Bookcase', None)
scene.collection.objects.link(root)
for k, v in P.items():                           # keep the parameters in the .blend
    root[k] = json.dumps(v)

# ------------------------------------------------------------------ procedural textures
def fnoise(shape, sx, sy, seed, power=0.0):
    """Tileable gaussian noise; sx, sy = feature size in pixels (u, v)."""
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal(shape))
    fy = np.fft.fftfreq(shape[0])[:, None]; fx = np.fft.rfftfreq(shape[1])[None]
    q = (fx * sx) ** 2 + (fy * sy) ** 2
    flt = np.exp(-q * 6) if not power else (1 + q * 30) ** (-power)
    n = np.fft.irfft2(f * flt, s=shape)
    n -= n.mean()
    return n / n.std()

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def image(name, arr, data=False):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False, is_data=data)
    if not data:
        im.colorspace_settings.name = 'sRGB'
    px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(arr, 0, 1)
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
    return im

def normal_from(hgt, strength):
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * strength
    dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * strength
    n = np.dstack([-dx, -dy, np.ones_like(hgt)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5

def mr(rough):                                   # glTF packing: G = roughness, B = metallic
    return np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)])

def tint(col, val, warm):
    """base colour * value, shifted towards orange (warm>0) or grey-violet (warm<0)"""
    c = np.array(col, float) / 255
    out = c * (1 + val)[..., None]
    return out + warm[..., None] * np.array([.020, .004, -.016]) * (c.mean() / .42)

def pores(shape, seed, length, dens, ply=False):
    """short dark dashes along the grain"""
    n = fnoise(shape, length, 2.1, seed)
    gate = smooth(-.3, 1.3, fnoise(shape, length * 4, 70, seed + 1))
    return smooth(dens, dens + 1.1, n) * gate

SOLID_SIZE = (1.10 * p.tex_scale, 0.275 * p.tex_scale)      # metres covered (along, across grain)
def tex_solid(name, col, seed, shape=(1024, 3072), contrast=1.0, rough0=.47):
    band = fnoise(shape, 1000, 75, seed)
    band2 = fnoise(shape, 420, 20, seed + 1)
    fib = fnoise(shape, 130, 3.6, seed + 2)
    mott = fnoise(shape, 190, 130, seed + 3)
    grit = fnoise(shape, 3, 2.2, seed + 4)
    pr = pores(shape, seed + 5, 50, 1.15)
    val = contrast * (.018 * band + .017 * band2 + .022 * fib + .036 * mott + .020 * grit) - .24 * pr
    warm = .22 * band + .15 * mott + .25 * band2 - .5 * pr
    rough = rough0 + .025 * mott + .02 * fib + .10 * pr
    hgt = .5 * fib + .35 * grit - 3.0 * pr
    return (image(name + '_color', tint(col, val, warm)),
            image(name + '_mr', mr(np.clip(rough, .05, 1)), True),
            image(name + '_normal', normal_from(hgt, .045), True))

def tex_ply(name, col, seed, w_m, spans, size=1400):
    """One sheet of rotary-cut plywood per back panel, stacked into a single map."""
    H = spans[-1][1] - spans[0][0]
    ppm = size / w_m
    W, HP = size, int(round(H * ppm))
    C = np.zeros((HP, W, 3)); R = np.zeros((HP, W)); N = np.zeros((HP, W))
    for i, (z0, z1) in enumerate(spans):
        a, b = int(round((z0 - spans[0][0]) * ppm)), int(round((z1 - spans[0][0]) * ppm))
        sh = (b - a, W); s = seed + 50 * i
        r = np.random.default_rng(s)
        y, x = np.mgrid[0:sh[0], 0:W] / ppm
        # growth-surface height; its level sets are the visible figure
        big = (sh[0] * 2, W * 2)
        h = 1.15 * fnoise(big, 1000, 480, s)[:sh[0], :W] + .22 * fnoise(big, 500, 130, s + 1)[:sh[0], :W]
        h += (y / (z1 - z0)) * r.uniform(.6, 1.6)
        jag = .035 * fnoise(sh, 60, 5, s + 2) + .030 * fnoise(sh, 26, 16, s + 3)
        dark = np.zeros(sh); near = np.zeros(sh)
        nk = [3, 2, 0, 0, 1][i % 5]              # knots
        cx, cy = r.uniform(.12, w_m - .12), r.uniform(.12, (z1 - z0) - .10)
        for _ in range(nk):
            kx, ky = cx + r.normal(0, .07), cy + r.normal(0, .06)
            kr = r.uniform(.014, .024)
            d = np.hypot((x - kx) / 1.35, y - ky) / kr
            ang = np.arctan2(y - ky, x - kx)
            w = np.exp(-d / 2.2)
            h += 2.4 * w * (1 + .20 * np.sin(3 * ang + 1.4 * d) + .06 * np.sin(11 * ang - d)); near = np.maximum(near, w)
            swirl = .55 + .25 * np.sin(2 * ang + kx * 40) + .20 * np.sin(5 * ang + ky * 40)
            dark += .14 * swirl * np.exp(-(d / 2.2) ** 2) + .16 * np.exp(-(d / .30) ** 2)
        t = (h + jag) * 2.0
        saw = t - np.floor(t)
        fade = np.maximum(smooth(-.9, .9, fnoise(big, 420, 160, s + 4)[:sh[0], :W]), .8 * smooth(.1, .5, near))
        ring = smooth(.72, .97, saw) * (1 - smooth(.975, 1.0, saw)) * (.25 + .75 * fade)
        late = smooth(.0, .02, saw) * (1 - smooth(.02, .22, saw)) * (.2 + .8 * fade)
        mott = fnoise(sh, 330, 190, s + 5); mott2 = fnoise(sh, 90, 60, s + 6)
        fib = fnoise(sh, 130, 3, s + 7); grit = fnoise(sh, 3, 3, s + 8)
        pr = pores(sh, s + 9, 34, 1.45)
        val = (.026 * mott + .016 * mott2 + .014 * fib + .013 * grit
               + .085 * ring - .050 * late - .11 * pr - dark)
        warm = 1.1 * ring - .4 * late + .12 * mott - .4 * pr - .5 * dark
        C[a:b] = tint(col, val, warm)
        R[a:b] = .46 + .03 * mott + .015 * fib - .03 * ring + .08 * pr
        N[a:b] = .4 * fib + .3 * grit - 2 * pr
    return (image(name + '_color', C), image(name + '_mr', mr(np.clip(R, .05, 1)), True),
            image(name + '_normal', normal_from(N, .035), True))

def material(name, maps=None, color=None, rough=.4, metal=0.0, nstr=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
    if color:
        bsdf.inputs['Base Color'].default_value = (*[(c / 255) ** 2.2 for c in color], 1)
        bsdf.inputs['Roughness'].default_value = rough
        bsdf.inputs['Metallic'].default_value = metal
        return m
    nodes = []
    for im in maps:
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nodes.append(n)
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value = nstr
    L = nt.links.new
    L(nodes[0].outputs[0], bsdf.inputs['Base Color'])
    L(nodes[1].outputs[0], sep.inputs[0])
    L(sep.outputs['Green'], bsdf.inputs['Roughness']); L(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    L(nodes[2].outputs[0], nm.inputs['Color']); L(nm.outputs[0], bsdf.inputs['Normal'])
    return m

# back panels: lower edge, shelf joints..., top
BACK_Z = [SHELF[0] - p.board_t + .001] + [z - p.back_joint_drop for z in SHELF[1:]] + [ZT]
BACK_SPANS = list(zip(BACK_Z[:-1], BACK_Z[1:]))
BACK_HW = HW - p.post + p.back_rebate

M_SOLID = material('Stained_pine', tex_solid('pine', p.col_solid, p.seed + 100))
M_BOARD = material('Dark_stained_board', tex_solid('board', p.col_board, p.seed + 200, contrast=.75, rough0=.36))
M_PLY = material('Stained_plywood', tex_ply('ply', p.col_ply, p.seed + 300, 2 * BACK_HW, BACK_SPANS))
M_BLACK = material('Black_screw', color=(34, 31, 30), rough=.45, metal=.6)
M_BRASS = material('Brass_screw', color=(206, 160, 84), rough=.28, metal=1.0)

# ------------------------------------------------------------------ modelling operations
def finish(name, bm, mat, grain, bevel=None, uv='wood', smooth_angle=None, end_mat=None):
    """mesh -> object with grain-aligned, real-scale UVs and a live bevel modifier"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    grain = Vector(grain).normalized()
    lay = bm.loops.layers.uv.new('UVMap')
    off = (rng.random(), rng.random())
    for f in bm.faces:
        n = f.normal
        if end_mat and abs(n.dot(grain)) > .8:
            f.material_index = 1
        for lp in f.loops:
            c = lp.vert.co
            if uv == 'sheet':
                lp[lay].uv = ((c.x + BACK_HW) / (2 * BACK_HW), (c.z - BACK_Z[0]) / (BACK_Z[-1] - BACK_Z[0]))
                continue
            if abs(n.dot(grain)) > .8:           # ends: figure runs front to back
                a = Vector((0, 1, 0)) if abs(grain.y) < .7 else Vector((1, 0, 0)); b = n.cross(a)
                u, v = c.dot(a), c.dot(b)
            else:
                g = (grain - n * n.dot(grain)).normalized()
                u, v = c.dot(g), c.dot(n.cross(g))
                # different faces of one part must not repeat the same streaks
                k = max(range(3), key=lambda i: abs(n[i])); v += .06 * (k * 2 + (n[k] > 0))
            lp[lay].uv = (u / SOLID_SIZE[0] + off[0], v / SOLID_SIZE[1] + off[1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    ob.parent = root; me.materials.append(mat)
    if end_mat: me.materials.append(end_mat)
    me.shade_smooth()
    if smooth_angle:
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    if bevel:
        b = ob.modifiers.new('Eased edges', 'BEVEL')
        b.width = bevel; b.segments = p.segments; b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(35); b.harden_normals = True
        b.use_clamp_overlap = True
    return ob

def prism(poly, axis, a, b):
    """extrude a closed 2D polygon along axis ('X': (y,z), 'Y': (x,z), 'Z': (x,y)) from a to b"""
    mk = {'X': lambda q, t: (t, q[0], q[1]), 'Y': lambda q, t: (q[0], t, q[1]),
          'Z': lambda q, t: (q[0], q[1], t)}[axis]
    bm = bmesh.new()
    lo = [bm.verts.new(mk(q, a)) for q in poly]; hi = [bm.verts.new(mk(q, b)) for q in poly]
    bm.faces.new(lo); bm.faces.new(hi)
    for i in range(len(poly)):
        j = (i + 1) % len(poly); bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    return bm

def box(name, x0, x1, y0, y1, z0, z1, mat, grain, bevel, **k):
    return finish(name, prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'Z', z0, z1), mat, grain, bevel, **k)

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

# ------------------------------------------------------------------ posts with turned-in feet
def post(name, sx, front):
    """square post: loft of square sections; groove ring; both inner faces of the foot taper"""
    s = p.post; xo = sx * HW; yo = YF if front else YB
    ix, iy = -sx, (1 if front else -1)           # directions towards the inside
    g0, g1, d = p.foot_groove_z - p.foot_groove_h / 2, p.foot_groove_z + p.foot_groove_h / 2, p.foot_groove_d
    rings = []                                   # z, inset of outer faces, inset of inner faces
    n = 8
    for i in range(n + 1):
        t = i / n; z = p.foot_taper_start * t
        rings.append((z, 0, p.foot_taper * (1 - t) ** 1.6))
    rings += [(g0, 0, 0), (p.foot_groove_z, d, d), (g1, 0, 0), (ZT, 0, 0)]
    bm = bmesh.new(); prev = None; loops = []
    for z, o, i in rings:
        a, b = o, s - i
        q = [(a, a), (b, a), (b, b), (a, b)]
        loops.append([bm.verts.new((xo + ix * u, yo + iy * v, z)) for u, v in q])
    for A, B in zip(loops, loops[1:]):
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bm.faces.new(loops[0]); bm.faces.new(loops[-1])
    if not front:                                # rebate for the back panel
        zb = BACK_Z[0]
        cut = prism([(XI * sx, YP), ((XI + p.back_rebate) * sx, YP),
                     ((XI + p.back_rebate) * sx, YB + .01), ((XI - .01) * sx, YB + .01), ((XI - .01) * sx, YP)],
                    'Z', zb, ZT + .01)
        bmesh.ops.recalc_face_normals(cut, faces=cut.faces)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ma, mb = bpy.data.meshes.new('a'), bpy.data.meshes.new('b')
        bm.to_mesh(ma); cut.to_mesh(mb); bm.free(); cut.free()
        oa, ob = bpy.data.objects.new('a', ma), bpy.data.objects.new('b', mb)
        for o in (oa, ob): scene.collection.objects.link(o)
        m = oa.modifiers.new('rebate', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = ob; m.solver = 'EXACT'
        dg = bpy.context.evaluated_depsgraph_get()
        bm = bmesh.new(); bm.from_mesh(oa.evaluated_get(dg).to_mesh())
        for o in (oa, ob): bpy.data.objects.remove(o)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return finish(name, bm, M_SOLID, Z, p.post_bevel)

for sx, sn in ((-1, 'L'), (1, 'R')):
    post(f'Post_front_{sn}', sx, True)
    post(f'Post_rear_{sn}', sx, False)

# ------------------------------------------------------------------ crown: profile swept round three sides
def crown():
    o, h, r, c, st = p.crown_overhang, p.crown_h, p.crown_round, p.crown_fillet, p.crown_step
    prof = [(0, 0)]                              # (overhang, distance below top)
    prof += [(o - r * .5 + r * .5 * math.sin(a), r * .5 - r * .5 * math.cos(a))
             for a in np.linspace(0, math.pi, 11)]
    x0, z0 = o - r * .5, r                       # cove from the nosing down to the bead
    x1, z1 = st + .0015, h - c
    prof += [(x0 + (x1 - x0) * math.sin(t), z0 + (z1 - z0) * (1 - math.cos(t)))
             for t in np.linspace(0, math.pi / 2, 10)[1:]]
    prof += [(st + .0015, h - c), (st + .0015, h - .0008), (st + .0007, h), (0, h)]
    q = [prof[0]]
    for a in prof[1:]:
        if math.dist(a, q[-1]) > 1e-6: q.append(a)
    prof = q
    bm = bmesh.new(); rings = []
    for off, dz in prof:
        z = p.height - dz; a, f = HW + off, YF - off
        rings.append([bm.verts.new(v) for v in ((-a, YB, z), (-a, f, z), (a, f, z), (a, YB, z))])
    lay = bm.loops.layers.uv.new('UVMap')
    cum = 0
    def face(vs, uvs):
        f = bm.faces.new(vs)
        for lp, w in zip(f.loops, uvs): lp[lay].uv = (w[0] / SOLID_SIZE[0], w[1] / SOLID_SIZE[1])
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        L = math.dist(prof[i], prof[i + 1])
        for k in range(3):
            al = (lambda v: v.co.x) if k == 1 else (lambda v: v.co.y)
            v0 = .07 * k + .03
            face((A[k], A[k + 1], B[k + 1], B[k]),
                 [(al(A[k]) + k * .37, v0 + cum), (al(A[k + 1]) + k * .37, v0 + cum),
                  (al(B[k + 1]) + k * .37, v0 + cum + L), (al(B[k]) + k * .37, v0 + cum + L)])
        cum += L
    for R in (rings[0], rings[-1]):
        face(R, [(v.co.x, v.co.y) for v in R])
    bm.faces.ensure_lookup_table(); bm.faces[-1].material_index = 1      # darker underside
    back = [R[0] for R in rings] + [R[3] for R in reversed(rings)]
    face(back, [(v.co.x, v.co.z) for v in back])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('Crown'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('Crown', me); scene.collection.objects.link(ob); ob.parent = root
    me.materials.append(M_SOLID); me.materials.append(M_BOARD); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(30))
crown()

# ------------------------------------------------------------------ top frame
yf = YF + p.front_recess
sb = p.small_bevel
box('Top_rail_front', -XI, XI, yf, yf + p.front_rail_t, ZT - p.top_rail_h, ZT, M_SOLID, X, sb)
box('Top_rail_rear', -XI, XI, YP - p.rear_rail_t, YP, ZT - p.rear_rail_h, ZT, M_SOLID, X, sb)

def screw(name, loc, axis, r, mat, proud=.0012):
    """pan-head screw with a cross recess, axis = outward direction"""
    axis = Vector(axis); a = axis.orthogonal().normalized(); b = axis.cross(a); loc = Vector(loc)
    n = 24; bm = bmesh.new()
    def ring(f):
        out = []
        for i in range(n):
            rr, h = f(i); t = 2 * math.pi * i / n
            out.append(bm.verts.new(loc + (a * math.cos(t) + b * math.sin(t)) * rr + axis * h))
        return out
    cross = lambda i: i % 6 in (0, 1, 5)         # 4 arms
    R = [ring(lambda i: (r, -.0004)), ring(lambda i: (r, proud * .45)), ring(lambda i: (r * .82, proud)),
         ring(lambda i: (r * (.62 if cross(i) else .20), proud * 1.1)),
         ring(lambda i: (r * (.52 if cross(i) else .16), proud * .2))]
    for A, B in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(R[-1])
    return finish(name, bm, mat, axis.orthogonal(), None, smooth_angle=35)

for sx, sn in ((-1, 'L'), (1, 'R')):
    # cleat screwed inside the top side rail; notched past the front post
    xo, xi, xp = XRI, XRI - p.cleat_t, XI
    poly = [(sx * xo, Y2), (sx * xi, Y2), (sx * xi, YRB), (sx * xp, YRB), (sx * xp, Y1), (sx * xo, Y1)]
    finish(f'Top_cleat_{sn}', prism(poly, 'Z', ZT - p.cleat_h, ZT), M_SOLID, Y, sb * .7)
    for i, t in enumerate(p.cleat_screws):
        screw(f'Cleat_screw_{sn}{i}', (sx * xi, Y2 + (YRB - Y2) * t, ZT - p.cleat_h / 2),
              (-sx, 0, 0), p.cleat_screw_r, M_BRASS)

# ------------------------------------------------------------------ shelves: board + front rail
xs = XRI - .0004
for i, z in enumerate(SHELF):
    h = p.bottom_rail_h if i == 0 else p.front_rail_h
    box(f'Shelf{i}_front_rail', -XI, XI, yf, YRB, z - h, z, M_SOLID, X, sb * 1.3)
    poly = [(-XI, YRB), (XI, YRB), (XI, Y1), (xs, Y1), (xs, Y2), (XI, Y2), (XI, YP),
            (-XI, YP), (-XI, Y2), (-xs, Y2), (-xs, Y1), (-XI, Y1)]
    finish(f'Shelf{i}_board', prism(poly, 'Z', z - p.board_t, z), M_BOARD, X, sb * .4, end_mat=M_SOLID)

# ------------------------------------------------------------------ side frames
RAIL = {i: (SHELF[i] + p.side_rail_lip - p.side_rail_h, SHELF[i] + p.side_rail_lip) for i in p.framed_shelves}
if 0 in RAIL: RAIL[0] = (BOTTOM, RAIL[0][1])
RAIL['top'] = (ZT - p.side_top_rail_h, ZT)

def clip(poly, a, b, c):
    """keep the part of a convex polygon where a*y + b*z <= c"""
    out = []
    for q, r in zip(poly, poly[1:] + poly[:1]):
        dq, dr = a * q[0] + b * q[1] - c, a * r[0] + b * r[1] - c
        if dq <= 0: out.append(q)
        if dq * dr < 0:
            t = dq / (dq - dr); out.append((q[0] + t * (r[0] - q[0]), q[1] + t * (r[1] - q[1])))
    return out

def brace(sn, xa, xb, z0, z1):
    """half-lapped X, faces flush: one bar runs through, the other is cut against it"""
    W, H, w = Y2 - Y1, z1 - z0, p.brace_w
    # horizontal width hw such that the bar is w wide: hw = w / cos(angle)
    hw = w
    for _ in range(30): hw = w * math.hypot(W - hw, H) / H
    A = [(Y2, z1), (Y2 - hw, z1), (Y1, z0), (Y1 + hw, z0)]       # through bar: rear-top to front-bottom
    B = [(Y1, z1), (Y1 + hw, z1), (Y2, z0), (Y2 - hw, z0)]
    dA = Vector((0, Y2 - Y1 - hw, H)); dB = Vector((0, Y1 + hw - Y2, H))
    na, nb = H, -(Y2 - Y1 - hw)                  # normal of bar A edges
    c1, c2 = na * A[1][0] + nb * A[1][1], na * A[0][0] + nb * A[0][1]
    parts = [('through', A, dA), ('a', clip(B, na, nb, c1), dB), ('b', clip(B, -na, -nb, -c2), dB)]
    for n, poly, d in parts:
        finish(f'Brace_{sn}_{n}', prism(poly, 'X', xa, xb), M_SOLID, d, sb * .6)

for sx, sn in ((-1, 'L'), (1, 'R')):
    xa, xb = sorted((sx * XRI, sx * XR))
    for k, (z0, z1) in RAIL.items():
        box(f'Side_rail_{sn}_{k}', xa, xb, Y1, Y2, z0, z1, M_SOLID, Y, sb)
    for j, (lo, hi) in enumerate(p.braces):
        brace(f'{sn}{j}', xa, xb, RAIL[lo][1], RAIL[hi][0])

# ------------------------------------------------------------------ back panels and screws
yb = YB - p.back_inset
for i, (z0, z1) in enumerate(BACK_SPANS):
    g = p.back_gap / 2
    box(f'Back_panel_{i}', -BACK_HW + g, BACK_HW - g, YP, yb, z0 + (g if i else 0), z1 - g, M_PLY, X, .0004, uv='sheet')
    ph = z1 - z0; e = p.back_screw_edge; pts = []
    for t in p.back_side_screws:
        pts += [(-BACK_HW + e, z1 - t * ph), (BACK_HW - e, z1 - t * ph)]
    top = p.back_top_screws if i == len(BACK_SPANS) - 1 else p.back_mid_screws
    pts += [(-BACK_HW + 2 * BACK_HW * t, z1 - e) for t in top]
    if i == 0: pts += [(-BACK_HW + 2 * BACK_HW * t, z0 + e) for t in p.back_bottom_screws]
    for j, (x, z) in enumerate(pts):
        screw(f'Back_screw_{i}_{j}', (x, yb, z), (0, 1, 0), p.back_screw_r, M_BLACK, proud=.0005)

# ------------------------------------------------------------------ save + export
os.makedirs(os.path.join(HERE, 'build'), exist_ok=True)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
co = [o.evaluated_get(dg).matrix_world @ v.co for o in scene.objects if o.type == 'MESH'
      for v in o.evaluated_get(dg).data.vertices]
lo = [min(c[i] for c in co) for i in range(3)]; hi = [max(c[i] for c in co) for i in range(3)]
print('SIZE w,d,h =', [round(b - a, 5) for a, b in zip(lo, hi)], 'min', [round(a, 5) for a in lo])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'build', 'bookcase.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'result.glb'), export_format='GLB', export_yup=True,
                          export_apply=True, export_image_format='JPEG', export_image_quality=90,
                          export_tangents=False, export_animations=False, export_cameras=False, export_lights=False)
