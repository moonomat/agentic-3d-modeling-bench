"""Parametric Connector_v9 (PEEK).  Run:  blender -b --factory-startup -P build_connector.py
All dimensions in mm.  Plan axes: X right, Y back (front = -Y), Z up, Z=0 on the
underside; X=Y=0 is the centre of the 2x2 window.  Every feature is a live Boolean
modifier in connector.blend; result.glb is the evaluated mesh in metres, Y up.
(m) = not dimensioned on the sheet, measured from the views."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

P = dict(
    # body
    height=11.0, wing_step=0.5, tip_width=38.23, web_width=15.0, web_depth=14.0,
    back_y=11.0, front_y=-10.0,            # 21 overall
    tip_y=1.5, back_corner_x=11.75, front_corner_x=14.74,   # (m)
    face_angle=72.5,                       # side faces to horizontal, in the XZ plane
    # top face
    ring_od=10.36, ring_id=8.16, ring_depth=0.6, ring_y=0.90,       # ring_y (m)
    window=2.0, window_r=0.5,
    via_d=1.0, via_x=1.92, via_y=1.34,                  # 2.68 / 2
    spot_d=1.9, spot_x=2.10, spot_y=-1.05, spot_depth=0.25,
    jet_d=0.5, jet_x=1.92, jet_y=-1.34, jet_depth=3.0,
    # through holes
    mount_d=2.4, mount_pitch=20.0, pin_d=1.0, pin_y=-5.0,
    # underside
    pocket_x=6.5, pocket_y=5.5, pocket_r=1.0, pocket_depth=4.5,     # depth (m)
    seal_ox=8.5, seal_oy=7.5, seal_r=0.25, seal_ix=7.5, seal_iy=6.5, seal_depth=0.25,
    # M5 port in the back of the web, runs into the pocket
    m5_drill=4.2, m5_z=3.5, m5_chamfer=0.8,             # m5_z (m)
    # four 1/4-28 UNF ports, square to the inclined faces
    unf_drill=5.41, unf_depth=6.0, unf_chamfer=0.8, channel_d=2.0,
    channel_meet_depth=2.07,               # (m) axes cross on the jet axis, below the top
    channel_back=8.0, channel_front=7.5,   # (m) full bore beyond port floor
    drill_point=118.0,
    seg=128, eps=0.5,
)
globals().update(P)
H = height
OUT = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system, sc.unit_settings.scale_length = 'METRIC', 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'
cutters = bpy.data.collections.new("Cutters"); sc.collection.children.link(cutters)

def obj(name, verts, faces, coll):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    return o

# ---------- body: drafted H plate with raised web ----------
def make_body():
    w, d, t = web_width/2, web_depth/2, tip_width/2
    draft = (H - wing_step) / math.tan(math.radians(face_angle))
    half = [(w,-d,0),(w,front_y,0),(front_corner_x,front_y,1),(t,tip_y,1),
            (back_corner_x,back_y,1),(w,back_y,0),(w,d,0)]
    ring = half + [(-x,y,k) for x,y,k in reversed(half)]          # 14 points, CCW
    sg = lambda x: math.copysign(1, x)
    V = [(x - sg(x)*k*draft, y, 0) for x,y,k in ring]
    V += [(x, y, H - wing_step) for x,y,k in ring]
    V += [(w,-d,H),(w,d,H),(-w,d,H),(-w,-d,H)]                    # 28..31
    n = 14
    F = [list(range(n))]
    for i in range(n):
        j = (i+1) % n
        if i == 6:    F.append([6,7,n+7,30,29,n+6])               # web back
        elif i == 13: F.append([13,0,n+0,28,31,n+13])             # web front
        else:         F.append([i,j,n+j,n+i])
    F += [[n+i for i in range(7)], [n+i for i in range(7,14)],
          [n+0,n+6,29,28], [n+7,n+13,31,30], [28,29,30,31]]
    return obj("Connector_parametric", V, F, sc.collection)

# ---------- cutter primitives ----------
def revolve(name, profile, origin, axis):
    """profile = [(distance along axis, radius)...]; r=0 allowed at the last point."""
    q = Vector(axis).normalized().to_track_quat('Z', 'Y').to_matrix()
    o0 = Vector(origin); V=[]; F=[]; rings=[]
    for s, r in profile:
        if r == 0: rings.append([len(V)]); V.append(o0 + q @ Vector((0,0,s))); continue
        rings.append(list(range(len(V), len(V)+seg)))
        V += [o0 + q @ Vector((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), s))
              for i in range(seg)]
    F.append(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i+1) % seg
            F.append([a[i],a[j],b[0]] if len(b)==1 else [a[i],a[j],b[j],b[i]])
    if len(rings[-1]) > 1: F.append(rings[-1])
    return obj(name, V, F, cutters)

def drill(name, x, y, d, z0, z1):
    return revolve(name, [(0,d/2),(z1-z0,d/2)], (x,y,z0), (0,0,1))

def rrect(sx, sy, r, n=16):
    if r == 0: return [(sx/2,-sy/2),(sx/2,sy/2),(-sx/2,sy/2),(-sx/2,-sy/2)]
    return [(cx+r*math.cos(math.radians(a0+90*i/n)), cy+r*math.sin(math.radians(a0+90*i/n)))
            for cx,cy,a0 in ((sx/2-r,-sy/2+r,-90),(sx/2-r,sy/2-r,0),(-sx/2+r,sy/2-r,90),(-sx/2+r,-sy/2+r,180))
            for i in range(n+1)]

def prism(name, loop, z0, z1):
    n = len(loop)
    V = [(x,y,z0) for x,y in loop] + [(x,y,z1) for x,y in loop]
    return obj(name, V, [list(range(n)), list(range(n,2*n))] +
               [[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)], cutters)

def boolean(target, tool, op='DIFFERENCE'):
    m = target.modifiers.new(tool.name, 'BOOLEAN')
    m.object, m.operation, m.solver = tool, op, 'EXACT'
    tool.display_type = 'WIRE'; tool.hide_render = True

def port(ch, drill_d, floor):
    """countersunk bore profile starting outside the face, up to the floor"""
    r = drill_d/2
    return [(-eps, r+ch+eps), (ch, r), (floor, r)]

# ---------- build ----------
body = make_body()

ring = drill("RingGroove", 0, ring_y, ring_od, H-ring_depth, H+eps)
core = drill("RingGroove_core", 0, ring_y, ring_id, H-ring_depth-eps, H+2*eps)
boolean(ring, core); boolean(body, ring)
seal = prism("SealGroove", rrect(seal_ox,seal_oy,seal_r), -eps, seal_depth)
score = prism("SealGroove_core", rrect(seal_ix,seal_iy,0), -2*eps, seal_depth+eps)
boolean(seal, score); boolean(body, seal)

boolean(body, prism("Pocket", rrect(pocket_x,pocket_y,pocket_r), -eps, pocket_depth))
boolean(body, prism("Window", rrect(window,window,window_r), pocket_depth-eps, H+eps))
boolean(body, drill("Pin", 0, pin_y, pin_d, -eps, H+eps))
m5_len = web_depth/2 - pocket_y/2                      # ends on the pocket wall
boolean(body, revolve("M5_port", port(m5_chamfer, m5_drill, m5_len), (0,web_depth/2,m5_z), (0,-1,0)))

slope = 1/math.tan(math.radians(face_angle))
def face_frame(s, corner):
    """tip point on the wing top and outward normal of an inclined side face"""
    tip = Vector((s*tip_width/2, tip_y, H-wing_step))
    e = Vector((s*corner[0], corner[1], H-wing_step)) - tip
    n = Vector((abs(e.y), s*abs(e.x)*math.copysign(1,corner[1]), 0)).normalized()
    n = Vector((s*n.x, s*n.y, -n.x*slope)).normalized()
    assert abs(n.dot(e)) < 1e-6
    return tip, n

for s, tag in ((1,"R"), (-1,"L")):
    boolean(body, drill("Mount_"+tag, s*mount_pitch/2, 0, mount_d, -eps, H+eps))
    boolean(body, drill("Via_"+tag, s*via_x, via_y, via_d, pocket_depth-eps, H+eps))
    boolean(body, drill("Spot_"+tag, s*spot_x, spot_y, spot_d, H-spot_depth, H+eps))
    boolean(body, drill("Jet_"+tag, s*jet_x, jet_y, jet_d, H-jet_depth, H+eps/2))
    meet = Vector((s*jet_x, jet_y, H-channel_meet_depth))
    for end, corner, bore in (("back",(back_corner_x,back_y),channel_back),
                              ("front",(front_corner_x,front_y),channel_front)):
        tip, n = face_frame(s, corner)
        dist = (tip-meet).dot(n)
        c = meet + n*dist                              # port centre on the face
        rc = channel_d/2; cone = rc/math.tan(math.radians(drill_point/2))
        prof = port(unf_chamfer, unf_drill, unf_depth) + [
            (unf_depth, rc), (unf_depth+bore, rc), (unf_depth+bore+cone, 0)]
        boolean(body, revolve(f"UNF_{end}_{tag}", prof, c, -n))
        print(f"UNF_{end}_{tag}: centre {tuple(round(v,3) for v in c)} face->crossing {dist:.3f}")

# ---------- evaluate, scale to metres, export ----------
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), depsgraph=dg)
me.name = "Connector"
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
print("CHECK nonmanifold", sum(not e.is_manifold for e in bm.edges), "volume mm3", round(bm.calc_volume(),3),
      "verts", len(bm.verts), "bbox", [(round(min(v.co[i] for v in bm.verts),3), round(max(v.co[i] for v in bm.verts),3)) for i in range(3)])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.transform(Matrix.Scale(0.001, 4))
bm.to_mesh(me); bm.free()
mat = bpy.data.materials.new("PEEK"); mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.55,0.42,0.27,1); b.inputs["Roughness"].default_value = 0.5
me.materials.clear(); me.materials.append(mat)
body.data.materials.append(mat)
me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
me.set_sharp_from_angle(angle=math.radians(25))
fin = bpy.data.objects.new("Connector", me); sc.collection.objects.link(fin)
for o in sc.objects: o.select_set(False)
fin.select_set(True); bpy.context.view_layer.objects.active = fin
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"result.glb"), export_format='GLB',
                          use_selection=True, export_yup=True, export_apply=True)
bpy.data.objects.remove(fin)
cutters.hide_render = True
for o in cutters.objects: o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"connector.blend"))
