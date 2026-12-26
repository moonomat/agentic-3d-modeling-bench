"""Parametric model of Connector_v9 (PEEK).   blender -b -P build_connector.py [-- overrides.json]
Units: mm.  Drawing plan view = XY (front = -Y, right = +X), Z = up, Z0 = underside.
Every feature is a live Boolean modifier in connector.blend; result.glb is the evaluated mesh in metres, Y up.
[D] = dimension on the drawing, [M] = not dimensioned, measured from the scaled views.
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector

P = dict(
    # body
    height=11.0,            # [D] overall, at the central block
    wing_step=0.5,          # [D] wings lie this much below the block's top
    block_w=15.0,           # [D]
    block_d=14.0,           # [D]
    overall_w=38.23,        # [D]
    overall_d=21.0,         # [D]
    wing_front=10.0,        # [M] front edge of wings from the hole axis (back = overall_d - this)
    apex_y=1.5,             # [M] side corner of wing
    front_corner_x=14.73,   # [M] top face corner, front
    back_corner_x=11.742,   # [M] top face corner, back
    side_angle=72.5,        # [D] slant of side edge against the top face
    # vertical holes
    mount_d=2.4, mount_pitch=20.0,          # [D]
    pin_d=1.0, pin_y=-5.0,                  # [D]
    window=2.0, window_r=0.5,               # [D] square through-opening
    vent_d=1.0, vent_x=1.92, vent_y=1.34,   # [D] pair behind the window (2.68 / 2)
    feed_d=0.5, feed_x=1.92, feed_y=-1.34, feed_depth=3.0,        # [D]
    seat_d=1.9, seat_x=2.10, seat_y=-1.05, seat_depth=0.25,       # [D]
    # round groove, top
    groove_di=8.16, groove_do=10.36, groove_depth=0.6,            # [D]
    groove_y=0.9,                                                 # [M]
    # underside pocket and its seal groove
    pocket_w=6.5, pocket_d=5.5, pocket_r=1.0,                     # [D]
    pocket_depth=4.5,                                             # [M]
    seal_wi=7.5, seal_di=6.5, seal_wo=8.5, seal_do=7.5, seal_r=0.25, seal_depth=0.25,  # [D]
    # M5 port, back face
    m5_bore=4.2, m5_chamfer=0.8,            # [D] M5 tap drill, 0.80x45
    m5_z=3.5,                               # [M]
    m5_depth=4.25,                          # [M] bore ends flush with the pocket wall (thread 3.70 [D])
    # four 1/4-28 UNF ports, square to the slanted faces
    port_bore=5.4,                          # [M] 1/4-28 core diameter as drawn
    port_chamfer=0.8, port_depth=6.0, channel_d=2.0,              # [D]
    port_meet_z=8.93,                       # [M] height at which the axes meet the feed hole axis
    channel_front=7.55, channel_back=8.00,  # [M] cylindrical length; the cone follows
    drill_tip=118.0,                        # [M]
    # tessellation
    seg_large=128, seg_small=64, seg_corner=16,
)
if "--" in sys.argv and sys.argv[sys.argv.index("--") + 1:]:
    over = json.load(open(sys.argv[sys.argv.index("--") + 1]))
    assert not set(over) - set(P), f"unknown parameters {set(over) - set(P)}"
    P.update(over)
p = type("Params", (), P)
OUT = os.path.dirname(os.path.abspath(__file__))
EPS = 1.0       # how far cutters stick out of the material

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.001
scene.unit_settings.length_unit = 'MILLIMETERS'
main, cutters = (bpy.data.collections.new(n) for n in ("Connector", "Cutters"))
for c in (main, cutters): scene.collection.children.link(c)

# ---------------------------------------------------------------- helpers
def add(name, verts, faces, coll, matrix=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if matrix: me.transform(matrix)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    return ob

def circle(d, n, cx=0, cy=0):
    return [(cx + d/2*math.cos(2*math.pi*i/n), cy + d/2*math.sin(2*math.pi*i/n)) for i in range(n)]

def rrect(w, d, r=0):
    if not r: return [(w/2, d/2), (-w/2, d/2), (-w/2, -d/2), (w/2, -d/2)]
    n, pts = p.seg_corner, []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = math.pi/2*(k + i/n)
            pts.append((sx*(w/2 - r) + r*math.cos(a), sy*(d/2 - r) + r*math.sin(a)))
    return pts

def prism(name, pts, z0, z1):
    n = len(pts)
    v = [(x, y, z) for z in (z0, z1) for x, y in pts]
    return add(name, v, [range(n), range(n, 2*n)] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], cutters)

def ring(name, inner, outer, z0, z1):
    """Closed ring; loops may have different vertex counts, caps are filled between them."""
    bm = bmesh.new(); caps = [[], []]
    for loop in (inner, outer):
        a, b = ([bm.verts.new((x, y, z)) for x, y in loop] for z in (z0, z1))
        for i in range(len(loop)):
            j = (i+1) % len(loop)
            bm.faces.new((a[i], a[j], b[j], b[i]))
        for cap, l in zip(caps, (a, b)):
            cap += [bm.edges.get((l[i], l[(i+1) % len(l)])) for i in range(len(l))]
    for cap in caps: bmesh.ops.triangle_fill(bm, edges=cap, use_beauty=True, use_dissolve=False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); cutters.objects.link(ob)
    return ob

def lathe(name, prof, origin, inward, n):
    """Solid of revolution: prof = [(depth, radius)...] measured from origin along inward."""
    v, rings = [], []
    for t, r in prof:
        if r == 0: rings.append([len(v)]); v.append((0, 0, t))
        else:
            rings.append(list(range(len(v), len(v)+n))); v += [(x, y, t) for x, y in circle(2*r, n)]
    f = [rings[0]] if len(rings[0]) > 1 else []
    if len(rings[-1]) > 1: f.append(rings[-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i+1) % n
            f.append((a[i], a[j], b[0]) if len(b) == 1 else (a[i], a[j], b[j], b[i]))
    m = Matrix.Translation(origin) @ Vector(inward).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return add(name, v, f, cutters, m)

# ---------------------------------------------------------------- body
zw = p.height - p.wing_step
bx, by = p.block_w/2, p.block_d/2
yf, yb = -p.wing_front, p.overall_d - p.wing_front
slant = zw/math.tan(math.radians(p.side_angle))     # sideways shift of the outer edges, top -> bottom
half = [(bx, -by), (bx, yf), (p.front_corner_x, yf), (p.overall_w/2, p.apex_y), (p.back_corner_x, yb), (bx, yb), (bx, by)]
outline = half + [(-x, y) for x, y in reversed(half)]
outer = {2, 3, 4, 9, 10, 11}
N = len(outline)
V  = [(x - math.copysign(slant, x) if i in outer else x, y, 0) for i, (x, y) in enumerate(outline)]
V += [(x, y, zw) for x, y in outline]
V += [(bx, -by, p.height), (bx, by, p.height), (-bx, by, p.height), (-bx, -by, p.height)]
A, B, C, D = range(2*N, 2*N+4)
F = [range(N), range(N, N+7), range(N+7, 2*N), (A, B, C, D)]
F += [(i, i+1, N+i+1, N+i) for i in range(N-1) if i != 6]
F += [(6, 7, N+7, C, B, N+6), (N-1, 0, N, A, D, 2*N-1), (N, N+6, B, A), (N+7, 2*N-1, D, C)]
body = add("Connector_v9", V, F, main)

# ---------------------------------------------------------------- cutters
H, S, L = p.height, p.seg_small, p.seg_large
cuts = [
    ring("top_groove", circle(p.groove_di, L, 0, p.groove_y), circle(p.groove_do, L, 0, p.groove_y), H-p.groove_depth, H+EPS),
    prism("window", rrect(p.window, p.window, p.window_r), -EPS, H+EPS),
    prism("bottom_pocket", rrect(p.pocket_w, p.pocket_d, p.pocket_r), -EPS, p.pocket_depth),
    ring("bottom_seal_groove", rrect(p.seal_wi, p.seal_di), rrect(p.seal_wo, p.seal_do, p.seal_r), -EPS, p.seal_depth),
    prism("pin_hole", circle(p.pin_d, S, 0, p.pin_y), -EPS, H+EPS),
]
k = math.tan(math.radians(45))
rb = p.m5_bore/2
cuts.append(lathe("m5_port", [(-EPS, rb+p.m5_chamfer+EPS*k), (p.m5_chamfer, rb), (p.m5_depth, rb)],
                  (0, by, p.m5_z), (0, -1, 0), L))
for s, tag in ((-1, "L"), (1, "R")):
    cuts += [
        prism(f"mount_hole_{tag}", circle(p.mount_d, S, s*p.mount_pitch/2, 0), -EPS, H+EPS),
        prism(f"vent_{tag}", circle(p.vent_d, S, s*p.vent_x, p.vent_y), p.pocket_depth-EPS, H+EPS),
        prism(f"seat_{tag}", circle(p.seat_d, S, s*p.seat_x, p.seat_y), H-p.seat_depth, H+EPS),
        prism(f"feed_{tag}", circle(p.feed_d, S, s*p.feed_x, p.feed_y), H-p.feed_depth, H+EPS),
    ]
    apex = Vector((s*p.overall_w/2, p.apex_y, zw))
    down = Vector((-s*slant, 0, -zw))
    meet = Vector((s*p.feed_x, p.feed_y, p.port_meet_z))
    for end, corner, length in (("front", (s*p.front_corner_x, yf, zw), p.channel_front),
                                ("back", (s*p.back_corner_x, yb, zw), p.channel_back)):
        n = (Vector(corner) - apex).cross(down).normalized()
        if n.x*s < 0: n = -n
        mouth = meet + n*(apex - meet).dot(n)       # foot of the axis on the slanted face
        r, rc = p.port_bore/2, p.channel_d/2
        prof = [(-EPS, r+p.port_chamfer+EPS*k), (p.port_chamfer, r), (p.port_depth, r), (p.port_depth, rc),
                (p.port_depth+length, rc), (p.port_depth+length+rc/math.tan(math.radians(p.drill_tip/2)), 0)]
        cuts.append(lathe(f"port_{end}_{tag}", prof, mouth, -n, L))
for c in cuts:
    m = body.modifiers.new(c.name, 'BOOLEAN')
    m.operation, m.solver, m.object = 'DIFFERENCE', 'EXACT', c
    c.display_type = 'WIRE'; c.hide_render = True

mat = bpy.data.materials.new("PEEK"); mat.use_nodes = True
bs = mat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.62, 0.50, 0.34, 1); bs.inputs["Roughness"].default_value = 0.5
body.data.materials.append(mat)

# ---------------------------------------------------------------- evaluate, check, export
me = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
for f in bm.faces: f.smooth = True
for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(25)
bad = sum(len(e.link_faces) != 2 for e in bm.edges)
seen, shells = set(), 0
for v in bm.verts:
    if v in seen: continue
    shells += 1; st = [v]; seen.add(v)
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w not in seen: seen.add(w); st.append(w)
print(f"CHECK faces={len(bm.faces)} non-manifold edges={bad} shells={shells} volume={bm.calc_volume():.2f} mm3")
bm.to_mesh(me); bm.free()
me.transform(Matrix.Scale(0.001, 4))

cutters.hide_viewport = False
layer = bpy.context.view_layer.layer_collection.children["Cutters"]; layer.hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "connector.blend"))

out = bpy.data.objects.new("Connector_v9_export", me); scene.collection.objects.link(out)
me.name = "Connector_v9"; body.name = "Connector_v9_live"; out.name = "Connector_v9"
bpy.ops.object.select_all(action='DESELECT'); out.select_set(True); bpy.context.view_layer.objects.active = out
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "result.glb"), export_format='GLB', use_selection=True, export_yup=True)
