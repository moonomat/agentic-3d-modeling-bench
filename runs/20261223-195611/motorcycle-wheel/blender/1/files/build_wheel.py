"""Parametric spoked motorcycle rear wheel -> result.glb
Run:  blender -b -P build_wheel.py [-- out.glb]
Every dimension is in PARAMS (mm / degrees). Nothing is read from the scan.
Local wheel frame: Z = axle (towards the sprocket), X/Y = wheel plane."""
import bpy, sys, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

# =============================================================== PARAMETERS
P = dict(
  # --- placement (Blender Z-up, metres). Hub and tyre axes differ slightly: rim run-out
  hub_axis=(-0.0168, -0.99945, 0.0286),  hub_centre=(0.00431, -0.00008, -0.00027),
  rim_axis=(-0.01502, -0.99938, 0.0319), rim_centre=(0.00468, -0.000089, -0.00058),
  # --- tyre
  tyre_z=-29.45, tyre_r=255.5,           # centre of the carcass section
  pitches=46, pitch_phase=0.392,         # tread repeats, phase of the shoulder notch
  # section: meridian angle (0 = crown) : distance from section centre
  tyre_section=[(0,58.2),(1.2,58.35),(2.5,58.9),(5,59.25),(7.5,59.42),(10,59.6),(12.5,59.87),(15,60.15),(17.5,60.45),
    (20,60.75),(22.5,61.1),(25,61.45),(27.5,61.95),(30,62.4),(32.5,62.75),(35,62.8),(37.5,62.62),(40,62.35),(42.5,62.0),
    (45,61.85),(47.5,61.7),(50,61.5),(52.5,61.45),(55.8,61.3),(57.5,59.5),(60,56.8),(62.5,54.6),(65,52.9),(67.5,51.35),(70,50.0),
    (72.5,48.7),(75,47.4),(80,45.1),(85,42.75),(90,40.65),(97.5,38.28),(104,36.03),(110.3,33.25)],
  bead=[(30.2,240.8),(29.0,236.0)],      # hidden bead tucked behind rim flange (half width, radius)
  groove_floor=[(34,57.3),(40,56.85),(45,56.6),(50,56.15),(52.5,55.95),(55,55.5),(57.5,54.9),(60,54.25),(62.5,53.35),(65,52.4),(67.5,51.2),(69,50.53)],
  # zig-zag shoulder groove: angle at the notch centre / half a pitch away
  zig_in_top=(43.6,35.2), zig_in_floor=(46.7,37.5), zig_out_floor=(49.6,41.0), zig_out_top=(51.8,43.4),
  notch_top=[(49.0,.165),(56,.175),(69,.150)], notch_floor=[(47.6,.115),(57,.125),(69,.135)],  # (angle, half width in pitches)
  # stepped centre groove
  step_high=24.2, step_low=15.0, step_v=(.28,.405), step_top_hw=2.0, step_floor_hw=.75, step_depth=2.0,
  # --- rim (half width from rim_z, radius)
  rim_z=-30.1,
  rim_outer=[(0,218.45),(1.5,218.55),(3.75,219.0),(6.25,219.85),(8.8,221.35),(11.3,223.0),(13.75,224.6),(16.2,225.6),(18.75,226.23),
    (23.7,227.0),(28.7,227.9),(31.8,228.4),(33.6,229.2),(34.8,230.7),(35.4,232.6),(35.6,235),(35.4,237.6),(34.9,240),(34.0,241.6),(32.8,242.7),(31.6,243.3),(30.7,243.3)],
  rim_inner=[(31.0,242.0),(32.6,240),(33.3,235),(32.6,231.8),(31,230.6),(16,228.2),(13,226.9),(9,223.8),(6,222),(0,220.6)],
  rim_dimple=(2.4,3.3,1.2), rim_segments=900,   # punched nipple seats: level beyond r=215, flat radius, flank slope
  # --- spokes: 4 families x 9. angle/z at hub hole circle and at r=215
  spokes=dict(A=dict(hub=(52.3,-51.8),rim=(12.35,-33.7),face=-52.4,out=-61.2,head='out'),
              B=dict(hub=(350.75,-63.95),rim=(31.3,-33.4),face=-61.2,out=-52.4,head='in'),
              C=dict(hub=(62.85,2.25),rim=(22.45,-25.95),face=-0.6,out=-9.1,head='in'),
              D=dict(hub=(1.6,-10.05),rim=(41.6,-26.5),face=-9.1,out=-0.6,head='out')),
  spoke_groups=9, spoke_r=1.88, spoke_hole_circle=95.4, spoke_hole_r=3.6, head_depth=2.4,
  nipple=[(-10.6,1.7),(-10.3,2.05),(-8.3,2.55),(-6.2,3.12),(-4.5,3.2),(0,3.25),(6,3.45)],
  weight_on=('C',6),                      # balance weight clamped on this spoke
  weight=[(-20.2,1.6),(-20.2,3.4),(-19.3,4.8),(-15,5.6),(-10,6.5),(-5,7.2),(-2.6,7.1),(-1.0,6.2),(-.4,4.5),(-.4,1.6)],
  valve_angle=207.27, valve_z=-30.0, valve=[(220,0),(220,3.35),(200.4,3.35),(199.5,2.5),(199.5,0)], valve_nut=(220,214.6,5.3),   # stem (radius from axle, r); hex nut (from, to, apothem),
  # --- hub casting: closed section (z, r)
  hub_section=[(42.6,28),(42.6,66.3),(41.9,68.6),(40,69.5),(30,69.7),(16,70.1),(12,70.6),(8.6,72.2),(5.3,75.5),(3.0,79.6),(1.8,83.8),(1.4,86.7),
    (.3,91.5),(-1.6,100),(-2.9,105.2),(-4.0,106.7),(-5.6,107.35),(-7.6,107),(-8.7,106),(-9.1,104.5),(-9.3,92.6),(-9.9,87.4),(-11.2,85.6),(-13,84.7),(-14.8,84.7),(-16.2,85.9),(-17.6,87.8),
    (-19.2,90.6),(-20.2,92.5),(-20.9,92.9),(-21.6,92.5),(-23.2,89.7),(-24.4,88.8),(-26.1,88.5),(-27.9,89.0),(-29.1,90.7),(-30.2,92.6),(-30.9,93.0),(-31.6,92.6),(-33.1,89.9),(-34.3,88.9),
    (-36.1,88.6),(-37.9,89.1),(-39.1,90.6),(-40.2,92.6),(-41,93.1),(-41.8,92.7),(-43.3,90.6),(-44.6,89),(-46.5,88.6),(-49.4,88.8),(-51,89.8),(-52,92),
    (-52.4,95),(-52.5,104),(-53.3,106.1),(-54.5,107.1),(-55.9,107.4),(-57.4,106.7),(-58.7,104.7),(-62.3,90.4),(-63.2,89.1),(-65,88.6),(-72.3,87.9),(-73.2,87),(-73.2,85.1),(-72.4,84.7),(-70.6,85.8),(-68,85.6),(-67.1,84.1),(-62.6,83.4),
    (-62.2,80.3),(-61.5,80.15),(-30,80.1),(-27.6,79.6),(-26.1,78.7),(-10,77.8),(-2.4,77.2),(-.3,76.1),(2.9,72.1),(6,69.5),(9.8,67.7),(12,67.3),
    (32.5,66.5),(36.4,65.4),(38.3,62.8),(38.9,60),(38.9,56.6),(38.2,55.3),(35.5,54.9),(30,54.6),(28.6,53.6),(28.6,51.6),(30,50.6),(35.5,50.1),(38.2,49.6),(38.9,48.4),(38.9,42),(38.7,38.5),(37.3,36),(34.5,34.6),
    (10,33.5),(-62.6,31.6),(-64.7,30.8),(-69.3,30.5),(-70.6,29.9),(-71.1,28.6),(-71.1,24),(-68,23.6),(-68,14)],
  web_angle=56.9,                         # the 4 webs, pads, ribs and bolts share this phase
  pad_z=10.1, pad_outline=[(33,13.5),(36,15),(39,15.6),(40.5,17),(42,18.3),(43.5,19.3),(45,20.1),(46.5,20.7),(48,21.2),(49.5,21.7),(51,22),(52.5,22),(54,21.8),
    (55.5,21.1),(57,20),(58.5,19.1),(60,17.8),(61.5,16.6),(63,15.7),(64.5,15.4),(66,16.2),(67.2,18.0),(68.4,18.6)],   # (radius, half angle)
  pad_ring=[(0,11.3),(8.2,11.3),(9.2,13.1),(11.0,13.1),(12.6,10.1)],                       # counterbore about bolt axis (r, z)
  web_crest=[(29,-61),(31.6,-61),(32.6,-59.5),(33.6,-55),(34.5,-48),(35.4,-40),(37,-34.8),(39,-30.4),(42,-26.4),(45,-23.8),(48,-21.6),(51,-20.1),(54,-19.1),(57,-18.7),(60,-18.5),(63,-18.6),(66,-18.9),(69,-19.6),(72,-20.8),(75,-22.9),(78,-26.2),(80.6,-26.8)],
  web_half=(1.5,2.6),                     # half thickness crest / root
  rib_half_deg=1.55, rib_r=92.5, rib_z=(-52.2,-9.2),
  seal_z=-70.8, seal_r=(12.3,24.2), sleeve=[(-71.2,8.2),(-71.2,12.0),(-70.7,12.5),(58,12.5),(58,15.35),(77.9,15.35),(78.5,14.75),(78.5,8.8),(77.9,8.2)],
  edge_round=dict(Tyre=(.55,2), Sprocket=(.35,1), SprocketNuts=(.4,2), Valve=(.4,2)),   # part: (width, segments)
  # --- sprocket and its carrier
  teeth=38, tooth_phase=-2.494, tip_r=99.85,
  tooth=[(0,0),(.9,.2),(1.55,.9),(2.0,1.85),(2.33,3.25),(3.0,4.85),(3.6,5.95),(4.4,6.85),(5.2,7.4),(6.1,7.8)],   # (offset, drop from tip)
  root_r=91.75, spr_front=[(0,55.9),(91,55.9),(94.5,55.3),(97,54.6),(98.7,53.9),(100,53.2)], spr_back=[(0,46.5),(92.5,46.5),(97,47.0),(98.7,47.8),(100,48.7)],
  spr_holes=(30.0,83.7,119.6,173.2,209.4,263.6,299.5,353.7), spr_hole_circle=65.0, spr_hole_r=15.72,
  carrier=[(42.6,28),(42.6,52),(56.7,53.2),(56.95,52.9),(57.0,44.6),(56.1,43.9),(56.1,43.1),(57.6,42.4),(57.8,41.6),(57.0,41.2),(57.0,38.1),(59.8,38.1),(60.15,37.6),(60.3,35.4),(64.6,34.9),(65.05,34.2),(65.05,28.2),(64.3,27),(62.8,25.7),(62.8,14.5),(50,14.5)],
  circlip=dict(r=(37.8,40.9),z=(56.8,58.2),gap=(-11.5,8.5),lug_deg=9,lug=(37.8,40.4,59.9)),
  bolt_circle=53.7, bolts=((56.8,-10.9,10),(146.2,-15.4,192),(236.7,-24.4,188),(326.7,-16.5,17)),   # position, flat direction, lock-tab direction
  nut_apothem=8.2, nut_z=(56.6,62.8), stud_r=5.0, stud_z=64.6, tab=(7.0,10.5,8.4,60.4),
)
# materials: sRGB base, sRGB second tone, metallic, roughness, noise amounts (tone, rough, bump), uv tile mm
MATS = dict(
  Rubber       =((61,58,53),(76,69,60),0.0,.50,(.5,.12,.16),90),
  RubberDusty  =((68,62,54),(86,74,60),0.0,.72,(.6,.08,.5),90),
  RimSteel     =((155,155,146),(122,113,95),.92,.33,(.38,.12,.05),110),
  SpokeSteel   =((116,109,97),(90,75,60),.85,.48,(.7,.14,.25),40),
  HubAluminium =((150,141,126),(116,105,89),.9,.46,(.6,.12,.22),80),
  HubInterior  =((84,76,63),(60,53,43),.6,.55,(.7,.12,.35),80),
  DrumIron     =((92,83,66),(72,58,43),.9,.42,(.6,.12,.12),80),
  SprocketSteel=((86,81,72),(78,65,50),.7,.46,(.7,.14,.2),70),
  RetainerBlack=((50,47,41),(64,57,47),.35,.38,(.6,.14,.22),60),
  BoltSteel    =((90,81,68),(74,59,45),.8,.45,(.7,.12,.25),40),
  BearingSeal  =((58,57,55),(74,70,64),0.0,.55,(.5,.1,.2),50),
  BearingSteel =((132,116,94),(98,82,62),.9,.40,(.6,.12,.15),50),
  WeightLead   =((104,102,96),(80,72,62),.8,.60,(.6,.1,.3),40),
  ValveBrass   =((112,100,80),(82,68,52),.85,.48,(.6,.1,.25),40),
)
RUST = dict(RimSteel=2.3, SpokeSteel=1.5, HubAluminium=2.9)   # rust / dirt flecks: noise threshold in sigmas
RUST_COLOUR = (112,78,52)
# =============================================================== HELPERS
MM = 1e-3
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def frame(axis, c):
    D = np.array(axis, float); D /= np.linalg.norm(D)
    X = np.array([1., 0, 0]); X -= D*(X@D); X /= np.linalg.norm(X); Y = np.cross(D, X)
    c = np.array(c, float); c = c-D*(c@D)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, D, c
    return M
HUB, RIM = frame(P['hub_axis'], P['hub_centre']), frame(P['rim_axis'], P['rim_centre'])

def srgb(c): c = np.asarray(c, float)/255; return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)

def noise(n, beta, seed, lo=1, hi=1e9):
    """tileable 1/f^beta noise, normalised to mean 0 / std 1"""
    g = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n
    A = np.where((f >= lo) & (f <= hi), 1/np.maximum(f, 1)**beta, 0)
    a = np.fft.irfft2(np.fft.rfft2(g.standard_normal((n, n)))*A, (n, n)); return (a-a.mean())/a.std()

def image(name, rgb, colour):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    im.pixels.foreach_set(np.dstack([np.clip(rgb, 0, 1), np.ones((h, w))]).astype('f').ravel()); im.pack(); return im

def material(i, name):
    c1, c2, metal, rough, (at, ar, ab), tile = MATS[name]; n = 512
    big, mid, fine = noise(n, 1.6, 10*i+1, 1, 60), noise(n, 1.1, 10*i+2, 4, 200), noise(n, .6, 10*i+3, 20)
    t = np.clip(.38+.30*at*big+.22*at*mid, 0, 1)[..., None]
    a, b = np.array(c1)/255, np.array(c2)/255
    col = (a*(1-t)+b*t)*(1+.05*fine*at)[..., None]
    fl = np.clip((noise(n, .9, 10*i+4, 8, 90)-RUST.get(name, 99))*2.5, 0, .75); col = col*(1-fl[..., None])+np.array(RUST_COLOUR)/255*fl[..., None]
    metal = metal*(1-fl*.8); rough = rough+fl*.35
    orm = np.dstack([np.ones((n, n)), np.clip(rough+ar*(.6*big+.5*mid)*.6, .08, 1), np.clip(metal*(1-.25*np.clip(t[..., 0]-.5, 0, 1)*2), 0, 1)])
    H = ab*(.5*mid+.35*fine); gx = (np.roll(H, -1, 1)-np.roll(H, 1, 1))*.35; gy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))*.35
    nn = np.dstack([-gx, -gy, np.ones_like(gx)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    def tex(img): x = nt.nodes.new('ShaderNodeTexImage'); x.image = img; return x
    nt.links.new(tex(image(name+'_col', col, True)).outputs[0], bs.inputs['Base Color'])
    s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(image(name+'_orm', orm, False)).outputs[0], s.inputs[0])
    nt.links.new(s.outputs[1], bs.inputs['Roughness']); nt.links.new(s.outputs[2], bs.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(image(name+'_nrm', nn*.5+.5, False)).outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    m.diffuse_color = (*srgb(c1), 1); return m
MAT = {k: material(i, k) for i, k in enumerate(MATS)}

def obj(name, V, F, mats, M=HUB, uv=None, mi=None, sharp=35, link=True):
    """V in mm (local wheel frame)"""
    me = bpy.data.meshes.new(name); me.from_pydata((np.asarray(V, float)*MM).tolist(), [], [list(map(int, f)) for f in F]); me.validate()
    o = bpy.data.objects.new(name, me)
    for m in ([mats] if isinstance(mats, str) else mats): me.materials.append(MAT[m])
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, 'i'))
    o.matrix_world = Matrix(M.tolist()); scene.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, 'f').ravel())
    else: auto_uv(o)
    finish(o, sharp); return o

def finish(o, sharp=35):
    me = o.data; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(sharp)); me.update()

def weighted_normals(o):
    """keep large flat faces flat next to small chamfers"""
    m = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 90
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)

def bevel(o, width, seg=2, angle=33):
    """round the hard edges (moulded rubber, broken steel edges)"""
    m = o.modifiers.new('bv', 'BEVEL'); m.width = width*MM; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.use_clamp_overlap = True; m.miter_outer = 'MITER_SHARP'
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); finish(o, 45)

def auto_uv(o):
    """cylindrical mapping on walls, planar on faces square to the axle (metric)"""
    me = o.data; u = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for f in me.polygons:
        tile = MATS[me.materials[f.material_index].name][5]*MM; n, c = f.normal, f.center; R = math.hypot(c.x, c.y)
        cyl = abs(n.z) < .7 and R > .02
        a0 = math.atan2(c.y, c.x); k = max(1, round(2*math.pi*R/tile)) if cyl else 1
        for li in f.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co
            if cyl: d = (math.atan2(p.y, p.x)-a0+math.pi) % (2*math.pi)-math.pi; u.data[li].uv = ((a0+d)/(2*math.pi)*k, p.z/tile)
            elif abs(n.z) >= .7: u.data[li].uv = (p.x/tile, p.y/tile)
            else: u.data[li].uv = ((p.x-p.y)/tile, p.z/tile)

def lathe_geo(prof, seg, arc=None, closed=True):
    """revolve (z,r) section about Z. Points on the axis collapse to a single vertex."""
    prof = [tuple(p) for p in prof]; n = len(prof); full = arc is None
    a = np.linspace(0, 2*math.pi, seg, endpoint=False) if full else np.radians(np.linspace(arc[0], arc[1], seg+1))
    V, idx = [], []
    for z, r in prof:
        if r < 1e-6: idx.append([len(V)]*len(a)); V.append((0, 0, z))
        else: idx.append(list(range(len(V), len(V)+len(a)))); V += [(r*math.cos(t), r*math.sin(t), z) for t in a]
    F = []
    for i in range(n if closed else n-1):
        A, B = idx[i], idx[(i+1) % n]
        if A[0] == A[-1] and B[0] == B[-1]: continue
        for j in range(seg):
            k = (j+1) % len(a); q = [A[j], A[k], B[k], B[j]]; q = [x for m, x in enumerate(q) if x != q[m-1]]
            if len(q) > 2: F.append(q)
    if not full: F += [[i[0] for i in idx], [i[-1] for i in idx][::-1]]
    area = sum(prof[i][0]*prof[(i+1) % n][1]-prof[(i+1) % n][0]*prof[i][1] for i in range(n))
    if area > 0: F = [f[::-1] for f in F]        # outward normals
    return np.array(V), F

def join(parts):
    V, F, o = [], [], 0
    for v, f in parts: V.append(np.asarray(v, float)); F += [[i+o for i in q] for q in f]; o += len(v)
    return np.concatenate(V), F

def place(V, origin, axis, up=(0, 0, 1)):
    """map geometry built along local Z to origin/axis"""
    a = np.array(axis, float); a /= np.linalg.norm(a); u = np.array(up, float)
    if abs(a@u) > .95: u = np.array([1., 0, 0])
    x = np.cross(u, a); x /= np.linalg.norm(x); y = np.cross(a, x); return np.asarray(V)@np.stack([x, y, a])+np.array(origin)

def prism(poly, z0, z1):
    """extrude a counter-clockwise XY polygon"""
    n = len(poly); V = [(x, y, z0) for x, y in poly]+[(x, y, z1) for x, y in poly]
    return np.array(V, float), [list(range(n))[::-1], list(range(n, 2*n))]+[[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)]

def rotz(V, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return np.asarray(V)@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])

def volume(o):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(signed=True); bm.free(); return v

def boolean(o, geo, op, solver='MANIFOLD'):
    V, F = geo; t = obj('tool', V, F, 'HubAluminium'); assert volume(t) > 0, 'tool inside-out'; m = o.modifiers.new('b', 'BOOLEAN'); m.object, m.operation, m.solver = t, op, solver
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old = o.data; o.data = me
    n = len(me.polygons); assert n > 10, ('boolean failed', op)
    bpy.data.meshes.remove(old); bpy.data.objects.remove(t); return o

def polar(r, deg, z=None):
    p = (r*math.cos(math.radians(deg)), r*math.sin(math.radians(deg))); return p if z is None else (*p, z)

def pchip(x, y):
    x, y = np.array(x, float), np.array(y, float); h = np.diff(x); d = np.diff(y)/h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x)-1):
        if d[i-1]*d[i] > 0: w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(q):
        q = np.clip(q, x[0], x[-1]); i = np.clip(np.searchsorted(x, q)-1, 0, len(h)-1); t = (q-x[i])/h[i]
        return (1+2*t)*(1-t)**2*y[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*y[i+1]+t*t*(t-1)*h[i]*m[i+1]
    return f

# =============================================================== TYRE
def build_tyre():
    N = P['pitches']; sec = P['tyre_section']; base = pchip(*zip(*sec)); floor = pchip(*zip(*P['groove_floor'])); PE = 69.0
    kx = 2*math.pi*(P['tyre_r']+58)/N; ky = 60*math.pi/180            # pitch / degree in mm, for the 2D layout
    lin = lambda ab, v: ab[0]+(ab[1]-ab[0])*abs(v)/.5
    # ---- one pitch, w in [-.25,.75]; front (+) features centred at w=0, back (-) at w=.5
    pts, kind, edges = [], [], []
    def add(w, ph, k): pts.append((w*kx, ph*ky)); kind.append(k); return len(pts)-1
    def line(q, k, sgn): 
        ids = [add(w, sgn*ph, k) for w, ph in q]; edges.extend(zip(ids[:-1], ids[1:])); return ids
    polys = []
    for sgn, c in ((1, 0.), (-1, .5)):
        wrap = lambda w: (w-c+.5) % 1-.5
        # break points of the pitch, always containing the pitch borders
        def span(vs, lo=-.25, hi=.75):
            s = {round(lo, 6), round(hi, 6)}
            for v in vs:
                for k in (-1, 0, 1):
                    for e in (v, -v):
                        w = c+e+k
                        if lo < w < hi: s.add(round(w, 6))
            return sorted(s)
        g = (0, .125, .25, .375, .5)
        t1 = [(w, lin(P['zig_in_top'], wrap(w))) for w in span(g)]; f1 = [(w, lin(P['zig_in_floor'], wrap(w))) for w in span(g)]
        line(t1, 'T', sgn); line(f1, 'F', sgn)
        for key, nk, k in (('zig_out_top', 'notch_top', 'T'), ('zig_out_floor', 'notch_floor', 'F')):
            nt = P[nk]; v0 = nt[0][1]; ws = [w for w in span((v0, .25, .375, .5)) if abs(wrap(w)) >= v0-1e-6]
            side = [(v, a) for a, v in nt[1:]]
            left = [(w, lin(P[key], wrap(w))) for w in ws if w < c]; right = [(w, lin(P[key], wrap(w))) for w in ws if w > c]
            line(left+[(c-v, a) for v, a in side], k, sgn); line([(c+v, a) for v, a in side[::-1]]+right, k, sgn)
        # stepped groove = offset poly-line in mm space
        va, vb = P['step_v']; hi, lo = P['step_high'], P['step_low']
        pl = np.array([((c+v+k)*kx, a*ky) for k in (-2, -1, 0, 1, 2) for v, a in ((-vb, lo), (-va, hi), (va, hi), (vb, lo))])
        d = np.diff(pl, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nrm = np.c_[-d[:, 1], d[:, 0]]
        for off, k in ((P['step_top_hw'], 'T'), (P['step_floor_hw'], 'S'), (-P['step_floor_hw'], 'S'), (-P['step_top_hw'], 'T')):
            o = []
            for i in range(1, len(pl)-1): b = nrm[i-1]+nrm[i]; o.append(pl[i]+b*off*2/(b@b))
            o = np.array(o); x0, x1 = -.25*kx, .75*kx; ins = (o[:, 0] > x0+.05) & (o[:, 0] < x1-.05)
            q = [(x0, np.interp(x0, o[:, 0], o[:, 1]))]+[tuple(p) for p in o[ins]]+[(x1, np.interp(x1, o[:, 0], o[:, 1]))]
            line([(x/kx, y/ky) for x, y in q], k, sgn)
        line([(w, PE) for w in span((0, .0675, .135, .15, .25, .375, .5))], 'E', sgn)
    def region(w, ph):
        s = 1 if ph >= 0 else -1; v = abs((w-(0 if s > 0 else .5)+.5) % 1-.5); a = abs(ph)
        nt = np.interp(a, *zip(*P['notch_top'])) if a > 47 else 0; nf = np.interp(a, *zip(*P['notch_floor'])) if a > 47 else 0
        if lin(P['zig_in_floor'], v) < a and (a < lin(P['zig_out_floor'], v) or v < nf): return 'F'
        if lin(P['zig_in_top'], v) < a and (a < lin(P['zig_out_top'], v) or v < nt): return 'W'
        va, vb = P['step_v']; m = np.interp(v, (va, vb), (P['step_high'], P['step_low'])); cs = 1 if v < va or v > vb else .48
        return 'W' if abs(a-m)*ky*cs < P['step_top_hw'] else 'T'
    seg = np.array([[pts[a], pts[b]] for a, b in edges]); A, D = seg[:, 0], seg[:, 1]-seg[:, 0]; L2 = (D**2).sum(1)
    def clear(x, y): t = np.clip(((x-A[:, 0])*D[:, 0]+(y-A[:, 1])*D[:, 1])/L2, 0, 1); return np.hypot(A[:, 0]+t*D[:, 0]-x, A[:, 1]+t*D[:, 1]-y).min()
    phs = [0, 1.2, 2.5, 5, 9, 13, 17, 21, 26, 29.5, 33, 36.5, 40, 44, 48, 52, 55.8, 57.5, 60, 63, 66]
    for ph in sorted({-p for p in phs} | set(phs)):
        for i in range(11):
            w = -.25+i/10; k = region(w, ph)
            gap = min(clear((w+e)*kx, ph*ky) for e in ((0,) if 0 < i < 10 else (0, 1 if i == 0 else -1)))
            if k != 'W' and gap > (.55 if abs(ph) in (55.8, 57.5) else 1.1): add(w, ph, k)
    vo, _, fo, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-5)
    rho = lambda a, k: float({'T': base, 'E': base, 'F': floor}[k](a)) if k != 'S' else float(base(a))-P['step_depth']
    lay = []
    for p, o in zip(vo, ov):
        w, ph = p.x/kx, p.y/ky
        k = kind[min(o)] if o else region(w, ph).replace('W', 'T'); lay.append((w, ph, k))
    # ---- assemble pitches: right border of pitch i = left border of pitch i+1
    V, UV, F, MI, look = [], [], [], [], {}
    K = round(2*math.pi*310/MATS['Rubber'][5]); tv = MATS['Rubber'][5]
    def vert(w, ph, rh, key):
        if key not in look:
            t = 2*math.pi*(w+P['pitch_phase'])/N; r = P['tyre_r']+rh*math.cos(math.radians(ph)); look[key] = len(V)
            V.append((r*math.cos(t), r*math.sin(t), P['tyre_z']+rh*math.sin(math.radians(ph))))
        return look[key]
    def emit(q, mi): F.append([vert(*c) for c in q]); MI.append(mi); UV.extend([(c[0]/N*K, c[4]/tv) for c in q])
    class C(tuple): pass
    def corner(w, ph, rh, i, s): return (w+i, ph, rh, (round((w+i) % N, 5) % N, round(ph, 4)), s)
    def emit2(q, mi): F.append([vert(*c[:4]) for c in q]); MI.append(mi); UV.extend([(c[0]/N*K, c[4]/tv) for c in q])
    tri = [f if (vo[f[1]]-vo[f[0]]).cross(vo[f[2]]-vo[f[0]]) > 0 else f[::-1] for f in fo]
    # sidewall rows, bead and hidden inner band that closes the solid
    rows = [(a, float(base(a)), a*ky) for a in (69, 72.5, 76, 80, 85, 90, 95, 100, 104, 107.5, 110.3)]
    for h, r in P['bead']: rows.append((math.degrees(math.atan2(h, r-P['tyre_r'])), math.hypot(h, r-P['tyre_r']), rows[-1][2]+5))
    for i in range(N):
        for f in tri:
            ks = [lay[j][2] for j in f]; low = any(k in 'FS' for k in ks)
            emit2([corner(lay[j][0], lay[j][1], rho(abs(lay[j][1]), lay[j][2]), i, lay[j][1]*ky) for j in f], int(low))
        for s in (1, -1):
            ws = sorted(w for w, ph, k in lay if abs(ph-s*PE) < 1e-3)
            for a, b in zip(ws[:-1], ws[1:]):
                for R0, R1 in zip(rows[:-1], rows[1:]):
                    q = [corner(a, s*R0[0], R0[1], i, s*R0[2]), corner(b, s*R0[0], R0[1], i, s*R0[2]), corner(b, s*R1[0], R1[1], i, s*R1[2]), corner(a, s*R1[0], R1[1], i, s*R1[2])]
                    emit2(q if s > 0 else q[::-1], 0)
        R1 = rows[-1]; wa = sorted(w for w, ph, k in lay if abs(ph-PE) < 1e-3); wb = sorted(w for w, ph, k in lay if abs(ph+PE) < 1e-3)
        emit2([corner(w, R1[0], R1[1], i, 0) for w in wa]+[corner(w, -R1[0], R1[1], i, 9) for w in wb[::-1]], 0)
    return obj('Tyre', V, F, ['Rubber', 'RubberDusty'], RIM, UV, MI, 32)

# =============================================================== SPOKES (geometry shared by rim dimples and nipples)
def spoke_lines():
    out = []
    for t, s in P['spokes'].items():
        for k in range(P['spoke_groups']):
            h = np.array(polar(95.0, s['hub'][0]+40*k, s['hub'][1])); o = np.array(polar(215.0, s['rim'][0]+40*k, s['rim'][1])); out.append((t, k, h, o, (o-h)/np.linalg.norm(o-h)))
    return out

def build_rim():
    half = P['rim_outer']; f = pchip(*zip(*half[:15])); fine = [(h, float(f(h))) for h in np.arange(0, 17, 1.1)]+[p for p in half if p[0] > 16.5 and half.index(p) < 15]+list(half[15:])
    side = fine+list(P['rim_inner'][:-1]); z0 = P['rim_z']
    prof = [(z0+h, r) for h, r in side]+[(z0, P['rim_inner'][-1][1])]+[(z0-h, r) for h, r in side[::-1][:-1]]
    vis = [(i < len(fine) or i > len(prof)-len(fine)) for i in range(len(prof))]
    seg = P['rim_segments']; V, F = lathe_geo(prof, seg); H2R = np.linalg.inv(RIM)@HUB
    lev, r0, slope = P['rim_dimple']; well = np.repeat(vis, seg); disp = np.zeros(len(V))
    for t, k, h, o, d in spoke_lines():
        o = (H2R@np.r_[o*MM, 1])[:3]/MM; d = H2R[:3, :3]@d; w = V-o; along = w@d; dist = np.linalg.norm(w-along[:, None]*d, axis=1)
        m = well & (dist < 11) & (abs(along) < 25)
        e = along[m]-(lev+slope*np.maximum(dist[m]-r0, 0)); k = .5; disp[m] = np.maximum(disp[m], np.clip(k*np.log1p(np.exp(np.clip(e/k, -30, 30)))-.02, 0, 6))
    r = np.hypot(V[:, 0], V[:, 1]); V[:, :2] *= ((r-disp)/r)[:, None]
    # metric UVs (angle, developed section length)
    s = np.r_[0, np.cumsum([math.dist(prof[i], prof[i+1]) for i in range(len(prof)-1)])]; tile = MATS['RimSteel'][5]; K = round(2*math.pi*225/tile); n = len(prof); uv = []
    for q in F:
        rg = [v//seg for v in q]; cg = [v % seg for v in q]; wr = max(cg)-min(cg) > seg/2; wp = max(rg)-min(rg) > n/2
        uv += [((c+(seg if wr and c == 0 else 0))/seg*K, (s[-1]+2 if wp and g == 0 else s[g])/tile) for g, c in zip(rg, cg)]
    return obj('Rim', V, F, 'RimSteel', RIM, uv, sharp=50)

def tube(path, r, seg=12):
    path = np.array(path); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (0, 0, 1.)); u /= np.linalg.norm(u); V = []
    for p, t in zip(path, T): u = u-t*(u@t); u /= np.linalg.norm(u); w = np.cross(t, u); V += [p+r*(math.cos(a)*u+math.sin(a)*w) for a in np.linspace(0, 2*math.pi, seg, endpoint=False)]
    n = len(path); F = [[i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j] for i in range(n-1) for j in range(seg)]
    return np.array(V), F+[list(range(seg))[::-1], [(n-1)*seg+j for j in range(seg)]]

def build_spokes():
    sp, ni, objs = [], [], []; R = P['spoke_hole_circle']
    for t, k, h, o, d in spoke_lines():
        s = P['spokes'][t]; at = lambda r: h+d*((r-95.0)/((o-h)@np.array([*(h[:2]/np.linalg.norm(h[:2])), 0]))*np.linalg.norm(o-h)) if r != 95 else h
        def at(r):  # point on spoke axis at radius r
            a = d[:2]@d[:2]; b = h[:2]@d[:2]; c = h[:2]@h[:2]-r*r; return h+d*((-b+math.sqrt(b*b-a*c))/a)
        hole = np.array(polar(R, s['hub'][0]+40*k, 0)); sg = np.sign(s['out']-s['face']); end = s['out']-sg*(P['head_depth']+1.0)
        a, b = at(102.), at(97.); q0 = np.array([hole[0], hole[1], s['face']+sg*2.2]); ctl = np.array([hole[0], hole[1], b[2]])*.75+b*.25
        bez = [(1-u)**2*a+2*u*(1-u)*ctl+u*u*q0 for u in np.linspace(0, 1, 9)]
        sp.append(tube([o+d*2, o-d*20, o-d*45]+bez+[np.array([hole[0], hole[1], end])], P['spoke_r']))
        z = s['out']-sg*P['head_depth']; hd = [(-1.4, 0), (-1.4, 2.6), (-.9, 3.15), (-.35, 3.2), (.0, 2.6), (.2, 1.4), (.25, 0)]
        sp.append((place(lathe_geo(hd, 20)[0], (hole[0], hole[1], z), (0, 0, sg)), lathe_geo(hd, 20)[1]))
        if (t, k) != tuple(P['weight_on']):
            v, f = lathe_geo(P['nipple']+[(P['nipple'][-1][0], 0), (P['nipple'][0][0], 0)], 20); ni.append((place(v, o, d), f))
        else:
            v, f = lathe_geo(P['weight'], 32); objs.append(obj('BalanceWeight', place(v, o, d), f, 'WeightLead', sharp=40))
            v, f = lathe_geo([(-.6, 0), (-.6, 3.2), (6, 3.4), (6, 0)], 20); ni.append((place(v, o, d), f))
    return [obj('Spokes', *join(sp), 'SpokeSteel', sharp=45), obj('Nipples', *join(ni), 'SpokeSteel', sharp=40)]+objs

def build_valve():
    a = P['valve_angle']; v, f = lathe_geo([(-r, q) for r, q in P['valve']], 28); c, s, _ = polar(1, a, 0)
    r0, r1, ap = P['valve_nut']; hv, hf = prism([polar(ap/math.cos(math.pi/6), 60*i) for i in range(6)], -r0, -r1)
    v, f = join([(v, f), (hv, hf)])
    return obj('Valve', place(v, (0, 0, P['valve_z']), (-c, -s, 0)), f, 'ValveBrass', RIM, sharp=35)

# =============================================================== HUB
def build_hub():
    V, F = lathe_geo(P['hub_section'], 180); hub = obj('Hub', V, F, ['HubAluminium', 'HubInterior', 'DrumIron'])
    wa = P['web_angle']; four = lambda g, extra=0: join([(rotz(g[0], wa+90*k+extra), g[1]) for k in range(4)])
    po = P['pad_outline']; poly = [polar(r, -h) for r, h in po]+[polar(po[-1][0], a) for a in np.linspace(-po[-1][1], po[-1][1], 14)[1:-1]]+[polar(r, h) for r, h in po[::-1]]
    boolean(hub, four(prism(poly, P['pad_z'], 40.5)), 'UNION')                               # bolt pads on the drum floor
    ring = P['pad_ring']; v, f = lathe_geo([(5, 0)]+[(z, r) for r, z in ring[1:]]+[(5, ring[-1][0])], 48)
    boolean(hub, four((v+[P['bolt_circle'], 0, 0], f)), 'DIFFERENCE')                        # ring shaped counterbores
    cr = P['web_crest']; h0, h1 = P['web_half']; W = []                                       # tapered webs
    for y0, y1 in ((-1, 1),):
        n = len(cr); W = [(r, -h0, z) for r, z in cr]+[(r, h0, z) for r, z in cr]+[(r, -h1, 39.6 if r < 66 else 11.5 if r < 70 else 6.8 if r < 73 else 2.6 if r < 77 else -8) for r, z in cr]
        W += [(x, -y, z) for x, y, z in W[2*n:]]
        Fw = []
        for i in range(n-1): Fw += [[i, i+1, n+i+1, n+i], [2*n+i, 2*n+i+1, i+1, i], [n+i, n+i+1, 3*n+i+1, 3*n+i], [3*n+i, 3*n+i+1, 2*n+i+1, 2*n+i]]
        Fw += [[0, n, 3*n, 2*n], [n-1, 2*n+n-1, 3*n+n-1, n+n-1]]
    boolean(hub, four((np.array(W, float), [f[::-1] for f in Fw])), 'UNION')
    hd = P['rib_half_deg']; z0, z1 = P['rib_z']; r1 = P['rib_r']
    rib = [polar(82, -hd*1.5), polar(86, -hd*1.35), polar(r1-.6, -hd), polar(r1, -hd*.75), polar(r1, hd*.75), polar(r1-.6, hd), polar(86, hd*1.35), polar(82, hd*1.5)]
    boolean(hub, four(prism(rib, z0, z1)), 'UNION')                                          # axial cooling ribs
    R, rr = P['spoke_hole_circle'], P['spoke_hole_r']; cyl = [polar(rr, a) for a in np.linspace(0, 360, 24, endpoint=False)]; H = []
    for s in P['spokes'].values():
        lo, hi = sorted((s['face'], s['out'])); v, f = prism(cyl, lo-4.5 if lo < -40 else lo-2, hi+2 if hi < -40 else hi+4.5)
        H += [(v+np.array(polar(R, s['hub'][0]+40*k, 0)), f) for k in range(9)]
    boolean(hub, join(H), 'DIFFERENCE')
    me = hub.data
    for p in me.polygons:
        c = p.center/MM; r = math.hypot(c.x, c.y)
        p.material_index = 2 if (r < 80.6 and -62.1 < c.z < -26 and r > 79.4) else 1 if (r < 80.6 and c.z > -61.9 and c.z < 39.5 and r > 31.0) and not (r > 69 and c.z > 3 and p.normal.x*c.x+p.normal.y*c.y > 0) and not (r > 76.9 and c.z > -1) and not (c.z > 41) else 0
        if r > 68.6 and p.normal.x*c.x+p.normal.y*c.y > 0 and c.z > 1: p.material_index = 0
    auto_uv(hub); finish(hub, 32); out = [hub]
    a, b = P['seal_r']; z = P['seal_z']; g = lathe_geo([(z, a), (z-.0, a+1), (z+.35, a+1.6), (z+.35, b-4.5), (z, b-3.8), (z, b), (z+3, b), (z+3, a)], 96)
    out.append(obj('BearingSeal', *g, 'BearingSeal')); out.append(obj('AxleSleeve', *lathe_geo(P['sleeve'], 64), ['BoltSteel', 'BearingSteel']))
    me = out[-1].data
    for p in me.polygons: p.material_index = int(p.center.z < -.06)
    return out

# =============================================================== SPROCKET, CARRIER, FASTENERS
def build_sprocket():
    N = P['teeth']; pitch = 360/N; tip = P['tip_r']; out = []
    for k in range(N):
        c = P['tooth_phase']+k*pitch; hp = P['tooth']; q = [(-x, d) for x, d in hp[::-1]]+list(hp[1:])
        out += [polar(tip-d, c+math.degrees(x/(tip-d))) for x, d in q]+[polar(P['root_r'], c+pitch/2)]
    pts, edges, kind = [], [], []
    def loop(q): b = len(pts); pts.extend(q); edges.extend((b+i, b+(i+1) % len(q)) for i in range(len(q))); return (b, len(q))
    loops = [loop(out)]; hc = [np.array(polar(P['spr_hole_circle'], a)) for a in P['spr_holes']]; hr = P['spr_hole_r']
    for c in hc: loops.append(loop([tuple(c+polar(hr, a)) for a in np.linspace(0, 360, 48, endpoint=False)]))
    loops.append(loop([polar(47, a) for a in np.linspace(0, 360, 64, endpoint=False)])); nb = len(pts); loop([polar(91.0, a) for a in np.linspace(0, 360, 2*N, endpoint=False)])
    vo, _, fo, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 1, 1e-6); assert len(vo) == len(pts)
    keep = []
    for f in fo:
        c = sum((np.array(vo[i]) for i in f), np.zeros(2))/3; r = math.hypot(*c)
        if r < 46.95 or any(np.hypot(*(c-h)) < hr*.995 for h in hc): continue
        keep.append(f if (vo[f[1]]-vo[f[0]]).cross(vo[f[2]]-vo[f[0]]) > 0 else f[::-1])
    zf = lambda r: np.interp(r, *zip(*P['spr_front'])); zb = lambda r: np.interp(r, *zip(*P['spr_back'])); n = len(pts)
    rr = [math.hypot(*p) for p in pts]; V = [(*p, zf(r)) for p, r in zip(pts, rr)]+[(*p, zb(r)) for p, r in zip(pts, rr)]
    F = [list(f) for f in keep]+[[n+i for i in f[::-1]] for f in keep]
    for li, (b, m) in enumerate(loops):
        for i in range(m): a, c = b+i, b+(i+1) % m; q = [a, n+a, n+c, c]; F.append(q if li == 0 else q[::-1])
    res = [obj('Sprocket', V, F, 'SprocketSteel', sharp=30), obj('SprocketCarrier', *lathe_geo(P['carrier'], 128), 'RetainerBlack')]
    me = res[-1].data; me.materials.append(MAT['SprocketSteel'])
    for p in me.polygons:
        if math.hypot(p.center.x, p.center.y) > .0435: p.material_index = 1
    cc = P['circlip']; (r0, r1), (z0, z1), (g0, g1) = cc['r'], cc['z'], cc['gap']; l0, l1, lz = cc['lug']; L = cc['lug_deg']
    ring = [(z0, r0), (z0, r1), (z1-.3, r1), (z1, r1-.3), (z1, r0)]; lug = [(z0, l0), (z0, l1), (lz-.5, l1), (lz, l1-.5), (lz, l0)]
    res.append(obj('Circlip', *join([lathe_geo(ring, 110, (g1+L-.5, 360+g0-L+.5)), lathe_geo(lug, 8, (g1, g1+L)), lathe_geo(lug, 8, (g0-L, g0))]), 'RetainerBlack'))
    B = []; ap = P['nut_apothem']; z0, z1 = P['nut_z']
    for pos, flat, tab in P['bolts']:
        c = np.array(polar(P['bolt_circle'], pos, 0)); hexa = [polar(ap/math.cos(math.pi/6), flat+30+60*i) for i in range(6)]
        nut = obj('Nut', *prism(hexa, z0, z1), 'BoltSteel'); boolean(nut, lathe_geo([(z0-1, 0), (z0-1, 11), (z1-1.7, 9.9), (z1, 8.0), (z1+1e-3, 0)], 48), 'INTERSECT')
        v = np.array([x.co for x in nut.data.vertices])/MM; B.append((v+c, [list(p.vertices) for p in nut.data.polygons])); bpy.data.objects.remove(nut)
        v, f = lathe_geo([(z1-2, 0), (z1-2, P['stud_r']), (P['stud_z']-.9, P['stud_r']), (P['stud_z']-.2, P['stud_r']-.8), (P['stud_z'], P['stud_r']-1.8), (P['stud_z'], 0)], 28); B.append((v+c, f))
        t0, t1, w, tz = P['tab']; v, f = prism([(t0, -w/2), (t1-.6, -w/2), (t1, -w/2+.8), (t1, w/2-.8), (t1-.6, w/2), (t0, w/2)], 55.8, tz); B.append((rotz(v, tab)+c, f))
    res.append(obj('SprocketNuts', *join(B), 'BoltSteel', sharp=25)); return res

# =============================================================== BUILD + EXPORT
if __name__ == '__main__':
    parts = [build_tyre(), build_rim(), *build_spokes(), build_valve(), *build_hub(), *build_sprocket()]
    root = bpy.data.objects.new('MotorcycleRearWheel', None); scene.collection.objects.link(root)
    for o in parts:
        if o.name in P['edge_round']: bevel(o, *P['edge_round'][o.name])
        o.parent = root
        if o.name not in ('Tyre', 'Spokes', 'Nipples', 'BalanceWeight', 'Valve'): weighted_normals(o)
        o.data.name = o.name
    bpy.context.view_layer.update()
    import bmesh
    for o in parts:
        bm = bmesh.new(); bm.from_mesh(o.data); op = sum(not e.is_manifold for e in bm.edges); print(f'{o.name:16s} faces {len(bm.faces):6d} tris {sum(len(f.verts)-2 for f in bm.faces):6d} non-manifold {op} volume {bm.calc_volume(signed=True)*1e6:.1f} cm3'); bm.free()
    a = sys.argv; out = a[a.index('--')+1] if '--' in a else bpy.path.abspath('//result.glb') if bpy.data.filepath else '/work/result.glb'
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_tangents=False, export_image_format='AUTO')
