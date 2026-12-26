"""Parametric house. Run:  blender -b --factory-startup -P model/house.py
Units in this file: decimal feet, as on the drawings. x = east (0 = west face of ground floor),
y = north (0 = south face of ground floor), z = up (0 = street level).
Change the values below and re-run; result.glb and model/house.blend are rebuilt.
In house.blend the wall openings stay live as Boolean modifiers with their own cutter objects."""
import bpy, bmesh, math, os
from mathutils import Vector
FT = 0.3048
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ftin(f, i=0): return (abs(f) + i/12) * (-1 if f < 0 else 1)

# ------------------------------------------------------------------ levels
Z_BASE   = ftin(-8, 10)       # basement floor (notes.txt; label -10'6" is wrong)
Z_PATIO  = Z_BASE - 0.5/12    # patio paving, 1/2" lower
PAVE_T   = 0.63               # paving build-up -> underside 14'-6" below +5'
Z_PLINTH = 2.0                # base under stair tower
Z_GF     = 3.0
Z_UGF    = 5.0
Z_1F     = 16.0
SLAB_T   = 0.92
Z_ROOF   = 27.0               # roof deck
Z_PAR    = 28.0               # top of roof edge band
Z_TOP    = ftin(34, 3)
RAIL_H   = 3.0                # top rail centre above floor
Z_RETAIN = 0.40               # top of patio / ramp retaining walls
# ------------------------------------------------------------------ main plan dimensions
WT = 1.33                     # outer wall thickness
GX1, GX2, GX3 = 36.65, 52.14, 69.90        # tower west side, tower recess east side, east face
GY_S2, GY_REC = 4.34, 5.34                 # south face of east wing, back of recess
GY_N1, GY_N2, GY_N3 = 20.44, 25.43, 22.00  # stepped north face, ground floor
UX0, UY0 = 7.30, -2.34                     # upper floor west / south face
UX1, UX2 = 34.64, 50.04                    # upper floor north steps
UY_N1, UY_N2, UY_N3 = 20.42, 25.40, 29.93
TER_W, SLAB_E = -5.0, 51.05                # west terrace edge, canopy east end
BX2, BY2 = 75.39, 29.48                    # basement / terrace east and north edge
BX_N1, BX_N2 = 16.01, 36.67                # basement north steps
CHIM = (44.98, 28.86, UX2, 30.18)
FIN  = (15.94, 20.45, 17.22, 25.53); FIN_TOP = 20.5
PIT  = (22.2, 1.03, 50.37, 19.70)          # sunk roof terrace
GBOX = (36.57, 1.18, 50.23, 7.56)          # glass roof box
WELL = (39.69, 1.34, 50.06, 7.30)          # stair well
# ramp, patio
LOT_W = -14.9; RAMP_X0 = -12.8; RAMP_X1 = 50.72; DRAIN = 0.34
RAMP_S, RAMP_N = -15.48, -5.48; RW = 0.67; PATIO_E = 79.72; Z_NWALL = 1.32
# ------------------------------------------------------------------ window profile
LIN = 0.10; SASH = 0.11; SASH_T = 0.13; TRACK = {'o': 0.15, 'i': 0.29}; GLASS_T = 0.04
SLAT_H = 0.10
# opening list: name, wall, face, thickness, a0, a1, z0, z1, panel tracks, louvre pitch, open ends
WINDOWS = [
 # ground floor south
 ('S_hall_low',   'S', 0.0,   'gf', 9.80, 33.80, 5.0, 8.5,  'oiio', .233),
 ('S_hall_high',  'S', 0.0,   'gf', 9.80, 33.80, 8.5, 11.0, 'oiio', 0),
 ('S_living',     'S', GY_S2, 'gf', 56.30, 64.30, 8.0, 15.08, 'oi', 0),
 # ground floor north
 ('N_office',     'N', GY_N1, 'gf', 7.98, 13.99, 5.0, 11.0, 'io', 0),
 ('N_kitchen',    'N', GY_N2, 'gf', 26.69, 48.70, 5.0, 15.08, 'oiio', 0),
 ('N_living',     'N', GY_N3, 'gf', 56.30, 64.30, 5.0, 15.08, 'io', 0),
 # ground floor west
 ('W_office_low', 'W', 0.0,   'gf', 6.11, 19.09, 3.0, 10.96, 'oiio', 0),
 ('W_office_high','W', 0.0,   'gf', 6.11, 19.09, 10.96, 15.08, 'oiio', .233),
 ('W_entry_low',  'W', 0.0,   'gf', 1.33, 5.42, 3.0, 10.96, 'o', 0),
 ('W_entry_high', 'W', 0.0,   'gf', 1.33, 5.42, 10.96, 15.08, 'o', .233),
 # upper floor
 ('S_bath',       'S', GY_S2, 'uf', 56.30, 64.30, 18.0, 24.0, 'oi', 0),
 ('N_master',     'N', UY_N1, 'uf', UX0, 15.62, 16.0, 26.08, 'io', 0),
 ('W_master',     'W', UX0,   'uf', 10.02, UY_N1, 16.0, 26.08, 'io', 0),
 ('N_mbath',      'N', UY_N1, 'uf', 24.19, 32.11, 16.0, 26.08, 'io', 0),
 ('N_bed1',       'N', UY_N2, 'uf', 39.35, 47.31, 16.0, 26.08, 'io', 0),
 ('N_bed2',       'N', UY_N3, 'uf', 56.30, 64.30, 18.0, 24.0, 'io', 0),
 # basement
 ('N_garage',     'N', BY2,   'bs', 58.25, 62.27, -5.2, 0.83, 'o', 0),
]
CORNER = {'N_master': 0, 'W_master': 1}    # window end that meets the open glass corner
# solid doors: name, wall, face, group, a0, a1, z0, z1, leaf depth from face
DOORS = [
 ('W_bed1',   'W', UX1,     'uf', 20.79, 23.80, 16.0, 23.0, .45),
 ('W_bed2',   'W', UX2,     'uf', 25.45, 28.55, 16.0, 23.0, .45),
 ('S_garage', 'S', GY_REC,  'bs', 52.12, 70.16, Z_BASE, -0.80, .15),
 ('E_stair',  'E', 51.39,   'bs', 1.55, 4.55, Z_BASE, Z_BASE+7, .15),
]
# louvred sun screens: x0, x1, z0, z1
SCREENS = [(38.38, 44.45, 2.0, 15.08), (39.60, 45.70, 16.0, 27.0), (41.77, 47.85, 28.0, 34.0)]
SCREEN_D = 0.34; SCREEN_PITCH = 0.192
# railings: floor level, paths
RAILS = [
 ('terrace_gf_w', Z_UGF, [(37.0, 25.43), (37.0, 29.14), (44.98, 29.14)]),
 ('terrace_gf_e', Z_UGF, [(UX2, 29.14), (75.06, 29.14), (75.06, 5.67), (GX3, 5.67)]),
 ('terrace_1f_w', Z_1F,  [(UX0, UY0), (-5.02, UY0), (-5.02, 20.56), (15.94, 20.56)]),
 ('terrace_1f_n', Z_1F,  [(16.0, 25.53), (16.0, 29.58), (44.98, 29.58)]),
 ('terrace_roof', Z_ROOF, [(GBOX[0], 1.18), (22.33, 1.18), (22.33, 19.57), (50.23, 19.57), (50.23, GBOX[3])]),
]
BAR_N = 12; BAR_D = 1/12; BAR_P = 2/12; BAR_Z0 = 0.46; HAND_D = 0.16; POST_MAX = 8.0

# ================================================================== helpers
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
OX, OY = 35.0, 14.0                         # plan point placed at the model origin
def P(x, y, z): return Vector(((x-OX)*FT, (y-OY)*FT, z*FT))
def coll(n):
    c = bpy.data.collections.new(n); scene.collection.children.link(c); return c
C = {n: coll(n) for n in ('Basement','GroundFloor','UpperFloor','Roof','Tower','Openings','Railings','Screens','RampPatio','Interior')}
CUT = coll('Cutters')
def mat(n, rgb, rough=.8, metal=0, alpha=1):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    if alpha < 1: m.surface_render_method = 'BLENDED'
    m.diffuse_color = (*rgb, alpha); m.use_backface_culling = False
    return m
M = dict(
 stucco=mat('Stucco', (.85,.84,.81)), conc=mat('Concrete', (.55,.55,.53)), base=mat('BasementWall', (.70,.69,.66)),
 frame=mat('WindowFrame', (.09,.095,.10), .4, .5), glass=mat('Glass', (.30,.42,.47), .05, 0, .38),
 metal=mat('RailMetal', (.30,.31,.32), .35, .8), slat=mat('Louvre', (.33,.33,.33), .5, .3), door=mat('Door', (.32,.33,.34), .5),
 pave=mat('PermeablePavers', (.50,.52,.44), .95), deck=mat('TerraceDeck', (.62,.60,.56)), inner=mat('InteriorWall', (.80,.80,.78)))
def finish(name, bm, m, c):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); c.objects.link(ob)
    if m: me.materials.append(M[m])
    return ob
def add_box(bm, x0, y0, z0, x1, y1, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    v = [bm.verts.new(P(x, y, z)) for z in (z0, z1) for x, y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([v[i] for i in f])
def boxes(name, L, m, c):
    bm = bmesh.new()
    for b in L: add_box(bm, *b)
    return finish(name, bm, m, c)
def prism(name, pts, z0, z1, m, c, plane='xy'):
    """extrude a polygon; plane 'xz' extrudes pts (x,z) from y=z0 to y=z1"""
    bm = bmesh.new()
    f = (lambda a, b, h: P(a, b, h)) if plane == 'xy' else (lambda a, b, h: P(a, h, b))
    lo = [bm.verts.new(f(a, b, z0)) for a, b in pts]; hi = [bm.verts.new(f(a, b, z1)) for a, b in pts]
    bm.faces.new(lo[::-1]); bm.faces.new(hi); n = len(pts)
    for i in range(n): bm.faces.new((lo[i], lo[(i+1) % n], hi[(i+1) % n], hi[i]))
    return finish(name, bm, m, c)
def rect(x0, y0, x1, y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def cut(target, name, box):
    """live boolean opening"""
    k = boxes('cut_'+name, [box], None, CUT); k.display_type = 'WIRE'; k.hide_render = True
    md = target.modifiers.new('opening_'+name, 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = k
def wallbox(w, face, a0, a1, d0, d1, z0, z1):
    """box given along-wall range a, depth range d inward from outer face"""
    s = 1 if w in 'SW' else -1; p, q = face+s*d0, face+s*d1
    return (a0, p, z0, a1, q, z1) if w in 'SN' else (p, a0, z0, q, a1, z1)

# ================================================================== basement, base, terrace
bs_out = [(0,0),(51.39,0),(51.39,GY_REC),(BX2,GY_REC),(BX2,BY2),(BX_N2,BY2),(BX_N2,GY_N2),(BX_N1,GY_N2),(BX_N1,GY_N1),(0,GY_N1)]
basement = prism('Basement_walls', bs_out, Z_BASE, Z_PLINTH, 'base', C['Basement'])
prism('Basement_floor_slab', bs_out, Z_PATIO-PAVE_T, Z_BASE, 'conc', C['Basement'])
cut(basement, 'garage_void', (46.40, GY_REC+WT, Z_BASE-1, BX2-WT, BY2-WT, 1.0))
cut(basement, 'stair_void', (36.67, WT, Z_BASE-1, 50.06, 8.0-.67, 1.0))
XS = 24.15                                   # split between +3' and +5' floors
YP = 12.90                                   # pantry (+5') / wc (+3')
prism('Base_plus3', [(0,0),(XS,0),(XS,YP),(BX_N1,YP),(BX_N1,GY_N1),(0,GY_N1)], Z_PLINTH, Z_GF, 'stucco', C['Basement'])
prism('Base_plus5_terrace', [(XS,0),(GX1,0),(GX1,WELL[3]),(WELL[2],WELL[3]),(WELL[2],GY_REC),(BX2,GY_REC),(BX2,BY2),(BX_N2,BY2),
      (BX_N2,GY_N2),(FIN[2],GY_N2),(FIN[2],GY_N1),(BX_N1,GY_N1),(BX_N1,YP),(XS,YP)], Z_PLINTH, Z_UGF, 'stucco', C['Basement'])
# ================================================================== ground floor walls
gf_low = prism('GF_wall_low', [(0,0),(XS,0),(XS,WT),(WT,WT),(WT,GY_N1-WT),(BX_N1,GY_N1-WT),(BX_N1,GY_N1),(0,GY_N1)],
               Z_GF, Z_UGF, 'stucco', C['GroundFloor'])
gf = prism('GF_walls', [(0,0),(GX1,0),(GX1,WT),(WT,WT),(WT,GY_N1-WT),(17.35,GY_N1-WT),(17.35,GY_N2-WT),(50.06,GY_N2-WT),(50.06,GY_N3-WT),
      (GX3-WT,GY_N3-WT),(GX3-WT,GY_S2+WT),(50.06,GY_S2+WT),(50.06,GY_REC),(GX2,GY_REC),(GX2,GY_S2),(GX3,GY_S2),(GX3,GY_N3),(51.38,GY_N3),
      (51.38,GY_N2),(FIN[2],GY_N2),(FIN[2],GY_N1),(0,GY_N1)], Z_UGF, Z_1F-SLAB_T, 'stucco', C['GroundFloor'])
boxes('Fin_wall', [(FIN[0],FIN[1],Z_PLINTH,FIN[2],FIN[3],FIN_TOP)], 'stucco', C['GroundFloor'])
boxes('Chimney', [(CHIM[0],CHIM[1],Z_BASE,CHIM[2],CHIM[3],Z_ROOF)], 'stucco', C['GroundFloor'])
# ================================================================== first floor slab + upper walls
slab = prism('Slab_1F_terraces', [(TER_W,UY0),(SLAB_E,UY0),(SLAB_E,GY_S2),(GX3,GY_S2),(GX3,UY_N3),(16.0,UY_N3),(16.0,FIN[3]),(FIN[2],FIN[3]),
      (FIN[2],FIN[1]),(FIN[0],FIN[1]),(FIN[0],20.60),(TER_W,20.60)], Z_1F-SLAB_T, Z_1F, 'stucco', C['UpperFloor'])
cut(slab, 'well_1F', (*WELL[:2], Z_1F-2, *WELL[2:], Z_1F+1))
YS = GY_S2
uf = prism('UF_walls', [(UX0,UY0),(GX1,UY0),(GX1,WT),(GX1-WT,WT),(GX1-WT,UY0+WT),(UX0+WT,UY0+WT),(UX0+WT,UY_N1-WT),(UX1+WT,UY_N1-WT),(UX1+WT,UY_N2-WT),
      (UX2+WT,UY_N2-WT),(UX2+WT,UY_N3-WT),(GX3-WT,UY_N3-WT),(GX3-WT,YS+WT),(50.06,YS+WT),(50.06,5.30),(GX2,5.30),(GX2,YS),(GX3,YS),(GX3,UY_N3),
      (UX2,UY_N3),(UX2,UY_N2),(UX1,UY_N2),(UX1,UY_N1),(UX0,UY_N1)], Z_1F, Z_ROOF, 'stucco', C['UpperFloor'])
# ================================================================== roof
ceil = prism('Roof_deck_soffit', [(UX0+WT,UY0+WT),(GX1-WT,UY0+WT),(GX1-WT,WT),(GX1,WT),(GX1,0.36),(SLAB_E,0.36),(SLAB_E,5.30),(50.06,5.30),(50.06,YS+WT),(GX3-WT,YS+WT),
      (GX3-WT,UY_N3-WT),(UX2+WT,UY_N3-WT),(UX2+WT,UY_N2-WT),(UX1+WT,UY_N2-WT),(UX1+WT,UY_N1-WT),(UX0+WT,UY_N1-WT)], Z_ROOF-SLAB_T, Z_ROOF, 'stucco', C['Roof'])
cut(ceil, 'well_roof', (*WELL[:2], Z_ROOF-2, *WELL[2:], Z_ROOF+1))
roof = prism('Roof_band', [(2.51,UY0),(GX2,UY0),(GX2,GY_S2),(GX3,GY_S2),(GX3,UY_N3),(49.30,UY_N3),(49.30,26.20),(34.42,26.20),(34.42,21.20),(2.51,21.20)],
      Z_ROOF, Z_PAR, 'stucco', C['Roof'])
cut(roof, 'roof_terrace', (PIT[0],PIT[1],Z_ROOF-1,PIT[2],PIT[3],Z_PAR+1))

# ================================================================== windows and doors
GROUP = {'gf': [gf], 'uf': [uf], 'bs': [basement]}
def window(name, w, face, grp, a0, a1, z0, z1, tracks, lp):
    for t in GROUP[grp]: cut(t, name, wallbox(w, face, a0, a1, -.5, WT+.3 if name not in CORNER else WT+.01, max(z0, Z_UGF) if grp=='gf' else z0, z1))
    if grp == 'gf' and z0 < Z_UGF: cut(gf_low, name, wallbox(w, face, a0, a1, -.5, WT+.3, z0-.0, Z_UGF+.5))
    end = CORNER.get(name); fr, gl, sl = [], [], []
    B = lambda *a: wallbox(w, face, *a)
    # full-depth lining
    b0, b1 = a0, a1
    if name == 'W_master': b1 = a1-WT
    fr += [B(b0, b1, 0, WT, z0, z0+LIN), B(b0, b1, 0, WT, z1-LIN, z1)]
    if end != 0: fr.append(B(a0, a0+LIN, 0, WT, z0+LIN, z1-LIN))
    if end != 1: fr.append(B(a1-LIN, a1, 0, WT, z0+LIN, z1-LIN))
    # sashes
    s0 = a0+(LIN if end != 0 else TRACK['o']); s1 = a1-(LIN if end != 1 else TRACK['i'])
    n = len(tracks); pw = (s1-s0)/n; zs0, zs1 = z0+LIN, z1-LIN
    for i, t in enumerate(tracks):
        p0, p1 = s0+i*pw, s0+(i+1)*pw
        if i and tracks[i-1] != t: p0 -= SASH/2
        if i < n-1 and tracks[i+1] != t: p1 += SASH/2
        d0 = TRACK[t]; d1 = d0+SASH_T; dm = (d0+d1)/2
        fr += [B(p0, p0+SASH, d0, d1, zs0, zs1), B(p1-SASH, p1, d0, d1, zs0, zs1),
               B(p0+SASH, p1-SASH, d0, d1, zs0, zs0+SASH), B(p0+SASH, p1-SASH, d0, d1, zs1-SASH, zs1)]
        g = (p0+SASH, p1-SASH); h0, h1 = zs0+SASH, zs1-SASH
        gd = dm if not lp else d1-GLASS_T
        gl.append(B(*g, gd-GLASS_T/2, gd+GLASS_T/2, h0, h1))
        if lp:
            k = int((h1-h0)/lp); off = (h1-h0-k*lp)/2
            sl += [B(*g, d0+.01, d0+.07, h0+off+(j+.5)*lp-SLAT_H/2, h0+off+(j+.5)*lp+SLAT_H/2) for j in range(k)]
    boxes('Win_'+name+'_frame', fr, 'frame', C['Openings']); boxes('Win_'+name+'_glass', gl, 'glass', C['Openings'])
    if sl: boxes('Win_'+name+'_louvres', sl, 'slat', C['Openings'])
for W in WINDOWS: window(*W)
for name, w, face, grp, a0, a1, z0, z1, d in DOORS:
    for t in GROUP[grp]: cut(t, name, wallbox(w, face, a0, a1, -.5, WT+.3, z0-(.5 if grp=='bs' else 0), z1))
    B = lambda *a: wallbox(w, face, *a)
    d1 = d+.3 if grp == 'uf' else WT
    boxes('Door_'+name+'_frame', [B(a0,a0+LIN,d-.05,d1,z0,z1), B(a1-LIN,a1,d-.05,d1,z0,z1), B(a0+LIN,a1-LIN,d-.05,d1,z1-LIN,z1)], 'frame', C['Openings'])
    boxes('Door_'+name+'_leaf', [B(a0+LIN,a1-LIN,d,d+.14,z0,z1-LIN)], 'door', C['Openings'])

# ================================================================== glazed stair tower + roof box
MUL = 0.16
def glazing(name, w, face, a0, a1, bays, z0, z1, bot, top, skip0=False, skip1=False):
    """post-and-rail glass wall, posts centred on equal bays"""
    B = lambda *a: wallbox(w, face, *a); fr, gl = [], []
    c0, c1 = a0+MUL/2, a1-MUL/2; pos = [c0+(c1-c0)*i/bays for i in range(bays+1)]
    for i, p in enumerate(pos):
        if (i == 0 and skip0) or (i == bays and skip1): continue
        fr.append(B(p-MUL/2, p+MUL/2, 0, MUL, z0, z1))
    for p, q in zip(pos, pos[1:]):
        r = (p+MUL/2, q-MUL/2)
        fr += [B(*r, .02, MUL-.02, z0, z0+bot), B(*r, .02, MUL-.02, z1-top, z1)]
        gl.append(B(*r, .06, .10, z0+bot, z1-top))
    boxes(name+'_frame', fr, 'frame', C['Tower']); boxes(name+'_glass', gl, 'glass', C['Tower'])
gx0, gy0, gx1, gy1 = GBOX
for tag, z0, z1, b, t, yr in (('Tower_GF', Z_PLINTH, Z_1F-SLAB_T, .10, .15, GY_REC), ('Tower_1F', Z_1F+.25, Z_ROOF-SLAB_T, .17, .06, 5.30)):
    glazing(tag+'_S', 'S', gy0, GX1, gx1, 6, z0, z1, b, t)
    glazing(tag+'_E', 'E', gx1, gy0, yr, 2, z0, z1, b, t, skip0=True)
boxes('Tower_1F_kerb', [(GX1, gy0+.03, Z_1F, gx1-.03, gy0+.13, Z_1F+.25), (gx1-.13, gy0+.13, Z_1F, gx1-.03, 5.30, Z_1F+.25)], 'frame', C['Tower'])
zt = Z_TOP-.17
glazing('Box_S', 'S', gy0, gx0, gx1, 6, Z_ROOF, zt, .15, .17); glazing('Box_N', 'N', gy1, gx0, gx1, 6, Z_ROOF, zt, .15, .17)
glazing('Box_W', 'W', gx0, gy0, gy1, 3, Z_ROOF, zt, .15, .17, True, True); glazing('Box_E', 'E', gx1, gy0, gy1, 3, Z_ROOF, zt, .15, .17, True, True)
i = .08
boxes('Box_cap_frame', [(gx0+i,gy0,zt,gx1-i,gy0+.2,Z_TOP),(gx0+i,gy1-.2,zt,gx1-i,gy1,Z_TOP),(gx0+i,gy0+.2,zt,gx0+i+.2,gy1-.2,Z_TOP),(gx1-i-.2,gy0+.2,zt,gx1-i,gy1-.2,Z_TOP)], 'frame', C['Tower'])
boxes('Box_cap_glass', [(gx0+i+.2,gy0+.2,zt+.05,gx1-i-.2,gy1-.2,zt+.10)], 'glass', C['Tower'])

# ================================================================== sun screens
for n, (x0, x1, z0, z1) in enumerate(SCREENS, 1):
    f = .10; D = SCREEN_D
    boxes('Screen_%d_frame' % n, [(x0,-D,z0,x0+f,0,z1),(x1-f,-D,z0,x1,0,z1),(x0+f,-D,z0,x1-f,0,z0+f),(x0+f,-D,z1-f,x1-f,0,z1)], 'frame', C['Screens'])
    k = int((z1-z0-2*f)/SCREEN_PITCH); off = (z1-z0-2*f-k*SCREEN_PITCH)/2
    boxes('Screen_%d_slats' % n, [(x0+f,-D+.06,z0+f+off+(j+.5)*SCREEN_PITCH-.05,x1-f,-.06,z0+f+off+(j+.5)*SCREEN_PITCH+.05) for j in range(k)], 'slat', C['Screens'])

# ================================================================== railings
def tube(bm, pts, d, seg=8):
    """sweep a circle along a polyline with mitred corners (points in feet)"""
    pts = [P(*p) for p in pts]; r = d/2*FT; rings = []
    for k, p in enumerate(pts):
        a = (p-pts[k-1]).normalized() if k else None; b = (pts[k+1]-p).normalized() if k < len(pts)-1 else None
        t = a or b; t2 = b or a; m = (t+t2).normalized(); s = 1/max(.3, m.dot(t))
        up = Vector((0,0,1)) if abs(t.z) < .9 else Vector((1,0,0))
        side = m.cross(up).normalized()*s
        rings.append([bm.verts.new(p+side*r*math.cos(2*math.pi*q/seg)+up*r*math.sin(2*math.pi*q/seg)) for q in range(seg)])
    for A, B_ in zip(rings, rings[1:]):
        for q in range(seg): bm.faces.new((A[q], A[(q+1)%seg], B_[(q+1)%seg], B_[q]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
for name, zf, path in RAILS:
    bm = bmesh.new()
    tube(bm, [(x, y, zf+RAIL_H) for x, y in path], HAND_D, 12)
    for j in range(BAR_N): tube(bm, [(x, y, zf+BAR_Z0+j*BAR_P) for x, y in path], BAR_D)
    # slim posts: ends, corners and at most POST_MAX apart
    ps = [path[0]]
    for (xa, ya), (xb, yb) in zip(path, path[1:]):
        L = math.hypot(xb-xa, yb-ya); k = max(1, math.ceil(L/POST_MAX))
        ps += [(xa+(xb-xa)*q/k, ya+(yb-ya)*q/k) for q in range(1, k+1)]
    zlo = Z_ROOF if zf == Z_ROOF else zf
    for x, y in ps: tube(bm, [(x, y, zlo), (x, y, zf+RAIL_H)], BAR_D)
    finish('Rail_'+name, bm, 'metal', C['Railings'])

# ================================================================== ramp, patio, retaining walls
T = PAVE_T; zb = Z_PATIO-T; RE = 51.39; PEW = PATIO_E+RW
prism('Ramp', [(LOT_W,0),(LOT_W,-T),(RAMP_X0,-T),(RAMP_X1,zb),(RAMP_X1,Z_PATIO),(RAMP_X0,0)], RAMP_S, RAMP_N, 'pave', C['RampPatio'], 'xz')
prism('Patio', [(RAMP_X1,RAMP_S),(PATIO_E,RAMP_S),(PATIO_E,GY_REC),(RE,GY_REC),(RE,RAMP_N),(RAMP_X1,RAMP_N)], zb, Z_PATIO, 'pave', C['RampPatio'])
boxes('Drain', [(RAMP_X1,RAMP_S,Z_PATIO,RAMP_X1+DRAIN,RAMP_N,Z_PATIO+.03)], 'metal', C['RampPatio'])
prof = lambda xe: [(LOT_W,Z_RETAIN),(LOT_W,-T),(RAMP_X0,-T),(RAMP_X1,zb),(xe,zb),(xe,Z_RETAIN)]
prism('Retaining_ramp_N', prof(RE), RAMP_N, RAMP_N+RW, 'conc', C['RampPatio'], 'xz')
prism('Retaining_S', prof(PEW), RAMP_S-RW, RAMP_S, 'conc', C['RampPatio'], 'xz')
boxes('Retaining_patio_W', [(RAMP_X1,RAMP_N+RW,zb,RE,0,Z_RETAIN)], 'conc', C['RampPatio'])
boxes('Retaining_patio_E', [(PATIO_E,RAMP_S,zb,PEW,GY_REC,Z_RETAIN)], 'conc', C['RampPatio'])
boxes('Retaining_patio_N', [(BX2,GY_REC,zb,PEW,GY_REC+RW,Z_NWALL)], 'conc', C['RampPatio'])

# ================================================================== interior seen through the glazing (stairs, partitions)
def flight(x0, x1, y0, y1, z0, n, rise):
    s = (x1-x0)/n; return [(x0+i*s, y0, z0+(i+1)*rise-.35, x0+(i+1)*s, y1, z0+(i+1)*rise) for i in range(n)]
for tag, z0, z1 in (('GF', Z_UGF, Z_1F), ('1F', Z_1F, Z_ROOF)):
    r = (z1-z0)/18; zl = z0+9*r
    boxes('Stair_'+tag, flight(39.69, 47.04, 4.36, 7.28, z0, 8, r) + [(47.04,1.40,zl-.35,50.0,7.28,zl)] + flight(47.04, 39.69, 1.40, 4.30, zl, 8, r), 'inner', C['Interior'])
def part(name, ax, p0, p1, a0, a1, z0, z1, doors=()):
    L = []; a = a0; mk = lambda u, v, lo, hi: (u,p0,lo,v,p1,hi) if ax == 'x' else (p0,u,lo,p1,v,hi)
    for d0, d1 in doors: L += [mk(a, d0, z0, z1), mk(d0, d1, z0+7, z1)]; a = d1
    L.append(mk(a, a1, z0, z1)); boxes('Partition_'+name, L, 'inner', C['Interior'])
g1, u1 = Z_1F-SLAB_T, Z_ROOF-SLAB_T
part('office', 'y', 16.68, 17.35, 5.35, 19.11, Z_GF, g1)
part('wc_s', 'x', 5.35, 6.01, 17.35, XS, Z_GF, g1, [(17.78, 20.65)])
part('wc_n', 'x', 12.95, 13.60, 17.35, 24.69, Z_UGF, g1)
part('kitchen', 'y', 24.69, 25.35, 5.35, 21.10, Z_UGF, g1)
part('master', 'y', 20.31, 20.97, 5.64, 19.09, Z_1F, u1)
part('closet', 'x', 4.97, 5.64, 18.30, 35.31, Z_1F, u1, [(23.45, 26.20)])
part('hall_w', 'y', 35.31, 35.97, 1.33, 19.09, Z_1F, u1, [(1.62, 4.72), (5.62, 8.70)])
part('hall_n', 'x', 12.86, 13.54, 35.97, 68.57, Z_1F, u1, [(36.42, 39.40), (51.75, 54.70)])
part('beds', 'y', 50.72, 51.37, 13.54, 24.07, Z_1F, u1)
part('bath', 'y', 55.63, 56.30, 5.65, 12.86, Z_1F, u1, [(6.0, 9.0)])

# ================================================================== output
CUT.hide_render = True
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'model', 'house.blend'), compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.name not in CUT.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
print('EXPORTED')
