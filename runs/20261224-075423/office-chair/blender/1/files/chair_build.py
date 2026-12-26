"""Parametric office chair.  Run:  blender -b -P chair_build.py
All dimensions are centimetres in a design frame: x = sideways, f = forward (front of chair), z = up.
Side-profile curves are lists of (f, z) control points.  Edit PARAMS and re-run.
Output: result.glb (metres, Y up, front +Z) and chair.blend (live bevel / remesh / smooth modifiers)."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT = os.path.dirname(os.path.abspath(__file__))

# ============================================================ PARAMETERS (cm)
SIZE = dict(width=57.6, height=99.8, depth=64.1)          # required overall size, checked at the end

ARM = dict(x_in=23.0, x_out=28.8, x_out_front=28.15, x_tail=24.6, plate_t=1.75, edge_r=0.32,
    # band: matching (outer, inner) profile points, tail -> top bar -> front strut foot
    outer=[(-22.9,65.7),(-19.5,68.9),(-17.2,70.3),(-14.6,70.9),(-3.6,71.1),(8.3,70.9),(13.8,70.4),(17.2,69.6),(19.6,68.2),(20.8,66.4),(21.1,64.6),(20.7,62.6),(19.6,60.7),(16.3,55.2),(12.9,49.7),(10.9,46.9)],
    inner=[(-21.4,64.3),(-18.2,67.3),(-16.0,68.8),(-13.6,69.5),(-3.4,69.7),(8.0,69.4),(13.6,69.1),(16.0,68.6),(17.7,67.7),(18.7,66.3),(18.9,64.6),(18.4,62.8),(17.4,61.0),(14.0,55.5),(10.7,50.3),(8.3,46.9)],
    plate=[(-15.2,69.2),(-16.3,67.6),(-16.9,65.4),(-16.3,58.8),(-15.5,53.4),(-14.8,51.5),(-13.4,50.1),(-11.6,49.5),(0.3,49.7),(9.6,50.6),(12.0,51.5),(10.6,46.9),(6.7,46.1),(-7.7,45.4),(-15.6,45.5),(-17.9,46.4),(-19.3,48.4),(-20.0,51.6),(-21.0,60.3),(-21.5,65.2),(-19.0,68.4)],
    bolts=[(-18.7,63.9),(-17.8,55.6),(-9.9,47.6),(5.7,48.2)], bolt_r=1.15)
PAD = dict(x_in=23.7, x_out=28.4, height=2.05, end_taper=3.2,
    base=[(-17.4,70.4),(-14.6,71.0),(-3.6,71.2),(8.3,71.0),(13.8,70.5),(17.2,69.7),(19.8,68.2),(21.0,66.9)])

HEADREST = dict(ns=120, half_width=[(0,21.9),(.12,22.6),(.35,23.1),(.75,23.2),(1,22.7)], round_n=2.6, round_m=2.0,
    edge  =[(-33,94.2),(-31.57,95.7),(-29.3,96.8),(-26.9,96.5),(-24.5,95.2),(-22.5,92.6),(-21.3,88.8),(-20.8,85),(-21.2,82),(-22.1,79.9),(-23.1,79.7)],
    centre=[(-33.5,95.2),(-32.36,97.9),(-30.26,99.1),(-27.4,99),(-24.2,97.3),(-21.6,94.2),(-19.8,90),(-18.9,85),(-19.2,81),(-20.4,78),(-22.4,77.4)],
    thickness=2.0, seams=[(0,17.0),(.18,17.0),(.42,15.4),(.65,13.8),(1,12.3)], puff=(.55,.40), groove=.42)
LUMBAR = dict(ns=110, half_width=[(0,21.6),(.2,22.3),(.4,22.9),(.75,22.9),(1,22.3)], round_n=2.6, round_m=2.0,
    edge  =[(-26.2,92.5),(-24.2,86.5),(-20.7,79.7),(-18.7,76.7),(-16.7,72.3),(-14.9,67.5),(-13.8,63.6),(-13.6,60.4),(-14.2,56.3),(-15.4,53.1),(-16.8,50.6)],
    centre=[(-26,92.5),(-23.6,86),(-20.1,79.8),(-17.2,76.4),(-14.7,71.6),(-13.2,67),(-12.5,62.8),(-12.4,59.4),(-13,55.4),(-14,52.6),(-16,50.2)],
    back  =[(-26.9,92.3),(-25.5,86.5),(-23.3,79.4),(-22.1,76.5),(-20.3,72.3),(-18.6,67.5),(-17.6,63.6),(-17.2,60.3),(-16.9,56.3),(-17,53.1),(-17.7,50.6)],
    seams=[(0,14.6),(.3,14.4),(.58,12.7),(.8,11.7),(1,11.9)], puff=(.65,.55), groove=.42)
BACK = dict(ns=130, half_width=[(0,22.2),(.13,22.7),(.25,23.1),(.55,23.3),(.8,22.9),(.93,22.4),(1,21.6)], round_n=2.6, round_m=2.0,
    edge  =[(-25.1,94),(-28.7,94.7),(-30.52,94.5),(-31.7,93.4),(-31.7,91),(-31.1,88.2),(-28.9,80),(-26.3,71.9),(-24,59.5),(-23.5,55.3),(-22.9,50.2),(-22.2,47.8),(-20.7,46.4),(-18.4,46),(-16.4,46.8)],
    centre=[(-26.3,94.3),(-29.0,95.1),(-31.7,95.1),(-33.3,94.0),(-33.2,91.2),(-32.4,88.2),(-30.1,80.0),(-27.5,71.9),(-25.2,59.5),(-24.7,54.0),(-24.3,47.4),(-23.7,44.7),(-22.6,43.4),(-20.0,43.2),(-17.6,44.2)],
    back  =[(-25.5,92.8),(-25.2,92.4),(-24.9,91.9),(-24.7,91.3),(-24.4,90.2),(-23.8,87.6),(-22.2,80.0),(-19.8,71.9),(-16.5,59.5),(-16.1,55.3),(-16.1,50.8),(-16.2,49.6),(-16.4,48.7),(-16.7,48.1),(-17.0,47.6)],
    zip_path=[(23.6,-21.8,58.8),(23.6,-21.5,54),(23.4,-21.6,50.6),(22.5,-22.4,48.2),(20.0,-23.4,46.4),(15,-24.2,45.0),(8,-24.6,44.0),(0,-24.7,43.7)], zip_w=.62)
SEAT_BOX = dict(half_width=22.3, side_bulge=1.25, side_round=1.5, sag=2.1,
    profile=[(-16.6,52.0),(-6,52.5),(6,52.7),(20.0,52.7),(24.0,52.3),(26.2,51.0),(27.0,48.9),(26.7,46.6),(25.2,44.7),(22.5,43.9),(6,43.4),(-6,43.0),(-14.8,43.2),(-16.6,43.8),(-17.4,45.0),(-17.3,49.8)],
    cover=dict(f0=-15.6, f1=24.4, half_width=22.8, drop=.35, wave=.16))
SEAT_FRONT = dict(ns=130, half_width=[(0,23.0),(.12,23.6),(.5,23.8),(.88,23.7),(1,21.8)], round_n=2.8, round_m=2.0,
    edge  =[(10.3,50.6),(11.4,52.3),(13.8,54),(16.71,55),(19.69,55.1),(22.68,54.6),(25.2,53.3),(26.8,51.6),(27.7,49.4),(27.9,47),(27.3,45.2),(25.8,44),(23.6,43.5),(21.5,44.5)],
    centre=[(10.3,51.0),(11.6,53.0),(13.8,54.0),(17.0,54.9),(20.3,55.1),(24.2,54.5),(27.0,53.3),(28.8,51.4),(29.75,48.6),(29.8,45.8),(28.7,43.5),(26.7,42.2),(24.0,41.6),(21.5,42.8)],
    thickness=2.2, seams=[(0,15.0),(.3,16.2),(.6,17.2),(1,17.6)], puff=(.35,.35), groove=.40, ripple=.20)
SEAT_REAR = dict(ns=100, half_width=[(0,22.6),(.15,23.0),(.8,22.9),(1,22.2)], round_n=3.0, round_m=2.0,
    edge  =[(13.2,50.8),(11.6,52.3),(8.0,53.2),(4.1,53.7),(-3.9,53.7),(-10,53.1),(-13,52.0),(-15.6,50.4)],
    centre=[(13.2,51.2),(11.0,53.0),(7.5,53.8),(2.0,54.0),(-4,53.9),(-10,53.5),(-14,52.8),(-17,51.2)],
    back  =[(12.4,49.8),(11.0,49.7),(8.0,49.7),(4.1,49.7),(-3.9,49.7),(-10,49.7),(-13,49.7),(-15.0,49.7)],
    seams=[(0,13.6),(.5,12.6),(1,11.9)], puff=(.35,1.35), groove=.55)
STITCH = dict(length=.34, pitch=.50, r=.055)

BASE = dict(legs=5, leg0_deg=0.0, tip_overhang=2.55, hub_r=5.0, hub_top_r=4.25, hub_z=(5.35,12.15),
    leg_hub=dict(z0=5.35, z1=11.5, w0=5.4, w1=3.3), leg_tip=dict(z0=5.75, z1=9.0, w0=4.3, w1=2.7),
    voxel=.22, edge_r=.80, fillet_r=.80, keep=.22, boss_r=1.05, boss_z=4.25)
CASTER = dict(wheel_r=2.6, wheel_w=1.6, gap=1.15, trail=2.0, hood_r=1.95, hood_z=(1.7,5.25),
    trail_deg=[98, 8, 24, -20, -6])                       # swivel of each caster, from +f towards +x
COLUMN = dict(sleeve=[(3.95,12.1),(3.7,22.75)], tube=[(2.95,22.6),(2.82,32.4)], piston_r=1.45, piston_z=(32.0,35.0),
    collar=[(1.95,34.1),(1.95,35.1),(1.75,35.2),(2.2,35.8),(2.75,36.6),(3.0,37.2)])
MECH = dict(half_width=4.45, plate_t=.28,
    side=[(9.9,41.6),(9.1,40.6),(7.2,39.9),(6.3,38.7),(5.6,37.5),(3.6,37.15),(-2.7,36.85),(-3.6,37.2),(-4.2,38.4),(-5.6,39.5),(-7.3,39.9),(-8.7,41.6)],
    bolts=[(2.5,38.7),(-1.8,38.6)], bolt_r=.55, flange=dict(f=(-9.8,12.4), w=7.2, z=(40.9,41.3)))
KNOB = dict(top=(7.7,41.0), mid=(8.75,35.4), end=(9.75,30.2), neck_r=2.4, r=2.95, ribs=44, rib_depth=.09)
LEVER = dict(rod_r=.31, path=[(-3.5,-2.0,38.75),(-12,-2.0,38.75),(-19.6,-2.0,38.72),(-20.8,-2.25,38.3),(-21.3,-2.9,37.0),(-21.6,-3.95,34.0)],
    # paddle sections: z, f centre, x min, x max, half thickness
    paddle=[(34.35,-4.0,-22.2,-21.0,.50),(34.1,-4.05,-22.4,-20.85,.62),(32.9,-4.25,-22.3,-20.95,.60),(31.9,-4.55,-22.25,-20.95,.55),(30.8,-5.0,-22.9,-20.65,.55),(29.6,-5.55,-22.9,-20.15,.55),(28.4,-6.05,-22.9,-20.0,.55),(27.4,-6.35,-23.25,-20.3,.55),(26.6,-6.45,-23.1,-20.75,.50),(26.15,-6.45,-22.6,-21.3,.30)])
TEX = dict(leather_px=1024, leather_tile=9.0, leather_cells=58, plastic_px=512, plastic_tile=5.0)

# ============================================================ helpers
rng = np.random.default_rng(7)
def spline(P, n=None, t=None):
    """Catmull-Rom through control points; t in [0,1] over control index."""
    P = np.asarray(P, float); m = len(P)
    if t is None: t = np.linspace(0, 1, n)
    q = np.clip(np.asarray(t)*(m-1), 0, m-1-1e-9); i = q.astype(int); a = (q-i)[:, None]
    ex = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    p0, p1, p2, p3 = ex[i], ex[i+1], ex[i+2], ex[i+3]
    return .5*(2*p1+(p2-p0)*a+(2*p0-5*p1+4*p2-p3)*a*a+(3*p1-p0-3*p2+p3)*a**3)
def arc(P): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
def resample(P, n, dense=600, closed=False):
    if closed:
        P = np.asarray(P, float); m = len(P); D = spline(np.vstack([P[-2:], P, P[:3]]), t=(2+np.linspace(0, m, dense))/(m+4))
    else: D = spline(P, dense)
    s = arc(D); g = np.linspace(0, s[-1], n+1)[:-1] if closed else np.linspace(0, s[-1], n)
    return np.stack([np.interp(g, s, D[:, k]) for k in range(D.shape[1])], 1)
def table(T, s): T = np.array(T, float); return np.interp(s, T[:, 0], T[:, 1])
def smoothtable(T, s):
    v = table(T, s); k = np.hanning(2*(len(s)//12)+1); k /= k.sum(); p = len(k)//2
    return np.convolve(np.r_[2*v[0]-v[p:0:-1], v, 2*v[-1]-v[-2:-p-2:-1]], k, 'valid')
def noise(x, y, seed, scale):
    r = np.random.default_rng(seed); out = 0
    for _ in range(9):
        a = r.uniform(0, 2*np.pi); k = 2*np.pi/scale*r.uniform(.5, 1.5); out = out+np.sin(k*(x*np.cos(a)+y*np.sin(a))+r.uniform(0, 6.28))
    return out/4.5
def B(P): P = np.asarray(P, float); return np.stack([P[..., 0], -P[..., 1], P[..., 2]], -1)*.01     # design cm -> Blender m

def group(name):
    c = bpy.data.collections
    if name not in c: bpy.context.scene.collection.children.link(c.new(name))
    return c[name]
def make(name, verts, faces, mat, grp, uv=None, tile=None, sharp=35, bevel=0, seg=3):
    """verts in design cm. uv: per-vertex uv in cm; otherwise box projection."""
    me = bpy.data.meshes.new(name); me.from_pydata(B(verts).tolist(), [], [tuple(int(i) for i in f) for f in faces])
    bm = bmesh.new(); bm.from_mesh(me)
    if uv is not None:
        lay = bm.loops.layers.uv.new('UVMap'); bm.verts.ensure_lookup_table()
        for f in bm.faces:
            for l in f.loops: l[lay].uv = uv[l.vert.index]/(tile or 5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    if uv is None: box_uv(me, tile or TEX['plastic_tile'])
    ob = bpy.data.objects.new(name, me); group(grp).objects.link(ob); me.materials.append(mat)
    me.shade_smooth()
    if bevel:
        m = ob.modifiers.new('Edge radius', 'BEVEL'); m.width = bevel*.01; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(40); m.harden_normals = False
        m.use_clamp_overlap = True
        w = ob.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    elif sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    return ob
def box_uv(me, tile):
    n = len(me.loops); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)*100/tile
    vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi)
    pn = np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal', pn); pn = np.abs(pn.reshape(-1, 3))
    lt = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', lt); ax = np.repeat(pn.argmax(1), lt); c = co[vi]
    uv = np.where((ax == 0)[:, None], c[:, [1, 2]], np.where((ax == 1)[:, None], c[:, [0, 2]], c[:, [0, 1]]))
    (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data.foreach_set('uv', uv.ravel())
def grid_faces(a, b, off=0, wrap_a=False, wrap_b=False):
    F = []
    for i in range(a if wrap_a else a-1):
        for j in range(b if wrap_b else b-1):
            i2, j2 = (i+1) % a, (j+1) % b; F.append((off+i*b+j, off+i2*b+j, off+i2*b+j2, off+i*b+j2))
    return F
def rings(R, cap=True):
    """closed skin through a list of equal-length vertex rings"""
    a, b = len(R), len(R[0]); F = grid_faces(a, b, wrap_b=True)
    if cap: F += [tuple(range(b)), tuple(range((a-1)*b, a*b))]
    return np.concatenate(R), F
def lathe(prof, n, origin=(0, 0, 0), axis=(0, 0, 1), rfun=None):
    """revolve (r, h) profile round an axis (design frame)"""
    ax = np.array(axis, float); ax /= np.linalg.norm(ax); h = np.array([1., 0, 0]) if abs(ax[0]) < .9 else np.array([0, 1., 0])
    e1 = np.cross(ax, h); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); th = np.arange(n)*2*np.pi/n
    R = [np.array(origin)+z*ax+np.outer(np.cos(th), e1)*(r if rfun is None else rfun(r, z, th))[..., None]+np.outer(np.sin(th), e2)*(r if rfun is None else rfun(r, z, th))[..., None] if rfun else
         np.array(origin)+z*ax+r*(np.outer(np.cos(th), e1)+np.outer(np.sin(th), e2)) for r, z in prof]
    return rings(R)
def tube(P, r, n=10):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; R = []; up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([0, 1., 0])
    for p, t in zip(P, T):
        a = np.cross(t, up); a /= np.linalg.norm(a); up = np.cross(a, t); th = np.arange(n)*2*np.pi/n
        R.append(p+r*(np.outer(np.cos(th), a)+np.outer(np.sin(th), up)))
    return rings(R)
def join(parts):
    V, F, o = [], [], 0
    for v, f in parts: V.append(v); F += [tuple(i+o for i in q) for q in f]; o += len(v)
    return np.concatenate(V), F

# ============================================================ procedural textures and materials
def height_to_normal(h, strength):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*strength; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*strength
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)
def tile_noise(px, lo, hi, seed):
    r = np.random.default_rng(seed); k = np.fft.fftfreq(px)*px; K = np.hypot(*np.meshgrid(k, k))
    s = np.fft.fft2(r.normal(size=(px, px)))*np.where((K >= lo) & (K <= hi), 1/np.maximum(K, 1), 0); h = np.fft.ifft2(s).real; return h/h.std()
def worley(px, cells, seed):
    r = np.random.default_rng(seed); J = r.uniform(.08, .92, (cells, cells, 2)); g = (np.arange(px)+.5)/px*cells; X, Y = np.meshgrid(g, g)
    X = (X+.35*tile_noise(px, 3, 26, 5)*.6) % cells; Y = (Y+.35*tile_noise(px, 3, 26, 6)*.6) % cells
    cx, cy = X.astype(int), Y.astype(int); d1 = np.full((px, px), 9.); d2 = d1.copy()
    for a in range(-2, 3):
        for b in range(-2, 3):
            j = J[(cy+b) % cells, (cx+a) % cells]; d = np.hypot(cx+a+j[..., 0]-X, cy+b+j[..., 1]-Y); d2 = np.minimum(d2, np.maximum(d, d1)); d1 = np.minimum(d1, d)
    return d2-d1
def image(name, rgb, srgb=False):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    im.pixels.foreach_set(np.dstack([rgb, np.ones((h, w))]).astype(np.float32).ravel()); im.update(); im.pack(); return im
def material(name, color, rough, metal=0, normal=None, nstr=1, orm=None, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    m.diffuse_color = (*color, 1)
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = normal; k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = nstr
        nt.links.new(t.outputs['Color'], k.inputs['Color']); nt.links.new(k.outputs['Normal'], b.inputs['Normal'])
    if orm:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = orm; s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs['Color'], s.inputs['Color']); nt.links.new(s.outputs['Green'], b.inputs['Roughness'])
    return m
def build_materials():
    p = TEX['leather_px']; w = worley(p, TEX['leather_cells'], 1); cell = 1-np.exp(-(w/.16)**1.3)
    h = cell*.8+.16*tile_noise(p, 40, 180, 2)+.35*tile_noise(p, 2, 9, 3)*.5
    N = image('leather_normal', height_to_normal(h, .55)*.5+.5)
    r = np.clip(.43+.09*(1-cell)+.018*tile_noise(p, 3, 30, 4), 0, 1); O = image('leather_rough', np.dstack([np.ones_like(r), r, np.zeros_like(r)]))
    q = TEX['plastic_px']; hp = tile_noise(q, 25, 120, 9); PN = image('plastic_normal', height_to_normal(hp, .16)*.5+.5)
    return dict(leather=material('Black bonded leather', (.0072, .0072, .0079), .45, normal=N, nstr=1.0, orm=O),
        thread=material('Black thread', (.006, .006, .007), .55),
        plastic=material('Black textured nylon', (.0125, .0121, .0119), .52, normal=PN, nstr=.6),
        caster=material('Caster black plastic', (.013, .0132, .0145), .46, normal=PN, nstr=.35),
        steel=material('Black painted steel', (.009, .009, .009), .27),
        chrome=material('Chrome piston', (.72, .73, .75), .13, metal=1),
        fabric=material('Dust cover fabric', (.011, .011, .011), .92, normal=PN, nstr=1),
        zipm=material('Zip', (.012, .012, .012), .38))

# ============================================================ upholstery
class Loft:
    """Cushion: surface lofted between an edge profile and a centre profile, split into three sewn panels,
    each puffed, with creased seams; closed by a side border and an inner face."""
    def __init__(s, name, P, mat, nu=(30, 44), nb=9, border=None):
        n = P['ns']; t = np.linspace(0, 1, 500); mid = .5*(spline(P['edge'], t=t)+spline(P['centre'], t=t)); L = arc(mid)
        ti = np.interp(np.linspace(0, L[-1], n), L, t); sv = np.linspace(0, 1, n); s.sv = sv; s.len = L[-1]
        E = spline(P['edge'], t=ti); K = spline(P['centre'], t=ti); hw = smoothtable(P['half_width'], sv)
        if 'back' in P: I = spline(P['back'], t=ti)
        else:
            T = np.gradient(E, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); c = spline(P['centre'], t=ti).mean(0)
            g = N if np.mean(np.sum(N*(K-E), 1)) < 0 else -N; I = E+g*P['thickness']
        cl = lambda k: .5-.5*np.cos(np.pi*np.linspace(0, 1, k))
        if P.get('seams'):
            xs = smoothtable(P['seams'], sv); a, b = nu; q = cl(a+1); qm = cl(b+1)
            X = np.concatenate([-hw[:, None]+(hw-xs)[:, None]*q[None], (-xs[:, None]+2*xs[:, None]*qm[None])[:, 1:], (xs[:, None]+(hw-xs)[:, None]*q[None])[:, 1:]], 1)
            pu = P['puff']; bump = lambda q, A: A*(1-np.abs(2*q-1)**2.4); D = np.concatenate([bump(q, pu[1]), bump(qm, pu[0])[1:], bump(q, pu[1])[1:]])[None]*np.ones((n, 1))
            seam_d = np.minimum(np.abs(X-xs[:, None]), np.abs(X+xs[:, None])); D = D-P['groove']*np.exp(-seam_d/.45)
            s.js = (a, a+b)
        else: q = cl(sum(nu)*1+1); X = hw[:, None]*(2*q-1)[None]; D = np.zeros_like(X); s.js = None
        u = np.clip(np.abs(X)/hw[:, None], 0, 1); bl = 1-(1-u**P['round_n'])**(1/P['round_m'])
        S = np.dstack([X, K[:, :1]*(1-bl)+E[:, :1]*bl, K[:, 1:]*(1-bl)+E[:, 1:]*bl])
        G1, G0 = np.gradient(S, axis=1), np.gradient(S, axis=0); Nn = np.cross(G1, G0); Nn /= np.linalg.norm(Nn, axis=2)[..., None]+1e-12
        if np.mean(np.sum(Nn[:, X.shape[1]//2, 1:]*(K-I), 1)) < 0: Nn = -Nn
        ed = hw[:, None]-np.abs(X); fade = np.clip(ed/1.2, 0, 1)*np.minimum(1, np.minimum(sv, 1-sv)[:, None]*14)
        sl = sv[:, None]*s.len; D = D*np.minimum(1, np.minimum(sv, 1-sv)[:, None]*14)
        D = D+fade*(.055*noise(X, sl, 11, 9)+.018*noise(X, sl, 12, 3))
        if P.get('groove_edge', 1): D = D-.13*np.exp(-((ed-.95)/.14)**2)                                       # stitched welt
        pk = np.exp(-((ed-1.5)/.8)**2); D = D+.035*pk*np.sin(sl*2*np.pi/1.25+2*noise(X*0, sl, 14, 9))            # puckers along the welt
        if P.get('ripple'): D = D+P['ripple']*np.clip((sv[:, None]-.80)/.2, 0, 1)*noise(X, sl*.2, 21, 5.0)*(1-u**8)
        S = S+Nn*D[..., None]; s.S, s.N, s.X, s.hw = S, Nn, X, hw
        # border rows from the edge to the inner profile
        tb = np.linspace(0, 1, nb+1)[1:]; bd = border or (lambda t: .35*np.sin(np.pi*t)**.7); s.border = {}
        V = [S.reshape(-1, 3)]; m = X.shape[1]; F = grid_faces(n, m); uv = [np.stack([X, sl*np.ones_like(X)], -1).reshape(-1, 2)]; off = n*m; w = np.linalg.norm(E-I, axis=1)
        last = {}
        for sg, col in ((-1, 0), (1, m-1)):
            rows = np.stack([np.dstack([sg*(hw+bd(t))[:, None], (E+(I-E)*t)[:, :1], (E+(I-E)*t)[:, 1:]])[:, 0] for t in tb], 1)
            s.border[sg] = np.concatenate([S[:, col][:, None], rows], 1)
            V.append(rows.reshape(-1, 3)); uv.append(np.stack([sg*(hw[:, None]+w[:, None]*tb[None]), sl*np.ones((1, nb))], -1).reshape(-1, 2)); k = nb
            for i in range(n-1):
                F.append((i*m+col, (i+1)*m+col, off+(i+1)*k, off+i*k)); F += [(off+i*k+j, off+(i+1)*k+j, off+(i+1)*k+j+1, off+i*k+j+1) for j in range(k-1)]
            last[sg] = [off+i*k+k-1 for i in range(n)]; 
            last[(sg, 0)] = [off+j for j in range(k)]; last[(sg, 1)] = [off+(n-1)*k+j for j in range(k)]; off += n*k
        F += [(last[-1][i], last[-1][i+1], last[1][i+1], last[1][i]) for i in range(n-1)]                          # inner face
        for e, row in ((0, 0), (1, n-1)): F.append(tuple([row*m+j for j in range(m)]+last[(1, e)]+last[(-1, e)][::-1]))
        s.ob = make(name, np.concatenate(V), F, mat, 'Upholstery', uv=np.concatenate(uv), tile=TEX['leather_tile'], sharp=0)
        s.E, s.I = E, I
    def line_top(s, d, s0=0, s1=1):
        """polyline on the face, d cm in from each side edge"""
        out = []; i0, i1 = int(s0*(len(s.sv)-1)), int(s1*(len(s.sv)-1))+1
        for sg in (-1, 1):
            out.append(np.array([[np.interp(sg*(s.hw[i]-d), s.X[i], s.S[i, :, k]) for k in range(3)] for i in range(i0, i1)]))
        return out
    def line_border(s, t, s0=0, s1=1):
        out = []; i0, i1 = int(s0*(len(s.sv)-1)), int(s1*(len(s.sv)-1))+1
        for sg in (-1, 1):
            Bd = s.border[sg]; q = t*(Bd.shape[1]-1); j = min(int(q), Bd.shape[1]-2); a = q-j; out.append((Bd[:, j]*(1-a)+Bd[:, j+1]*a)[i0:i1])
        return out
stitch_parts = []
def bvh(ob): return BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
def on_surface(tree, p, lift=0):
    c, n, _, _ = tree.find_nearest(Vector(B(p))); q = lambda v: np.array([v[0], -v[1], v[2]]); return q(c)*100+q(n)*lift, q(n)
def stitches(ob, lines, pitch=None):
    """rows of thread stitches laid on the surface of ob"""
    pitch = pitch or STITCH['pitch']; l, r = STITCH['length'], STITCH['r']; tree = bvh(ob)
    for P in lines:
        P = np.asarray(P, float); s = arc(P); at = lambda x: np.array([np.interp(x, s, P[:, k]) for k in range(3)])
        for c in np.arange(pitch, s[-1]-pitch, pitch):
            a, na = on_surface(tree, at(c-l/2)); b, _ = on_surface(tree, at(c+l/2)); t = b-a; L = np.linalg.norm(t)
            if L < .05: continue
            t /= L; w = np.cross(t, na); w /= np.linalg.norm(w)+1e-9; m = .5*(a+b); R = []
            for h, k in ((-.5, .25), (-.32, 1), (.32, 1), (.5, .25)):
                R.append(np.array([m+t*h*L+k*(w*r*1.25*math.cos(q)+na*(r*1.1*math.sin(q)+.012)) for q in np.arange(5)*2*np.pi/5]))
            stitch_parts.append(rings(R))

def build_upholstery(M):
    L = M['leather']; two = lambda g, d: (lambda t: .30*np.sin(np.pi*np.clip(t, 0, 1))**.6-d*np.exp(-((t-g)/.07)**2))
    rolled = lambda t: .22*np.sin(np.pi*min(1, t/.6))**.7 if t < .6 else -.55*min(1, (t-.6)/.08)      # rolled welt, then a recessed lining
    back = Loft('Back_Shell', dict(BACK, groove_edge=0), L, nu=(20, 30), nb=16, border=lambda t: .55*np.sin(np.pi*t)**.55-.10*np.exp(-((t-.88)/.05)**2))
    lum = Loft('Back_Cushion', LUMBAR, L, nb=14, border=two(.45, .28)); head = Loft('Headrest_Cushion', HEADREST, L, nb=14, border=rolled)
    rear = Loft('Seat_Rear_Pad', SEAT_REAR, L, nb=16, border=two(.66, .38)); front = Loft('Seat_Front_Roll', SEAT_FRONT, L, nb=14, border=rolled)
    box = seat_box(L)
    stitches(back.ob, back.line_border(.86, .06, .9)+[P for P in back.line_top(1.7, .135, .72)])
    stitches(lum.ob, lum.line_top(.95, .24, .97)+lum.line_border(.22, .24, .95)+lum.line_border(.62, .24, .95))
    stitches(head.ob, head.line_top(.95, .02, .97)+head.line_border(.45, .1, .95))
    stitches(rear.ob, rear.line_border(.10, .06, .96)+rear.line_border(.33, .06, .96)+rear.line_border(.80, .04, .96))
    stitches(front.ob, front.line_top(.95, .06, .97)+front.line_border(.45, .1, .95))
    prof = resample(SEAT_BOX['profile'], 240, closed=True); c = prof.mean(0); inset = prof+(c-prof)/np.linalg.norm(c-prof, axis=1)[:, None]*1.5
    keep = (inset[:, 0] > -15) & ((inset[:, 1] > 50) | (inset[:, 0] > 23.0)); idx = np.where(keep)[0]
    stitches(box, [np.c_[np.full(len(idx), sg*24), inset[idx]] for sg in (-1, 1)]+[np.array([[x, -18.5, z] for z in np.linspace(41.5, 49, 30)]) for x in (-20.9, 20.9)])
    v, f = join(stitch_parts); make('Stitching', v, f, M['thread'], 'Upholstery', sharp=0)
    zipper(back.ob, M)

def seat_box(mat):
    """seat base block: closed side profile swept across the width, rounded side walls, cross-crowned underside"""
    q = SEAT_BOX; P = resample(q['profile'], 150, closed=True); n = len(P); hw, bu, rd = q['half_width'], q['side_bulge'], q['side_round']
    T = np.roll(P, -1, 0)-np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
    if np.mean(np.sum(N*(P-P.mean(0)), 1)) > 0: N = -N
    sag = lambda x: q['sag']*(1-min(1, abs(x)/hw)**2); low = np.clip((45.2-P[:, 1])/1.5, 0, 1)
    ring = lambda x, d, xs: np.c_[np.full(n, x), P[:, 0]+N[:, 0]*d, P[:, 1]+N[:, 1]*d-low*sag(xs)]
    side = [(hw+bu*math.sin(a), rd*(1-math.cos(a))) for a in np.linspace(0, np.pi/2, 9)[1:]]
    R = [ring(-x, d, hw) for x, d in side[::-1]]+[ring(x, 0, x) for x in np.linspace(-hw, hw, 41)]+[ring(x, d, hw) for x, d in side]
    v, f = rings(R); s = np.arange(n)*arc(P)[-1]/n; uv = np.concatenate([np.stack([np.full(n, r[0, 0]) if 8 <= i < 49 else r[:, 1], s if 8 <= i < 49 else r[:, 2]], 1) for i, r in enumerate(R)])
    ob = make('Seat_Base', v, f, mat, 'Upholstery', uv=uv, tile=TEX['leather_tile'], sharp=0)
    # fabric dust cover
    c = q['cover']; fs = np.linspace(c['f0'], c['f1'], 70); xs = np.linspace(-c['half_width'], c['half_width'], 50); bot = P[P[:, 1] < 45.2]; bot = bot[np.argsort(bot[:, 0])]
    zb = np.interp(fs, bot[:, 0], bot[:, 1]); FF, XX = np.meshgrid(fs, xs, indexing='ij'); e = np.clip(1-np.minimum(fs-c['f0'], c['f1']-fs)/3.0, 0, 1); XX = XX*(1-.13*(1-np.sqrt(1-e**2)))[:, None]
    ZZ = zb[:, None]-q['sag']*(1-np.minimum(1, np.abs(XX)/hw)**2)-c['drop']+c['wave']*noise(XX, FF, 31, 6)
    a, b = FF.shape; top = np.dstack([XX, FF, np.maximum(ZZ+.9, 0)]).reshape(-1, 3); bo = np.dstack([XX, FF, ZZ]).reshape(-1, 3); F = grid_faces(a, b); per = [j for j in range(b)]+[i*b+b-1 for i in range(1, a)]+[(a-1)*b+j for j in range(b-2, -1, -1)]+[i*b for i in range(a-2, 0, -1)]
    k = a*b; F += [(per[i], per[(i+1) % len(per)], per[(i+1) % len(per)]+k, per[i]+k) for i in range(len(per))]
    v = np.concatenate([bo, top]); F.append(tuple(p+k for p in per)); used = sorted({i for f in F for i in f}); mp = {o: i for i, o in enumerate(used)}
    make('Seat_Dust_Cover', v[used], [tuple(mp[i] for i in f) for f in F], FAB, 'Upholstery', sharp=50)
    return ob

def zipper(ob, M):
    tree = bvh(ob); P = BACK['zip_path']; full = np.array(P+[(-x, f, z) for x, f, z in P[-2::-1]]); D = resample(full, 700); S = [on_surface(tree, p) for p in D]
    C = np.array([p for p, _ in S]); N = np.array([n for _, n in S]); k = np.ones(15)/15
    sm = lambda A: np.stack([np.convolve(np.pad(A[:, i], 7, 'edge'), k, 'valid') for i in range(3)], 1); C, N = sm(C), sm(N); N /= np.linalg.norm(N, axis=1)[:, None]
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W = np.cross(N, T); W /= np.linalg.norm(W, axis=1)[:, None]; w = BACK['zip_w']/2
    i = np.arange(0, 700, 4); tape = rings([np.array([C[a]+W[a]*x*w*1.5+N[a]*h for x, h in ((-1, -.1), (-1, .05), (1, .05), (1, -.1))]) for a in i])
    s = arc(C); parts = [tape]
    for j, x in enumerate(np.arange(.2, s[-1]-.2, .17)):                                # coil teeth, alternating sides
        a = int(np.interp(x, s, np.arange(700))); sg = 1 if j % 2 else -1; c = C[a]+W[a]*sg*w*.42+N[a]*.07; h = (W[a]*w*.62, T[a]*.055, N[a]*.055)
        v = np.array([c+h[0]*p+h[1]*q+h[2]*r for p, q, r in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]); parts.append((v, [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]))
    make('Back_Zip', *join(parts), M['zipm'], 'Upholstery', sharp=30)
    sl = []
    for x0 in (-1.35, 1.35):                                                              # two sliders meeting at the centre
        a = int(np.argmin(np.abs(C[:, 0]-x0))); c, t, wv, nn = C[a], T[a], W[a], N[a]
        R = []
        for h, r in ((.05, 1), (.26, 1), (.36, .75)): R.append(np.array([c+t*.62*r*np.sign(np.cos(q))*abs(np.cos(q))**.7+0*wv+wv*.40*r*np.sign(np.sin(q))*abs(np.sin(q))**.7+nn*h for q in np.arange(20)*2*np.pi/20]))
        sl.append(rings(R)); sl.append(tube(np.array([c+nn*(.42+.10*math.cos(q))+t*(.32*math.cos(q))+wv*(.24*math.sin(q)) for q in np.linspace(0, 2*np.pi, 21)]), .06, 6))
    make('Back_Zip_Sliders', *join(sl), M['steel'], 'Upholstery', sharp=30)

# ============================================================ arms
def build_arm(sg, tag, M):
    a = ARM; n = 110; O, I = spline(a['outer'], 900), spline(a['inner'], 900); s = arc(.5*(O+I)); g = np.linspace(0, s[-1], n)
    rs = lambda Q: np.stack([np.interp(g, s, Q[:, k]) for k in range(2)], 1); O, I = rs(O), rs(I)
    e = np.clip(1-g/5.6, 0, 1); xm = np.interp(g/g[-1], [.2, .6], [a['x_out'], a['x_out_front']]); xo = xm-(xm-a['x_tail'])*(1-np.sqrt(np.clip(1-e**2, 0, 1)))                    # rounded tail in plan
    end = np.clip(1-(g[-1]-g)/2.4, 0, 1); xo = xo-2.3*(1-np.sqrt(np.clip(1-end**2, 0, 1)))                                     # rounded strut foot
    r = a['edge_r']; R = []
    for o, i, x1 in zip(O, I, xo):
        x0 = a['x_in']+.05; d = i-o; L = np.linalg.norm(d); d /= L; pts = []
        for cx, cd, a0 in ((x1-r, r, 0), (x0+r, r, 1), (x0+r, L-r, 2), (x1-r, L-r, 3)):
            for q in np.linspace(0, np.pi/2, 4):
                th = a0*np.pi/2+q; pts.append((cx+r*math.cos(th), *(o+d*(cd-r*math.sin(th)))))
        R.append(np.array(pts)*[sg, 1, 1])
    v, f = rings(R); make(f'Arm_Frame_{tag}', v, f, M['plastic'], 'Arms', sharp=50)
    P = a['plate']; x0, x1 = a['x_in'], a['x_in']+a['plate_t']
    v, f = rings([np.array([(sg*x, *p) for p in P]) for x in (x0, x1)]); make(f'Arm_Side_Plate_{tag}', v, f, M['plastic'], 'Arms', bevel=.35)
    b = a['bolt_r']; parts = [lathe([(b*1.28, -.3), (b*1.28, .04), (b*1.16, .10), (b*1.08, .10), (b*1.05, .02), (b*.99, .02), (b*.99, .16), (b*.90, .24), (b*.45, .29), (.01, .30)], 40, (sg*x1, p[0], p[1]), (sg, 0, 0)) for p in a['bolts']]
    make(f'Arm_Bolt_Caps_{tag}', *join(parts), M['plastic'], 'Arms', sharp=40)
    # padded armrest
    p = PAD; n = 90; C = resample(p['base'], 400); s = arc(C); q = .5-.5*np.cos(np.pi*np.linspace(0, 1, n)); q = .5*q+.5*np.linspace(0, 1, n); C = np.stack([np.interp(q*s[-1], s, C[:, k]) for k in range(2)], 1)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); N *= np.sign(N[n//2, 1]); g = q*s[-1]
    ed = lambda t, w: (1-np.clip(1-t/w, 0, 1)**2.3)**(1/2.3); tp = np.maximum(ed(g, 2.6)*ed(s[-1]-g, 3.4), .02); hp = np.maximum(ed(g, 5.5)*ed(s[-1]-g, 5.0), .02)
    cx, w = .5*(p['x_in']+p['x_out']), .5*(p['x_out']-p['x_in']); R = []
    for c, nn, t, h in zip(C, N, tp, hp):
        ring = []
        for th in np.linspace(0, 2*np.pi, 44, endpoint=False):
            co, si = math.cos(th), math.sin(th); x = np.sign(co)*abs(co)**.78*w*(.55+.45*t); z = (abs(si)**.85*p['height'] if si > 0 else -abs(si)**.6*.38)*h+.25
            ring.append((sg*(cx+x), *(c+nn*z)))
        R.append(np.array(ring))
    v, f = rings(R); uv = np.concatenate([np.stack([np.linspace(0, 16, 44), np.full(44, x)], 1) for x in g]); make(f'Armrest_Pad_{tag}', v, f, M['leather'], 'Arms', uv=uv, tile=TEX['leather_tile'], sharp=0)

# ============================================================ base, casters, column, mechanism
def build_base(M):
    b = BASE; hx = .5*b['leg_tip']['w0']; n = b['legs']; ang = [math.radians(b['leg0_deg'])+i*2*np.pi/n for i in range(n)]
    ext = max(abs(math.sin(a)) for a in ang); lat = max(abs(math.cos(a)) for a in ang if abs(abs(math.sin(a))-ext) < 1e-6)
    tip = (SIZE['width']/2-hx*lat*.72)/ext; Rs = tip-b['tip_overhang']                       # largest star that fits the stated width
    h, t = b['leg_hub'], b['leg_tip']; z0, z1 = b['hub_z']; er, fr = b['edge_r'], b['fillet_r']
    def leg(a):
        """rough tapered beam, only used to seed the mesh topology"""
        d, w = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); R = []
        for q, k in ((.5, h), (tip, t)): R.append(np.array([(*(d*q+w*x), z) for x, z in ((-k['w0']/2, k['z0']), (k['w0']/2, k['z0']), (k['w1']/2, k['z1']), (-k['w1']/2, k['z1']))]))
        return rings(R)
    smax = lambda A, r: r*np.log(np.sum(np.exp((A-A.max(0))/r), 0))+A.max(0)
    def solid(p):
        """signed field of the moulding: legs (rounded tapered beams) blended into a conical hub"""
        D = []
        for a in ang:
            u = p[:, 0]*math.sin(a)+p[:, 1]*math.cos(a); v = p[:, 0]*math.cos(a)-p[:, 1]*math.sin(a); k = u/tip; m = {q: h[q]+(t[q]-h[q])*k for q in h}
            hh = np.clip((p[:, 2]-m['z0'])/(m['z1']-m['z0']), -.3, 1.3); half = .5*(m['w0']+(m['w1']-m['w0'])*hh)
            D.append(smax(np.stack([m['z0']-p[:, 2], p[:, 2]-m['z1'], np.abs(v)-half, u-tip+.35*hh, -u]), er*.6))
        rr = np.hypot(p[:, 0], p[:, 1]); q = np.clip((p[:, 2]-z0)/(z1-z0), 0, 1); rad = b['hub_r']-(b['hub_r']-b['hub_top_r'])*q**2.5
        D.append(smax(np.stack([z0-p[:, 2], p[:, 2]-z1, rr-rad]), er*.6)); D = np.stack(D)
        return -smax(-D, fr*.45)
    seed = make('Base_Star_seed', *join([leg(a) for a in ang]+[lathe([(b['hub_r'], z0), (b['hub_r'], z0+3), (b['hub_top_r'], z1)], 64)]), M['plastic'], 'Base', sharp=0)
    m = seed.modifiers.new('Union', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = b['voxel']*.01
    me = bpy.data.meshes.new_from_object(seed.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(seed)
    p = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)*[100, -100, 100]
    for _ in range(12):                                                                   # Newton projection onto the exact surface
        f0 = solid(p); g = np.stack([(solid(p+e)-solid(p-e))/.02 for e in np.eye(3)*.01], 1); p = p-(f0/np.maximum(np.sum(g*g, 1), .2))[:, None].clip(-.4, .4)*g
    print('base surface residual cm:', np.abs(solid(p)).max().round(4))
    me.vertices.foreach_set('co', (p*[.01, -.01, .01]).ravel()); me.update(); me.name = 'Base_Star'
    ob = bpy.data.objects.new('Base_Star', me); group('Base').objects.link(ob); me.shade_smooth()
    if not me.materials: me.materials.append(M['plastic'])
    box_uv(me, TEX['plastic_tile']); m = ob.modifiers.new('Reduce', 'DECIMATE'); m.ratio = b['keep']
    make('Base_Boss', *lathe([(b['boss_r']*.85, b['boss_z']), (b['boss_r'], b['boss_z']+.2), (b['boss_r'], z0+1)], 32), M['plastic'], 'Base')
    for i, a in enumerate(ang): caster(i+1, Rs*math.sin(a), Rs*math.cos(a), math.radians(CASTER['trail_deg'][i % len(CASTER['trail_deg'])]), M)
def caster(i, x, f, yaw, M):
    c = CASTER; r, w, g = c['wheel_r'], c['wheel_w'], c['gap']; d = np.array([math.sin(yaw), math.cos(yaw), 0]); ax = np.array([math.cos(yaw), -math.sin(yaw), 0]); o = np.array([x, f, r])+d*c['trail']
    parts = []
    for sg in (-1, 1):
        parts.append(lathe([(r*.80, 0), (r*.97, .06), (r, .2), (r, w*.62), (r*.965, w*.76), (r*.93, w*.80), (r*.915, w*.77), (r*.89, w*.79), (r*.70, w*.90), (r*.40, w*.98), (.02, w)], 56, o+ax*sg*g/2, ax*sg))
    make(f'Caster_{i}_Wheels', *join(parts), M['caster'], 'Base', sharp=40)
    h, (z0, z1) = c['hood_r'], c['hood_z']; post = lathe([(h*.55, z0-.25), (h*.85, z0), (h, z0+.7), (h, z1-.35), (h*.95, z1-.1), (h*.85, z1)], 44, (x, f, 0))
    ro, ri, hw = r+.14, r*.35, g/2-.06; A = np.linspace(math.radians(-25), math.radians(205), 44); R = []                 # centre web + mudguard arc
    for q in A:
        e = d*math.cos(q)+np.array([0, 0, 1.])*math.sin(q); W = g/2+.42
        R.append(np.array([o+e*ri-ax*hw, o+e*(r+.03)-ax*hw, o+e*(r+.03)-ax*W, o+e*ro-ax*W*.96, o+e*ro+ax*W*.96, o+e*(r+.03)+ax*W, o+e*(r+.03)+ax*hw, o+e*ri+ax*hw]))
    make(f'Caster_{i}_Hood', *join([post, rings(R)]), M['caster'], 'Base', sharp=40)
    make(f'Caster_{i}_Stem', *lathe([(.62, z1-.2), (.62, 6.6)], 20, (x, f, 0)), M['steel'], 'Base')
def build_column(M):
    c = COLUMN; (r0, z0), (r1, z1) = c['sleeve']; make('Column_Lower_Sleeve', *lathe([(r0*.9, z0-.2), (r0, z0), (r0*.995, z0+.35), (r1, z1-.25), (r1-.08, z1), (r1-.35, z1), (r1-.42, z1-.12), (r1-.42, z1-1.5)], 72), M['plastic'], 'Column')
    (r0, z0), (r1, z1) = c['tube']; p = c['piston_r']; make('Column_Upper_Tube', *lathe([(r0, z0-1.5), (r1, z1-.22), (r1-.12, z1-.04), (r1-.3, z1), (p+.18, z1), (p+.12, z1-.1), (p+.12, z1-1)], 72), M['plastic'], 'Column')
    make('Column_Gas_Piston', *lathe([(p, c['piston_z'][0]-.8), (p, c['piston_z'][1])], 56), M['chrome'], 'Column')
    make('Column_Collar', *lathe(c['collar'], 56), M['steel'], 'Column', sharp=30)
def build_mechanism(M):
    m = MECH; hw, t = m['half_width'], m['plate_t']; parts = []
    for sg in (-1, 1): parts.append(rings([np.array([(sg*x, *p) for p in m['side']]) for x in (hw, hw+t)]))
    make('Mechanism_Side_Plates', *join(parts), M['steel'], 'Mechanism', bevel=.10, seg=2)
    tub = [(5.9,41.3),(5.4,38.6),(4.9,37.6),(3.6,37.0),(-2.7,36.7),(-3.6,37.1),(-3.9,38.3),(-3.9,39.0),(-3.2,39.0),(-3.2,41.3)]
    make('Mechanism_Housing', *rings([np.array([(x, *p) for p in tub]) for x in (-hw-.02, hw+.02)]), M['steel'], 'Mechanism', bevel=.45, seg=4)
    fl = m['flange']; (f0, f1), w, (z0, z1) = fl['f'], fl['w'], fl['z']; sec = [(-w, f0), (w, f0), (w*.8, f1), (-w*.8, f1)]
    make('Mechanism_Seat_Flange', *rings([np.array([(*p, z) for p in sec]) for z in (z0, z1)]), M['steel'], 'Mechanism', bevel=.12, seg=2)
    r = m['bolt_r']; P = [lathe([(r*1.3, -.1), (r*1.3, .10), (r*1.1, .22), (r*.66, .22), (r*.6, .02), (.01, .02)], 24, (sg*(hw+t), *p), (sg, 0, 0)) for sg in (-1, 1) for p in m['bolts']]
    P += [lathe([(.75, .1), (.75, -.12), (.55, -.35), (.01, -.4)], 20, (x, f, z0)) for x in (-5.2, 5.2) for f in (f0+.9, f1-.9)]
    make('Mechanism_Bolts', *join(P), M['steel'], 'Mechanism', sharp=30)
    k = KNOB; T, C, E = (np.array([0, *k[q]]) for q in ('top', 'mid', 'end')); ax = E-C; L = np.linalg.norm(ax)
    make('Tension_Knob_Housing', *lathe([(k['neck_r']*.98, 0), (k['neck_r'], np.linalg.norm(C-T)+.6)], 56, T, C-T), M['plastic'], 'Mechanism')
    n = k['ribs']*8; rib = lambda r, z, th: np.where((np.floor(th*k['ribs']/(2*np.pi)*8) % 8) < 3, r-k['rib_depth']*(1 if .45 < z < L-.75 else 0), r)*np.ones(n)
    v, f = lathe([(k['neck_r']+.05, .15), (k['neck_r']+.2, 0), (k['r']-.06, 0), (k['r'], .10), (k['r'], .44), (k['r'], .46), (k['r']*.985, L-.76), (k['r']*.985, L-.74), (k['r']*.975, L-.35), (k['r']*.93, L-.08), (k['r']*.85, L), (.02, L)], n, C, ax, rib)
    make('Tension_Knob', v, f, M['plastic'], 'Mechanism', sharp=30)
    l = LEVER; make('Height_Lever_Rod', *tube(resample(l['path'], 60), l['rod_r'], 14), M['steel'], 'Mechanism', sharp=0)
    S = np.array(l['paddle']); S = spline(S, 46); th = np.arange(28)*2*np.pi/28; sq = lambda a, e: np.sign(a)*np.abs(a)**e
    make('Height_Lever_Paddle', *rings([np.stack([.5*(a+b)+.5*(b-a)*sq(np.cos(th), .85), f+h*sq(np.sin(th), .75), np.full(28, z)], 1) for z, f, a, b, h in S]), M['caster'], 'Mechanism', sharp=0)

# ============================================================ assemble, check, export
def bbox():
    dg = bpy.context.evaluated_depsgraph_get(); lo, hi = np.full(3, 9.), np.full(3, -9.)
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render: continue
        me = o.evaluated_get(dg).data; c = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); lo = np.minimum(lo, c.min(0)); hi = np.maximum(hi, c.max(0))
    return lo, hi
def main():
    global FAB
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system = 'METRIC'
    M = build_materials(); FAB = M['fabric']
    build_upholstery(M); build_arm(1, 'L', M); build_arm(-1, 'R', M); build_base(M); build_column(M); build_mechanism(M)
    lo, hi = bbox(); want = np.array([SIZE['width'], SIZE['depth'], SIZE['height']])*.01; got = hi-lo; k = want/got
    print('raw size cm (w,d,h):', np.round(got*100, 2), 'final trim factors:', np.round(k, 4))
    c = np.array([.5*(lo[0]+hi[0]), .5*(lo[1]+hi[1]), lo[2]]); print('centring offset cm (x,-f,z):', np.round(c*100, 2))
    for o in bpy.data.objects:                                                          # exact overall size, centred, on the floor
        me = o.data; v = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', v); v = (v.reshape(-1, 3)-c)*k; me.vertices.foreach_set('co', v.ravel()); me.update()
    lo, hi = bbox(); print('final size cm:', np.round((hi-lo)*100, 3), 'min', np.round(lo*100, 3))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'chair.blend'))
    for o in bpy.data.objects: o.select_set(not o.hide_render)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_materials='EXPORT', export_image_format='AUTO', export_animations=False)
main()
