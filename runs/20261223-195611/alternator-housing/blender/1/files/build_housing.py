"""Parametric alternator end housing.  Run:  blender -b --python build_housing.py
All dimensions in millimetres, Z up while modelling (glTF export converts to Y up, metres).
Every solid is a loft of a 2-D outline (circle / rounded polygon / sector) with built-in edge
fillets; the casting is assembled from them with boolean operations. Edit P or the feature
tables and re-run."""
import bpy, math, os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ parameters
P = dict(
    axis=(-0.55, -21.6),                        # barrel axis
    barrel_r=65.65, barrel_draft=0.6,           # outer radius at z=0, reduction up to the deck
    skirt_r=68.72, skirt_z=(-3.6, -0.3),        # wider lower skirt and its conical transition
    deck_z=43.45, deck_round=3.0,
    plate_z=(35.35, 47.42), plate_round=1.6,    # triangular ear plate
    rim_z=-14.75, tilt=0.0108,                  # mating face height at y=0; inner tooling tilt dz/dy
    cav_r=61.75, cav_draft=0.35, ceiling_z=39.67, ceiling_fillet=2.6,
    spigot_r=66.2, spigot_z=-4.3,               # locating bore at the open end
    head_c=(-0.45, -22.0), head_r=(69.4, 69.85), # thick wall sector below the ear (outer)
    head_in_r=(65.35, 64.0), head_spigot_r=67.55, head_ang=(43.3, 135.2),
    butt_draft=1.1,
    hub_c=(-0.42, -21.7), hub_r=21.75, hub_z=58.3, hub_round=1.9,
    bore_c=(-0.42, -21.95), bore_r=16.0, bore_z=52.05, bore2_r=10.0, bore2_z=53.25,
    ear_c=(1.3, 63.5), ear_r=13.8, ear_pad_r=12.6, ear_pad_z=48.0, bush_r=(5.0, 7.0), bush_z=(35.85, 48.15),
    recess_r=61.3,                              # arc of the sunk deck inside the ear plate
    rib_z=47.42, tray_floor_z=30.3, tray_draft=.5, tray_ceiling_z=26.05,
    lug_r=7.65, lug_z=5.35, lug_hole_r=2.55,
)
LUGS = [((60.5, 12.55), 215), ((-60.0, 14.95), 325), ((-1.85, -91.2), 90)]       # centre, direction to barrel
BUTTRESS = [[(-47.9,27.6),(-54.5,20.0,3),(-53.5,15.0,1.5),(-44,11),(-41,24)], [(49.3,25.2),(55.4,17.8,3),(54.5,13.4,1.5),(44,10),(41,22)]]  # corner posts, ear plate to lugs
CORNERS = [[(-53.2,16.8),(-56.5,10.6,2),(-48.6,6.0),(-46.8,9.2),(-51.6,13.4,1.5)], [(54.2,14.8),(57.2,8.0,2),(49.3,3.7),(47.4,7.0),(52.4,11.4,1.5)]]  # pads joining ribs and plate
# sunk terminal tray: outline of each compartment at deck level, edge radius at the deck
TRAY = [([(0.6,-43.4,2),(15.4,-43.5,3.6),(41.0,-71.4),(62,-95),(3,-95),(3,-86.4),(10.3,-86.4,5),(10.3,-62.4,4.5),(0.6,-61.9,2.5)], .9),
        ([(-13.35,-61.3,1.8),(-13.35,-86.4,5),(-6,-86.4),(-6,-97),(-40,-99),(-21.7,-63.9,6)], .9),
        ([(-2.95,-45.4,1.4),(-5.7,-45.4,2.4),(-9.0,-49.4,3),(-8.8,-55.0,6),(-11.3,-59.6,1.8),(-8.0,-62.3,2.2),(-2.95,-61.9,2.2)], .5)]
VENTS = {   # outline corners (x, y, corner radius)
 'vent_NW': [(-40.8,19.6,4.2),(-26.6,31.4,45),(-9.2,36.6,4.6),(-4.4,8.6,4.4),(-13.8,7.4,30),(-21.6,0.4,4.2)],
 'vent_NE': [(10.2,36.0,4.6),(27.5,30.6,45),(41.4,18.2,4.2),(22.2,-0.6,4.2),(14.6,6.6,30),(5.0,8.6,4.4)],
 'vent_E':  [(30.1,-28.2,3.6),(55.8,-33.9,4.6),(52.2,-46.5,50),(44.1,-58.0,4.4),(23.7,-41.3,4.0)],
 'vent_SW': [(-39.2,-44.9,5.0),(-32.4,-54.2,18),(-24.0,-58.3,3.4),(-29.0,-69.6,5.5),(-36.6,-67.0,14),(-49.3,-54.2,5.5)]}
# ribs: start, end, (z_bottom, z_top), half width at base, half width at the top
RIBS = [((0.35,-8),(0.30,45),47.42,3.95,2.3), ((-15,-12.15),(-51.9,9.32),47.42,3.3,1.7),
        ((13,-14.2),(52.3,7.3),47.42,3.3,1.7), ((10,-32.3),(42.1,-65.3),47.42,3.0,1.35),
        ((-15,-29.1),(-54.3,-50.0),47.42,2.9,1.45), ((14,-22.45),(62.6,-22.75),45.25,2.95,2.3)]
# bosses on the deck: centre, r at base, z_top, bore r, underside ring r, underside ring z
BOSSES = {'boss_NW':((-39.05,1.85),9.0,47.40,6.29,8.75,38.75), 'boss_NE':((39.07,0.10),9.0,47.40,6.29,8.75,38.65),
          'boss_E':((50.5,-22.6),8.9,47.45,4.2,7.4,35.6), 'boss_N':((0.45,23.55),5.95,47.45,2.05,7.4,35.95)}
# square terminal sockets: outer x0,x1,y0,y1 / inner x0,x1,y0,y1 / hole centre / bump centre, r / underside z / z bottom
SOCKETS = {'socket_W':((-65.15,-41.0,-32.45,-8.6),(-61.5,-44.25,-29.25,-11.85),(-53.05,-20.45),((-41.4,-20.85),4.0),26.3),
           'socket_S':((-13.55,10.5,-86.6,-62.2),(-10.05,7.2,-82.8,-65.6),(-1.5,-74.15),((-1.25,-62.2),4.0),26.0)}
SOCKET_TOP, SOCKET_FLOOR, SOCKET_SPOT, SOCKET_HOLE = 50.38, 36.25, 35.5, 5.0
# spring-clip mounts inside: centre, direction angle of the bar, side of the stem, base z
CLIPS = [((8.65,-50.75),90,1,26.2),((-10.95,-50.6),90,-1,26.2),((-31.1,-26.5),26.7,-1,39.4),((-22.0,-43.8),26.7,1,39.3)]
EJECTOR = [(6.8,34.5,3.0),(-6,34.5,3.0),(19.6,-5.7,4.0),(34.3,-22.1,3.9),(-25.9,-6.4,3.9),(-26.8,-34.9,2.9),
           (-51.2,-38.3,4.0),(-1.9,-50.8,2.9),(21,53,3.7),(-18.9,53.7,4.0)]

# ------------------------------------------------------------------ outlines: f(offset) -> CCW points
def circ(c, r, n=None):
    n = n or max(32, min(160, int(r*3.2)//8*8))
    a = np.arange(n)*2*np.pi/n
    return lambda d: np.c_[c[0]+(r+d)*np.cos(a), c[1]+(r+d)*np.sin(a)]
def rpoly(V):
    """polygon with a fillet radius per corner: V=[(x,y,r),...]"""
    V = np.array([v if len(v) == 3 else (*v, 0) for v in V], float); p, R = V[:,:2], V[:,2]
    if sum(p[i-1,0]*p[i,1]-p[i,0]*p[i-1,1] for i in range(len(p))) < 0: p, R = p[::-1], R[::-1]
    m = len(p)
    def f(d):
        e = np.roll(p,-1,0)-p; e /= np.linalg.norm(e,axis=1)[:,None]; nrm = np.c_[e[:,1],-e[:,0]]
        q = []
        for i in range(m):                      # shifted corner
            a, b = nrm[i-1], nrm[i]; q.append(p[i]+d*(a+b)/(1+a@b))
        q = np.array(q); L = np.linalg.norm(np.roll(q,-1,0)-q,axis=1)
        turn = np.array([math.atan2(e[i-1,0]*e[i,1]-e[i-1,1]*e[i,0], e[i-1]@e[i]) for i in range(m)])
        r = np.array([max(0.02, R[i]+(d if turn[i] > 0 else -d)) if R[i] > 0 else 0 for i in range(m)])
        t = r*np.abs(np.tan(turn/2))
        for i in range(m):                      # keep neighbouring fillets from overlapping
            j = (i+1) % m; s = t[i]+t[j]
            if s > .98*L[i]:
                k = min(t[i], .49*L[i]) if t[i] < t[j] else .98*L[i]-min(t[j], .49*L[i])
                t[i], t[j] = k, .98*L[i]-k
        o = []
        for i in range(m):
            if R[i] <= 0: o.append(q[i]); continue
            n = max(2, int(math.degrees(abs(turn[i]))/11)+1)
            r_ = t[i]/max(1e-9, abs(math.tan(turn[i]/2))); s = np.sign(turn[i])
            c = q[i]-e[i-1]*t[i]-nrm[i-1]*s*r_; a0 = math.atan2(*(nrm[i-1]*s)[::-1])
            for k in range(n+1):
                a = a0+turn[i]*k/n; o.append(c+r_*np.array([math.cos(a), math.sin(a)]))
        return np.array(o)
    return f
def rect(x0, x1, y0, y1, r, rlow=None): return rpoly([(x0,y0,rlow or r),(x1,y0,rlow or r),(x1,y1,r),(x0,y1,r)])
def capsule(a, b, w, n=10):
    a, b = np.array(a,float), np.array(b,float); t = math.atan2(*(b-a)[::-1])
    A = np.r_[np.linspace(t-np.pi/2,t+np.pi/2,n+1), np.linspace(t+np.pi/2,t+1.5*np.pi,n+1)]
    C = np.r_[np.repeat([b],n+1,0), np.repeat([a],n+1,0)]
    return lambda d: C+max(.05,w+d)*np.c_[np.cos(A),np.sin(A)]
def land(c, r0, r1, a0, a1, rc):
    """annular sector whose two inner corners are rounded with rc"""
    k = math.degrees(1.6*rc/r0); at = lambda r, a: (c[0]+r*math.cos(math.radians(a)), c[1]+r*math.sin(math.radians(a)))
    inn = [at(r0, a) for a in np.linspace(a1-k, a0+k, max(3, int((a1-a0)/2.5)))]
    return rpoly([(*at(r1,a0),0), (*at(r1,(a0+a1)/2),0), (*at(r1,a1),0), (*at(r0,a1),rc)]+inn+[(*at(r0,a0),rc)])
def sector(c, r0, r1, a0, a1):
    n = max(3, int((a1-a0)/2)); a = np.radians(np.linspace(a0,a1,n+1)); u = np.c_[np.cos(a),np.sin(a)]
    return lambda d: np.r_[np.array(c)+(r1+d)*u, np.array(c)+(r0-d)*u[::-1]]

# ------------------------------------------------------------------ solids
MATS = {}; COL = None
def loft(rings, mat='cast'):
    """rings: list of (n,3) arrays, bottom to top"""
    n = len(rings[0]); V = np.vstack(rings); F = [tuple(range(n))[::-1], tuple(range((len(rings)-1)*n, len(rings)*n))]
    for k in range(len(rings)-1):
        for i in range(n):
            j = (i+1) % n; F.append((k*n+i, k*n+j, k*n+n+j, k*n+n+i))
    me = bpy.data.meshes.new('t'); me.from_pydata(V.tolist(), [], F); me.materials.append(MATS[mat])
    return bpy.data.objects.new('t', me)
def levels(L, shape, mat='cast', tilt=0.0):
    out = []
    for z, d in L:
        p = shape(d); out.append(np.c_[p, np.full(len(p), z)+tilt*p[:,1]])
    return loft(out, mat)
def arc(r, n=4): return [(r*(1-math.cos(a)), r*(1-math.sin(a))) for a in np.linspace(0, np.pi/2, n+1)]
def ext(shape, z0, z1, bot=0, top=0, fbot=0, ftop=0, draft=0, mat='cast', tilt=0.0, sink=1.0):
    """extrusion; bot/top = convex edge radius, fbot/ftop = outward flare (concave fillet),
    draft = outline shrink from bottom to top"""
    lo = [(z0+h, -o) for h, o in arc(bot)] if bot else [(z0-sink, fbot)]+[(z0+h, o) for h, o in arc(fbot)] if fbot else [(z0, 0)]
    hi = [(z1-h, -o) for h, o in arc(top)][::-1] if top else [(z1-h, o) for h, o in arc(ftop)][::-1]+[(z1+sink, ftop)] if ftop else [(z1, 0)]
    L = lo+hi; return levels([(z, d-draft*(z-z0)/(z1-z0)) for z, d in L], shape, mat, tilt)
def drill(c, r, z0, z1, mat='machined', cs0=0, cs1=0, n=None, pitch=0):
    """hole tool; cs0/cs1 = 45 deg countersink at bottom/top; pitch>0 adds thread grooves"""
    L = [(z0-1, cs0), (z0, cs0), (z0+cs0, 0)] if cs0 else [(z0-1, 0)]
    if pitch:
        z = z0+cs0+.3
        while z+pitch < z1-cs1: L += [(z, 0), (z+pitch*.5, pitch*.42)]; z += pitch
        L += [(z, 0)]
    L += [(z1-cs1, 0), (z1, cs1), (z1+1, cs1)] if cs1 else [(z1+1, 0)]
    return levels(L, circ(c, r, n), mat)
def boolean(a, tools, op):
    for t in tools if isinstance(tools, (list, tuple)) else [tools]:
        for o in (a, t):
            if o.name not in COL.objects: COL.objects.link(o)
        m = a.modifiers.new('b', 'BOOLEAN'); m.object, m.operation, m.solver = t, op, 'MANIFOLD'; m.material_mode = 'TRANSFER'
        me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        if not len(me.polygons): raise RuntimeError('boolean failed')
        a.modifiers.clear(); old = a.data; a.data = me; bpy.data.meshes.remove(old); bpy.data.objects.remove(t)
    return a
add = lambda a, *t: boolean(a, t, 'UNION')
cut = lambda a, *t: boolean(a, t, 'DIFFERENCE')

# ------------------------------------------------------------------ procedural materials
def noise(n, beta, lo, hi, seed):
    """tileable band-limited noise, zero mean, unit variance"""
    rng = np.random.default_rng(seed); f = np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n, np.fft.fftfreq(n)*n)); f[0,0] = 1
    A = f**-beta*((f >= lo) & (f <= hi)); x = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*A).real
    return (x-x.mean())/x.std()
def image(name, rgb, data):
    n = rgb.shape[0]; im = bpy.data.images.new(name, n, n, alpha=False)
    if data: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.dstack([np.clip(rgb,0,1), np.ones((n,n))]).astype(np.float32).ravel()); im.pack(); return im
def material(name, color, metal, rough, h=None, k=0, dcol=0, drough=0, tone=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Base Color'].default_value = (*color, 1)
    if h is not None:
        gx = (np.roll(h,-1,1)-np.roll(h,1,1))*k; gy = (np.roll(h,-1,0)-np.roll(h,1,0))*k; l = np.sqrt(gx**2+gy**2+1)
        t = N.new('ShaderNodeTexImage'); t.image = image(name+'_normal', np.dstack([-gx/l, -gy/l, 1/l])*.5+.5, True)
        nm = N.new('ShaderNodeNormalMap'); K.new(t.outputs[0], nm.inputs['Color']); K.new(nm.outputs[0], b.inputs['Normal'])
        t = N.new('ShaderNodeTexImage'); srgb = np.where(np.array(color) < .0031308, np.array(color)*12.92, 1.055*np.array(color)**(1/2.4)-.055)
        t.image = image(name+'_color', srgb*(1+dcol*tone[..., None]), False); K.new(t.outputs[0], b.inputs['Base Color'])
        o = np.ones_like(h); t = N.new('ShaderNodeTexImage'); t.image = image(name+'_metalrough', np.dstack([o, rough+drough*tone, o*metal]), True)
        s = N.new('ShaderNodeSeparateColor'); K.new(t.outputs[0], s.inputs[0]); K.new(s.outputs[1], b.inputs['Roughness']); K.new(s.outputs[2], b.inputs['Metallic'])
    return m
def materials():
    n = 1024; g = noise(n,.35,24,190,1); g = np.sign(g)*np.abs(g)**1.2; tone = .45*noise(n,.9,5,90,2)+.55*g; tone /= tone.std()
    MATS['cast'] = material('Cast aluminium', (.52,.525,.53), .9, .56, g, .11, .02, .025, tone)
    y = noise(n,.2,6,400,3).mean(1)[:,None]*np.ones((1,n)); y = y/y.std(); t2 = .6*y+.4*noise(n,1.,2,80,4)
    MATS['machined'] = material('Machined aluminium', (.72,.725,.73), 1., .32, y, .05, .02, .03, t2/t2.std())
    MATS['steel'] = material('Zinc-plated steel', (.60,.59,.56), 1., .36)
def box_uv(ob, tile=40.0):
    me = ob.data; uv = me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        a = max(range(3), key=lambda i: abs(p.normal[i])); s = 1 if p.normal[a] >= 0 else -1
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((c.y*s, c.z) if a == 0 else (-c.x*s, c.z) if a == 1 else (c.x*s, c.y))[0]/tile, (c.z if a < 2 else c.y)/tile

# ------------------------------------------------------------------ model
def build():
    p = type('P', (), P); C = p.axis; T = p.tilt
    inside = lambda c, ang, d: (c[0]+d*math.cos(math.radians(ang)), c[1]+d*math.sin(math.radians(ang)))
    # --- outer body
    s0, s1 = p.skirt_z; big = circ(C, p.barrel_r, 192); zb = -18
    top = [(p.deck_z-h, -o-p.barrel_draft) for h, o in arc(p.deck_round, 6)][::-1]
    body = levels([(zb, p.skirt_r-p.barrel_r), (s0-.5, p.skirt_r-p.barrel_r), (s0+.3, p.skirt_r-p.barrel_r-.35), (s1, .0)]+top, big)
    head = sector(p.head_c, 50, p.head_r[0], *p.head_ang)
    add(body, levels([(zb, 0), (0, 0), (p.plate_z[0]+.7, p.head_r[1]-p.head_r[0])], head))
    # ear plate: tangent tip arc + straight flanks + corners at the lugs, minus the sunk arc of the deck
    ex, ey = p.ear_c; tip = [(ex+p.ear_r*math.cos(math.radians(a)), ey+p.ear_r*math.sin(math.radians(a))) for a in range(40, 141, 5)]
    plate = ext(rpoly(tip+[(-48.2,28.0,3),(-54.6,20.2,3),(-53.7,15.4,3),(-56.9,10.4,2),(-49.0,5.0),(0,-20),(49.5,3.2),(57.6,7.8,2),(54.7,13.8,3),(55.5,18.0,3),(49.6,25.6,3)]),
                *p.plate_z, bot=.6, top=p.plate_round, draft=.45)
    for b in BUTTRESS: add(plate, levels([(zb,p.butt_draft),(p.plate_z[0],0),(p.plate_z[1]-2,0),(p.plate_z[1]-1.9,-1)], rpoly(b)))
    z0, z1 = p.deck_z, p.plate_z[1]
    cut(plate, levels([(20,0),(z0,0),(z0+.12,.55),(z0+.6,1.05),(z0+2.6,2.0),(z1-1,2.45),(z1-.3,2.9),(z1,3.6),(z1+3,3.6)], circ(C, p.recess_r, 160)))
    cut(plate, ext(circ(C, 63, 120), 20, z0-.2))
    add(body, plate, ext(rpoly([(-9,64),(-14.6,67.5,.8),(-45.7,32.5,.8),(-42,30)]), p.plate_z[0], 42.3, top=.8))
    for c, a in LUGS: add(body, ext(capsule(c, inside(c, a, 9), p.lug_r, 14), zb, p.lug_z, top=1.4, draft=.25))
    # sunk terminal tray and the small pocket beside its rib
    tz = p.tray_floor_z
    for outline, r in TRAY:
        f = rpoly(outline); cut(body, ext(lambda d, f=f: f(d-p.tray_draft), tz, p.deck_z, bot=1.4, ftop=r, draft=-p.tray_draft))
    # hub with the two hole notches
    hub = ext(circ(p.hub_c, p.hub_r, 128), p.deck_z, p.hub_z, top=p.hub_round, fbot=1.3)
    cut(hub, ext(circ((-19.6,-31.6),2.3), p.rib_z, 60, bot=.4), ext(circ((-1.1,-43.6),1.95), SOCKET_TOP, 60, bot=.4)); add(body, hub)
    # ribs and deck bosses
    for a, b, zt, w0, w1 in RIBS:
        zd = p.deck_z; h = zt-zd
        add(body, levels([(zd-3.2,w0-w1+.55),(zd,w0-w1+.55),(zd+.25,w0-w1+.2),(zd+.8,w0-w1-.1),(zt-.42*h,(w0-w1)*.62),(zt-.16*h,(w0-w1)*.22),(zt-.04*h,-.35),(zt,-1.05)], capsule(a, b, w1)))
    for c in CORNERS: add(body, ext(rpoly(c), p.deck_z-3, p.rib_z-.01, top=1.2))
    for c, r, zt, *_ in BOSSES.values(): add(body, ext(circ(c, r, 64), p.deck_z, zt, top=1.0, fbot=1.1))
    dc = (-19.1, -52.3); add(body, ext(circ(dc, 9.0, 64), p.deck_z, 47.45, top=.6, fbot=1.0))
    # rib of the south socket, reaching down to the tray, and tray pads
    add(body, ext(capsule((-1.18,-40),(-1.18,-64),2.4), 28, SOCKET_TOP, top=.9, draft=.7), ext(circ((-1.1,-43.7),3.3), 28, SOCKET_TOP, top=.6),
        ext(circ((21.2,-61.0),9.1,72), tz, 34.3, top=.9, fbot=1.0), ext(circ((17.15,-73.75),6.1), tz, 34.3, top=.9, fbot=1.0))
    for o, i, h, (bc, br), zu in SOCKETS.values():
        base = p.deck_z if o[0] < -60 else tz
        add(body, ext(rect(*o, 4.6, 4.6 if o[0] < -60 else 5.6), base-6 if o[0] < -60 else base-2, SOCKET_TOP, top=.9), ext(circ(bc, br), base-1.5, SOCKET_TOP, top=.9))
        add(body, levels([(base-.5,1.2),(base,1.2),(base+.3,.6),(base+1.2,0)], rect(o[0]+5.5, *o[1:], 4.6)) if o[0] < -60 else ext(rect(o[0]+.1,o[1]-.1,-80,o[3]-.1,4), base, base+2, fbot=1.2))
    # keep the deck fillets of the west socket / ribs inside the barrel silhouette
    trim = ext(circ(C, 90, 96), 8, 70); cut(trim, levels([(0,.01),(p.deck_z-p.deck_round,.01-p.barrel_draft),(75,.01-p.barrel_draft)], big), ext(rpoly([(-70,60),(-70,14.2),(-50,14.2),(-30,-5),(30,-5),(50,12.6),(70,12.6),(70,60),(20,100),(-20,100)]), 0, 80)); cut(body, trim)
    # --- cavity tool = barrel bore + head sector + spigot - sunk tray - west socket block
    cz = p.ceiling_z; bore = circ(C, p.cav_r, 192); D = -p.cav_draft
    cav = levels([(-30,.85),(p.spigot_z,.85),(p.spigot_z+.4,.1)]+[(cz-h, D-o) for h, o in arc(p.ceiling_fillet, 6)][::-1], bore, tilt=T)
    r0, r1 = p.head_in_r
    add(cav, levels([(-12,.3),(-2,0)]+[(cz+.02-h, r1-r0-o) for h, o in arc(p.ceiling_fillet, 6)][::-1], sector(C, 40, r0, *p.head_ang), tilt=T))
    tc = p.tray_ceiling_z+.55; w = SOCKETS['socket_W']
    cut(cav, ext(rpoly([(-12.9,-39.8,1.5),(15.6,-40.3,3.6),(40.4,-67.3,1),(62,-92),(-42,-96),(-22.7,-59.5,3),(-14.2,-58.3,2.5),(-12.9,-55,2)]), 22, cz, ftop=1.6, tilt=T),
             ext(rpoly([(-75,-31.0),(-43.3,-31.1,3.6),(-43.2,-9.8,1.8),(-75,-9.6)]), w[4]+.25, cz, bot=.8, ftop=1.2, tilt=T))
    add(cav, levels([(0,-.05)]+[(tc-h, -.3-o) for h, o in arc(2.0)][::-1], bore, tilt=T))
    sp = circ(C, p.spigot_r, 192); spig = levels([(-30,0),(p.spigot_z,0),(-.3,p.cav_r-p.spigot_r-.1)], sp, 'machined', T)
    pads = [(15.7, 44.0), (134.5, 161.3), (253.8, 283.3)]          # lands left at full thickness next to the lugs
    cut(spig, ext(sector(C, 45, 75, p.head_ang[0]+.15, p.head_ang[1]-.15), -40, 5), *[ext(land(C, p.cav_r+.85, 75, a0, a1, 2.4), -40, 5) for a0, a1 in pads])
    hs = sector(C, 40, p.head_spigot_r, p.head_ang[0]+.3, p.head_ang[1]-.3)
    add(cav, spig, levels([(-30,.0),(-5,-.4),(-3.6,-.6),(-2.4,p.head_in_r[0]-p.head_spigot_r)], hs, 'machined', T))
    cut(body, cav)
    # bearing seat, open end face
    cut(body, levels([(30,.5),(39.35,.5),(39.9,0),(p.bore_z,0)], circ(p.bore_c, p.bore_r, 128), 'machined'), levels([(30,0),(p.bore2_z,0)], circ(p.bore_c, p.bore2_r, 96), 'machined'))
    cut(body, levels([(-60,0),(p.rim_z,0)], circ(C, 100, 64), 'machined', T))
    for V in VENTS.values():
        dz = T*np.mean([q[1] for q in V]); cut(body, levels([(25,.7),(39.5+dz,.7),(39.9+dz,.2),(40.7+dz,-.2),(41.7,-.45),(42.8,-.45),(43.2,-.35),(43.5,0),(60,0)], rpoly(V)))
    # --- features on the inside
    for c, r, zt, rb, ru, zu in BOSSES.values():
        d = .8 if zu < 37 else .35; add(body, ext(circ(c, ru, 64), zu, cz+T*c[1], bot=d, ftop=.9 if zu < 37 else .4))
    add(body, ext(rpoly([(-11.5,-41.2),(-20,-44.6,1),(-30.8,-49.0,1.5),(-30.7,-53.6,1.5),(-22.6,-58.9,1),(-11.5,-57.5)]), 34.45, 41, bot=.5), ext(circ((-19.4,-52.3),6.45,56), 27.75, 40, bot=.5))
    add(body, ext(rpoly([(-15,-46.5),(-11.5,-45.5),(-11.5,-58.8),(-22.6,-59.3),(-21,-57)]), 27.85, 40))   # web between nut pocket and tray
    for c, a, side, z in CLIPS:
        u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); v = np.array([-u[1], u[0]])*side; c = np.array(c)
        q = lambda s, t, r=0: (*(c+u*s+v*t), r); s = 8.3
        bar = ext(capsule(q(-s,0)[:2], q(s,0)[:2], 1.6), z-3.8, z, bot=.45, ftop=.3)
        mid = ext(rpoly([q(-5.3,-1.65,.5),q(5.3,-1.65,.5),q(5.3,1.6,.5),q(-5.3,1.6,.5)]), z-6.75, z, bot=.4)
        cut(mid, ext(rpoly([q(-1.9,-.1),q(1.4,-.1),q(1.4,3),q(-1.9,3)]), z-9, z-5.7))
        stem = ext(rpoly([q(-2.5,-1),q(2.5,-1),q(2.5,5.95,.8),q(-2.5,5.95,.8)]), z-3.8, z, bot=.45, ftop=.5)
        lip = ext(rpoly([q(-2.5,0),q(2.5,0),q(2.5,2.6,.5),q(-2.5,2.6,.5)]), z-5.75, z, bot=.3)
        add(body, bar, stem, lip, mid)
    # --- openings
    for tri in ([(-13.2,60.0,2.6),(-7.0,49.0,2.4),(-21.6,46.6,2.8)], [(15.2,59.6,2.6),(23.0,45.4,2.6),(8.2,48.6,2.4)]):
        cut(body, levels([(43.4,-1.9),(43.6,-1.2),(44.2,-.6),(46,0),(47,.45),(47.6,1.1),(52,1.1)], rpoly(tri)))
    for (c, r, zt, rb, ru, zu), nm in zip(BOSSES.values(), BOSSES):
        cut(body, drill(c, rb, zu, zt, 'machined', cs0=.25, cs1=.55 if rb < 5 else .15, n=56, pitch=.8 if rb < 3 else 0))
    for o, i, h, b, zu in SOCKETS.values():
        cut(body, ext(rect(*i, 1.5), SOCKET_FLOOR, 60, draft=-.25), levels([(SOCKET_SPOT,0),(40,0)], circ(h, 8.27, 64), 'machined'),
            levels([(zu-3,1.75),(zu,1.75),(zu+2.9,.1),(40,0)], circ(h, SOCKET_HOLE, 56), 'machined'))
    cut(body, drill((21.15,-61.0), 6.33, 26, 34.3, cs0=.2, cs1=.2, n=64), drill((17.1,-73.8), 2.15, 26, 34.3, cs0=.2, cs1=.35, n=40, pitch=.8),
        levels([(42.45,0),(60,0)], circ(dc, 6.02, 56), 'machined'), levels([(20,0),(60,0)], circ((-19.35,-52.35), 2.68, 40), 'machined'),
        ext(circ((-19.4,-52.3), 4.65, 6), 20, 35.1, mat='cast'), ext(rpoly([(-19.4,-49.9),(-19.4,-54.7),(-27,-54.0),(-27,-49.3)]), 20, 34.4))
    for c in ((10.54,-15.57), (-.68,-34.17), (-11.11,-15.12)): cut(body, levels([(56.1,-.9),(56.25,-.7),(57.6,0),(58.0,.25),(60,.5)], circ(c, 1.95, 32)))
    cut(body, drill((-.58,-21.4), 1.72, 50, 58.3, n=32))
    cut(body, *[ext(circ(c, r, 28), a, b) for c, r, a, b in (((-19.6,-31.4),1.55,44.5,60), ((-20.1,-31.7),1.55,30,42), ((-1.1,-43.6),1.5,47.9,60), ((-1.4,-44.2),1.65,20,28.3))])
    for c, _ in LUGS: cut(body, drill(c, p.lug_hole_r, p.rim_z+T*c[1], p.lug_z, cs0=1.2, cs1=.2, n=40, pitch=1.0))
    for x, y, r in EJECTOR: z = (34.62+.0131*y if y > 45 else tc if y < -45 and x > -12 else cz)+T*y*(y < 45); cut(body, levels([(z-2,0),(z+.15,0)], circ((x,y), r, 36)))
    # --- ear: raised pads, seat for the steel bush
    add(body, levels([(46,.8),(47.42,.8),(p.ear_pad_z-.12,-.3),(p.ear_pad_z,-1)], circ(p.ear_c, p.ear_pad_r, 96)))
    b0, b1 = p.bush_r; cut(body, levels([(20,0),(60,0)], circ(p.ear_c, b1, 72), 'machined'),
        levels([(47.55,0),(p.ear_pad_z+.05,.85),(60,.85)], circ(p.ear_c, b1, 72), 'machined'), levels([(20,.75),(35.95,.75),(36.0,0)], circ(p.ear_c, b1, 72), 'machined'))
    bush = ext(circ(p.ear_c, b1+.03, 72), *p.bush_z, bot=.25, top=.25, mat='steel'); cut(bush, drill(p.ear_c, b0, p.bush_z[0], p.bush_z[1], 'steel', cs0=.3, cs1=.3, n=72))
    ins = ext(circ((-19.17,-52.4), 4.08, 56), 42.4, 45.8, top=.5, mat='steel'); cut(ins, drill((-19.2,-52.4), 2.72, 42, 45.8, 'steel', cs1=.4, n=40))
    add(body, bush, ins)            # pressed-in steel parts: fused so no hidden faces remain, own material
    return {'Alternator_housing': body}

def finish(ob, name):
    ob.name = ob.data.name = name; me = ob.data
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0005)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    print(name, 'faces', len(bm.faces), 'nonmanifold edges', sum(not e.is_manifold for e in bm.edges), 'volume cm3 %.1f' % (bm.calc_volume()/1000))
    bm.to_mesh(me); bm.free(); print('mesh repaired by validate:', me.validate(verbose=False)); box_uv(ob)
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(32))
    m = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 60; m.mode = 'FACE_AREA'
    nm = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = nm; nm.name = name
    from mathutils import Matrix
    nm.transform(Matrix.Scale(.001, 4)); nm.update()

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.context.scene.collection
    materials(); parts = build()
    for n, o in parts.items():
        if o.name not in COL.objects: COL.objects.link(o)
        finish(o, n)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'result.blend'))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'result.glb'), export_format='GLB', export_yup=True, export_apply=True)
