"""Parametric house model.  Run:  blender -b --factory-startup -P build_house.py
Units in the parameter block are FEET, as on the drawings.  x = east (0 = west face of ground floor),
y = north (0 = south face of ground floor), z = level (0 = street level).
Every solid is a flat profile + live Solidify; openings are live Booleans; louvres are live Arrays;
handrails are bevelled curves.  house.blend keeps them live; result.glb is the evaluated export."""
import bpy, os
OUT = os.path.dirname(os.path.abspath(__file__))
FT = 0.3048
def ft(f, i=0): return f + i/12

# ============================ PARAMETERS ============================
T = ft(1, 4)                                    # exterior wall thickness
# levels
Z_BASE   = ft(-8, -10)                          # basement floor (notes.txt; printed label is wrong)
Z_PATIO  = ft(5) - ft(14, 6)                    # patio: 14'-6" below +5'
Z_STAIRB = 2.0                                  # top of basement wall under stair glazing
Z_GF, Z_UGF, Z_1F, Z_RF = 3.0, 5.0, 16.0, 27.0
Z_1S = Z_GF + ft(12, 1)                         # underside of first-floor slab
ROOF_T = 1.0
Z_RT = Z_RF + ROOF_T
Z_TOP = ft(34, 3)
Z_WALLTOP, Z_NWALLTOP = 0.33, 1.35              # retaining walls / wall NE of patio
# ground-floor / basement grid
XE  = ft(69, 10.3)                              # east face of house
XT0, XT1 = XE + ft(5, 5.875) - ft(38, 8.25), XE + ft(5, 5.875)   # terrace west / east edge
X16, X51 = 16.0, 51.4                           # kitchen west face / kitchen east face
YN1, YN2 = 20.43, 25.43                         # north faces: office, kitchen
YT0 = 5.29; YT1 = YT0 + ft(24, 2.1)             # garage south face / terrace north edge
YN3 = YT1 - ft(7, 5.875)                        # living room north face
YSE, XSE = 4.32, 52.15                          # living room south face, its west end
XS0, XS1, YS0, YS1 = 36.68, 50.2, 1.26, 5.35    # stair bay (glass outer x0,x1; glass axis y0; back wall)
STAIR_BASE_X = X51
# upper floor
YUS = -2.35                                     # south face of upper floor / slab edge
XUW = ft(7, 3.4)                                # west face of master bedroom
XB2, XB3, YUN = 34.62, 50.0, 29.92              # bedroom 2 west, bedroom 3 west, bedroom 3 north face
XSL = 51.05                                     # slab end beside stair
W_TERR = 5.0                                    # west overhang of first-floor slab
YWT = 20.55                                     # north edge of west terrace
ROOF_W = ft(4, 9); ROOF_N = 0.75                # roof overhangs
# retaining walls, ramp, patio
RW = 0.66; X_LOT = -14.8; X_RAMPTOP = -12.85
X_RAMP0 = XT1 + ft(4, 4) - 29.0                 # ramp foot (29' patio)
XP1 = X_RAMP0 + 29.0                            # patio east inner face
YR1 = -ft(5, 5.75); YR0 = YR1 - 10.0            # ramp 10' wide
SLOPE = 0.14; PAVE_T = 0.5
# chimney and pier : x0,x1,y0,y1
CHIM = (44.96, 50.06, 28.82, 30.16)
PIER = (15.93, 17.24, 20.40, 25.50); Z_PIER = 20.5
# glazing details
FR_W, LEAF_W, LEAF_D = 0.10, 0.13, 0.12         # frame lining, leaf stile width, leaf depth
TRK = (0.24, 0.37)                              # outer / inner sliding track, from wall face
MUL = 0.20; MUL_D = 0.17                        # stair-tower mullions
N_BAY_X = 6
Z_TWR_TOP = Z_TOP; Y_TWR_N = 7.56
# louvre screens in front of stair tower: x0,x1,z0,z1
SCREENS = [(38.40, 44.45, Z_STAIRB, Z_1S), (39.73, 45.70, Z_1F, Z_RF), (41.80, 47.80, Z_RT, 34.05)]
SCR_Y = (-0.34, -0.02); SCR_PITCH = 0.197
# railings: rail height above floor, rods (first height, last height, count)
RAIL_H, RAIL_H_ROOF, RAIL_D, ROD_D = 3.0, 1.98, 0.18, 0.10
RODS, RODS_ROOF = (0.47, 2.33, 12), (0.06, 1.35, 9)

# openings: name, wall face (axis,value,outward sign), u0,u1, z0,z1, leaf boundaries, tracks, transom z, louvre z-range, kind
EPS = 0.01
OPEN = [
 # ground floor
 ('GF_W_glazing', ('x', 0, -1), 6.07, 19.10, Z_GF, Z_1S, [9.40, 12.60, 15.81], [0,1,1,0], 11.02, (11.02, Z_1S), 'glass', ['GF_W']),
 ('GF_W_entry',   ('x', 0, -1), 1.28, 5.44,  Z_GF, Z_1S, [], [0], 11.02, (11.02, Z_1S), 'glass', ['GF_W']),
 ('GF_S_ribbon',  ('y', 0, -1), 9.80, 33.86, Z_UGF, 10.98, [15.92, 21.83, 27.76], [0,1,1,0], 8.53, (Z_UGF, 8.53), 'glass', ['GF_W']),
 ('GF_N_office',  ('y', YN1, 1), 7.97, 14.03, Z_UGF, 11.02, [11.0], [1,0], None, None, 'glass', ['GF_W']),
 ('GF_N_kitchen', ('y', YN2, 1), 26.67, 48.73, Z_UGF, Z_1S, [32.2, 37.7, 43.1], [0,1,1,0], None, None, 'glass', ['GF_W','GF_E']),
 ('GF_N_living',  ('y', YN3, 1), 56.26, 64.33, Z_UGF, Z_1S, [60.3], [1,0], None, None, 'glass', ['GF_E']),
 ('GF_S_living',  ('y', YSE, -1), 56.26, 64.33, 8.0, Z_1S, [60.3], [0,1], None, None, 'glass', ['GF_E']),
 # upper floor
 ('UF_N_master',  ('y', YWT-.13, 1), XUW, 15.60, Z_1F, 26.08, [11.6], [1,0], None, None, 'glass', ['UF']),
 ('UF_W_master',  ('x', XUW, -1), 9.97, YWT-.13, Z_1F, 26.08, [15.2], [1,0], None, None, 'glass', ['UF']),
 ('UF_N_bath',    ('y', YWT-.13, 1), 24.07, 32.14, Z_1F, 26.08, [28.1], [1,0], None, None, 'glass', ['UF']),
 ('UF_N_bed2',    ('y', YN2, 1), 39.25, 47.27, Z_1F, 26.08, [43.3], [1,0], None, None, 'glass', ['UF']),
 ('UF_N_bed3',    ('y', YUN, 1), 56.26, 64.33, 17.95, 24.0, [60.3], [1,0], None, None, 'glass', ['UF']),
 ('UF_S_bath',    ('y', YSE, -1), 56.26, 64.33, 17.95, 24.0, [60.3], [0,1], None, None, 'glass', ['UF']),
 ('UF_W_bed2door',('x', XB2, -1), 20.75, 23.75, Z_1F, 23.0, [], [1], None, None, 'door', ['UF']),
 ('UF_W_bed3door',('x', XB3, -1), 25.50, 28.48, Z_1F, 23.0, [], [1], None, None, 'door', ['UF']),
 # basement
 ('BA_S_garage',  ('y', YT0, -1), 52.15, 70.10, Z_BASE, -0.80, [], [0], None, None, 'door', ['BA_E']),
 ('BA_N_door',    ('y', YT1, 1), 58.18, 62.25, -5.20, 0.87, [], [0], None, None, 'glass', ['BA_E']),
 ('BA_E_stairdoor',('x', X51, 1), 1.56, 4.42, Z_BASE, Z_BASE+7, [], [0], None, None, 'door', ['BA_W']),
]
# plan origin of the exported model (feet)
ORG = (XE/2, 11.0)
# ====================================================================

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
def coll(n, hide=False):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C = {n: coll(n) for n in ('Basement','Ground floor','Upper floor','Roof','Glazing','Railings','Screens','Ramp and patio')}
CUT = coll('Cutters')
def mat(n, rgb, rough=.7, metal=0, a=1):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = a
    m.diffuse_color = (*rgb, a)
    if a < 1: m.surface_render_method = 'BLENDED'
    return m
M = dict(wall=mat('Render white', (.83,.82,.79), .85), slab=mat('Slab', (.62,.61,.59), .8),
         conc=mat('Concrete', (.42,.41,.40), .9), pave=mat('Permeable pavers', (.33,.35,.30), .95),
         frame=mat('Frame', (.06,.065,.07), .45, .5), glass=mat('Glass', (.12,.19,.23), .08, 0, .6),
         metal=mat('Railing', (.10,.10,.11), .4, .7), door=mat('Door', (.25,.26,.27), .6),
         floor=mat('Floor', (.45,.38,.30), .8))
def P(x, y, z): return ((x-ORG[0])*FT, (y-ORG[1])*FT, z*FT)

def prism(name, c, m, pts, lo, hi, axis='z'):
    """flat profile extruded lo..hi by a live Solidify. axis z: pts=(x,y); axis y: pts=(x,z)"""
    f = (lambda p: P(p[0], p[1], lo)) if axis == 'z' else (lambda p: P(p[0], lo, p[1]))
    A = sum(pts[i-1][0]*pts[i][1]-pts[i][0]*pts[i-1][1] for i in range(len(pts)))
    pts = list(pts) if (A > 0) == (axis == 'y') else list(pts)[::-1]   # base normal points away from extrusion
    me = bpy.data.meshes.new(name); me.from_pydata([f(p) for p in pts], [], [range(len(pts))]); me.update()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if m: me.materials.append(m)
    s = o.modifiers.new('Extrude', 'SOLIDIFY'); s.thickness = (hi-lo)*FT; s.offset = -1; s.use_even_offset = False
    o['z0'] = lo; o['z1'] = hi
    return o
def rect(x0, x1, y0, y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def box(name, c, m, x0, x1, y0, y1, z0, z1): return prism(name, c, m, rect(x0,x1,y0,y1), z0, z1)
def boxes(name, c, m, L):
    vs, fs = [], []
    for x0,x1,y0,y1,z0,z1 in L:
        b = len(vs); vs += [P(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        fs += [tuple(b+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m)
    o = bpy.data.objects.new(name, me); c.objects.link(o); return o
def offset(ch, t):
    """offset an orthogonal chain to its right by t, mitred"""
    n = []
    for a, b in zip(ch, ch[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = abs(dx)+abs(dy); n.append((dy/l*t, -dx/l*t))
    r = [(ch[0][0]+n[0][0], ch[0][1]+n[0][1])]
    for i in range(1, len(ch)-1): r.append((ch[i][0]+n[i-1][0]+n[i][0], ch[i][1]+n[i-1][1]+n[i][1]))
    return r + [(ch[-1][0]+n[-1][0], ch[-1][1]+n[-1][1])]

W = {}
# ---- basement (solid; openings are recesses)
W['BA_W'] = prism('Basement west', C['Basement'], M['wall'],
    [(0,0),(X51,0),(X51,YT0),(XT0,YT0),(XT0,YN2),(X16,YN2),(X16,YN1),(0,YN1)], Z_PATIO, Z_STAIRB)
W['BA_E'] = prism('Garage and terrace', C['Basement'], M['wall'], rect(XT0,XT1,YT0,YT1), Z_PATIO, Z_UGF)
# ---- ground-floor walls: one band per base level
ch = [(XS0,0),(0,0),(0,YN1),(X16,YN1),(X16,YN2),(XT0,YN2)]
W['GF_W'] = prism('Ground walls west', C['Ground floor'], M['wall'], ch + offset(ch,T)[::-1], Z_STAIRB, Z_1S)
ch = [(XT0,YN2),(X51,YN2),(X51,YN3),(XE,YN3),(XE,YSE),(XSE,YSE)]
inn = offset(ch, T); inn[-1] = (XS1-.1, YSE+T)
W['GF_E'] = prism('Ground walls east', C['Ground floor'], M['wall'], ch + [(XSE,YS1),(XS1-.1,YS1)] + inn[::-1], Z_UGF, Z_1S)
box('Floor office', C['Ground floor'], M['floor'], T, 22.85, T, YN1-T, Z_STAIRB, Z_GF)
box('Floor kitchen', C['Ground floor'], M['floor'], 22.85, XT0, T, YN2-T, Z_STAIRB, Z_UGF)
box('Floor stair landing', C['Ground floor'], M['floor'], XT0, XS1-.3, YS0+.15, YT0, Z_UGF-.93, Z_UGF)
box('Chimney', C['Ground floor'], M['wall'], *CHIM, Z_PATIO, Z_RF)
box('Pier', C['Ground floor'], M['wall'], *PIER, Z_STAIRB, Z_PIER)
# ---- first-floor slab and upper walls
YM = YWT - .13                                   # master north face
prism('First-floor slab', C['Upper floor'], M['slab'],
    [(-W_TERR,YUS),(XSL,YUS),(XSL,YSE),(XE,YSE),(XE,YUN),(X16,YUN),(X16,YWT),(-W_TERR,YWT)], Z_1S, Z_1F)
ch = [(XS0,YS0),(XS0,YUS),(XUW,YUS),(XUW,YM),(XB2,YM),(XB2,YN2),(XB3,YN2),(XB3,YUN),(XE,YUN),(XE,YSE),(XSE,YSE)]
inn = offset(ch, T); inn[-1] = (XS1-.1, YSE+T)
W['UF'] = prism('Upper walls', C['Upper floor'], M['wall'], ch + [(XSE,YS1),(XS1-.1,YS1)] + inn[::-1], Z_1F, Z_RF)
box('Beam over stair glazing', C['Upper floor'], M['slab'], XS0, XSL, 0.33, YS1, Z_RF-.9, Z_RF)
# ---- roof
prism('Roof slab', C['Roof'], M['slab'],
    [(XUW-ROOF_W,YUS),(XSE,YUS),(XSE,YSE),(XE,YSE),(XE,YUN),(XB3-.7,YUN),(XB3-.7,YN2+ROOF_N),
     (XB2-.22,YN2+ROOF_N),(XB2-.22,YM+ROOF_N),(XUW-ROOF_W,YM+ROOF_N)], Z_RF, Z_RT)

# ---- openings
for name,(ax,val,sg),u0,u1,z0,z1,div,trk,trans,louv,kind,targets in OPEN:
    def B(a, b, d0, d1, za, zb):                 # u-range, depth-range from face (inwards +), z-range
        lo, hi = sorted((val-sg*d0, val-sg*d1))
        return (a,b,lo,hi,za,zb) if ax == 'y' else (lo,hi,a,b,za,zb)
    blind = targets[0].startswith('BA')
    corner = name in ('UF_N_master','UF_W_master')
    for t in targets:                            # live boolean cutters
        wz0, wz1 = W[t]['z0'], W[t]['z1']
        a, b = (u0-.3 if name == 'UF_N_master' else u0), (u1+.3 if name == 'UF_W_master' else u1)
        c = box(f'cut {name} {t}', CUT, None, *B(a, b, -.3, .5 if blind else T+.005,
                z0-(.3 if z0-wz0 < EPS else 0), z1+(.3 if wz1-z1 < EPS else 0)))
        c.display_type = 'WIRE'; c.hide_render = True
        m = W[t].modifiers.new(name, 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    if name == 'UF_N_master': u0 += TRK[0]-.06
    if name == 'UF_W_master': u1 -= TRK[0]-.06
    dep = .5 if blind else T-.02
    if corner: dep = .5
    d0 = .06
    fr = [B(u0,u0+FR_W,d0,dep,z0,z1), B(u1-FR_W,u1,d0,dep,z0,z1),
          B(u0+FR_W,u1-FR_W,d0,dep,z1-FR_W,z1), B(u0+FR_W,u1-FR_W,d0,dep,z0,z0+.06)]
    ed = [u0+FR_W] + div + [u1-FR_W]; gl = []; zz0, zz1 = z0+.06, z1-FR_W; w = LEAF_W
    for i, tk in enumerate(trk):
        a, b, d = ed[i], ed[i+1], TRK[tk]
        a -= (w/2 if i else 0); b += (w/2 if i < len(trk)-1 else 0)
        if kind == 'door':
            gl.append(B(a, b, d, d+LEAF_D, zz0, zz1)); continue
        spans = [(zz0,zz1)] if trans is None else [(zz0,trans),(trans,zz1)]
        for za, zb in spans:
            fr += [B(a,a+w,d,d+LEAF_D,za,zb), B(b-w,b,d,d+LEAF_D,za,zb),
                   B(a+w,b-w,d,d+LEAF_D,zb-w,zb), B(a+w,b-w,d,d+LEAF_D,za,za+w)]
            gl.append(B(a+w,b-w,d+.05,d+.07,za+w,zb-w))
    boxes(name+' frame', C['Glazing'], M['frame'], fr)
    boxes(name+(' panel' if kind == 'door' else ' glass'), C['Glazing'], M['door' if kind == 'door' else 'glass'], gl)
    if louv:                                     # louvres: one slat per leaf + live array
        n = int((louv[1]-louv[0]-.45)/.229)+1
        L = [B(ed[i]+w, ed[i+1]-w, .12, .20, louv[0]+.2, louv[0]+.31) for i in range(len(trk))]
        o = boxes(name+' louvres', C['Glazing'], M['metal'], L)
        m = o.modifiers.new('Slats', 'ARRAY'); m.count = n; m.use_relative_offset = False
        m.use_constant_offset = True; m.constant_offset_displace = (0, 0, .229*FT)

# ---- stair tower glazing
def curtain(name, axis, c, u0, u1, n, z0, z1, top=MUL, ends=(1,1)):
    h = MUL_D/2; q = (lambda a,b,d,za,zb: (a,b,c-d,c+d,za,zb)) if axis == 'x' else (lambda a,b,d,za,zb: (c-d,c+d,a,b,za,zb))
    s = (u1-u0-MUL)/n; fr = []
    for i in range(n+1):
        if (i == 0 and not ends[0]) or (i == n and not ends[1]): continue
        fr.append(q(u0+i*s, u0+i*s+MUL, h, z0, z1))
    gl = []
    for i in range(n):
        a, b = u0+i*s+MUL, u0+(i+1)*s
        fr += [q(a,b,h-.02,z0,z0+.12), q(a,b,h-.02,z1-top/2,z1)]
        gl.append(q(a,b,.02,z0+.12,z1-top/2))
    boxes(name+' frame', C['Glazing'], M['frame'], fr); boxes(name+' glass', C['Glazing'], M['glass'], gl)
hx = XS1-MUL_D/2
for nm, z0, z1 in (('Stair GF', Z_STAIRB, Z_1S), ('Stair UF', Z_1F, Z_RF-.9)):
    curtain(nm+' south', 'x', YS0, XS0, XS1, N_BAY_X, z0, z1)
    curtain(nm+' east', 'y', hx, YS0-MUL_D/2+.02, YS1+.0, 2, z0, z1, ends=(0,1))
zl = Z_TWR_TOP-.24
curtain('Tower south', 'x', YS0, XS0, XS1, N_BAY_X, Z_RT, zl)
curtain('Tower north', 'x', Y_TWR_N-MUL_D/2, XS0, XS1, N_BAY_X, Z_RT, zl)
for nm, x in (('east', hx), ('west', XS0+MUL_D/2)):
    curtain('Tower '+nm, 'y', x, YS0-MUL_D/2+.02, Y_TWR_N-.02, 3, Z_RT, zl, ends=(0,0))
y0, y1 = YS0-MUL_D/2, Y_TWR_N; s = (XS1-XS0-MUL)/N_BAY_X
fr = [(XS0,XS1,y0,y0+MUL,zl,Z_TWR_TOP), (XS0,XS1,y1-MUL,y1,zl,Z_TWR_TOP)] + \
     [(XS0+i*s, XS0+i*s+MUL, y0+MUL, y1-MUL, zl, Z_TWR_TOP) for i in range(N_BAY_X+1)]
boxes('Tower lid frame', C['Glazing'], M['frame'], fr)
boxes('Tower lid glass', C['Glazing'], M['glass'], [(XS0+i*s+MUL, XS0+(i+1)*s, y0+MUL, y1-MUL, Z_TWR_TOP-.1, Z_TWR_TOP-.05) for i in range(N_BAY_X)])

# ---- louvre screens
for k, (x0,x1,z0,z1) in enumerate(SCREENS):
    ya, yb = SCR_Y; e = .12
    boxes(f'Screen {k+1} frame', C['Screens'], M['metal'], [(x0,x0+e,ya,yb,z0,z1),(x1-e,x1,ya,yb,z0,z1),
          (x0+e,x1-e,ya,yb,z0,z0+.08),(x0+e,x1-e,ya,yb,z1-.08,z1)])
    o = boxes(f'Screen {k+1} slats', C['Screens'], M['metal'], [(x0+e,x1-e,ya+.06,yb-.06,z0+.14,z0+.24)])
    m = o.modifiers.new('Slats', 'ARRAY'); m.count = int((z1-z0-.3)/SCR_PITCH)+1; m.use_relative_offset = False
    m.use_constant_offset = True; m.constant_offset_displace = (0, 0, SCR_PITCH*FT)

# ---- railings
def tube(name, pts, z, d):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = d/2*FT; cu.bevel_resolution = 1
    cu.use_fill_caps = True; s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*P(q[0], q[1], z), 1)
    cu.materials.append(M['metal']); o = bpy.data.objects.new(name, cu); C['Railings'].objects.link(o); return o
def railing(name, pts, z, rods, h=RAIL_H):
    tube(name+' handrail', pts, z+h, RAIL_D)
    o = tube(name+' rods', pts, z+rods[0], ROD_D)
    m = o.modifiers.new('Rods', 'ARRAY'); m.count = rods[2]; m.use_relative_offset = False
    m.use_constant_offset = True; m.constant_offset_displace = (0, 0, (rods[1]-rods[0])/(rods[2]-1)*FT)
i = .33
railing('Terrace GF west', [(XT0+i,YN2),(XT0+i,YT1-i),(CHIM[0],YT1-i)], Z_UGF, RODS)
railing('Terrace GF east', [(CHIM[1],YT1-i),(XT1-i,YT1-i),(XT1-i,YT0+i+.05),(XE,YT0+i+.05)], Z_UGF, RODS)
railing('Terrace 1F west', [(XUW,YUS+.05),(-W_TERR+.05,YUS+.05),(-W_TERR+.05,YWT-.05),(PIER[0],YWT-.05)], Z_1F, RODS)
railing('Terrace 1F north', [(X16+.05,PIER[3]),(X16+.05,YUN-.37),(CHIM[0],YUN-.37)], Z_1F, RODS)
railing('Roof terrace', [(XS0,YS0-.05),(22.25,YS0-.05),(22.25,19.55),(XS1-.05,19.55),(XS1-.05,Y_TWR_N)], Z_RT, RODS_ROOF, RAIL_H_ROOF)

# ---- ramp, patio and retaining walls
K = C['Ramp and patio']
zt = Z_PATIO + SLOPE*(X_RAMP0-X_RAMPTOP); zb = Z_PATIO-PAVE_T
prism('Patio', K, M['pave'], [(X_RAMP0,YR0),(XP1,YR0),(XP1,YT0),(X51,YT0),(X51,YR1),(X_RAMP0,YR1)], zb, Z_PATIO)
prism('Ramp', K, M['pave'], [(X_RAMPTOP,zt-PAVE_T),(X_RAMP0,zb),(X_RAMP0,Z_PATIO),(X_RAMPTOP,zt)], YR0, YR1, 'y')
box('Driveway threshold', K, M['pave'], X_LOT, X_RAMPTOP, YR0, YR1, zt-PAVE_T, 0)
prof = lambda xe: [(X_LOT,zt-PAVE_T),(X_RAMPTOP,zt-PAVE_T),(X_RAMP0,zb),(xe,zb),(xe,Z_WALLTOP),(X_LOT,Z_WALLTOP)]
prism('Ramp wall south', K, M['conc'], prof(XP1+RW), YR0-RW, YR0, 'y')
prism('Ramp wall north', K, M['conc'], prof(X51), YR1, YR1+RW, 'y')
box('Patio wall west', K, M['conc'], X51-RW, X51, YR1+RW, 0, zb, Z_WALLTOP)
box('Patio wall east', K, M['conc'], XP1, XP1+RW, YR0, YT0, zb, Z_WALLTOP)
box('Patio wall north', K, M['conc'], XT1, XP1+RW, YT0, YT0+RW, zb, Z_NWALLTOP)

# ---- save the editable file, then export the evaluated result
t = bpy.data.texts.new('build_house.py'); t.write(open(os.path.abspath(__file__)).read())
lc = bpy.context.view_layer.layer_collection.children['Cutters']; lc.hide_viewport = True
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'house.blend'))
dg = bpy.context.evaluated_depsgraph_get(); ex = []
for c in C.values():
    for o in c.objects:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        ex.append((o, me))
import bmesh
for o, me in ex:
    bm = bmesh.new(); bm.from_mesh(me)
    if o.type == "CURVE": bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update(); bm.to_mesh(me)
    bad = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume(signed=True)
    if bad or vol <= 0: print('CHECK', o.name, 'nonmanifold', bad, 'vol', round(vol,3))
    if vol < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(me)
    bm.free()
    n = o.name; mats = [m for m in (o.data.materials)]
    o.name = n+'__src'; q = bpy.data.objects.new(n, me); q.matrix_world = o.matrix_world
    if not me.materials:
        for m in mats: me.materials.append(m)
    for l in o.users_collection: l.objects.link(q)
    bpy.data.objects.remove(o)
for o in list(CUT.objects): bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', export_yup=True, export_apply=False)
print('DONE objects', len(ex), 'tris', sum(len(p.vertices)-2 for _, me in ex for p in me.polygons))
