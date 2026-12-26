"""Parametric plywood/acacia counter stool  ->  result.glb (+ stool.blend with live modifiers)

  blender -b --factory-startup -P build_stool.py [-- --set overall_width=0.45 --set seat_thickness=0.018 --out x.glb]

Design axes: x = right, y = up, z = front (metres).  Blender axes: X = x, Y = -z, Z = y; the glTF
exporter turns that back into Y up / front +Z.  All colour, roughness and normal maps are computed below
with numpy noise; no image file is read.
"""
import bpy, bmesh, sys, math, os
import numpy as np

# ------------------------------------------------------------------ PARAMETERS
P = dict(
    overall_width=0.500, overall_height=0.650, overall_depth=0.500,
    # --- bent plywood seat
    seat_width=0.3837,          # across x
    seat_underside=0.581,       # height of the flat underside
    seat_thickness=0.0154,
    seat_front=0.1890,          # z of the front edge
    seat_back=0.2235,           # -z of the outer face of the raised edge, at its top
    seat_front_radius=0.032, seat_lip_radius=0.024,     # rounded corners
    bend_radius=0.060, bend_ease=0.080, bend_angle=80.0, # outer radius, ease-in length, final angle (deg)
    seat_edge_round=0.0010,
    # --- legs (outer / inner faces; straight taper below the knee, straight inside above it)
    leg_top_outer_x=0.1501, leg_top_inner_x=0.1043,
    leg_top_outer_z=0.1558, leg_top_inner_z=0.1136,
    leg_foot_x=0.0274, leg_foot_z=0.0259,               # foot section
    knee_height=0.523, knee_blend=0.050,                # where the inside taper starts, softness of that corner
    leg_edge_round=0.0018,
    # --- aprons under the seat
    apron_bottom=0.531, apron_thickness=0.018,
    apron_face_z=0.1469, apron_face_x=0.1416,           # outer faces
    # --- stretchers
    fb_rail_bottom=0.1802, fb_rail_top=0.2091, fb_rail_face_z=0.2094,      # front + back (lower)
    side_rail_bottom=0.2217, side_rail_top=0.2506, side_rail_face_x=0.2020, # sides (higher)
    rail_thickness=0.018, rail_edge_round=0.0015,
    joint_embed=0.004,          # how far rails run into the legs
    texture_scale=1.0,          # 1 = 2048 px maps
)
X_DIMS = ('seat_width', 'leg_top_outer_x', 'leg_top_inner_x', 'leg_foot_x', 'apron_face_x', 'side_rail_face_x')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result.glb')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
over = {}
for a, b in zip(argv, argv[1:]):
    if a == '--set': k, v = b.split('='); assert k in P, k; over[k] = float(v)
    if a == '--out': OUT = os.path.abspath(b)
if 'overall_width' in over:      # x dimensions follow the width unless given explicitly
    f = over['overall_width'] / P['overall_width']
    for k in X_DIMS: P[k] *= f
P.update(over)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
def B(x, y, z): return (x, -z, y)

# ------------------------------------------------------------------ PROCEDURAL WOOD
def _hash(ix, iy, seed):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff
    n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 13)) & 0xffffff) / float(0xffffff)

def noise(x, y, seed):
    """smooth value noise, -1..1"""
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy)
    a, b = _hash(ix, iy, seed), _hash(ix+1, iy, seed)
    c, d = _hash(ix, iy+1, seed), _hash(ix+1, iy+1, seed)
    return 2*((a+(b-a)*fx) + ((c+(d-c)*fx) - (a+(b-a)*fx))*fy) - 1

def sstep(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def srgb(*c): return np.array(c, float)/255.0

def wood(u, v, seed, base, dark, light, bands=1.0, knots=()):
    """u along the grain, v across (metres) -> (sRGB colour, height). knots: (u, v, length, width)"""
    u = u.astype(np.float64); v = v.astype(np.float64)
    core = np.zeros_like(u)
    for ku, kv, kl, kw in knots:                  # grain flows round the knot
        du, dv = (u-ku)/kl, (v-kv)/kw
        r2 = du*du+dv*dv + .25*noise(u*70, v*110, seed+15)*np.exp(-(du*du+dv*dv)*.5)
        v = v - (v-kv)*0.75*np.exp(-r2*0.55)
        core = np.maximum(core, np.exp(-(np.maximum(r2, 0)*1.3)**1.6))
    w = v + 0.0035*noise(u*5, v*14, seed+1) + 0.0008*noise(u*24, v*60, seed+2)
    broad = noise(u*1.6, w*42, seed+3)*.6 + noise(u*2.5, w*110, seed+4)*.4
    mid = noise(u*5, w*330, seed+5)*.6 + noise(u*9, w*800, seed+6)*.4
    fine = noise(u*38, w*2100, seed+7)
    pores = sstep(.30, .95, noise(u*210, w*2600, seed+8)) * sstep(-.7, .5, noise(u*8, w*120, seed+9))
    fibre = noise(u*75, w*1500, seed+13)*.6 + noise(u*420, w*2400, seed+14)*.4
    cloud = noise(u*22, v*32, seed+10)*.5 + noise(u*70, v*90, seed+11)*.5
    t = bands*.62*broad + .34*mid + .14*fine + .13*cloud + .20*fibre
    t = np.clip(t, -1, 1)[..., None]
    col = np.where(t < 0, base + (base-dark)*t, base + (light-base)*t)
    col = col*(1 - pores[..., None]*np.array([.17, .20, .24]))
    if knots:
        rings = .5+.5*np.sin(core*16+2*noise(u*160, v*160, seed+12))
        k = core[..., None]
        k = np.clip(k*1.25, 0, 1)*.86
        col = col*(1-k) + srgb(70, 34, 13)*(.55+.8*rings[..., None])*k
    return col, -pores*.8 + .25*fine - .5*core

def material(name, col, h, rough, px, bump, extra_rough=.12):
    """col HxWx3 sRGB, h height; row 0 = v 0"""
    H, W, _ = col.shape
    def img(nm, rgb, cs):
        im = bpy.data.images.new(nm, W, H, alpha=False); im.colorspace_settings.name = cs
        a = np.ones((H, W, 4), np.float32); a[..., :3] = np.clip(rgb, 0, 1)
        im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); return im
    gy, gx = np.gradient(h*bump, px)
    n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    r = np.clip(rough - extra_rough*np.minimum(h, 0), 0, 1)
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    def tex(im):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; return t
    nt.links.new(tex(img(name+'_color', col, 'sRGB')).outputs[0], bs.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex(img(name+'_orm', np.stack([np.ones_like(r), r, np.zeros_like(r)], -1), 'Non-Color')).outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[1], bs.inputs['Roughness'])
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(tex(img(name+'_normal', n*.5+.5, 'Non-Color')).outputs[0], nm.inputs['Color'])
    nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value = 0; bs.inputs['IOR'].default_value = 1.5
    return m

# ------------------------------------------------------------------ SEAT PROFILE (z, y) of the underside
class Profile:
    def __init__(s):
        t = P['seat_thickness']; n = 6000; ds = .30/n
        q = (np.arange(n)+.5)*ds
        k = np.clip(q/max(P['bend_ease'], 1e-6), 0, 1)/P['bend_radius']
        a = np.minimum(np.cumsum(k)*ds, math.radians(P['bend_angle']))
        run = np.r_[0, np.cumsum(np.cos(a))*ds]; rise = np.r_[0, np.cumsum(np.sin(a))*ds]; a = np.r_[0, a]
        need = P['overall_height'] - P['seat_underside']
        i = int(np.searchsorted(rise, need))
        s.q, s.run, s.rise, s.ang = np.arange(i+1)*ds, run[:i+1], rise[:i+1], a[:i+1]
        s.z0 = -P['seat_back'] + s.run[-1]            # where the flat part ends
        s.flat = P['seat_front'] - s.z0
        s.length = s.flat + s.q[-1]; s.t = t
        s.cut = t*math.cos(s.ang[-1])/math.sin(s.ang[-1])   # rim is cut level
    def at(s, d, side):
        """d = distance from front edge along the sheet, side 0 = underside, 1 = top"""
        q = d - s.flat
        if q <= 0: return s.z0 - q, P['seat_underside'] + side*s.t
        r, h, a = (np.interp(q, s.q, k) for k in (s.run, s.rise, s.ang))
        z, y = s.z0 - r, P['seat_underside'] + h
        if side:
            z += math.sin(a)*s.t; y += math.cos(a)*s.t
            sh = -s.cut*max(0, 1-(s.length-d)/.03)
            z += -math.cos(a)*sh; y += math.sin(a)*sh
        return z, y
    def under(s, z):
        return P['seat_underside'] + (np.interp(s.z0-z, s.run, s.rise) if z < s.z0 else 0.0)
prof = Profile()

# ------------------------------------------------------------------ MESH HELPERS
def make_object(name, verts, faces, uvs, mats, slots, bevel, segments=2, angle=35):
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(*v) for v in verts], [], faces)
    uv = me.uv_layers.new(name='UVMap').data
    for poly, fu, sl in zip(me.polygons, uvs, slots):
        poly.material_index = sl; poly.use_smooth = True
        for li, c in zip(poly.loop_indices, fu): uv[li].uv = c
    for m in mats: me.materials.append(m)
    bm = bmesh.new(); bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), name
    vol = bm.calc_volume(signed=True); assert vol > 0, (name, vol)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    b = ob.modifiers.new('EdgeRound', 'BEVEL')
    b.width = bevel; b.segments = segments; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle)
    b.harden_normals = True; b.use_clamp_overlap = True; b.loop_slide = True
    return ob

def bbox():
    dg = bpy.context.evaluated_depsgraph_get(); lo, hi = np.full(3, 9.), np.full(3, -9.)
    for ob in scene.objects:
        if ob.type != 'MESH': continue
        e = ob.evaluated_get(dg); m = e.to_mesh()
        c = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
        lo = np.minimum(lo, c.min(0)); hi = np.maximum(hi, c.max(0)); e.to_mesh_clear()
    return lo, hi

# ------------------------------------------------------------------ SEAT
def build_seat(mats):
    W, L = P['seat_width']/2, prof.length
    rf, rb = P['seat_front_radius'], P['seat_lip_radius']
    ph = np.linspace(0, math.pi/2, 12)
    st = set(np.round(rf*(1-np.cos(ph)), 7)) | set(np.round(L - rb*(1-np.cos(ph)), 7))
    st |= set(np.round(np.linspace(rf, prof.flat, 6), 7))
    st |= {round(float(x), 7) for x in np.linspace(prof.flat, L, 40) if x < L-rb*1.02}
    st = sorted(st)
    st = [d for i, d in enumerate(st) if i in (0, len(st)-1) or d-st[i-1] > 1e-5]
    def half(d):
        if d < rf: return W - rf + math.sqrt(max(0, rf*rf-(rf-d)**2))
        if d > L-rb: return W - rb + math.sqrt(max(0, rb*rb-(d-L+rb)**2))
        return W
    nc, ns = 12, len(st); cj = np.linspace(-1, 1, nc+1)
    V = []; idx = {}
    for side in (0, 1):
        for i, d in enumerate(st):
            z, y = prof.at(d, side)
            for j, c in enumerate(cj):
                idx[side, i, j] = len(V); V.append((c*half(d), y, z))
    F, U, S = [], [], []
    def suv(i, j): return (cj[j]*half(st[i])/(2*W)+.5, st[i]/L)
    for i in range(ns-1):
        for j in range(nc):
            q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
            F.append([idx[1, a, b] for a, b in q]); U.append([suv(a, b) for a, b in q]); S.append(0)
            F.append([idx[0, a, b] for a, b in q[::-1]]); U.append([suv(a, b) for a, b in q[::-1]]); S.append(1)
    # ply edge: walk round the rim
    ring = [(0, j) for j in range(nc)] + [(i, nc) for i in range(ns-1)] + \
           [(ns-1, j) for j in range(nc, 0, -1)] + [(i, 0) for i in range(ns-1, 0, -1)]
    pts = np.array([V[idx[0, a, b]] for a, b in ring + ring[:1]])
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; run /= run[-1]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k+1) % len(ring)]
        F.append([idx[0, *a], idx[0, *b], idx[1, *b], idx[1, *a]])
        U.append([(run[k], 0), (run[k+1], 0), (run[k+1], 1), (run[k], 1)]); S.append(2)
    return make_object('Seat_BentPlywood', V, F, U, mats, S, P['seat_edge_round'])

# ------------------------------------------------------------------ FRAME (atlas: grain along U)
ATLAS_U, STRIP = 0.640, 0.0580            # metres per atlas width / strip height
N_STRIPS = 16 + 4                         # 16 leg faces, 4 rows with two rails each
def auv(strip, along, across): return (along/ATLAS_U, (strip + .5 + across/STRIP)/N_STRIPS)

def knee(y, foot, top):
    """inside face: straight taper from the foot up to knee_height, then vertical, softly blended"""
    k, b = P['knee_height'], P['knee_blend']
    m = (top-foot)/k; d = y-k
    if d <= -b/2: return top + m*d
    if d >= b/2: return top
    return top - m*(b/2-d)**2/(2*b)

def leg_faces(y, foot):
    f = y/P['seat_underside']
    xo = foot[0] + (P['leg_top_outer_x']-foot[0])*f; zo = foot[1] + (P['leg_top_outer_z']-foot[1])*f
    return xo, knee(y, foot[0]-P['leg_foot_x'], P['leg_top_inner_x']), zo, knee(y, foot[1]-P['leg_foot_z'], P['leg_top_inner_z'])

def build_leg(name, sx, sz, n, mat, foot):
    k, b = P['knee_height'], P['knee_blend']
    ys = [0, .12, .24, .36] + list(np.linspace(k-b/2, min(k+b/2, P['seat_underside']-.004), 11)) + [None]
    V, F, U = [], [], []
    for y in ys:
        xo, xi, zo, zi = leg_faces(P['seat_underside'] if y is None else y, foot)
        for x, z in ((xo, zo), (xi, zo), (xi, zi), (xo, zi)):   # faces: 0 = front/back, 1 = inner x, 2 = inner z, 3 = outer x
            V.append((sx*x, y if y is not None else prof.under(sz*z)+.001, sz*z))
    flip = sx*sz < 0
    for r in range(len(ys)-1):
        for f in range(4):
            g = (f+1) % 4
            q = [r*4+f, r*4+g, r*4+4+g, r*4+4+f]
            # across the face, measured from the outer plane so the grain follows the leg's outer edge
            def uv(i):
                a, c, p = V[i], i % 4, V[i-i % 4]
                if f in (0, 2): w = abs(p[0])-abs(a[0])
                else: w = abs(p[2])-abs(a[2])
                return auv(n*4+f, a[1]+.02, w-.0225)
            u = [uv(i) for i in q]
            if not flip: q, u = q[::-1], u[::-1]
            F.append(q); U.append(u)
    e = len(V)-4
    for q in ([3, 2, 1, 0], [e, e+1, e+2, e+3]):
        u = [auv(n*4+2, .02+abs(V[i][0]-V[0][0]), abs(V[i][2]-V[0][2])-.012) for i in q]
        if not flip: q, u = q[::-1], u[::-1]
        F.append(q); U.append(u)
    return make_object(name, V, F, U, [mat], [0]*len(F), P['leg_edge_round'])

def build_rail(name, axis, sign, face, thick, y0, y1, slot, mat, foot, under_seat=False):
    """bar along x (axis 0) or z (axis 1); ends are cut to the slope of the legs' inside faces"""
    V = []
    for end in (-1, 1):
        for y, o in ((y0, face), (y1, face), (y1, face-thick), (y0, face-thick)):
            _, xi, _, zi = leg_faces(min(y, P['seat_underside']), foot)
            l = end*((xi, zi)[axis] + P['joint_embed'])
            yy = y
            if under_seat and y == y1: yy = prof.under(sign*o if axis == 0 else l) + .001
            V.append((l, yy, sign*o) if axis == 0 else (sign*o, yy, l))
    F = [[a, (a+1) % 4, (a+1) % 4+4, a+4] for a in range(4)] + [[3, 2, 1, 0], [4, 5, 6, 7]]
    off = [0, .4*(y1-y0), -.1*(y1-y0), -.3*(y1-y0)]
    row, col = slot; U = []
    for k, q in enumerate(F):
        us = []
        for i in q:
            p = V[i]; al = (p[0] if axis == 0 else p[2]) + (.155 if col == 0 else .475)
            th = p[2] if axis == 0 else p[0]
            ac = (p[1]-(y0+y1)/2) if k in (0, 2, 4, 5) else (abs(th)-face+thick/2)
            if k > 3: al = al + (abs(th)-face)*.5
            # rails longer than their half of the atlas are compressed slightly along the grain
            al = min(max(al*1.0, .002), ATLAS_U-.002)
            us.append(auv(16+row, al, ac))
        U.append(us)
    ob_try = (np.cross(np.subtract(V[F[0][1]], V[F[0][0]]), np.subtract(V[F[0][3]], V[F[0][0]])))
    out = np.zeros(3); out[2 if axis == 0 else 0] = sign
    if np.dot(ob_try, out) < 0: F = [q[::-1] for q in F]; U = [u[::-1] for u in U]
    return make_object(name, V, F, U, [mat], [0]*len(F), P['rail_edge_round'])

# ------------------------------------------------------------------ TEXTURES
ts = P['texture_scale']
def grid(w, h, W, H):
    return np.meshgrid((np.arange(W)+.5)/W*w, (np.arange(H)+.5)/H*h)

def seat_textures():
    N = int(2048*ts); w, L = P['seat_width'], prof.length
    X, D = grid(1.0, 1.0, N, N)                        # x fraction, distance fraction from the front
    x, d = X*w, D*L
    base, dark, light = srgb(150, 93, 38), srgb(92, 52, 17), srgb(188, 128, 60)
    col, h = wood(d, x, 11, base, dark, light, .8)
    # broad flitch tones + sapwood streaks running from the raised edge to the front
    tone = .07*noise(X*7, D*.8, 71) + .05*noise(X*17+.4*noise(D*3, X*3, 74), D*1.2, 72)
    col = col*(1+tone[..., None])
    wob = .006*noise(D*5, X*2, 73) + .0015*noise(D*30, X*20, 75)
    pale = srgb(198, 142, 68)
    def streak(c0, c1, w0, end, amt, soft):
        c = c0 + (c1-c0)*(1-D) + wob; hw = w0*.5*np.sqrt(np.clip((D-end)/(1-end), 0, 1))**1.0
        e = X-c
        return amt*sstep(-hw-soft, -hw+soft*.3, e)*(1-sstep(hw-.0015, hw+.0025, e))*sstep(end, end+.05, D)
    m = streak(.476, .545, .056, .20, .80, .012) + streak(.195, .17, .035, -.4, .28, .02) + streak(.835, .85, .055, -.3, .32, .02)
    lum = (col.mean(-1, keepdims=True)/base.mean())
    col = col*(1-m[..., None]) + pale*lum*m[..., None]
    for kx, kd in ((.27, .52), (.40, .66), (.63, .28)):       # pin knots
        r = np.hypot((x-kx*w)/.0013, (d-kd*L)/.0024); col = col*(1-np.exp(-r*r)[..., None]*np.array([.55, .66, .75]))
    top = material('SeatVeneerTop', col, h, .36, w/N, 4e-5)

    col, h = wood(d, x, 37, srgb(140, 91, 37), srgb(90, 54, 18), srgb(174, 119, 53), .8)
    col = col*(1+(.08*noise(X*8, D*.9, 81))[..., None])
    s = X + .004*noise(D*4, X*2, 82)
    m = .6*sstep(.176, .182, s)*(1-sstep(.224, .230, s)) + .22*sstep(.80, .83, s)*(1-sstep(.835, .84, s))
    col = col*(1-m[..., None]) + srgb(190, 138, 64)*(col.mean(-1, keepdims=True)/.373)*m[..., None]
    under = material('SeatVeneerUnder', col, h, .42, w/N, 4e-5)

    # ply edge: long-grain plies (light) alternate with end-grain plies and dark glue lines
    WN, HN = int(4096*ts), int(128*ts); per = 1.72
    U, T = grid(per, 1.0, WN, HN)
    fade = 1-sstep(per-.03, per, U)                    # closes the loop seamlessly
    nz = lambda a, b, s: noise(U*a, T*b, s)*fade + noise((U-per)*a, T*b, s)*(1-fade)
    Tw = T + .018*nz(9, 2, 91) + .010*nz(45, 3, 92)
    n = 9; q = Tw*n; ply = np.floor(np.clip(q, 0, n-1e-6)); fr = q-ply
    odd = (ply % 2)[..., None]
    c = srgb(194, 137, 72)*(1-odd) + srgb(166, 110, 52)*odd
    c = c*(1+.10*(_hash(ply, ply*0, 93)-.5))[..., None]
    streaks = .10*nz(30, 60, 94) + .07*nz(120, 100, 95); c = c*(1+streaks[..., None])
    speck = sstep(.35, .9, nz(900, 90, 96)); c = c*(1-(.20*speck*(ply % 2))[..., None])
    glue = np.exp(-((np.minimum(fr, 1-fr))/.13)**2)*(.6+.4*nz(14, 9, 97))
    inner = sstep(.25, .75, q)*(1-sstep(n-.75, n-.25, q)); glue = glue*inner
    c = c*(1-.36*glue[..., None])
    fk = np.hypot((U-.345)/.004, (T-.55)/.22); c = c*(1-np.exp(-fk**2)[..., None]*np.array([.40, .52, .66]))     # small knot, front edge
    edge = material('SeatPlyEdge', c, -glue*.6, .45, per/WN, 3e-5)
    return [top, under, edge]

def frame_texture():
    W, hs = int(2048*ts), int(176*ts); cols, hts = [], []
    base, dark, light = srgb(131, 91, 38), srgb(72, 49, 18), srgb(174, 124, 57)
    rng = np.random.default_rng(5)
    for s in range(N_STRIPS):
        u, v = grid(ATLAS_U, STRIP, W, hs); v = v-STRIP/2
        tint = np.array([1+.07*rng.uniform(-1, 1)]*3)*(1+.025*rng.uniform(-1, 1, 3))
        leg, f = divmod(s, 4); kn = ()
        if s == 0: kn = ((.060, -.0095, .0150, .0080),)          # front-left foot, front face
        if s == 5: kn = ((.150, -.0100, .009, .0045),)            # front-right leg, inside face
        if s == 11: kn = ((.290, .0010, .012, .0050),)           # rear-left leg
        c, h = wood(u+s*3.1, v+s*.7, 100+s*20, base, dark, light, 1.15,
                    [(a+s*3.1, b+s*.7, l, w) for a, b, l, w in kn])
        if s < 16 and f in (1, 3):                               # legs are glued up from two boards
            c2, h2 = wood(u+s*3.1+9, v+s*.7+.3, 107+s*20, srgb(145, 102, 48), dark, light, .8)
            seam = v + .0025*noise(u*3, v*0+s, 400+s) - (-.0015 + .012*(1-u/.6))
            m = sstep(-.0004, .0004, seam)[..., None]
            c = c*(1-m)*.94 + c2*m
            line = np.exp(-(seam/.0011)**2)[..., None]*.45; c = c*(1-line) + srgb(184, 132, 72)*line
            h = h*(1-m[..., 0]) + h2*m[..., 0]
        cols.append(c*tint); hts.append(h)
    return material('AcaciaFrame', np.concatenate(cols), np.concatenate(hts), .44, ATLAS_U/W, 4e-5)

# ------------------------------------------------------------------ ASSEMBLY
def build(mats, wood_mat, foot):
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)      # removes their objects too
    build_seat(mats)
    for n, (nm, sx, sz) in enumerate((('Leg_FrontLeft', -1, 1), ('Leg_FrontRight', 1, 1), ('Leg_RearLeft', -1, -1), ('Leg_RearRight', 1, -1))):
        build_leg(nm, sx, sz, n, wood_mat, foot)
    a0, a1, at = P['apron_bottom'], P['seat_underside'], P['apron_thickness']; rt = P['rail_thickness']
    fb = (P['fb_rail_face_z'], rt, P['fb_rail_bottom'], P['fb_rail_top'])
    sd = (P['side_rail_face_x'], rt, P['side_rail_bottom'], P['side_rail_top'])
    R = lambda *a, **k: build_rail(*a, **k, mat=wood_mat, foot=foot)
    # atlas rows hold one long stretcher (U centre .155 / .475) each side
    R('Apron_Front', 0, 1, P['apron_face_z'], at, a0, a1, (0, 0), under_seat=True)
    R('Apron_Back', 0, -1, P['apron_face_z'], at, a0, a1, (0, 1), under_seat=True)
    R('Apron_Left', 1, -1, P['apron_face_x'], at, a0, a1, (1, 0), under_seat=True)
    R('Apron_Right', 1, 1, P['apron_face_x'], at, a0, a1, (1, 1), under_seat=True)
    R('Stretcher_Front', 0, 1, *fb, (2, 0)); R('Stretcher_Back', 0, -1, *fb, (2, 1))
    R('Stretcher_Left', 1, -1, *sd, (3, 0)); R('Stretcher_Right', 1, 1, *sd, (3, 1))

seat_mats, frame_mat = seat_textures(), frame_texture()
foot = np.array([P['overall_width']/2, P['overall_depth']/2])
for _ in range(3):      # edge rounding trims the feet slightly: solve so the finished size is exact
    build(seat_mats, frame_mat, foot); lo, hi = bbox()
    foot = foot + [(P['overall_width']-(hi-lo)[0])/2, (P['overall_depth']-(hi-lo)[1])/2]
build(seat_mats, frame_mat, foot); lo, hi = bbox()
print('SIZE w/h/d', np.round((hi-lo)[[0, 2, 1]], 5), 'floor', round(lo[2], 6))
scene['parameters'] = {k: float(v) for k, v in P.items()}
if OUT.endswith('result.glb'): bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('result.glb', 'stool.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True, export_yup=True, export_tangents=False,
                          export_image_format='JPEG', export_image_quality=92, export_cameras=False, export_lights=False)
