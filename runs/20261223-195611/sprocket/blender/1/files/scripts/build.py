"""Parametric 13T / 520-pitch motorcycle front sprocket.
   blender -b -P build.py            -> /work/result.glb + /work/result.blend (live modifiers)
   All dimensions in mm / degrees, relative to the boss axis, Z = sprocket axis."""
import bpy, bmesh, math, os
import numpy as np
from math import sin, cos, tan, pi, radians as rad, hypot
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

P = dict(
    axis_pos=(-0.0043, 0.4975, -0.004),      # position of the boss axis / rear face in the scan frame
    # plate and boss
    plate_t=5.840, total_h=8.810, boss_r=17.00, boss_fillet=1.00, boss_edge=0.20,
    # chain wheel (520 chain, pitch 15.875)
    teeth=13, tooth_phase=7.621, tooth_offset=(0.045, 0.006),
    seat_center_r=33.656, seat_r=5.503, seat_angle=1.0596, flank_len=2.705, topping_r=7.027,
    tip_r=35.81, tip_corner_r=0.25,
    # curved side relief of the teeth: arc (R) tangent to the plate face, starting at radius r0
    bevel_top=dict(r0=29.106, R=15.417), bevel_bot=dict(r0=28.783, R=16.304),
    # spherical mud-relief pockets in the tooth valleys
    pocket_top=dict(R=5.571, ring_r=29.010, offset=(-0.043, 0.116), phase=21.32, depth=1.133),
    pocket_bot=dict(R=5.649, ring_r=29.042, offset=(-0.115, 0.047), phase=21.72, depth=1.113),
    # lightening holes
    holes=8, hole_r=2.502, hole_ring_r=21.040, hole_offset=(0.288, -0.031), hole_phase=-147.5,
    hole_adjust=[(-0.006, 0.076), (-0.160, -0.086), (-0.031, -0.022), (-0.039, 0.025), (-0.097, -0.004), (-0.088, 0.094), (-0.193, 0.008), (0.153, -0.013)],  # measured deviation of each hole from the even ring
    hole_chamfer_w=0.50, hole_chamfer_h=0.21,
    # splined bore
    splines=15, spline_phase=1.99, spline_offset=(-0.015, -0.011),
    spline_minor_r=11.025, spline_major_r=12.527, spline_flank=30.95, spline_halfw=0.781,  # half groove width at r=12.39
    spline_halfw_r=12.39, spline_crest_fillet=0.45, spline_root_fillet=0.10,
    bore_cham_r=13.11, bore_cham_top=22.3, bore_cham_bot=19.3,
    # tessellation
    seg=256, arc_step=rad(3.5),
)

# ---------------------------------------------------------------- 2D helpers
def arc(c, r, a0, a1, step=None):
    k = max(2, int(math.ceil(abs(a1-a0)/(step or P['arc_step']))))
    return [(c[0]+r*cos(a0+(a1-a0)*i/k), c[1]+r*sin(a0+(a1-a0)*i/k)) for i in range(k+1)]

def dedupe(pts, e=1e-5):
    o = []
    for p in pts:
        if not o or hypot(p[0]-o[-1][0], p[1]-o[-1][1]) > e: o.append(p)
    if hypot(o[0][0]-o[-1][0], o[0][1]-o[-1][1]) < e: o.pop()
    return o

def fillet(p0, p1, p2, r, step=rad(9)):
    """points of a round of radius r replacing corner p1"""
    a = np.subtract(p0, p1); b = np.subtract(p2, p1); la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb
    th = math.acos(max(-1, min(1, a@b))); t = min(r/tan(th/2), .95*la, .95*lb); r = t*tan(th/2)
    s, e = np.add(p1, a*t), np.add(p1, b*t); m = a+b; c = np.add(p1, m/np.linalg.norm(m)*r/sin(th/2))
    a0 = math.atan2(*(s-c)[::-1]); a1 = math.atan2(*(e-c)[::-1]); d = (a1-a0+pi) % (2*pi)-pi
    return arc(c, r, a0, a0+d, step)

def rotdup(pts, n, phase, off):
    o = []
    for i in range(n):
        a = rad(phase)+2*pi*i/n
        o += [(off[0]+x*cos(a)-y*sin(a), off[1]+x*sin(a)+y*cos(a)) for x, y in pts]
    return dedupe(o)

def tooth_outline():
    """one valley: seat arc -> tangent straight flank -> tangent topping arc -> tip circle"""
    R, a, xc, Rt = P['seat_r'], P['seat_angle'], P['seat_center_r'], P['topping_r']
    u = np.array([-cos(a), sin(a)]); t = np.array([sin(a), cos(a)])
    e = np.array([xc, 0])+R*u; f = e+P['flank_len']*t; c = f+Rt*u
    half = arc((xc, 0), R, pi, pi-a)                       # y >= 0 side of the valley, from bottom outwards
    # intersection of the topping arc with the tip circle
    a0 = math.atan2(*(f-c)[::-1]); lo, hi = 0., 1.2
    for _ in range(60):
        m = (lo+hi)/2; p = c+Rt*np.array([cos(a0+m), sin(a0+m)])
        lo, hi = (m, hi) if hypot(*p) < P['tip_r'] else (lo, m)
    top = arc(c, Rt, a0, a0+lo); half += top
    tip = top[-1]; g = pi/P['teeth']; b0 = math.atan2(tip[1], tip[0])
    tiparc = arc((0, 0), P['tip_r'], b0, g, rad(.6))
    half = half[:-1]+fillet(top[-2], tip, tiparc[1], P['tip_corner_r'], rad(15))+tiparc[1:]
    full = [(x, -y) for x, y in half[::-1]]+half[1:]
    return rotdup(full, P['teeth'], P['tooth_phase']+180/P['teeth'], P['tooth_offset'])

def spline_outline():
    """one groove: crest - fillet - straight flank - root arc - mirrored"""
    al = rad(P['spline_flank']); hw = lambda x: P['spline_halfw']-(x-P['spline_halfw_r'])*tan(al)
    def hit(r):
        x = r
        for _ in range(40): x = math.sqrt(r*r-hw(x)**2)
        return (x, hw(x))
    ro, ri = hit(P['spline_major_r']), hit(P['spline_minor_r']); g = pi/P['splines']
    root = arc((0, 0), P['spline_major_r'], 0, math.atan2(ro[1], ro[0]), rad(1))
    crest = arc((0, 0), P['spline_minor_r'], math.atan2(ri[1], ri[0]), g, rad(1))
    half = root[:-1]+fillet(root[-2], ro, ri, P['spline_root_fillet'], rad(20))
    fl = fillet(ro, ri, crest[-1], P['spline_crest_fillet'], rad(10)); a1 = math.atan2(fl[-1][1], fl[-1][0])
    half += fl+[p for p in crest if math.atan2(p[1], p[0]) > a1+.005]
    full = [(x, -y) for x, y in half[::-1]]+half[1:]
    return rotdup(full, P['splines'], P['spline_phase'], P['spline_offset'])

# ---------------------------------------------------------------- solids
def prism(bm, pts, z0, z1):
    b = [bm.verts.new((*p, z0)) for p in pts]; t = [bm.verts.new((*p, z1)) for p in pts]; n = len(pts)
    bm.faces.new(b[::-1]); bm.faces.new(t)
    for i in range(n): bm.faces.new((b[i], b[(i+1) % n], t[(i+1) % n], t[i]))

def lathe(bm, prof, seg, c=(0, 0), a0=0.):
    """solid of revolution; prof = [(r,z)...] from axis to axis, going bottom -> outside -> top"""
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((c[0], c[1], z))] if r < 1e-9 else
                     [bm.verts.new((c[0]+r*cos(a0+2*pi*i/seg), c[1]+r*sin(a0+2*pi*i/seg), z)) for i in range(seg)])
    for A, B in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i+1) % seg
            bm.faces.new([A[0], B[j], B[i]] if len(A) == 1 else [A[i], A[j], B[0]] if len(B) == 1 else [A[i], A[j], B[j], B[i]])

def hole_centers():
    o = []
    for i, (dx, dy) in zip(range(P['holes']), P['hole_adjust']+[(0, 0)]*P['holes']):
        a = rad(P['hole_phase'])+2*pi*i/P['holes']
        o.append((P['hole_offset'][0]+P['hole_ring_r']*cos(a)+dx, P['hole_offset'][1]+P['hole_ring_r']*sin(a)+dy))
    return o

def make(name, fill, mat, col):
    bm = bmesh.new(); fill(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

def body_profile():
    T, H, Rb, f, e = P['plate_t'], P['total_h'], P['boss_r'], P['boss_fillet'], P['boss_edge']
    rmax = P['tip_r']+1.2; bt, bb = P['bevel_top'], P['bevel_bot']
    a = math.asin((rmax-bb['r0'])/bb['R']); lo = arc((bb['r0'], bb['R']), bb['R'], -pi/2, -pi/2+a, rad(1.6))
    a = math.asin((rmax-bt['r0'])/bt['R']); up = arc((bt['r0'], T-bt['R']), bt['R'], pi/2-a, pi/2, rad(1.6))
    return ([(0, 0)]+lo+up+arc((Rb+f, T+f), f, -pi/2, -pi, rad(6))
            + arc((Rb-e, H-e), e, 0, pi/2, rad(18))+[(0, H)])

def build(col, cut, face, wall):
    T, H = P['plate_t'], P['total_h']
    body = make('Sprocket', lambda b: lathe(b, body_profile(), P['seg']), face, col)
    ops = [('Tooth_form', 'INTERSECT', lambda b: prism(b, tooth_outline(), -2, H+2), wall)]
    ops.append(('Spline_bore', 'DIFFERENCE', lambda b: prism(b, spline_outline(), -2, H+2), wall))
    rc = P['bore_cham_r']; r1 = 9.
    def cones(b):
        kt, kb = tan(rad(P['bore_cham_top'])), tan(rad(P['bore_cham_bot']))
        lathe(b, [(0, H-(rc-r1)*kt), (r1, H-(rc-r1)*kt), (rc+1, H+kt), (0, H+kt)], P['seg'], a0=.004)
        lathe(b, [(0, -kb), (rc+1, -kb), (r1, (rc-r1)*kb), (0, (rc-r1)*kb)], P['seg'], a0=.004)
    ops.append(('Bore_chamfers', 'DIFFERENCE', cones, face))
    def holes(b):
        r, w, h = P['hole_r'], P['hole_chamfer_w'], P['hole_chamfer_h']; c = .08; k = c*w/h  # c: clearance above the face
        for ctr in hole_centers():
            lathe(b, [(0, -c), (r+w+k, -c), (r, h), (r, T-h), (r+w+k, T+c), (0, T+c)], 72, ctr)
    ops.append(('Lightening_holes', 'DIFFERENCE', holes, wall))
    def pockets(q, top):
        def f(b):
            R = q['R']; cap = [(R*sin(t), -R*cos(t)) for t in np.linspace(0, rad(56), 24)]; cap[0] = (0, -R)
            zc = T-q['depth']+R; pr = cap+[(0, cap[-1][1])]
            for i in range(P['teeth']):
                a = rad(q['phase'])+2*pi*i/P['teeth']
                c = (q['offset'][0]+q['ring_r']*cos(a), q['offset'][1]+q['ring_r']*sin(a))
                lathe(b, [(r, zc+z) if top else (r, T-(zc+z)) for r, z in pr], 120, c, a)
        return f
    ops.append(('Valley_pockets_front', 'DIFFERENCE', pockets(P['pocket_top'], True), face))
    ops.append(('Valley_pockets_rear', 'DIFFERENCE', pockets(P['pocket_bot'], False), face))
    for name, op, fill, mat in ops:
        c = make(name, fill, mat, cut); c.display_type = 'WIRE'; c.hide_render = True
        m = body.modifiers.new(name, 'BOOLEAN'); m.operation = op; m.object = c; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'
    w = body.modifiers.new('Weld', 'WELD'); w.merge_threshold = .0005
    return body

# ---------------------------------------------------------------- procedural steel textures (tileable)
TILE = 12.0   # mm covered by one texture tile
def noise(n, seed, lo, hi):
    """periodic band-limited noise; lo/hi = wavelength band in mm"""
    rng = np.random.default_rng(seed); F = np.fft.fft2(rng.standard_normal((n, n)))
    k = np.fft.fftfreq(n)*n/TILE; f = np.hypot(k[:, None], k[None]); w = np.exp(-(f*lo)**2)*(1-np.exp(-(f*hi)**2))
    x = np.fft.ifft2(F*w).real; return x/x.std()

def image(name, rgb, cs):
    n = rgb.shape[0]; im = bpy.data.images.new(name, n, n, alpha=False); im.colorspace_settings.name = cs
    im.pixels.foreach_set(np.dstack([np.clip(rgb, 0, 1), np.ones((n, n))]).astype(np.float32).ravel()); im.pack(); return im

def steel(name, color, rough, height, seed, grain, n=1024):
    g = noise(n, seed, *grain); fine = noise(n, seed+1, .03, .12); big = noise(n, seed+2, 1.0, 5.0)
    pits = np.clip(-noise(n, seed+3, .10, .5)-2.3, 0, 1.5)
    h = height*(g+.35*fine-2.5*pits); px = TILE/n                       # mm
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*px); dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*px)
    N = np.dstack([-dx, -dy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    v = 1+.012*big+.025*g-.18*pits; col = np.dstack([c*v for c in color])
    srgb = np.where(col < .0031308, col*12.92, 1.055*np.clip(col, 0, 1)**(1/2.4)-.055)
    ro = rough+.012*big+.025*fine+.12*pits; orm = np.dstack([np.ones_like(h), ro, np.ones_like(h)])
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    def tex(nm, a, cs):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(f'{name}_{nm}', a, cs); return t.outputs[0]
    L(tex('color', srgb, 'sRGB'), b.inputs['Base Color'])
    s = nt.nodes.new('ShaderNodeSeparateColor'); L(tex('orm', orm, 'Non-Color'), s.inputs[0])
    L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); L(tex('normal', N*.5+.5, 'Non-Color'), nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    return m

# ---------------------------------------------------------------- UVs in real millimetres
def uvs(me):
    nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons)
    co = np.empty(nv*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vi = np.empty(nl, int); me.loops.foreach_get('vertex_index', vi)
    N = np.empty(nf*3); me.polygons.foreach_get('normal', N); N = N.reshape(-1, 3)
    ls = np.empty(nf, int); lt = np.empty(nf, int); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt)
    fl = np.repeat(np.arange(nf), lt); order = np.argsort(ls, kind='stable'); assert (order == np.arange(nf)).all()
    X = co[vi]; uv = X[:, :2].copy()
    lines = []                                                             # wall outlines -> arc length
    def add(pts):
        p = np.array(pts); p = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; lines.append((p, s))
    add(tooth_outline()); add(spline_outline())
    circ = lambda c, r, k: [(c[0]+r*cos(t), c[1]+r*sin(t)) for t in np.linspace(0, 2*pi, k, endpoint=False)]
    add(circ((0, 0), P['boss_r'], 128))
    for c in hole_centers(): add(circ(c, P['hole_r'], 48))
    steep = np.abs(N[:, 2]) < .5; ctr = np.add.reduceat(X, ls, axis=0)/lt[:, None]
    def project(q):
        best = np.full(len(q), 1e9); S = np.zeros(len(q)); I = np.zeros(len(q), int)
        for li, (p, s) in enumerate(lines):
            a, d = p[:-1], np.diff(p, axis=0); L2 = (d**2).sum(1)
            for c0 in range(0, len(q), 4000):
                Q = q[c0:c0+4000]; t = np.clip(((Q[:, None]-a)*d).sum(2)/L2, 0, 1); D = np.hypot(*np.moveaxis(Q[:, None]-a-t[..., None]*d, 2, 0))
                j = D.argmin(1); r = np.arange(len(Q)); b = D[r, j]; k = b < best[c0:c0+4000]; ix = np.nonzero(k)[0]+c0
                best[ix] = b[k]; S[ix] = (s[j]+t[r, j]*np.sqrt(L2[j]))[k]; I[ix] = li
        return S, I
    ml = steep[fl]; idx = np.nonzero(ml)[0]; S, I = project(X[idx, :2]); fs = np.nonzero(steep)[0]; Sc, Ic = project(ctr[fs, :2])
    m = np.zeros(nf); mi = np.zeros(nf, int); m[fs] = Sc; mi[fs] = Ic
    tot = np.array([s[-1] for _, s in lines]); L = tot[mi[fl[idx]]]; d = S-m[fl[idx]]; S = S-L*np.round(d/L)
    uv[idx, 0] = S; uv[idx, 1] = X[idx, 2]
    lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', (uv/TILE).astype(np.float32).ravel())

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.unit_settings.scale_length = .001; sc.unit_settings.length_unit = 'MILLIMETERS'
    col = bpy.data.collections.new('Parametric_mm'); cut = bpy.data.collections.new('Cutters_mm'); sc.collection.children.link(col); sc.collection.children.link(cut)
    face = steel('Steel_satin', (.47, .465, .45), .40, .0016, 1, (.10, .45))
    wall = steel('Steel_machined', (.42, .415, .40), .46, .0035, 11, (.16, .6))
    body = build(col, cut, face, wall)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    print('non-manifold', sum(not e.is_manifold for e in bm.edges), 'loose', sum(not v.link_faces for v in bm.verts),
          'zero-area', sum(f.calc_area() < 1e-9 for f in bm.faces), 'volume mm3', round(bm.calc_volume(), 1), 'faces', len(bm.faces))
    bm.to_mesh(me); bm.free(); uvs(me)
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=rad(14))
    M = np.array(P['axis_pos']); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co)
    me.vertices.foreach_set('co', ((co.reshape(-1, 3)+M)*.001).ravel()); me.update()
    o = bpy.data.objects.new('Sprocket_13T_520', me); me.name = 'Sprocket_13T_520'; sc.collection.objects.link(o)
    w = o.modifiers.new('WN', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 100
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', use_selection=True, export_yup=True,
                              export_apply=True, export_tangents=False)
    bpy.data.objects.remove(o); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'result.blend'), compress=True)
main()
