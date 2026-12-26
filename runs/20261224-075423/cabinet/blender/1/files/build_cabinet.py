"""Parametric 8-drawer cabinet. Run:
    blender -b -P build_cabinet.py [-- name=value ...]      e.g. -- width=900 rows=5
Writes result.glb (metres, Y up, front = +Z) and cabinet.blend (modifiers still live).
Blender axes while modelling: X right, Z up, front = -Y; origin = centre of footprint on the floor.
"""
import bpy, os, sys

# ---------------------------------------------------------------- dimensions (mm)
P = dict(
    width=800.0, height=700.0, depth=400.0,  # outer frame
    board=18.0,            # frame / divider thickness
    back_board=18.0,       # backboard thickness
    back_recess=18.0,      # backboard set in from the rear edge (400 - 364 - 18)
    groove_depth=5.0,      # rebate cut into each board face
    groove_width=7.5,      # rebate measured back from the front edge
    front_w=379.0, front_h=166.0, front_t=2.0, front_r=9.0,
    rows=4,
    arc_segments=16,
)
for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []):
    k, v = a.split("=")
    if k not in P:
        sys.exit(f"unknown parameter {k}")
    P[k] = type(P[k])(v)
globals().update(P)

# ---------------------------------------------------------------- derived
W2, D2 = width / 2, depth / 2
divider_depth = depth - back_recess - back_board            # 364
inner_w, inner_h = width - 2 * board, height - 2 * board    # 764 x 664
tongue = board - 2 * groove_depth                           # 8 (divider tongue and top/bottom tab)
bay_x0, bay_x1 = tongue / 2, W2 - board + groove_depth      # drawer bay, right column
bay_z0, bay_z1 = board - groove_depth, height - board + groove_depth
gap_x = (bay_x1 - bay_x0 - front_w) / 2                     # 2
gap_z = (bay_z1 - bay_z0 - rows * front_h) / (rows + 1)     # 2
assert tongue > 0 and divider_depth > groove_width >= front_t
assert gap_x >= 0 and gap_z >= 0, f"drawer fronts do not fit: gaps {gap_x}, {gap_z}"
OVER = 10.0                                                 # cutter overshoot

# ---------------------------------------------------------------- helpers
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
def collection(name):
    c = bpy.data.collections.new(name); scene.collection.children.link(c); return c
cabinet, cutters = collection("Cabinet"), collection("Cutters")

def material(name, rgb, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m
WOOD = material("Wood", (0.62, 0.43, 0.25), 0.6)
FRONT = material("Drawer front", (0.80, 0.79, 0.76), 0.45)

def add(name, verts, faces, coll, mat=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([[c / 1000 for c in v] for v in verts], [], faces)
    if mat: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    ob.location = [c / 1000 for c in loc]
    return ob

def prism(name, xz, y0, y1, coll=cabinet, mat=WOOD):
    """Extrude an XZ polygon (counter-clockwise seen from the front) from y0 to y1."""
    n = len(xz)
    v = [(x, y0, z) for x, z in xz] + [(x, y1, z) for x, z in xz]
    f = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    f += [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    return add(name, v, f, coll, mat)

def box(name, x0, x1, y0, y1, z0, z1, **kw):
    return prism(name, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, **kw)

def rebate(ob, tag, x0, x1, z0, z1):
    """Cut a front-edge rebate, groove_width deep in Y, as a live boolean."""
    c = box(f"cut {ob.name} {tag}", x0, x1, -D2 - OVER, -D2 + groove_width, z0, z1, coll=cutters, mat=None)
    c.display_type = "WIRE"; c.hide_render = True
    m = ob.modifiers.new(f"Rebate {tag}", "BOOLEAN")
    m.operation, m.solver, m.object = "DIFFERENCE", "EXACT", c

# ---------------------------------------------------------------- frame (45 deg mitred boards)
H, b, g, t2 = height, board, groove_depth, tongue / 2
bottom = prism("Bottom side", [(-W2, 0), (W2, 0), (W2 - b, b), (-W2 + b, b)], -D2, D2)
top = prism("Top side", [(-W2 + b, H - b), (W2 - b, H - b), (W2, H), (-W2, H)], -D2, D2)
left = prism("Left side", [(-W2, 0), (-W2 + b, b), (-W2 + b, H - b), (-W2, H)], -D2, D2)
right = prism("Right side", [(W2, 0), (W2, H), (W2 - b, H - b), (W2 - b, b)], -D2, D2)

# top/bottom rebates stop either side of the central tab
for ob, z0, z1 in ((bottom, b - g, b + OVER), (top, H - b - OVER, H - b + g)):
    rebate(ob, "L", -W2 - OVER, -t2, z0, z1)
    rebate(ob, "R", t2, W2 + OVER, z0, z1)
rebate(left, "front", -W2 + b - g, -W2 + b + OVER, -OVER, H + OVER)
rebate(right, "front", W2 - b - OVER, W2 - b + g, -OVER, H + OVER)

divider = box("Divider", -b / 2, b / 2, -D2, -D2 + divider_depth, b, H - b)
rebate(divider, "L", -b / 2 - OVER, -t2, b - OVER, H - b + OVER)
rebate(divider, "R", t2, b / 2 + OVER, b - OVER, H - b + OVER)

yb = -D2 + divider_depth
box("Backboard", -inner_w / 2, inner_w / 2, yb, yb + back_board, b, H - b)

# ---------------------------------------------------------------- drawer fronts (one shared mesh)
w, h = front_w / 2, front_h / 2
mesh = None
for row in range(rows):
    for side, s in (("L", -1), ("R", 1)):
        loc = (s * (bay_x0 + bay_x1) / 2, -D2, bay_z1 - gap_z - h - row * (front_h + gap_z))
        name = f"Drawer front {side}{row + 1}"
        if mesh is None:
            ob = add(name, [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [(0, 1, 2, 3)], cabinet, FRONT, loc)
            mesh = ob.data
        else:
            ob = bpy.data.objects.new(name, mesh); cabinet.objects.link(ob)
            ob.location = [c / 1000 for c in loc]
        r = ob.modifiers.new("Corner radius", "BEVEL")
        r.affect, r.offset_type, r.width, r.segments = "VERTICES", "OFFSET", front_r / 1000, arc_segments
        r.limit_method = "NONE"
        s_ = ob.modifiers.new("Thickness", "SOLIDIFY")
        s_.thickness, s_.offset = front_t / 1000, -1        # front face stays flush with the frame

# ---------------------------------------------------------------- output
scene.unit_settings.length_unit = "MILLIMETERS"
here = os.path.dirname(os.path.abspath(__file__))
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
for ob in cabinet.objects: ob.select_set(True)
cutters.hide_render = True
bpy.ops.export_scene.gltf(filepath=os.path.join(here, "result.glb"), export_format="GLB",
                          use_selection=True, export_apply=True, export_yup=True)
bpy.context.view_layer.layer_collection.children["Cutters"].hide_viewport = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(here, "cabinet.blend"))
print(f"gaps: x {gap_x:g} mm, z {gap_z:g} mm")
