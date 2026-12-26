"""Parametric counter stool (bent-plywood seat on a splayed solid-wood frame).

  blender -b --factory-startup -P build_stool.py [-- key=value ...]

Every dimension is in PARAMS (millimetres) and can be edited here or overridden
on the command line, e.g.  -- height=750 seat_w=400.  Writes result.glb + stool.blend.
Design axes: X = width, Y = up, Z = depth, front = +Z (converted to Blender on output).
"""
import bpy, sys, os, math
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))

PARAMS = dict(
    # overall
    width=500.0, depth=500.0, height=650.0,
    # seat: one bent plywood sheet
    seat_w=383.0, seat_front_z=191.0, seat_back_z=-224.5, seat_t=16.0,
    seat_top=595.0,            # height of the flat sitting surface
    bend_r=54.0,               # inner radius of the rear up-turn (90 deg)
    corner_r_front=28.0, corner_r_lip=26.0, seat_edge_r=1.4,
    # legs: outer faces are straight and splayed; inner faces are vertical at the
    # top and taper to the foot below the kink
    leg_top_x=151.5, leg_top_z=157.0,        # outer faces at the seat underside
    leg_in_x=106.0, leg_in_z=115.0,          # inner faces above the kink
    foot_w_x=26.5, foot_w_z=25.0,            # foot section
    kink_y=513.0, kink_blend=18.0,           # taper start, half length of its blend
    leg_edge_r=2.2, foot_bevel=1.6,
    # apron
    apron_h=49.5, apron_t=20.0, apron_x=141.0, apron_z=146.0,   # outer faces
    # stretchers
    fr_str_y=180.0, side_str_y=221.0,        # undersides (front+rear / left+right)
    str_h=30.0, fr_str_t=18.0, side_str_t=16.0,
    fr_str_z=210.0, side_str_x=202.5,        # outer faces
    rail_edge_r=1.6, tenon=4.0,              # rails run this far into the legs
    # texture resolution (pixels per mm)
    px_solid=3.6,
)
if '--' in sys.argv:
    for kv in sys.argv[sys.argv.index('--') + 1:]:
        k, v = kv.split('=')
        if k not in PARAMS: raise SystemExit(f'unknown parameter {k}')
        PARAMS[k] = float(v)
P = type('P', (), PARAMS)
SEAT_BOTTOM = P.seat_top - P.seat_t

# ------------------------------------------------------------------ helpers
def lerp(a, b, t): return a + (b - a) * t
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def make_object(name, verts, faces, uvs, mats, mat_idx, smooth=True):
    """verts in design axes (mm); uvs = one list of (u,v) per face."""
    v = np.asarray(verts, float) * 0.001
    v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]
    # consistent outward orientation from the signed volume
    vol = 0.0
    for f in faces:
        for i in range(1, len(f) - 1):
            vol += np.dot(v[f[0]], np.cross(v[f[i]], v[f[i + 1]]))
    if vol < 0:
        faces = [f[::-1] for f in faces]; uvs = [u[::-1] for u in uvs]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], [list(f) for f in faces])
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mat_idx)
    me.polygons.foreach_set('use_smooth', [smooth] * len(faces))
    lay = me.uv_layers.new(name='UVMap')
    lay.data.foreach_set('uv', np.array([c for f in uvs for c in f], float).ravel())
    bad = me.validate(verbose=True)
    assert not bad, name
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    wn = ob.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL')
    wn.mode = 'FACE_AREA'; wn.weight = 60; wn.keep_sharp = True
    return ob

# ------------------------------------------------------------------ leg law
_y0 = P.foot_bevel
def leg_out(axis, y):
    foot, top = (P.width / 2, P.leg_top_x) if axis == 'x' else (P.depth / 2, P.leg_top_z)
    return lerp(foot, top, (y - _y0) / (SEAT_BOTTOM - _y0))

def leg_in(axis, y):
    foot, top = ((P.width / 2 - P.foot_w_x, P.leg_in_x) if axis == 'x'
                 else (P.depth / 2 - P.foot_w_z, P.leg_in_z))
    y = np.asarray(y, float)
    k = (top - foot) / P.kink_y
    d = y - P.kink_y; w = P.kink_blend
    # smooth max(0, d): quadratic blend over +-w
    ramp = np.where(d <= -w, 0, np.where(d >= w, d, (d + w) ** 2 / (4 * w)))
    return foot + k * (y - ramp)

# ------------------------------------------------------------------ texture atlas for solid wood
ATLAS_W, ATLAS_H = 4096, 4096
STRIPS = []            # dicts describing every painted face strip
class Packer:
    x = 0; y = 0; row = 0
def strip(width_mm, length_mm, **info):
    s = P.px_solid; m = 1.6
    w = int(math.ceil((width_mm + 2 * m) * s)); h = int(math.ceil((length_mm + 2 * m) * s))
    if h > ATLAS_H: raise SystemExit('part too long for atlas: lower px_solid')
    # column packing, best fit
    fit = [c for c in COLUMNS if c['w'] >= w and c['h'] + h <= ATLAS_H]
    if fit:
        c = min(fit, key=lambda c: (c['w'] - w, -c['h'])); x, y = c['x'], c['h']; c['h'] += h
    else:
        x, y = Packer.x, 0
        COLUMNS.append(dict(x=x, w=w, h=h)); Packer.x += w
        if Packer.x > ATLAS_W: raise SystemExit('atlas full: lower px_solid')
    d = dict(x=x, y=y, w=w, h=h, m=m, s=s, **info); STRIPS.append(d); return d
COLUMNS = []
def strip_uv(d, across, along):
    return ((d['x'] + (across + d['m']) * d['s']) / ATLAS_W,
            (d['y'] + (along + d['m']) * d['s']) / ATLAS_H)

# ------------------------------------------------------------------ prism loft with rounded edges
ARC = 4   # segments per rounded edge (even)
def ring(wa, wb, r):
    """Rounded rectangle [0,wa]x[0,wb]; returns list of (a, b)."""
    pts = []
    for ca, cb, a0 in ((r, r, 180), (wa - r, r, 270), (wa - r, wb - r, 0), (r, wb - r, 90)):
        for i in range(ARC + 1):
            t = math.radians(a0 + 90 * i / ARC)
            pts.append((ca + r * math.cos(t), cb + r * math.sin(t)))
    return pts
# side k spans from the middle of corner k to the middle of corner k+1:
# 0: b=0 (across=a)   1: a=wa (across=b)   2: b=wb (across=a)   3: a=0 (across=b)

def loft(name, stations, to3d, material, seed, knots=()):
    """stations: list of (l, wa, wb, r, inset). to3d(l, a, b) -> design coords."""
    n = 4 * (ARC + 1)
    L = [s[0] for s in stations]
    lmin, lmax = min(L), max(L)
    las = np.array(L); was = np.array([s[1] for s in stations]); wbs = np.array([s[2] for s in stations])
    info = dict(l0=lmin, seed=seed, knots=knots, las=las, was=was, wbs=wbs)
    st = [strip((was if k % 2 == 0 else wbs).max(), lmax - lmin, side=k, **info) for k in range(4)]
    verts, loc = [], []
    for l, wa, wb, r, ins in stations:
        for a, b in ring(wa - 2 * ins, wb - 2 * ins, max(r - ins, 0.3)):
            a += ins; b += ins
            verts.append(to3d(l, a, b)); loc.append((l, a, b))
    side_of = []
    for j in range(n):
        c, i = divmod(j, ARC + 1)
        side_of.append((c - 1) % 4 if i < ARC // 2 else c)
    def uv(k, i):
        l, a, b = loc[i]; return strip_uv(st[k], a if k % 2 == 0 else b, l - lmin)
    faces, uvs = [], []
    for s in range(len(stations) - 1):
        for j in range(n):
            q = [s * n + j, s * n + (j + 1) % n, (s + 1) * n + (j + 1) % n, (s + 1) * n + j]
            faces.append(q); uvs.append([uv(side_of[j], i) for i in q])
    base = (len(stations) - 1) * n
    for cap in (list(range(n))[::-1], list(range(base, base + n))):
        faces.append(cap)
        l0 = loc[cap[0]][0]
        # end grain: squeezed into a short piece of side 0
        uvs.append([strip_uv(st[0], loc[i][1], abs(l0 - lmin - 6) - 3 + loc[i][2] * 0.12 if l0 == lmin
                             else l0 - lmin - 6 + loc[i][2] * 0.1) for i in cap])
    return make_object(name, verts, faces, uvs, [material], [0] * len(faces))

def build_leg(name, sx, sz, material, seed, knots=()):
    ys = [(0.0, P.foot_bevel), (0.35 * P.foot_bevel, 0.35 * P.foot_bevel), (P.foot_bevel, 0.0)]
    ys += [(y, 0.0) for y in (150.0, 300.0, 420.0)]
    ys += [(P.kink_y + P.kink_blend * t, 0.0) for t in np.linspace(-1, 1, 9)]
    ys += [(SEAT_BOTTOM, 0.0)]
    ys = sorted(set(ys))
    stations = [(y, float(leg_out('x', y) - leg_in('x', y)), float(leg_out('z', y) - leg_in('z', y)),
                 P.leg_edge_r, ins) for y, ins in ys]
    to3d = lambda y, a, b: (sx * (leg_out('x', y) - a), y, sz * (leg_out('z', y) - b))
    return loft(name, stations, to3d, material, seed, knots)

def build_rail(name, axis, sign, y0, h, t, outer, material, seed):
    """axis: running direction ('x' or 'z'); ends are cut to the inner leg faces."""
    half = lambda y: float(leg_in(axis, y)) + P.tenon
    lmax = half(y0)
    def to3d(l, a, b):              # a: depth from the outer face, b: height
        y = y0 + b; run = l / lmax * half(y); q = sign * (outer - a)
        return (run, y, q) if axis == 'x' else (q, y, run)
    stations = [(l, t, h, P.rail_edge_r, 0.0) for l in (-lmax, 0.0, lmax)]
    return loft(name, stations, to3d, material, seed)

# ------------------------------------------------------------------ seat
R_MID = P.bend_r + P.seat_t / 2
S_FLAT = P.seat_front_z - (P.seat_back_z + P.seat_t + P.bend_r)
S_ARC = R_MID * math.pi / 2
S_LIP = P.height - (P.seat_top + P.bend_r)
if S_LIP < 0: raise SystemExit('height too small for seat_top + bend_r')
SEAT_L = S_FLAT + S_ARC + S_LIP          # developed length, front edge -> lip edge

def bend(x, s, n):
    """developed sheet (x, s, offset n from the mid surface) -> design coords."""
    ym = P.seat_top - P.seat_t / 2; z1 = P.seat_front_z - S_FLAT
    if s <= S_FLAT: return (x, ym + n, P.seat_front_z - s)
    f = min((s - S_FLAT) / R_MID, math.pi / 2)
    e = max(s - S_FLAT - S_ARC, 0.0); r = R_MID - n
    return (x, ym + R_MID - r * math.cos(f) + e, z1 - r * math.sin(f))

def build_seat(mats):
    W, t, e = P.seat_w / 2, P.seat_t / 2, P.seat_edge_r
    rf, rl = P.corner_r_front, P.corner_r_lip
    rows = [('f', a) for a in np.linspace(0, 90, 13)]
    s0, s1 = rf, SEAT_L - rl
    flat = np.linspace(s0, S_FLAT, 8)[1:]
    arc = [S_FLAT + S_ARC * i / 28 for i in range(1, 29)]
    rows += [('m', s) for s in flat] + [('m', s) for s in arc if s < s1 - 1.0]
    rows += [('l', a) for a in np.linspace(90, 0, 13)]
    def edge(row, ins):              # half width and s of a row for an outline inset by ins
        k, v = row
        if k == 'm': return W - ins, v
        c, s = math.cos(math.radians(v)), math.sin(math.radians(v))
        if k == 'f': return W - rf + (rf - ins) * s, rf - (rf - ins) * c
        return W - rl + (rl - ins) * s, SEAT_L - rl + (rl - ins) * c
    NC = 10; NR = len(rows)
    verts, faces, uvs, mi = [], [], [], []
    # veneer faces
    grids = {}
    for sgn, m in ((1, 0), (-1, 1)):
        g = np.zeros((NR, NC + 1), int); loc = {}
        for j, row in enumerate(rows):
            w, s = edge(row, e)
            for i in range(NC + 1):
                x = -w + 2 * w * i / NC
                g[j, i] = len(verts); loc[len(verts)] = (x, s); verts.append(bend(x, s, sgn * t))
        grids[sgn] = g
        for j in range(NR - 1):
            for i in range(NC):
                q = [g[j, i], g[j, i + 1], g[j + 1, i + 1], g[j + 1, i]]
                if sgn < 0: q = q[::-1]
                faces.append([int(k) for k in q]); mi.append(m)
                uvs.append([((loc[k][0] + W) / (2 * W), loc[k][1] / SEAT_L) for k in q])
    # boundary loop (indices into the grid) : front L->R, right side up, lip R->L, left side down
    loop = [(0, i) for i in range(NC + 1)] + [(j, NC) for j in range(1, NR)] \
         + [(NR - 1, i) for i in range(NC - 1, -1, -1)] + [(j, 0) for j in range(NR - 2, 0, -1)]
    prof = [(e * (1 - math.sin(math.radians(a))), t - e + e * math.cos(math.radians(a))) for a in (0, 30, 60, 90)]
    prof = prof + [(i, -n) for i, n in prof[::-1]]
    def bpt(j, i, ins):
        w, s = edge(rows[j], ins); return -w + 2 * w * i / NC, s
    outline = np.array([bpt(j, i, 0) for j, i in loop])
    cum = np.r_[0, np.cumsum(np.hypot(*(np.roll(outline, -1, 0) - outline).T))]
    global EDGE_LEN; EDGE_LEN = cum[-1]
    rings = []
    for q, (ins, n) in enumerate(prof):
        if q == 0: rings.append([int(grids[1][j, i]) for j, i in loop]); continue
        if q == len(prof) - 1: rings.append([int(grids[-1][j, i]) for j, i in loop]); continue
        r = []
        for j, i in loop:
            x, s = bpt(j, i, ins); r.append(len(verts)); verts.append(bend(x, s, n))
        rings.append(r)
    N = len(loop)
    for q in range(len(prof) - 1):
        v0, v1 = ((prof[k][1] + t) / (2 * t) for k in (q, q + 1))
        for k in range(N):
            k2 = (k + 1) % N
            faces.append([rings[q][k], rings[q + 1][k], rings[q + 1][k2], rings[q][k2]]); mi.append(2)
            u0, u1 = cum[k] / cum[-1], cum[k + 1] / cum[-1]
            uvs.append([(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    return make_object('Seat_bent_plywood', verts, faces, uvs, mats, mi)

# ------------------------------------------------------------------ procedural textures (numpy only)
_rng = np.random.default_rng(7)
_perm = np.tile(_rng.permutation(1024), 3).astype(np.int32)
_val = _rng.random(1024).astype(np.float32) * 2 - 1
def noise(x, y, z=0.0, seed=0, wrapx=None):
    """3D value noise in about [-1, 1]; wrapx = integer period along x."""
    x, y, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32), np.asarray(z, np.float32))
    y = y + 31.7 * seed; z = z + 17.3 * seed
    f = [np.floor(c) for c in (x, y, z)]
    t = [c - g for c, g in zip((x, y, z), f)]
    t = [c * c * c * (c * (c * 6 - 15) + 10) for c in t]
    i = [g.astype(np.int32) for g in f]
    def h(a, b, c):
        ix = i[0] + a
        if wrapx: ix = ix % wrapx
        return _val[_perm[_perm[_perm[ix & 1023] + ((i[1] + b) & 1023)] + ((i[2] + c) & 1023)]]
    def lx(b, c): p, q = h(0, b, c), h(1, b, c); return p + (q - p) * t[0]
    def ly(c): p, q = lx(0, c), lx(1, c); return p + (q - p) * t[1]
    p, q = ly(0), ly(1); return p + (q - p) * t[2]

def srgb(c): return np.array(c, np.float32) / 255
def mix(a, b, t): return a + (b - a) * np.asarray(t)[..., None]
def ramp(t, cols):
    t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2)
    c = np.array([srgb(k) for k in cols], np.float32)
    return c[i] + (c[i + 1] - c[i]) * (t - i)[..., None]

SOLID = [(70, 41, 13), (114, 71, 23), (152, 99, 34), (176, 118, 44), (198, 140, 60)]
VENEER = [(78, 45, 14), (120, 74, 26), (156, 101, 37), (181, 123, 49), (209, 153, 70)]

def fibres(a, b, l, seed):
    """fine grain shared by all wood: (fibre tone, pore mask)."""
    fib = (.45 * noise(a / 1.3, b / 1.3, l / 70, seed + 1) + .40 * noise(a / .6, b / .6, l / 38, seed + 2)
           + .30 * noise(a / .35, b / .35, l / 12, seed + 11))
    dens = .16 * noise(a / 7, b / 7, l / 110, seed + 4)
    pore = sstep(.48, .80, noise(a / .38, b / .38, l / 13, seed + 3) + dens)
    return fib, pore

def solid_wood(a, b, l, seed, knots=()):
    """a, b across the grain, l along it (mm). returns colour, height, roughness"""
    r = np.random.default_rng(seed)
    ang = r.uniform(0, 2 * math.pi); dist = r.uniform(45, 110)
    a0, b0 = dist * math.cos(ang), dist * math.sin(ang)
    a = a + 3.0 * noise(a / 70, b / 70, l / 260, seed); b = b + 3.0 * noise(a / 70, b / 70, l / 260, seed + 9)
    kk = 0.0
    for ka, kb, kl, kr in knots:
        d2 = ((a - ka) ** 2 + (b - kb) ** 2) / kr ** 2 + ((l - kl) / (2.0 * kr)) ** 2
        d2 = d2 * (1 + .45 * noise(a / 6, b / 6, l / 9, seed + 12))
        kk = np.maximum(kk, np.exp(-d2)); a = a + (a - ka) * -.55 * np.exp(-d2 * .35)
    rad = np.hypot(a - a0, b - b0); th = np.arctan2(b - b0, a - a0)
    broad = noise(rad / 11, th * 2, l / 900, seed + 5)
    band = noise(rad / 4.2, th * 4, l / 420, seed + 6)
    fine = noise(rad / 1.5, th * 8, l / 170, seed + 7)
    cloud = noise(a / 40, b / 40, l / 80, seed + 8)
    fib, pore = fibres(a, b, l, seed)
    t = .53 + r.uniform(-.05, .05) + .17 * broad + .19 * band + .10 * fine + .05 * cloud + .20 * fib - .17 * pore
    c = ramp(t, SOLID)
    red = np.clip(.5 + .9 * noise(rad / 14, th * 2, l / 600, seed + 10), 0, 1)
    c = c * (1 + (red - .5)[..., None] * np.array([.06, -.03, -.10], np.float32))
    if knots:
        rings = .5 + .5 * np.sin(12 * np.sqrt(np.maximum(-np.log(np.maximum(kk, 1e-6)), 0)) + 2 * cloud)
        kc = ramp(.10 + .30 * rings + .12 * fib + .55 * (1 - kk), [(52, 27, 9), (100, 55, 18), (142, 84, 30)])
        c = mix(c, kc, .9 * sstep(.28, .55, kk))
        c = c * (1 - .45 * sstep(.24, .34, kk) * (1 - sstep(.36, .46, kk)))[..., None]
    return c, fib * .25 - pore, .43 + .05 * fib + .16 * pore

def paint_solid():
    col = np.full((ATLAS_H, ATLAS_W, 3), srgb(SOLID[2]), np.float32)
    hgt = np.zeros((ATLAS_H, ATLAS_W), np.float32); rgh = np.full_like(hgt, .45)
    for d in STRIPS:
        ac = (np.arange(d['w']) + .5) / d['s'] - d['m']; al = (np.arange(d['h']) + .5) / d['s'] - d['m'] + d['l0']
        across, l = np.meshgrid(ac, al)
        o = np.argsort(d['las'])
        wa = np.interp(l, d['las'][o], d['was'][o]); wb = np.interp(l, d['las'][o], d['wbs'][o])
        a, b = {0: (across, 0 * l), 1: (wa, across), 2: (across, wb), 3: (0 * l, across)}[d['side']]
        c, h, g = solid_wood(a.astype(np.float32), b.astype(np.float32), l.astype(np.float32), d['seed'], d['knots'])
        sl = (slice(d['y'], d['y'] + d['h']), slice(d['x'], d['x'] + d['w']))
        col[sl], hgt[sl], rgh[sl] = c, h, g
    return col, hgt, rgh, P.px_solid, P.px_solid

def paint_veneer(top):
    W, L = P.seat_w, SEAT_L
    w = 2048 if top else 1536; h = 2048 if top else 1536
    x, s = np.meshgrid((np.arange(w) + .5) / w * W - W / 2, (np.arange(h) + .5) / h * L)
    x, s = x.astype(np.float32), s.astype(np.float32); seed = 40 if top else 60
    k = W / 383.0
    xw = x + 5 * noise(x / 90, s / 420, 0, seed)
    broad = noise(xw / 26, s / 900, 0, seed + 1); band = noise(xw / 9, s / 500, 0, seed + 2)
    fine = noise(xw / 2.6, s / 200, 0, seed + 3); cloud = noise(x / 35, s / 90, 0, seed + 4)
    fib, pore = fibres(x, 0 * x, s, seed)
    t = .50 + .10 * broad + .10 * band + .10 * fine + .04 * cloud + .21 * fib - .17 * pore
    red = .5 + .7 * noise(xw / 40, s / 700, 0, seed + 6)
    if top:
        # pale sapwood streak: crisp right side, ragged left side, tapering out near the front
        f = np.clip((s - 40) / (L - 40), 0, 1)
        right = (10 - 6 * sstep(.6, 1, f)) * k + .8 * noise(s / 60, 0, 0, 3)
        left = right - 25 * k * f ** .55 + 1.6 * noise(s / 45, x / 30, 0, 5) + .8 * fib
        pale = sstep(-1.2, 1.2, x - left) * sstep(-.5, .5, right - x) * (s > 40)
        t -= .13 * sstep(26, 3, x - right) * (x > right)                       # darker heartwood beside it
        t += .10 * sstep(26, 8, np.abs(x - 72 * k)) - .10 * sstep(30, 8, np.abs(x - 118 * k))
        for c0, wd, am in ((-114 * k, 9 * k, .15), (143 * k, 7 * k, .13)):       # softer pale bands
            t += am * sstep(wd + 5, wd - 3, x - c0) * sstep(-wd - 9, -wd + 5, x - c0)
        t = t * (1 - pale) + pale * (.86 + .12 * fib + .04 * cloud - .22 * pore)
        flecks = [(-64, 175, 1.7), (-38, 310, 1.1), (-6, 26, 1.2)]
    else:
        for c0, wd, am in ((-117 * k, 10 * k, .26), (130 * k, 8 * k, .15), (20 * k, 14 * k, .05)):
            t += am * sstep(-.6, .6, wd - np.abs(x - c0 - 1.5 * noise(s / 70, 0, 0, 9)))
        t -= .06; flecks = []
    c = ramp(t, VENEER)
    c = c * (1 + (np.clip(red, 0, 1) - .5)[..., None] * np.array([.04, -.035, -.08], np.float32))
    for fx, fs, fr in flecks:
        d = np.hypot((x - fx * k) / fr, (s - fs) / (fr * 2.0)); c = c * (1 - .65 * np.exp(-d * d))[..., None]
    return c, fib * .2 - .8 * pore, .37 + .04 * fib + .14 * pore, w / W, h / L

def paint_edge():
    w, h = 4096, 128
    u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
    u = u.astype(np.float32); n = v.astype(np.float32) * P.seat_t
    per = lambda cells, y, sd: noise(u * cells, y, 0, sd, wrapx=cells)
    nw = n + .16 * per(24, n / 9, 1) + .07 * per(90, n / 4, 2)
    plies = 9; q = nw / P.seat_t * plies; i = np.floor(q); fr = q - i
    glue = np.exp(-((np.minimum(fr, 1 - fr)) / .11) ** 2)
    grain = per(700, n / .35, 4) * .6 + per(200, n / .22, 5) * .4
    alt = np.where(i % 2 == 0, .10, -.11)
    t = .70 + alt + .05 * per(16, i * 1.7, 6) + .11 * grain - .34 * glue * (.75 + .35 * per(40, i * 2.3, 7))
    spot = sstep(.72, .9, per(150, n / 2.2, 8)); t = t - .35 * spot
    c = ramp(t, [(82, 48, 16), (134, 85, 32), (174, 118, 50), (210, 152, 73), (226, 173, 95)])
    return c, grain * .3 - .9 * glue - spot, .50 + .08 * grain, w / EDGE_LEN, h / P.seat_t

def to_image(name, arr, colour):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False, is_data=not colour)
    px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(arr, 0, 1)
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im

def material(name, maps, relief_mm):
    col, hgt, rgh, sx, sy = maps
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * .5 * sx * relief_mm
    gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * .5 * sy * relief_mm
    nrm = np.dstack([-gx, -gy, np.ones_like(gx)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    orm = np.dstack([np.ones_like(rgh), np.clip(rgh, .05, 1), np.zeros_like(rgh)])
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = 0; b.inputs['IOR'].default_value = 1.5
    def tex(suffix, arr, c):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = to_image(f'{name}_{suffix}', arr, c); return n
    nt.links.new(tex('color', col, True).outputs[0], b.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex('orm', orm, False).outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(tex('normal', nrm * .5 + .5, False).outputs[0], nm.inputs['Color'])
    nt.links.new(nm.outputs[0], b.inputs['Normal'])
    m.use_backface_culling = True
    return m

# ------------------------------------------------------------------ assembly
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.length_unit = 'MILLIMETERS'
    solid = bpy.data.materials.new('tmp'); parts = []
    legs = [('Leg_front_left', -1, 1, 11, ((13, 0, 38, 7.5),)), ('Leg_front_right', 1, 1, 12, ((3, 14, 168, 3.0),)),
            ('Leg_rear_left', -1, -1, 13, ()), ('Leg_rear_right', 1, -1, 14, ((9, 0, 235, 3.2),))]
    for n, sx, sz, seed, kn in legs: parts.append(build_leg(n, sx, sz, solid, seed, kn))
    ya = SEAT_BOTTOM - P.apron_h
    rails = [('Apron_front', 'x', 1, ya, P.apron_h, P.apron_t, P.apron_z), ('Apron_rear', 'x', -1, ya, P.apron_h, P.apron_t, P.apron_z),
             ('Apron_left', 'z', -1, ya, P.apron_h, P.apron_t, P.apron_x), ('Apron_right', 'z', 1, ya, P.apron_h, P.apron_t, P.apron_x),
             ('Stretcher_front', 'x', 1, P.fr_str_y, P.str_h, P.fr_str_t, P.fr_str_z), ('Stretcher_rear', 'x', -1, P.fr_str_y, P.str_h, P.fr_str_t, P.fr_str_z),
             ('Stretcher_left', 'z', -1, P.side_str_y, P.str_h, P.side_str_t, P.side_str_x), ('Stretcher_right', 'z', 1, P.side_str_y, P.str_h, P.side_str_t, P.side_str_x)]
    for i, (n, ax, sg, y0, h, t, o) in enumerate(rails): parts.append(build_rail(n, ax, sg, y0, h, t, o, solid, 21 + i))
    wood = material('Solid_acacia', paint_solid(), .05)
    for ob in parts: ob.data.materials[0] = wood
    bpy.data.materials.remove(solid)
    seat = build_seat([bpy.data.materials.new(f'tmp{i}') for i in range(3)])
    for i, m in enumerate((material('Veneer_top', paint_veneer(True), .03), material('Veneer_underside', paint_veneer(False), .03),
                           material('Plywood_edge', paint_edge(), .06))):
        old = seat.data.materials[i]; seat.data.materials[i] = m; bpy.data.materials.remove(old)
    parts.append(seat)
    root = bpy.data.objects.new('Counter_stool', None); bpy.context.collection.objects.link(root)
    for ob in parts: ob.parent = root
    for k, v in PARAMS.items(): root[k] = v
    # keep this generator inside the .blend so it stays editable
    txt = bpy.data.texts.new('build_stool.py'); txt.write(open(os.path.abspath(__file__)).read())
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'stool.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', export_yup=True,
                              export_apply=True, export_image_format='JPEG', export_image_quality=93,
                              export_tangents=False, export_extras=False)
    print('atlas used', Packer.x, 'of', ATLAS_W, '| faces', sum(len(o.data.polygons) for o in parts))
main()
