"""Parametric model of 'Connector_v9-PEEK-EPDM'.   blender -b -P build_connector.py
Units mm. X = right, Y = back, Z = up in the top view (glTF export turns this into Y-up, front = +Z).
Change PARAMS and re-run, or edit the live cutters/Boolean modifiers in connector.blend."""
import bpy, bmesh, os
from math import sin, cos, tan, atan, atan2, radians, degrees, pi
from mathutils import Vector

P = dict(
    # body
    total_height=11.0, pad_step=0.5,            # centre block stands 0.5 above the wings
    total_width=38.23, block_width=15.0, block_depth=14.0,
    y_front=-10.0, y_back=11.0,                 # 21 overall
    hip_y=1.5, front_corner_x=14.73, rear_corner_x=11.75,   # scaled from drawing, checked against 7.87/8.39
    side_angle=72.5,
    # plain holes
    mount_d=2.4, mount_pitch=20.0, vent_d=1.0, vent_y=-5.0,
    window=2.0, window_r=0.5,
    pin_d=1.0, port_d=0.5, port_x=1.92, port_pitch_y=2.68, port_depth=3.0,
    seat_d=1.9, seat_x=2.10, seat_y=-1.05, seat_depth=0.25,
    # O-ring groove (top)
    ring_di=8.16, ring_do=10.36, ring_y=0.90, ring_depth=0.60,
    # bottom pocket + rectangular groove
    pocket=(6.5, 5.5), pocket_r=1.0, pocket_depth=4.5,
    groove_in=(7.5, 6.5), groove_out=(8.5, 7.5), groove_r=0.25, groove_depth=0.25,
    # M5 port in the back face
    m5_core=4.2, m5_z=3.5, m5_chamfer=0.8,
    # four 1/4-28 UNF side ports (axis normal to face, drill tip on the port axis)
    unf_core=5.41, unf_depth=6.0, unf_chamfer=0.8,
    bore_d=2.0, bore_tip_angle=118.0, bore_tip_z=8.5,
    seg=96, eps=0.5,
)
p = type('P', (), P)
OUT = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'
cutters = bpy.data.collections.new('Cutters'); sc.collection.children.link(cutters)

def obj(name, verts, faces, coll=cutters):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    if coll is cutters: o.display_type = 'WIRE'; o.hide_render = True
    return o

def prism(name, outline, z0, z1):
    n = len(outline)
    return obj(name, [(x, y, z) for z in (z0, z1) for x, y in outline],
               [tuple(range(n)), tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])

def rrect(w, h, r, cx=0, cy=0, k=12):
    return [(cx+sx*(w/2-r)+r*cos(a+j*pi/2/k), cy+sy*(h/2-r)+r*sin(a+j*pi/2/k))
            for sx, sy, a in ((1, 1, 0), (-1, 1, pi/2), (-1, -1, pi), (1, -1, 3*pi/2)) for j in range(k+1)]

def lathe(name, profile, origin, axis, seg=None, closed=False):
    """Revolve (r, t) profile round axis through origin; r=0 gives a pole; closed=True gives a ring."""
    seg = seg or p.seg; a = Vector(axis).normalized(); o = Vector(origin)
    u = a.cross(Vector((0, 0, 1)) if abs(a.z) < .9 else Vector((1, 0, 0))).normalized(); w = a.cross(u)
    V, rings = [], []
    for r, t in profile:
        if r == 0: rings.append([len(V)]); V.append(o+a*t); continue
        rings.append(list(range(len(V), len(V)+seg)))
        V += [o+a*t+(u*cos(2*pi*i/seg)+w*sin(2*pi*i/seg))*r for i in range(seg)]
    F = []
    for A, B in zip(rings, rings[1:]+(rings[:1] if closed else [])):
        for i in range(seg):
            j = (i+1) % seg
            F.append((A[0], B[i], B[j]) if len(A) == 1 else (A[i], A[j], B[0]) if len(B) == 1 else (A[i], A[j], B[j], B[i]))
    if not closed: F += [tuple(R) for R in (rings[0], rings[-1]) if len(R) > 1]
    return obj(name, V, F)

def cyl(name, d, x, y, z0, z1, seg=None):
    return lathe(name, [(d/2, z0), (d/2, z1)], (x, y, 0), (0, 0, 1), seg)

# ---------------------------------------------------------------- body
H, zw, e = p.total_height, p.total_height-p.pad_step, p.eps
hx, bx, by = p.total_width/2, p.block_width/2, p.block_depth/2
shift = zw/tan(radians(p.side_angle))          # drawing: outline slides along X towards the bottom
R = [(bx, -by), (bx, p.y_front), (p.front_corner_x, p.y_front), (hx, p.hip_y), (p.rear_corner_x, p.y_back), (bx, p.y_back), (bx, by)]
top = R+[(-x, y) for x, y in reversed(R)]
bot = [(x-(shift if x > bx else -shift if x < -bx else 0), y) for x, y in top]
pad = [0, 6, 7, 13]; n = 14
V = [(*q, 0) for q in bot]+[(*q, zw) for q in top]+[(*top[i], H) for i in pad]
F = [tuple(range(n)), tuple(range(n, n+7)), tuple(range(n+7, 2*n)), (28, 29, 30, 31)]
F += [(i, i+1, n+i+1, n+i) for i in range(n-1) if i != 6]
F += [(6, 7, n+7, 30, 29, n+6), (13, 0, n, 28, 31, n+13), (n, n+6, 29, 28), (n+7, n+13, 31, 30)]
body = obj('Connector', V, F, sc.collection)

# ---------------------------------------------------------------- cutters
prism('window', rrect(p.window, p.window, p.window_r), p.pocket_depth-e, H+e)
prism('pocket', rrect(*p.pocket, p.pocket_r), -e, p.pocket_depth)
inner = prism('groove_island', [(sx*p.groove_in[0]/2, sy*p.groove_in[1]/2) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))], -2*e, 2*e)
g = prism('groove_bottom', rrect(*p.groove_out, p.groove_r, k=8), -e, p.groove_depth)
m = g.modifiers.new('island', 'BOOLEAN'); m.object = inner; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
ri, ro = p.ring_di/2, p.ring_do/2
lathe('oring_groove', [(ri, H-p.ring_depth), (ro, H-p.ring_depth), (ro, H+e), (ri, H+e)], (0, p.ring_y, 0), (0, 0, 1), 128, True)
cyl('vent', p.vent_d, 0, p.vent_y, -e, H+e, 48)
rc = p.m5_core/2; y0 = p.pocket[1]/2; L = by-y0
lathe('m5_port', [(rc, 0), (rc, L-p.m5_chamfer), (rc+p.m5_chamfer+e, L+e)], (0, y0, p.m5_z), (0, 1, 0))

hy = p.port_pitch_y/2
tip = Vector((p.port_x, -hy, p.bore_tip_z))
for s, side in ((1, 'R'), (-1, 'L')):
    cyl('mount_'+side, p.mount_d, s*p.mount_pitch/2, 0, -e, H+e, 64)
    cyl('pin_'+side, p.pin_d, s*p.port_x, hy, p.pocket_depth-e, H+e, 48)
    cyl('seat_'+side, p.seat_d, s*p.seat_x, p.seat_y, H-p.seat_depth, H+e, 64)
    cyl('port_'+side, p.port_d, s*p.port_x, -hy, H-p.port_depth, H+e, 32)
    for nm, cx, cy in (('front', p.front_corner_x, p.y_front), ('rear', p.rear_corner_x, p.y_back)):
        a, b, c = Vector((hx, p.hip_y, zw)), Vector((cx, cy, zw)), Vector((hx-shift, p.hip_y, 0))
        nrm = (b-a).cross(c-a).normalized()
        if nrm.x < 0: nrm = -nrm
        D = (a-tip).dot(nrm)                    # tip -> face, along the axis
        rb, rs, ch = p.bore_d/2, p.unf_core/2, p.unf_chamfer
        print(f'{nm}_{side}: bore length {D-p.unf_depth:.3f} (drawing {"7.87" if nm=="front" else "8.39"}), tilt {degrees(atan(-nrm.z/nrm.xy.length)):.2f}')
        lathe(f'unf_{nm}_{side}', [(0, 0), (rb, rb/tan(radians(p.bore_tip_angle/2))), (rb, D-p.unf_depth), (rs, D-p.unf_depth),
              (rs, D-ch), (rs+ch+e, D+e)], (s*tip.x, tip.y, tip.z), (s*nrm.x, nrm.y, nrm.z))

for c in cutters.objects:
    if c is inner: continue
    m = body.modifiers.new(c.name, 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'

mat = bpy.data.materials.new('PEEK'); mat.use_nodes = True
b = mat.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.52, 0.40, 0.25, 1); b.inputs['Roughness'].default_value = 0.45
body.data.materials.append(mat)
cutters.hide_render = True
bpy.context.view_layer.update()

# ---------------------------------------------------------------- bake in metres + export
me = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
print('non-manifold edges', sum(not q.is_manifold for q in bm.edges), 'volume mm3', round(bm.calc_volume(), 2), 'faces', len(bm.faces))
bmesh.ops.scale(bm, vec=(.001,)*3, verts=bm.verts)
bm.to_mesh(me); bm.free()
me.materials.clear(); me.materials.append(mat)
for q in me.polygons: q.material_index = 0
me.shade_smooth(); me.set_sharp_from_angle(angle=radians(25))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'connector.blend'))
res = bpy.data.objects.new('Connector_v9', me); sc.collection.objects.link(res)
res.select_set(True); bpy.context.view_layer.objects.active = res
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=False)
