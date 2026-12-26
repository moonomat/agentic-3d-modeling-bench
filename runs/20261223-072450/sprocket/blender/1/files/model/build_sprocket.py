"""Parametric 13-tooth motorcycle front sprocket (520 chain).
Run:  blender -b --factory-startup -P build_sprocket.py [-- out.glb]
All dimensions are in millimetres, Blender Z = sprocket axis. Change PARAMS and re-run.

Operations: lathe blank  ∩ tooth outline  − splined bore  − lightening holes  − ball-mill scallops
"""
import bpy, bmesh, sys, os, math
from mathutils import Matrix
import numpy as np

P = dict(
    axis_xy      = (-0.004, 0.4975),   # sprocket axis in the scan's coordinate system
    z_base       = -0.005,             # underside
    # --- turned blank
    plate_t      = 5.835,              # plate thickness
    hub_top      = 8.811,              # overall height incl. collar
    hub_r        = 16.995,
    hub_edge_r   = 0.30,               # rounding on collar rim
    hub_fillet_r = 1.00,               # fillet collar -> plate
    relief_r0    = 29.0,               # where the tooth side relief starts
    relief_R     = 15.5,               # radius of the turned relief arc (both sides)
    cham_out_r   = 13.12,              # outer radius of both bore chamfers
    cham_deg_bot = 19.6,
    cham_deg_top = 21.9,
    cham_round   = 0.45,               # rounding chamfer -> spline land
    # --- teeth
    teeth        = 13,
    tooth_phase  = 7.665,              # deg, centre of first tooth
    tooth_offset = (0.0495, 0.0085),   # measured run-out of tooth form to axis
    root_r       = 28.151,
    tip_r        = 35.808,
    seat_r       = 5.492,              # roller seating radius
    seat_angle   = 60.08,              # deg, half angle of seating arc
    tip_corner_r = 0.20,               # straight flank runs from the seating arc to this rounding
    # --- internal spline
    splines      = 15,
    spline_phase = 13.965,             # deg, centre of first land
    spline_offset= (-0.030, -0.0195),
    minor_r      = 11.024,             # over the lands
    major_r      = 12.528,             # groove bottom
    land_half_w  = 1.37,               # half width of a land at spline_ref_r
    spline_ref_r = 11.8,
    spline_flank = 41.5,               # deg
    land_corner_r= 0.77,
    groove_corner_r = 0.33,
    # --- lightening holes
    holes        = 8,
    hole_r       = 2.503,
    hole_pcr     = 21.04,              # pitch circle radius
    hole_phase   = -12.478,            # deg
    hole_offset  = (0.2886, -0.0293),  # hole pattern is eccentric to the axis
    hole_cham_r  = 3.05,
    hole_cham_d  = 0.21,
    # measured (radial, tangential) deviation per hole from the ideal pattern; [] = perfect pattern
    hole_dev     = [(-.037,.006),(-.085,.042),(.076,.099),(.115,.149),(-.157,-.030),(-.035,-.075),(.120,-.143),(.001,-.048)],
    # --- ball-mill scallops at the bottom of every tooth gap, both faces
    ball_r       = 5.30,
    ball_height  = 4.15,               # ball centre outside the face
    ball_pcr     = 28.985,
    ball_offset_bot = (-0.107, 0.0515), ball_dphi_bot =  0.205,
    ball_offset_top = (-0.046, 0.1145), ball_dphi_top = -0.196,
    # --- tessellation
    segs = 288, hole_segs = 72, ball_segs = 128, chord = 0.22,
)
TEX_TILE = 16.0    # mm covered by one texture tile
TEX_PX   = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else os.path.join(HERE, '..', 'result.glb')

# ------------------------------------------------------------------ 2-D helpers
def round_poly(pts, rad, step=math.radians(9)):
    """Closed polyline with rounded corners (rad[i] at pts[i])."""
    A = np.asarray(pts, float); out = []
    for i, p in enumerate(A):
        r = rad[i]
        if r <= 0: out.append(p); continue
        a = A[i-1]-p; b = A[(i+1) % len(A)]-p; a /= np.linalg.norm(a); b /= np.linalg.norm(b)
        half = math.acos(np.clip(a@b, -1, 1))/2; c = p+(a+b)/np.linalg.norm(a+b)*r/math.sin(half)
        s = p+a*r/math.tan(half)-c; e = p+b*r/math.tan(half)-c
        t0 = math.atan2(s[1], s[0]); dt = (math.atan2(e[1], e[0])-t0+math.pi) % (2*math.pi)-math.pi
        n = max(2, math.ceil(abs(dt)/step))
        out += [c+r*np.array([math.cos(t), math.sin(t)]) for t in t0+dt*np.linspace(0, 1, n+1)]
    return np.array(out)

def rot(p, deg):
    a = math.radians(deg); return np.asarray(p) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])

def arc(c, r, t0, t1, chord):
    n = max(2, math.ceil(abs(t1-t0)*r/chord)); t = np.linspace(t0, t1, n+1)
    return np.c_[c[0]+r*np.cos(t), c[1]+r*np.sin(t)]

def tooth_outline(p):
    """Closed CCW outline of the toothed disc."""
    a = math.radians(p['seat_angle']); R = p['seat_r']; f = p['tip_corner_r']; T = p['tip_r']; ch = p['chord']
    seat = np.array([0, p['root_r']+R]); ang = lambda v: math.atan2(v[1], v[0])
    d = np.array([math.cos(a), math.sin(a)]); n = np.array([d[1], -d[0]])     # flank direction, into the tooth
    q = seat+R*n                                                              # seating arc -> straight flank
    m = q+n*f; k = m@d; c3 = m+d*(-k+math.sqrt(k*k-m@m+(T-f)**2))             # corner circle: touches flank and tip circle
    # radial cuts across the flank keep the mesh regular
    L = (c3-m)@d; ln = q+np.linspace(0, L, 8)[1:-1, None]*d
    half = np.vstack([arc(seat, R, -math.pi/2, ang(n), ch), ln, arc(c3, f, ang(-n)-(2*math.pi if ang(-n) > ang(c3)+math.pi else 0), ang(c3), 0.05)])   # gap axis -> tip
    pitch = 360/p['teeth']; tipa = math.pi/2-math.radians(pitch/2)
    half = np.vstack([half, arc((0, 0), T, ang(c3), tipa, .3)[1:]])
    keep = np.r_[True, np.linalg.norm(np.diff(half, axis=0), axis=1) > 1e-4]; half = half[keep]
    one = np.vstack([half[::-1], (half*[-1, 1])[1:-1]])                       # CCW over one pitch
    return np.vstack([rot(one, p['tooth_phase']+pitch/2+k*pitch-90) for k in range(p['teeth'])])

def spline_outline(p):
    """Closed CCW outline of the splined opening."""
    n = p['splines']; b = math.pi/n; ta = math.tan(math.radians(p['spline_flank']))
    x = lambda y: p['land_half_w']+(y-p['spline_ref_r'])*ta
    y1 = p['minor_r']; y2 = p['spline_ref_r']
    for _ in range(60): y2 = math.sqrt(p['major_r']**2-x(y2)**2)
    m = math.atan2(x(y2), y2)
    pts, rad = [], []
    for k in range(n):
        o = p['spline_phase']+k*360/n-90
        loc = [(x(y1), y1), (-x(y1), y1), (-x(y2), y2)]
        ts = np.linspace(m, 2*b-m, 7)[1:-1]
        loc += [(-p['major_r']*math.sin(t), p['major_r']*math.cos(t)) for t in ts]
        loc += [tuple(rot((x(y2), y2), 360/n))]
        pts += list(rot(loc, o)); rad += [p['land_corner_r']]*2+[p['groove_corner_r']]+[0]*len(ts)+[p['groove_corner_r']]
    return round_poly(pts, rad, math.radians(8))

def blank_profile(p):
    """Closed (r, z) lathe profile; bore side is left slightly undersize for the spline cut."""
    t = p['plate_t']; h = p['hub_top']; b = p['minor_r']-0.03; co = p['cham_out_r']; ext = p['tip_r']+1.5
    r0, R = p['relief_r0'], p['relief_R']
    zb = (co-b)*math.tan(math.radians(p['cham_deg_bot'])); zt = h-(co-b)*math.tan(math.radians(p['cham_deg_top']))
    a = np.linspace(0, math.asin((ext-r0)/R), 25)
    rel = np.c_[r0+R*np.sin(a), R-R*np.cos(a)]
    pts = [(b, zb), (co, 0), *rel, *[(r, t-z) for r, z in rel[::-1]], (p['hub_r'], t), (p['hub_r'], h), (co, h), (b, zt)]
    N = len(rel); rad = [p['cham_round'], .3]+[0]*(2*N)+[p['hub_fillet_r'], p['hub_edge_r'], .3, p['cham_round']]
    return round_poly(pts, rad)

# ------------------------------------------------------------------ solids (mm)
def new_object(name, bm, mat, coll, loc=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    for m in MATS: me.materials.append(m)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        mi, uvs = mat(f); f.material_index = mi; f.smooth = True
        for l, c in zip(f.loops, uvs): l[uv].uv = (c[0]/TEX_TILE, c[1]/TEX_TILE)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; coll.objects.link(o); return o

def planar(f): return [(l.vert.co.x, l.vert.co.y) for l in f.loops]
def wrapped(f):
    """u = arc length round the local axis, v = axial."""
    c = f.calc_center_median(); a0 = math.atan2(c.y, c.x); r = math.hypot(c.x, c.y)
    r = min((2.503, 17.0, 35.8), key=lambda q: abs(q-r))
    return [((a0+(math.atan2(l.vert.co.y, l.vert.co.x)-a0+math.pi) % (2*math.pi)-math.pi)*r, l.vert.co.z) for l in f.loops]

def lathe(name, prof, segs, mat, coll, loc=(0, 0, 0)):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r*math.cos(2*math.pi*i/segs), r*math.sin(2*math.pi*i/segs), z)) for i in range(segs)] if r > 1e-9 else bm.verts.new((0, 0, z)))
    for A, B in zip(rings, rings[1:]+rings[:1]):
        for i in range(segs):
            j = (i+1) % segs
            if isinstance(A, list) and isinstance(B, list): bm.faces.new((A[i], A[j], B[j], B[i]))
            elif isinstance(A, list): bm.faces.new((A[i], A[j], B))
            elif isinstance(B, list): bm.faces.new((A, B[j], B[i]))
    return new_object(name, bm, mat, coll, loc)

def extrude(name, outline, z0, z1, mi, coll, loc):
    bm = bmesh.new(); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(outline, -1, 0)-outline, axis=1))]
    lo = [bm.verts.new((x, y, z0)) for x, y in outline]; hi = [bm.verts.new((x, y, z1)) for x, y in outline]
    idx = {}; n = len(lo)
    for i in range(n): idx[bm.faces.new((lo[i], lo[(i+1) % n], hi[(i+1) % n], hi[i]))] = i
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    pos = {v: i for i, v in enumerate(lo)}; pos.update({v: i for i, v in enumerate(hi)})
    def mat(f):
        if f not in idx: return mi, planar(f)
        i = idx[f]; return mi, [(s[i] if pos[l.vert] == i else s[i+1], l.vert.co.z) for l in f.loops]
    return new_object(name, bm, mat, coll, loc)

# ------------------------------------------------------------------ procedural textures / materials
def noise(px, seed, lo, hi, stretch=1.0):
    """Tileable band-passed gaussian noise; lo/hi in cycles per tile; stretch elongates along v."""
    g = np.random.default_rng(seed).standard_normal((px, px)); fy = np.fft.fftfreq(px)*px*stretch; fx = np.fft.fftfreq(px)*px
    f = np.hypot(*np.meshgrid(fx, fy)); w = np.exp(-(f/hi)**2)*(1-np.exp(-(f/lo)**2))
    h = np.fft.ifft2(np.fft.fft2(g)*w).real; return h/h.std()

def image(name, rgb, colour):
    im = bpy.data.images.new(name, TEX_PX, TEX_PX, alpha=False); im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    a = np.ones((TEX_PX, TEX_PX, 4), np.float32); a[..., :3] = np.clip(rgb, 0, 1); im.pixels.foreach_set(a.ravel()); im.pack(); return im

def steel(name, seed, colour, rough, rough_var, amp_mm, lo, hi, stretch):
    """Metallic steel; amp_mm = RMS grain height, lo/hi = grain band in cycles per tile."""
    h = noise(TEX_PX, seed, lo, hi, stretch)*amp_mm; px = TEX_TILE/TEX_PX
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*px); dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*px)
    n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    blot = noise(TEX_PX, seed+1, 2, 9); fine = h/amp_mm
    r = rough+rough_var*(.2*blot+.4*fine)
    lin = np.asarray(colour)[None, None]*(1+.012*blot+.03*fine)[..., None]
    srgb = np.where(lin < .0031308, lin*12.92, 1.055*np.maximum(lin, 1e-6)**(1/2.4)-.055)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def tex(im):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; return t
    nt.links.new(tex(image(name+'_color', srgb, True)).outputs[0], b.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex(image(name+'_rough_metal', np.dstack([np.ones_like(r), r, np.ones_like(r)]), False)).outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(image(name+'_normal', n*.5+.5, False)).outputs[0], nm.inputs['Color'])
    nt.links.new(nm.outputs[0], b.inputs['Normal']); m.use_backface_culling = True; return m

# ------------------------------------------------------------------ build
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.length_unit = 'MILLIMETERS'
MATS = [steel('Steel_Satin_Face', 1, (.37, .375, .38), .45, .04, .0012, 40, 110, 1),       # blasted plate faces
        steel('Steel_Machined', 2, (.43, .435, .44), .37, .03, .0006, 30, 90, 1),         # turned collar, chamfers, scallops
        steel('Steel_Cut_Edge', 3, (.33, .333, .336), .52, .05, .0028, 25, 70, 3)]       # punched teeth, broached spline
FACE, MACH, CUT = 0, 1, 2
con = bpy.data.collections.new('Construction'); sc.collection.children.link(con)
p = P; H = p['plate_t']

def blank_mat(f):
    c = f.calc_center_median(); r = math.hypot(c.x, c.y); f.normal_update(); flat = abs(f.normal.z) > .7
    plate = (r > p['hub_r']+p['hub_fillet_r']*.95 or c.z < H/2) and r > p['cham_out_r']
    return (FACE if plate else MACH), (planar(f) if flat else wrapped(f))
body = lathe('Sprocket_Blank', blank_profile(p), p['segs'], blank_mat, con)

cut = []
cut.append(('INTERSECT', extrude('Tooth_Outline', tooth_outline(p), -3, p['hub_top']+3, CUT, con, (*p['tooth_offset'], 0))))
cut.append(('DIFFERENCE', extrude('Spline_Cutter', spline_outline(p), -3, p['hub_top']+3, CUT, con, (*p['spline_offset'], 0))))

hr, cr, cd = p['hole_r'], p['hole_cham_r'], p['hole_cham_d']; e = .15; cx = cr+e*(cr-hr)/cd
hole = [(0, -1), (cx, -1), (cx, -e), (hr, cd), (hr, H-cd), (cx, H+e), (cx, H+1), (0, H+1)]
def hole_mat(f):
    f.normal_update(); return (CUT, wrapped(f)) if abs(f.normal.z) < .5 else (MACH, planar(f))
for k in range(p['holes']):
    dr, dt = p['hole_dev'][k] if k < len(p['hole_dev']) else (0, 0); a = p['hole_phase']+k*360/p['holes']
    x, y = rot((p['hole_pcr']+dr, dt), a)+p['hole_offset']
    cut.append(('DIFFERENCE', lathe(f'Hole_{k+1}', hole, p['hole_segs'], hole_mat, con, (x, y, 0))))

n = p['ball_segs']; t = np.linspace(-math.pi/2, math.pi/2, n//2+1); ball = [(p['ball_r']*max(math.cos(a), 0), p['ball_r']*math.sin(a)) for a in t]
ball[0] = (0, -p['ball_r']); ball[-1] = (0, p['ball_r']); pitch = 360/p['teeth']
for side, z in (('bot', -p['ball_height']), ('top', H+p['ball_height'])):
    for k in range(p['teeth']):
        x, y = rot((p['ball_pcr'], 0), p['tooth_phase']+pitch/2+k*pitch+p['ball_dphi_'+side])+p['ball_offset_'+side]
        cut.append(('DIFFERENCE', lathe(f'Scallop_{side}_{k+1}', ball, n, lambda f: (MACH, planar(f)), con, (x, y, z))))

for op, o in cut:                                     # live, editable modifier stack
    m = body.modifiers.new(o.name, 'BOOLEAN'); m.operation = op; m.object = o; m.solver = 'MANIFOLD'; m.material_mode = 'INDEX'
    o.display_type = 'WIRE'; o.hide_render = True
bpy.context.view_layer.update()
me = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))

# ------------------------------------------------------------------ final mesh: metres, clean normals
me.name = 'Sprocket'
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
print('faces', len(bm.faces), 'open edges', sum(not e.is_manifold for e in bm.edges), 'volume mm3', round(bm.calc_volume(), 1))
bm.to_mesh(me); bm.free(); me.transform(Matrix.Scale(.001, 4))
obj = bpy.data.objects.new('Sprocket', me); sc.collection.objects.link(obj)
obj.location = (p['axis_xy'][0]/1000, p['axis_xy'][1]/1000, p['z_base']/1000)
me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(14))
wn = obj.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 100; wn.mode = 'FACE_AREA'
# construction bodies stay in the .blend (scaled to metres, hidden)
for o in con.objects: o.location = [(a+b)/1000 for a, b in zip(o.location, (*p['axis_xy'], p['z_base']))]; o.scale = (.001,)*3
bpy.context.view_layer.layer_collection.children['Construction'].hide_viewport = True

bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_image_format='AUTO')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'sprocket_parametric.blend'))
