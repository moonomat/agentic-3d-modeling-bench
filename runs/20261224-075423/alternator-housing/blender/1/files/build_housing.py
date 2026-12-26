"""Parametric alternator end-housing (slip-ring end) for Blender 4.5+.

    blender -b --python build_housing.py -- [result.glb]

All dimensions are millimetres in the frame of scan.glb as Blender imports it
(x right, y towards the hinge eye, z along the shaft axis).  Every shape is
built from the numbers in P and in the build functions: drafted / filleted
lofts of analytic 2D outlines, combined with booleans.  Nothing is read from
the scan.
"""
import bpy, bmesh, sys, os, math, time
import numpy as np

# ------------------------------------------------------------------ parameters
P = dict(
    # planes
    z_rim=-14.75, z_face=43.42, z_rib=47.35, z_hub=58.35, z_floor=39.45,
    z_pocket=30.28, z_lug_bot=35.35, z_eye=48.0, z_socket1=50.3, z_socket2=50.4,
    tilt=0.0105,                 # dz/dy of the machined rim and of the inner core
    yc=-21.5,                    # y about which the tilt is applied
    # outer shell
    wall_c=(-0.43, -22.02), wall_r=65.40, wall_r_top=64.98, wall_top_fillet=3.5,
    skirt_c=(-0.60, -22.10), skirt_r=68.62, skirt_z=(-3.6, -0.3),
    up_c=(-0.40, -21.95), up_r=69.95,
    # inner core
    core_c=(-0.53, -21.15), core_r=61.90, core_r_top=61.40, core_fillet=1.8,
    cskirt_c=(-0.60, -21.60), cskirt_r=66.32, cskirt_z=(-4.75, 0.1),
    core_up_c=(-0.60, -21.52), core_up_r=65.40, core_up_r_top=63.83,
    cskirt_up_c=(-0.63, -22.3), cskirt_up_r=67.9, cskirt_up_z=(-4.75, -2.8),
    pad_r=62.45, pad_c=(-0.45, -21.55),
    # bolt ears: centre, radius, hole centre
    ears=[((-1.85, -91.35), 7.80, (-2.0, -90.9), 2.8),       # last: counterbore radius
          ((60.45, 12.45), 7.80, (60.45, 12.6), 3.35),
          ((-59.85, 14.85), 7.80, (-60.15, 15.0), 3.3)],
    ear_z=5.35, ear_hole=2.45, ear_cbore_z=-10.4,
    # hub and bearing seat
    hub_c=(-0.45, -21.5), hub_r=21.75, hub_fillet=2.2,
    seat_c=(-0.42, -22.0), seat_r=16.02, seat_z=52.0, seat2_r=10.0, seat2_z=53.3,
    centre_hole=((-0.58, -21.8), 1.7),
    dimples=[(-11.05, -15.2), (10.65, -15.6), (-0.6, -34.2)],
    # eye
    eye_c=(1.23, 63.5), eye_r=5.0, eye_pad_r=13.9, eye_face_r=7.7,
    # round holes in the end face
    big_l=((-39.04, 1.86), 6.30), big_r=((39.06, 0.22), 6.30),
    side=((50.45, -22.55), 4.15), stud=((0.45, 23.45), 1.95),
    bush=((-19.05, -52.3), 6.03),
    bminus=((21.15, -61.0), 6.33), bminus_small=((17.12, -73.75), 2.17),
    # connector sockets
    s1_hole=((-53.08, -20.5), 5.0), s2_hole=((-1.52, -74.2), 5.05),
    s_floor=36.6, s_seat=35.45,
    tol=0.012,                   # chordal tolerance of curves
)
S = 0.001
TAU = 2 * math.pi

# ------------------------------------------------------------------ 2D outlines
class Outline:
    """Closed CCW polyline with a unit offset direction at every vertex."""
    def __init__(s, p, n): s.p, s.n = np.asarray(p, float), np.asarray(n, float)
    def at(s, d): return s.p + s.n * d

def _segs(r, a, tol=None):
    tol = tol or P['tol']
    step = min(2 * math.acos(max(0.0, 1 - tol / max(r, tol * 2))), math.radians(1.5 if r > 40 else 12))
    return max(2, int(math.ceil(abs(a) / step)))

def circle(c, r, n=None):
    n = n or max(16, _segs(r, TAU)); a = np.arange(n) / n * TAU
    d = np.c_[np.cos(a), np.sin(a)]
    return Outline(np.array(c) + d * r, d)

def rpoly(v):
    """Polygon [(x, y, corner_radius), ...] -> Outline with true arc corners."""
    v = [tuple(q) if len(q) == 3 else (*q, 0.5) for q in v]
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(v, v[1:] + v[:1])) < 0: v = v[::-1]
    pts, nrm = [], []
    for i, (x, y, r) in enumerate(v):
        c = np.array([x, y]); a = np.array(v[i-1][:2]); b = np.array(v[(i+1) % len(v)][:2])
        u = (a-c)/np.linalg.norm(a-c); w = (b-c)/np.linalg.norm(b-c)
        turn = -(u[0]*w[1]-u[1]*w[0]); half = math.acos(np.clip(u@w, -1, 1))/2   # turn>0: convex
        t = min(r/math.tan(half), .49*np.linalg.norm(a-c), .49*np.linalg.norm(b-c))
        r = t*math.tan(half); m = (u+w)/np.linalg.norm(u+w); o = c+m*r/math.sin(half)
        p0, p1 = c+u*t, c+w*t
        a0 = math.atan2(*(p0-o)[::-1]); da = (math.atan2(*(p1-o)[::-1])-a0+math.pi) % TAU-math.pi
        k = _segs(r, da); sg = 1 if turn > 0 else -1
        for j in range(k+1):
            d = np.array([math.cos(a0+da*j/k), math.sin(a0+da*j/k)]); pts.append(o+d*r); nrm.append(d*sg)
    return Outline(pts, nrm)

def rrect(x0, x1, y0, y1, r, rot=0.0):
    c = np.array([(x0+x1)/2, (y0+y1)/2]); a = math.radians(rot); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return rpoly([(*(c+R@(np.array(q)-c)), r) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])

def capsule_ol(a, b, h):
    a, b = np.array(a, float), np.array(b, float); w = math.atan2(*(b-a)[::-1]); k = _segs(h, math.pi)
    d = [(b, w-math.pi/2+math.pi*j/k) for j in range(k+1)]+[(a, w+math.pi/2+math.pi*j/k) for j in range(k+1)]
    n = np.array([[math.cos(t), math.sin(t)] for _, t in d])
    return Outline(np.array([o for o, _ in d])+n*h, n)

def sector(c, r, a0, a1, rin, k=None, slant=0.0, rs=62.0):
    """Annular sector (degrees); below radius rs the opening is wider by `slant` degrees at both ends."""
    a0, a1 = math.radians(a0), math.radians(a1); k = k or _segs(r, a1-a0); e = math.radians(slant)
    pol = [(r, a0+(a1-a0)*j/k) for j in range(k+1)]
    if e: pol.append((rs, a1+e))
    m = len(pol); pol += [(rin, a1+e-(a1-a0+2*e)*j/k) for j in range(k+1)]
    if e: pol.append((rs, a0-e))
    rr, t = np.array(pol).T; d = np.c_[np.cos(t), np.sin(t)]
    n = d.copy(); n[k+1:] = 0; n[m:m+k+1] = -d[m:m+k+1]
    return Outline(np.array(c)+d*rr[:, None], n)

# signed distance helpers, used where several members blend into one web
def sd_circle(c, r): return lambda x, y: np.hypot(x-c[0], y-c[1])-r
def sd_capsule(a, b, h):
    a, b = np.array(a, float), np.array(b, float); d = b-a
    def f(x, y):
        t = np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d), 0, 1)
        return np.hypot(x-a[0]-t*d[0], y-a[1]-t*d[1])-h
    return f
def sd_outline(o):
    A = o.p; B = np.roll(A, -1, 0)
    def f(x, y):
        x = np.asarray(x, float); best = np.full(x.shape, 1e9); ins = np.zeros(x.shape, bool)
        for (ax, ay), (bx, by) in zip(A, B):
            ex, ey = bx-ax, by-ay; l = ex*ex+ey*ey
            if l < 1e-14: continue
            t = np.clip(((x-ax)*ex+(y-ay)*ey)/l, 0, 1)
            best = np.minimum(best, (x-ax-t*ex)**2+(y-ay-t*ey)**2)
            if ay != by: ins ^= ((ay > y) != (by > y)) & (x < ex*(y-ay)/ey+ax)
        return np.where(ins, -1, 1)*np.sqrt(best)
    return f
def blend(r, *fs):
    """Union with circular fillets of radius r in the re-entrant corners."""
    def f(x, y):
        a = fs[0](x, y)
        for g in fs[1:]:
            b = g(x, y); a = np.maximum(r, np.minimum(a, b))-np.hypot(np.maximum(r-a, 0), np.maximum(r-b, 0))
        return a
    return f
def cut(r, a, b):
    g = blend(r, lambda x, y: -a(x, y), b)
    return lambda x, y: -g(x, y)

def contours(f, box, h=0.35, tol=None):
    """Iso-line f=0 as a list of Outlines (largest first; holes are reported too)."""
    tol = tol or P['tol']; x0, x1, y0, y1 = box
    X = np.arange(x0, x1+h, h); Y = np.arange(y0, y1+h, h)+1.7e-4
    V = f(*np.meshgrid(X, Y)); V[V == 0] = 1e-9; I = V < 0; nx = {}
    def ed(j, i, k):   # k: 0 horizontal, 1 vertical edge from node (j,i)
        return (j, i, k)
    J, K = np.nonzero((I[:-1, :-1] != I[:-1, 1:]) | (I[:-1, :-1] != I[1:, :-1]) | (I[:-1, :-1] != I[1:, 1:]))
    for j, i in zip(J.tolist(), K.tolist()):
        a, b, c, d = I[j, i], I[j, i+1], I[j+1, i+1], I[j+1, i]
        E = [(a, b, ed(j, i, 0)), (b, c, ed(j, i+1, 1)), (c, d, ed(j+1, i, 0)), (d, a, ed(j, i, 1))]
        out = [e for p, q, e in E if p and not q]; inn = [e for p, q, e in E if q and not p]
        for o, n in zip(out, inn): nx[o] = n
    def pos(e):
        j, i, k = e; a = V[j, i]; b = V[j, i+1] if k == 0 else V[j+1, i]; t = a/(a-b)
        return (X[i]+t*h, Y[j]) if k == 0 else (X[i], Y[j]+t*h)
    def grad(p, e=1e-3):
        g = np.c_[f(p[:, 0]+e, p[:, 1])-f(p[:, 0]-e, p[:, 1]), f(p[:, 0], p[:, 1]+e)-f(p[:, 0], p[:, 1]-e)]/(2*e)
        return g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    res = []
    while nx:
        s = next(iter(nx)); L = [s]; c = nx.pop(s)
        while c != s and c in nx: L.append(c); c = nx.pop(c)
        p = np.array([pos(e) for e in L])
        for _ in range(3): p = p-grad(p)*f(p[:, 0], p[:, 1])[:, None]
        keep = _dp(p, tol); p = p[keep]; n = grad(p); res.append(Outline(p, n))
    area = lambda o: .5*np.sum(o.p[:, 0]*np.roll(o.p[:, 1], -1)-np.roll(o.p[:, 0], -1)*o.p[:, 1])
    for o in res:
        if area(o) < 0: o.p = o.p[::-1]; o.n = o.n[::-1]; o.hole = True
        else: o.hole = False
    return sorted(res, key=lambda o: -abs(area(o)))

def _dp(p, tol):
    keep = {0, len(p)//2}; st = [(0, len(p)//2), (len(p)//2, len(p))]; q = np.vstack([p, p[:1]])
    while st:
        a, b = st.pop()
        if b-a < 2: continue
        d = q[b]-q[a]; m = q[a+1:b]-q[a]; l = np.hypot(*d)
        e = np.abs(d[0]*m[:, 1]-d[1]*m[:, 0])/l; i = int(e.argmax())
        if e[i] > tol: keep.add(a+1+i); st += [(a, a+1+i), (a+1+i, b)]
    return sorted(keep)

# ------------------------------------------------------------------ 3D solids
def bez(o0, z0, o1, z1, kind, k=4):
    """Quarter-round between two (offset, z) stations. 'h': leaves (o0,z0) horizontally, 'v': vertically."""
    r = []
    for j in range(k+1):
        t = j/k*math.pi/2
        a, b = (math.sin(t), 1-math.cos(t)) if kind == 'h' else (1-math.cos(t), math.sin(t))
        r.append((o0+(o1-o0)*a, z0+(z1-z0)*b))
    return r

def raised(z0, z1, root=1.4, top=1.5, draft=0.03, embed=0.5, top2=None):
    """Offset stack of a raised feature: root fillet, drafted side, rounded top edge."""
    h = z1-z0; zr, zt = z0+root, z1-(top2 or top); s = draft*max(zt-zr, 0)
    st = [(root, z0-embed)] if embed else []
    if root: st += bez(root, z0, 0, zr, 'h')
    else: st += [(0, z0)]
    st += bez(-s, zt, -s-top, z1, 'v')
    out = [st[0]]
    for q in st[1:]:
        if abs(q[0]-out[-1][0])+abs(q[1]-out[-1][1]) > 1e-4: out.append(q)
    return out

def hollow(z0, z1, root=1.4, top=1.2, draft=0.02, over=6):
    """Offset stack of a cutter for a pocket: rounded floor edge, draft, rounded mouth."""
    s = draft*(z1-z0-root-top)
    return bez(-root, z0, 0, z0+root, 'h')+bez(s, z1-top, s+top, z1+.02, 'v')+[(s+top, z1+over)]

def loft(name, ol, stack, tilt=None, ctr=None):
    """Skin an outline through (offset, z) stations. tilt: fn(z)->bool, ring follows the tilted plane."""
    n = len(ol.p); vs, fs = [], []
    for k, (d, z) in enumerate(stack):
        q = ol.at(d)
        if ctr: q = q+np.array(ctr(z))
        zz = np.full(n, z)
        if tilt and tilt(z): zz = zz+P['tilt']*(q[:, 1]-P['yc'])
        vs.append(np.c_[q, zz])
    for k in range(len(stack)-1):
        for i in range(n):
            j = (i+1) % n; fs.append((k*n+i, k*n+j, (k+1)*n+j, (k+1)*n+i))
    fs.append(tuple(range(n-1, -1, -1))); fs.append(tuple((len(stack)-1)*n+i for i in range(n)))
    if stack[-1][1] < stack[0][1]: fs = [f[::-1] for f in fs]
    return mesh(name, np.concatenate(vs), fs)

def flare(ol, z0, root):
    """Root fillet only, closed just inside the member it belongs to."""
    return loft('root', ol, [(root, z0-.6)]+bez(root, z0, 0, z0+root, 'h')+[(-.4, z0+root+.1)])

def lug_and_shell(lug, wc, wt): return contours(blend(.6, sd_circle(wc, wt-.04), sd_outline(lug)), (-75, 75, -103, 82))[0]

def cyl(name, c, prof, n=None):
    """Turned solid: prof = [(radius, z), ...]."""
    r0 = max(r for r, _ in prof); return loft(name, circle(c, r0, n), [(r-r0, z) for r, z in prof])

def mesh(name, v, f):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in np.asarray(v)], [], f); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def shear(ob, k=None):
    k = P['tilt'] if k is None else k; m = ob.data; a = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co', a)
    a = a.reshape(-1, 3); a[:, 2] += k*(a[:, 1]-P['yc']); m.vertices.foreach_set('co', a.ravel()); m.update(); return ob

def boolean(a, tools, op):
    tools = [t for t in tools if t]
    for t in tools:
        md = a.modifiers.new(t.name, 'BOOLEAN'); md.operation = op; md.solver = 'MANIFOLD'; md.object = t
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear(); a.data = me
    for t in tools: bpy.data.objects.remove(t)
    if not len(me.polygons): raise RuntimeError(f'{op} on {a.name} gave an empty mesh')
    return a
union = lambda a, *t: boolean(a, t, 'UNION')
minus = lambda a, *t: boolean(a, t, 'DIFFERENCE')
clip = lambda a, t: boolean(a, [t], 'INTERSECT')

# ------------------------------------------------------------------ the housing
def lug_outline():
    """Hinge lug: two tangents to the eye circle, ending in the tower corners."""
    c, r = np.array([1.2, 63.6]), 13.75
    def tang(q, side):
        q = np.array(q); d = c-q; L = np.hypot(*d); a = math.atan2(d[1], d[0])+side*math.asin(r/L); l = math.sqrt(L*L-r*r)
        return q+l*np.array([math.cos(a), math.sin(a)])
    R, L = (54.6, 19.6), (-54.4, 20.5); tr, tl = tang(R, -1), tang(L, 1)
    a0 = math.atan2(*(tr-c)[::-1]); a1 = math.atan2(*(tl-c)[::-1]) % TAU
    top = [(*(c+r*np.array([math.cos(a0+(a1-a0)*j/22), math.sin(a0+(a1-a0)*j/22)])), 40) for j in range(23)]
    global FLANK; FLANK = [tuple(np.array(q)+(np.array(t)-np.array(q))*.12)+(.5,) for q, t in ((R, tr), (L, tl))]
    return rpoly([(53.4, 9.5, 1), (54.7, 14.2, 2.0), (*R, 2.6)]+top+[(*L, 2.6), (-54.0, 15.6, 2.0), (-52.6, 11.0, 1)])

def build():
    p = P; T0 = time.time()
    step = lambda s: print(f'[{time.time()-T0:6.1f}s] {s}', flush=True)
    wc, wr, wt = p['wall_c'], p['wall_r'], p['wall_r_top']
    zf, zr, zl = p['z_face'], p['z_rib'], p['z_lug_bot']
    lug = lug_outline(); LUGBOX = (-75, 75, -103, 82)

    # --- outer shell -------------------------------------------------------
    f = p['wall_top_fillet']
    body = cyl('Housing', wc, [(wr-1, -12), (wr, -11), (wt+.1, 25)]+[(wt+d, z) for d, z in bez(0, zf-f, -f, zf, 'v', 7)])
    ears = [sd_capsule(e, (np.array(e)*.72+np.array(wc)*.28), r) for e, r, *_ in p['ears']]
    z0, (zs0, zs1) = p['z_rim'], p['skirt_z']
    ol = contours(blend(2.2, sd_circle(p['skirt_c'], p['skirt_r']), *ears), LUGBOX)[0]
    skirt = loft('skirt', ol, [(-.55, z0), (-.15, z0+.15), (0, z0+.55), (-.12, zs0), (-2.95, zs1), (-3.4, 1)], tilt=lambda z: z < -14)
    ol = contours(blend(2.0, sd_circle(wc, wr-.1), *ears), LUGBOX)[0]
    earup = loft('ears', ol, [(-.4, -13.5), (-.25, -12.5), (-.12, zs0)]+bez(-.28, p['ear_z']-1.4, -1.68, p['ear_z'], 'v'))
    # deeper arc below the lug: the ends lean outwards towards the rim
    a = sector(p['up_c'], p['up_r'], 42.6, 134.9, 55, 96); b = sector(p['up_c'], p['up_r'], 39.9, 138.0, 55, 96)
    n = len(a.p); w = [(0, z0, -.4), (.06, z0+.4, 0), (.4, 5, -.12), (.65, 20, -.06), (1, 36.5, .02)]
    vs = []
    for t, z, d in w:
        q = b.p*(1-t)+a.p*t+a.n*d; vs.append(np.c_[q, np.full(n, z)+(p['tilt']*(q[:, 1]-p['yc']) if z < -14 else 0)])
    fs = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(4) for i in range(n)]
    arc = mesh('upper arc', np.concatenate(vs), fs+[tuple(range(n-1, -1, -1)), tuple(4*n+i for i in range(n))])
    lower = loft('lug slab', lug, [(.15, zl), (.3, zl+.25), (.0, 43.0)])
    towers = loft('towers', rpoly([(53.4, 9.5, 1), (54.7, 14.2, 2.0), (54.6, 19.6, 2.6), FLANK[0], FLANK[1], (-54.4, 20.5, 2.6), (-54.0, 15.6, 2.0), (-52.6, 11.0, 1)]), [(-.1, z0+.5), (.35, z0+.95), (.3, 36)], tilt=lambda z: z < -13)
    union(body, skirt, earup, arc, lower, towers); step('shell')

    # casting gate remnant on the left flank of the lug
    c0, c1 = np.array([-14.6, 65.9]), np.array([-45.2, 31.4]); u = (c1-c0)/np.hypot(*(c1-c0)); nn = np.array([u[1], -u[0]])
    gate = lambda e0, e1, o: [(*(c0+u*e0-nn*4), .4), (*(c0+u*e0+nn*o), .8), (*(c1-u*e1+nn*o), .8), (*(c1-u*e1-nn*4), .4)]
    rings = [rpoly(gate(a, b, o)).p for a, b, o in ((0, 0, 1.0), (.6, .5, 1.1), (2.2, 1.8, .65), (3.0, 2.4, .2), (3.4, 2.8, -.6))]
    n = len(rings[0]); v = np.concatenate([np.c_[r, np.full(n, z)] for r, z in zip(rings, (zl+.05, 37.8, 41.6, 42.5, 43.0))])
    gate = mesh('gate', v, [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(4) for i in range(n)]+[tuple(range(n-1, -1, -1)), tuple(4*n+i for i in range(n))])

    # --- lowered terminal area (DF / B-) -----------------------------------
    zp = p['z_pocket']
    P1 = rpoly([(-36.5, -92, 1), (-20.3, -63.3, 4), (-14.7, -61.6, 1.6), (-12.3, -63.8, 1), (-6, -64.5, 1), (-.6, -61.5, 1), (-.6, -43.5, .8),
                (15.7, -43.6, 3.5), (38.9, -70.1, 1.2), (43.5, -69.5, 1.2), (60, -80, 1), (40, -100, 1), (-20, -105, 1)])
    P2 = rpoly([(-1.8, -45.4, .6), (-6.6, -46.1, 1.6), (-8.6, -49.8, 3), (-9.0, -54.5, 6), (-10.2, -59.0, 1.6), (-8.0, -62.0, 1.6), (-1.8, -61.6, .6)])
    trim = lambda: [loft('trim', P1, [(.05, 28), (.05, 46.4)]), loft('trim', P2, [(.05, 28), (.05, 46.4)])]
    minus(body, loft('pocket', P1, hollow(zp, zf, 1.5, .8, .03)), loft('pocket small', P2, hollow(zp, zf, 2.0, .6, .03)))
    step('pocket')

    # --- raised features on the end face -----------------------------------
    env = cyl('envelope', wc, [(wr-.04, -12), (wt+.06, 25), (wt-.04, 39.9), (wt-.04, 70)])
    L_, R_, Sd, St, Bu = p['big_l'][0], p['big_r'][0], p['side'][0], p['stud'][0], p['bush'][0]
    hub = sd_circle(p['hub_c'], p['hub_r']-1.2)
    ring = cut(1.5, sd_outline(lug), sd_circle((-.55, -22.0), 63.05))
    ring = blend(4.0, ring, sd_capsule(R_, (55.6, 9.65), 2.15), sd_capsule(L_, (-55.6, 11.4), 2.0))
    web = blend(2.3, ring, sd_circle(St, 5.8), sd_circle(L_, 9.1), sd_circle(R_, 9.1), hub,
                sd_capsule((-.1, -10), (.75, 45), 3.1), sd_capsule((38.85, .6), (18.3, -11.65), 2.45), sd_capsule((-39.0, 1.9), (-18.0, -11.25), 2.5))
    cs = contours(web, LUGBOX)
    prof = raised(zf, zr, 1.6, 1.8, .06); core_p = [(0, 40.5)]+[q for q in prof if q[1] >= zf+1.6-1e-6]
    opening = lambda st: [loft('web opening', o, [(st[0][0], 39.5)]+st+[(st[-1][0]-.3, zr+2)]) for o in cs[1:] if o.hole]
    spider = minus(loft('web', cs[0], core_p), *opening(core_p))
    root = flare(cs[0], zf, 1.6); fl = [(1.6, zf-.6)]+bez(1.6, zf, 0, zf+1.6, 'h')+[(-.4, zf+1.7)]
    root = clip(minus(root, *opening(fl)), cyl('lim', wc, [(wt-3.4, 40), (wt-3.4, 60)]))
    clip(spider, loft('clip', contours(blend(.6, sd_circle(wc, wt-.04), sd_outline(lug)), LUGBOX)[0], [(.015, 40), (.015, 60)]))
    # rounded outer edge of the lug
    lugtop = loft('lug edge', lug, [(.03, 38)]+bez(.03, zr-1.6, -1.6, zr+.02, 'v')+[(-1.7, zr+.03)])
    inner = cyl('inner', wc, [(wt-1.2, 38), (wt-1.2, zr-1.4)]+[(wt-1.2+d, z) for d, z in bez(0, zr-1.4, -1.5, zr+.02, 'v')]+[(wt-2.8, zr+.03)])
    clip(spider, union(lugtop, inner)); clip(root, loft('lim', lug_and_shell(lug, wc, wt), [(-.3, 38), (-.3, 60)]))

    def member(o, z0, z1, root, top, draft, inset=3.4):
        """Raised member that may run out over the wall: body flush with the wall, root fillet only on the flat face."""
        st = [(0, z0-4)]+[q for q in raised(z0, z1, root, top, draft) if q[1] >= z0+root-1e-6]
        return [clip(loft('member', o, st), dup(env)), clip(flare(o, z0, root), cyl('lim', wc, [(wt-inset, z0-5), (wt-inset, z1)]))]
    k = (p['hub_c'][0], p['hub_c'][1])
    hubs = cyl('hub', k, [(p['hub_r']+d, z) for d, z in raised(zf, p['z_hub'], 2.6, p['hub_fillet'], .012)])
    ribx = member(capsule_ol((15, -22.2), (61.7, -22.5), 2.45), zf, 45.35, 1.4, 1.1, .03)
    bside = cyl('boss side', Sd, [(9.0+d, z) for d, z in raised(zf, 47.4, 1.0, 1.1, .02)])
    bbush = cyl('boss bush', Bu, [(9.05+d, z) for d, z in raised(zf, 47.45, 1.1, .9, .02)])
    a, b, pin2 = (-24, -34.6), (-55.7, -50.65), (-19.7, -31.7)
    rib1 = member(contours(blend(3, sd_capsule(a, b, 2.1), sd_capsule(pin2, (-12, -28), 2.35), sd_capsule(a, (-14, -29.5), 1.9)), (-65, -5, -60, -20))[0], zf, zr, 2.2, 1.75, .04)
    rib2 = member(capsule_ol((9, -31.0), (43.2, -66.2), 2.15), zf, zr, 2.2, 1.8, .04)
    minus(hubs, *trim()); minus(bbush, *trim()); minus(rib2[1], *trim()); minus(ribx[1], *trim())
    union(body, spider, root, gate, hubs, *ribx, bside, bbush, *rib1, *rib2); step('ribs and bosses')

    # connector sockets with their joining rib, B- pad
    box2 = sd_outline(rrect(-13.45, 10.45, -86.85, -62.0, 4.6, -.6)); pin1 = (-1.15, -43.5)
    o2 = contours(blend(3.6, box2, sd_capsule((-1.1, -64), (-1.1, -40), 1.95), blend(4, sd_circle(pin1, 2.35), sd_circle((-.9, -35), 8.6))), (-25, 25, -95, -20))[0]
    s2 = member(o2, zp, p['z_socket2'], 2.2, 1.35, .018, inset=.8)
    box1 = sd_outline(rrect(-65.4, -40.6, -32.6, -8.5, 5.0, -1))
    s1 = member(contours(blend(3.0, box1, sd_circle((-41.45, -20.7), 4.15)), (-72, -30, -40, 0))[0], zf, p['z_socket1'], 1.3, 1.35, .02)
    bm, bs = p['bminus'][0], p['bminus_small'][0]
    pad = blend(3.0, sd_circle(bm, 9.3), sd_circle(bs, 6.0), sd_outline(rpoly([(6, -62.6), (13, -62.6), (14, -76), (6, -80.6)])),
                sd_outline(rpoly([(19.5, -48.5), (40.5, -72.0), (45, -68), (24, -45)])))
    pad = contours(pad, (0, 50, -95, -40))[0]
    s2.append(clip(clip(flare(o2, 34.25, 1.6), loft('lim', pad, [(-1.7, 30), (-1.7, 40)])), cyl('lim', wc, [(wt-3, 30), (wt-3, 40)])))
    pad = loft('B- pad', pad, raised(zp, 34.25, 1.2, 1.1, .03))
    keep = loft('pad limit', rpoly([(3, -45), (19.4, -47.0), (41.5, -71.8), (30, -90), (3, -90)]), [(1.0, 28), (1.0, 40)])
    union(body, *s2, *s1, clip(clip(pad, keep), dup(env))); bpy.data.objects.remove(env); step('sockets')

    # --- core (inner cavity) -----------------------------------------------
    zc_, fl = p['z_floor'], p['core_fillet']
    core = cyl('core', p['core_c'], [(p['core_r'], -30), (p['core_r'], 0)]+[(p['core_r_top']+d, z) for d, z in bez(0, zc_-fl, -fl, zc_, 'v')])
    ca, cb = p['cskirt_z']; A = p['cskirt_r']; dc = p['core_r']-A
    sk = [loft('core skirt', sector(p['cskirt_c'], A, a0, a1, 45, slant=1.9, rs=61.3), [(0, -30), (0, ca), (dc-.55, cb+.5)]) for a0, a1 in ((162.1, 254.2), (282.6, 375.6))]
    sku = loft('core skirt up', sector(p['cskirt_up_c'], p['cskirt_up_r'], 43.28, 134.11, 45), [(0, -30), (-.15, p['cskirt_up_z'][0]), (-2.75, p['cskirt_up_z'][1]), (-4, p['cskirt_up_z'][1]+.1)])
    r0, r1 = p['core_up_r'], p['core_up_r_top']
    up = loft('core up', sector(p['core_up_c'], r0, 42.75, 134.65, 40, slant=2.7, rs=61.3), [(0, -30), (0, -3)]+[(r1-r0+d, z) for d, z in bez(0, zc_-fl, -fl, zc_-.01, 'v')])
    pads = cyl('core pads', p['pad_c'], [(p['pad_r'], -30), (p['pad_r'], -4.7), (p['pad_r']-.7, -4.65), (p['pad_r']-1.5, -4.6)])
    rec = [loft('pad recess', sector(p['cskirt_c'], 66.0, a0, a1, 50), [(0, -30), (0, z0+.45)]) for a0, a1 in ((14, 46), (131, 163), (253, 284))]
    union(core, *sk, sku, up, pads, *rec); step('core')
    # material left standing inside the core
    def pod(name, ol, z, root=1.3, top=1.0, dr=.02, grow=.15):   # stack runs downwards from the floor
        h = [(o+grow, 2*zc_-q) for o, q in raised(zc_, 2*zc_-z, root, top, dr, embed=2)]; return loft(name, ol, h)
    pods = [
        pod('terminal floor', rpoly([(-12.3, -40.1, 1.6), (15.9, -40.2, 5), (40.3, -67.3, 1.0), (41.8, -66.0, 1), (62, -74, 1), (45, -110, 1), (-40, -110, 1), (-48, -76.0, 1),
                                     (-31.1, -74.6, 1.2), (-30.2, -74.4, 1.2), (-22.6, -59.6, 2), (-15, -57.5, 2), (-12.3, -51, 2)]), 26.5),
        pod('socket floor', rpoly([(-43.0, -9.75, 2.2), (-43.2, -30.95, 2.6), (-59.6, -30.9, 1.3), (-61.6, -32.6, 1), (-75, -34, 1), (-75, -8, 1), (-60.6, -8.0, 1), (-59.6, -9.7, 1.3)]), 26.42),
        pod('boss stud', circle(St, 7.55), 35.5, 1.5, .9, grow=0), pod('boss side', circle((50.5, -22.65), 7.55), 35.58, .5, .9, grow=0),
        pod('boss l', circle(L_, 8.75), 38.45, .4, .3, grow=0), pod('boss r', circle(R_, 8.75), 38.45, .4, .3, grow=0)]
    # nut cup behind the threaded bush, on its flange
    cup = pod('nut flange', rpoly([(-31.0, -51.5, 1.5), (-30.4, -48.6, 1.5), (-22, -43.6, 2), (-12, -42.2, 1), (-11, -57, 1), (-20, -59.6, 2), (-25.0, -56.9, 2), (-30.2, -54.4, 1.5)]), 34.85, .5, .5, grow=0)
    cupw = pod('nut cup', circle((-18.95, -52.25), 7.05), 28.65, .3, .8, grow=0)
    # T-shaped lead clamps: bar, notched crimp block, stub
    def clamp(c, ang, side, z, zb, zm, zs, slot):
        a = math.radians(ang); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]])*side; c = np.array(c)
        q = lambda s, t: tuple(c+u*s+v*t); R = lambda s0, s1, t0, t1, r: rpoly([(*q(s0, t0), r), (*q(s1, t0), r), (*q(s1, t1), r), (*q(s0, t1), r)])
        g = lambda o, zz, r, t: loft('clamp', o, [(.12, z+3), (.12, z-.2), (0, zz+t)]+[(d, 2*zz-w) for d, w in bez(0, zz-t, -t, zz, 'v')][1:])
        return [g(capsule_ol(q(-8.35, 0), q(8.35, 0), 1.72), zb, 0, .9), g(R(-5.1, 5.1, -2.1, 2.1, .7), zm+1.15, 0, .3),
                *([g(R(-5.1, slot[0], -2.1, 2.1, .7), zm, 0, .8), g(R(slot[1], 5.1, -2.1, 2.1, .7), zm, 0, .8)] if slot else [g(R(-5.1, 5.1, -2.1, 2.1, .7), zm, 0, .8)]), g(R(-2.55, 2.55, 0, 6.0, .7), zs, 0, .8)]
    tz = lambda y: p['tilt']*(y-p['yc'])
    clamps = clamp((-10.95, -50.55), 90, -1, 26.3, 22.4-tz(-50), 19.4-tz(-50), 22.3-tz(-50), (-2.8, -.2))+clamp((8.4, -50.85), 90, 1, 26.3, 22.35-tz(-50), 19.2-tz(-50), 22.3-tz(-50), None) \
        + clamp((-31.2, -26.6), 27.8, -1, 39.4, 35.55-tz(-27), 32.4-tz(-27), 35.5-tz(-27), (-2.0, -.4))+clamp((-22.4, -43.3), 28.2, 1, 39.4, 35.4-tz(-43), 32.4-tz(-43), 35.5-tz(-43), (-2.6, .5))
    # shallow ejector-pin marks: raised on the floor of the core = recessed in the casting
    marks = [cyl('mark', c, [(r, zc_-3), (r, zc_+.2)]) for c, r in (((-26, -7), 3.7), ((20, -6), 3.9), ((35, -22.5), 3.9), ((-51, -39), 4), ((-27, -35), 3), ((-5.7, 34.5), 3), ((7.2, 34.5), 3))]
    union(core, *marks); minus(core, *pods, cup, cupw, *clamps); shear(core); step('core details')

    # --- windows, pockets and holes ----------------------------------------
    win = dict(
        wl=[(-5.6, 9.6, 4), (-16.5, 5.6, 8), (-22.2, 1.2, 3.6), (-39.1, 18.3, 3.4), (-36.6, 23.6, 5), (-26.5, 29.6, 40), (-10.7, 35.5, 4.6), (-8.0, 27.5, 12), (-5.6, 14.5, 9)],
        wr=[(6.1, 9.4, 4), (14.5, 5.9, 8), (22.1, .3, 3.8), (39.7, 16.9, 3.2), (37.6, 21.6, 4), (26.5, 29.0, 40), (11.4, 34.9, 4.6), (8.6, 27.5, 12), (6.1, 15, 9)],
        wbr=[(30.4, -28.7, 3.4), (52.6, -33.4, 4.2), (54.2, -38.0, 3), (49.6, -49.3, 25), (44.9, -56.6, 4), (36.5, -52.0, 40), (24.0, -41.8, 3.2)],
        wbl=[(-39.2, -46.7, 5.2), (-31.8, -54.6, 9), (-25.3, -58.8, 3.8), (-26.7, -64.6, 7), (-30.8, -69.6, 4.2), (-41.0, -62.2, 30), (-47.8, -54.3, 3.6), (-45.3, -49.3, 5)])
    cutters = [loft(k, rpoly(v), [(1.6, 36), (1.5, 39.2), (.55, 39.75), (.12, 40.6), (0, 41.6), (.08, zf-.35), (.4, zf+.05), (.45, 46)]) for k, v in win.items()]
    th = lambda c, r, za, zb, cb=0, ct=0, ea=6, eb=6: cyl('hole', c, [(r+cb, za-ea), (r+cb, za-.01), (r, za+cb), (r, zb-ct), (r+ct, zb+.01), (r+ct, zb+eb)]) if cb or ct else cyl('hole', c, [(r, za-ea), (r, zb+eb)])
    cutters += [th(p['big_l'][0], p['big_l'][1], 38.7, zr, .15, .35), th(p['big_r'][0], p['big_r'][1], 38.4, zr, .15, .35),
                th(Sd, p['side'][1], 35.6, 47.4, .3, .6), th(St, p['stud'][1], 36.0, zr, 1.0, .8),
                th(bm, p['bminus'][1], 25.9, 34.25, .1, .15), th(bs, p['bminus_small'][1], 25.9, 34.25, .35, .2)]
    ey, er, ef = p['eye_c'], p['eye_r'], p['eye_face_r']
    ze = p['z_eye']
    for (c, r) in (p['s1_hole'], p['s2_hole']):
        cutters.append(cyl('socket hole', c, [(r+1.7, 20), (r+1.7, 25.8), (r+.9, 27.1), (r, 29.2), (r, 38)]))
        cutters.append(cyl('socket seat', c, [(8.3, p['s_seat']), (8.3, p['s_floor']+.4)]))
    cutters += [loft('socket bore 1', rrect(-61.45, -44.2, -29.25, -11.85, 1.7, -1), bez(-1.0, p['s_floor'], -.1, p['s_floor']+.9, 'h')+[(0, 48.9)]+bez(.0, 49.3, 1.1, 50.32, 'v')+[(1.1, 55)]),
                loft('socket bore 2', rrect(-10.0, 7.15, -82.75, -65.6, 1.7, -.6), bez(-1.0, p['s_floor'], -.1, p['s_floor']+.9, 'h')+[(.2, 48.9)]+bez(.2, 49.4, 1.3, 50.42, 'v')+[(1.3, 55)])]
    TL = rpoly([(-19.0, 47.3, 2.6), (-8.3, 49.1, 1.4), (-9.6, 53.6, 5), (-13.2, 58.6, 2.2), (-19.0, 52.0, 5)])
    TR = rpoly([(9.8, 48.2, 2.4), (20.4, 46.9, 1.8), (19.5, 52.4, 5), (15.2, 58.4, 2.4), (9.8, 52.2, 3)])
    for o in (TL, TR): cutters.append(loft('lug pocket', o, bez(-1.3, zf, -.2, zf+1.0, 'h')+bez(.1, zf+2.2, 1.4, zr+.02, 'v')+[(1.4, zr+5)]))
    # bearing seat, centre hole, dimples
    sc = p['seat_c']; sr, s2r = p['seat_r'], p['seat2_r']
    seat = cyl('seat', sc, [(sr+.6, 30), (sr+.6, 39.5), (sr, 40.1), (sr, p['seat_z'])], 120); seat2 = cyl('seat2', sc, [(s2r, 45), (s2r, p['seat2_z'])])
    lip = [(18.0, 44.4), (17.0, 44.4), (15.7, 45.0), (15.7, 47.2), (16.8, 48.4), (18, 48.4)]; lc = sc
    o = cyl('lip', lc, lip, 120); i = cyl('lipi', lc, [(15.7, 40), (15.7, 50)], 120); minus(o, i); minus(seat, o)
    cutters += [union(seat, seat2), cyl('centre', p['centre_hole'][0], [(1.7, 45), (1.7, 57.9), (2.0, 58.37), (2.0, 62)])]
    cutters += [cyl('dimple', c, [(1.15, 56.0), (1.55, 56.6), (2.0, 57.75), (2.35, 58.37), (2.35, 60)]) for c in p['dimples']]
    # locating-pin holes and their run-outs in the hub flank
    cutters += [cyl('pin', pin1, [(1.5, 47.6), (1.5, 52)]), cyl('pin slot', (-1.1, -43.3), [(2.1, 50.42), (2.1, 57.6), (2.4, 58.37), (2.4, 60)]),
                cyl('pin', (-19.6, -31.4), [(1.5, 45.0), (1.5, 52)]), cyl('pin slot', (-20.0, -31.8), [(2.4, zr+.02), (2.4, 57.6), (2.7, 58.37), (2.7, 60)]),
                cyl('pin in', (-1.3, -44.1), [(1.5, 20), (1.5, 28.3)]), cyl('pin in', (-20.08, -31.75), [(1.5, 33), (1.5, 42.0)])]
    for e, r, h, cb in p['ears']:
        cutters.append(cyl('ear hole', h, [(cb+.35, -20), (cb+.35, z0+tz(h[1])), (cb, z0+tz(h[1])+.5), (cb, p['ear_cbore_z']-.6), (p['ear_hole'], p['ear_cbore_z']+.2), (p['ear_hole'], 10)]))
    # bush seat and nut recess
    hexa = [(-18.95+4.25*math.cos(a), -52.15+4.25*math.sin(a), .25) for a in np.arange(6)*math.pi/3]
    cutters += [cyl('bush seat', Bu, [(p['bush'][1], 42.4), (p['bush'][1], 46.9), (p['bush'][1]+.5, 47.5), (p['bush'][1]+.5, 52)]), cyl('bush hole', Bu, [(2.5, 25), (2.5, 45)]),
                loft('nut hex', rpoly(hexa), [(.1, 20), (.1, 28.5), (0, 29.0), (0, 34.9)]),
                loft('nut mouth', rpoly([(-30, -49.7, .5), (-25, -49.5, .8), (-21.0, -48.45, .5), (-19, -48.45, .3), (-19, -55.95, .3), (-22.3, -55.95, .8), (-25, -54.3, .8), (-30, -54.2, .5)]), [(0, 20), (0, 34.45)])]
    minus(body, core); step('core cut'); 
    # eye
    eyepad = clip(cyl('eye pad', ey, [(14.4, 46.5), (14.3, 47.2), (13.7, ze-.1), (13.4, ze)]), loft('eye lim', lug, [(-.9, 40), (-1.0, 46.6), (-2.2, ze+.05)]))
    union(body, eyepad)
    cutters += [cyl('eye', ey, [(er, 30), (er, 52)]), cyl('eye face b', ey, [(ef, 30), (ef, zl+.6)]),
                minus(cyl('eye groove', ey, [(ef+.25, ze-.35), (ef+.5, 50)]), cyl('g', ey, [(ef-.4, 40), (ef-.8, 52)]))]
    cutters += [cyl('mark', c, [(r, 30), (r, zl+.2)]) for c, r in (((-19, 53), 4), ((21, 53), 3.2))]
    # skewed milling cut around the eye on the inner side of the lug
    spot = cyl('spot', (1.5, 66.5), [(16, 30), (16, 35.6)]); m = spot.data
    for v in m.vertices:
        if v.co.z > 33: v.co.z -= .04*v.co.x
    cutters.append(spot)
    minus(body, *cutters); step('openings')
    bush = cyl('Threaded bush', Bu, [(3.9, 42.41), (3.9, 45.2), (3.5, 45.8), (3.3, 45.9)]); minus(bush, cyl('b', Bu, [(2.45, 40), (2.45, 45.3), (2.95, 45.8), (2.95, 47)]))
    return body, bush

def dup(o):
    n = o.copy(); n.data = o.data.copy(); bpy.context.scene.collection.objects.link(n); return n

# ------------------------------------------------------------------ materials
def tile_noise(n, cells, seed, octaves=3):
    """Tileable value noise, 0..1."""
    rng = np.random.default_rng(seed); out = np.zeros((n, n)); amp = 1; tot = 0
    for _ in range(octaves):
        g = rng.random((cells, cells)); t = np.arange(n)/n*cells; i = t.astype(int); f = t-i; f = f*f*(3-2*f); j = (i+1) % cells
        a = g[i][:, i]*(1-f)+g[i][:, j]*f; b = g[j][:, i]*(1-f)+g[j][:, j]*f
        out += amp*(a*(1-f)[:, None]+b*f[:, None]); tot += amp; amp *= .55; cells *= 2
    return out/tot

def image(name, rgb, data):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    im.pixels.foreach_set(np.dstack([rgb, np.ones((h, w))]).astype(np.float32).ravel()); im.pack(); return im

def normal_map(h, strength):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*strength; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*strength
    n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n*.5+.5

def material(name, col, metal, rough, var=0, rvar=0, bump=0, seed=1, res=512, cells=24, brushed=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Base Color'].default_value = (*col, 1)
    if not (var or bump): return m
    a = tile_noise(res, 5, seed, 3); g = tile_noise(res, cells, seed+1, 3)
    if brushed: g = np.repeat(tile_noise(res, 64, seed+2, 3)[:1], res, 0)*.8+g*.2
    lin = np.array(col)[None, None]*(1+var*((a-.5)*1.4+(g-.5)*.8))[..., None]; srgb = np.clip(lin, 0, 1)**(1/2.2)
    def tex(im):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; return t
    nt.links.new(tex(image(name+' colour', srgb, False)).outputs[0], b.inputs['Base Color'])
    r = np.clip(rough+rvar*((a-.5)+(g-.5)), 0, 1); mr = tex(image(name+' metal-rough', np.dstack([np.ones_like(r), r, np.full_like(r, metal)]), True))
    s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(mr.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = 1; nt.links.new(tex(image(name+' normal', normal_map(g, bump), True)).outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    return m

def clean(me):
    """Merge slivers and coplanar faces, triangulate, re-pair to quads, and keep the result watertight."""
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    if any(not e.is_manifold for e in bm.edges):       # welding collapsed a needle face: use the mesh as it is
        bm.free(); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.4), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=math.radians(1), angle_shape_threshold=math.radians(50), cmp_seam=False)
    # back-to-back faces on the same corners enclose nothing: drop both
    seen = {}
    for f in list(bm.faces):
        k = frozenset(f.verts)
        if k in seen: bmesh.ops.delete(bm, geom=[seen.pop(k), f], context='FACES_ONLY')
        else: seen[k] = f
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    # two polygons may have picked the same diagonal: give one pair of faces its own midpoint there
    bm.normal_update()
    for e in [e for e in bm.edges if len(e.link_faces) == 4]:
        a, b = e.verts; fw = [f for f in e.link_faces if any(l.vert is a and l.link_loop_next.vert is b for l in f.loops)]
        bw = [f for f in e.link_faces if f not in fw]
        if len(fw) != 2: continue
        pair = max(((f, g) for f in fw for g in bw), key=lambda q: q[0].normal.dot(q[1].normal)); m = bm.verts.new((a.co+b.co)/2)
        for f in pair:
            v = list(f.verts); k = next(i for i in range(len(v)) if {v[i], v[(i+1) % len(v)]} == {a, b}); v = v[k+1:]+v[:k+1]
            bm.faces.remove(f)
            for p, q in zip(v, v[1:]): bm.faces.new((m, p, q))
    return bm

def finish(ob, mats, classify, uv=30.0):
    """Clean topology, box UVs (uv mm per tile), materials, shading; mm -> m."""
    bm = clean(ob.data)
    bm.normal_update(); l = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal; k = max(range(3), key=lambda i: abs(n[i])); i, j = [(1, 2), (0, 2), (0, 1)][k]
        for q in f.loops: q[l].uv = (q.vert.co[i]/uv, q.vert.co[j]/uv)
        f.material_index = classify(f.calc_center_median(), n); f.smooth = True
    bad = sum(not e.is_manifold for e in bm.edges); print(ob.name, 'faces', len(bm.faces), 'verts', len(bm.verts), 'non-manifold edges', bad)
    bmesh.ops.scale(bm, vec=(S, S, S), verts=bm.verts)
    ob.data.materials.clear()                      # resets face indices, so do it before writing the mesh back
    for m in mats: ob.data.materials.append(m)
    bm.to_mesh(ob.data); bm.free(); ob.data.name = ob.name
    ob.data.set_sharp_from_angle(angle=math.radians(32))
    w = ob.modifiers.new('weighted normals', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 80

def is_machined(c, n):
    """Faces that are turned, drilled or faced after casting."""
    p = P; x, y, z = c; near = lambda q, r: math.hypot(x-q[0], y-q[1]) < r
    up = abs(n[2])
    if z < p['z_rim']+p['tilt']*(y-p['yc'])+.05 and up > .9: return 1                      # rim face
    if near(p['seat_c'], 16.6) and 39.6 < z < 53.6: return 1                               # bearing seat
    if near(p['eye_c'], p['eye_r']+.15): return 1
    if near(p['eye_c'], p['eye_face_r']+.6) and up > .9: return 1
    for q, r in (p['big_l'], p['big_r'], p['side'], p['stud'], p['bminus'], p['bminus_small'], p['s1_hole'], p['s2_hole'], p['centre_hole']):
        if near(q, r+.02): return 1
    if any(near(h, cb+.02) for _, _, h, cb in p['ears']): return 1
    if near(p['bush'][0], p['bush'][1]+.02) and z > 42: return 1
    if any(near(q, 2.0) for q in p['dimples']) and z > 55: return 1
    return 0

def main():
    out = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result.glb')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body, bush = build()
    cast = material('Cast aluminium', (.52, .525, .53), 1.0, .55, .09, .14, .8, seed=3, cells=100)
    mach = material('Machined aluminium', (.68, .685, .69), 1.0, .32, .04, .10, .12, seed=9, brushed=True)
    steel = material('Zinc-plated steel', (.60, .58, .52), 1.0, .38)
    finish(body, [cast, mach], is_machined); finish(bush, [steel], lambda c, n: 0)
    bush.parent = body
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_image_format='AUTO')
    print('written', out)

if __name__ == '__main__': main()
