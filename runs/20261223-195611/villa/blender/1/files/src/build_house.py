"""Parametric house. Run: blender -b --python src/build_house.py
All dimensions are in FEET (ft(feet, inches)); output is metres.
Drawing axes: X = east, Y = north, Z = up. X=0: ground-floor west face,
Y=0: ground-floor south face, Z=0: street level. glTF export: Y up, south = +Z.
Edit the parameters, re-run, and house.blend + result.glb are regenerated.
Wall openings and stair voids stay as live Boolean modifiers in house.blend."""
import bpy, os, math
from mathutils import Matrix
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ft(f, i=0.0): return f + i/12.0
M = 0.3048

# ------------------------------------------------------------ PARAMETERS
# levels
L_BASE   = -ft(8, 10)      # basement floor (notes.txt)
L_CAP    = 2.0             # top of basement structure / stair plinth
L_GF_W   = ft(3)           # ground floor (hall, office)
L_GF_E   = ft(5)           # upper ground floor (kitchen, living)
L_FF     = ft(16)          # first floor
L_ROOF_U = ft(27)          # roof slab underside
L_ROOF_T = ft(28)          # roof slab top
L_TOP    = ft(34, 3)       # top of glass stair tower
T_FF     = ft(0, 11)       # first floor slab
T_SOFFIT = 0.92            # stair-bay soffit below roof
OUTDOOR_DROP = ft(0, 0.5)  # terraces / patio 1/2" below the floors
T_PAVE   = ft(14, 6) - ft(5) + L_BASE - OUTDOOR_DROP  # paving build-up (14'-6" to its underside)
# plan
WALL  = ft(1, 4)
PART  = ft(0, 8)
X_PAN = 16.0                                  # pantry west face
X_KE  = X_PAN + PART + PART + ft(7, 4) + PART + ft(24, 8.5) + WALL + 0.01  # kitchen east outer face
X_E   = ft(75, 4.625) - ft(5, 5.875)          # living room east face
X_TE  = ft(75, 4.625)                         # terrace east edge
X_TW  = X_TE - ft(38, 8.25)                   # terrace west edge / stair glass west end
Y_W   = WALL + ft(4, 1) + ft(13, 8.25) + WALL # office north face
Y_K   = WALL + ft(22, 9.125) + WALL           # kitchen north face
Y_TS  = 5.333                                 # terrace / garage south face
Y_TN  = Y_TS + ft(7, 9.75) + ft(16, 4)        # terrace north edge
Y_LN  = Y_TN - ft(7, 5.875)                   # living room north face
Y_LS  = Y_LN - WALL*2 - ft(14, 11.875)        # living room south face
X_NOTCH = 52.17                               # west end of thick living south wall
X_GL  = 50.25                                 # stair glass east face
Y_GL  = 1.17                                  # stair glass south face
# first floor
X_MW  = ft(12, 3.625) - ft(5)                 # master bedroom west face
Y_MS  = -2.34                                 # master bedroom south face
X_B2  = 34.64                                 # bedroom 2 west face
X_B3  = 50.06                                 # bedroom 3 west face
Y_B3  = Y_TS + 24.6                           # bedroom 3 north face / north terrace edge
TERR_W = ft(5)                                # west terrace overhang past ground floor
X_FFE = 51.03                                 # first-floor slab, east end over stair
Y_FFN = 20.6                                  # west terrace slab north edge
X_NT  = X_B3 - ft(34, 0.5)                    # north terrace west edge
# roof
ROOF_W = ft(4, 9)                             # roof overhang to the west
ROOF_N = 0.75                                 # roof overhang to the north
X_RSTEP = 52.12
X_RN1, X_RN2 = 34.40, 49.29                   # roof north edge steps
# site
RAMP_W   = ft(10)
RAMP_GAP = ft(5, 5.75)                        # house to ramp
RET      = ft(0, 8)                           # retaining wall thickness
X_RAMP0  = -14.87                             # lot limit
X_RAMP1  = -12.87                             # top of slope
X_RAMP2  = X_KE - RET                         # foot of slope
X_PATE   = X_RAMP2 + ft(29)                   # patio east side
L_RET    = 0.36                               # retaining wall top
L_RETN   = 1.33                               # north return wall top
# details
FR, SASH, SASH_T = 0.10, 0.12, 0.10           # window frame / sash
D_OUT, D_IN = 0.13, 0.27                      # sliding tracks, depth behind wall face
POST = 0.18                                   # stair glass posts
RAIL_H, RAIL_R = 3.0, ft(0, 1)                # handrail axis above floor, radius
ROD_N, ROD_TOP, ROD_GAP, ROD_R = 12, 2.34, 0.168, ft(0, 0.5)
RAIL_POSTS = False                            # no posts are drawn; True adds 1.5" posts
LOUV_W, LOUV_D, LOUV_PITCH = 6.0, 0.34, 0.20
STAIR_X0, STAIR_GO, STAIR_W = 38.79, 0.918, 3.0
X_VOID = STAIR_X0 + STAIR_GO
ORIGIN = (X_TE/2, Y_TN/2, 0)                  # model origin

# ------------------------------------------------------------ HELPERS
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
COL = {}
def col(n, hide=False):
    if n not in COL:
        c = bpy.data.collections.new(n); scene.collection.children.link(c); COL[n] = c
    return COL[n]
MATS = {}
def mat(n, rgb, rough=.7, metal=0, alpha=1):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    m.diffuse_color = (*rgb, alpha)
    if alpha < 1: m.surface_render_method = 'BLENDED'
    MATS[n] = m
mat('Stucco', (.86,.85,.82)); mat('Slab', (.78,.77,.74)); mat('Concrete', (.50,.50,.49), .85)
mat('Paving', (.42,.41,.38), .9); mat('Frame', (.06,.065,.07), .4, .6); mat('Glass', (.55,.70,.75), .05, 0, .28)
mat('Rail', (.12,.125,.13), .35, .8); mat('Louvre', (.33,.22,.14), .6); mat('Door', (.20,.20,.21), .5)
mat('Interior', (.74,.72,.68), .9)

def P(x, y, z): return ((x-ORIGIN[0])*M, (y-ORIGIN[1])*M, (z-ORIGIN[2])*M)
class Mesh:
    """collects solids, each face tagged with a material"""
    def __init__(s): s.v, s.f, s.m, s.names = [], [], [], []
    def _mi(s, m):
        if m not in s.names: s.names.append(m)
        return s.names.index(m)
    def prism(s, a, b, m):            # a, b: matching vertex loops (either winding)
        i, n = len(s.v), len(a); s.v += list(a)+list(b); k = s._mi(m)
        s.f += [list(range(i, i+n))[::-1], list(range(i+n, i+2*n))]
        s.f += [[i+j, i+(j+1)%n, i+n+(j+1)%n, i+n+j] for j in range(n)]
        s.m += [k]*(n+2)
    def box(s, x0, y0, z0, x1, y1, z1, m):
        x0,x1 = sorted((x0,x1)); y0,y1 = sorted((y0,y1)); z0,z1 = sorted((z0,z1))
        q = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        s.prism([(*p,z0) for p in q], [(*p,z1) for p in q], m)
    def obj(s, name, c):
        me = bpy.data.meshes.new(name)
        me.from_pydata([P(*v) for v in s.v], [], s.f)
        for n in s.names: me.materials.append(MATS[n])
        me.polygons.foreach_set('material_index', s.m); me.validate()
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); col(c).objects.link(o); return o
def extrude(name, poly, z0, z1, m, c):
    s = Mesh(); s.prism([(*p, z0) for p in poly], [(*p, z1) for p in poly], m); return s.obj(name, c)
def cut(o, boxes):
    """openings: one live Boolean modifier per cutter"""
    for i, b in enumerate(boxes):
        s = Mesh(); s.box(*b, o.data.materials[0].name)
        k = s.obj(f'CUT_{o.name}_{i:02d}', 'Cutters'); k.display_type = 'WIRE'; k.hide_render = True
        md = o.modifiers.new(f'Opening {i:02d}', 'BOOLEAN'); md.object = k; md.solver = 'EXACT'
    return o
class Face:
    """wall face: u along wall, d into wall. side = N,S,E,W, at = coordinate of outer face"""
    def __init__(s, side, at): s.side, s.at = side, at
    def box(s, mesh, u0, d0, z0, u1, d1, z1, m):
        a, k = s.at, (-1 if s.side in 'NE' else 1)
        if s.side in 'NS': mesh.box(u0, a+k*d0, z0, u1, a+k*d1, z1, m)
        else: mesh.box(a+k*d0, u0, z0, a+k*d1, u1, z1, m)
    def hole(s, u0, u1, z0, z1, depth=None):
        a, k, e = s.at, (-1 if s.side in 'NE' else 1), .05
        d = (depth or WALL) + e
        return (u0, a-k*e, z0, u1, a+k*d, z1) if s.side in 'NS' else (a-k*e, u0, z0, a+k*d, u1, z1)
    def pt(s, u, d, z):
        k = -1 if s.side in 'NE' else 1
        return (u, s.at+k*d, z) if s.side in 'NS' else (s.at+k*d, u, z)
    def slats(s, mesh, u0, u1, z0, z1, d, pitch, depth=.13, t=.03):
        n = max(1, round((z1-z0)/pitch)); st = (z1-z0)/n
        for i in range(n):            # blades sloping down to the outside
            z = z0 + st*(i+.5); h = .05
            prof = [(d-depth/2, z-h-t/2), (d+depth/2, z+h-t/2), (d+depth/2, z+h+t/2), (d-depth/2, z-h+t/2)]
            mesh.prism([s.pt(u0, a, b) for a, b in prof], [s.pt(u1, a, b) for a, b in prof], 'Louvre')

HOLES = {'B': [], 'G': [], 'F': []}
def window(name, wall, side, at, u0, u1, z0, z1, tracks, transom=None, louvre=None, depth=None, corner=None):
    """sliding window. tracks: 'o'/'i' per panel; transom: z of cross bar; louvre: 'top'/'bottom' row.
    corner: 'lo'/'hi' = that jamb is a glazed corner, without lining"""
    f, s, depth = Face(side, at), Mesh(), depth or WALL
    HOLES[wall].append(f.hole(u0, u1, z0, z1, depth))
    dl = D_OUT-.08
    jd = lambda w: D_IN+SASH_T if corner == w else depth
    f.box(s, u0, dl, z0, u0+FR, jd('lo'), z1, 'Frame'); f.box(s, u1-FR, dl, z0, u1, jd('hi'), z1, 'Frame')
    f.box(s, u0+FR, dl, z0, u1-FR, depth, z0+FR, 'Frame'); f.box(s, u0+FR, dl, z1-FR, u1-FR, depth, z1, 'Frame')
    rows = [(z0+FR, z1-FR)]
    if transom:
        rows = [(z0+FR, transom-FR/2), (transom+FR/2, z1-FR)]
        f.box(s, u0+FR, dl, transom-FR/2, u1-FR, D_IN+SASH_T+.05, transom+FR/2, 'Frame')
    n = len(tracks); w = (u1-u0-2*FR)/n
    for r, (a, b) in enumerate(rows):
        for i, t in enumerate(tracks):
            d = D_OUT if t == 'o' else D_IN
            p, q = u0+FR+i*w, u0+FR+(i+1)*w
            if i and tracks[i-1] != t: p -= SASH/2
            if i < n-1 and tracks[i+1] != t: q += SASH/2
            f.box(s, p, d, a, p+SASH, d+SASH_T, b, 'Frame'); f.box(s, q-SASH, d, a, q, d+SASH_T, b, 'Frame')
            f.box(s, p+SASH, d, a, q-SASH, d+SASH_T, a+SASH, 'Frame'); f.box(s, p+SASH, d, b-SASH, q-SASH, d+SASH_T, b, 'Frame')
            f.box(s, p+SASH, d+.035, a+SASH, q-SASH, d+.065, b-SASH, 'Glass')
            if louvre and (louvre == 'top') == (r == 1):
                f.slats(s, u0+FR+i*w+SASH*.8, u0+FR+(i+1)*w-SASH*.8, a+SASH*.6, b-SASH*.6, D_OUT-.075, .23, .12)
    return s.obj(name, 'Windows')
def door(name, wall, side, at, u0, u1, z0, z1, d=.12, depth=None, m='Door'):
    f, s = Face(side, at), Mesh(); depth = depth or WALL
    HOLES[wall].append(f.hole(u0, u1, z0, z1, depth))
    f.box(s, u0, .03, z0, u0+FR, depth, z1, 'Frame'); f.box(s, u1-FR, .03, z0, u1, depth, z1, 'Frame')
    f.box(s, u0+FR, .03, z1-FR, u1-FR, depth, z1, 'Frame')
    f.box(s, u0+FR, d, z0, u1-FR, d+.17, z1-FR, m)
    return s.obj(name, 'Windows')

# ------------------------------------------------------------ WINDOWS AND DOORS (fill HOLES)
X_BIG = (ft(56, 3.5), ft(64, 3.5))            # 8' windows stacked on the east block
gt = L_FF - T_FF                              # head of storey-high ground-floor glazing
FFH = L_ROOF_U - 0.92                         # head of storey-high first-floor glazing
window('GF_W_Office',  'G','W',0, 6.12, 19.10, L_GF_W, gt, 'oiio', transom=L_GF_W+8.05, louvre='top')
window('GF_W_Entrance','G','W',0, 1.33,  5.41, L_GF_W, gt, 'o',    transom=L_GF_W+8.05, louvre='top')
window('GF_S_Hall',    'G','S',0, 9.83, 33.83, L_GF_W+2, L_GF_W+8, 'oiio', transom=L_GF_W+5.5, louvre='bottom')
window('GF_N_Office',  'G','N',Y_W, 7.98, 13.98, L_GF_W+2, L_GF_W+8, 'io')
window('GF_N_Kitchen', 'G','N',Y_K, 26.72, 48.72, L_GF_E, gt, 'oiio')
window('GF_N_Living',  'G','N',Y_LN, *X_BIG, L_GF_E, gt, 'io')
window('GF_S_Living',  'G','S',Y_LS, *X_BIG, L_GF_E+3, gt, 'oi')
window('FF_W_Master',  'F','W',X_MW, 10.0, Y_W, L_FF, FFH, 'io', corner='hi')
window('FF_N_Master',  'F','N',Y_W, X_MW+D_IN+SASH_T, 15.62, L_FF, FFH, 'io', corner='lo')
HOLES['F'].append((X_MW-.05, Y_W-WALL-.05, L_FF, X_MW+1.0, Y_W+.05, FFH))   # glazed corner
window('FF_N_Bath',    'F','N',Y_W, 24.17, 32.13, L_FF, FFH, 'io')
window('FF_N_Bed2',    'F','N',Y_K, 39.30, 47.28, L_FF, FFH, 'io')
window('FF_N_Bed3',    'F','N',Y_B3, *X_BIG, L_FF+2, L_FF+8, 'io')
window('FF_S_Bath2',   'F','S',Y_LS, *X_BIG, L_FF+2, L_FF+8, 'oi')
door('FF_W_Bed2_Door', 'F','W',X_B2, 20.77, 23.78, L_FF, L_FF+7, d=.5)
door('FF_W_Bed3_Door', 'F','W',X_B3, 25.52, 28.52, L_FF, L_FF+7, d=.5)
door('B_Garage_Door',  'B','S',Y_TS, 52.16, 70.08, L_BASE, L_BASE+8)
door('B_Patio_Door',   'B','E',X_KE, 1.52, 4.40, L_BASE, L_BASE+7, d=.2)
window('B_N_Garage',   'B','N',Y_TN, 58.24, 62.26, -5.19, 0.83, 'o')

# ------------------------------------------------------------ BASEMENT, PODIUM, PLINTH
base = [(0,0),(X_KE,0),(X_KE,Y_TS),(X_TE,Y_TS),(X_TE,Y_TN),(X_TW,Y_TN),(X_TW,Y_K),(X_PAN,Y_K),(X_PAN,Y_W),(0,Y_W)]
w = WALL
base_in = [(w,w),(X_KE-w,w),(X_KE-w,Y_TS+w),(X_TE-w,Y_TS+w),(X_TE-w,Y_TN-w),(X_TW+w,Y_TN-w),(X_TW+w,Y_K-w),(X_PAN+w,Y_K-w),(X_PAN+w,Y_W-w),(w,Y_W-w)]
bw = extrude('Basement_Walls', base, L_BASE, L_CAP-.9, 'Stucco', 'Structure')
core = extrude('CUT_Basement_Room', base_in, L_BASE-.1, L_CAP, 'Stucco', 'Cutters'); core.hide_render = True; core.display_type = 'WIRE'
md = bw.modifiers.new('Room', 'BOOLEAN'); md.object = core; md.solver = 'EXACT'
cut(bw, HOLES['B'])
extrude('Basement_Floor', base, L_BASE-OUTDOOR_DROP-T_PAVE, L_BASE, 'Stucco', 'Structure')
extrude('Basement_Cap', base, L_CAP-.9, L_CAP, 'Stucco', 'Structure')
VOID = (X_VOID, WALL, X_GL-.2, WALL+2*STAIR_W)      # stair void x0,y0,x1,y1
pod = extrude('Terrace_East_Podium', [(X_TW,Y_TS),(X_TE,Y_TS),(X_TE,Y_TN),(X_TW,Y_TN)], L_CAP, L_GF_E-OUTDOOR_DROP, 'Stucco', 'Structure')
cut(pod, [(VOID[0], Y_TS-.1, L_CAP, VOID[2], VOID[3], L_GF_E+1)])

# ------------------------------------------------------------ GROUND FLOOR
gw = [(X_TW,0),(0,0),(0,Y_W),(X_PAN,Y_W),(X_PAN,Y_K),(X_KE,Y_K),(X_KE,Y_LN),(X_E,Y_LN),(X_E,Y_LS),(X_NOTCH,Y_LS),(X_NOTCH,Y_TS),(X_GL,Y_TS),
      (X_GL,Y_LS+w),(X_E-w,Y_LS+w),(X_E-w,Y_LN-w),(X_KE-w,Y_LN-w),(X_KE-w,Y_K-w),(X_PAN+w,Y_K-w),(X_PAN+w,Y_W-w),(w,Y_W-w),(w,w),(X_TW,w)]
g = extrude('Ground_Walls', gw, L_CAP, L_FF-T_FF, 'Stucco', 'Structure')
cut(g, HOLES['G'] + [(X_TW, 3, L_CAP-1, X_TE, 31, L_GF_E-OUTDOOR_DROP)])     # east part stands on the podium
s = Mesh(); e = .3; xk = X_PAN+w+ft(7,4)            # interior floors
s.box(w-e, w-e, L_CAP, xk+e, Y_W-w+e, L_GF_W, 'Interior')
s.box(xk, w-e, L_CAP, X_TW-.01, Y_K-w+e, L_GF_E, 'Interior'); s.box(X_PAN+w, 13.1, L_GF_W-.5, xk, Y_K-w+e, L_GF_E, 'Interior')
s.box(X_TW-.01, Y_GL+.2, L_GF_E-T_SOFFIT, VOID[0], Y_TS+.1, L_GF_E, 'Interior')
s.box(X_TW-.01, Y_TS+.1, L_GF_E-.5, VOID[0], Y_K-w+e, L_GF_E, 'Interior')
s.box(VOID[0], VOID[3], L_GF_E-.5, X_KE-w+e, Y_K-w+e, L_GF_E, 'Interior'); s.box(X_KE-w+e, Y_LS+w-e, L_GF_E-.5, X_E-w+e, Y_LN-w+e, L_GF_E, 'Interior')
for i in (1, 2): s.box(xk-(3-i)*ft(0,11), w, L_GF_W, xk, 5.34, L_GF_W+i*2/3, 'Interior')
s.obj('Ground_Floors', 'Interior')
s = Mesh(); h = L_FF-T_FF                           # partitions
for b in [(16.68,5.34,17.34,19.10,L_GF_W),(17.34,5.34,17.77,6.0,L_GF_W),(20.6,5.34,24.68,6.0,L_GF_W),(24.68,5.34,25.34,21.13,L_GF_W),(17.34,13.1,24.68,13.77,L_GF_W)]:
    s.box(b[0],b[1],b[4],b[2],b[3],h,'Interior')
s.obj('Ground_Partitions', 'Interior')
s = Mesh(); s.box(15.93, Y_W, L_BASE-OUTDOOR_DROP-T_PAVE, 17.23, 25.53, 20.5, 'Stucco'); s.obj('North_Fin_Wall', 'Structure')
s = Mesh(); s.box(44.98, 28.86, L_BASE-OUTDOOR_DROP-T_PAVE, X_B3+.02, 30.16, L_ROOF_U, 'Stucco'); s.obj('Chimney', 'Structure')

# ------------------------------------------------------------ FIRST FLOOR
ffs = [(-TERR_W,Y_MS),(X_FFE,Y_MS),(X_FFE,Y_LS),(X_E,Y_LS),(X_E,Y_B3),(X_NT,Y_B3),(X_NT,Y_FFN),(-TERR_W,Y_FFN)]
o = extrude('First_Floor_Slab', ffs, L_FF-T_FF, L_FF-OUTDOOR_DROP, 'Slab', 'Structure')
VC = (VOID[0], VOID[1], 0, VOID[2], VOID[3], 40)
cut(o, [VC])
fw = [(X_TW,w),(X_TW,Y_MS),(X_MW,Y_MS),(X_MW,Y_W),(X_B2,Y_W),(X_B2,Y_K),(X_B3,Y_K),(X_B3,Y_B3),(X_E,Y_B3),(X_E,Y_LS),(X_NOTCH,Y_LS),(X_NOTCH,Y_TS),(X_GL,Y_TS)]
fi = [(X_GL,Y_LS+w),(X_E-w,Y_LS+w),(X_E-w,Y_B3-w),(X_B3+w,Y_B3-w),(X_B3+w,Y_K-w),(X_B2+w,Y_K-w),(X_B2+w,Y_W-w),(X_MW+w,Y_W-w),(X_MW+w,Y_MS+w),(X_TW-w,Y_MS+w),(X_TW-w,w)]
cut(extrude('First_Walls', fw+fi, L_FF-OUTDOOR_DROP, L_ROOF_U, 'Stucco', 'Structure'), HOLES['F'])
o = extrude('First_Floor_Finish', [(X_TW,Y_GL+.2)]+[(X_GL-.2,Y_GL+.2)]+fi[:-1]+[(X_TW-w,Y_GL+.2)], L_FF-.1, L_FF, 'Interior', 'Interior'); cut(o, [VC])
s = Mesh()
for b in [(20.31,5.64,20.98,19.1),(18.3,4.98,23.4,5.64),(26.23,4.98,35.32,5.64),(35.32,8.57,35.99,19.1),(35.32,4.58,35.99,5.77),(35.32,1.33,35.99,1.74),
          (35.99,12.9,36.47,13.56),(39.27,12.9,51.82,13.56),(54.62,12.9,68.56,13.56),(50.72,13.56,51.38,24.1),(55.64,8.96,56.3,12.9),(55.64,5.68,56.3,6.17)]:
    s.box(b[0],b[1],L_FF,b[2],b[3],L_ROOF_U,'Interior')
s.obj('First_Partitions', 'Interior')

# ------------------------------------------------------------ ROOF
X_RW = X_MW-ROOF_W
roof = [(X_RW,Y_MS),(X_RSTEP,Y_MS),(X_RSTEP,Y_LS),(X_E,Y_LS),(X_E,Y_B3),(X_RN2,Y_B3),(X_RN2,Y_K+ROOF_N),(X_RN1,Y_K+ROOF_N),(X_RN1,Y_W+ROOF_N),(X_RW,Y_W+ROOF_N)]
cut(extrude('Roof_Slab', roof, L_ROOF_U, L_ROOF_T, 'Slab', 'Structure'), [VC])
o = extrude('Stair_Soffit', [(X_TW,.35),(X_FFE,.35),(X_FFE,Y_TS),(X_TW,Y_TS)], L_ROOF_U-T_SOFFIT, L_ROOF_U, 'Slab', 'Structure'); cut(o, [VC])

# ------------------------------------------------------------ GLASS STAIR BAY AND ROOF TOWER
def glazing(name, x0, x1, y0, y1, z0, z1, nx, ny, sides, lid=0):
    """post-and-glass box; nx, ny = bays; sides from S,E,N,W"""
    s, p, zt = Mesh(), POST, z1-lid
    xs = [x0+p/2+(x1-x0-p)*i/nx for i in range(nx+1)]; ys = [y0+p/2+(y1-y0-p)*i/ny for i in range(ny+1)]
    pts = set()
    if 'S' in sides: pts |= {(x, ys[0]) for x in xs}
    if 'N' in sides: pts |= {(x, ys[-1]) for x in xs}
    if 'E' in sides: pts |= {(xs[-1], y) for y in ys}
    if 'W' in sides: pts |= {(xs[0], y) for y in ys}
    for x, y in sorted(pts): s.box(x-p/2, y-p/2, z0, x+p/2, y+p/2, zt, 'Frame')
    r = .08
    def bay(a, b):
        ax = a[0] != b[0]
        def bx(z2, z3, t, m, i=p/2):
            if ax: s.box(a[0]+i, a[1]-t, z2, b[0]-i, a[1]+t, z3, m)
            else:  s.box(a[0]-t, a[1]+i, z2, a[0]+t, b[1]-i, z3, m)
        bx(z0, z0+r, p/2-.02, 'Frame'); bx(zt-2*r, zt, p/2-.02, 'Frame'); bx(z0+r, zt-2*r, .02, 'Glass')
    for sd in sides:
        if sd in 'SN': y = ys[0] if sd == 'S' else ys[-1]; [bay((xs[i],y),(xs[i+1],y)) for i in range(nx)]
        else: x = xs[0] if sd == 'W' else xs[-1]; [bay((x,ys[i]),(x,ys[i+1])) for i in range(ny)]
    if lid:                                       # glass lid with bars
        s.box(x0+p/2, y0+p/2, zt, x1-p/2, y1-p/2, z1, 'Glass')
        for x in xs[1:-1]: s.box(x-p/2, y0+p, zt-2*r, x+p/2, y1-p, zt-.01, 'Frame')
    return s.obj(name, 'Stair glazing')
CURB = .25
glazing('Stair_Glass_Ground', X_TW, X_GL, Y_GL, Y_TS, L_CAP, L_FF-T_FF, 6, 2, 'SE')
glazing('Stair_Glass_First', X_TW, X_GL, Y_GL, Y_TS, L_FF+CURB, L_ROOF_U-T_SOFFIT, 6, 2, 'SE')
s = Mesh(); s.box(X_TW, Y_GL, L_FF-OUTDOOR_DROP, X_GL, Y_GL+POST, L_FF+CURB, 'Slab'); s.box(X_GL-POST, Y_GL+POST, L_FF-OUTDOOR_DROP, X_GL, Y_TS, L_FF+CURB, 'Slab'); s.obj('Stair_Curb', 'Stair glazing')
glazing('Roof_Tower', X_TW, X_GL, Y_GL, 7.54, L_ROOF_T, L_TOP, 6, 3, 'SENW', lid=.2)

def screen(name, x0, z0, z1):
    s, f, b = Mesh(), Face('S', -LOUV_D), .1
    for a in (x0, x0+LOUV_W-b): f.box(s, a, 0, z0, a+b, LOUV_D, z1, 'Frame')
    for z in (z0, z1-b): f.box(s, x0+b, 0, z, x0+LOUV_W-b, LOUV_D, z+b, 'Frame')
    f.slats(s, x0+b, x0+LOUV_W-b, z0+b, z1-b, LOUV_D/2, LOUV_PITCH, .22)
    return s.obj(name, 'Sun screens')
screen('Screen_Ground', 38.42, L_CAP, L_FF-T_FF-.08)
screen('Screen_First', 39.66, L_FF-OUTDOOR_DROP, L_ROOF_U)
screen('Screen_Roof', 41.83, L_ROOF_T, L_TOP-ft(0, 3))

def stair(name, z0, z1):
    n1, n2 = 9, 8; rise = (z1-z0)/(n1+n2+2); t = .55; s = Mesh(); x1 = STAIR_X0+n1*STAIR_GO; ym = WALL+STAIR_W
    for i in range(n1): s.box(STAIR_X0+i*STAIR_GO, ym+.04, z0+max(0,(i+1)*rise-t), STAIR_X0+(i+1)*STAIR_GO, ym+STAIR_W-.05, z0+(i+1)*rise, 'Interior')
    s.box(x1, WALL+.05, z0+(n1+1)*rise-t, VOID[2]-.05, ym+STAIR_W-.05, z0+(n1+1)*rise, 'Interior')
    for i in range(n2): s.box(x1-(i+1)*STAIR_GO, WALL+.05, z0+(n1+2+i)*rise-t, x1-i*STAIR_GO, ym-.04, z0+(n1+2+i)*rise, 'Interior')
    return s.obj(name, 'Interior')
stair('Stair_Ground', L_GF_E, L_FF); stair('Stair_First', L_FF, L_ROOF_T)

# ------------------------------------------------------------ RAILINGS (bevelled curves)
def railing(name, path, floor, hide_below=None):
    def curve(n, zs, r):
        c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r*M; c.bevel_resolution = 1; c.use_fill_caps = True
        for z in zs:
            sp = c.splines.new('POLY'); sp.points.add(len(path)-1)
            for q, p in zip(sp.points, path): q.co = (*P(*p, z), 1)
        c.materials.append(MATS['Rail']); ob = bpy.data.objects.new(n, c); col('Railings').objects.link(ob)
    curve(name+'_Handrail', [floor+RAIL_H], RAIL_R)
    zs = [floor+ROD_TOP-i*ROD_GAP for i in range(ROD_N)]
    curve(name+'_Rods', [z for z in zs if hide_below is None or z-ROD_R > hide_below], ROD_R)
    if RAIL_POSTS:
        s = Mesh(); r = ft(0, .75)
        for a, b in zip(path, path[1:]):
            L = math.dist(a, b); n = max(1, round(L/5))
            for i in range(n+1):
                x, y = (a[k]+(b[k]-a[k])*i/n for k in (0, 1)); s.box(x-r, y-r, (hide_below or floor)-.04, x+r, y+r, floor+RAIL_H, 'Rail')
        s.obj(name+'_Posts', 'Railings')
yn, xe, ys_ = Y_TN-.3, X_TE-.28, Y_TS+.29
railing('Rail_East_Terrace_W', [(X_TW+.33, Y_K-.1), (X_TW+.33, yn), (44.98, yn)], L_GF_E)
railing('Rail_East_Terrace_E', [(X_B3+.02, yn), (xe, yn), (xe, ys_), (X_E, ys_)], L_GF_E)
railing('Rail_West_Terrace', [(X_MW, Y_MS-.03), (-TERR_W-.03, Y_MS-.03), (-TERR_W-.03, Y_FFN), (15.93, Y_FFN)], L_FF)
railing('Rail_North_Terrace', [(X_NT-.02, 25.53), (X_NT-.02, Y_B3-.31), (44.98, Y_B3-.31)], L_FF)
railing('Rail_Roof', [(X_GL-.07, 7.54), (X_GL-.07, 19.62), (22.3, 19.62), (22.3, 1.12+RAIL_R), (X_TW, 1.12+RAIL_R)], L_ROOF_U, L_ROOF_T)

# ------------------------------------------------------------ RAMP, PATIO, RETAINING WALLS
Lp = L_BASE-OUTDOOR_DROP; Lpb = Lp-T_PAVE; yr0 = -RAMP_GAP; yr1 = yr0-RAMP_W; ya, yb = yr0+RET, yr1-RET
def xz(name, prof, y0, y1, m): s = Mesh(); s.prism([(x,y0,z) for x,z in prof], [(x,y1,z) for x,z in prof], m); return s.obj(name, 'Site')
xz('Ramp', [(X_RAMP1,0),(X_RAMP2,Lp),(X_RAMP2,Lpb),(X_RAMP1,-T_PAVE)], yr1, yr0, 'Paving')
xz('Ramp_Apron', [(X_RAMP0,0),(X_RAMP1,0),(X_RAMP1,-T_PAVE),(X_RAMP0,-T_PAVE)], yb, ya, 'Paving')
o = extrude('Patio', [(X_RAMP2,yr1),(X_PATE,yr1),(X_PATE,Y_TS),(X_KE,Y_TS),(X_KE,yr0),(X_RAMP2,yr0)], Lpb, Lp, 'Paving', 'Site')
xz('Ramp_Wall_North', [(X_RAMP1,L_RET),(X_KE,L_RET),(X_KE,Lpb),(X_RAMP2,Lpb),(X_RAMP1,-T_PAVE)], yr0, ya, 'Concrete')
xz('Ramp_Wall_South', [(X_RAMP1,L_RET),(X_PATE+RET,L_RET),(X_PATE+RET,Lpb),(X_RAMP2,Lpb),(X_RAMP1,-T_PAVE)], yb, yr1, 'Concrete')
s = Mesh(); prof = [(ya,L_RET),(0,L_CAP),(0,Lpb),(ya,Lpb)]          # patio west wall, sloping up to the plinth
s.prism([(X_RAMP2,y,z) for y,z in prof], [(X_KE,y,z) for y,z in prof], 'Concrete'); s.obj('Patio_Wall_West', 'Site')
s = Mesh(); s.box(X_PATE, yr1, Lpb, X_PATE+RET, Y_TS, L_RET, 'Concrete'); s.obj('Patio_Wall_East', 'Site')
s = Mesh(); s.box(X_TE, Y_TS, Lpb, X_PATE+RET, Y_TS+RET, L_RETN, 'Concrete'); s.obj('Patio_Wall_North', 'Site')

# ------------------------------------------------------------ OUTPUT
COL['Cutters'].hide_render = True
lc = bpy.context.view_layer.layer_collection.children['Cutters']; lc.hide_viewport = True
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'house.blend'))
for ob in list(scene.objects): ob.select_set(ob.name in bpy.context.view_layer.objects and not ob.name.startswith('CUT_'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False)
print('DONE objects:', len([o for o in scene.objects if not o.name.startswith('CUT_')]))
