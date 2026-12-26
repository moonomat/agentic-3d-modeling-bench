"""Parametric mid-back office chair.  Run:  blender -b --python build_chair.py [-- out.glb]
Blender frame: X = right (seen from the front), -Y = front, Z = up, metres.  glTF export turns this into
Y up / front +Z.  All dimensions sit in P (and the profile lists next to each part); every part is generated
from them by lofts, revolves, sweeps, bevels and an implicit blend (star base)."""
import bpy, sys, math
import numpy as np
from mathutils import Matrix, Vector

# ------------------------------------------------------------------ PARAMETERS
P = dict(
    width=.576, height=.998, depth=.641,            # required overall box
    # star base
    legs=5, base_yaw=3.0, caster_radius_pos=.279, leg_z0=.061, leg_tip_top=.0965, leg_hub_top=.121,
    leg_hw_tip=.0182, leg_hw_hub=.0255, hub_r=.0405, hub_top=.129, base_blend=.016, base_voxel=.0030,
    # casters
    wheel_r=.0265, wheel_w=.0460, trail=.020, caster_az=(-144, -110, -144, -144, -178), housing_r=.0172,
    # column
    sleeve=((.0390, .1275), (.0365, .2315)), tube=((.0295, .225), (.0275, .3250)), rod_r=.0142,
    # mechanism
    mech_hw=.046, body_hw=.037, knob_ribs=44, knob_r=.0300,
    # armrests
    arm_xi=.2290, arm_xo=.2865, plate_xi=.2300, plate_xo=.2510, pad_xi=.2275, pad_xo=.2880,
    pad_h=.0245, bolt_r=.0095,
    # upholstery
    head_w=.226, back_w=.235, seat_w=.228, roll_w=.243, pad_w=.226,
    seam_depth=.0030, seam_w=.0032, stitch_pitch=.0062, stitch_len=.0043, stitch_r=.00050,
    wrinkle=.0008,
)
TILE = dict(leather=.10, plastic=.06)               # metres covered by one texture tile

# ------------------------------------------------------------------ HELPERS
def ss(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def crom(pts, n, closed=False):
    """centripetal-ish Catmull-Rom through pts, resampled to n points equally spaced in arc length"""
    p = np.asarray(pts, float); m = len(p)
    q = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]])
    out = []
    for i in range(1, m+1 if closed else m):
        a, b, c, d = q[i-1:i+3]
        L = max(np.linalg.norm(c-b), 1e-9)
        ta = (c-a)*L/(np.linalg.norm(b-a)+L); tb = (d-b)*L/(np.linalg.norm(d-c)+L)
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        out.append((2*t**3-3*t**2+1)*b+(t**3-2*t**2+t)*ta+(-2*t**3+3*t**2)*c+(t**3-t**2)*tb)
    out = np.vstack(out+[p[:1] if closed else p[-1:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    u = np.linspace(0, s[-1], n+1)[:-1] if closed else np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, out[:, k]) for k in range(p.shape[1])], 1)

def interp(xs, ys):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    return lambda x: np.interp(x, xs, ys)

_rng = np.random.default_rng(7)
_waves = [(_rng.normal(size=3)*k, _rng.uniform(0, 6.28), 1/(1+k/40)) for k in (18, 25, 33, 41, 55, 70) for _ in range(4)]
def noise3(p):
    """smooth low-frequency noise, about -1..1, used for soft leather undulation"""
    r = 0
    for k, ph, a in _waves: r = r+a*np.sin(p@k+ph)
    return r/4

MATS = {}
def new_obj(name, verts, faces, mat, uv=None, smooth=40, tile=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(verts, float).tolist(), [], faces); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    me.materials.append(MATS[mat])
    fix_normals(me, uv is None); finish(ob, smooth)
    if uv is None: box_uv(ob, tile or TILE['plastic'])
    else:
        lay = me.uv_layers.new(name='UVMap'); idx = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
        lay.data.foreach_set('uv', np.asarray(uv, float)[idx].ravel())
    return ob

def fix_normals(me, merge=False):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    if merge: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()

def finish(ob, angle):
    me = ob.data
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if angle < 180: me.set_sharp_from_angle(angle=math.radians(angle))

def box_uv(ob, tile):
    me = ob.data; lay = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    co = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)/tile
    uv = np.zeros((len(me.loops), 2))
    for f in me.polygons:
        a = int(np.argmax(np.abs(f.normal))); i, j = [(1, 2), (0, 2), (0, 1)][a]
        for l in f.loop_indices: v = me.loops[l].vertex_index; uv[l] = co[v, i], co[v, j]
    lay.data.foreach_set('uv', uv.ravel())

def loft_faces(ns, nl, cap=True):
    f = [(i*nl+j, i*nl+(j+1) % nl, (i+1)*nl+(j+1) % nl, (i+1)*nl+j) for i in range(ns-1) for j in range(nl)]
    if cap: f += [tuple(range(nl))[::-1], tuple((ns-1)*nl+j for j in range(nl))]
    return f

def loft(name, rings, mat, smooth=40, cap=True, tile=None):
    r = np.asarray(rings, float)
    return new_obj(name, r.reshape(-1, 3), loft_faces(len(r), r.shape[1], cap), mat, smooth=smooth, tile=tile)

def revolve(name, prof, mat, M=Matrix(), n=48, smooth=35):
    """prof = [(radius, z)...] closed on the axis"""
    a = np.linspace(0, 2*np.pi, n, endpoint=False)
    rings = [np.stack([r*np.cos(a), r*np.sin(a), np.full(n, z)], 1) for r, z in prof]
    ob = loft(name, rings, mat, smooth); xf(ob, M); return ob

def xf(ob, M):
    ob.data.transform(M); ob.data.update()
    return ob

def rrect(w0, w1, h0, h1, r, k=5):
    """rounded rectangle loop in (a,b); r scalar or 4 corner radii (lo-lo, hi-lo, hi-hi, lo-hi)"""
    r = np.broadcast_to(r, 4); out = []
    for (cx, cy, a0), rr in zip([(w0, h0, 180), (w1, h0, 270), (w1, h1, 0), (w0, h1, 90)], r):
        sx = 1 if cx == w0 else -1; sy = 1 if cy == h0 else -1
        for t in np.radians(np.linspace(a0, a0+90, k)):
            out.append((cx+sx*rr+rr*np.cos(t), cy+sy*rr+rr*np.sin(t)))
    return np.array(out)

def tube(name, path, r, mat, k=10, smooth=60):
    p = np.asarray(path, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    up = np.array([.0, 0, 1.]) if abs(t[0, 2]) < .9 else np.array([1., 0, 0])
    rings = []; n = np.cross(t[0], up)
    r = np.broadcast_to(r, len(p))
    for q, d, rr in zip(p, t, r):
        n = n-d*(n@d); n /= np.linalg.norm(n); b = np.cross(d, n)
        a = np.linspace(0, 2*np.pi, k, endpoint=False)[:, None]
        rings.append(q+rr*(np.cos(a)*n+np.sin(a)*b))
    return loft(name, rings, mat, smooth)

def join(name, obs):
    obs = [o for o in obs if o]
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, object=obs[0], selected_objects=obs):
        bpy.ops.object.join()
    obs[0].name = name; obs[0].data.name = name
    return obs[0]

def mirror_x(ob, name):
    me = ob.data.copy(); o2 = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o2)
    me.transform(Matrix.Scale(-1, 4, (1, 0, 0))); me.flip_normals(); me.update(); return o2

def bevel(ob, w, seg=3, angle=35):
    m = ob.modifiers.new('bevel', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle); m.use_clamp_overlap = True
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); ob.data = me; finish(ob, 50); return ob

STITCH = [[], []]
def stitches(path, normal):
    """row of thread stitches (elongated 6-gon beads) along a polyline; normal = outward direction per point"""
    p = np.asarray(path, float); nr = np.broadcast_to(np.asarray(normal, float), p.shape)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for c in np.arange(.003, s[-1]-.003, P['stitch_pitch']):
        ends = [np.array([np.interp(c+d*P['stitch_len']/2, s, p[:, k]) for k in range(3)]) for d in (-1, 1)]
        n = np.array([np.interp(c, s, nr[:, k]) for k in range(3)]); d = ends[1]-ends[0]; L = np.linalg.norm(d)
        if L < 1e-5: continue
        d /= L; n = n-d*(n@d); n /= np.linalg.norm(n)+1e-9; b = np.cross(d, n); r = P['stitch_r']
        base = len(STITCH[0]); a = np.arange(5)*2*np.pi/5
        for tt, k, h in ((0, .35, -.0003), (.2, 1, .0002), (.8, 1, .0002), (1, .35, -.0003)):
            q = ends[0]+d*L*tt+n*h
            STITCH[0].extend(q+r*k*(np.cos(x)*n+1.3*np.sin(x)*b) for x in a)
        STITCH[1].extend(tuple(base+i for i in f) for f in loft_faces(4, 5))

def inset(pts, d, out):
    """profile moved inwards by d along its normal"""
    p = crom(pts, 40); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    return p-d*out*np.stack([T[:, 1], -T[:, 0]], 1)

class Quilt:
    """Upholstered blanket: swept along an edge profile and a centre profile (lists of (y,z)), closed solid.
    width(t), thick(x,t) and offset(x,t) shape it; seam(t) = |x| of the sewn panel joint."""
    def __init__(s, name, edge, centre, width, blend, thick, offset=None, seam=None, r_edge=.012, r_ends=(.012, .012),
                 sag=None, n=90, mat='leather', edge_stitch=None, out=1, pucker=.0005, nx=15):
        E, C = crom(edge, n), crom(centre, n); t = np.linspace(0, 1, n)
        T = np.gradient(E, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        N = np.stack([T[:, 1], -T[:, 0]], 1)*out
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L = arc[-1]
        s.E, s.C, s.t, s.N, s.arc, s.L = E, C, t, N, arc, L
        s.width, s.blend, s.offset, s.seam, s.r_edge, s.r_ends, s.sag, s.es, s.pk = width, blend, offset, seam, r_edge, r_ends, sag, edge_stitch, pucker
        rings, uvs = [], []
        for i in range(n):
            w = float(width(t[i])); re = min(r_edge, w*.9)
            sm = float(seam(t[i])) if seam else w*.6
            sw = P['seam_w']
            half = np.r_[np.linspace(0, sm-3*sw, nx)[:-1], sm+sw*np.array([-3, -2, -1.3, -.7, -.3, 0, .3, .7, 1.3, 2, 3]),
                         np.linspace(sm+3*sw, w-re, 11)[1:-1], w-re*(1-np.sin(np.radians(np.linspace(0, 90, 11))))]
            half = np.maximum.accumulate(half)
            x = np.r_[-half[:0:-1], half]
            Pp = s.pos(x, i, wrinkles=True)
            th = np.maximum(np.vectorize(lambda q: thick(q, t[i]))(np.linspace(-1, 1, 25)*w), .002)
            xi = np.linspace(1, -1, 25)*(w-.0012)
            base = s.raw(xi, i, 0)
            inn = np.stack([xi, base[:, 1]-N[i, 0]*th[::-1], base[:, 2]-N[i, 1]*th[::-1]], 1)
            # round the inner edge a little too
            e = np.clip((np.abs(xi)-(w-.006))/.006, 0, 1); k = .35*np.minimum(th[::-1], .012)*e**2
            inn[:, 1] += N[i, 0]*k; inn[:, 2] += N[i, 1]*k
            ring = np.vstack([Pp, inn]); rings.append(ring)
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring[:, [0, 1, 2]], axis=0), axis=1))]
            uvs.append(np.stack([(d-d[len(x)//2])/TILE['leather'], np.full(len(ring), arc[i]/TILE['leather'])], 1))
        R = np.array(rings); s.ob = new_obj(name, R.reshape(-1, 3), loft_faces(n, R.shape[1]), mat, np.array(uvs).reshape(-1, 2), smooth=180)
        for f in s.ob.data.polygons:
            if len(f.vertices) > 4: f.use_smooth = False        # flat end caps, evenly soft edges
        if edge_stitch:
            for sg in (-1, 1):
                pth, nn = [], []
                for i in range(n):
                    if t[i] < edge_stitch[1] or t[i] > edge_stitch[2]: continue
                    pth.append(s.pos(np.array([sg*(width(t[i])-edge_stitch[0])]), i, True)[0]); 
                    a = np.array([sg*edge_stitch[3], N[i, 0], N[i, 1]]); nn.append(a/np.linalg.norm(a))
                stitches(pth, nn)
    def raw(s, x, i, extra=0):
        b = s.blend(np.abs(x), s.t[i])[:, None]; q = (1-b)*s.E[i]+b*s.C[i]
        if s.sag is not None: q = q+s.sag(np.abs(x), s.t[i])
        return np.stack([x, q[:, 0], q[:, 1]], 1)
    def pos(s, x, i, wrinkles=False):
        """outer surface at lateral x and station i"""
        x = np.asarray(x, float); t = s.t[i]; w = float(s.width(t)); p = s.raw(x, i); ax = np.abs(x)
        n = np.zeros(len(x))
        if s.offset: n += s.offset(ax, t)
        if s.seam:
            d = np.abs(ax-s.seam(t)); n -= P['seam_depth']*ss(0, .12, t+.02)*np.exp(-(d/P['seam_w'])**2)+.0022*np.exp(-d/.014)
        re = min(s.r_edge, w*.9); k = np.clip((ax-(w-re))/re, 0, 1); n -= re*(1-np.sqrt(np.maximum(1-k*k, 0)))
        a0, a1 = s.arc[i], s.L-s.arc[i]
        for a, r in ((a0, s.r_ends[0]), (a1, s.r_ends[1])):
            if a < r: k = 1-a/r; n -= r*(1-math.sqrt(max(1-k*k, 0)))
        if s.es:
            d = np.abs(ax-(w-s.es[0])); g = np.exp(-(d/.0022)**2); n -= .0011*g
            n += s.pk*np.exp(-np.maximum(ax*0+(w-s.es[0])-ax, 0)/.012)*(ax < w-s.es[0]+.004)*np.sin(s.arc[i]*2*np.pi/.0190+2.6*np.sin(s.arc[i]*31)+1.9*np.sin(s.arc[i]*73))*(.55+.45*math.sin(s.arc[i]*47+1))
        if wrinkles: n += P['wrinkle']*noise3(p*1.0)
        p[:, 1] += s.N[i, 0]*n; p[:, 2] += s.N[i, 1]*n
        return p

# ------------------------------------------------------------------ MATERIALS (own procedural maps)
def worley(n, cells, seed, aspect=1.0):
    """tileable F1,F2 cellular distances on an n x n image"""
    rng = np.random.default_rng(seed); J = rng.random((cells, cells, 2))*.85+.075
    y, x = np.mgrid[0:n, 0:n]/n*cells; cx, cy = x.astype(int), y.astype(int)
    f1 = np.full((n, n), 9.); f2 = f1.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            q = J[(cy+dy) % cells, (cx+dx) % cells]
            d = np.hypot(cx+dx+q[..., 0]-x, cy+dy+q[..., 1]-y)
            m = d < f1; f2 = np.where(m, f1, np.minimum(f2, d)); f1 = np.where(m, d, f1)
    return f1, f2

def fnoise(n, lo, hi, seed):
    """tileable band-limited noise, unit variance"""
    rng = np.random.default_rng(seed); F = np.fft.fft2(rng.normal(size=(n, n)))
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n, np.fft.fftfreq(n)*n)); F *= np.exp(-(k/hi)**2)*(1-np.exp(-(k/lo)**2))
    r = np.fft.ifft2(F).real; return r/r.std()

def image(name, arr, srgb):
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    px = np.ones((h, w, 4), np.float32); px[..., :3] = arr if arr.ndim == 3 else arr[..., None]
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im

def normal_from(h, size, strength):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*size/h.shape[1]); dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*size/h.shape[0])
    n = np.stack([-dx*strength, -dy*strength, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n*.5+.5

def material(name, color, rough, metal=0., normal=None, orm=None, col_img=None, nstr=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    def tex(im):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; return n
    if col_img: nt.links.new(tex(col_img).outputs[0], b.inputs['Base Color'])
    if orm:
        s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(orm).outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness'])
    if normal:
        n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = nstr
        nt.links.new(tex(normal).outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    MATS[name] = m

def lin2s(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, 12.92*c, 1.055*c**(1/2.4)-.055)

def make_materials():
    n = 1024
    f1, f2 = worley(n, 62, 3); g1, g2 = worley(n, 27, 5)
    pebble = ss(.0, .34, f2-f1); crease = ss(0, .16, g2-g1)                     # fine grain + larger creases
    h = pebble*(.75+.25*np.clip(fnoise(n, 2, 12, 1), -1, 1))*.6+crease*.4+.05*fnoise(n, 60, 200, 2)
    nor = image('leather_normal', normal_from(h*6.0e-5, TILE['leather'], 1.), False)
    shade = (.78+.22*h/h.max())[..., None]*np.array([.0125, .0125, .0138])
    col = image('leather_color', lin2s(shade), True)
    ro = np.clip(.47-.08*h/h.max()+.012*fnoise(n, 2, 9, 4)+.05, 0, 1)
    orm = image('leather_orm', np.stack([np.ones_like(ro), ro, np.zeros_like(ro)], -1), False)
    material('leather', (.015, .015, .016), .45, normal=nor, orm=orm, col_img=col)
    n = 512
    h = fnoise(n, 25, 75, 11)*.6+fnoise(n, 60, 140, 12)*.4
    nor = image('plastic_normal', normal_from(h*1.5e-5, TILE['plastic'], 1.), False)
    ro = np.clip(.52+.03*h, 0, 1); orm = image('plastic_orm', np.stack([np.ones_like(ro), ro, np.zeros_like(ro)], -1), False)
    material('plastic', (.0165, .0160, .0155), .52, normal=nor, orm=orm)
    material('plastic_smooth', (.0170, .0168, .0170), .48)
    material('steel_black', (.0110, .0110, .0110), .34)
    material('chrome', (.66, .67, .68), .16, 1.)
    material('steel_bolt', (.055, .053, .050), .38, .8)
    material('thread', (.0085, .0085, .0095), .75)
    material('lining', (.0125, .0122, .0120), .92)
    material('zip', (.0140, .0140, .0140), .40)

# ------------------------------------------------------------------ STAR BASE
def surface_nets(fn, lo, hi, h):
    """isosurface fn=0 as a quad mesh, vertices then pulled exactly onto the surface"""
    ax = [np.arange(l, u+h, h) for l, u in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    V = fn(G.reshape(-1, 3)).reshape(G.shape[:3]); S = V < 0; dim = np.array(S.shape)-1
    cnt = sum(S[i:dim[0]+i, j:dim[1]+j, k:dim[2]+k].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    act = (cnt > 0) & (cnt < 8); idx = np.full(act.shape, -1); idx[act] = np.arange(act.sum()); c = np.argwhere(act)
    acc = np.zeros((len(c), 3)); w = np.zeros(len(c))
    cor = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in cor:
        for b in cor:
            if sum(b)-sum(a) != 1 or any(q < p for p, q in zip(a, b)): continue
            va = V[tuple((c+a).T)]; vb = V[tuple((c+b).T)]; m = (va < 0) != (vb < 0)
            t = np.where(m, va/np.where(m, va-vb, 1), 0)[:, None]; acc += m[:, None]*(np.array(a)*(1-t)+np.array(b)*t); w += m
    v = np.array(lo)+(c+acc/w[:, None])*h
    for _ in range(6):
        e = 2e-4; d = fn(v); g = np.stack([(fn(v+e*o)-fn(v-e*o))/(2*e) for o in np.eye(3)], 1)
        v = v-np.clip(d/np.maximum((g**2).sum(1), .2), -h/2, h/2)[:, None]*g
    F = []
    for a in range(3):
        o = np.eye(3, dtype=int); u, w2 = o[(a+1) % 3], o[(a+2) % 3]
        A = np.argwhere(np.diff(S.astype(np.int8), axis=a) != 0)
        A = A[(A[:, (a+1) % 3] > 0) & (A[:, (a+2) % 3] > 0)]
        q = np.stack([idx[tuple((A-d).T)] for d in (0*u, u, u+w2, w2)], 1); F.append(q[(q >= 0).all(1)])
    return v, np.vstack(F).tolist()

def base_field(p):
    R, z0 = P['caster_radius_pos'], P['leg_z0']; x, y, z = p.T
    smin = lambda a, b, k: np.minimum(a, b)-np.maximum(k-np.abs(a-b), 0)**2/(4*k)
    d = None; az = math.radians(P['base_yaw'])
    a = np.arctan2(x, -y)-az; sec = 2*np.pi/P['legs']; r0 = np.hypot(x, y)
    legs = []
    for sh in (0, 1, -1):                                 # nearest leg and its neighbours
        b = (a+sec/2) % sec-sec/2+sh*sec; r, tt = r0*np.cos(b), r0*np.sin(b)
        f = np.clip(r/R, 0, 1); top = P['leg_hub_top']+(P['leg_tip_top']-P['leg_hub_top'])*f
        hw = P['leg_hw_hub']+(P['leg_hw_tip']-P['leg_hw_hub'])*f**.8
        q = np.hypot(tt, np.maximum(r-R, 0)); hwz = hw*(1-.16*np.clip((z-z0)/(top-z0), 0, 1))
        rr = .0115; dx, dz = q-(hwz-rr), z-(top-rr)
        dd = np.hypot(np.maximum(dx, 0), np.maximum(dz, 0))+np.minimum(np.maximum(dx, dz), 0)-rr
        dd = np.where(r < 0, np.hypot(dd.clip(0), r)+.01, dd); legs.append(dd)
    d = smin(smin(legs[0], legs[1], .020), legs[2], .020)
    hr = P['hub_r']+.004*(P['hub_top']-z)/.06; rr = .004
    dx, dz = r0-(hr-rr), z-(P['hub_top']-rr)
    hub = np.hypot(np.maximum(dx, 0), np.maximum(dz, 0))+np.minimum(np.maximum(dx, dz), 0)-rr
    d = smin(d, hub, P['base_blend'])
    b = z0-z; rr = .002                                    # flat underside with small radius
    return np.hypot(np.maximum(d+rr, 0), np.maximum(b+rr, 0))+np.minimum(np.maximum(d+rr, b+rr), 0)-rr

def build_base():
    R = P['caster_radius_pos']+.03
    v, f = surface_nets(base_field, (-R, -R, P['leg_z0']-.007), (R, R, P['hub_top']+.007), P['base_voxel'])
    new_obj('base_star', v, f, 'plastic', smooth=180)
    revolve('base_foot', [(.0, .048), (.0115, .048), (.0130, .0495), (.0130, .0615), (0, .0615)], 'plastic_smooth', Matrix.Translation((0, 0, 0)))
    for i in range(P['legs']):
        az = math.radians(P['base_yaw']+360/P['legs']*i); R = P['caster_radius_pos']
        build_caster(i, Vector((R*math.sin(az), -R*math.cos(az), 0)), math.radians(P['caster_az'][i]))

def build_caster(i, at, az):
    """local frame: +X = trailing direction, Y = axle, Z up; wheel centre at (trail,0,wheel_r)"""
    r, W, T, hr = P['wheel_r'], P['wheel_w']/2, P['trail'], P['housing_r']; o = []
    o.append(revolve('ring', [(0, .055), (.0150, .055), (.0150, .0625), (0, .0625)], 'steel_black', n=32))
    o.append(revolve('housing', [(0, .0165), (.007, .0168), (.0125, .0195), (.0160, .0245), (hr, .031), (hr, .0560), (hr-.0012, .0575), (0, .0575)], 'plastic_smooth', n=40))
    # hood: disc sector over the wheels, merging with the housing
    a = np.radians(np.linspace(-12, 128, 30)); c = np.array([T, r]); rh = r+.0020; hw = W-.0072
    out = np.vstack([c+rh*np.stack([np.cos(a), np.sin(a)], 1), [[0, .020]], [c+np.array([.004, -.004])]])
    rings = []
    for yy, k in ((-hw, .965), (-hw+.001, 1), (hw-.001, 1), (hw, .965)):
        q = c+(out-c)*k; rings.append(np.stack([q[:, 0], np.full(len(q), yy), q[:, 1]], 1))
    o.append(loft('hood', rings, 'plastic_smooth', 40))
    for sg in (-1, 1):                                    # twin wheels with domed outer covers
        prof = [(0, .0015), (r*.90, .0015), (r*.94, .003), (r*.94, hw+.0002), (r*.985, hw+.0006), (r, hw+.0018), (r, W-.0050)]
        prof += [(r*math.cos(q)**.55, W-.0050+.0050*math.sin(q)**.9) for q in np.radians([12, 25, 38, 50, 60, 70, 78, 84, 88])]+[(0, W)]
        M = Matrix.Translation((T, 0, r)) @ Matrix.Rotation(-sg*math.pi/2, 4, 'X')
        o.append(revolve('wheel', prof, 'plastic_smooth', M, n=48))
    ob = join(f'caster_{i+1}', o)
    # local +X -> direction with azimuth az (0 = front, + toward +X)
    xf(ob, Matrix.Translation(at) @ Matrix.Rotation(az-math.pi/2, 4, 'Z'))
    box_uv(ob, TILE['plastic'])

# ------------------------------------------------------------------ COLUMN + MECHANISM
def build_column():
    (r0, z0), (r1, z1) = P['sleeve']; (q0, y0), (q1, y1) = P['tube']; c = P['rod_r']
    revolve('column_sleeve', [(0, z0), (r0-.001, z0), (r0, z0+.001), (r1, z1-.001), (r1-.0008, z1), (r1-.0030, z1), (r1-.0032, z1-.004), (0, z1-.004)], 'plastic_smooth', n=64)
    revolve('column_tube', [(0, y0), (q0, y0), (q1, y1-.0015), (q1-.0015, y1), (c+.0015, y1), (c+.0015, y1-.004), (0, y1-.004)], 'plastic_smooth', n=64)
    revolve('gas_rod', [(0, y1-.006), (c, y1-.006), (c, .3445), (0, .3445)], 'chrome', n=48)
    revolve('rod_collar', [(0, .3425), (.0162, .3425), (.0174, .3435), (.0174, .3505), (.0155, .3515), (.0155, .3530), (.0172, .3540), (.0178, .3575), (.0205, .3640), (.0225, .3700), (.0225, .376), (0, .376)], 'steel_black', n=48)

def build_mechanism():
    # side bracket outline (y,z); flanges hug the seat underside, belly carries the column
    top = [(-.128, .4190), (-.110, .4185)]
    low = [(-.106, .4130), (-.1005, .4055), (-.094, .4055), (-.084, .4045), (-.075, .3995), (-.0665, .3900), (-.0620, .3800),
           (-.0530, .3745), (-.030, .3735), (.030, .3715), (.0385, .3745), (.0425, .3810), (.048, .3895), (.057, .3955), (.066, .3965),
           (.0730, .3950), (.0770, .3995), (.0820, .4060), (.0960, .4090)]
    poly = np.vstack([crom(low, 60), [(.0960, .4160), (-.128, .4230)], [(-.128, .4190)]])
    hw = P['mech_hw']; n = len(poly); vs = []
    for x in (-hw, hw): vs += [(x, y, z) for y, z in poly]
    f = [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    o = [bevel(new_obj('bracket', vs, f, 'steel_black'), .0022, 3, 50)]
    # inner belly
    st = [(-.036, .3690, .60), (-.028, .3655, .85), (-.010, .3640, 1), (.030, .3640, 1), (.046, .3660, .98), (.0525, .3740, .95), (.0530, .3860, .95)]
    s = crom(st, 24); o.append(loft('belly', [np.stack([(q := rrect(-P['body_hw']*k, P['body_hw']*k, z, .392, (.007, .007, .002, .002)))[:, 0], np.full(len(q), y), q[:, 1]], 1) for y, z, k in s], 'steel_black', 60))
    # front lip that holds the tension housing
    o.append(loft('lip', [np.stack([(q := rrect(-.033, .033, z0, z0+.012, .003))[:, 0], np.full(len(q), y), q[:, 1]], 1) for y, z0 in ((-.121, .3925), (-.119, .3920), (-.075, .3860), (-.055, .3850))], 'steel_black', 50))
    for sg in (-1, 1):
        for y in ((-.027, .018) if sg > 0 else (.0,)):
            M = Matrix.Translation((sg*hw, y, .3890)) @ Matrix.Rotation(sg*math.pi/2, 4, 'Y')
            o.append(revolve('bolt', [(0, -.001), (.0062, -.001), (.0062, .0012), (.0050, .0020), (.0045, .0012), (.0034, .0012), (.0034, .0024), (.0026, .0032), (0, .0035)], 'steel_bolt', M, n=24))
        for y, z in ((-.121, .4155), (.087, .4060)):
            M = Matrix.Translation((sg*.036, y, z))
            o.append(revolve('screw', [(0, -.0045), (.0045, -.0045), (.0060, -.0030), (.0060, -.0015), (.0085, -.0015), (.0085, 0), (.004, .0), (.004, .012), (0, .012)], 'steel_black', M, n=20))
    join('tilt_mechanism', o)
    # tension housing and ribbed knob on a tilted axis
    a = Vector((0, -.0830, .3930)); b = Vector((0, -.0985, .3050)); d = (a-b).normalized(); L = (a-b).length
    M = Matrix.Translation(b) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    revolve('tension_housing', [(0, .04), (.0250, .04), (.0262, L-.003), (.0245, L), (0, L)], 'plastic_smooth', M, n=48)
    n = P['knob_ribs']*6; th = np.linspace(0, 2*np.pi, n, endpoint=False); R = P['knob_r']; rings = []
    rib = np.tile([0, 0, 1, 1, 1, 0], P['knob_ribs'])
    for r, z, k in ((.0, 0, 0), (R*.80, -.0008, 0), (R*.93, .0010, 0), (R*.985, .0045, 0), (R*.99, .0070, 1), (R*1.005, .0400, 1), (R*1.005, .0435, 0), (R*.99, .0470, 0), (R*.965, .0480, 0), (R*.88, .0480, 0), (R*.88, .044, 0), (0, .044, 0)):
        rr = r-.0011*k*rib; rings.append(np.stack([rr*np.cos(th), rr*np.sin(th), np.full(n, z)], 1))
    xf(loft('tension_knob', rings, 'plastic_smooth', 35), M); box_uv(bpy.data.objects['tension_knob'], .06)
    # lift lever: bent wire + paddle grip on the -X side
    path = [(-.040, .0205, .3890), (-.12, .0208, .3900), (-.2030, .0212, .3910), (-.2095, .0216, .3895), (-.2130, .0225, .3850), (-.2145, .0245, .3790), (-.2175, .0395, .3440)]
    wire = tube('lever_wire', crom(path, 60), .0030, 'steel_black', 12)
    st = [(-.2175, .0400, .3500, .0068, .0062), (-.2175, .0408, .3485, .0078, .0072), (-.2178, .0435, .3400, .0074, .0064), (-.2186, .0480, .3290, .0098, .0056), (-.2180, .0545, .3130, .0125, .0055),
          (-.2160, .0610, .2990, .0135, .0056), (-.2172, .0645, .2850, .0155, .0056), (-.2205, .0655, .2760, .0130, .0050), (-.2220, .0650, .2705, .0090, .0040), (-.2225, .0645, .2685, .0030, .0018)]
    s = crom(st, 44); T = np.gradient(s[:, :3], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.linspace(0, 2*np.pi, 28, endpoint=False); rings = []
    for q, t in zip(s, T):
        nrm = np.cross((1., 0, 0), t); nrm /= np.linalg.norm(nrm); c, sn = np.cos(a), np.sin(a)
        c, sn = np.sign(c)*np.abs(c)**.8, np.sign(sn)*np.abs(sn)**.8
        rings.append(q[:3]+np.outer(q[3]*c, (1., 0, 0))+np.outer(q[4]*sn, nrm))
    grip = loft('lever_grip', rings, 'plastic_smooth', 60)
    M = Matrix.Translation((-.2175, .0697, .2850)) @ Vector((0, 1, .12)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    dimple = revolve('dimple', [(0, -.004), (.0112, -.004), (.0112, .0002), (.0104, .0008), (.0094, .0004), (0, -.0002)], 'plastic_smooth', M, n=28)
    join('lift_lever', [wire, grip, dimple])

# ------------------------------------------------------------------ ARMRESTS
def sweep_yz(name, path, xi, xo, th, mat, r=.004, n=120, zmin=None, smooth=50):
    """ribbon: rounded-rectangle section swept along a (y,z) centre line; xi/xo/th are functions of 0..1"""
    p = crom(path, n); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
    rings = []
    for i, t in enumerate(np.linspace(0, 1, n)):
        h = th(t)/2; q = rrect(xi(t), xo(t), -h, h, min(r, h*.8, (xo(t)-xi(t))*.45), 5)
        g = np.stack([q[:, 0], p[i, 0]+N[i, 0]*q[:, 1], p[i, 1]+N[i, 1]*q[:, 1]], 1)
        if zmin: d = np.maximum(zmin-g[:, 2], 0); g[:, 2] = np.maximum(g[:, 2], zmin); g[:, 1] -= .4*d     # flat trimmed foot
        if zmin and t < .15: g[:, 1] = np.minimum(g[:, 1], -.0885)
        rings.append(g)
    return loft(name, rings, mat, smooth)

ARM_PATH = [(-.0880, .4625), (-.0985, .4735), (-.1180, .4930), (-.1470, .5370), (-.1755, .5810), (-.1975, .6240), (-.2040, .6560), (-.1965, .6790),
            (-.1800, .6920), (-.1520, .6975), (-.0740, .7005), (0, .7015), (.0740, .7010), (.1300, .6985), (.1560, .6920), (.1850, .6760), (.2255, .6480)]
def build_arm():
    xi, xo = P['arm_xi'], P['arm_xo']; o = []
    s = np.linspace(0, 1, 160)
    def end(t):                                            # rounded outer corners of both ribbon ends
        L = .86; a, b = t*L, (1-t)*L; k = 0
        for q, r in ((a, .020), (b, .036)):
            if q < r: u = 1-q/r; k = max(k, r*(1-math.sqrt(max(1-u*u, 0))))
        return k
    o.append(sweep_yz('ribbon', ARM_PATH, lambda t: xi+.004*(1-ss(0, .1, t)), lambda t: xo-.010*(1-ss(0, .16, t))-end(t),
                      interp([0, .03, .12, .27, .33, .40, .48, .9, 1], [.020, .0225, .0225, .0245, .0245, .021, .0172, .0172, .0190]), 'plastic', .0035, 150, zmin=.4665))
    outer = [(.2120, .6500), (.2085, .6270), (.2070, .6050), (.2030, .5370), (.1970, .4980), (.1890, .4790), (.1760, .4665), (.1570, .4600), (.0750, .4550), (0, .4590), (-.0740, .4700), (-.1000, .4730)]
    inner = [(-.1200, .5080), (-.1000, .5085), (-.0740, .5040), (0, .4970), (.0750, .4950), (.1150, .4965), (.1360, .5030), (.1500, .5160), (.1600, .5400), (.1665, .5700), (.1705, .6230), (.1705, .6550), (.1650, .6740), (.1500, .6850)]
    poly = np.vstack([crom(outer, 60), crom(inner, 60), [(.1900, .6730)]]); n = len(poly); xs = (P['plate_xi'], P['plate_xo'])
    vs = [(x, y, z) for x in xs for y, z in poly]
    f = [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    o.append(bevel(new_obj('plate', vs, f, 'plastic'), .0030, 3, 50))
    for y, z in ((.190, .637), (.1825, .556), (.101, .476), (-.060, .4815)):
        r = P['bolt_r']; M = Matrix.Translation((P['plate_xo'], y, z)) @ Matrix.Rotation(math.pi/2, 4, 'Y')
        o.append(revolve('cap', [(0, -.001), (r+.0030, -.001), (r+.0030, .0004), (r+.0022, .0010), (r+.0014, .0004), (r, .0004), (r, .0022), (r-.0005, .0029), (r-.0015, .0034), (r*.5, .0038), (0, .0039)], 'plastic', M, n=32))
    arm = join('armrest_R', o); box_uv(arm, TILE['plastic'])
    # padded top: half-dome section on top of the ribbon, wrapped over the front bend
    path = [(-.2140, .6690), (-.2085, .6800), (-.1940, .6930), (-.1780, .7015), (-.1520, .7055), (-.0740, .7090), (0, .7100), (.0740, .7095), (.1300, .7070), (.1580, .7005), (.1760, .6920)]
    n = 90; p = crom(path, n); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
    L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); xc, hw = (P['pad_xi']+P['pad_xo'])/2, (P['pad_xo']-P['pad_xi'])/2; rings = []; uv = []
    a = np.linspace(0, np.pi, 33)
    for i, t in enumerate(np.linspace(0, 1, n)):
        s0, s1 = t*L, (1-t)*L; k = 1
        kf = math.sqrt(1-(1-min(s0/.030, 1))**2); kr = math.sqrt(1-(1-min(s1/.040, 1))**2)
        w = hw*min(.42+.58*kf, 1)*min(.55+.45*kr, 1); H = P['pad_h']*max(.02, min(kf, 1)**.9*min(kr, 1)**.8)
        c, sn = np.cos(a), np.sin(a); x = xc-w*np.sign(c)*np.abs(c)**.86; h = .0022+H*np.abs(sn)**.76
        bot = np.linspace(1, -1, 9)[1:-1]
        x = np.r_[x, xc+(w-.0015)*bot]; h = np.r_[h, np.full(7, -.0012)]
        h[0] = h[32] = .0010
        ring = np.stack([x, p[i, 0]+N[i, 0]*h, p[i, 1]+N[i, 1]*h], 1); q = P['wrinkle']*.5*noise3(ring*1.4); ring[:33, 2] += q[:33]*np.abs(sn)
        rings.append(ring); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]; uv.append(np.stack([d, np.full(len(d), s0)], 1)/TILE['leather'])
    R = np.array(rings); pad = new_obj('armpad_R', R.reshape(-1, 3), loft_faces(n, R.shape[1]), 'leather', np.array(uv).reshape(-1, 2), smooth=70)
    mirror_x(arm, 'armrest_L'); mirror_x(pad, 'armpad_L')

# ------------------------------------------------------------------ UPHOLSTERY
def build_back():
    W = P['back_w']
    # --- shell: rear panel + side boxing + zip
    rear = [(.300, .9560), (.318, .9530), (.3245, .9430), (.3190, .9200), (.3000, .8550), (.2820, .7830), (.2630, .7110), (.2480, .6460), (.2390, .5850), (.2340, .5230), (.2300, .4870), (.2260, .4560), (.2120, .4445)]
    z = crom(rear, 100)[:, 1]
    wf = interp([0, .03, .06, .10, .14, .20, .30, .45, .62, .80, .90, .94, .975, 1], [W-.022, W-.017, W-.012, W-.0065, W-.0030, W-.0008, W, W, W-.002, W-.006, W-.009, W-.015, W-.028, W-.050])
    shell = Quilt('back_shell', rear, rear, wf, lambda x, t: 0*x, lambda x, t: float(np.interp(t, [0, .06, .2, .5, .7, 1], [.040, .058, .070, .072, .072, .050])),
                  offset=lambda x, t: .0035*(1-(x/W)**2)*ss(0, .2, t)*ss(1, .85, t), r_edge=.014, r_ends=(.006, .012),
                  sag=lambda x, t: np.stack([0*x, .008*(1-(x/W)**2)*ss(.12, 0, t)-.020*(1-np.minimum(x/(W-.03), 1)**2)*ss(.72, 1, t)], -1),
                  n=110, out=-1, edge_stitch=(.0135, .06, .72, .2), pucker=.0002)
    # boxing front seam stitches (visible beside the headrest)
    bx = crom([(.303, .9480), (.270, .9470), (.262, .9420), (.247, .9200), (.238, .8800), (.229, .8270), (.223, .8000), (.214, .7650), (.203, .7290), (.188, .7040)], 80)
    for sg in (-1, 1): stitches([(sg*(np.interp(t, [0, .2, .35, 1], [W-.0135, W-.0095, W-.0015, W+.0004])), y+.004, q) for t, (y, q) in zip(np.linspace(0, 1, 80), bx)], (sg, 0, 0))
    # zip: runs along the rear lower corner on both sides and round the bottom
    i0 = np.searchsorted(shell.t, .715); n = len(shell.t); half = []
    for i in range(i0, n-7): half.append(shell.pos(np.array([wf(shell.t[i])-.0030]), i)[0])
    i = n-7
    for x in np.linspace(wf(shell.t[i])-.006, 0, 40): half.append(shell.pos(np.array([x]), i)[0])
    half = np.array(half); path = crom(np.vstack([half, (half*[-1, 1, 1])[-2::-1]])[::3], 420)*[.998, 1, 1]+[0, .0003, 0]
    ctr = np.array([0, .19, .55]); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    O = path-ctr; O[:, 0] *= .9; O -= (O*T).sum(1)[:, None]*T; O /= np.linalg.norm(O, axis=1)[:, None]; B = np.cross(T, O)
    prof = np.array([(-.0048, -.0020), (-.0042, .0004), (-.0022, .0009), (-.0016, .0003), (.0016, .0003), (.0022, .0009), (.0042, .0004), (.0048, -.0020)])
    o = [loft('tape', [p+b*0+np.outer(prof[:, 0], b)+np.outer(prof[:, 1], u) for p, b, u in zip(path[::3], B[::3], O[::3])], 'lining', 40)]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; vs, fs = [], []; cube = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    for k, c in enumerate(np.arange(.002, s[-1]-.002, .0021)):
        j = min(np.searchsorted(s, c), len(s)-1); sd = 1 if k % 2 else -1; b0 = len(vs)
        for a in (-.00065, .00065):
            for bb in (-.0006*sd, .0017*sd):
                for h in (0, .0013): vs.append(path[j]+T[j]*a+B[j]*bb+O[j]*h)
        fs += [tuple(b0+q for q in f) for f in cube]
    o.append(new_obj('teeth', vs, fs, 'zip', smooth=20))
    for x in (.018, -.006):                                # two sliders with pull rings
        j = int(np.argmin(np.abs(path[:, 0]-x))); M = Matrix([[*r, 0] for r in np.stack([T[j], B[j], O[j]], 1)]+[[0, 0, 0, 1]]); M.translation = Vector(path[j]+O[j]*.0016)
        rr = [np.c_[rrect(-.0055*k, .0055*k, -.0040*k, .0040*k, .0018, 4), np.full(16, z)] for z, k in ((-.001, 1), (.0012, 1), (.0020, .8))]
        o.append(xf(loft('slider', rr, 'zip', 40), M))
        a = np.linspace(0, 2*np.pi, 24, endpoint=False); sg = 1 if x > 0 else -1
        ring = np.stack([sg*.006+.0070*np.cos(a), .0042*np.sin(a), .0026+0*a], 1); o.append(xf(tube('pull', np.vstack([ring, ring[:1]]), .0009, 'zip', 6), M))
    join('back_zip', o)

    # --- lower lumbar cushion: puffed side bolsters, recessed centre panel
    e = [(.2300, .8300), (.2140, .8060), (.1910, .7850), (.1720, .7570), (.1560, .7230), (.1400, .6770), (.1335, .6360), (.1315, .5920), (.1345, .5520), (.1450, .5230), (.1600, .5030)]
    c = [(.2300, .8300), (.2170, .8060), (.1980, .7850), (.1800, .7570), (.1660, .7230), (.1540, .6770), (.1490, .6360), (.1470, .5920), (.1480, .5520), (.1530, .5230), (.1650, .5030)]
    w = interp([0, .15, .35, .6, .85, 1], [.227, .229, .236, .2415, .2390, .230]); seam = interp([0, .12, .35, .6, .8, 1], [.158, .153, .141, .130, .124, .118])
    bl = lambda x, t: ss(.215, .105, x)
    Quilt('lumbar_cushion', e, c, w, bl, lambda x, t: .030, seam=seam, r_edge=.015, r_ends=(.005, .020), n=110, out=1, edge_stitch=(.0075, .12, .97, .8),
          offset=lambda x, t: .003*np.exp(-((x-.185)/.03)**2)-.0015, pucker=.0004)
    off = lambda pts, d: [(y+d, z) for y, z in pts]
    e2 = off(e, .0300); w2 = lambda t: w(t)-.0035
    Quilt('lumbar_flange', e2, e2, w2, lambda x, t: 0*x, lambda x, t: .030, r_edge=.008, r_ends=(.004, .004), n=80, out=1, edge_stitch=(.0035, .12, .97, 2.5), pucker=.0003)

    # --- headrest: draped over the top, open wedge at the sides, thicker centre panel
    e = [(.3230, .9470), (.3190, .9580), (.3030, .9665), (.2850, .9690), (.2660, .9655), (.2360, .9480), (.2170, .9160), (.2080, .8800), (.2050, .8480), (.2085, .8200), (.2190, .7970)]
    c = [(.3265, .9540), (.3245, .9740), (.3090, .9890), (.2850, .9945), (.2600, .9890), (.2280, .9640), (.2010, .9220), (.1860, .8800), (.1800, .8420), (.1830, .8130), (.1960, .7950)]
    seam = interp([0, .18, .35, .5, .65, .8, 1], [.1745, .1740, .172, .164, .152, .138, .124])
    def crown(x, t): s0 = seam(t); return np.where(x < s0, .60+.40*np.maximum(1-(x/s0)**2, 0)**.8, .42*ss(P['head_w'], s0, x)+.0)
    def thick(x, t):
        a = P['head_w']-abs(x); return .0125+ss(.012, .055, a)*.030
    wh = interp([0, .1, .25, .5, .8, 1], [P['head_w']-.006, P['head_w']-.002, P['head_w'], P['head_w']+.006, P['head_w']+.004, P['head_w']-.004])
    Quilt('headrest', e, c, wh, crown, thick, seam=seam, r_edge=.010, r_ends=(.004, .015), n=130, out=1, edge_stitch=(.0085, .03, .985, .5),
          sag=lambda x, t: np.stack([0*x, -.024*(1-np.minimum(x/P['head_w'], 1)**2)*ss(.55, 1, t)], -1), offset=lambda x, t: .0022*ss(.0, .02, np.abs(x-seam(t))), pucker=.0004)
    ep = inset(e, .0120, 1)[7:-1]
    Quilt('headrest_ply', ep, ep, lambda t: wh(t)-.0030, lambda x, t: 0*x, lambda x, t: float(np.interp(t, [0, .2, .8, 1], [.008, .012, .012, .006])), r_edge=.005, r_ends=(.004, .004), n=80, out=1, edge_stitch=(.0030, .12, .97, 2.5), pucker=.0004)

def build_seat():
    W = P['seat_w']
    # --- core box (side panels) with crowned lining underneath
    ys = np.r_[-.274+.045*(1-np.cos(np.linspace(0, np.pi/2, 26))), np.linspace(-.225, .165, 120), .179-.012*(1-np.sin(np.linspace(0, np.pi/2, 8)))[1:]]
    seamp = crom([(-.2470, .4530), (-.2610, .4640), (-.2650, .4870), (-.2590, .5000), (-.2470, .5080), (-.2350, .5120), (-.2000, .5125), (-.1460, .5110), (-.1120, .5100), (-.0800, .5080)], 120)
    def side(y, z):                                        # soft leather side wall with a sewn seam near its edge
        y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); d = np.hypot(y[..., None]-seamp[:, 0], z[..., None]-seamp[:, 1]); j = d.argmin(-1); d = d.min(-1)
        pk = np.sin(j*.62+2*np.sin(j*.17))*np.exp(-np.maximum(d-.001, 0)/.012)
        return W+.0010*noise3(np.stack([0*y+.3, y*1.5, z*1.5], -1))-.0014*np.exp(-(d/.0022)**2)+.0006*pk*ss(.001, .004, d)
    rings = []; lin = []
    for y in ys:
        k = np.clip((-.229-y)/.045, 0, 1); d = .045*(1-math.sqrt(1-k*k)); kr = np.clip((y-.167)/.012, 0, 1); d2 = .012*(1-math.sqrt(1-kr*kr))
        top = np.interp(y, [-.274, -.16, .0, .179], [.5230, .5230, .5080, .5000])-d-d2; bot = np.interp(y, [-.274, .124, .179], [.4500, .4370, .4270])+d*.55+d2
        top = max(top, bot+.018); cr = np.interp(y, [-.25, .179], [.028, .022]); rr = .008
        under = lambda x: bot-cr*(1-(np.abs(x)/W)**2.4)
        zs = np.linspace(bot+.004, top-rr, 44); xb = np.linspace(-1, 1, 31)*(W-.004-d2); a = np.radians(np.linspace(0, 90, 7))[1:]
        R_ = np.vstack([np.stack([side(y, zs)-d2, zs], 1), np.stack([W-d2-rr+rr*np.cos(a), top-rr+rr*np.sin(a)], 1)])
        L_ = (R_*[-1, 1])[::-1]; lp = np.vstack([np.stack([xb, under(xb)], 1), R_, L_])
        rings.append(np.stack([lp[:, 0], np.full(len(lp), y), lp[:, 1]], 1))
        if y > -.245 and y < .172:
            x = np.linspace(-1, 1, 61)*(W-.003+.0007*math.sin(y*170+2*math.sin(y*47))); zz = under(np.clip(x, -W, W))-.0012-.0009*np.sin(y*260+x*30)*(np.abs(x) > W-.03)
            lin.append(np.vstack([np.stack([x, np.full(61, y), zz], 1), np.stack([x, np.full(61, y), zz+.0022], 1)[::-1]]))
    loft('seat_core', rings, 'leather', 60, tile=TILE['leather']); loft('seat_lining', lin, 'lining', 50)
    for sg in (-1, 1): stitches([(sg*(side(y, z)+.0006), y, z) for y, z in seamp], (sg, 0, 0))
    for sg in (-1, 1):                                     # rear corner seams
        stitches([(sg*(W-.020), .1792, z) for z in np.linspace(.432, .490, 20)], (0, 1, 0))
    # --- gusset band between core and cushion
    e = [(-.1200, .5130), (-.0900, .5195), (-.0400, .5290), (.0, .5313), (.0420, .5293), (.0830, .5230), (.1240, .5130), (.1540, .5010)]
    Quilt('seat_gusset', e, e, lambda t: W-.0030, lambda x, t: 0*x, lambda x, t: .030, r_edge=.010, r_ends=(.004, .004), n=80, out=-1, edge_stitch=(.0022, .02, .98, 3.), pucker=.0004)
    # --- rear seat cushion
    e = [(-.1190, .5060), (-.1150, .5240), (-.0990, .5370), (-.0660, .5480), (-.0410, .5520), (.0, .5540), (.0420, .5520), (.0830, .5440), (.1240, .5280), (.1490, .5110), (.1590, .4980)]
    c = [(-.1190, .5060), (-.1150, .5230), (-.0990, .5325), (-.0660, .5370), (-.0410, .5380), (.0, .5385), (.0420, .5390), (.0830, .5400), (.1240, .5400), (.1500, .5330), (.1620, .5180)]
    Quilt('seat_cushion', e, c, interp([0, .1, .5, .85, 1], [W-.004, W-.001, W+.001, W-.002, W-.012]), lambda x, t: ss(.190, .100, x), lambda x, t: .029,
          seam=interp([0, .5, 1], [.128, .124, .121]), r_edge=.020, r_ends=(.012, .014), n=100, out=-1, edge_stitch=(.0035, .06, .96, 1.4), pucker=.0006)
    # --- front roll (waterfall edge) with open side layers
    e = [(-.1120, .5120), (-.1220, .5270), (-.1440, .5390), (-.1650, .5450), (-.1890, .5490), (-.2140, .5475), (-.2470, .5410), (-.2670, .5320), (-.2840, .5140), (-.2910, .4900), (-.2890, .4680), (-.2770, .4490), (-.2520, .4390), (-.2300, .4380)]
    c = [(-.1080, .5120), (-.1180, .5310), (-.1460, .5480), (-.1770, .5545), (-.1990, .5550), (-.2210, .5520), (-.2520, .5420), (-.2780, .5260), (-.3030, .5030), (-.3130, .4760), (-.3130, .4540), (-.3040, .4330), (-.2860, .4165), (-.2600, .4100), (-.2300, .4105)]
    R = P['roll_w']; wr = interp([0, .12, .35, .55, .70, .82, .92, 1], [W-.002, W+.004, R-.005, R, R, R-.008, R-.022, R-.034])
    seam = interp([0, .15, .4, .6, .8, 1], [.160, .163, .167, .169, .168, .164])
    def crown(x, t): s0 = seam(t); return np.where(x < s0, .62+.38*np.maximum(1-(x/s0)**2, 0)**.7, .62*ss(wr(t), s0-.004, x)**.8)
    Quilt('seat_roll', e, c, wr, crown, lambda x, t: .0125+ss(.012, .05, wr(t)-abs(x))*.022, seam=seam, r_edge=.010, r_ends=(.010, .006), n=150, out=1,
          edge_stitch=(.0085, .03, .97, .5), offset=lambda x, t: .0015*ss(0, .03, np.abs(x-seam(t)))+.0009*np.sin(x*150+2*np.sin(x*41))*ss(.78, .95, t), pucker=.0004)
    ep = inset(e, .0120, 1)[3:-2]
    Quilt('seat_roll_ply', ep, ep, lambda t: wr(t)-.0040, lambda x, t: 0*x, lambda x, t: .010, r_edge=.005, r_ends=(.004, .004), n=90, out=1, edge_stitch=(.0030, .04, .97, 2.5), pucker=.0004)

# ------------------------------------------------------------------ BUILD / EXPORT
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_materials(); build_base(); build_column(); build_mechanism(); build_arm(); build_back(); build_seat()
    new_obj('stitching', STITCH[0], STITCH[1], 'thread', smooth=80)

def bounds():
    lo, hi = np.full(3, 9.), np.full(3, -9.)
    for o in bpy.data.objects:
        c = np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); a, b = c.min(0), c.max(0)
        print(f'{o.name:18s} {a.round(3)} {b.round(3)} tris {sum(len(p.vertices)-2 for p in o.data.polygons)}'); lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    return lo, hi

def fit():
    """remove the last sub-percent deviation from the required overall size, centre in X/depth, feet on 0"""
    lo, hi = bounds(); s = np.array([P['width'], P['depth'], P['height']])/(hi-lo); c = np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]])
    print('size before fit', (hi-lo).round(4), 'scale', s.round(4)); assert abs(s-1).max() < .02, 'parameters drifted from the required size'
    M = Matrix.Diagonal((*s, 1)) @ Matrix.Translation(-Vector(c))
    for o in bpy.data.objects: o.data.transform(M); o.data.update()
    return c, s

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/work/result.glb'
    build(); fit()
    root = bpy.data.objects.new('office_chair', None); bpy.context.collection.objects.link(root)
    for o in bpy.data.objects:
        if o is not root: o.parent = root
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_image_format='AUTO', export_materials='EXPORT')
    print('written', out)
