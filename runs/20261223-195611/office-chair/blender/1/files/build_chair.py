"""Parametric office chair.  Run:  blender -b --factory-startup -P build_chair.py
All dimensions in cm.  Working frame: x = sitter's left (+), f = forward, z = up.
Blender object frame: X=x, Y=-f, Z=z (metres) -> glTF Y-up with the front facing +Z.
Edit the PARAMETERS block and re-run; everything below is derived from it."""
import bpy, bmesh, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

# ============================== PARAMETERS ==============================
WIDTH, HEIGHT, DEPTH = 57.6, 99.8, 64.1      # overall envelope (checked at the end)

# --- star base / casters
LEG_AZ0    = 34.0      # azimuth of first leg, degrees from front towards +x
N_LEGS     = 5
LEG_R      = 29.35     # tip radius
LEG_TOP    = (11.5, 8.9)   # top height at hub / tip
LEG_BOT    = (5.0, 5.6)
LEG_HW_TOP = (2.4, 1.4)   # half width of the upper face at hub / tip
LEG_HW_BOT = (3.2, 1.98)
STEM_R     = 27.1      # caster stem radius position
WHEEL_D, WHEEL_W, WHEEL_GAP, CASTER_OFF = 5.2, 1.65, 1.7, 1.9
CASTER_HEADING = [-45, -45, -45, 3, -45]   # trailing direction (azimuth) per caster
# --- column (radius, z)
HUB     = [(4.7, 5.0), (4.6, 7.5), (4.25, 10.3), (3.95, 11.6), (3.88, 12.25)]
SLEEVE1 = dict(r0=3.78, r1=3.52, z0=12.2, z1=22.8)
SLEEVE2 = dict(r0=2.98, r1=2.68, z0=22.0, z1=31.9)
ROD_R, ROD_TOP = 1.42, 34.2
# --- mechanism
MECH_X, MECH_BOX_X = 4.85, 4.1
KNOB = dict(x=.6, top=(7.9, 39.6), mid=(8.6, 34.7), bot=(9.15, 30.2), shaft_r=2.5, r=3.12, ribs=44)
LEVER_X, LEVER_F, LEVER_Z = -22.6, -2.5, 38.0
# --- arm rests
ARM_XI, ARM_XO = 23.5, WIDTH/2
ARM_PAIRS = [ # outer contour (f,z), inner contour (f,z), outer x
 ((8.9,45.9),(6.3,45.9),27.0),((11.5,50.4),(8.9,50.2),27.6),((13.9,54.2),(11.6,54.2),28.2),
 ((16.6,58.0),(14.5,58.7),28.6),((18.6,61.3),(16.1,61.8),ARM_XO),((19.4,64.2),(16.8,64.4),ARM_XO),
 ((19.3,66.9),(16.3,66.2),ARM_XO),((17.6,68.6),(14.7,67.3),ARM_XO),((14.5,69.6),(12.2,68.5),ARM_XO),
 ((9.0,70.1),(8.4,68.9),ARM_XO),((3.6,70.3),(3.6,69.0),ARM_XO),((-4.0,70.3),(-4.0,69.0),ARM_XO),
 ((-11.5,70.2),(-11.5,68.7),ARM_XO),((-17.3,69.8),(-16.4,68.2),ARM_XO),((-19.8,68.3),(-18.6,66.6),28.6),
 ((-22.6,66.4),(-21.2,64.8),27.7),((-24.6,64.9),(-23.2,63.5),25.9)]
PLATE_X = (23.55, 25.3)
PLATE_PAIRS = [((-22.6,65.6),(-18.0,67.6)),((-22.5,62),(-18.4,62)),((-22.3,58),(-18.2,58.5)),
 ((-21.9,53.9),(-17.3,53.5)),((-21,50),(-16.6,51.2)),((-19.4,47.4),(-15.6,50.0)),((-16.6,45.6),(-13.8,49.3)),
 ((-11.5,45.0),(-11,49.2)),((-1.4,45.3),(-1.4,49.5)),((7.5,46.2),(8.3,50.4))]
BUTTONS, BUTTON_R = [(-20.3,63.2),(-19.4,55.1),(-11.8,47.1),(4.0,47.6)], 1.0
PAD_PATH = [ # f, z of pad underside, thickness
 (19.3,67.0,2.2),(17.6,68.7,2.5),(14.5,69.7,2.55),(9.0,70.2,2.5),(3.6,70.4,2.45),(-4,70.4,2.4),(-11.5,70.3,2.2),(-15.6,70.0,1.9),(-18.6,69.0,1.5)]
PAD_HW = 2.62
# --- back shell: matching (f,z) on rear edge and on front seam of the side panel, half width
BACK_REAR  = [(-22.6,43.9),(-23.25,47.6),(-23.9,51.6),(-24.7,56.7),(-26.3,65),(-28.2,74.5),(-30.4,84.5),(-32.1,91.8),(-32.85,94.8)]
BACK_FRONT = [(-18.6,44.2),(-17.0,48.6),(-16.7,51.8),(-17.0,57),(-18.4,66.5),(-21.6,75.3),(-24.0,83.7),(-25.6,91.2),(-26.8,94.6)]
BACK_HW    = [22.7,23.4,23.6,23.7,23.8,23.95,24.0,23.6,23.0]
BACK_BULGE, BACK_SAG, BACK_ARCH, BACK_CORNER_R = 0.8, 2.0, 1.3, 3.2
# --- upholstery guide curves (f,z): centre line, wing crest, stitched edge
LUMBAR = dict(
 centre=[(-19.0,46.5),(-15.2,48.5),(-13.6,53),(-12.9,60),(-13.6,67.5),(-16.0,73.5),(-19.6,77.6),(-22.4,79.2),(-24.8,80.2)],
 crest =[(-18.2,46.5),(-14.2,48.5),(-12.4,53),(-11.3,60),(-12.2,67.8),(-14.8,73.8),(-18.8,78.4),(-21.8,80.2),(-24.4,81.4)],
 edge  =[(-18.4,47.4),(-17.3,49.4),(-15.6,53.5),(-14.2,61),(-15.0,67),(-17.5,73),(-20.0,77.3),(-22.6,79.8),(-24.6,81.4)],
 tuck  =[(-18.6,47.4),(-18.0,49.4),(-17.2,53.5),(-17.6,61),(-18.8,67),(-21.0,73),(-22.6,77.3),(-23.8,80),(-24.8,81.6)],
 hw=[21.6,22.2,22.7,23.0,23.2,23.2,23.0,22.8,22.6], seam=[13.1,13.1,13.1,13.3,14.1,15.4,16.8,17.3,17.5])
HEADREST = dict(
 centre=[(-23.0,78.6),(-20.6,77.7),(-19.2,79.8),(-18.9,84.1),(-19.6,89.4),(-21.7,94.8),(-25.2,98.0),(-29.2,99.3),(-32.0,98.0),(-33.1,96.5),(-32.3,95.2)],
 crest =[(-22.6,80.9),(-20.2,79.8),(-18.6,81.3),(-18.0,85.0),(-18.6,89.6),(-20.7,94.0),(-24.2,96.6),(-28.4,97.3),(-31.5,96.5),(-32.8,95.3),(-32.0,94.2)],
 edge  =[(-23.6,80.9),(-22.4,80.2),(-21.7,81.8),(-21.5,85.0),(-22.4,89.8),(-24.6,93.7),(-27.6,95.6),(-30.0,96.1),(-32.0,95.7),(-32.9,95.0),(-32.2,94.0)],
 hw=[21.8,22.7,23.2,23.5,23.6,23.6,23.5,23.4,23.3,23.1,22.9], seam=[14.2,14.3,14.5,15.2,16.3,17.2,17.8,18.1,18.2,18.2,18.2])
SEAT = dict(
 centre=[(20.5,41.5),(23.6,40.7),(28.7,44.2),(30.05,47.3),(28.7,50.9),(24.4,53.8),(18.9,54.7),(14.2,53.9),(10.8,52.2),(7.8,53.1),(3.2,53.7),(-3.9,53.7),(-9.2,53.2),(-13.6,51.8),(-17.0,49.6)],
 crest =[(20.5,43.3),(23.8,42.3),(28.3,45.0),(29.6,47.8),(28.2,51.4),(23.9,54.0),(18.7,55.0),(13.8,54.3),(10.4,52.4),(7.4,54.0),(3.0,55.0),(-3.9,55.0),(-9.2,54.3),(-13.4,52.6),(-16.8,50.0)],
 edge  =[(20.0,43.6),(23.2,42.6),(26.7,45.9),(27.4,48.6),(26.1,51.5),(22.0,53.4),(17.6,53.8),(13.6,53.2),(10.2,51.4),(7.6,52.0),(2.9,52.7),(-3.7,52.8),(-9.8,52.0),(-13.6,50.8),(-16.6,49.4)],
 hw=[21.2,22.9,23.7,23.8,23.7,23.5,23.3,23.2,23.0,22.9,22.9,22.8,22.6,22.2,21.8], seam=[16.6,16.6,16.4,16.0,15.4,14.7,13.8,13.4,13.1,13.0,12.7,12.2,11.6,11.2,11.0])
# --- seat shell stations: f, side top z, side bottom z, half width
SEAT_SHELL = [(25.6,46.6,45.4,22.0),(25.3,48.0,44.4,22.6),(24.5,49.3,43.9,22.85),(23.0,50.2,43.6,23.0),(20.5,50.6,43.5,23.05),(17,50.6,43.4,23.05),(12,50.3,43.3,23.05),(4,50.0,43.1,23.05),
              (-6,49.8,42.6,23.0),(-14,49.2,42.2,22.9),(-17.8,48.6,41.9,22.7),(-18.7,48.4,41.95,22.5),(-19.15,48.2,42.1,22.15),(-19.35,47.9,42.35,21.7)]
SEAT_SAG = 2.5         # centre of the seat pan hangs lower than its sides

SEAM_DEPTH, SEAM_W = 0.42, 0.30
STITCH_LEN, STITCH_GAP, STITCH_R = 0.36, 0.16, 0.045

# ============================== HELPERS ==============================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = np.random.default_rng(7)
V = lambda *a: np.array(a, float)
def catmull(pts, t):
    """Catmull-Rom through pts, t in control-index units."""
    p = np.asarray(pts, float); p = p[:, None] if p.ndim == 1 else p
    e = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]])
    t = np.clip(np.asarray(t, float), 0, len(p)-1-1e-9); i = t.astype(int); u = (t-i)[:, None]
    a, b, c, d = e[i], e[i+1], e[i+2], e[i+3]
    return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3)
def even_t(pts, n):
    t = np.linspace(0, len(pts)-1, 1500); p = catmull(pts, t)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.interp(np.linspace(0, s[-1], n), s, t)
def smooth(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

COLL = {}
def add_object(name, verts, faces, mat, uv=None, part='Chair', sharp=35, bevel=0, bseg=3):
    """verts in (x,f,z) cm; uv per vertex in cm (or None = box projection)."""
    verts = np.asarray(verts, float)
    me = bpy.data.meshes.new(name)
    me.from_pydata((np.c_[verts[:, 0], -verts[:, 1], verts[:, 2]]*.01).tolist(), [], [list(map(int, f)) for f in faces])
    bm = bmesh.new(); bm.from_mesh(me)
    if uv is not None:
        l = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            for lp in f.loops: lp[l].uv = uv[lp.vert.index]/8.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(30)]
        bmesh.ops.bevel(bm, geom=es, offset=bevel*.01, segments=bseg, profile=.5, affect='EDGES', clamp_overlap=True)
    if uv is None:
        l = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            k = int(np.argmax(np.abs(f.normal)))
            for lp in f.loops:
                c = lp.vert.co*12.5
                lp[l].uv = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[k]
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp): e.smooth = False
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    if part not in COLL:
        COLL[part] = bpy.data.collections.new(part); scene.collection.children.link(COLL[part])
    COLL[part].objects.link(ob)
    return ob

def grid_faces(n, m, close_n=False):
    f = []
    for i in range(n if close_n else n-1):
        a = i*m; b = ((i+1) % n)*m
        f += [(a+j, b+j, b+j+1, a+j+1) for j in range(m-1)]
    return f
def grid_uv(P):
    n, m, _ = P.shape
    u = np.cumsum(np.r_[np.zeros((1, m)), np.linalg.norm(np.diff(P, axis=0), axis=2)], 0)
    v = np.cumsum(np.c_[np.zeros((n, 1)), np.linalg.norm(np.diff(P, axis=1), axis=2)], 1)
    u = u-u[n//2]; v = np.repeat(v.mean(0)[None], n, 0)
    return np.stack([u, v], 2).reshape(-1, 2)
def loft(name, S, mat, part, sharp=35, caps=True):
    """S: (stations, ring points, 3) closed rings."""
    S = np.asarray(S, float); m, n, _ = S.shape
    ring = np.concatenate([S, S[:, :1]], 1)              # duplicated uv seam column
    P = ring.transpose(1, 0, 2); uv = grid_uv(P)
    verts = P.reshape(-1, 3); faces = grid_faces(n+1, m)
    me_v = verts; 
    if caps:
        k = len(verts)
        for s in (0, m-1):
            base = len(me_v); me_v = np.vstack([me_v, S[s]]); 
            c = unit(np.ptp(S[s], axis=0)[None])[0]; ax = np.argsort(-np.ptp(S[s], axis=0))[:2]
            uv = np.vstack([uv, S[s][:, ax]]); faces.append(tuple(range(base, base+n)))
    ob = add_object(name, me_v, faces, mat, uv, part, sharp)
    bm = bmesh.new(); bm.from_mesh(ob.data)              # weld the seam, uv stays per loop
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp))
    bm.to_mesh(ob.data); bm.free(); return ob

def rrect(corners, r, seg=4):
    """Rounded polygon in 2-D from corner list."""
    c = np.asarray(corners, float); out = []
    for i in range(len(c)):
        p, a, b = c[i], c[i-1]-c[i], c[(i+1) % len(c)]-c[i]
        ra = min(r, .48*np.linalg.norm(a)); rb = min(r, .48*np.linalg.norm(b))
        A, B = p+unit(a)*ra, p+unit(b)*rb
        for t in np.linspace(0, 1, seg+1): out.append((1-t)**2*A+2*t*(1-t)*p+t*t*B)
    return np.array(out)

def revolve(name, prof, mat, part, origin=(0, 0, 0), axis=(0, 0, 1), n=48, sharp=35, ribs=None):
    """prof: list of (r, h) along axis."""
    ax = unit(V(*axis)); t = V(1, 0, 0) if abs(ax[0]) < .9 else V(0, 1, 0)
    e1 = unit(np.cross(ax, t)); e2 = np.cross(ax, e1)
    if ribs: n = ribs[0]*4
    S = []
    for r, h in prof:
        a = np.arange(n)/n*2*np.pi; rr = np.full(n, float(r))
        if ribs and ribs[1] <= h <= ribs[2]: rr = r-ribs[3]*np.array([0, 0, 1, 1])[np.arange(n) % 4]
        S.append(V(*origin)+ax*h+np.outer(rr*np.cos(a), e1)+np.outer(rr*np.sin(a), e2))
    return loft(name, S, mat, part, sharp)

def tube(name, path, r, mat, part, n=12, sub=8):
    p = catmull(path, np.linspace(0, len(path)-1, (len(path)-1)*sub+1))
    T = unit(np.gradient(p, axis=0)); N = unit(np.cross(T[0], V(.3, .5, .8))); S = []
    for q, t in zip(p, T):
        N = unit(N-t*(N@t)); B = np.cross(t, N); a = np.arange(n)/n*2*np.pi
        S.append(q+r*(np.outer(np.cos(a), N)+np.outer(np.sin(a), B)))
    return loft(name, S, mat, part)

STITCHES, ZIP = [], []
def stitch(P, N, off=0.0):
    """Record thread dashes along polyline P with surface normals N."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    c = np.arange(.3, s[-1]-.3, STITCH_LEN+STITCH_GAP)
    f = lambda q, A: np.stack([np.interp(q, s, A[:, k]) for k in range(3)], 1)
    a, b, n = f(c, P), f(c+STITCH_LEN, P), unit(f(c+STITCH_LEN/2, np.asarray(N, float)))
    STITCHES.append((a+n*off, b+n*off, n))
def dashes(name, items, r, mat, part, flat=1.0):
    vs, fs = [], []; k = 6
    for A, B, N in items:
        for a, b, n in zip(A, B, N):
            t = unit(b-a); s = np.cross(t, n); base = len(vs)
            for q, w, h in ((a, .45, -.6), (a+(b-a)*.22, 1, .45), (b-(b-a)*.22, 1, .45), (b, .45, -.6)):
                for j in range(k):
                    g = j/k*2*np.pi; vs.append(q+n*r*h+r*w*(np.cos(g)*s*flat+np.sin(g)*n))
            for i in range(3): fs += [(base+i*k+j, base+i*k+(j+1) % k, base+(i+1)*k+(j+1) % k, base+(i+1)*k+j) for j in range(k)]
            fs += [tuple(base+j for j in range(k))[::-1], tuple(base+3*k+j for j in range(k))]
    return add_object(name, vs, fs, mat, None, part, 80)

# ============================== MATERIALS (procedural textures) ==============================
def cells(n, cell, seed, stretch=1.0):
    """Tileable Voronoi F1, F2 distances, n px, cell cells per side."""
    r = np.random.default_rng(seed); J = r.random((cell, cell, 2))
    y, x = np.mgrid[0:n, 0:n]/n*cell; ix, iy = x.astype(int), y.astype(int)
    f1 = np.full((n, n), 9.); f2 = f1.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            cx, cy = ix+dx, iy+dy; j = J[cy % cell, cx % cell]
            d = np.hypot(cx+j[..., 0]-x, (cy+j[..., 1]-y)*stretch)
            f2 = np.where(d < f1, f1, np.minimum(f2, d)); f1 = np.minimum(f1, d)
    return f1, f2
def fnoise(n, lo, hi, seed, p=1.0):
    r = np.random.default_rng(seed); F = np.fft.fft2(r.standard_normal((n, n)))
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n, np.fft.fftfreq(n)*n))
    w = np.where((k >= lo) & (k <= hi), 1/np.maximum(k, 1)**p, 0); a = np.real(np.fft.ifft2(F*w)); return a/a.std()
def image(name, arr, color):
    n = arr.shape[0]; im = bpy.data.images.new(name, n, n, alpha=False)
    if not color: im.colorspace_settings.name = 'Non-Color'
    px = np.ones((n, n, 4), np.float32); px[..., :3] = arr if arr.ndim == 3 else arr[..., None]
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def normal_from(h, strength):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*strength; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*strength
    return unit(np.stack([-dx, -dy, np.ones_like(h)], 2))*.5+.5
def material(name, color, rough, metal=0, nrm=None, rgh=None, spec=.5, nstr=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    m.use_backface_culling = False
    if nrm:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = nrm; q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nstr
        nt.links.new(t.outputs['Color'], q.inputs['Color']); nt.links.new(q.outputs['Normal'], b.inputs['Normal'])
    if rgh:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = rgh; s = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(t.outputs['Color'], s.inputs['Color']); nt.links.new(s.outputs['Green'], b.inputs['Roughness'])
    return m
TX = 1024
f1, f2 = cells(TX, 72, 3); g1, g2 = cells(TX, 30, 4)
leather_h = smooth((f2-f1)/.35)*.7+.3*(1-f1)+.25*smooth((g2-g1)/.12)+.12*fnoise(TX, 2, 14, 5)
leather_n = image('leather_normal', normal_from(leather_h, .95), False)
leather_r = image('leather_rough', np.clip(.47-.06*(smooth((f2-f1)/.3)-.5)+.012*fnoise(TX, 2, 30, 6), 0, 1), False)
plastic_h = fnoise(TX, 50, 190, 8, .4)
plastic_n = image('plastic_normal', normal_from(plastic_h, .13), False)
plastic_r = image('plastic_rough', np.clip(.52+.03*fnoise(TX, 20, 200, 9, .3), 0, 1), False)
wv = np.sin(np.arange(512)/512*2*np.pi*64)
fabric_n = image('fabric_normal', normal_from(np.maximum.outer(wv, wv)*.5+.3*fnoise(512, 20, 120, 2), .5), False)
LEATHER = material('Black bonded leather', (.0095, .0095, .0106), .47, 0, leather_n, leather_r)
PLASTIC = material('Black textured nylon', (.0100, .0097, .0095), .52, 0, plastic_n, plastic_r)
SMOOTHP = material('Black smooth plastic', (.0095, .0095, .0098), .42)
WHEEL   = material('Caster wheel nylon', (.012, .012, .0125), .5, 0, plastic_n)
STEEL_B = material('Black painted steel', (.009, .009, .0095), .28)
CHROME  = material('Chromed steel', (.62, .62, .64), .18, 1)
THREAD  = material('Black thread', (.010, .010, .011), .7)
FABRIC  = material('Black underside cloth', (.010, .010, .010), .9, 0, fabric_n)
ZIPPER  = material('Black zip', (.012, .012, .012), .4)

# ============================== UPHOLSTERY ==============================
def quilt(name, G, nv, gusset, rim=.8, cross=None, tuck=None, fold=None, seam_a=SEAM_DEPTH, wrinkle=.08, stitch_rows=(), seed=1, puff=.22, part='Upholstery'):
    """Stuffed leather panel. G: guide curves. gusset: rows (t edge->tuck, x inset).
    cross: control index of a transverse seam."""
    T = even_t(G['centre'], nv)
    if cross is not None: T[np.argmin(abs(T-cross))] = cross
    C, K, E = (catmull(G[k], T) for k in ('centre', 'crest', 'edge'))
    U = catmull(G['tuck'], T) if tuck is None else tuck(E, T)
    W, X = catmull(G['hw'], T)[:, 0], catmull(G['seam'], T)[:, 0]
    a = np.linspace(0, 1, 23); b = np.linspace(0, 1, 19); c = np.linspace(0, 1, 7)
    s1 = np.sin(a*np.pi/2)**.8                           # clusters towards the panel seam
    s2 = .5-.5*np.cos(b*np.pi); s2 = .5*s2+.5*np.sin(b*np.pi/2)
    rows, seams = [], []
    for s in s1: rows.append((X*s, X-X*s, 'c'))
    for s in s2[1:]: rows.append((X+(W-rim-X)*s, (W-rim-X)*s, 'w'))
    i_rim = len(rows)-1
    for s in c[1:]: rows.append((W-rim+rim*np.sin(s*np.pi/2), None, 'r'))
    P = []
    for x, d, _ in rows:
        kc = W*.86; wk = (np.clip(x/kc, 0, 1)**2.2)[:, None]
        q = np.clip((x-kc)/(W-kc), 0, 1); we = (1-np.sqrt(np.maximum(0, 1-q**2)))[:, None]
        fz = (C*(1-wk)+K*wk)*(1-we)+E*we
        P.append(np.c_[x, fz])
    P = np.array(P)
    # outward normals of the half panel
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = unit(np.cross(du, dv))
    if N[3, nv//2, 1]*1+N[3, nv//2, 2] < 0: N = -N
    xr = np.array([r[0] for r in rows]); d = np.abs(xr-X[None])
    D = -seam_a*np.exp(-d/SEAM_W)
    D += puff*np.where(xr < X, 1-(xr/X)**4, 0)
    dr = np.abs(xr-(W-rim)[None]); D += -.16*np.exp(-dr/.16)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    if cross is not None:
        dc = np.abs(arc-np.interp(cross, T, arc)); D += -.55*np.exp(-dc/.7)[None]*(1-smooth((xr-(W-rim*1.5))/rim))
    # both halves, with asymmetric soft wrinkles
    r = np.random.default_rng(seed); waves = [(r.uniform(.12, .5), r.uniform(.10, .45), r.uniform(0, 6.28), r.uniform(-1, 1)) for _ in range(12)]
    def half(sg):
        w = sum(np.sin(kx*sg*xr+kv*arc[None]*(1 if am > 0 else -1)+ph)*am for kx, kv, ph, am in waves)/2.4
        pk = np.sin(arc[None]*5.3+1.3*np.sin(arc[None]*1.7+sg))*np.exp(-dr/.7)*.013+np.sin(arc[None]*2.3+2*np.sin(arc[None]*.83))*np.exp(-dr/.8)*.02+np.sin(arc[None]*3.1+sg)*np.exp(-d/1.1)*.03
        Q = P+N*(D+w*wrinkle*np.clip(d/2, .3, 1)+pk)[..., None]
        edge = Q[-1]; rows2 = []
        wf = np.zeros(nv) if fold is None else fold(T)       # 1 = plain inward fold, 0 = boxed gusset
        for k, (t, inset) in enumerate(gusset):
            if fold is not None: inset = inset*(1-wf)+FOLD[k]*wf
            fz = E*(1-t)+U*t; rows2.append(np.c_[W-inset, fz+(edge[:, 1:]-E)*(1-t)])
        Q = np.concatenate([Q, np.array(rows2)]) if rows2 else Q
        return Q*V(sg, 1, 1)
    R, L = half(1), half(-1)
    full = np.concatenate([L[:0:-1], R]); n = len(full)
    ob = add_object(name, full.reshape(-1, 3), grid_faces(n, nv), LEATHER, grid_uv(full), part, 180)
    dU, dV = np.gradient(full, axis=0), np.gradient(full, axis=1); NN = unit(np.cross(dU, dV))
    if NN[n//2, nv//2, 1]+NN[n//2, nv//2, 2] < 0: NN = -NN
    mid = n//2; vis = slice(int(nv*.03), int(nv*.97))
    for idx in (i_rim,)+tuple(len(rows)-1+s for s in stitch_rows):
        v0 = vis if fold is None or idx == i_rim else slice(int(np.argmax(fold(T) < .02)), int(nv*.97))
        for i in (mid+idx, mid-idx): stitch(full[i, v0], NN[i, v0], .02)
    return full, NN

GUSSET = [(.05,.04),(.14,.10),(.26,.10),(.36,.13),(.42,.38),(.48,.16),(.62,.14),(.74,.22),(.82,.75),(1.0,1.5)]
quilt('Lumbar cushion', LUMBAR, 110, GUSSET, rim=.75, stitch_rows=(4, 7), seed=3)
FOLD = [.12, .40, .80, 1.15, 1.40, 1.55, 1.60, 1.62, 1.70, 2.2]
OVER = [(.04,.06),(.10,.30),(.18,.75),(.30,1.3),(.50,1.8),(.75,2.2),(1.0,2.8)]
def head_tuck(E, T):
    d = unit(np.stack([np.interp(T, [0, 4, 6, 8, 10], [-1, -1, -.5, .15, .3]), np.interp(T, [0, 4, 6, 8, 10], [-.5, -.5, -1, -1, -1])], 1))
    fall = np.interp(T, [0, 1, 2, 5, 8, 10], [.8, 1.8, 3.4, 3.4, 2.6, 1.2])[:, None]; return E+d*fall
quilt('Headrest cushion', HEADREST, 130, OVER, rim=.8, tuck=head_tuck, seed=5, puff=.3, seam_a=.5)
def seat_tuck(E, T):
    # over the front roll the leather folds inwards, over the rear cushion a boxed gusset drops to the shell
    c = V(15.5, 48.5)[None]; front = unit(c-E)*5.0; w = smooth((T-7.3)/1.2)[:, None]
    return (E+front)*(1-w)+np.c_[E[:, 0], np.interp(E[:, 0], [-17, 10], [48.6, 49.8])]*w
quilt('Seat cushion', SEAT, 170, [(.05,.04),(.14,.12),(.28,.14),(.40,.18),(.47,.45),(.53,.2),(.66,.2),(.76,.28),(.84,.7),(1.0,1.6)],
      rim=.75, cross=8, fold=lambda T: 1-smooth((T-7.4)/.9), tuck=seat_tuck, stitch_rows=(4, 7), seed=11)

# --- back shell (rear panel + side panels)
def back_shell():
    T = np.linspace(0, len(BACK_REAR)-1, 80); T = np.r_[T[0], T[0]+.015, T[0]+.05, T[1:4]*.0+[.13, .23, .34], np.linspace(.46, T[-2], 74), T[-1]-.04, T[-1]]; T.sort()
    R, F, W = catmull(BACK_REAR, T), catmull(BACK_FRONT, T), catmull(BACK_HW, T)[:, 0]; v = T/T[-1]
    c = np.clip(1-(R[:, 1]-R[0, 1])/BACK_CORNER_R, 0, 1); W = W-BACK_CORNER_R*(1-np.sqrt(1-c*c))   # rounded lower corners
    S = []
    for r, f, w, t in zip(R, F, W, v):
        e = min(1, .55+.45*math.sqrt(max(0, 1-(1-min(1, (t)/.012))**2))) if t < .012 else 1
        wr = w-1.15; pts = []
        for s in np.linspace(0, 1, 26): pts.append((wr*s, -BACK_BULGE*(1-s**3)))      # rear panel, bulged
        pts += [(wr+.10, .10), (wr+.16, .22), (wr+.26, .30)]                          # seam groove
        for s in np.linspace(.06, .94, 14): pts.append((w-1.0+1.0*math.sin(s*math.pi)**.6, s*1.0+10))
        pts += [(w-1.05, 11.0), (w-1.4, 11.12), (w-4, 11.2)]
        pts += [(0, 11.2)]
        ring = []
        dir_ = f-r
        for x, q in pts:
            q2 = q if q < 5 else None
            fr = (q/np.linalg.norm(dir_) if q < 5 else (.05+.95*(q-10)))
            p = r+dir_*fr; z = p[1]-BACK_SAG*(1-(x/w)**2)*max(0, 1-t*3)**1.5+BACK_ARCH*(1-(x/w)**2)*t**6
            ring.append((x, p[0], z))
        ring = np.array(ring); mir = ring[-2:0:-1]*V(-1, 1, 1)
        full = np.vstack([ring, mir]); c = full.mean(0); S.append(c+(full-c)*e)
    S = np.array(S); loft('Back shell', S, LEATHER, 'Upholstery', 60)
    n = S.shape[1]; k = 27; ctr = S.mean(1, keepdims=True)
    out = np.zeros_like(S); out[..., 1] = -1
    for sg, i in ((1, k-3), (-1, n-(k-3))):                       # stitch next to rear seam
        stitch(S[24:-2, i], out[24:-2, i], .015)
    j = 26+3+13
    for i, sg in ((j, 1), (n-j, -1)): stitch(S[12:-2, i], np.repeat(V(sg, 0, 0)[None], len(S)-14, 0), .0)
    # zip runs up both sides from the bottom edge
    side = [S[t, k] for t in range(20, 2, -1)]; 
    zi = 6; half = [S[2, i] for i in range(k, -1, -1)]
    pth = np.array(side+half); 
    return pth, S
ZP, BS = back_shell()
def zip_path(P):
    P = np.vstack([P, (P*V(-1, 1, 1))[-2::-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.arange(0, s[-1], .17); p = np.stack([np.interp(q, s, P[:, k]) for k in range(3)], 1)
    for _ in range(12): p[1:-1] = (p[:-2]+2*p[1:-1]+p[2:])/4
    t = unit(np.gradient(p, axis=0)); c = V(0, -17, 56)
    n = unit(np.c_[np.sign(p[:, 0])*smooth((np.abs(p[:, 0])-20.5)/2)*.6, -np.ones(len(p)), -.35*smooth(1-np.abs(t[:, 2]))])
    n = unit(n-t*(n*t).sum(1, keepdims=True)); return p, t, n
p, t, n = zip_path(ZP); s = np.cross(t, n)
# tape
tape = np.stack([p-s*.42-n*.05, p-s*.38+n*.05, p-s*.18+n*.09, p+s*.18+n*.09, p+s*.38+n*.05, p+s*.42-n*.05])
add_object('Zip tape', tape.reshape(-1, 3), grid_faces(6, len(p)), FABRIC, grid_uv(tape), 'Upholstery', 60)
dashes('Zip teeth', [(p-s*.15+n*.10, p+s*.15+n*.10, n)], .065, ZIPPER, 'Upholstery', 1.0)
m = len(p)//2
for o in (-7, 7):
    a = p[m+o]; T_, S_, N_ = t[m], s[m], n[m]
    vs = [a+T_*x*.45+S_*y*.33+N_*z for z in (.02, .30) for x, y in ((-1, -.7), (-.4, -1), (1, -.6), (1, .6), (-.4, 1), (-1, .7))]
    add_object('Zip slider', vs, [tuple(range(6)), tuple(range(6, 12))]+[(i, (i+1) % 6, 6+(i+1) % 6, 6+i) for i in range(6)], ZIPPER, None, 'Upholstery', 35, .06, 2)

# --- seat shell
def seat_shell():
    A = np.array(SEAT_SHELL); T = np.linspace(0, len(A)-1, 90); Q = catmull(A, T); S, B = [], []
    for f, zt, zb, w in Q:
        pts = [(x*(w-1.0), zt+.15) for x in np.linspace(0, 1, 12)]
        for s in np.linspace(0, 1, 16): pts.append((w-.75+.75*math.sin((.06+.88*s)*math.pi)**.6, zt-(zt-zb)*s))
        sag = lambda x: SEAT_SAG*(1-abs(x/w)**2.6)
        pts += [(x*(w-.8), zb-sag(x*(w-.8))) for x in np.linspace(1, 0, 26)]
        r = np.array([(x, f, z) for x, z in pts]); S.append(np.vstack([r, r[-2:0:-1]*V(-1, 1, 1)])); B.append(r[27:])
    S = np.array(S); loft('Seat shell', S, LEATHER, 'Upholstery', 60)
    n = S.shape[1]
    for i, sg in ((13, 1), (n-13, -1)): stitch(S[2:-6, i], np.repeat(V(sg, 0, .4)[None], len(S)-8, 0), .0)
    # underside cloth with a slightly wavy hem
    B = np.array(B); ed = []
    for k, r in enumerate(B):
        f = r[0, 1]; q = np.linspace(-1, 1, 61); w = r[0, 0]+.62-.5*smooth((-f-16)/2.5)
        z = np.interp(np.abs(q)*w, r[::-1, 0], r[::-1, 2])-.20-.09*np.abs(q)**10*(1+np.sin(f*1.15+2*np.sign(q))*np.sin(f*.37))
        fo = f*(1.0)+.0; ed.append(np.c_[q*w, np.full(61, fo), z])
    ed = np.array([e_ for e_ in ed if e_[0, 1] < 22.4])[:-1]; add_object('Seat underside cloth', ed.transpose(1, 0, 2).reshape(-1, 3), grid_faces(61, len(ed)), FABRIC, grid_uv(ed.transpose(1, 0, 2)), 'Upholstery', 60)
    # vertical rear corner seams
    for sg in (1, -1):
        z = np.linspace(41.6, 47.5, 20); stitch(np.c_[np.full(20, sg*21.3), np.interp(z, [41.6, 43, 47.5], [-19.33, -19.37, -19.37]), z], np.repeat(V(0, -1, 0)[None], 20, 0), .02)
seat_shell()

# ============================== ARM RESTS ==============================
def pair_loft(name, pairs, xi, xo, r, n, sg, mat):
    k = len(pairs); O = [p[0] for p in pairs]; I = [p[1] for p in pairs]; T = even_t((np.array(O)+np.array(I))/2, n)
    O, I = catmull(O, T), catmull(I, T); XO = catmull(xo, T)[:, 0] if np.ndim(xo) else np.full(n, xo)
    S = []
    for j, (o, i, x) in enumerate(zip(O, I, XO)):
        x = min(x, WIDTH/2); h = np.linalg.norm(o-i); e = min(j, n-1-j); g = (.28, .1, .02)[e] if e < 3 else 0
        sec = rrect([(xi+g, g/h), (x-g, g/h), (x-g, 1-g/h), (xi+g, 1-g/h)], 1, 1)*0
        sc = V(1, h); q = rrect([V(xi+g, g), V(x-g, g), V(x-g, h-g), V(xi+g, h-g)], r, 5)
        S.append([(sg*a, *(o+(i-o)*(b/h))) for a, b in q])
    return loft(name, S, mat, 'Arm rests', 50)
def arm_pad(sg):
    A = np.array(PAD_PATH); T = even_t(A[:, :2], 64); Q = catmull(A, T); P = Q[:, :2]; th = Q[:, 2]
    t = unit(np.gradient(P, axis=0)); n = np.c_[t[:, 1], -t[:, 0]]*1; n = n*np.sign(n[32, 1])
    s = np.linspace(0, 1, 64); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    d = np.minimum(s, 1-s)*L; ew = np.sqrt(np.clip(1-(1-np.clip(d/2.4, 0, 1))**2, .03, 1)); xc = (ARM_XI+ARM_XO)/2-.02
    S = []
    for p, u, h, e in zip(P, n, th, ew):
        hw = PAD_HW*(.55+.45*e); hh = h*(.35+.65*e); a = np.linspace(0, np.pi, 21)
        ring = [(xc+hw*np.sign(np.cos(q))*abs(np.cos(q))**.62, hh*(.22+.78*np.sin(q)**.75)) for q in a]
        ring += [(xc-hw*.97, .08*hh), (xc-hw*.88, -.06), (xc+hw*.88, -.06), (xc+hw*.97, .08*hh)]
        S.append([(sg*x, *(p+u*y)) for x, y in ring])
    loft('Arm pad', S, LEATHER, 'Arm rests', 60)
for sg in (1, -1):
    pair_loft('Arm frame', ARM_PAIRS, ARM_XI, [p[2] for p in ARM_PAIRS], .42, 110, sg, PLASTIC)
    pair_loft('Arm bracket', PLATE_PAIRS, PLATE_X[0], PLATE_X[1], .28, 60, sg, PLASTIC)
    arm_pad(sg)
    for f, z in BUTTONS:
        revolve('Bracket plug', [(BUTTON_R+.28, -.2), (BUTTON_R+.26, .04), (BUTTON_R+.1, .06), (BUTTON_R+.03, .02), (BUTTON_R, .2), (BUTTON_R-.12, .31), (BUTTON_R*.5, .37), (.05, .39)],
                SMOOTHP, 'Arm rests', (sg*PLATE_X[1], f, z), (sg, 0, 0), 32)

# ============================== MECHANISM ==============================
def prism(name, poly, x0, x1, mat, part, bevel):
    k = len(poly); vs = [(x0, *p) for p in poly]+[(x1, *p) for p in poly]
    return add_object(name, vs, [tuple(range(k)), tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], mat, None, part, 35, bevel, 3)
side = [(9.8,40.7),(9.6,39.8),(8.6,39.4),(6.9,38.9),(6.1,38.1),(5.7,37.0),(5.0,36.4),(4.0,36.1),(-3.2,35.8),(-3.8,36.2),(-4.0,37.4),(-4.7,38.4),(-6.0,39.1),(-8.4,39.3),(-9.4,39.8),(-10.0,40.7)]
for sg in (1, -1):
    prism('Mechanism cheek', side, sg*(MECH_X-.25), sg*MECH_X, STEEL_B, 'Mechanism', .06)
    for f, z in ((2.2, 37.9), (-2.1, 37.9)):
        revolve('Pivot bolt', [(.62, -.1), (.62, .12), (.5, .2), (.32, .2), (.30, .05), (.02, .05)], STEEL_B, 'Mechanism', (sg*MECH_X, f, z), (sg, 0, 0), 24)
    for f in (11.6, -11.4):
        revolve('Seat screw', [(.62, 0), (.62, .22), (.45, .42), (.05, .45)], STEEL_B, 'Mechanism', (sg*7.5, f, 40.75), (0, 0, -1), 20)
S = []
for f, g in ((5.6, .5), (5.4, .15), (5.0, 0), (-3.2, 0), (-3.7, .15), (-3.9, .5)):
    b = MECH_BOX_X-g; S.append([(x, f, z) for x, z in rrect([(-b, 40.9), (b, 40.9), (b, 35.9+g), (-b, 35.9+g)], .9, 6)])
loft('Mechanism housing', S, STEEL_B, 'Mechanism', 40)
revolve('Gas lift cone', [(2.9, 36.3), (2.75, 35.7), (2.2, 35.1), (1.85, 34.6), (1.85, 34.45), (1.95, 34.4), (1.95, 33.55), (1.8, 33.45), (1.2, 33.45)], STEEL_B, 'Mechanism')
# tension knob
kt, km, kb = (V(KNOB['x'], *KNOB[k]) for k in ('top', 'mid', 'bot')); ax = unit(kb-km); Lk = np.linalg.norm(kb-km); r = KNOB['r']; sr = KNOB['shaft_r']
prism('Tension arm', [(9.7,40.6),(9.9,39.2),(9.0,38.4),(5.0,37.6),(5.0,40.6)], -2.2, 2.2, STEEL_B, 'Mechanism', .3)
revolve('Tension shaft', [(sr*.9, -5.0), (sr, -4.8), (sr, .4)], SMOOTHP, 'Mechanism', km, ax, 40)
revolve('Tension knob', [(sr+.05, -.02), (r-.25, 0), (r-.05, .1), (r, .3), (r, .5), (r, .52), (r-.03, Lk-.5), (r-.03, Lk-.48), (r-.1, Lk-.2), (r-.35, Lk), (r-.8, Lk+.02), (r-.9, Lk-.2), (.1, Lk-.2)],
        SMOOTHP, 'Mechanism', km, ax, ribs=(KNOB['ribs'], .52, Lk-.5, .13), sharp=30)
# height lever
lx, lf, lz = LEVER_X, LEVER_F, LEVER_Z
tube('Lever rod', [(-4.0, lf, lz), (-10, lf, lz+.05), (lx+3, lf, lz+.1), (lx+1.2, lf, lz+.08), (lx+.35, lf, lz-.35), (lx, lf-.05, lz-1.3), (lx-.25, lf-.3, lz-3), (lx-.45, lf-.6, lz-5.2)], .29, STEEL_B, 'Mechanism')
PADDLE = [(33.9,-.50,-.55,.62,.55),(33.6,-.50,-.6,.92,.72),(33.0,-.50,-.65,.88,.68),(32.0,-.55,-.8,.74,.56),(31.0,-.8,-1.1,.82,.5),(30.0,-1.0,-1.5,.98,.5),(29.0,-.95,-1.95,1.12,.5),(28.0,-.65,-2.3,1.38,.48),(27.1,-.45,-2.5,1.62,.48),(26.4,-.45,-2.5,1.55,.48),(25.95,-.5,-2.42,1.15,.42),(25.75,-.5,-2.38,.6,.3)]
S = []
for q in catmull(PADDLE, np.linspace(0, len(PADDLE)-1, 56)):
    a = np.arange(28)/28*2*np.pi; c, s_ = np.cos(a), np.sin(a)
    S.append(np.c_[lx+q[1]+q[3]*np.sign(c)*abs(c)**.8, lf+q[2]+q[4]*np.sign(s_)*abs(s_)**.8, np.full(28, q[0])])
S = np.array(S); dimple = np.exp(-(((S[..., 0]-(lx-.5))/.85)**2+((S[..., 2]-27.1)/.75)**2)**2); S[..., 1] += .22*dimple*(S[..., 1] < lf-2.45)
loft('Lever paddle', S, SMOOTHP, 'Mechanism', 50)

# ============================== COLUMN ==============================
revolve('Gas lift rod', [(ROD_R, 30.5), (ROD_R, ROD_TOP)], CHROME, 'Column', n=48)
for nm, q, lip in (('Lower sleeve', SLEEVE1, .10), ('Upper sleeve', SLEEVE2, .06)):
    a, b, z0, z1 = q['r0'], q['r1'], q['z0'], q['z1']
    revolve(nm, [(a-.06, z0), (a, z0+.08), (b+lip*.2, z1-.7), (b+lip, z1-.62), (b+lip, z1-.1), (b+lip-.1, z1), (b-.32, z1), (b-.36, z1-.12), (b-.5, z1-.35), (1.0, z1-.4)], PLASTIC, 'Column', n=64)

# ============================== BASE ==============================
revolve('Base hub', [(3.0, 4.7), (HUB[0][0]-.3, 4.75)]+HUB+[(3.6, 12.3), (3.0, 12.3)], PLASTIC, 'Base', n=64)
revolve('Column foot', [(1.5, 3.9), (1.65, 4.0), (1.65, 5.0)], SMOOTHP, 'Base', n=32)
lerp = lambda ab, t: ab[0]+(ab[1]-ab[0])*t
for i in range(N_LEGS):
    az = math.radians(LEG_AZ0+360/N_LEGS*i); d = V(math.sin(az), math.cos(az), 0); s = V(math.cos(az), -math.sin(az), 0)
    rs = np.r_[np.linspace(2.0, 9, 16), np.linspace(10.5, LEG_R-2.0, 12), LEG_R-2.0+2.0*np.sin(np.linspace(.12, 1, 10)*np.pi/2)]; S = []
    for r in rs:
        t = (r-3)/(LEG_R-3); fl = 1.5*math.exp(-max(0, r-3.4)/1.5); q = max(0, (r-(LEG_R-2.0))/2.0); e = math.sqrt(max(0, 1-q*q))
        zt, zb = lerp(LEG_TOP, t)-1.35*(1-e)+.45*fl*.5, lerp(LEG_BOT, t); k = .42+.58*e
        ht, hb = (lerp(LEG_HW_TOP, t)+fl*.5)*k, (lerp(LEG_HW_BOT, t)+fl*.8)*k
        S.append([V(0, 0, z)+d*r+s*x for x, z in rrect([(-hb, zb), (hb, zb), (ht, zt), (-ht, zt)], .75, 6)])
    loft('Base leg', S, PLASTIC, 'Base', 50)
    # caster
    st = d*STEM_R; h = math.radians(CASTER_HEADING[i]); u = V(math.sin(h), math.cos(h), 0); w = V(math.cos(h), -math.sin(h), 0); wr = WHEEL_D/2; ax = st+u*CASTER_OFF+V(0, 0, wr)
    revolve('Caster stem', [(1.35, 5.2), (1.35, 5.75)], STEEL_B, 'Casters', st, n=28)
    revolve('Caster hood', [(1.2, 1.9), (1.72, 2.0), (1.8, 2.2), (1.86, 4.9), (1.78, 5.2), (1.55, 5.35), (.5, 5.36)], SMOOTHP, 'Casters', st, n=36)
    # fender: arc over the wheels, between them
    arc = [(wr+.32)*V(math.cos(a), math.sin(a)) for a in np.radians(np.linspace(20, 205, 26))]+[1.5*V(math.cos(a), math.sin(a)) for a in np.radians(np.linspace(205, 20, 10))]
    k = len(arc); hw = WHEEL_GAP/2-.06
    vs = [ax+u*a+V(0, 0, min(b, 5.33-wr))+w*x for x in (-hw, hw) for a, b in arc]
    add_object('Caster fender', vs, [tuple(range(k)), tuple(range(k, 2*k))]+[(j, (j+1) % k, k+(j+1) % k, k+j) for j in range(k)], SMOOTHP, None, 'Casters', 35, .08, 2)
    revolve('Caster axle', [(.5, -WHEEL_GAP/2-.3), (.5, WHEEL_GAP/2+.3)], STEEL_B, 'Casters', ax, w, 16)
    for sg in (1, -1):
        revolve('Caster wheel', [(.4, .1), (wr-.7, .1), (wr-.6, 0), (wr-.12, 0), (wr, .12), (wr, WHEEL_W*.52), (wr-.10, WHEEL_W*.60), (wr-.14, WHEEL_W*.62), (wr-.14, WHEEL_W*.66), (wr-.22, WHEEL_W*.76), (wr*.75, WHEEL_W*.90), (wr*.45, WHEEL_W*.98), (.05, WHEEL_W)],
                WHEEL, 'Casters', ax+w*sg*WHEEL_GAP/2, w*sg, 44)

dashes('Seam stitching', STITCHES, STITCH_R, THREAD, 'Upholstery')

# ============================== CHECK + EXPORT ==============================
def envelope():
    c = np.concatenate([np.array([v.co for v in ob.data.vertices]) for ob in scene.objects if ob.type == 'MESH'])*100
    return c.min(0), c.max(0)
lo, hi = envelope(); fit = V(WIDTH, DEPTH, HEIGHT)/(hi-lo); print('envelope fit factors', fit.round(4))
assert np.all(abs(fit-1) < .015)                     # only trims the last millimetres
from mathutils import Matrix
for ob in scene.objects: ob.data.transform(Matrix.Diagonal((*fit, 1))); ob.data.update()
co = np.concatenate([np.array([ob.matrix_world @ v.co for v in ob.data.vertices]) for ob in scene.objects if ob.type == 'MESH'])
lo, hi = co.min(0)*100, co.max(0)*100
print('BBOX x %.2f..%.2f  f %.2f..%.2f  z %.2f..%.2f' % (lo[0], hi[0], -hi[1], -lo[1], lo[2], hi[2]), 'size W/H/D', (hi-lo)[[0, 2, 1]].round(2), 'target', (WIDTH, HEIGHT, DEPTH))
print('TRIS', sum(sum(len(p.vertices)-2 for p in ob.data.polygons) for ob in scene.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'chair.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'result.glb'), export_format='GLB', export_yup=True, export_apply=True)
