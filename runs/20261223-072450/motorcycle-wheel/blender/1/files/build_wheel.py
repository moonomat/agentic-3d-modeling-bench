"""Parametric spoked motorcycle rear wheel (18" rim, 38T sprocket, drum hub).
Run:  blender -b -P build_wheel.py          -> result.glb + result.blend next to this file
All dimensions in metres / degrees, wheel frame: +Z = axle towards the sprocket, origin on the axle.
Edit P (and the profile tables) and re-run; every part is regenerated from these numbers.
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

OUT = os.path.dirname(os.path.abspath(__file__))
# ------------------------------------------------------------------ PARAMETERS
P = dict(
    # placement of the wheel in the scene (Blender axes, Z up; exporter converts to Y up)
    axle_dir=(-0.0160, -0.9994, 0.0318), axle_point=(0.0045, 0.0, -0.0004),
    mid_z=-0.0300,                      # centre plane of rim + tyre along the axle
    # --- tyre
    tyre_rc=0.262,                      # radius of section centre used for the polar tread coordinates
    tread_pitches=46, tile_cols=8,
    zigzag_depth=0.0024, zigzag_top=0.0050, zigzag_floor=0.0022,
    centre_depth=0.0016, centre_top=0.0040, centre_floor=0.0014,
    wear_bars=(-107.5, -17.5, 72.5, 162.5), wear_bar_half=1.6, wear_bar_keep=0.25,
    tyre_shift=(0.0001, -0.0005, 0.0004), tyre_tilt=(-0.144, 0.075),   # seating of the tyre on the rim: offset (m) and tilt (deg about x, y)
    side_shift=0.505,                   # pitch offset between the two shoulders
    # --- rim
    dimple_h=0.0024, dimple_r0=0.0030, dimple_r1=0.0082, nipple_offset_z=0.0032, nipple_phase=1.93,
    # --- spokes / nipples (4 families of 9, 40 deg apart)
    spokes_per_family=9, spoke_r=0.00190, spoke_butt_r=0.00205, hole_circle_r=0.0955, hole_r=0.0034, head_r=0.0031,
    nipple_r=0.0032, nipple_len=0.0105, nipple_taper=0.0030,
    # --- hub
    hub_segs=144, rib_angle=57.1, rib_t=0.0042, outer_rib_t=0.0040, outer_rib_r=0.0930, outer_rib_angle=56.0,
    # --- sprocket
    teeth=38, tooth_phase=7.03, tip_r=0.0997, root_r=0.0915, seat_r=0.0052,
    spr_front=0.0562, spr_back=0.0450, spr_tip_front=0.0540, spr_tip_back=0.0490, spr_chamfer_r=0.0885,
    spr_bore=0.0470, hole_n=4, light_r=0.0159, light_circle=0.0648, light_off=26.9,
    bolt_circle=0.0527, bolt_angles=(57.1, 146.8, -123.2, -33.3), nut_af=0.0182, nut_top=0.0629,
    nut_phase=(-10.0, -16.3, -23.2, -16.5), stud_r=0.0048, stud_top=0.0648, tab_dir=(12, 185, 190, 12),
    # --- sleeve in the centre
    sleeve_r=0.0154, bore_r=0.0083, sleeve_top=0.0787, sleeve_lugs=((84, 0.0198), (272, 0.0186)),
    # --- valve, balance weight
    valve_angle=-152.95, valve_tip=0.1993, valve_r=0.0032, valve_nut_af=0.0108, valve_nut=(0.2138, 0.2200),
    weight_family='A', weight_index=6, weight_from=0.0055, weight_len=0.0205,
)
# spoke family: rim angle, rim side(+1 = sprocket side), hub angle & z where the shank line crosses r=0.100, hole angle, flange, exit side
SPOKES = dict(
    A=dict(rim=21.97, side=+1, hub=57.67, hub_z=+0.0004, hole=58.97, flange='top', out=+1),
    B=dict(rim=31.80, side=-1, hub=-4.18, hub_z=-0.0618, hole=-7.45, flange='bot', out=-1),
    C=dict(rim=42.04, side=+1, hub=6.79, hub_z=-0.0113, hole=-1.03, flange='top', out=-1),
    D=dict(rim=11.89, side=-1, hub=47.04, hub_z=-0.0505, hole=52.55, flange='bot', out=+1),
)
FLANGE = dict(top=(-0.0094, -0.0009), bot=(-0.0612, -0.0520))   # z range of each spoke flange at the hole circle
# profiles: (radius, z[, fillet]) ; tyre/rim z is measured from the centre plane and mirrored
TYRE_TREAD = [(.3146, 0), (.3144, .0055), (.3139, .0105), (.3127, .018), (.3110, .025), (.3096, .030), (.3067, .0362), (.3034, .0402), (.2992, .0439), (.2928, .0483), (.2886, .0510)]
TYRE_WALL = [(.2886, .0510), (.2800, .0484), (.2725, .0472), (.2650, .0450), (.2600, .0430), (.2550, .0406), (.2505, .0381), (.2480, .0361), (.2460, .0336), (.2443, .0305), (.2437, .0290)]
SHOULDER_FLOOR = [(0, .0480), (38, .0500), (45, .0506), (50, .0505), (59.7, .0513), (66.5, .0502), (69.5, .0518), (72, None)]  # polar floor radius, None = blends into wall
RIM = [(.2189, 0), (.2196, .005), (.2215, .009), (.2239, .013), (.2254, .0165), (.2263, .020), (.2272, .0255), (.2280, .030), (.2289, .0332), (.2305, .0347), (.2335, .0353), (.2365, .0351), (.2395, .0345), (.2415, .0334), (.2430, .0318), (.2443, .0304), (.2455, .0285)]
FIN_Z = (-.0204, -.0304, -.0405)
HUB = [(.0405, .0427, 0), (.0698, .0427, .003), (.0705, .0041, .015), (.1075, -.0035, .003), (.1075, -.0094, .0027), (.0846, -.0096, .0035), (.0846, -.0158, .003)]
for _i, _z in enumerate(FIN_Z):
    HUB += [(.0935, _z, .0010), (.0885, _z - .0025, .0016)] + ([(.0885, FIN_Z[_i + 1] + .0025, .0016)] if _i < 2 else [])
HUB += [(.0885, -.0520, .003), (.1075, -.0521, .0028), (.1075, -.0583, .003), (.0890, -.0628, .0010), (.0879, -.0730, .0010), (.0845, -.0730, .0010),
        (.0859, -.0692, .0008), (.0859, -.0672, .0004), (.0840, -.0671, .0004), (.0834, -.0622, .0008), (.0802, -.0621, .0004), (.0802, -.0290, .001),
        (.0786, -.0262, .0010), (.0776, -.0020, .0050), (.0735, .0012, .004), (.0686, .0070, .003), (.0674, .0104, 0), (.0674, .0412, 0), (.0405, .0412, 0)]
HUB_SLEEVE = [(.0083, -.0590, 0), (.0083, -.0685, 0), (.0200, -.0685, 0), (.0205, -.0708, .0004), (.0300, -.0710, .0012), (.0306, -.0665, .0015), (.0317, -.0610, .002), (.0335, .0150, 0), (.0346, .0400, 0), (.0083, .0400, 0)]
RIB_ARCH = [(.0330, -.0590), (.0345, -.0520), (.0360, -.0400), (.0380, -.0325), (.0400, -.0288), (.0440, -.0246), (.0480, -.0216), (.0520, -.0197), (.0560, -.0187), (.0600, -.0185), (.0640, -.0186), (.0680, -.0191), (.0720, -.0207), (.0750, -.0230), (.0775, -.0258), (.0790, -.0275)]
WEB_Z, POCKET_Z, RIDGE_Z = .0102, .0390, .0288
POCKET_EDGE = [(33, 12), (36, 14), (38, 15), (40, 16.8), (42, 18), (44, 19.6), (46, 20.6), (48, 21.8), (50, 22.8), (52, 23.8), (54, 23.8), (56, 22), (58, 20), (60, 18.4), (62, 17.6), (66.5, 17)]  # r(mm) -> half angle from the boss centre
CAP = [(.0120, .0560, 0), (.0120, .0630, 0), (.0262, .0630, .0012), (.0283, .0652, .0012), (.0350, .0652, .0010), (.0355, .0582, .0002), (.0412, .0582, .0008), (.0432, .0560, .0005), (.0432, .0500, 0)]
PLATE = [(.0425, .0545, 0), (.0436, .0562, 0), (.0450, .0572, .0006), (.0524, .0572, .0006), (.0540, .0558, .0006), (.0535, .0545, 0)]
CARRIER = [(.0300, .0420, 0), (.0415, .0420, 0), (.0450, .0460, .001), (.0490, .0500, 0), (.0300, .0500, 0)]
BEARING = [((.0083, .0115), -.0704, 'steel_bright'), ((.0115, .0178), -.0700, 'seal'), ((.0178, .0205), -.0705, 'steel_bright')]

rad = math.radians
rng = np.random.default_rng(7)
# ------------------------------------------------------------------ PROCEDURAL TEXTURES
def fbm(h, w, beta, seed, stretch=(1, 1)):
    """Periodic fractal noise, spectrum 1/f^beta, normalised to mean .5"""
    g = np.random.default_rng(seed)
    f = np.hypot(np.fft.fftfreq(h)[:, None] * h * stretch[0], np.fft.rfftfreq(w)[None] * w * stretch[1]); f[0, 0] = 1
    a = np.fft.rfft2(g.standard_normal((h, w))) / f ** beta; a[0, 0] = 0
    n = np.fft.irfft2(a, s=(h, w)); return np.clip(.5 + .2 * n / n.std(), 0, 1)
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    return np.asarray(a, float) * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]
def image(name, rgb, data=False):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1); im.pixels.foreach_set(px.ravel()); im.pack(); return im
def normal_from(height, strength):
    dx = np.roll(height, -1, 1) - np.roll(height, 1, 1); dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    n = np.dstack([-dx * strength, -dy * strength, np.ones_like(dx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def material(name, col, rough, metal, nrm=None):
    """col: HxWx3 sRGB array or tuple; rough/metal arrays or floats"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def tex(arr, nm, data):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(nm, arr, data); return t
    if isinstance(col, np.ndarray): nt.links.new(tex(col, name + '_col', False).outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*[c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in col], 1)
    if isinstance(rough, np.ndarray):
        mt = metal if isinstance(metal, np.ndarray) else np.full(rough.shape, float(metal))
        t = tex(np.dstack([np.ones_like(rough), rough, mt]), name + '_orm', True); s = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs['Green'], b.inputs['Roughness']); nt.links.new(s.outputs['Blue'], b.inputs['Metallic'])
    else: b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if nrm is not None:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(nrm, name + '_nrm', True).outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    return m
def make_materials():
    M = {}; N = 1024
    a, b, c = fbm(N, N, 1.4, 1), fbm(N, N, .9, 2), fbm(N, N, 1.8, 3)
    def metal(name, base, dark, rust, rust_amt, rough, met, bump, s):
        a, b, c = fbm(N, N, 1.4, s), fbm(N, N, .9, s + 1), fbm(N, N, 1.8, s + 2)
        t = smooth(.6 * a + .4 * b, .3, .75); r = smooth(.55 * c + .45 * b, .72 - rust_amt * .5, .92 - rust_amt * .5)
        col = mix(mix(base, dark, t).reshape(-1, 3), rust, r.ravel()).reshape(N, N, 3) * (.93 + .14 * b[..., None])
        M[name] = material(name, col, np.clip(rough + .25 * (b - .5) + .2 * r, .05, 1), np.clip(met * (1 - .8 * r), 0, 1), normal_from(b * .6 + a * .4, bump))
    metal('aluminium_cast', (.58, .545, .49), (.475, .44, .385), (.46, .39, .31), .06, .52, .75, .8, 10)
    metal('aluminium_grimy', (.44, .41, .35), (.31, .285, .235), (.29, .24, .17), .22, .46, .60, .7, 20)
    metal('drum_liner', (.40, .36, .29), (.27, .235, .17), (.31, .24, .15), .30, .50, .60, 1.0, 30)
    metal('sprocket_steel', (.36, .33, .285), (.28, .25, .21), (.33, .25, .18), .20, .55, .60, 1.1, 40)
    metal('greasy_steel', (.24, .21, .17), (.14, .125, .10), (.26, .19, .125), .25, .50, .45, 2.0, 50)
    metal('steel_bright', (.66, .64, .60), (.50, .48, .44), (.45, .36, .26), .10, .35, .90, .6, 60)
    metal('valve_brass', (.62, .55, .42), (.48, .41, .30), (.35, .28, .19), .15, .45, .75, .6, 70)
    metal('weight_lead', (.50, .49, .47), (.40, .385, .36), (.36, .31, .25), .10, .55, .60, .8, 80)
    M['seal'] = material('seal', (.17, .18, .20), .55, .0)
    M['bore_dark'] = material('bore_dark', (.12, .10, .08), .8, .2)
    # --- chrome rim: u = 1 turn, v = profile
    H, W = 512, 4096
    a, b, c = fbm(H, W, 1.3, 5, (1, .085)), fbm(H, W, .8, 6, (1, .085)), fbm(H, W, 1.6, 7, (1, .085))
    spots = smooth(.5 * a + .5 * b, .70, .78); haze = .15 + smooth(c, .3, .85) * .6
    col = mix(mix((.68, .68, .675), (.53, .505, .45), haze).reshape(-1, 3), (.38, .24, .14), (spots * .85).ravel()).reshape(H, W, 3)
    M['chrome'] = material('chrome', col, np.clip(.24 + .22 * haze + .50 * spots + .08 * (b - .5), .05, 1), 1 - .85 * spots)
    # --- spokes: one column per spoke, v = length
    H, W, n = 512, 36 * 32, 36
    a, b = fbm(H, W, 1.1, 8, (1, 4)), fbm(H, W, .7, 9)
    lvl = np.repeat(np.clip(np.random.default_rng(3).permutation(np.linspace(0, 1, n)) * .95, 0, 1), 32)[None]
    r = np.clip(lvl * .95 + (a - .5) * 1.0 - .18, 0, 1)
    col = mix(mix((.47, .435, .375), (.38, .34, .28), b).reshape(-1, 3), (.37, .26, .175), r.ravel()).reshape(H, W, 3)
    M['spoke_steel'] = material('spoke_steel', col, np.clip(.5 + .3 * r + .15 * (b - .5), 0, 1), .65 - .45 * r)
    # --- rubber: u = 1 turn, v = polar section angle ; dust collects in the grooves
    H, W = 1024, 4096
    u = ((np.arange(W) + .5) / W * P['tread_pitches']) % 1; phi = ((np.arange(H) + .5) / H - .5) * 2 * PHI_MAX
    tu = (np.arange(96) + .5) / 96; g = groove_mask(tu, phi); idx = (u * 96).astype(int) % 96; g = g[:, idx]
    a, b, c = fbm(H, W, 1.5, 11, (1, .11)), fbm(H, W, .8, 12, (1, .11)), fbm(H, W, 1.2, 13, (1, .11))
    dust = np.clip(.18 + .75 * smooth(.55 * a + .45 * c, .38, .80) + .12 * (b - .5) - .08 * smooth(abs(phi), 60, 85)[:, None], 0, 1)
    dust = np.clip(dust * .75 + g * (.45 + .4 * b), 0, 1)
    col = mix((.185, .185, .180), (.44, .375, .295), dust * .68) * (.92 + .16 * b[..., None])
    M['rubber'] = material('rubber', col, np.clip(.72 + .2 * dust + .1 * (b - .5), 0, 1), 0.0)
    return M
# ------------------------------------------------------------------ MESH HELPERS
def pol(r, a, z=0.): return (r * math.cos(rad(a)), r * math.sin(rad(a)), z)
def fillet(pts, closed=False, step=14):
    """Round the corners of a polyline [(x, y, radius)]"""
    out = []; n = len(pts)
    for i, p in enumerate(pts):
        r = p[2] if len(p) > 2 else 0
        if r <= 0 or (not closed and i in (0, n - 1)): out.append((p[0], p[1])); continue
        c = Vector(p[:2]); a = Vector(pts[i - 1][:2]) - c; b = Vector(pts[(i + 1) % n][:2]) - c; la, lb = a.length, b.length; a /= la; b /= lb
        ang = a.angle(b)
        if ang > rad(176): out.append(tuple(c)); continue
        t = min(r / math.tan(ang / 2), la * .49, lb * .49); r = t * math.tan(ang / 2); m = c + (a + b).normalized() * (r / math.sin(ang / 2))
        v0 = c + a * t - m; tot = v0.angle_signed(c + b * t - m); k = max(2, int(abs(math.degrees(tot)) / step))
        for j in range(k + 1):
            s = -tot * j / k; out.append((m.x + v0.x * math.cos(s) - v0.y * math.sin(s), m.y + v0.x * math.sin(s) + v0.y * math.cos(s)))
    return out
def uv_box(tile):
    def f(co, no):
        ce = sum(co, Vector()) / len(co)
        if abs(no.z) > .7: return [(p.x / tile, p.y / tile) for p in co]
        rr = math.hypot(ce.x, ce.y); a0 = math.atan2(ce.y, ce.x); rep = max(1, round(2 * math.pi * rr / tile)); res = []
        for p in co:
            d = math.atan2(p.y, p.x) - a0; d = (d + math.pi) % (2 * math.pi) - math.pi; res.append(((a0 + d) / (2 * math.pi) * rep, p.z / tile))
        return res
    return f
class Part:
    def __init__(s): s.v = []; s.f = []; s.uv = []
    def add(s, v, f, uv=None):
        o = len(s.v); s.v += [tuple(p) for p in v]; s.f += [tuple(i + o for i in q) for q in f]
        s.uv += uv if uv else [None] * len(f)
    def build(s, name, mat, uvf=None, sharp=32, recalc=True, weld=1e-6):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); vs = [bm.verts.new(p) for p in s.v]; L = bm.loops.layers.uv.new('UVMap')
        for q, uv in zip(s.f, s.uv):
            try: fc = bm.faces.new([vs[i] for i in q])
            except ValueError: continue
            if uv:
                for l, t in zip(fc.loops, uv): l[L].uv = t
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges)
        if recalc: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        if uvf:
            for fc in bm.faces:
                for l, t in zip(fc.loops, uvf([l.vert.co for l in fc.loops], fc.normal)): l[L].uv = t
        shade(bm, sharp); bm.to_mesh(me); bm.free(); return obj(name, me, mat)
def shade(bm, sharp):
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2: e.smooth = e.calc_face_angle(0) < rad(sharp)
def obj(name, me, mat):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat and not me.materials: me.materials.append(MAT[mat])
    return o
def lathe(part, prof, segs, closed=True, M=None, phase=0.):
    n = len(prof); v = []; f = []
    for k in range(segs):
        c, s = math.cos(2 * math.pi * k / segs + phase), math.sin(2 * math.pi * k / segs + phase)
        v += [Vector((r * c, r * s, z)) for r, z in prof]
    for k in range(segs):
        for i in range(n if closed else n - 1):
            a, b = k * n + i, k * n + (i + 1) % n; c, d = ((k + 1) % segs) * n + (i + 1) % n, ((k + 1) % segs) * n + i; f.append((a, d, c, b))
    if M: v = [M @ p for p in v]
    part.add(v, f)
def solid(part, prof, segs, M=None, phase=0.):
    """revolved solid whose profile starts and ends on the axis"""
    eps = 1e-9; lathe(part, [(max(r, eps), z) for r, z in prof], segs, False, M, phase)
def prism(part, loop, z0, z1, ch=0., M=None):
    """extruded polygon with a chamfered top"""
    n = len(loop); c = Vector((sum(p[0] for p in loop) / n, sum(p[1] for p in loop) / n)); rm = max((Vector(p) - c).length for p in loop)
    ins = [tuple(c + (Vector(p) - c) * (1 - ch / rm)) for p in loop]; v = [Vector((*p, z0)) for p in loop] + [Vector((*p, z1 - ch * .6)) for p in loop] + [Vector((*p, z1)) for p in ins]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(2 * n, 3 * n))]
    part.add([M @ p for p in v] if M else v, f)
def hexagon(af, phase=0., cx=0., cy=0.):
    R = af / 2 / math.cos(rad(30)); return [(cx + R * math.cos(rad(phase + 30 + 60 * i)), cy + R * math.sin(rad(phase + 30 + 60 * i))) for i in range(6)]
def frame(o, z): return Matrix.Translation(o) @ Vector(z).to_track_quat('Z', 'Y').to_matrix().to_4x4()
def sweep(part, path, radii, sides, uv=None):
    path = [Vector(p) for p in path]; n = len(path); v = []; f = []; uvs = []; ref = None; L = [0]
    for i in range(1, n): L.append(L[-1] + (path[i] - path[i - 1]).length)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        ref = (Vector((0, 0, 1)) if ref is None else ref); x = (ref - t * ref.dot(t)).normalized(); ref = x; y = t.cross(x)
        v += [p + (x * math.cos(2 * math.pi * k / sides) + y * math.sin(2 * math.pi * k / sides)) * radii[i] for k in range(sides)]
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides; f.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k))
            if uv: u0, du = uv; q = lambda kk, ii: (u0 + du * (.15 + .7 * kk / sides), L[ii] / L[-1]); uvs.append([q(k, i), q(k + 1, i), q(k + 1, i + 1), q(k, i + 1)])
    for e, rev in ((0, True), (n - 1, False)):
        q = [e * sides + k for k in range(sides)]; f.append(tuple(q[::-1] if rev else q))
        if uv: uvs.append([(uv[0] + uv[1] * .5, .01 if rev else .99)] * sides)
    part.add(v, f, uvs or None)
def cdt(pts, zs, segs):
    r = delaunay_2d_cdt([Vector(p) for p in pts], segs, [], 0, 1e-7); V = [(p.x, p.y) for p in r[0]]
    Z = [zs[o[0]] if o else None for o in r[3]]; return V, Z, [tuple(t) for t in r[2]]
def inside(x, y, poly):
    x, y = np.asarray(x, float), np.asarray(y, float); c = np.zeros(np.broadcast(x, y).shape, bool); n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if y0 != y1: c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return c
# ------------------------------------------------------------------ TYRE
PHI_MAX = 122.; MU, MP = .0420, .00095          # metres per pitch / per polar degree (tread unrolled)
def catmull(pts, k=8):
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(p) - 2):
        for t in np.arange(k) / k: o.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.array(o + [p[-2]])
def tyre_tables():
    c = np.vstack([catmull(TYRE_TREAD), catmull(TYRE_WALL)[1:]]); d = c - [P['tyre_rc'], 0]
    ph, rho = np.degrees(np.arctan2(d[:, 1], d[:, 0])), np.hypot(*d.T); fl = SHOULDER_FLOOR
    fr = [r if r else float(np.interp(p, ph, rho)) for p, r in fl]; return ph, rho, [p for p, _ in fl], fr
T_PH, T_RHO, F_PH, F_RHO = tyre_tables(); CORNER = math.degrees(math.atan2(TYRE_WALL[0][1], TYRE_WALL[0][0] - P['tyre_rc']))
def rho_top(p): return float(np.interp(abs(p), T_PH, T_RHO))
def shoulder_depth(p): p = abs(p); return max(0., rho_top(p) - float(np.interp(p, F_PH, F_RHO))) if p < F_PH[-1] else 0.
# tread features of the sprocket-side half in (pitch fraction, polar deg); other half = mirrored + shifted
ZIG = [(.02, 17.3), (.09, 28.), (.70, 28.), (.79, 17.3)]
RIB_TOP = [(.385, 51.0), (.885, 40.6)]; RIB_FLOOR = [(.385, 52.0), (.885, 41.9)]
LUG_TOP = [(.885, 48.0), (1.225, 56.6), (1.225, CORNER), (1.208, 71.0), (.562, 71.0), (.545, CORNER), (.545, 56.6)]
LUG_FLOOR = [(.885, 45.4), (1.262, 54.6), (1.262, CORNER), (1.240, 71.6), (.530, 71.6), (.508, CORNER), (.508, 54.6)]
def offset_line(pts, d):
    """miter offset of a polyline in metric tread space; d in metres"""
    q = np.array(pts) * [MU, MP]; o = []
    for i in range(1, len(q) - 1):
        a = q[i] - q[i - 1]; b = q[i + 1] - q[i]; a /= np.hypot(*a); b /= np.hypot(*b); na, nb = np.array([-a[1], a[0]]), np.array([-b[1], b[0]])
        m = na + nb; m /= np.hypot(*m); o.append((q[i] + m * d / max(.4, m @ na)) / [MU, MP])
    return [tuple(p) for p in o]
def periodic(base, reps=(-2, 3)): return [(u + k, p) for k in range(*reps) for u, p in base]
def zig_center():
    q = periodic(ZIG, (-3, 4)); f = fillet([(u * MU, p * MP, .0031) for u, p in q], step=30); return [(x / MU, y / MP) for x, y in f]
LOWER = ([0, 17.3, 28.0, 40.6, 48.0, 51.0, 57.0, 90.], [0, 17.0, 26.8, 38.8, 45.8, 50.6, 57.0, 90.])   # polar angles of the sprocket-side features -> same feature on the drum side
def half(side):  # -> transform of features to the given side
    return (lambda pts: list(pts)) if side > 0 else (lambda pts: [(u + P['side_shift'], -float(np.interp(p, *LOWER)) if abs(p) <= 90 else -p) for u, p in pts])
def features():
    """list of (polyline, kind, floor?) and region polygons"""
    F = []; w = [('zig', P['zigzag_top'], P['zigzag_floor'])]; zc = zig_center()
    for s in (1, -1):
        T = half(s)
        for lvl, wd in ((0, P['zigzag_top']), (1, P['zigzag_floor'])):
            for sg in (1, -1): F.append((T(offset_line(zc, sg * wd / 2)), 'zig', lvl, False))
        F.append((T(periodic(RIB_TOP)), 'sh', 0, False)); F.append((T(periodic(RIB_FLOOR)), 'sh', 1, False))
        for k in (-2, -1, 0, 1):
            F.append((T([(u + k, p) for u, p in LUG_TOP]), 'sh', 0, True)); F.append((T([(u + k, p) for u, p in LUG_FLOOR]), 'sh', 1, True))
            F.append((T([(LUG_TOP[2][0] + k, CORNER), (LUG_TOP[5][0] + k, CORNER)]), 'sh', 0, False))
        F.append((T([(-3, F_PH[-1]), (3, F_PH[-1])]), 'sh', 0, False))
    for lvl, wd in ((0, P['centre_top']), (1, P['centre_floor'])):
        for sg in (1, -1): F.append(([(-3, sg * wd / 2 / MP), (3, sg * wd / 2 / MP)], 'cen', lvl, False))
    return F
def region(u, p, feats=None):
    """0 = tread surface, 1 = groove floor, -1 = groove wall ; + kind, for arrays"""
    u, p = np.broadcast_arrays(np.asarray(u, float), np.asarray(p, float)); res = np.zeros(u.shape, int); kind = np.zeros(u.shape, int)
    def band(t, wd):
        a, b = offset_line(ZC, wd / 2), offset_line(ZC, -wd / 2); return inside(t[0], t[1], a + b[::-1])
    for s in (1, -1):
        uu = (u - (0 if s > 0 else P['side_shift'])) % 1; pp = p * s
        if s < 0: pp = np.where(np.abs(pp) <= 90, np.interp(pp, *LOWER[::-1]), pp)
        t, f = band((uu, pp), P['zigzag_top']), band((uu, pp), P['zigzag_floor']); res[t] = -1; res[f] = 1; kind[t] = 1
        y = lambda b: np.interp(uu, [q[0] for q in periodic(b)], [q[1] for q in periodic(b)])
        top = (pp > y(RIB_TOP)) & (pp < F_PH[-1]); lt = np.zeros(u.shape, bool); lf = lt.copy()
        for k in (-1, 0): lt |= inside(uu, pp, [(a + k, b) for a, b in LUG_TOP]); lf |= inside(uu, pp, [(a + k, b) for a, b in LUG_FLOOR])
        fl = (pp > y(RIB_FLOOR)) & (pp < F_PH[-1]) & ~lf; res[top] = -1; res[fl] = 1; res[lt] = 0; kind[top] = 2
    c = np.abs(p) < P['centre_top'] / 2 / MP; res[c] = -1; kind[c] = 3; res[np.abs(p) < P['centre_floor'] / 2 / MP] = 1; return res, kind
ZC = zig_center()
def groove_mask(tu, phi):
    r, k = region(tu[None, :], phi[:, None]); return np.where(r == 1, 1., np.where(r == -1, .6, 0.)) * np.where(k == 3, .5, 1)
def clip_seg(a, b):
    (x0, y0), (x1, y1) = a, b
    if x0 > x1: a, b = b, a; (x0, y0), (x1, y1) = a, b
    if x1 <= 1e-9 or x0 >= 1 - 1e-9: return None
    if x0 < 0: y0 += (y1 - y0) * (0 - x0) / (x1 - x0); x0 = 0.
    if x1 > 1: y1 = y0 + (y1 - y0) * (1 - x0) / (x1 - x0); x1 = 1.
    return (x0, y0), (x1, y1)
def make_tyre():
    pts, tag, segs, key = [], [], [], {}
    def pt(p, t):
        k = (round(p[0], 6), round(p[1], 4))
        if k not in key: key[k] = len(pts); pts.append((p[0] * MU, p[1] * MP)); tag.append(t)
        return key[k]
    for line, kind, lvl, closed in features():
        for a, b in zip(line, line[1:] + ([line[0]] if closed else [])):
            c = clip_seg(a, b)
            if c:
                i, j = pt(c[0], (kind, lvl)), pt(c[1], (kind, lvl))
                if i != j: segs.append((i, j))
    fixed = np.array(pts); fixed = np.vstack([fixed, fixed + [MU, 0], fixed - [MU, 0]]); n = P['tile_cols']   # periodic copies keep both tile seams identical
    ph = sorted(set([0.] + [s * x for s in (1, -1) for x in list(np.arange(3.6, 74, 3.6)) + list(np.arange(78, PHI_MAX, 4.4)) + [PHI_MAX]]))
    for y in ph:
        for i in range(n + 1):
            u = i / n; p = (u * MU, y * MP); edge = i in (0, n); d = np.abs(fixed - p)
            if y in (ph[0], ph[-1]) or (np.hypot(*d.T).min() > .0013 and (not edge or d[d[:, 0] < 1e-6][:, 1].min() > .0011)):
                r, k = region(min(max(u, 1e-6), 1 - 1e-6), y); r, k = int(r), int(k)
                if r >= 0: pt((u, y), (('zig', 'zig', 'sh', 'cen')[k], r))
    V, Z, F = cdt(pts, tag, segs); lost = sum(z is None for z in Z)
    if lost: print('WARNING tread: untagged vertices', lost)
    part = Part(); n = P['tread_pitches']
    for k in range(n):
        vs, uv = [], []
        for (x, y), t in zip(V, Z):
            u, p = x / MU, y / MP; a = (k + u) * 360 / n; kind, lvl = t or ('zig', 0)
            d = lvl * dict(zig=P['zigzag_depth'], cen=P['centre_depth'], sh=0.)[kind] + (shoulder_depth(p) if kind == 'sh' and lvl else 0)
            if kind != 'sh' and lvl:
                q = min(abs((a - w + 180) % 360 - 180) for w in P['wear_bars']); f = min(1, max(0, (q - P['wear_bar_half']) / .6)); d *= P['wear_bar_keep'] + (1 - P['wear_bar_keep']) * f
            rho = rho_top(p) - d; vs.append(pol(P['tyre_rc'] + rho * math.cos(rad(p)), a, P['mid_z'] + rho * math.sin(rad(p)))); uv.append(((k + u) / n, p / PHI_MAX / 2 + .5))
        part.add(vs, F, [[uv[i] for i in t] for t in F])
    o = part.build('Tyre', 'rubber', sharp=28, recalc=False, weld=2e-6); c = Vector((0, 0, P['mid_z']))
    o.data.transform(Matrix.Translation(c + Vector(P['tyre_shift'])) @ Matrix.Rotation(rad(P['tyre_tilt'][0]), 4, 'X') @ Matrix.Rotation(rad(P['tyre_tilt'][1]), 4, 'Y') @ Matrix.Translation(-c))
    m = o.modifiers.new('normals', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 100; return o
# ------------------------------------------------------------------ RIM
def make_rim():
    prof = [(r, -z) for r, z in RIM[:0:-1]] + RIM; fine = []
    well = [z for z in np.arange(-.0165, .01651, .0015)]; c = np.array(prof); rz = lambda z: float(np.interp(z, c[7:-7, 1], c[7:-7, 0]))
    smoothc = catmull(prof, 3); keep = [tuple(p) for p in smoothc if abs(p[1]) > .0172 or p[0] > .2262]
    lo = [p for p in keep if p[1] < 0]; hi = [p for p in keep if p[1] > 0]; sc = smoothc[(np.abs(smoothc[:, 1]) < .022) & (smoothc[:, 0] < .2275)]
    prof = lo + [(float(np.interp(z, sc[:, 1], sc[:, 0])), z) for z in well] + hi
    offs = [-5, -3.6, -2.4, -1.9, -1.45, -1.0, -.5, 0, .5, 1.0, 1.45, 1.9, 2.4, 3.6]; cols = [(10 * k + P['nipple_phase'] + o) for k in range(36) for o in offs]
    arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]); arc /= arc[-1]; n = len(prof); v = []; f = []; uv = []; tot = len(cols)
    for i, a in enumerate(cols):
        k = i // len(offs); da = a - 10 * k - P['nipple_phase']; side = +1 if (k // 1) % 2 == 0 else -1   # rim angles 2,12,22..: even index on the sprocket side
        for r, z in prof:
            d = math.hypot(rad(da) * r, z - side * P['nipple_offset_z']); t = min(1, max(0, (P['dimple_r1'] - d) / (P['dimple_r1'] - P['dimple_r0'])))
            v.append(pol(r - (P['dimple_h'] * t * t * (3 - 2 * t) if abs(z) < .0168 else 0), a, P['mid_z'] + z))
    for i in range(tot):
        j = (i + 1) % tot; ua, ub = i / tot, (i + 1) / tot
        for m in range(n - 1): f.append((i * n + m, i * n + m + 1, j * n + m + 1, j * n + m)); uv.append([(ua, arc[m]), (ua, arc[m + 1]), (ub, arc[m + 1]), (ub, arc[m])])
    p = Part(); p.add(v, f, uv); return p.build('Rim', 'chrome', sharp=60, recalc=False)
# ------------------------------------------------------------------ SPOKES
def spoke_line(fam, k):
    s = SPOKES[fam]; o = 360 / P['spokes_per_family'] * k
    e = Vector(pol(.219, s['rim'] + o, P['mid_z'] + s['side'] * P['nipple_offset_z'])); h = Vector(pol(.100, s['hub'] + o, s['hub_z'])); return e, h, s['hole'] + o
def make_spokes():
    sp, ni = Part(), Part(); idx = 0; objs = []
    for fam, s in SPOKES.items():
        z0, z1 = FLANGE[s['flange']]; out = 1 if s['out'] > 0 else -1; face, far = (z1, z0) if out > 0 else (z0, z1)
        for k in range(P['spokes_per_family']):
            e, h, ha = spoke_line(fam, k); d = (h - e).normalized(); H = Vector(pol(P['hole_circle_r'], ha))
            dxy = Vector((d.x, d.y)); w = Vector((H.x - e.x, H.y - e.y)); t = w.dot(dxy) / dxy.length_squared; L = t - .0055
            a = e + d * L; zc = max(face + out * P['spoke_butt_r'] * .8, a.z) if out > 0 else min(face - P['spoke_butt_r'] * .8, a.z)
            ctrl = Vector((H.x, H.y, zc)); end = Vector((H.x, H.y, (z0 + z1) / 2)); path = [e + d * -.001, e + d * (L * .5), e + d * (L - .012)]
            rr = [P['spoke_r']] * 2 + [P['spoke_butt_r']]
            for j in range(7): q = j / 6; path.append(a * (1 - q) ** 2 + ctrl * 2 * q * (1 - q) + end * q * q); rr.append(P['spoke_butt_r'])
            headz = far + out * .0021; path.append(Vector((H.x, H.y, headz + out * .0006))); rr.append(P['spoke_butt_r'])
            sweep(sp, path, rr, 10, (idx / 36, 1 / 36))
            # domed head sitting in the far side of the flange hole
            hd = [(0, .0011), (P['head_r'] * .6, .0009), (P['head_r'], .0001), (P['head_r'], -.0010), (P['spoke_r'], -.0022), (0, -.0022)]
            q = Part(); solid(q, hd, 12, frame((H.x, H.y, headz), (0, 0, -out))); sp.add(q.v, q.f, [[((idx + .5) / 36, .97)] * len(x) for x in q.f])
            R, ln, tp = P['nipple_r'], P['nipple_len'], P['nipple_taper']
            solid(ni, [(0, -.004), (R, -.004), (R, ln - .001), (R * .97, ln), (P['spoke_r'] * 1.12, ln + tp), (0, ln + tp)], 12, frame(e, d)); idx += 1
    sp.build('Spokes', 'spoke_steel', sharp=45); ni.build('SpokeNipples', 'nipple', uv_box(.05), 40)
    e, h, _ = spoke_line(P['weight_family'], P['weight_index']); d = (h - e).normalized(); a, l = P['weight_from'], P['weight_len']; w = Part()
    lathe(w, fillet([(.0025, a, 0), (.0050, a, .0008), (.0067, a + l * .28, .004), (.0046, a + l, .0012), (.0018, a + l, 0)], False), 32, True, frame(e, d)); w.build('BalanceWeight', 'weight_lead', uv_box(.06), 50)
# ------------------------------------------------------------------ HUB
def boolean_cut(o, cutter):
    m = o.modifiers.new('holes', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = cutter
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old = o.data; o.data = me; me.name = old.name + '_cut'; bpy.data.objects.remove(cutter)
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); L = bm.loops.layers.uv.verify(); uf = uv_box(.15)
    for fc in bm.faces:
        for l, t in zip(fc.loops, uf([l.vert.co for l in fc.loops], fc.normal)): l[L].uv = t
    shade(bm, 32); bm.to_mesh(me); bm.free()
def make_hub():
    p = Part(); lathe(p, fillet(HUB, True), P['hub_segs']); hub = p.build('Hub', 'aluminium_cast', uv_box(.15))
    c = Part()
    for fam, s in SPOKES.items():
        z0, z1 = FLANGE[s['flange']]
        for k in range(P['spokes_per_family']):
            x, y, _ = pol(P['hole_circle_r'], s['hole'] + 40 * k); prism(c, [(x + P['hole_r'] * math.cos(t), y + P['hole_r'] * math.sin(t)) for t in np.arange(16) * math.pi / 8], z0 - .0009, z1 + .0022)
    boolean_cut(hub, c.build('cut', None))
    for f in hub.data.polygons:   # iron brake track gets its own material
        if .0790 < math.hypot(f.center.x, f.center.y) < .0803 and -.0621 < f.center.z < -.028: f.material_index = 1
    hub.data.materials.append(MAT['drum_liner'])
    # cooling-fin cross ribs
    r = Part(); t = P['outer_rib_t'] / 2
    for k in range(4):
        M = Matrix.Rotation(rad(P['outer_rib_angle'] + 90 * k), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'Y')   # local x -> -z , z -> radial
        prism(r, [(.0085, -t), (.0530, -t), (.0530, t), (.0085, t)], .0830, P['outer_rib_r'], .0010, M)
    r.build('HubFinRibs', 'aluminium_cast', uv_box(.15))
    s = Part(); lathe(s, fillet(HUB_SLEEVE, True), 96); boss = s.build('HubCentreBoss', 'aluminium_grimy', uv_box(.15)); boss.data.materials.append(MAT['aluminium_cast'])
    for f in boss.data.polygons: f.material_index = int(f.center.z < -.0700)   # machined end face
    # inner brake-chamber ribs with arched edge
    zt = lambda r: float(np.interp(r, [.066, .0686, .0720, .0760, .0776, .0790], [.0130, .0085, .0040, .0006, -.0025, -.0230]))   # stays inside the chamber wall
    r = Part(); t = P['rib_t'] / 2; ch = .0011; arch = RIB_ARCH; m = len(arch)
    for k in range(4):
        R = Matrix.Rotation(rad(P['rib_angle'] + 90 * k), 4, 'Z'); v = []; f = []
        for i, (rr, z) in enumerate(arch):
            a = Vector(arch[max(i - 1, 0)]); b = Vector(arch[min(i + 1, m - 1)]); d = (b - a).normalized(); nr, nz = -d.y, d.x   # normal pointing up into the web
            v += [R @ Vector(q) for q in ((rr, -t, zt(rr)), (rr + nr * ch, -t, z + nz * ch), (rr, -t + ch, z), (rr, t - ch, z), (rr + nr * ch, t, z + nz * ch), (rr, t, zt(rr)))]
        for i in range(m - 1):
            for j in range(5): f.append((i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j))
        r.add(v, f)
    r.build('HubInnerRibs', 'aluminium_grimy', uv_box(.15))
    make_web()
    for i, ((r0, r1), z, mat) in enumerate(BEARING):
        q = Part(); lathe(q, fillet([(r0, z + .003, 0), (r0, z, .0003), (r1, z, .0003), (r1, z + .003, 0)], True, 30), 64); q.build('Bearing_%d' % i, mat, uv_box(.08))
    q = Part(); lathe(q, [(P['bore_r'] - .0001, -.0690), (P['bore_r'] - .0001, P['sleeve_top'] - .004)], 48, False); q.build('AxleBore', 'bore_dark', uv_box(.1))
def make_web():
    """End wall of the brake chamber: 4 bolt bosses and 4 double pockets, one 90 deg sector triangulated and repeated"""
    pts, zs, segs, key = [], [], [], {}
    def pt(r, a, z):
        x, y = r * math.cos(rad(a)), r * math.sin(rad(a)); k = (round(x, 7), round(y, 7))
        if k not in key: key[k] = len(pts); pts.append((x, y)); zs.append(z)
        return key[k]
    def chain(q, closed=False):
        i = [pt(*c) for c in q]
        for a, b in zip(i, i[1:] + (i[:1] if closed else [])):
            if a != b: segs.append((a, b))
    r0, r1 = .0330, .0675; off = lambda r, d: math.degrees(d / r); E = [(r / 1000, a) for r, a in POCKET_EDGE]; edge = lambda r: float(np.interp(r, *zip(*E)))
    top = [(r, edge(r), WEB_Z) for r, _ in E]; arc = lambda r, a0, a1, z, n: [(r, a0 + (a1 - a0) * i / n, z) for i in range(n + 1)]
    chain(top + arc(.0668, 17, 73, WEB_Z, 14) + [(r, 90 - a, z) for r, a, z in top[::-1]])
    def loop(ra, rb, zf, inset):
        rs = [ra] + [r for r, _ in E if ra + .0006 < r < rb - .0006] + [rb]; L = [(r, edge(r) + off(r, inset), zf) for r in rs]
        chain(L + arc(rb, L[-1][1], 90 - L[-1][1], zf, 12)[1:-1] + [(r, 90 - a, z) for r, a, z in L[::-1]] + arc(ra, 90 - L[0][1], L[0][1], zf, 10)[1:-1], True)
    loop(.0365, .0494, POCKET_Z, .0016); loop(.0564, .0648, POCKET_Z, .0016)
    for r in (.0524, .0536): chain(arc(r, edge(r) + 1.2, 90 - edge(r) - 1.2, RIDGE_Z, 12))
    chain(arc(r0, 13.5, 76.5, .0360, 10))
    # bolt boss rings (half discs on both sector borders)
    c0 = P['bolt_circle']
    for rr, z in ((.0074, .0114), (.0092, .0133), (.0107, .0133), (.0128, WEB_Z)):
        for s in (0, 1):
            q = []
            for j in range(13):
                t = rad(180 - 15 * j); x, y = c0 + rr * math.cos(t), rr * math.sin(t); r, a = math.hypot(x, y), math.degrees(math.atan2(y, x)); q.append((r, 90 - a if s else a, z))
            chain(q)
    for a in (0, 90): pt(c0, a, .0114); pt(r0, a, WEB_Z); pt(r1, a, WEB_Z)
    for i in range(1, 18): a = 5 * i; pt(r1, a, WEB_Z)
    for a in (5, 10, 80, 85): pt(r0, a, WEB_Z)
    V, Z, F = cdt(pts, zs, segs); p = Part(); keep = []
    for t in F:
        c = (sum(V[i][0] for i in t) / 3, sum(V[i][1] for i in t) / 3)
        if math.hypot(*c) > .0325: keep.append(t[::-1])      # seen from below
    if any(z is None for z in Z): print('WARNING web: untagged', sum(z is None for z in Z))
    for k in range(4):
        R = Matrix.Rotation(rad(P['rib_angle'] + 90 * k), 4, 'Z'); p.add([R @ Vector((x, y, z if z is not None else WEB_Z)) for (x, y), z in zip(V, Z)], keep)
    p.build('HubWeb', 'aluminium_grimy', uv_box(.15), 40, recalc=False, weld=1e-5)
# ------------------------------------------------------------------ SPROCKET + CENTRE
def tooth_outline():
    n = P['teeth']; hp = 180 / n; rp = P['root_r'] + P['seat_r']; o = []
    half_t = [(0, P['tip_r']), (.42, P['tip_r'] - .0003), (.78, P['tip_r'] - .0010), (1.05, P['tip_r'] - .0020)]
    for ga in (80, 66, 52, 39, 26, 13, 0):    # roller seat, angle measured from the seat bottom
        x, y = P['seat_r'] * math.sin(rad(ga)), rp - P['seat_r'] * math.cos(rad(ga)); half_t.append((hp - math.degrees(math.atan2(x, y)), math.hypot(x, y)))
    for k in range(n):
        c = P['tooth_phase'] + 2 * hp * k; o += [(c - a, r) for a, r in half_t[:0:-1]][1:] + [(c + a, r) for a, r in half_t]
    return o
def make_sprocket():
    out = [pol(r, a)[:2] for a, r in tooth_outline()]; loops = [out]; bc = P['bolt_angles']
    for i in range(P['hole_n']):
        for s in (1, -1):
            x, y, _ = pol(P['light_circle'], P['rib_angle'] + 90 * i + s * P['light_off']); loops.append([(x + P['light_r'] * math.cos(t), y + P['light_r'] * math.sin(t)) for t in np.arange(40) * math.pi / 20])
    loops.append([pol(P['spr_bore'], a)[:2] for a in np.arange(0, 360, 5)]); ring = [pol(P['spr_chamfer_r'], a)[:2] for a in np.arange(0, 360, 4)]; mid = [pol((P['spr_chamfer_r'] + .0915) / 2 + .0008, a)[:2] for a in np.arange(0, 360, 4)]
    pts, segs = [], []
    for l in loops + [ring]:
        o = len(pts); pts += l; segs += [(o + i, o + (i + 1) % len(l)) for i in range(len(l))]
    nl = sum(len(l) for l in loops); V, _, F = cdt(pts, list(range(len(pts))), segs); part = Part()
    ctr = np.array([[sum(V[i][0] for i in t) / 3, sum(V[i][1] for i in t) / 3] for t in F]); ok = inside(ctr[:, 0], ctr[:, 1], out)
    for l in loops[1:]: ok &= ~inside(ctr[:, 0], ctr[:, 1], l)
    def z(p, zf, zt): t = max(0, (math.hypot(*p) - P['spr_chamfer_r']) / (P['tip_r'] - P['spr_chamfer_r'])); return zf + (zt - zf) * t ** 1.5
    n = len(V); fr = [(*p, z(p, P['spr_front'], P['spr_tip_front'])) for p in V]; bk = [(*p, z(p, P['spr_back'], P['spr_tip_back'])) for p in V]; f = [t for t, k in zip(F, ok) if k]
    walls = []; o = 0
    for l in loops: walls += [(o + i, o + (i + 1) % len(l), n + o + (i + 1) % len(l), n + o + i) for i in range(len(l))]; o += len(l)
    part.add(fr + bk, f + [tuple(i + n for i in t[::-1]) for t in f] + walls); part.build('Sprocket', 'sprocket_steel', uv_box(.16), 35)
def make_centre():
    p = Part(); lathe(p, fillet(CARRIER, True), 96)
    for a in P['bolt_angles']: solid(p, [(0, .0420), (.0085, .0420), (.0085, .0465), (0, .0465)], 24, Matrix.Translation(pol(P['bolt_circle'], a)))
    p.build('SprocketCarrier', 'sprocket_steel', uv_box(.16))
    p = Part(); lathe(p, fillet(PLATE, True), 120); p.build('LockPlate', 'sprocket_steel', uv_box(.16))
    p = Part(); lathe(p, fillet(CAP, True), 120)
    for a in (58, 140): solid(p, [(0, .0634), (.0008, .0634), (.0012, .0628), (0, .0628)], 10, Matrix.Translation(pol(.0218, a)))
    p.build('HubCap', 'greasy_steel', uv_box(.12))
    # circlip with open ends
    A = np.linspace(9.5, 355.5, 88); ring = []; q = Part(); z0, z1 = .0580, .0603
    for a in A:
        e = min(a - 9.5, 355.5 - a); ro = .0403 if e < 11 else .0403 - min(1, (e - 11) / 3) * .0012; ring.append((a, ro))
    v = [pol(r, a, z) for a, ro in ring for r, z in ((.0350, z0), (ro, z0), (ro, z1 - .0004), (ro - .0004, z1), (.0350, z1))]; n = len(ring)
    q.add(v, [(i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j) for i in range(n - 1) for j in range(5)] + [(4, 3, 2, 1, 0), tuple(range((n - 1) * 5, n * 5))]); q.build('Circlip', 'greasy_steel', uv_box(.12))
    # spacer sleeve with two pointed lugs
    q = Part(); R, B, T = P['sleeve_r'], P['bore_r'], P['sleeve_top']; lathe(q, fillet([(B, .0560, 0), (B, T, .0004), (R, T, .0006), (R, .0560, 0)], True, 30), 64)
    for a, ra in P['sleeve_lugs']:
        g = math.degrees(math.acos(R / ra)); prism(q, [pol(R * .7, a - g)[:2], pol(R, a - g)[:2], pol(ra - .0004, a - 1.5)[:2], pol(ra - .0004, a + 1.5)[:2], pol(R, a + g)[:2], pol(R * .7, a + g)[:2]], .0668, T - .0002, .0006)
    q.build('SpacerSleeve', 'greasy_steel', uv_box(.08))
    # studs, nuts, bent lock tabs
    q = Part()
    for a, ph, td in zip(P['bolt_angles'], P['nut_phase'], P['tab_dir']):
        x, y, _ = pol(P['bolt_circle'], a); prism(q, hexagon(P['nut_af'], ph, x, y), .0555, P['nut_top'], .0013)
        s = P['stud_r']; solid(q, fillet([(0, .0600, 0), (s, .0600, 0), (s, P['stud_top'], .0012), (0, P['stud_top'], 0)], False, 30), 24, Matrix.Translation((x, y, 0)))
        prism(q, [(-.0035, .0080), (.0035, .0080), (.0030, .0112), (-.0030, .0112)], .0555, .0608, .0007, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rad(td - 90), 4, 'Z'))
    q.build('SprocketNuts', 'sprocket_steel', uv_box(.06))
def make_valve():
    a = P['valve_angle']; d = -Vector(pol(1, a)); M = frame(Vector(pol(.222, a, P['mid_z'])), d); L = .222 - P['valve_tip']; r = P['valve_r']; q = Part()
    solid(q, fillet([(0, 0, 0), (r, 0, 0), (r, L, .0012), (0, L, 0)], False, 30), 24, M); q2 = P['valve_nut']; prism(q, hexagon(P['valve_nut_af'], 10), .222 - q2[1], .222 - q2[0], .0008, M); q.build('TyreValve', 'valve_brass', uv_box(.05))
# ------------------------------------------------------------------ BUILD
def main():
    global MAT
    bpy.ops.wm.read_factory_settings(use_empty=True); MAT = make_materials(); m = MAT['steel_bright'].copy(); m.name = 'nipple'; MAT['nipple'] = m
    make_tyre(); make_rim(); make_spokes(); make_hub(); make_sprocket(); make_centre(); make_valve()
    a = Vector(P['axle_dir']).normalized(); x = Vector((1, 0, 0)); x = (x - a * x.dot(a)).normalized(); y = a.cross(x)
    W = Matrix.Translation(P['axle_point']) @ Matrix((x, y, a)).transposed().to_4x4()
    parts = list(bpy.context.scene.objects); root = bpy.data.objects.new('MotorcycleWheel', None); bpy.context.scene.collection.objects.link(root); tris = 0
    for o in parts:
        o.data.transform(W); o.parent = root; o.data.update(); t = sum(len(p.vertices) - 2 for p in o.data.polygons); tris += t; print('PART %-18s tris %6d' % (o.name, t))
    print('TOTAL', tris); bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'result.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', export_yup=True, export_apply=True, export_animations=False, export_image_format='JPEG', export_image_quality=88)
main()
