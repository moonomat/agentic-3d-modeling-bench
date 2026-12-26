"""Parametric 13-tooth motorcycle front sprocket.
Run:  blender -b -P build_sprocket.py [-- output.glb]
All lengths in mm, angles in degrees; the part axis is Blender Z (glTF Y).
Change values in P and re-run."""
import bpy, bmesh, sys, os
import numpy as np
from mathutils import Vector
from math import sin, cos, tan, pi, radians, sqrt, atan2, hypot, asin

P = dict(
    # --- position in the scan frame ---
    tooth_center=(0.041, 0.526), hub_center=(-0.004, 0.498), hole_center=(0.228, 0.478),
    z_bottom=0.003,
    # --- plate / hub (revolved blank) ---
    plate_thickness=5.837, hub_top=8.809, hub_radius=16.994, hub_edge_r=0.15, hub_fillet=1.0,
    bore_chamfer_r=13.12, bore_chamfer_angle=19.7,
    # --- tooth side bevel (arc) ---
    bevel_start_r=29.85, bevel_start_slope=0.065, bevel_arc_r=16.2,
    # --- teeth ---
    teeth=13, tooth_phase=7.674, tip_radius=35.805, tip_corner_r=0.477,
    pitch_radius=33.632, root_arc_r=5.481, root_arc_angle=58.16,
    flank_concave_r=29.13, flank_concave_angle=4.69, flank_convex_r=9.06,
    edge_break=0.12,
    # --- root scallops (spherical dishes on both faces) ---
    scallop_center_r=28.965, scallop_sphere_r=5.29, scallop_depth=1.14,
    scallop_phase_bottom=0.21, scallop_phase_top=-0.19,
    # --- lightening holes ---
    holes=8, hole_circle_r=21.04, hole_phase=32.52, hole_radius=2.502,
    hole_chamfer_r=2.97, hole_chamfer_depth=0.25,
    # --- internal spline ---
    splines=15, spline_phase=1.97, spline_major_r=12.528, spline_minor_r=11.028,
    spline_flank_mid=5.712, spline_flank_angle=29.4, spline_root_fillet=0.335, spline_tip_fillet=0.783,
    # --- tessellation ---
    seg_blank=416, seg_scallop=72, seg_hole=64,
    # --- finish: satin steel, procedural grain ---
    tile_mm=14.0, tex_px=1024,
    face_color=(0.60, 0.60, 0.61), face_rough=0.40, face_grain_um=1.6,
    cut_color=(0.53, 0.53, 0.54), cut_rough=0.47, cut_grain_um=3.0,
)
G = type('G', (), P)
Z0, Z1 = G.z_bottom, G.z_bottom + G.plate_thickness

# ---------------------------------------------------------------- 2D sketches
def arc(c, r, a0, a1, n):
    return [(c[0]+r*cos(a0+(a1-a0)*i/n), c[1]+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]

def mirror_pattern(half, n, phase, center):
    """half: points at increasing angle 0..pi/n (sector centre -> sector edge). Returns the full closed loop."""
    unit = [(x, -y) for x, y in half[::-1]] + half
    pts = []
    for k in range(n):
        a = radians(phase)+2*pi*k/n
        for x, y in unit:
            q = (center[0]+x*cos(a)-y*sin(a), center[1]+x*sin(a)+y*cos(a))
            if not pts or hypot(q[0]-pts[-1][0], q[1]-pts[-1][1]) > 1e-4: pts.append(q)
    if hypot(pts[0][0]-pts[-1][0], pts[0][1]-pts[-1][1]) < 1e-4: pts.pop()
    return pts

def tooth_outline():
    """root arc -> concave flank arc -> convex flank arc -> tip corner fillet -> tip circle (all tangent)"""
    g = pi/G.teeth
    C0 = (G.pitch_radius*cos(g), G.pitch_radius*sin(g))
    r0, r1, r2, rf, Rt = G.root_arc_r, G.flank_concave_r, G.flank_convex_r, G.tip_corner_r, G.tip_radius
    t0 = g+pi; t1 = t0+radians(G.root_arc_angle); t2 = t1+radians(G.flank_concave_angle)
    c1 = (C0[0]+(r0-r1)*cos(t1), C0[1]+(r0-r1)*sin(t1))
    c2 = (c1[0]+(r1+r2)*cos(t2), c1[1]+(r1+r2)*sin(t2))
    d = hypot(*c2); R1, R2 = Rt-rf, r2-rf
    x = (R1*R1-R2*R2+d*d)/(2*d); h = sqrt(R1*R1-x*x); e = (c2[0]/d, c2[1]/d)
    f = (e[0]*x-e[1]*h, e[1]*x+e[0]*h)
    t20 = t2+pi; t3 = atan2(f[1]-c2[1], f[0]-c2[0])
    t3 = t20+((t3-t20+pi) % (2*pi)-pi)
    t4 = atan2(f[1], f[0]); t4 += 2*pi*round((t3-t4)/(2*pi))
    pts = (arc(C0, r0, t0, t1, 18) + arc(c1, r1, t1, t2, 6)[1:] + arc(c2, r2, t20, t3, 9)[1:]
           + arc(f, rf, t3, t4, 8)[1:] + arc((0, 0), Rt, t4-2*pi*round(t4/(2*pi)), 0, 3)[1:])
    return mirror_pattern(pts[::-1], G.teeth, G.tooth_phase, G.tooth_center)

def spline_outline():
    Ro, Ri, rb, rt = G.spline_major_r, G.spline_minor_r, G.spline_root_fillet, G.spline_tip_fillet
    w, al = radians(G.spline_flank_mid), radians(G.spline_flank_angle)
    Rm = (Ro+Ri)/2; M = np.array([Rm*cos(w), Rm*sin(w)])
    u = np.array([-cos(al), sin(al)]); n = np.array([sin(al), cos(al)])
    def on_line(b, R):                    # fillet centre: on offset flank line, at radius R
        B = b@u; return b+u*(-B-sqrt(B*B-(b@b-R*R)))
    f1 = on_line(M-n*rb, Ro-rb); f2 = on_line(M+n*rt, Ri+rt)
    a1 = atan2(n[1], n[0]); a2 = atan2(f2[1], f2[0])
    pts = (arc((0, 0), Ro, 0, atan2(f1[1], f1[0]), 3) + arc(f1, rb, atan2(f1[1], f1[0]), a1, 8)[1:]
           + arc(f2, rt, a1-pi, a2-pi, 8) + arc((0, 0), Ri, a2, pi/G.splines, 3)[1:])
    return mirror_pattern(pts, G.splines, G.spline_phase, G.hub_center)

# ---------------------------------------------------------------- solids
def new_obj(name, bm, mat):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob

def extrude(bm, loop, z0, z1):
    a = [bm.verts.new((x, y, z0)) for x, y in loop]; b = [bm.verts.new((x, y, z1)) for x, y in loop]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(len(a)):
        j = (i+1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))

def revolve(bm, prof, center, seg, closed, phase=0.0):
    """prof: (r,z) points. closed=True: ring section; else the ends lie on the axis or are capped."""
    rings = []
    for r, z in prof:
        if r < 1e-9: rings.append([bm.verts.new((center[0], center[1], z))]*seg)
        else: rings.append([bm.verts.new((center[0]+r*cos(phase+2*pi*i/seg), center[1]+r*sin(phase+2*pi*i/seg), z)) for i in range(seg)])
    n = len(rings)
    for k in range(n if closed else n-1):
        a, b = rings[k], rings[(k+1) % n]
        for i in range(seg):
            j = (i+1) % seg; vs = []
            for v in (a[i], a[j], b[j], b[i]):
                if v not in vs: vs.append(v)
            bm.faces.new(vs)
    if not closed:
        for r in (rings[0], rings[-1]):
            if r[0] is not r[1]: bm.faces.new(r)

def blank_profile():
    r_out, r_in = G.tip_radius+1.2, G.spline_minor_r-0.5
    a0 = atan2(G.bevel_start_slope, 1); R = G.bevel_arc_r
    bev = []                                              # (radius, drop) of the tooth side bevel
    a1 = asin((r_out-G.bevel_start_r)/R+sin(a0))
    for i in range(15):
        a = a0+(a1-a0)*i/14; bev.append((G.bevel_start_r+R*(sin(a)-sin(a0)), R*(cos(a0)-cos(a))))
    drop = (G.bore_chamfer_r-r_in)*tan(radians(G.bore_chamfer_angle))
    H, f, e = G.hub_radius, G.hub_fillet, G.hub_edge_r
    p = [(r_in, Z0+drop), (G.bore_chamfer_r, Z0)] + [(r, Z0+d) for r, d in bev]
    p += [(r, Z1-d) for r, d in bev[::-1]]
    p += arc((H+f, Z1+f), f, -pi/2, -pi, 10)
    p += arc((H-e, G.hub_top-e), e, 0, pi/2, 8)
    p += [(G.bore_chamfer_r, G.hub_top), (r_in, G.hub_top-drop)]
    return p

def boolean(ob, cutter, op):
    m = ob.modifiers.new(op, 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); ob.data = me; bpy.data.objects.remove(cutter)

def shading_normals(bm, tag):
    """loop normals: exact on extruded walls and flat faces, area/angle weighted elsewhere;
    edge-break strips take over the normals of the surfaces they join"""
    walls = []
    for loop in (tooth_outline(), spline_outline()):
        L = np.array(loop); d = np.roll(L, -1, 0)-L; n = np.c_[d[:, 1], -d[:, 0]]/np.linalg.norm(d, axis=1)[:, None]
        vn = n+np.roll(n, 1, 0); vn /= np.linalg.norm(vn, axis=1)[:, None]; walls.append((L, d, vn))
    def wall_normal(co, ref):
        L, d, vn = walls[0] if hypot(co.x, co.y) > 20 else walls[1]; q = np.array([co.x, co.y])
        t = np.clip(((q-L)*d).sum(1)/(d**2).sum(1), 0, 1); i = np.argmin(((L+t[:, None]*d-q)**2).sum(1))
        v = vn[i]*(1-t[i])+vn[(i+1) % len(L)]*t[i]; v = Vector((v[0], v[1], 0)).normalized()
        return v if v.dot(ref) > 0 else -v
    bm.normal_update(); bm.verts.index_update(); bm.faces.index_update()
    out = {}
    ci = max(f.material_index for f in bm.faces)
    for v in bm.verts:
        todo = set(v.link_faces)
        while todo:
            fan = [todo.pop()]; st = fan[:]
            while st:
                f = st.pop()
                for e in f.edges:
                    if e.smooth and v in e.verts:
                        for g in e.link_faces:
                            if g in todo: todo.remove(g); fan.append(g); st.append(g)
            main = [f for f in fan if not f[tag]] or fan
            wall = [f for f in main if abs(f.normal.z) < 1e-3 and f.material_index == ci]
            flat = [f for f in main if abs(f.normal.z) > 0.99999]
            if wall: n = wall_normal(v.co, max(wall, key=lambda f: f.calc_area()).normal)
            elif flat: n = Vector((0, 0, 1 if flat[0].normal.z > 0 else -1))
            else:
                n = Vector()
                for f in main:
                    for l in f.loops:
                        if l.vert is v: n += f.normal*f.calc_area()*l.calc_angle()
                n.normalize()
            for f in fan: out[(f.index, v.index)] = n
    return [out[(f.index, l.vert.index)] for f in bm.faces for l in f.loops]

def unwrap(bm, ci):
    """true-scale UVs: planar on the faces, arc length x height on the walls (whole number of tiles, so no seam)"""
    uv = bm.loops.layers.uv.new('UVMap'); T = G.tile_mm
    curves = []
    for loop in (tooth_outline(), spline_outline()):
        L = np.array(loop); d = np.roll(L, -1, 0)-L; ln = np.linalg.norm(d, axis=1)
        curves.append((L, d, ln, np.r_[0, np.cumsum(ln)[:-1]], ln.sum()))
    cache = {}
    def along(k, co):
        key = (k, round(co.x, 5), round(co.y, 5))
        if key not in cache:
            L, d, ln, s, tot = curves[k]; q = np.array([co.x, co.y])
            t = np.clip(((q-L)*d).sum(1)/ln**2, 0, 1); i = np.argmin(((L+t[:, None]*d-q)**2).sum(1))
            cache[key] = (s[i]+t[i]*ln[i])/tot*max(1, round(tot/T))
        return cache[key]
    def around(c, R, co): return atan2(co.y-c[1], co.x-c[0])/(2*pi)*max(1, round(2*pi*R/T))
    hc = [(G.hole_center[0]+G.hole_circle_r*cos(a), G.hole_center[1]+G.hole_circle_r*sin(a))
          for a in (radians(G.hole_phase)+2*pi*i/G.holes for i in range(G.holes))]
    for f in bm.faces:
        if abs(f.normal.z) > 0.7:
            s = 1 if f.normal.z > 0 else -1
            for l in f.loops: l[uv].uv = (l.vert.co.x*s/T, l.vert.co.y/T)
            continue
        c = f.calc_center_median(); r = hypot(c.x-G.hub_center[0], c.y-G.hub_center[1])
        near = min(hc, key=lambda h: hypot(c.x-h[0], c.y-h[1]))
        if r > 24.5: fn = lambda co: along(0, co)
        elif r < G.bore_chamfer_r: fn = lambda co: along(1, co)
        elif hypot(c.x-near[0], c.y-near[1]) < G.hole_chamfer_r+0.1: fn = lambda co: around(near, G.hole_radius, co)
        else: fn = lambda co: around(G.hub_center, G.hub_radius, co)
        u0 = None
        for l in f.loops:
            u = fn(l.vert.co)
            if u0 is None: u0 = u
            if abs(u-u0) > 0.5: u -= round(u-u0)          # face crosses the start point
            l[uv].uv = (u, l.vert.co.z/T)

# ---------------------------------------------------------------- procedural finish
def noise(n, lo, hi, seed):
    """tileable band-limited noise; lo/hi in cycles per tile; unit variance"""
    f = np.fft.fft2(np.random.default_rng(seed).standard_normal((n, n)))
    k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None])*n
    h = np.fft.ifft2(f*np.exp(-(k/hi)**2)*(1-np.exp(-(k/lo)**2))).real
    return h/h.std()

def image(name, rgb, srgb):
    n = rgb.shape[0]; im = bpy.data.images.new(name, n, n, alpha=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    im.pixels.foreach_set(np.dstack([np.clip(rgb, 0, 1), np.ones((n, n))]).astype('f4').ravel()); im.update(); im.pack(); return im

def steel(name, color, rough, grain_um, seed):
    n = G.tex_px; fine = noise(n, 25, 90, seed); mid = noise(n, 6, 30, seed+1); big = noise(n, 1, 5, seed+2)
    h = (0.75*fine+0.65*mid)*grain_um*1e-3; px = G.tile_mm/n       # height in mm
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*px); gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*px)
    N = np.dstack([-gx, -gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    val = 1+0.018*fine+0.018*mid+0.012*big
    col = np.array(color)[None, None]*val[..., None]
    ro = rough+0.025*mid+0.025*big
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = 1.0
    def tex(im):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; return t
    nt.links.new(tex(image(name+'_color', col, True)).outputs[0], b.inputs['Base Color'])
    sp = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex(image(name+'_orm', np.dstack([np.ones_like(ro), ro, np.ones_like(ro)]), False)).outputs[0], sp.inputs[0])
    nt.links.new(sp.outputs[1], b.inputs['Roughness']); nt.links.new(sp.outputs[2], b.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(image(name+'_normal', N*0.5+0.5, False)).outputs[0], nm.inputs['Color'])
    nt.links.new(nm.outputs[0], b.inputs['Normal']); return m

# ---------------------------------------------------------------- build
def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    face = steel('Steel_satin_faces', G.face_color, G.face_rough, G.face_grain_um, 1)
    cut = steel('Steel_cut_flanks', G.cut_color, G.cut_rough, G.cut_grain_um, 11)

    bm = bmesh.new(); revolve(bm, blank_profile(), G.hub_center, G.seg_blank, True, 0.0031); body = new_obj('Sprocket_13T', bm, face)
    bm = bmesh.new(); extrude(bm, tooth_outline(), -2, G.hub_top+2); boolean(body, new_obj('teeth', bm, cut), 'INTERSECT')

    bm = bmesh.new(); extrude(bm, spline_outline(), -2, G.hub_top+2); boolean(body, new_obj('spline', bm, cut), 'DIFFERENCE')

    bm = bmesh.new()
    R, c, k = G.hole_radius, G.hole_chamfer_r, G.hole_chamfer_depth; s = (c-R)/k
    for i in range(G.holes):
        a = radians(G.hole_phase)+2*pi*i/G.holes
        revolve(bm, [(c+s*.05, Z0-1), (c+s*.05, Z0-.05), (R, Z0+k), (R, Z1-k), (c+s*.05, Z1+.05), (c+s*.05, Z1+1)],
                (G.hole_center[0]+G.hole_circle_r*cos(a), G.hole_center[1]+G.hole_circle_r*sin(a)), G.seg_hole, False)
    S, dp = G.scallop_sphere_r, G.scallop_depth
    amax = np.arccos((S-dp-0.6)/S)                        # cap reaches 0.6 mm outside the face
    for zf, sg, ph in ((Z0, 1, G.scallop_phase_bottom), (Z1, -1, G.scallop_phase_top)):
        for i in range(G.teeth):
            a = radians(G.tooth_phase+ph)+2*pi*(i+0.5)/G.teeth
            prof = [(S*sin(amax*j/16), zf+sg*(dp-S+S*cos(amax*j/16))) for j in range(17)]
            revolve(bm, prof, (G.tooth_center[0]+G.scallop_center_r*cos(a), G.tooth_center[1]+G.scallop_center_r*sin(a)), G.seg_scallop, False, 0.017+a)
    boolean(body, new_obj('cuts', bm, face), 'DIFFERENCE')

    # clean up, break the flank edges, shade, unwrap
    bm = bmesh.new(); bm.from_mesh(body.data)
    ci = [m.name for m in body.data.materials].index(cut.name)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-3)
    tag = bm.faces.layers.int.new('strip')               # marks edge-break faces
    rad = lambda v: hypot(v.co.x-G.tooth_center[0], v.co.y-G.tooth_center[1])
    def rim(e): return len(e.link_faces) == 2 and (e.link_faces[0].material_index == ci) != (e.link_faces[1].material_index == ci) and rad(e.verts[0]) > 20
    for _ in range(3):                                    # no tiny edges where the edge break has to fit
        rv = {v for e in bm.edges if rim(e) for v in e.verts}
        short = [e for e in bm.edges if e.calc_length() < 0.07 and (e.verts[0] in rv or e.verts[1] in rv)]
        if not short: break
        bmesh.ops.collapse(bm, edges=short)
    strip = bmesh.ops.bevel(bm, geom=[e for e in bm.edges if rim(e)], offset=G.edge_break, offset_type='OFFSET', segments=3, profile=0.5,
                    affect='EDGES', clamp_overlap=True, material=-1)['faces']
    for f in strip: f[tag] = 1
    bmesh.ops.dissolve_degenerate(bm, dist=1e-3, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2: e.smooth = e.calc_face_angle(0) < radians(13) or any(f[tag] for f in e.link_faces)
    unwrap(bm, ci)
    print('open/non-manifold edges:', sum(len(e.link_faces) != 2 for e in bm.edges), 'faces:', len(bm.faces), 'volume mm3: %.1f' % bm.calc_volume())
    nors = shading_normals(bm, tag)
    bmesh.ops.scale(bm, vec=(1e-3,)*3, verts=bm.verts)    # mm -> m
    bm.to_mesh(body.data); bm.free(); body.data.name = 'Sprocket_13T'

    body.data.normals_split_custom_set(nors)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=False, export_image_format='AUTO', export_tangents=False)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    build(os.path.abspath(a[0]) if a else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result.glb'))
