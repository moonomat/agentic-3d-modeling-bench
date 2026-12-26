"""Parametric drawer cabinet.  Run: blender -b --factory-startup -P build_cabinet.py
Edit P (millimetres) and re-run -> result.glb + cabinet.blend (live modifiers).
Blender axes: X right, -Y front, Z up  ->  glTF: X right, +Z front, Y up."""
import bpy, bmesh, os

P = dict(
    width=800, height=700, depth=400,   # overall frame
    board=18,                           # frame board / divider thickness
    back_thickness=18, back_recess=18,  # backboard, inset from the rear edge
    rabbet_width=5, rabbet_depth=7.5,   # step cut around each front opening
    columns=2, rows=4,
    front_w=379, front_h=166, front_t=2, front_r=9, front_setback=0,
    corner_segments=24,
)
OUT = os.path.dirname(os.path.abspath(__file__))
MM = 0.001
g = type("G", (), P)
W, H, D, T = g.width, g.height, g.depth, g.board

# ---- derived -------------------------------------------------------------
YF, YB = -D / 2, D / 2                                   # front / rear planes
bay = (W - 2 * T - (g.columns - 1) * T) / g.columns      # clear bay width (373)
bays = [-W / 2 + T + i * (bay + T) for i in range(g.columns)]
open_w, open_h = bay + 2 * g.rabbet_width, H - 2 * T + 2 * g.rabbet_width
gap_x = (open_w - g.front_w) / 2                         # 2 mm
gap_z = (open_h - g.rows * g.front_h) / (g.rows + 1)     # 2 mm
assert gap_x >= 0 and gap_z >= 0, "drawer fronts do not fit the openings"
assert 2 * g.rabbet_width < T and g.front_t + g.front_setback <= g.rabbet_depth

# ---- helpers -------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.length_unit = 'MILLIMETERS'

def collection(name):
    c = bpy.data.collections.new(name); scene.collection.children.link(c); return c
MODEL, CUT = collection("Cabinet"), collection("Cutters")

def material(name, rgb, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m
WOOD, FRONT = material("Frame", (.62, .43, .25), .55), material("Drawer front", (.85, .84, .80), .45)

def prism(name, outline, y0, y1, coll=MODEL, mat=WOOD):
    """Extrude an XZ outline (mm) from y0 to y1; a flat sheet if y1 is None."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x * MM, y0 * MM, z * MM)) for x, z in outline])
    if y1 is not None:
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, (y1 - y0) * MM, 0),
                            verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); return o

def rect(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

def cut(o, cutter):
    m = o.modifiers.new(cutter.name, 'BOOLEAN')
    m.operation, m.solver, m.object = 'DIFFERENCE', 'EXACT', cutter

# ---- rabbet cutters: one per bay, shared by all boards they touch --------
rabbets = []
for i, x in enumerate(bays):
    c = prism(f"Rabbet {i+1}", rect(x - g.rabbet_width, x + bay + g.rabbet_width,
              T - g.rabbet_width, H - T + g.rabbet_width), YF - 10, YF + g.rabbet_depth, CUT, None)
    c.display_type = 'WIRE'; c.hide_render = True; rabbets.append(c)

# ---- frame: four boards mitred at 45 degrees -----------------------------
a, b = W / 2, W / 2 - T
boards = {
    "Top side":    ([(-a, H), (-b, H - T), (b, H - T), (a, H)], rabbets),
    "Bottom side": ([(-a, 0), (a, 0), (b, T), (-b, T)], rabbets),
    "Left side":   ([(-a, 0), (-b, T), (-b, H - T), (-a, H)], rabbets[:1]),
    "Right side":  ([(a, 0), (a, H), (b, H - T), (b, T)], rabbets[-1:]),
}
for name, (outline, cutters) in boards.items():
    o = prism(name, outline, YF, YB)
    for c in cutters: cut(o, c)

back_front = YB - g.back_recess - g.back_thickness
prism("Backboard", rect(-b, b, T, H - T), back_front, YB - g.back_recess)
for i in range(g.columns - 1):
    x = bays[i] + bay
    o = prism("Divider" if g.columns == 2 else f"Divider {i+1}", rect(x, x + T, T, H - T), YF, back_front)
    cut(o, rabbets[i]); cut(o, rabbets[i + 1])

# ---- drawer fronts: sheet -> rounded corners -> thickness ----------------
for c, x in enumerate(bays):
    for r in range(g.rows):
        w, h = g.front_w / 2, g.front_h / 2
        o = prism(f"Drawer front {c+1}-{r+1}", rect(-w, w, -h, h), 0, None, mat=FRONT)
        top = H - T + g.rabbet_width - gap_z - r * (g.front_h + gap_z)
        o.location = ((x + bay / 2) * MM, (YF + g.front_setback) * MM, (top - h) * MM)
        m = o.modifiers.new("Corner radius", 'BEVEL')
        m.affect, m.width, m.segments, m.limit_method = 'VERTICES', g.front_r * MM, g.corner_segments, 'NONE'
        m = o.modifiers.new("Thickness", 'SOLIDIFY')
        m.thickness, m.offset = g.front_t * MM, -1       # grows backwards from the front plane

CUT.hide_render = True
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "cabinet.blend"))
for o in MODEL.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "result.glb"), export_format='GLB',
                          export_yup=True, export_apply=True, use_selection=True)
