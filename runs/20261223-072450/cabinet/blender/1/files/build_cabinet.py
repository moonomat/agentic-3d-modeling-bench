"""Parametric drawer cabinet.  Run:  blender -b --factory-startup -P build_cabinet.py
Edit P (millimetres) and re-run; everything else is derived.
Writes result.glb (metres, Y up, front +Z) and cabinet.blend (live modifiers).
Blender axes: X = width, -Y = front, Z = up.  Origin = centre of footprint, on the floor."""
import bpy, bmesh, os
from mathutils import Matrix

P = dict(
    width=800, height=700, depth=400,   # frame, outside
    board=18,                           # panel / divider / backboard thickness
    rebate_w=5, rebate_d=7.5,           # groove round the front opening: width on board edge, depth
    back_recess=18,                     # backboard set in from the rear edge
    columns=2, rows=4,                  # drawer grid
    front_w=379, front_h=166, front_t=2, front_r=9,
    front_inset=0,                      # 0 = flush with front edge of the frame
    corner_segments=16,
)
OUT = os.path.dirname(os.path.abspath(__file__))
MM = 0.001
W, H, D, T = P['width'], P['height'], P['depth'], P['board']
RW, RD = P['rebate_w'], P['rebate_d']
OVER = 20                               # cutter overshoot, avoids coplanar booleans
YF, YB = -D/2, D/2                      # front / rear planes
TONGUE = T - 2*RW                       # divider width left at the front edge (8)
LIP = T - RW                            # frame edge width left at the front (13)
NC, NR = P['columns'], P['rows']

# clear bay between boards, and rebated opening the fronts sit in
bay_w = (W - 2*T - (NC-1)*T) / NC
open_w, open_h = bay_w + 2*RW, H - 2*LIP
bays = [-W/2 + T + i*(bay_w + T) for i in range(NC)]          # left x of each bay
gap_x = (open_w - P['front_w']) / 2
gap_z = (open_h - NR*P['front_h']) / (NR + 1)
assert gap_x >= 0 and gap_z >= 0, 'drawer fronts do not fit the opening'
assert P['front_t'] + P['front_inset'] <= RD, 'fronts deeper than the groove'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.length_unit = 'MILLIMETERS'
for k, v in P.items(): sc[k] = v

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
FRAME, FRONTS, CUT = coll('Frame'), coll('Drawer fronts'), coll('Cutters')

def mat(name, rgb, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    return m
M_FRAME, M_FRONT = mat('Frame board', (.62, .45, .28), .6), mat('Drawer front', (.85, .84, .80), .45)

def mesh_obj(name, verts, faces, col, m=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([[c*MM for c in v] for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    if len(faces) > 1: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

def prism(name, xz, y0, y1, col, m=None):
    """Extrude an XZ outline along the depth."""
    n = len(xz)
    v = [(x, y0, z) for x, z in xz] + [(x, y1, z) for x, z in xz]
    f = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    return mesh_obj(name, v, f, col, m)

def rect(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

# ---- front grooves: one cutter per bay, shared by every board it touches ----
cutters = []
for i, x in enumerate(bays):
    c = prism(f'Cut groove {i+1}', rect(x-RW, x+bay_w+RW, LIP, H-LIP), YF-OVER, YF+RD, CUT)
    c.display_type = 'WIRE'; c.hide_render = True
    cutters.append(c)

def groove(o, idx):
    for i in idx:
        md = o.modifiers.new(f'Front groove {i+1}', 'BOOLEAN')
        md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = cutters[i]

# ---- frame: four mitred boards ----
L, R = -W/2, W/2
for name, xz, idx in (
    ('Top side',    [(L, H), (R, H), (R-T, H-T), (L+T, H-T)], range(NC)),
    ('Bottom side', [(L, 0), (R, 0), (R-T, T), (L+T, T)],     range(NC)),
    ('Left side',   [(L, 0), (L, H), (L+T, H-T), (L+T, T)],   [0]),
    ('Right side',  [(R, 0), (R, H), (R-T, H-T), (R-T, T)],   [NC-1])):
    groove(prism(name, xz, YF, YB, FRAME, M_FRAME), idx)

back_front = YB - P['back_recess'] - T
prism('Backboard', rect(L+T, R-T, T, H-T), back_front, back_front+T, FRAME, M_FRAME)
for i in range(NC-1):
    x = bays[i] + bay_w
    groove(prism('Divider' if NC == 2 else f'Divider {i+1}', rect(x, x+T, T, H-T),
                 YF, back_front, FRAME, M_FRAME), [i, i+1])

# ---- drawer fronts: one shared outline + live corner radius and thickness ----
fw, fh = P['front_w'], P['front_h']
face = None
for c in range(NC):
    for r in range(NR):
        name = f'Drawer front {"LR"[c] if NC == 2 else c+1}{r+1}'     # row 1 = top
        if face is None:
            o = mesh_obj(name, [(-fw/2, 0, -fh/2), (fw/2, 0, -fh/2), (fw/2, 0, fh/2), (-fw/2, 0, fh/2)],
                         [(0, 1, 2, 3)], FRONTS, M_FRONT)
            face = o.data; face.name = 'Drawer front'
        else:
            o = bpy.data.objects.new(name, face); FRONTS.objects.link(o)
        o.location = [v*MM for v in (bays[c] + bay_w/2, YF + P['front_inset'],
                                     H - LIP - gap_z - fh/2 - r*(fh + gap_z))]
        b = o.modifiers.new('Corner radius', 'BEVEL')
        b.affect = 'VERTICES'; b.limit_method = 'NONE'; b.width = P['front_r']*MM; b.segments = P['corner_segments']
        s = o.modifiers.new('Thickness', 'SOLIDIFY')
        s.thickness = P['front_t']*MM; s.offset = -1            # grows into the cabinet

CUT.hide_render = True
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'cabinet.blend'))

# ---- bake modifiers into an export scene, check, write GLB ----
dg = bpy.context.evaluated_depsgraph_get()
ex = coll('Export'); bpy.ops.object.select_all(action='DESELECT')
for o in list(FRAME.objects) + list(FRONTS.objects):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts, edges=bm.edges)
    bad = sum(not e.is_manifold for e in bm.edges); vol = bm.calc_volume(signed=True)
    bm.to_mesh(me); bm.free()
    assert bad == 0 and vol > 0, (o.name, bad, vol)
    me.shade_smooth(); me.set_sharp_from_angle(angle=0.6)
    n = bpy.data.objects.new('tmp', me); ex.objects.link(n); n.matrix_world = o.matrix_world
    nm = o.name; o.name = nm + ' src'; n.name = nm
    if o.data.name == nm: o.data.name = nm + ' src'
    me.name = nm
    n.select_set(True)
    bb = [n.matrix_world @ v.co / MM for v in me.vertices]
    print(f'{nm:16s}', ' '.join(f'{a}[{min(v[i] for v in bb):.2f} {max(v[i] for v in bb):.2f}]' for i, a in enumerate('XYZ')),
          f'vol {vol*1e9:.0f} mm3')
print('gaps x/z', gap_x, gap_z)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB',
                          use_selection=True, export_yup=True, export_apply=False)
