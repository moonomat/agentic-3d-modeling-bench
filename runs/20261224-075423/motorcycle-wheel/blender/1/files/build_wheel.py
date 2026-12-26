"""Parametric spoked motorcycle rear wheel  ->  result.glb / result.blend
Run:  blender -b --factory-startup --python build_wheel.py
All lengths in millimetres, angles in degrees.  Every part is generated from the
numbers in the PARAMETERS section (lathe profiles, extrusions, sweeps, booleans).
Local part frame: +Z = wheel axis towards the sprocket, X/Y = wheel plane."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix, geometry

# ============================== PARAMETERS ==============================
OUT = os.path.dirname(os.path.abspath(__file__))

# Placement of the three concentric assemblies in the world (axis direction, point on axis [mm]).
# They differ by <0.3 deg / <1 mm: this is the real run-out of the wheel.
FRAMES = dict(
    hub=((-0.01685, -0.99944, 0.02905), (4.40, -0.08, -0.24)),
    rim=((-0.01481, -0.99933, 0.03336), (4.70, -0.09, -0.46)),
    tyre=((-0.01547, -0.99937, 0.03196), (4.17, -0.09, -0.91)))

TYRE = dict(
    pitches=46, tube_r=270.0, tube_z=-30.0,          # tread pitch count, centre of the section polar system
    phase=0.2,                                       # where one pitch is cut (0..1), any value works
    mm_per_deg=0.84, grid=3.4,                       # tread development scale, free mesh spacing
    # carcass section: polar angle from crown -> radius from section centre
    top=[(-130.3,40.2),(-124.5,41.4),(-120,42.0),(-115,42.15),(-110,42.5),(-105,43.2),(-100,44.0),(-95,45.0),(-90,46.2),
         (-85,47.4),(-80,48.8),(-76,50.0),(-72.5,52.0),(-69.5,53.4),(-67,53.45),(-64,53.1),(-60,52.7),(-55,52.2),(-50,51.95),
         (-45,51.5),(-40,50.8),(-35,49.5),(-30,48.2),(-25,47.3),(-20,46.5),(-15,45.8),(-10,45.2),(-5,44.7),(0,44.4),
         (5,44.5),(10,45.1),(15,45.75),(20,46.4),(25,47.2),(30,48.1),(35,49.5),(40,50.9),(45,51.8),(50,52.2),(55,52.5),
         (60,53.3),(65,54.2),(68,54.65),(70,54.5),(72.5,53.4),(76,51.5),(80,50.1),(85,48.9),(90,47.8),(95,46.7),(100,45.6),
         (105,44.7),(110,43.95),(115,43.35),(120,43.0),(124.5,42.3),(130.3,40.6)],
    # floor of the shoulder grooves (meets the carcass at +-86)
    floor=[(-86,47.15),(-82,47.4),(-78,47.45),(-72.5,47.8),(-68,47.85),(-64,47.5),(-60,47.05),(-56,46.8),(-50,46.5),(-44,46.9),
           (44,47.7),(50,47.0),(55,47.4),(60,48.15),(65,48.75),(70,49.3),(74,49.45),(78,49.2),(82,49.0),(86,48.65)],
    # per side: s=+1 sprocket side, s=-1 brake side.  u = position inside a pitch (0..1), a = |section angle|
    sides={+1: dict(u=0.89, block_apex=53.9, block_shoulder=61.3, rib_apex=47.3, rib_trough=58.0, mid_out=32.9, mid_in=23.4),
           -1: dict(u=0.39, block_apex=52.2, block_shoulder=59.6, rib_apex=45.2, rib_trough=57.0, mid_out=31.4, mid_in=21.6)},
    block_half=0.37, block_end=84.0, rib_flat=0.05,  # half width of shoulder block, end of side gaps, flat at zigzag trough
    mid_in_half=0.115, mid_out_half=0.285,           # trapezoid wave groove
    mid_corner=3.0, mid_depth=2.6, centre_depth=1.1,
    wall=[(-0.35,0.0),(0.0,0.07),(1.1,0.93),(1.6,1.0)],        # shoulder groove wall: distance -> depth fraction
    mid_wall=[(1.9,0.0),(1.5,0.08),(0.55,0.92),(0.0,1.0)],     # distance from groove centreline -> depth fraction
    centre_wall=[(1.4,0.0),(0.0,1.0)],
    bead=[(1.0,244.0),(-1.5,245.2),(-59.5,245.2),(-60.9,244.0)])    # hidden closing line inside the rim

RIM = dict(segments=540,
    # visible section (z, r) from brake-side lip to sprocket-side lip
    section=[(-60.9,244.3),(-62.2,243.1),(-64.0,241.9),(-65.1,240.3),(-65.7,237.5),(-65.9,235),(-65.7,232.7),(-65.1,230.9),(-64.1,229.7),
             (-62.6,228.9),(-60,228.4),(-57,227.8),(-54,227.2),(-51,226.8),(-48.5,226.3),(-46.5,225.8),(-44.5,225),(-43,224.1),(-41.5,223.1),
             (-40,222.1),(-38.5,221.1),(-37,220.3),(-35.5,219.7),(-34,219.3),(-32,219),(-30,218.9),(-28,219),(-26.5,219.3),(-25,219.8),
             (-23.5,220.4),(-22,221.1),(-20.5,221.9),(-19,222.8),(-17.5,223.7),(-16,224.5),(-14,225.4),(-12,226),(-10,226.5),(-7,227),(-4,227.4),
             (-1,227.8),(1.2,228.2),(2.8,228.9),(4,229.9),(4.9,231.6),(5.35,234),(5.3,236.5),(4.9,239.2),(4.1,241.2),(2.8,242.7),(1.0,244.3)],
    thickness=2.4,
    pad_height=2.8, pad_r=9.5, pad_flat=3.0,          # pressed bosses round the nipples
    pads=dict(FO=(21.7,-27.0), FI=(2.6,-27.2), BO=(32.3,-32.8), BI=(11.5,-32.6)))   # angle (+40k), z

SPOKES = dict(repeat=9, radius=1.95, hole_pcd_r=94.5, elbow_r=4.0,
    # straight axis given by (angle, z) at radius r1 and r2;  hole angle;  z of the hole-end of the elbow
    r1=100.0, r2=212.0, r_end=219.5,
    fam=dict(FO=dict(p1=(17.82,0.37),  p2=(-17.23,-25.4), hole=22.0,  z0=-5.0),
             FI=dict(p1=(6.68,-10.93), p2=(41.30,-26.4),  hole=2.0,   z0=-3.2),
             BO=dict(p1=(-4.31,-61.8), p2=(30.99,-33.9),  hole=-7.8,  z0=-56.0),
             BI=dict(p1=(7.28,-50.8),  p2=(-27.31,-34.2), hole=12.2,  z0=-58.0)),
    head_r=3.2, head_h=1.1, inner_head_r=3.7, inner_head_h=0.9,
    nipple=[(-13.4,1.9),(-13.2,2.3),(-11.6,3.05),(-10.5,3.2),(-4.5,3.35),(-1.5,3.6),(3.0,4.0)])  # (distance from rim seat, r)

HUB = dict(segments=144,
    # closed section (z, r): drum bore -> lip -> brake flange -> fins -> sprocket flange -> neck -> carrier -> bore -> boss -> drum interior
    section=[(-30,80.2),(-46,80.25),(-61.6,80.2),(-62.3,80.6),(-62.4,83.1),(-63.3,83.8),(-66.8,84.1),(-67.3,85.4),(-69.8,85.8),(-71.4,84.9),
             (-72.8,84.8),(-73.2,85.6),(-73.1,87.3),(-72,88.1),(-68,88.5),(-63.8,88.8),(-62.6,89.7),(-61.9,92),(-60.2,98.5),(-58.6,104.8),(-57.6,106.7),
             (-56,107.5),(-54.6,107.4),(-53.2,106.7),(-52.4,105),(-52.2,98),(-52.0,92.5),(-51,90.1),(-49.5,88.9),(-47,88.6),(-45,88.8),(-43.6,90),(-42.5,91.9),
             (-41.7,92.9),(-40.8,93.2),(-40,92.6),(-39,90.8),(-38,89.2),(-36.6,88.5),(-35.2,88.7),(-33.8,89.7),(-32.6,91.8),(-31.8,92.9),(-31,93.2),(-30.2,92.8),
             (-29.2,91.2),(-28.1,89.4),(-26.6,88.6),(-24.6,88.7),(-23.2,89.8),(-22.1,91.8),(-21.4,92.9),(-20.6,93.2),(-19.8,92.5),(-19,90),(-18.2,87.7),(-16.8,85.7),
             (-15,84.7),(-13,84.7),(-11.4,85.6),(-10.2,87.3),(-9.6,90),(-9.3,97),(-9.1,104.5),(-8.4,106.6),(-7,107.4),(-5.2,107.5),(-3.7,106.8),(-2.8,105),
             (-1.4,98.8),(0.1,92),(1.2,87),(1.7,83),(2.6,79.6),(4.2,76.5),(6.6,73.8),(9.6,71.8),(13,70.7),(17,70.2),(28,69.9),(39.5,69.4),(41.4,68.9),(42.4,67.6),(42.7,65.5),
             (42.7,49.2),(47.6,49.0),(47.6,43.1),(57.4,43.1),(58.0,42.4),(58.1,34),(55,34),(55,8.2),(-70.3,8.2),(-71.0,8.9),(-71.1,28.6),(-70.7,30),(-69.7,30.6),
             (-67,30.5),(-64,31),(-62,31.7),(-57,31.9),(-20,32.7),(20,33.8),(33,34.4),(35.8,35.2),(37.8,37),(38.8,40),(38.9,46),(38.4,48.7),(36.8,50.4),
             (33.8,50.9),(30.2,51.6),(29,52.7),(30.2,54),(33.8,54.8),(36.8,55.3),(38.4,57),(38.9,60),(38.3,62.8),(36.4,65),(33,66.3),(16,66.9),(12,67.5),(8,69),(4,71.5),
             (1,74.5),(-1,76.4),(-3,77.3),(-10,77.9),(-26,78.6),(-26.8,79.6),(-28,80.1)],
    web_angle=57.0, web_count=4, web_crest=[(0.0,0.0),(0.8,0.2),(1.4,0.75),(1.85,1.9),(2.45,5.0)],   # web cross section: half thickness -> depth below the crest
    # web edge (z, r): boss -> valley -> drum wall, then hidden root
    web_edge_points=14, web=[(-60,31),(-57,34.8),(-48,35.3),(-40,36.4),(-34,38.2),(-29.5,40.6),(-25.5,43.8),(-22,48),(-19.8,53),(-18.7,59),(-19,65),(-20.4,70.5),(-22.8,75.2),(-26,79.6),
         (-10,79.6),(-1,78),(5,72.5),(12,68.8),(40,68),(40,30)],
    # clamping pads for the sprocket studs: outline in (radial, lateral) of a web, floor side
    pad=[(32,7.5),(36,10.2),(47.5,18.4),(50.4,19.6),(54,19.4),(61.5,16.4),(65,14.6),(67.3,13.4)], pad_z=10.2, pad_round=1.6,
    recess_r=11.8, recess_z=13.4, stud_head_r=7.7, stud_head_z=11.3, stud_r=52.4,
    rib_t=4.4, rib_r=92.7, rib_z=(-53.0,-8.8), rib_round=0.8,
    hole_r=3.8, hole_floor_front=-3.0, hole_floor_back=-58.2, hole_chamfer=0.9)

SPROCKET = dict(teeth=38, phase=-2.44, seat_c=97.5, seat_r=5.8, seat_half_angle=74.0, tip_r=99.8, tip_half=0.75,
    z_front=56.0, z_back=46.6, rim_r=91.2, tip_drop=2.2, bore_r=42.95,
    hole_r=15.7, hole_pcd_r=65.2, hole_offset=26.9, stud_angle=56.9, chamfer=0.5)
HARDWARE = dict(stud_pcd_r=53.6, lock_plate=(43.0,53.4,55.6,56.9),            # ri, ro, z0, z1
    nut_af=18.9, nut_z=(56.9,62.9), nut_flat_angle=45.0, stud_r=5.2, stud_z=64.7,
    tab_dirs=(6,187,186,20), tab=(9.7,2.0,8.0,61.9),                         # distance, thickness, width, top z
    circlip=dict(z=(58.1,60.2), ri=35.3, ro_back=40.3, ro_front=37.8, gap_half=7.0, lug_half=17.0, lug_ro=40.6),
    cap=[(54,34.2),(58,35.7),(63.6,35.5),(64.7,34.9),(65.1,33.8),(65.1,30.5),(64.7,29.1),(63.6,27.6),(63.0,26.2),(62.8,24.5),(62.8,14),(54,14)],
    seal=[(-68,8.2),(-68,20.5),(-71.25,20.5),(-71.45,19.9),(-71.45,18.2),(-71.0,17.6),(-71.0,14.6),(-71.35,14.0),(-71.35,11.6),(-71.05,11.0),(-71.05,9.6),(-70.4,8.7)],
    sleeve=[(56,8.4),(77.8,8.4),(78.5,9.0),(78.5,14.7),(77.8,15.4),(56,15.4)])
VALVE = dict(angle=-153.1, z=-30.2, nut_af=11.6, nut=(221.0,214.4), stem_r=3.75, stem_end=199.0, bore_r=1.7, bore_depth=3.0)
WEIGHT = dict(family='FO', index=7, start=-23.0, section=[(0,2.0),(0.3,3.8),(1.5,4.5),(5,5.4),(10,6.4),(15,7.0),(18,7.1),(19.5,6.4),(20.3,4.8),(20.4,2.0)])

# materials: base colour (sRGB 0-255), variation colour, metallic, roughness, roughness variation, variation amount
MATERIALS = dict(
    rubber=dict(c=(56,54,50), dirt=(98,82,62), metal=0.0, rough=0.72, rv=0.10),
    chrome=dict(c=(150,149,145), dirt=(108,84,64), metal=0.95, rough=0.35, rv=0.14, amount=0.55, cover=0.12, scale=5),
    alloy=dict(c=(144,137,125), dirt=(98,88,74), metal=0.80, rough=0.50, rv=0.12, amount=0.6, cover=0.40, scale=4),
    sprocket_steel=dict(c=(104,96,84), dirt=(70,61,50), metal=0.80, rough=0.46, rv=0.12, amount=0.6, cover=0.45, scale=4),
    dark_steel=dict(c=(74,69,61), dirt=(46,42,36), metal=0.75, rough=0.38, rv=0.12, amount=0.6, cover=0.45, scale=4),
    spoke_steel=dict(c=(122,113,99), dirt=(94,72,54), metal=0.80, rough=0.48, rv=0.12, amount=0.7, cover=0.45, scale=6),
    lead=dict(c=(98,94,88), dirt=(76,70,62), metal=0.55, rough=0.60, rv=0.10, amount=0.5, cover=0.4, scale=4))
TEX_TILE = 100.0      # mm covered by one metal texture tile
SMOOTH_ANGLE = 32.0
SEED = 7
# ========================================================================
MM = 0.001
rad = math.radians
rng = np.random.default_rng(SEED)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def pol(r, a, z=0.0): return Vector((r*math.cos(rad(a)), r*math.sin(rad(a)), z))

# ---------- frames ----------
def frame_matrix(axis, point):
    d = Vector(axis).normalized(); ex = Vector((1,0,0)); ex = (ex - d*ex.dot(d)).normalized(); ey = d.cross(ex)
    p = Vector(point); p = p - d*p.dot(d)
    m = Matrix((ex, ey, d)).transposed().to_4x4(); m.translation = p*MM
    return m
FM = {k: frame_matrix(*v) for k, v in FRAMES.items()}
EMPTY = {}
root = bpy.data.objects.new('Wheel', None); scene.collection.objects.link(root)
for k, m in FM.items():
    e = bpy.data.objects.new('Frame_'+k, None); e.empty_display_size = .05; scene.collection.objects.link(e); e.parent = root; e.matrix_local = m; EMPTY[k] = e
def convert(p, a, b):      # point [mm] from frame a to frame b
    return (FM[b].inverted() @ (FM[a] @ (Vector(p)*MM)))/MM

# ---------- mesh helpers (work in mm, scaled when the object is finished) ----------
def bm_lathe(section, seg, bm=None):
    """revolve a closed (z,r) section round Z"""
    bm = bm or bmesh.new(); n = len(section); rings = []
    for j in range(seg):
        a = 2*math.pi*j/seg; c, s = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r*c, r*s, z)) for z, r in section])
    area = sum(section[i][0]*section[(i+1)%n][1]-section[(i+1)%n][0]*section[i][1] for i in range(n))
    for j in range(seg):
        A, B = rings[j], rings[(j+1)%seg]
        for i in range(n):
            k = (i+1)%n; f = (A[i], B[i], B[k], A[k]); bm.faces.new(f if area < 0 else f[::-1])
    return bm
def bm_rod(section, seg, bm=None, origin=Vector((0,0,0)), axis=Vector((0,0,1)), xref=None, twist=0.0):
    """solid of revolution with end caps: section = [(t along axis, r)]"""
    bm = bm or bmesh.new(); axis = Vector(axis).normalized()
    x = Vector(xref) if xref is not None else (Vector((1,0,0)) if abs(axis.x) < .9 else Vector((0,1,0)))
    x = (x - axis*x.dot(axis)).normalized(); y = axis.cross(x); rings = []
    for t, r in section:
        rings.append([bm.verts.new(origin + axis*t + (x*math.cos(a)+y*math.sin(a))*r) for a in (2*math.pi*j/seg+rad(twist) for j in range(seg))])
    up = section[-1][0] > section[0][0]
    def add(f): bm.faces.new(f if up else f[::-1])
    for A, B in zip(rings, rings[1:]):
        for j in range(seg): k = (j+1)%seg; add([A[j], A[k], B[k], B[j]])
    add(rings[0][::-1]); add(rings[-1])
    return bm
def bm_prism(poly, z0, z1, xf=lambda x, y, z: (x, y, z), bm=None, bevel=0.0, seg=2):
    """extrude a CCW polygon from z0 to z1, optional rounded edges, optional mapping of the result"""
    t = bmesh.new(); a = [t.verts.new((x, y, z0)) for x, y in poly]; b = [t.verts.new((x, y, z1)) for x, y in poly]; n = len(poly)
    t.faces.new(a[::-1]); t.faces.new(b)
    for i in range(n): k = (i+1)%n; t.faces.new((a[i], a[k], b[k], b[i]))
    if bevel: 
        ed = [e for e in t.edges if e.calc_face_angle(0) > rad(40)]
        bmesh.ops.bevel(t, geom=ed, offset=bevel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    for v in t.verts: v.co = Vector(xf(*v.co))
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    bm = bm or bmesh.new(); m = bpy.data.meshes.new('tmp'); t.to_mesh(m); t.free(); bm.from_mesh(m); bpy.data.meshes.remove(m)
    return bm
def rot2(k):
    a = rad(k); c, s = math.cos(a), math.sin(a); return lambda x, y, z: (c*x-s*y, s*x+c*y, z)
def finish(bm, name, frame, mat, uv='box', smooth=SMOOTH_ANGLE, weighted=True, crisp_flats=False):
    if isinstance(bm, bpy.types.Object): ob = bm; me = ob.data; b = bmesh.new(); b.from_mesh(me)
    else: me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); b = bm
    ob.name = me.name = name; b.normal_update()
    if uv == 'box':
        l = b.loops.layers.uv.active or b.loops.layers.uv.new('UVMap')
        for f in b.faces:
            n = [abs(c) for c in f.normal]; i = n.index(max(n)); p, q = [(1,2),(0,2),(0,1)][i]
            for lp in f.loops: lp[l].uv = (lp.vert.co[p]/TEX_TILE, lp.vert.co[q]/TEX_TILE)
    elif callable(uv):
        l = b.loops.layers.uv.active or b.loops.layers.uv.new('UVMap')
        for f in b.faces: uv(f, l)
    for f in b.faces: f.smooth = True
    for e in b.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(smooth))
    if crisp_flats:   # faces lying in a wheel plane do not blend their shading into neighbours
        for e in b.edges:
            if len(e.link_faces) == 2 and (abs(e.link_faces[0].normal.z) > .99995) != (abs(e.link_faces[1].normal.z) > .99995): e.smooth = False
    for v in b.verts: v.co *= MM
    b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(MAT[mat]); ob.parent = EMPTY[frame]
    if weighted:      # flat faces keep clean normals next to rounded edges
        m = ob.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 90
    return ob
def temp(bm):
    me = bpy.data.meshes.new('t'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('t', me); scene.collection.objects.link(ob); return ob
def boolean(ob, bm, op):
    c = temp(bm); m = ob.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = 'EXACT'; m.object = c
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = me; bpy.data.meshes.remove(old); bpy.data.objects.remove(c)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-3); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-3); b.to_mesh(me); b.free()
    return ob

# ---------- procedural textures (numpy noise only) ----------
def noise(h, w, beta, lo=1, aniso=1.0):
    fy = np.fft.fftfreq(h)[:, None]*h*aniso; fx = np.fft.rfftfreq(w)[None]*w; f = np.hypot(fx, fy); f[0, 0] = 1
    a = np.where(f >= lo, f**-beta, 0); n = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((h, w)))*a, s=(h, w))
    return (n-n.mean())/n.std()
def lin(c): c = np.asarray(c, float)/255; return c
def image(name, arr, data=False):
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h); 
    if data: im.colorspace_settings.name = 'Non-Color'
    px = np.ones((h, w, 4), np.float32); px[..., :3] = arr.clip(0, 1); im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def material(name, col, orm, cfg):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(name+'_colour', col); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    o = nt.nodes.new('ShaderNodeTexImage'); o.image = image(name+'_rough', orm, True); s = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(o.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    return m
def sm(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
MAT = {}
for nm, c in MATERIALS.items():
    if nm == 'rubber': continue
    N = 512; big = noise(N, N, 1.6, 2); fine = noise(N, N, .55, c['scale']*4); mid = noise(N, N, 1.2, c['scale'])
    q = np.quantile(big*.6+mid*.6, 1-c['cover']); d = sm(big*.6+mid*.6, q-.35, q+.9)*c['amount']
    col = lin(c['c'])*(1-d[..., None])+lin(c['dirt'])*d[..., None]; col = col*(1+.035*fine+.04*big)[..., None]
    ro = c['rough']+c['rv']*(d*1.2+.25*mid.clip(-2, 2)*.5); me = c['metal']*(1-.45*d)
    MAT[nm] = material(nm, col, np.stack([np.ones_like(ro), ro, me], -1), c)

# ============================== TYRE ==============================
T = TYRE; PITCH = 2*math.pi/T['pitches']; W = 41.0; K = T['mm_per_deg']     # W: development width of one pitch [mm]
def pchip(tab):
    x, y = np.array(tab, float).T; h = np.diff(x); d = np.diff(y)/h; m = np.zeros_like(x)
    w1, w2 = 2*h[1:]+h[:-1], h[1:]+2*h[:-1]; ok = d[1:]*d[:-1] > 0
    m[1:-1][ok] = ((w1+w2)[ok]/(w1[ok]/d[:-1][ok]+w2[ok]/d[1:][ok])); m[0], m[-1] = d[0], d[-1]
    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, q)-1, 0, len(h)-1); t = (q-x[i])/h[i]
        return y[i]*(1+2*t)*(1-t)**2+h[i]*m[i]*t*(1-t)**2+y[i+1]*t*t*(3-2*t)+h[i]*m[i+1]*t*t*(t-1)
    return f
top_f, floor_f = pchip(T['top']), pchip(T['floor'])
def shoulder_floor(a): return np.where(np.abs(a) >= 86, top_f(a), np.minimum(floor_f(a), top_f(a)))
def U(u): return (u-T['phase'])*W
def offset(pl, d):          # mitred offset of an open polyline to its left
    p = np.array(pl, float); t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; o = [p[0]+n[0]*d]
    for i in range(1, len(p)-1): b = n[i-1]+n[i]; b /= b@n[i]; o.append(p[i]+b*d)
    o.append(p[-1]+n[-1]*d); return np.array(o)
def fillet(pl, r, n=4):      # round the corners of a polyline
    p = np.array(pl, float); o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); e = min(r, lu*.45, lv*.45); q0, q1 = b+u/lu*e, b+v/lv*e
        o += [q0*(1-s)**2+b*2*s*(1-s)+q1*s*s for s in np.linspace(0, 1, n)]
    return np.array(o+[p[-1]])
ribs, blocks, mids = [], [], []         # reference polylines, 'left' = into the groove
for s, S in T['sides'].items():
    R = [];M = []
    for k in range(-2, 4):
        c = S['u']+k; q = T['rib_flat']; e = (S['rib_trough']-S['rib_apex'])*q/.5
        R += [(U(c), s*K*S['rib_apex']), (U(c+.5-q), s*K*(S['rib_trough']-e*.35)), (U(c+.5+q), s*K*(S['rib_trough']-e*.35))]
        a, b = T['mid_in_half'], .5-T['mid_out_half']; M += [(U(c+x), s*K*S[y]) for x, y in ((-a, 'mid_in'), (a, 'mid_in'), (b, 'mid_out'), (1-b, 'mid_out'))]
        h = T['block_half']; B = [(U(c-h), s*K*T['block_end']), (U(c-h), s*K*S['block_shoulder']), (U(c), s*K*S['block_apex']), (U(c+h), s*K*S['block_shoulder']), (U(c+h), s*K*T['block_end'])]
        blocks.append((s, np.array(B if s < 0 else B[::1])))
    ribs.append((s, np.array(R))); mids.append(fillet(M, T['mid_corner']))
centre = np.array([(-3*W, 0), (4*W, 0)], float)
def dist(P, pl):
    best = np.full(len(P), 1e9)
    for a, b in zip(pl[:-1], pl[1:]):
        if max(a[0], b[0]) < -12 or min(a[0], b[0]) > W+12: continue
        ab = b-a; t = np.clip(((P-a)@ab)/(ab@ab), 0, 1); best = np.minimum(best, np.linalg.norm(P-a-t[:, None]*ab, axis=1))
    return best
def shoulder_g(P):          # signed distance into the shoulder grooves (+ inside)
    g = np.full(len(P), -1e9)
    for s, R in ribs:
        y = np.interp(P[:, 0], R[:, 0], R[:, 1]*s); d = dist(P, R)*np.sign(P[:, 1]*s-y)
        for s2, B in blocks:
            if s2 != s or B[:, 0].max() < -12 or B[:, 0].min() > W+12: continue
            i = np.argsort(B[1:4, 0]); lo = np.interp(P[:, 0], B[1:4, 0][i], B[1:4, 1][i]*s, left=1e9, right=1e9)
            d = np.minimum(d, dist(P, B)*np.where(P[:, 1]*s > lo, -1, 1))
        g = np.where(P[:, 1]*s > 0, d, g)
    return g
def blend(P):               # (shoulder, mid, centre) depth fractions
    x, y = np.array(T['wall']).T; a = np.interp(shoulder_g(P), x, y)
    x, y = np.array(T['mid_wall'][::-1]).T; b = np.interp(np.min([dist(P, m) for m in mids], 0), x, y)
    x, y = np.array(T['centre_wall'][::-1]).T; return a, b, np.interp(np.abs(P[:, 1]), x, y)
def tyre_bm():
    V, E, B, key = [], [], [], {}
    def vert(p, b):
        k = (round(p[0], 4), round(p[1], 4))
        if k not in key: key[k] = len(V); V.append(p); B.append(b)
        return key[k]
    def line(pl, b):
        for a, c in zip(pl[:-1], pl[1:]):
            n = max(1, int(np.linalg.norm(c-a)//4.5)); q = [a+(c-a)*i/n for i in range(n+1)]
            for p, r in zip(q[:-1], q[1:]):
                if p[0] > r[0]: p, r = r, p
                if r[0] <= 1e-6 or p[0] >= W-1e-6: continue
                if p[0] < 0: p = p+(r-p)*(-p[0]/(r[0]-p[0])); p[0] = 0
                if r[0] > W: r = p+(r-p)*((W-p[0])/(r[0]-p[0])); r[0] = W
                i, j = vert(p, b), vert(r, b)
                if i != j: E.append((i, j))
    for d, f in T['wall']:
        for s, R in ribs: line(offset(R, d*s), (f, 0, 0))
        for s, P in blocks: line(offset(P, -d*s), (f, 0, 0))        # outward of the block
    for d, f in T['mid_wall']:
        for m in mids:
            for q in ((d, -d) if d else (0,)): line(offset(m, q), (0, f, 0))
    for d, f in T['centre_wall']:
        for q in ((d, -d) if d else (0,)): line(offset(centre, q), (0, 0, f))
    a0, a1 = T['top'][0][0], T['top'][-1][0]; g = T['grid']; n = round(W/g); free = []
    ys = np.concatenate([np.linspace(a0, -76, 15)[:-1], np.linspace(-76, 76, int(152*K/(g*.8))), np.linspace(76, a1, 15)[1:]])*K
    cr = np.array([V[i][1] for i in range(len(V)) if V[i][0] < 1e-6])
    for j, y in enumerate(ys):
        side = abs(y) > 86*K; m = 10 if side else n
        for i in range(m+1):
            x = W*i/m; edge = i in (0, m)
            if not edge and j % 2 and not side: x += W/m*.5*(1 if i < m-1 else 0)
            free.append((x, y, edge))
    F = np.array([(x, y) for x, y, e in free]); gs = shoulder_g(F); gm = np.min([dist(F, m) for m in mids], 0)
    for (x, y, e), a, b in zip(free, gs, gm):
        if e and np.abs(cr-y).min() < 1.0: continue
        if not e and (-1.3 < a < 2.4 and abs(y) < T['block_end']*K+1 or b < 3.0 or abs(y) < 2.3): continue
        fr = 1.0 if a >= 1.6 else 0.0
        if e: q = blend(np.array([[x, y]])); vert(np.array([x, y]), tuple(float(v[0]) for v in q))
        else: vert(np.array([x, y]), (fr, 0, 0))
    vo, eo, fo, ov, _, _ = geometry.delaunay_2d_cdt([Vector(v) for v in V], E, [], 0, 1e-5)
    P = np.array([tuple(v) for v in vo]); new = [i for i, o in enumerate(ov) if not o]
    b = np.array([B[o[0]] if o else (0, 0, 0) for o in ov], float)
    if new: b[new] = np.array(blend(P[new])).T
    ang = P[:, 1]/K; rho = top_f(ang); rho = rho+(shoulder_floor(ang)-rho)*b[:, 0]-T['mid_depth']*b[:, 1]-T['centre_depth']*b[:, 2]
    r = T['tube_r']+rho*np.cos(np.radians(ang)); z = T['tube_z']+rho*np.sin(np.radians(ang)); u = P[:, 0]/W+T['phase']
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); left = {}; first = {}; prev = {}
    L = {round(P[i, 1], 3): i for i in range(len(P)) if P[i, 0] < 1e-5}; Rr = {i: round(P[i, 1], 3) for i in range(len(P)) if P[i, 0] > W-1e-5}
    assert set(L) == set(Rr.values()), 'tread pitch does not tile'
    rows = [[None]*len(P) for _ in range(T['pitches'])]
    for k in range(T['pitches']):
        th = (u+k)*PITCH
        for i in range(len(P)):
            if i not in Rr: rows[k][i] = bm.verts.new((r[i]*math.cos(th[i]), r[i]*math.sin(th[i]), z[i]))
    vv = (ang-a0)/(a1-a0); border = {}
    for k in range(T['pitches']):
        vs = [rows[(k+1) % T['pitches']][L[Rr[i]]] if i in Rr else rows[k][i] for i in range(len(P))]
        for f in fo:
            q = [P[i] for i in f]; ar = (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(q[1][1]-q[0][1])
            if abs(ar) < 1e-7: continue
            f = f if ar > 0 else f[::-1]
            face = bm.faces.new([vs[i] for i in f])
            for lp, i in zip(face.loops, f): lp[uvl].uv = ((u[i]+k)/T['pitches'], vv[i])
    # hidden closing strip between the beads
    be = [e for e in bm.edges if e.is_boundary]; lo = [e for e in be if e.verts[0].co.z > -30]; hi = [e for e in be if e.verts[0].co.z < -30]
    ends = []
    for ed, pts in ((lo, T['bead'][:2]), (hi, T['bead'][:1:-1])):
        for z1, r1 in pts:
            ge = bmesh.ops.extrude_edge_only(bm, edges=ed)['geom']; ed = [e for e in ge if isinstance(e, bmesh.types.BMEdge)]
            for v in {v for e in ed for v in e.verts}: q = math.hypot(v.co.x, v.co.y); v.co = Vector((v.co.x*r1/q, v.co.y*r1/q, z1))
        ends += ed
    bmesh.ops.bridge_loops(bm, edges=ends); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm
def rubber_material():
    c = MATERIALS['rubber']; H, WW = 1024, 4096; pw = 90; a0, a1 = T['top'][0][0], T['top'][-1][0]
    ang = a0+(np.arange(H)+.5)/H*(a1-a0); X, Y = np.meshgrid((np.arange(pw)+.5)/pw*W, ang*K); a, b, d = blend(np.c_[X.ravel(), Y.ravel()])
    cell = np.maximum(np.maximum(a, b), d*.8).reshape(H, pw)*(1-sm(np.abs(ang), 73, 81))[:, None]
    uu = ((np.arange(WW)+.5)/WW*T['pitches']-T['phase']) % 1; groove = cell[:, np.minimum((uu*pw).astype(int), pw-1)]
    big = noise(H, WW, 1.7, 3, 4); fine = noise(H, WW, .5, 60, 4); mid = noise(H, WW, 1.1, 14, 4)
    dust = .14+.12*sm(big, -.5, 2)+.16*sm(mid, .2, 2.2)+.42*groove*(1+.25*mid).clip(.3, 1.5); dust = dust.clip(0, .85)[..., None]
    col = (lin(c['c'])*(1-dust)+lin(c['dirt'])*dust)*(1+.03*fine+.03*big)[..., None]
    ro = c['rough']+c['rv']*(dust[..., 0]*1.3-.25+.15*mid); ro = ro-.06*sm(np.abs(ang), 62, 90)[:, None]
    return material('rubber', col, np.stack([np.ones_like(ro), ro, np.zeros_like(ro)], -1), c)
MAT['rubber'] = rubber_material()
finish(tyre_bm(), 'Tyre', 'tyre', 'rubber', uv=None)

# ============================== RIM ==============================
def rim():
    R = RIM; S = R['section']; n = len(S); seg = R['segments']; p = np.array(S, float)
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; inner = p+np.c_[-t[:, 1], t[:, 0]]*R['thickness']     # offset away from the hub
    inner = inner[3:-3][::2]; full = [tuple(q) for q in p]+[tuple(q) for q in inner[::-1]]
    bm = bm_lathe(full, seg); bm.verts.ensure_lookup_table(); m = len(full)
    pads = [(a+40*k, z) for a, z in R['pads'].values() for k in range(SPOKES['repeat'])]
    for j in range(seg):
        a = 360*j/seg
        for ca, cz in pads:
            dx = ((a-ca+180) % 360-180)*math.pi/180*219
            if abs(dx) > R['pad_r']: continue
            for i in range(n):
                v = bm.verts[j*m+i]; q = math.hypot(dx, S[i][0]-cz)
                if q < R['pad_r'] and S[i][1] < 229:
                    h = R['pad_height']*(1-float(sm(q, R['pad_flat'], R['pad_r']))); r = math.hypot(v.co.x, v.co.y); v.co.x *= (r-h)/r; v.co.y *= (r-h)/r
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    def uv(f, l):
        a = [math.atan2(x.vert.co.y, x.vert.co.x)/(2*math.pi) for x in f.loops]
        if max(a)-min(a) > .5: a = [q+1 if q < 0 else q for q in a]
        for lp, q in zip(f.loops, a): i = lp.vert.index % m; lp[l].uv = (q*12, (s[i] if i < n else 0)/TEX_TILE)
    bm.verts.index_update(); return finish(bm, 'Rim', 'rim', 'chrome', uv=uv, smooth=50, weighted=False)
rim()

# ============================== HUB ==============================
def web_loft(bm, web, n, crest, xf):
    """plate in the (z, r) plane whose first n points form the rounded, drafted crest"""
    p = np.array(web, float); t = np.gradient(p[:n], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nr = np.c_[-t[:, 1], t[:, 0]]
    if nr[n//2]@(np.array([20, 60.])-p[n//2]) < 0: nr = -nr
    lay = [(-y, d) for y, d in crest[::-1]]+list(crest[1:]); rings = []
    for y, d in lay:
        q = p.copy(); q[:n] += nr*d; q[n-1] = p[n-1]+(d, 0); q[0] = p[0]+(d, 0); rings.append([bm.verts.new(xf(r, y, z)) for z, r in q])
    fs = [bm.faces.new(rings[0]), bm.faces.new(rings[-1][::-1])]; m = len(web)
    for A, B in zip(rings, rings[1:]):
        for i in range(m): k = (i+1) % m; fs.append(bm.faces.new((A[i], A[k], B[k], B[i])))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
def hub():
    H = HUB; ob = temp(bm_lathe(H['section'], H['segments'])); ang = [H['web_angle']+360/H['web_count']*k for k in range(H['web_count'])]
    b = bmesh.new()
    for a in ang: pl = [(x, y) for x, y in H['pad']]; bm_prism([(x, -y) for x, y in pl]+pl[::-1], H['pad_z'], 41, rot2(a), b, H['pad_round'])
    boolean(ob, b, 'UNION')
    b = bmesh.new()
    for a in ang: bm_rod([(5, H['recess_r']+.8), (H['pad_z'], H['recess_r']+.6), (H['pad_z']+.7, H['recess_r']), (H['recess_z'], H['recess_r']-.4)], 40, b, pol(H['stud_r'], a))
    boolean(ob, b, 'DIFFERENCE')
    b = bmesh.new()
    for a in ang: bm_rod([(H['stud_head_z'], H['stud_head_r']-.6), (H['stud_head_z']+.6, H['stud_head_r']), (H['recess_z']+2, H['stud_head_r'])], 32, b, pol(H['stud_r'], a))
    boolean(ob, b, 'UNION')
    b = bmesh.new()
    for a in ang:
        web_loft(b, H['web'], H['web_edge_points'], H['web_crest'], rot2(a)); r2 = rot2(a); w = H['rib_t']/2; bm_prism([(84.4, -w), (H['rib_r'], -w), (H['rib_r'], w), (84.4, w)], *H['rib_z'], r2, b, H['rib_round'])
    boolean(ob, b, 'UNION')
    b = bmesh.new(); hr, c = H['hole_r'], H['hole_chamfer']
    for f in SPOKES['fam'].items():
        for k in range(SPOKES['repeat']):
            o = pol(SPOKES['hole_pcd_r'], f[1]['hole']+40*k)
            if f[0][0] == 'F': bm_rod([(H['hole_floor_front'], hr), (-1.4, hr), (.2, hr+c), (6, hr+c)], 24, b, o)
            else: bm_rod([(H['hole_floor_back'], hr), (-60.0, hr), (-61.6, hr+c), (-68, hr+c)], 24, b, o)
    boolean(ob, b, 'DIFFERENCE')
    return finish(ob, 'Hub', 'hub', 'alloy')
hub()

# ============================== SPROCKET + HARDWARE ==============================
def sprocket():
    S = SPROCKET; N = S['teeth']; pit = 360/N; out = []; hs = S['seat_half_angle']
    for t in range(N):                                    # one pitch: tooth centre -> root -> next tooth centre
        a0 = S['phase']+(t+.5)*pit; c = pol(S['seat_c'], a0); er = pol(1, a0); et = Vector((-er.y, er.x, 0))
        pts = [c-er*S['seat_r']*math.cos(rad(q))+et*S['seat_r']*math.sin(rad(q)) for q in np.linspace(-hs, hs, 13)]
        tip = lambda sgn: pol(S['tip_r'], a0+sgn*(pit/2-math.degrees(S['tip_half']/S['tip_r'])))
        out += [tip(-1)]+pts+[tip(1)]
    n = len(out); bm = bmesh.new(); f = lambda v: S['tip_drop']*(max(0, v.length-91.7)/(S['tip_r']-91.7))**1.4
    ri = [Vector((v.x, v.y, 0)).normalized()*S['rim_r'] for v in out]; rb = [v.normalized()*S['bore_r'] for v in ri]
    zf, zb = S['z_front'], S['z_back']; e = S['chamfer']
    lay = [[(v, zb) for v in rb], [(v, zb) for v in ri], [(v-v.normalized()*e*.6, zb+f(v)*.7) for v in out], [(v, zb+e+f(v)*.7) for v in out],
           [(v, zf-e-f(v)) for v in out], [(v-v.normalized()*e*.6, zf-f(v)) for v in out], [(v, zf) for v in ri], [(v, zf) for v in rb]]
    R = [[bm.verts.new((v.x, v.y, z)) for v, z in l] for l in lay]
    for i in range(8):
        for j in range(n): A, B, k = R[i], R[(i+1) % 8], (j+1) % n; bm.faces.new((A[j], A[k], B[k], B[j]))
    ob = temp(bm); b = bmesh.new(); hr = S['hole_r']
    for k in range(4):
        for s in (-1, 1): bm_rod([(zb-3, hr+3.5), (zb-.0, hr+.5), (zb+.5, hr), (zf-.5, hr), (zf, hr+.5), (zf+3, hr+3.5)], 48, b, pol(S['hole_pcd_r'], S['stud_angle']+90*k+s*S['hole_offset']))
    boolean(ob, b, 'DIFFERENCE'); return finish(ob, 'Sprocket', 'hub', 'sprocket_steel', crisp_flats=True)
sprocket()
def hexagon(af, twist): R = af/math.sqrt(3); return [(R*math.cos(rad(60*i+30+twist)), R*math.sin(rad(60*i+30+twist))) for i in range(6)]
def hex_nut(bm, af, z0, z1, xf):
    """hex prism with the usual turned chamfer on the outer face"""
    R = af/math.sqrt(3); c = 1.0; M = 48; rings = []
    hr = lambda a: af/2/math.cos(((a+math.pi/6) % (math.pi/3))-math.pi/6)
    for kind in range(4):
        ring = []
        for j in range(M):
            a = 2*math.pi*j/M; r = hr(a)
            if kind == 0: q, z = r, z0
            elif kind == 1: q, z = r, z1-c*max(0.05, (r-af/2*.97)/(R-af/2*.97))
            elif kind == 2: q, z = af/2*.95, z1
            else: q, z = af/2*.3, z1
            ring.append(bm.verts.new(xf(q*math.cos(a), q*math.sin(a), z)))
        rings.append(ring)
    fs = [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[3])]
    for A, B in zip(rings, rings[1:]):
        for j in range(M): k = (j+1) % M; fs.append(bm.faces.new((A[j], A[k], B[k], B[j])))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
def hardware():
    H = HARDWARE; ri, ro, z0, z1 = H['lock_plate']; b = bm_lathe([(z0, ri), (z1-.3, ri), (z1, ri+.3), (z1, ro-.4), (z1-.4, ro), (z0, ro)], 96)
    d, t, w, zt = H['tab']; studs = [SPROCKET['stud_angle']+90*k for k in range(4)]
    for a, q in zip(studs, H['tab_dirs']):
        c = pol(H['stud_pcd_r'], a); r = rot2(q)
        def xf(x, y, z, c=c, r=r): p = r(x, y, z); return (p[0]+c.x, p[1]+c.y, p[2])
        bm_prism([(d-1, -w/2), (d-1+t, -w/2), (d-1+t, w/2), (d-1, w/2)], z0+.2, zt, xf, b, .5)
    finish(b, 'LockPlate', 'hub', 'sprocket_steel')
    b = bmesh.new()
    for a in studs:
        c = pol(H['stud_pcd_r'], a); r = rot2(H['nut_flat_angle'])
        def xf(x, y, z, c=c, r=r): p = r(x, y, z); return (p[0]+c.x, p[1]+c.y, p[2])
        hex_nut(b, H['nut_af'], *H['nut_z'], xf)
        s = H['stud_r']; bm_rod([(H['nut_z'][1]-1, s), (H['stud_z']-1.1, s), (H['stud_z']-.3, s-.6), (H['stud_z'], s-1.6)], 32, b, c)
    finish(b, 'StudNuts', 'hub', 'sprocket_steel')
    finish(bm_lathe(H['cap'], 96), 'BearingCap', 'hub', 'dark_steel'); finish(bm_lathe(H['seal'], 96), 'DrumSideSeal', 'hub', 'dark_steel'); finish(bm_lathe(H['sleeve'], 64), 'AxleSleeve', 'hub', 'dark_steel')
    C = H['circlip']; A = np.concatenate([[C['gap_half']], np.linspace(C['gap_half']+.5, C['lug_half']-.5, 6), np.linspace(C['lug_half']+1.0, 360-C['lug_half']-1.0, 90), np.linspace(360-C['lug_half']+.5, 360-C['gap_half']-.5, 6), [360-C['gap_half']]])
    b = bmesh.new(); rings = []; z0, z1 = C['z']
    for a in A:
        q = min(a, 360-a); r = C['lug_ro'] if q < C['lug_half'] else C['ro_front']+(C['ro_back']-C['ro_front'])*(1-math.cos(rad(q)))/2
        rings.append([b.verts.new(pol(x, a, z)) for x, z in ((C['ri'], z0), (r, z0), (r, z1-.4), (r-.4, z1), (C['ri'], z1))])
    for P, Q in zip(rings, rings[1:]):
        for i in range(5): k = (i+1) % 5; b.faces.new((P[i], Q[i], Q[k], P[k]))
    b.faces.new(rings[0]); b.faces.new(rings[-1][::-1]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    finish(b, 'Circlip', 'hub', 'dark_steel')
hardware()

# ============================== SPOKES, NIPPLES, WEIGHT, VALVE ==============================
def sweep(bm, path, r, seg=12):
    path = [Vector(p) for p in path]; n = len(path); T0 = (path[1]-path[0]).normalized(); x = T0.orthogonal().normalized(); rings = []; t0 = T0
    for i, p in enumerate(path):
        t = (path[min(i+1, n-1)]-path[max(i-1, 0)]).normalized(); x = t0.rotation_difference(t) @ x; x = (x-t*x.dot(t)).normalized(); y = t.cross(x); t0 = t
        rings.append([bm.verts.new(p+(x*math.cos(a)+y*math.sin(a))*r) for a in (2*math.pi*j/seg for j in range(seg))])
    for A, B in zip(rings, rings[1:]):
        for j in range(seg): k = (j+1) % seg; bm.faces.new((A[j], A[k], B[k], B[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
def spokes():
    S = SPOKES; nip = bmesh.new(); heads = bmesh.new()
    for fam, f in S['fam'].items():
        b = bmesh.new(); inner = fam[1] == 'I'; sg = 1 if fam[0] == 'F' else -1
        for k in range(S['repeat']):
            p1 = pol(S['r1'], f['p1'][0]+40*k, f['p1'][1]); p2 = convert(pol(S['r2'], f['p2'][0]+40*k, f['p2'][1]), 'rim', 'hub'); d = (p2-p1).normalized()
            hole = pol(S['hole_pcd_r'], f['hole']+40*k); dh = Vector((d.x, d.y)); t = (Vector((hole.x-p1.x, hole.y-p1.y)).dot(dh))/dh.length_squared
            c = p1+d*t; c = Vector((hole.x, hole.y, c.z)); h = Vector((hole.x, hole.y, f['z0'])); R = S['elbow_r']; dd = (p2-c).normalized(); e = (h-c); L = min(R, e.length*.95)
            a0 = c+e.normalized()*L; a1 = c+dd*R
            bend = [a0*(1-s)**2+c*2*s*(1-s)+a1*s*s for s in np.linspace(0, 1, 9)]
            # rim seat = where the axis meets the pressed boss
            q = lambda t: math.hypot((p2+dd*t).x, (p2+dd*t).y); tr = (S['r_end']-S['r2'])/max(.2, (q(1)-q(0)))
            end = p2+dd*tr; sweep(b, [h]+bend+[a1.lerp(end, s) for s in (.25, .5, .75, 1)], S['radius'])
            seat = p2+dd*((RIM['section'][25][1]-RIM['pad_height']+1-S['r2'])/(q(1)-q(0)))
            bm_rod(S['nipple'], 20, nip, seat, dd)
            if inner:    # rivet-like head seen in the outer countersink
                bm_rod([(-.5, S['head_r']), (S['head_h']*.45, S['head_r']*.95), (S['head_h']*.8, S['head_r']*.7), (S['head_h'], S['head_r']*.3)], 20, heads,
                       Vector((hole.x, hole.y, HUB['hole_floor_front'] if sg > 0 else HUB['hole_floor_back'])), Vector((0, 0, sg)))
            else:        # head of an outer spoke on the inner face of the flange
                r, hh = S['inner_head_r'], S['inner_head_h']; bm_rod([(-.6, r), (hh*.4, r*.95), (hh*.8, r*.7), (hh, r*.3)], 20, heads, Vector((hole.x, hole.y, -9.45 if sg > 0 else -52.1)), Vector((0, 0, -sg)))
            if (fam, k) == (WEIGHT['family'], WEIGHT['index']): finish(bm_rod(WEIGHT['section'], 32, None, seat+dd*WEIGHT['start'], dd), 'BalanceWeight', 'hub', 'lead')
        finish(b, 'Spokes_'+fam, 'hub', 'spoke_steel')
    finish(nip, 'Nipples', 'hub', 'spoke_steel'); finish(heads, 'SpokeHeads', 'hub', 'spoke_steel')
spokes()
def valve():
    V = VALVE; ax = -pol(1, V['angle']); o = Vector((0, 0, V['z'])); z = Vector((0, 0, 1)); y = ax.cross(z); b = bmesh.new()
    xf = lambda p, q, t: o+ax*t+z*p+y*q       # t measured inwards from the axis => negative radius
    hex_nut(b, V['nut_af'], -V['nut'][0], -V['nut'][1], xf); s = V['stem_r']; e = -V['stem_end']
    bm_rod([(-V['nut'][1]-1, s), (e-1, s), (e-.3, s-.45), (e, s-1.1), (e, V['bore_r']), (e-V['bore_depth'], V['bore_r'])], 28, b, o, ax)
    finish(b, 'Valve', 'rim', 'spoke_steel')
valve()

# ============================== OUTPUT ==============================
for m in list(bpy.data.meshes):
    if not m.users: bpy.data.meshes.remove(m)
tot = 0
for o in scene.objects:
    if o.type == 'MESH':
        b = bmesh.new(); b.from_mesh(o.data); t = sum(len(f.verts)-2 for f in b.faces); tot += t; print('PART %-14s tris %6d  open edges %d  volume %.1f cm3' % (o.name, t, sum(not e.is_manifold for e in b.edges), b.calc_volume(signed=True)*1e6)); b.free()
print('TOTAL', tot)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'result.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', export_yup=True, export_apply=True, export_image_format='JPEG', export_image_quality=88)
