"""Parametric alternator rear housing (slip-ring end bracket).
Run:  blender -b --python build_model.py [-- out.glb]
All dimensions in mm, Blender axes (X right, Y towards mounting ear, Z = shaft axis, up = outside).
Everything is generated from the parameters below: profiled prisms / lofts + boolean operations.
"""
import bpy, bmesh, sys, os, math
import numpy as np
from math import sin, cos, radians, degrees, pi, hypot, atan2

# ------------------------------------------------------------------ PARAMETERS
OUT = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result.glb')
SEG = 6                      # segments per rounded corner / edge radius
NPOL = 360                   # segments round the big housing diameters

AX = (-0.45, -21.9)          # housing axis (outside)
SLOPE = 0.0098               # inside faces and rim lean 0.56 deg about X relative to the outside deck

Z = dict(rim=-14.73, deck=43.5, rib=47.4, hub=58.35, ribB=45.4, box=50.4, pocket=30.4, plate=34.3,
         ceil=39.64, block=26.54, ear_low=35.25, flange=-3.0)
WALL = dict(r0=65.55, r1=65.0, col0=69.05, col1=68.1, ear0=69.7, ear1=70.1, edge=3.1,   # radius bottom/top: main wall, ear columns, ear sector; top edge radius
            col=((32.4, 35.6), (142.6, 146.6)), step=((40.3, .075), (138.0, -.08)))       # column flanks (deg); step to the ear sector: angle + deg per mm height
FLANGE = dict(c=(-0.6, -21.8), r=68.7, cham=3.1)
CAV = dict(c=(-0.58, -21.35), r0=61.85, r1=61.25, ear0=64.85, ear1=63.95, a=(41.5, 43.6), a2=(136.2, 138.2), fil=2.0)
CBORE = dict(land_z=.45, c=(-0.65, -21.2), r=66.6, z=-4.5, land_r=62.75,          # register for the stator + 3 centring lands
             lands=[(14.6, 17.2, 41.9, 43.4), (134.4, 137.3, 159.2, 162.5), (253.7, 256.5, 280.7, 283.1)])
LUGS = [(-60.0, 14.8), (60.33, 12.2), (-1.9, -91.25)]                 # tie-bolt lugs
LUG = dict(r=7.72, top=5.4, hole=2.55, neck=9, web=(6.6, 11.0))
EAR = dict(c=(1.35, 63.55), r=13.85, right=((47.7, 28.6), (11.5, 73.0)), left=((-47.7, 27.95), (-16.1, 65.35)),
           pad=((-44.9, 30.7), (-15.6, 65.35), 1.15, 35.8, 43.0),
           feet_r=[(56.2, 10.1), (54.45, 13.0), (54.75, 17.7), (49.85, 23.9), (48.85, 26.45)],
           feet_l=[(-48.3, 27.2), (-49.4, 25.3), (-54.35, 19.5), (-54.7, 13.9), (-56.4, 11.2)],
           rim_c=(-0.4, -21.6), rim_r=62.8, hole=4.95, boss_r=13.0, boss_top=47.95, face_r=7.55)
HUB = dict(c=(-0.39, -21.67), r=21.95, hole=1.72, dimple=2.15, dimple_z=56.0, dimples=[(-11.15, -15.1), (10.57, -15.55), (-0.68, -34.1)])
BEARING = dict(c=(-0.42, -21.95), r=16.0, lip_c=(.03, -22.2), lip=15.45, lip_z=(44.4, 46.6), floor=52.0, rec_r=10.05, rec_z=53.3)
# ribs radial from hub: angle, start radius, end radius, half width, top z, sideways offset, crown radius
RIBS = [(89.2, 18, 65, 3.0, Z['rib'], -.3, 1.4), (30.0, 18, 42, 2.55, Z['rib'], -.25, 1.7), (30.0, 47, 63.4, 2.55, Z['rib'], -.95, 1.7),
        (148.8, 18, 63.4, 2.65, Z['rib'], -.2, 1.7), (207.6, 21, 64.3, 2.7, 47.3, .15, 2.2), (-45.8, 18, 64.6, 2.4, 47.35, .3, 1.9), (-1.4, 18, 64.6, 2.65, Z['ribB'], 0, .8)]
# bosses on the deck: x, y, r outside, r hole, underside boss r, underside z
BOSS = dict(BL=(-39.0, 1.75, 8.95, 6.28, 8.95, 38.72), BR=(39.05, .12, 8.95, 6.30, 8.95, 38.72),
            screw=(.48, 23.45, 5.92, 2.1, 7.4, 35.8), Bplus=(50.45, -22.6, 8.92, 4.2, 7.45, 35.95))
DPLUS = dict(c=(-19.04, -52.27), r=9.05, rec=6.02, rec_z=42.45, tube=4.3, tube_z=45.8, bore=2.35, flange_z=34.65, shoe_z=28.0)
PINHOLES = [(-19.85, -31.5, 47.3, 2.9), (-1.2, -43.85, 50.35, 2.9)]; PIN_R = 1.6; PIN_CLEAR = 2.0
ROUND_HOLES = [(21.15, -60.95, 6.3), (17.13, -73.75, 2.17)]
BOX_DEPTH = dict(floor=36.9, cb_r=8.27, cb_z=35.5, hole=5.05)
BOX1 = dict(c=(-52.95, -20.55), hole_c=(-53.05, -20.5),
            outer=[(-65.3, -32.6, 4.5), (-41.0, -32.6, 4.0), (-41.0, -26.2, 1.2), (-37.2, -23.6, 2.0), (-37.2, -17.8, 2.0), (-41.0, -15.0, 1.2), (-41.3, -8.7, 4.0), (-65.0, -8.5, 4.5)],
            inner=[(-61.5, -29.2, 1.8), (-44.45, -29.3, 1.8), (-44.2, -12.1, 1.8), (-61.3, -12.1, 1.8)])
BOX2 = dict(c=(-1.47, -74.15), hole_c=(-1.5, -74.12),
            outer=[(-13.7, -86.7, 4.5), (10.6, -86.7, 4.5), (10.8, -62.2, 4.0), (3.3, -62.0, 2.5), (1.0, -57.0, 2.5), (-3.3, -57.0, 2.5), (-5.4, -62.0, 2.5), (-13.2, -62.0, 3.5)],
            inner=[(-10.0, -82.75, 1.8), (7.0, -82.85, 1.8), (7.2, -65.6, 1.8), (-9.7, -65.5, 1.8)])
DF_RIB = dict(a=(-1.2, -42), b=(-1.2, -61), hw=2.6)
WINDOWS = [  # (x, y, corner radius) counter-clockwise
    [(-22.4, 1.4, 4.5), (-14.5, 6.6, 12), (-5.0, 9.2, 5), (-9.4, 34.9, 4.5), (-24.5, 31.3, 62), (-40.4, 20.1, 4.6)],
    [(21.7, .3, 4.5), (40.6, 18.4, 4.6), (28.0, 29.0, 62), (10.4, 35.0, 4.5), (5.4, 9.2, 5), (14.0, 6.3, 12)],
    [(43.4, -57.2, 4.2), (51.7, -46.4, 25), (55.6, -34.3, 4.7), (30.2, -28.6, 4.0), (24.2, -41.6, 3.8)],
    [(-31.6, -69.9, 6.0), (-24.0, -61.8, 4.0), (-39.2, -45.6, 6.5), (-49.2, -51.8, 6.2), (-41.0, -62.5, 40)]]
POCKET_DF = [(-30.1, -81.0, .5), (-20.4, -63.1, 3.0), (-13.0, -61.9, 2), (-8, -61.9, .5), (-8, -90, .5), (-36, -90, .5)]
POCKET_B = [(-1.2, -62, .5), (6, -64, 1), (6, -92, .5), (59.3, -92.1, .5), (15.2, -43.65, 3.0), (-1.2, -43.45, .5)]
POCKET_SLOT = [(-9.3, -62, 2.5), (-1, -62, .5), (-1, -46.1, .5), (-5.9, -46.1, 2.5), (-8.5, -49.5, 4), (-10.6, -57.4, 5)]
PLATE = [(8, -62.0, .5), (13.6, -65.0, 3), (15, -60, .5), (27, -60, .5), (23.3, -70.6, 3.0), (23.5, -80.0, 5.5), (13.0, -79.5, 3), (8, -79.5, .5)]
PLATE_R = 9.6
EAR_POCKETS = [[(-21.2, 47.4, 2.4), (-8.6, 48.4, 1.5), (-9.2, 53.4, 4), (-13.2, 59.4, 2.4)], [(8.4, 48.2, 2.4), (20.9, 46.2, 2.0), (19.9, 51.6, 5), (14.9, 59.0, 2.2)]]
EAR_POCKET_Z = 43.45
BLOCK1 = [(-62.9, -31.05, .5), (-43.2, -31.05, 3.2), (-42.9, -9.8, 2.6), (-62.4, -9.3, .5)]
CLIPS = [  # centre, bar angle, tab side, z bar, z middle, z of the face it stands on
    ((-31.05, -26.8), 24.5, -1, 35.55, 32.3, 39.4), ((-22.0, -43.8), 24.5, 1, 35.55, 32.2, 39.2),
    ((-10.75, -50.6), 90.0, -1, 22.4, 19.7, 26.1), ((8.3, -50.95), 90.0, 1, 22.4, 19.2, 26.1)]
CLIP = dict(length=20.3, hw=1.75, mid=10.4, mid_hw=2.1, tab_w=5.0, tab_l=6.0, stake=1.0)
# shallow ejector-pin recesses: x, y, r, underside z they are pressed into
EJECTOR = [(34, -22, 4, 39.64), (-26, -6, 4, 39.64), (20, -6, 4, 39.64), (-5.5, 34.5, 3, 39.64), (7, 34.5, 3, 39.64), (-26.5, -35, 3, 39.64), (-51, -38.5, 4, 39.64),
           (-1.4, -51, 3, 26.54), (-19, 53.5, 4, 34.75), (20.8, 53, 4, 34.75)]; EJECTOR_H = .3
EAR_SPOT = dict(c=(0, 67), r=15, z_left=36.35, z_right=35.0)        # slightly tilted milled spot under the ear eye

# ------------------------------------------------------------------ GEOMETRY HELPERS
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
MAT = {n: bpy.data.materials.new(n) for n in ('Cast_Aluminium', 'Machined_Aluminium', 'Insulator_Black')}
CAST, MACH, PLAST = MAT.values()

def mesh_obj(rings, mat, shear=0.0, name='p'):
    """closed solid from equal-length rings of (x,y,z), bottom to top, counter-clockwise"""
    n = len(rings[0]); v = [(x, y, z+shear*y) for r in rings for x, y, z in r]
    f = [tuple(range(n-1, -1, -1))] + [tuple(range((len(rings)-1)*n, len(rings)*n))]
    for k in range(len(rings)-1):
        f += [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for i in range(n)]
    m = bpy.data.meshes.new(name); m.from_pydata(v, [], f); m.materials.append(mat)
    bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm, faces=[p for p in bm.faces if len(p.verts) > 4]); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m); scene.collection.objects.link(o); return o

def rpoly(c, d=0.0):
    """polygon with rounded corners [(x,y,r)], offset outwards by d"""
    n = len(c); P = [np.array(q[:2], float) for q in c]; out = []
    E = []
    for i in range(n):
        t = P[(i+1) % n]-P[i]; t /= np.linalg.norm(t); E.append((t, np.array([t[1], -t[0]])))
    for i in range(n):
        (t0, n0), (t1, n1) = E[i-1], E[i]
        cr = t0[0]*t1[1]-t0[1]*t1[0]; dt = float(np.dot(t0, t1)); k = 1+float(np.dot(n0, n1))
        q = P[i]+(n0+n1)*d/k
        r = max(.05, c[i][2]+(d if cr > 0 else -d)); s = 1 if cr > 0 else -1
        ang = abs(atan2(cr, dt)); o = q-(n0+n1)/k*r*s
        a0 = atan2(*(s*n0)[::-1])
        out += [(o[0]+r*cos(a0+s*ang*j/SEG), o[1]+r*sin(a0+s*ang*j/SEG)) for j in range(SEG+1)]
    return out

def circle(c, r, n=None):
    n = n or max(24, min(120, int(r*5)+20)); return [(c[0]+r*cos(2*pi*i/n), c[1]+r*sin(2*pi*i/n)) for i in range(n)]

def outline(shape):
    if callable(shape): return shape
    if len(shape) == 2 and np.isscalar(shape[1]):            # ((x,y), r)
        n = len(circle(*shape)); return lambda d: circle(shape[0], shape[1]+d, n)
    area = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(shape, [*shape[1:], shape[0]]))
    shape = shape if area > 0 else shape[::-1]               # always counter-clockwise
    return lambda d: rpoly(shape, d)

def bar(a, b, hw, rnd=.97):
    """rounded bar from a to b"""
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.linalg.norm(b-a); v = np.array([-u[1], u[0]])
    return [(*q, hw*rnd) for q in (a-v*hw, b-v*hw, b+v*hw, a+v*hw)]

def prism(shape, prof, mat=CAST, shear=0.0):
    f = outline(shape); return mesh_obj([[(x, y, z) for x, y in f(d)] for z, d in prof], mat, shear)

A = [radians(90*i/4) for i in range(5)]
def boss(zb, zt, rt=.6, rb=.9, draft=.03, sink=2.5):
    """profile of a cast feature standing on zb: base fillet rb, draft, rounded top edge rt"""
    p = [(zb-sink, rb)] + [(zb+rb*(1-cos(a)), rb*(1-sin(a))) for a in A]
    e = -draft*(zt-rt-zb-rb)
    return p + [(zt-rt+rt*sin(a), e-rt*(1-cos(a))) for a in A]
def hang(zc, zl, rt=.5, rb=.9, draft=.03, sink=1.5):
    """same, but hanging down from ceiling zc to zl (profile listed bottom to top)"""
    return [(2*zc-z, d) for z, d in boss(zc, 2*zc-zl, rt, rb, draft, sink)][::-1]
def recess(zf, ztop, rf=.8, rt=.6, draft=.03, over=20):
    """profile of a cutter with floor zf leaving rounded floor corner and rounded mouth at ztop"""
    e = draft*(ztop-zf)
    p = [(zf+rf*(1-cos(a)), -rf*(1-sin(a))) for a in A]
    p += [(ztop-rt+rt*sin(a), e+rt*(1-cos(a))) for a in A]
    return p+[(ztop+.01, e+rt+.5), (ztop+over, e+rt+.6)]

def boolean(a, b, op, keep=False):
    m = a.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'MANIFOLD'
    if hasattr(m, 'material_mode'): m.material_mode = 'TRANSFER'
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    if not len(me.polygons): raise RuntimeError('empty boolean result')
    a.modifiers.clear(); old = a.data; a.data = me; bpy.data.meshes.remove(old)
    if not keep: bpy.data.objects.remove(b)
    return a
def add(a, *bs):
    for b in bs: boolean(a, b, 'UNION')
    return a
def cut(a, *bs):
    for b in bs: boolean(a, b, 'DIFFERENCE')
    return a
def hole(c, r, z0, z1, mat=MACH, n=None): return prism((c, r), [(z0, 0), (z1, 0)], mat)
def polar(c, rf, zs, mat=CAST, shear=0.0):
    """loft of polar outlines r = rf(angle_deg, i) at heights zs"""
    T = [360*i/NPOL for i in range(NPOL)]
    return mesh_obj([[(c[0]+rf(t, i)*cos(radians(t)), c[1]+rf(t, i)*sin(radians(t)), z) for t in T] for i, z in enumerate(zs)], mat, shear)
def on_ray(a, r): return (HUB['c'][0]+r*cos(radians(a)), HUB['c'][1]+r*sin(radians(a)))
def arc(c, r, a0, a1, n): return [(c[0]+r*cos(radians(a0+(a1-a0)*i/n)), c[1]+r*sin(radians(a0+(a1-a0)*i/n)), .05) for i in range(n+1)]

# ------------------------------------------------------------------ HOUSING SHELL
e, zt = WALL['edge'], Z['deck']
prof = [(Z['rim']-3, 0, 0), (0, 0, 0), (zt-e, 1, 0)] + [(zt-e+e*sin(a), 1, e*(1-cos(a))) for a in A[1:]]
def wall_r(t, i):
    z, k, inset = prof[i]; W = WALL; mix = lambda n: W[n+'0']+(W[n+'1']-W[n+'0'])*k
    s0, s1 = (a+b*max(z, 0) for a, b in W['step'])
    return float(np.interp(t, [*W['col'][0], s0, s0+1.05, s1-1.05, s1, *W['col'][1]],
                           [mix('r'), mix('col'), mix('col'), mix('ear'), mix('ear'), mix('col'), mix('col'), mix('r')]))-inset
body = polar(AX, wall_r, [p[0] for p in prof])
F = FLANGE; zf = Z['flange']
add(body, prism((F['c'], F['r']), [(Z['rim']-3, 0), (zf-.5, 0), (zf-.15, -.15), (zf, -.5), (zf+F['cham'], -F['cham']-.3), (zf+F['cham']+1, -F['cham']-1)]))
for c in LUGS:
    a = np.array(AX)-c; a /= np.linalg.norm(a)
    add(body, prism(bar(np.array(c)-a*LUG['r'], np.array(c)+a*LUG['neck'], LUG['r']), [(Z['rim']-3, .1)]+boss(-10, LUG['top'], 1.2, .05, .012)[-5:]))
    v = np.array([-a[1], a[0]]); c = np.array(c); w0, w1 = LUG['web']
    web = [(*(c+a*3-v*w0), .5), (*(c+a*10.5-v*w1), .5), (*(c+a*10.5+v*w1), .5), (*(c+a*3+v*w0), .5)]      # tapered web into the wall
    add(body, prism(web, [(Z['rim']-3, 0), (LUG['top']-2.4, 0), (LUG['top']-1, -.5), (LUG['top']-.3, -1.4)]))

# mounting ear + raised rim that carries it
def cross(l1, l2):
    p, q = map(lambda s: np.array(s, float), l1); r, s = map(lambda s: np.array(s, float), l2)
    t = np.linalg.solve(np.c_[q-p, r-s], r-p); return p+t[0]*(q-p)
apex = cross(EAR['right'], EAR['left'])
def tangent(p, sgn):
    """corner line from p tangent to the ear end circle"""
    c = np.array(EAR['c'])-p; L = np.linalg.norm(c); a = atan2(c[1], c[0])+sgn*math.asin(EAR['r']/L); return (p, np.array(p)+np.array([cos(a), sin(a)])*L)
R0, L0 = np.array(EAR['feet_r'][-1]), np.array(EAR['feet_l'][0])
apex = cross(tangent(R0, -1), tangent(L0, 1))
ear_poly = [*((*q, .8) for q in EAR['feet_r'][:-1]), (*R0, 5), (*apex, EAR['r']), (*L0, 5), *((*q, .8) for q in EAR['feet_l'][1:])]
SEG_, SEG = SEG, 14
ear = prism(ear_poly, [(Z['ear_low'], -.4), (Z['ear_low']+.2, 0), (Z['ear_low']+.6, .1), (Z['rib']-1, -.1), (Z['rib']-.6, -.2), (Z['rib']-.2, -.55), (Z['rib'], -1.05)])
SEG = SEG_
cut(ear, prism((EAR['rim_c'], EAR['rim_r']), [(20, -1.2), (Z['deck'], -1.2), (Z['deck']+.35, -.6), (Z['deck']+1.2, -.1), (Z['rib']-.9, .1), (Z['rib']-.35, .35), (Z['rib'], .95), (60, 1.0)]))
p0, p1, th, z0, z1 = EAR['pad']                                                     # raised strip along the left edge of the ear (lettering left out)
add(ear, prism([(*q[:2], .4) for q in bar(p0, p1, th)], [(z0, -.4), (z0+.4, 0), (z1-1.8, 0), (z1, -.7)]))
add(body, ear)
add(body, prism((EAR['c'], EAR['boss_r']), [(44, .3), (Z['rib']+.05, .3), (EAR['boss_top']-.15, .1), (EAR['boss_top'], -.3)]))
for p in EAR_POCKETS: cut(body, prism(p, recess(EAR_POCKET_Z, Z['rib'], .6, .5, .12)))

# ------------------------------------------------------------------ INSIDE
C = CAV; zc = Z['ceil']; f = C['fil']
cp = [(Z['rim']-6, 0, 0), (0, 0, 0), (zc-f, 1, 0)] + [(zc-f+f*sin(a), 1, f*(1-cos(a))) for a in A[1:]]
def cav_r(t, i):
    w = float(np.interp(t, [*C['a'], *C['a2']], [0, 1, 1, 0])); _, k, ins = cp[i]
    return (C['r0']+(C['r1']-C['r0'])*k)*(1-w)+(C['ear0']+(C['ear1']-C['ear0'])*k)*w-ins
cut(body, polar(C['c'], cav_r, [p[0] for p in cp], CAST, SLOPE))
B = CBORE; cz = [Z['rim']-6, B['z'], 0.3]
def cb_r(t, i):
    if i == 2: return C['r0']-.3
    r = B['r']
    for a, b, c, d in B['lands']: r = min(r, float(np.interp(t, [a, b, c, d], [B['r'], B['land_r'], B['land_r'], B['r']])))
    return r
cut(body, polar(B['c'], cb_r, cz, MACH, SLOPE))
cut(body, prism(((0, -20), 130), [(Z['rim']-20, 0), (Z['rim'], 0)], MACH, SLOPE))       # faced joint
cut(body, prism((B['c'], B['r']), [(Z['rim']-6, 0), (Z['rim']+B['land_z'], 0)], MACH, SLOPE))       # land faces sit back from the joint
inner = add(prism(BLOCK1, hang(zc, Z['block'], .9, 1.2), CAST, SLOPE))
a0, a1 = 240.0, 312.0                                                                 # pocket block between two radial-ish edges
def rim_pt(a, r=63.6): return (C['c'][0]+r*cos(radians(a)), C['c'][1]+r*sin(radians(a)))
blk = arc(C['c'], 63.3, a0, a1, 24)+[(15.9, -40.35, 3.0), (-12.3, -40.05, 1.5), (-12.2, -52.0, 6), (-14.6, -58.9, 4.0), (-23.0, -59.4, 2.5)]
SEG = 3; add(inner, prism(blk, hang(zc, Z['block'], .9, 1.2), CAST, SLOPE)); SEG = SEG_
for x, y, r, rh, ru, zu in BOSS.values(): add(inner, prism(((x, y), ru), hang(zc, zu, .4 if zu > 38 else .7, .3 if zu > 38 else .9), CAST, SLOPE))
add(body, inner)
for x, y, r, z in EJECTOR: cut(body, prism(((x, y), r), [(z-1.5, .1), (z, .1), (z+EJECTOR_H, -.1)], CAST, SLOPE))

# ------------------------------------------------------------------ DECK: recessed pockets, windows
for p in (POCKET_DF, POCKET_B, POCKET_SLOT): 
    q = prism(p, recess(Z['pocket'], Z['deck'], 1.0, .5, .02))
    cut(q, prism((DPLUS['c'], DPLUS['r']+.35), [(20, 0), (80, 0)])); cut(body, q)      # pocket wall follows the D+ boss
zl = zc-.35
for w in WINDOWS:
    cut(body, prism(w, [(zl-6, 1.1), (zl-.1, 1.0), (zl+.25, .45), (zl+.9, .1), (41.6, 0), (42.6, .1), (43.2, .4), (Z['deck']+.05, 1.0), (Z['deck']+8, 1.1)]))

# ------------------------------------------------------------------ RAISED FEATURES ON THE DECK
top = prism((HUB['c'], HUB['r']), boss(Z['deck'], Z['hub'], 1.0, 1.6, .03, 2))
add(top, prism((DPLUS['c'], DPLUS['r']), boss(Z['deck'], 47.5, .5, 1.0, .01)))
for a, r0, r1, hw, zt, off, crown in RIBS:
    q = np.array([-sin(radians(a)), cos(radians(a))])*off
    add(top, prism(bar(on_ray(a, r0)+q, on_ray(a, r1)+q, hw), boss(Z['deck'], zt, crown, 1.1, .04)))
for x, y, r, *_ in BOSS.values(): add(top, prism(((x, y), r), boss(Z['deck'], Z['rib'], .5, 1.0, .03)))
add(top, prism(bar(DF_RIB['a'], DF_RIB['b'], DF_RIB['hw']), boss(Z['pocket'], Z['box']-.05, .9, 1.0, .055)))
add(top, prism(BOX1['outer'], boss(Z['deck'], Z['box'], 1.1, 1.2, .02, 3)), prism(BOX2['outer'], boss(Z['pocket'], Z['box'], 1.1, 1.2, .01, 3)))
pl = prism(PLATE, boss(Z['pocket'], Z['plate'], .6, .8, .05)); add(pl, prism((ROUND_HOLES[0][:2], PLATE_R), boss(Z['pocket'], Z['plate']-.02, .6, .8, .05))); add(top, pl)
for x, y, zt, r in PINHOLES:
    cut(top, prism(((x, y), r*.8), [(zt, 0), (70, .3)])); add(top, prism(((x, y), r), boss(Z['deck']-2, zt, .3, .5, .03, .5)))
# nothing may stand proud of the housing diameter
env = [(20, 65.2), (43, 64.98), (Z['box']-1, 64.95), (Z['box']-.3, 64.7), (Z['box']+.1, 64.2), (70, 64.0)]
boolean(top, polar(AX, lambda t, i: env[i][1], [q[0] for q in env]), 'INTERSECT')
add(body, top)

# ------------------------------------------------------------------ BORES AND TERMINAL WELLS
for b in (BOX1, BOX2):
    D = BOX_DEPTH
    cut(body, prism(b['inner'], [(D['floor'], -.7), (D['floor']+.2, -.3), (D['floor']+.6, -.1), (Z['box']-.4, 0), (Z['box']+.05, .3), (70, .4)]))
    cut(body, prism((b['c'], D['cb_r']), [(D['cb_z'], 0), (D['floor']+.3, 0)], MACH))
    zb = Z['block']+SLOPE*b['c'][1]
    cut(body, prism((b['hole_c'], D['hole']), [(zb-2, 3.5), (zb, 1.5), (zb+1.4, .1), (40, 0)], MACH))
for x, y, r in ROUND_HOLES: cut(body, hole((x, y), r, 20, 40))
for x, y, r, rh, ru, zu in BOSS.values(): cut(body, prism(((x, y), rh), [(30, 0), (Z['rib']-.3, 0), (Z['rib']+.05, .35), (60, .4)], MACH))
E_ = EAR
sp = EAR_SPOT; tilt = lambda x: (sp['z_left']+sp['z_right'])/2-(x-sp['c'][0])*(sp['z_left']-sp['z_right'])/(2*sp['r'])
cut(body, mesh_obj([[(x, y, 30) for x, y in circle(sp['c'], sp['r'])], [(x, y, tilt(x)) for x, y in circle(sp['c'], sp['r'])]], CAST))
cut(body, hole(E_['c'], E_['hole'], 20, 60), hole(E_['c'], E_['face_r'], 20, Z['ear_low']+.75), hole(E_['c'], E_['face_r'], E_['boss_top']-.12, 60))
H = BEARING
cut(body, prism((H['c'], H['r']), [(30, .6), (39.0, .6), (39.9, 0), (H['lip_z'][0], 0)], MACH), prism((H['c'], H['r']-.05), [(H['lip_z'][1], 0), (H['floor'], 0)], MACH),
    prism((H['lip_c'], H['lip']), [(41, 0), (H['lip_z'][1]+1, 0)], MACH))
cut(body, hole((-0.6, -21.7), H['rec_r'], 50, H['rec_z']), hole((-0.57, -21.6), HUB['hole'], 50, 70))
for c in HUB['dimples']: cut(body, prism((c, HUB['dimple']), [(HUB['dimple_z'], -.5), (HUB['dimple_z']+.3, -.35), (Z['hub']-.5, 0), (Z['hub']+.02, .35), (70, .4)]))
for x, y, zt, r in PINHOLES: cut(body, hole((x, y), PIN_R, 20, 55))
for c in LUGS: cut(body, hole(c, LUG['hole'], -30, 20))
D = DPLUS
cut(body, hole(D['c'], D['rec'], D['rec_z'], 60), hole(D['c'], D['tube']-.1, 30, 60))

# wire-staking posts inside
def clip(c, ang, side, zb, zm, zc):
    u = np.array([cos(radians(ang)), sin(radians(ang))]); v = np.array([-u[1], u[0]]); c = np.array(c); K = CLIP
    o = prism(bar(c-u*K['length']/2, c+u*K['length']/2, K['hw']), hang(zc, zb, .4, .5, .02, 1))
    t0 = c; add(o, prism([(*q, .8) for q in ((t0-u*side*K['tab_w']/2), (t0+v*side*K['tab_l']-u*side*K['tab_w']/2), (t0+v*side*K['tab_l']+u*side*K['tab_w']/2), (t0+u*side*K['tab_w']/2))][::-1], hang(zc, zb-.05, .4, .5, .02, 1)))
    m = c-v*side*.3
    add(o, prism([(*q[:2], .7) for q in bar(m-u*K['mid']/2, m+u*K['mid']/2, K['mid_hw'])], hang(zc, zm, .5, .3, .03, 1)))
    # chisel mark of the staking: V-notch across the post
    for s, w in ((-.9, 1.0), (1.9, .8)):
        q = m+u*s; h = K['stake']*w; L = 4
        vs = [q+v*k*L+u*j for k in (-1, 1) for j in (-h*1.3, h*1.3)]
        r0 = [(*vs[i], zm-.3) for i in (0, 1, 3, 2)]; r1 = [(*(q+v*k*L+u*j), zm+h) for k, j in ((-1, -.12), (-1, .12), (1, .12), (1, -.12))]
        cut(o, mesh_obj([r0, r1], CAST))
    return o
for c in CLIPS: add(body, clip(*c))
body.name = body.data.name = 'Housing'

# ------------------------------------------------------------------ D+ INSULATOR (separate part)
c = np.array(D['c']); zc_ = Z['ceil']+SLOPE*c[1]
ins = prism([(-30.8, -53.3, 1), (-23.0, -58.5, 2.0), (-14.2, -57.6, 4.0), (-12.8, -42.6, 1.5), (-15, -42.0, 2), (-22.0, -45.0, 3), (-30.8, -49.8, 1.0)], [(D['flange_z'], -.4), (D['flange_z']+.4, 0), (zc_-.02, 0)], PLAST)
shoe = prism((c, 7.35), [(D['shoe_z'], -.7), (D['shoe_z']+.25, -.2), (D['shoe_z']+.8, 0), (D['flange_z']+1, 0)], PLAST)
hexa = [(c[0]-.65+4.55*cos(radians(a)), c[1]+.2+4.55*sin(radians(a)), .3) for a in range(0, 360, 60)]   # bolt-head pocket
cut(shoe, prism(hexa, [(20, .6), (D['shoe_z'], .5), (D['shoe_z']+.6, 0), (D['flange_z']+.01, 0)], PLAST))
cut(shoe, prism([(-34, -54.2, .3), (-22, -54.8, .3), (-22, -49.2, .3), (-34, -49.6, .3)], [(20, 0), (D['flange_z']+.01, 0)], PLAST))
add(ins, shoe, prism((c, D['tube']), [(zc_-2, -.15), (D['tube_z']-.5, -.15), (D['tube_z']-.1, -.4), (D['tube_z'], -.8)], PLAST))
cut(ins, prism((c, D['bore']), [(20, 0), (D['tube_z']-.5, 0), (D['tube_z']+.05, .5), (60, .6)], PLAST))
ins.name = ins.data.name = 'D_plus_insulator'

# ------------------------------------------------------------------ FINISH: cleanup, machined faces, UV, normals
def machined_face(p, n):
    if n[2] < .99: return False
    if abs(p[2]-47.5) < .15 and hypot(p[0]-D['c'][0], p[1]-D['c'][1]) < 9: return True
    x, y, r = BOSS['Bplus'][:3]
    return abs(p[2]-Z['rib']) < .15 and hypot(p[0]-x, p[1]-y) < r
UV_TILE = 40.0   # mm per texture repeat
for o in (body, ins):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0002); bmesh.ops.dissolve_degenerate(bm, dist=.0002, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
    slots = [m.name for m in o.data.materials]; uv = bm.loops.layers.uv.new('UVMap')
    if o is body:
        if MACH.name not in slots: o.data.materials.append(MACH); slots.append(MACH.name)
    for f in bm.faces:
        f.smooth = True
        if o is body and machined_face(f.calc_center_median(), f.normal): f.material_index = slots.index(MACH.name)
        n = [abs(q) for q in f.normal]; k = n.index(max(n)); i, j = ((1, 2), (0, 2), (0, 1))[k]
        for l in f.loops: l[uv].uv = (l.vert.co[i]/UV_TILE, l.vert.co[j]/UV_TILE)
    for ed in bm.edges:
        ed.smooth = len(ed.link_faces) == 2 and ed.calc_face_angle(0) < radians(35)
    bad = sum(len(ed.link_faces) != 2 for ed in bm.edges)
    print('PART', o.name, 'tris', len(bm.faces), 'non-manifold edges', bad, 'materials', slots, 'volume cm3 %.1f' % (bm.calc_volume()/1000))
    bm.to_mesh(o.data); bm.free()
    o.data.transform(__import__('mathutils').Matrix.Scale(.001, 4)); o.data.update()
    w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.mode = 'FACE_AREA'; w.weight = 50

# ------------------------------------------------------------------ PROCEDURAL MATERIALS
def noise(n, cells, seed):
    """tileable band-limited noise: random spectrum around a spatial frequency (cells per tile)"""
    rng = np.random.default_rng(seed); fx = np.fft.fftfreq(n)*n; q = np.hypot(*np.meshgrid(fx, fx))
    s = np.exp(-((np.log(np.maximum(q, .1)/cells))**2)/.35)/np.maximum(q, 1)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n)))*s).real; return a/a.std()
def image(name, rgb, colour):
    n = rgb.shape[0]; im = bpy.data.images.new(name, n, n, alpha=False); im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    im.pixels.foreach_set(np.dstack([rgb, np.ones((n, n))]).astype('f4').ravel()); im.pack(); return im
def material(m, col, metal, rough, cells, bump, rvar, cvar, seed, N=512):
    h = .6*noise(N, cells, seed)+.4*noise(N, cells*2.5, seed+1); big = noise(N, 5, seed+2)
    gx, gy = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*bump, (np.roll(h, -1, 0)-np.roll(h, 1, 0))*bump
    nn = np.dstack([-gx, -gy, np.ones_like(h)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    r = np.clip(rough+rvar*(.6*big+.4*h), .05, 1); c = np.clip(np.array(col)*(1+cvar*(.7*big+.3*h))[..., None], 0, 1)
    m.use_nodes = True; T = m.node_tree; P = T.nodes['Principled BSDF']; P.inputs['Metallic'].default_value = metal
    def tex(im): t = T.nodes.new('ShaderNodeTexImage'); t.image = im; return t.outputs[0]
    T.links.new(tex(image(m.name+'_color', c, True)), P.inputs['Base Color'])
    s = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(tex(image(m.name+'_rough', np.dstack([np.ones_like(r), r, np.full_like(r, metal)]), False)), s.inputs[0])
    T.links.new(s.outputs[1], P.inputs['Roughness']); T.links.new(s.outputs[2], P.inputs['Metallic'])
    nm = T.nodes.new('ShaderNodeNormalMap'); T.links.new(tex(image(m.name+'_normal', nn*.5+.5, False)), nm.inputs['Color']); T.links.new(nm.outputs[0], P.inputs['Normal'])
material(CAST, (.79, .79, .78), 1.0, .50, 85, .10, .014, .006, 1)          # die-cast, slightly grainy matt grey
material(MACH, (.88, .88, .875), 1.0, .30, 80, .04, .008, .004, 11)         # turned / drilled faces
material(PLAST, (.10, .095, .09), 0.0, .55, 50, .10, .04, .05, 21)         # moulded phenolic insulator

bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True, export_normals=True, export_tangents=False,
                          export_image_format='AUTO', export_animations=False)
print('saved', OUT)
