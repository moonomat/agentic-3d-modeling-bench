"""Parametric bar stool with bent-plywood seat.
Run:  blender -b --python build_stool.py      (writes result.glb + stool.blend)
Edit PARAMS and re-run (or run from Blender's Text editor); everything is rebuilt.
Units are millimetres. Working axes: X right, Y up, Z front (as in the GLB).
"""
import bpy, os, math
import numpy as np
from concurrent.futures import ThreadPoolExecutor

PARAMS = dict(
    # overall envelope
    width=500.0, depth=500.0, height=650.0,
    # seat: one sheet of plywood, bent up at the back
    seat_width=381.0, seat_front_z=190.0, seat_back_z=-223.5,
    seat_under_y=578.0, seat_thick=15.4,
    lip_bend_radius=55.0,          # inner radius; the bend angle follows from the lip height
    seat_front_corner_r=33.0, seat_back_corner_r=19.0,
    seat_edge_round=1.0,
    # legs: outer faces straight and splayed, inner faces upright then tapered
    leg_top_x=150.0, leg_top_z=155.0,      # outer faces directly under the seat
    leg_top_wx=43.8, leg_top_wz=40.2,      # section above the knee
    leg_foot_wx=25.6, leg_foot_wz=24.1,    # section at the floor
    knee_y=503.0, knee_blend=22.0,         # centre and half length of the soft knee
    leg_round=1.6, foot_ease=1.2,
    # apron under the seat
    apron_h=49.5, apron_t=20.0, apron_inset=9.0,
    # stretchers (heights are centre lines)
    rail_h=29.0, rail_t=17.2,
    rail_fb_y=195.0, rail_side_y=236.0,
    rail_fb_inset=8.0, rail_side_inset=6.0,
    rail_round=1.5, joint_embed=2.5,
    # finish
    rough_seat=0.36, rough_edge=0.48, rough_solid=0.44,
    tex_w=4096, tex_h=2048, seed=11,
)
P = type('P', (), PARAMS)
try: HERE = os.path.dirname(os.path.abspath(__file__))
except NameError: HERE = bpy.path.abspath('//') or os.getcwd()
if HERE.endswith('.blend'): HERE = os.path.dirname(HERE)

# ------------------------------------------------------------------ mesh helper
class Mesh:
    def __init__(s): s.v=[]; s.f=[]; s.uv=[]; s.n=[]; s.m=[]
    def vert(s,p): s.v.append((p[0]/1000,-p[2]/1000,p[1]/1000)); return len(s.v)-1
    def face(s,idx,uvs,nrm,mat=0):
        # orient so that the winding agrees with the supplied normals
        p=[np.array(s.v[i]) for i in idx]
        ng=sum((np.cross(p[i]-p[0],p[i+1]-p[0]) for i in range(1,len(p)-1)),np.zeros(3))
        nb=[np.array((n[0],-n[2],n[1])) for n in nrm]
        if ng@sum(nb)<0: idx,uvs,nb=idx[::-1],uvs[::-1],nb[::-1]
        s.f.append(idx); s.uv+=uvs; s.n+=[n/np.linalg.norm(n) for n in nb]; s.m.append(mat)
    def build(s,name,mats,parent):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m)
        me.polygons.foreach_set('use_smooth',[True]*len(s.f))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(s.uv,float).ravel())
        me.update(); me.normals_split_custom_set([tuple(n) for n in s.n])
        ob=bpy.data.objects.new(name,me); ob.parent=parent
        bpy.context.scene.collection.objects.link(ob); return ob

# ------------------------------------------------------------- shape functions
def leg_outer(axis,y):
    """Half-distance from the centre to the outer leg face at height y."""
    H,t=(P.width/2,P.leg_top_x) if axis=='x' else (P.depth/2,P.leg_top_z)
    return H+(t-H)*(y-P.foot_ease)/(P.seat_under_y-P.foot_ease)
def leg_inner(axis,y):
    t,w,f=(P.leg_top_x,P.leg_top_wx,P.leg_foot_wx) if axis=='x' else (P.leg_top_z,P.leg_top_wz,P.leg_foot_wz)
    H=P.width/2 if axis=='x' else P.depth/2
    top=t-w; m=(H-f-top)/P.knee_y          # taper gradient below the knee
    d=P.knee_y-y; k=P.knee_blend
    s=0 if d<=-k else d if d>=k else (d+k)**2/(4*k)   # parabolic knee
    return top+m*s
def leg_w(axis,y): return leg_outer(axis,y)-leg_inner(axis,y)

def ring(wa,wb,r,n=4,inset=0):
    """Rounded rectangle 0..wa x 0..wb -> list of (a,b,na,nb,face,face)."""
    out=[]
    for k,(ca,cb,a0) in enumerate([(r,r,180),(wa-r,r,270),(wa-r,wb-r,0),(r,wb-r,90)]):
        for i in range(n+1):
            t=math.radians(a0+90*i/n); c,s=math.cos(t),math.sin(t)
            q=max(r-inset,.05)
            out.append((ca+q*c,cb+q*s,c,s))
    return out
# ring order: faces 0:b=0  1:a=wa  2:b=wb  3:a=0
def loft(M,rings,normals,uvf,n=4,caps=(True,True),mat=0):
    """rings[level][vertex] -> 3D point; uvf(level,vertex,face) -> uv."""
    N=4*(n+1); L=len(rings); id_=[[M.vert(p) for p in r] for r in rings]
    for l in range(L-1):
        for i in range(N):
            j=(i+1)%N; c,k=divmod(i,n+1)
            face=(c+3)%4 if k<n/2 else c           # split islands on the 45-degree line
            M.face([id_[l][i],id_[l][j],id_[l+1][j],id_[l+1][i]],
                   [uvf(l,i,face),uvf(l,j,face),uvf(l+1,j,face),uvf(l+1,i,face)],
                   [normals[l][i],normals[l][j],normals[l+1][j],normals[l+1][i]],mat)
    for l,on in ((0,caps[0]),(L-1,caps[1])):
        if not on: continue
        c=np.mean(rings[l],0); o=np.mean(rings[1 if l==0 else L-2],0)
        p=np.array(rings[l]); nn=np.cross(p[n+1]-p[0],p[2*(n+1)]-p[0]); nn=nn if nn@(c-o)>0 else -nn
        M.face(id_[l][:],[uvf(l,i,0) for i in range(N)],[nn]*N,mat)

# --------------------------------------------------------------- texture atlas
class Atlas:
    """Lays out face islands side by side: v runs along the grain."""
    def __init__(s,length): s.len=length+8; s.x=0; s.isl=[]
    def add(s,width,fn): s.isl.append([s.x+2,width,fn]); s.x+=width+4; return len(s.isl)-1
    def uv(s,i,u,l): return (s.isl[i][0]+u,(l+4)/s.len)      # u in mm until normalise()
    def normalise(s,mat):
        """Atlas width is only known once every part is added: scale u to 0..1."""
        for ob in bpy.context.scene.objects:
            if ob.type!='MESH': continue
            me=ob.data; ids=[i for i,m in enumerate(me.materials) if m==mat]; uv=me.uv_layers[0].data
            for p in me.polygons:
                if p.material_index in ids:
                    for k in p.loop_indices: uv[k].uv.x/=s.x

_T=np.random.default_rng(P.seed).random(1<<16).astype(np.float32)
def noise(x,y,z,seed):
    def sp(q):
        i=np.floor(q); f=(q-i).astype(np.float32); return i.astype(np.int64),f*f*(3-2*f)
    x,y,z=np.broadcast_arrays(x,y,z); (ix,fx),(iy,fy),(iz,fz)=sp(x),sp(y),sp(z)
    hx=[(ix+d)*73856093 for d in(0,1)]; hy=[(iy+d)*19349663 for d in(0,1)]; hz=[(iz+d)*83492791+seed*7919 for d in(0,1)]
    def g(a,b,c): h=hx[a]^hy[b]^hz[c]; return _T[(h^(h>>15))&0xFFFF]
    e=[]
    for c in(0,1):
        p=[g(0,b,c)*(1-fx)+g(1,b,c)*fx for b in(0,1)]; e.append(p[0]*(1-fy)+p[1]*fy)
    return e[0]*(1-fz)+e[1]*fz
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ramp(t,cols):
    xs=np.linspace(0,1,len(cols)); return np.stack([np.interp(t,xs,[c[k] for c in cols]) for k in range(3)],-1)

# sRGB tone ramps, dark to light
SOLID=[(76, 49, 17), (105, 69, 25), (133, 88, 32), (155, 104, 40), (180, 127, 55)]
VENEER=[(102, 57, 16), (135, 81, 23), (160, 100, 30), (176, 115, 38), (206, 145, 59)]

def grain(l,a,b,seed):
    """Fine figure common to all timber: fibres, pores. Returns (tone, pore mask)."""
    f=noise(l/38,a/.9,b/.9,seed+1)-.5; g=noise(l/14,a/.42,b/.42,seed+2)-.5
    pore=sm(.80,.95,noise(l/5.5,a/.5,b/.5,seed+3))
    return .16*f+.10*g,pore
def solid(l,a,b,seed,knots=()):
    """Solid acacia, evaluated in 3D so that figure runs round the corners."""
    rs=np.random.default_rng(seed); a0,b0=rs.uniform(40,110,2)*rs.choice([-1,1],2)
    da=np.zeros_like(l); dark=np.zeros_like(l); core=np.zeros_like(l)
    for kl,ka,kb,ra,rl,amt in knots:
        e=np.sqrt(((l-kl)/rl)**2+((a-ka)/ra)**2+((b-kb)/9)**2)
        da+=ra*1.3*np.sign(a-ka+1e-3)*np.exp(-e*e/2.5)*-1
        rg=.5+.5*np.sin(e*13+3*noise(l/7,a/4,b/4,seed+8))
        dark+=amt*np.exp(-(np.maximum(e-.75,0)/.28)**2)*(.55+.45*rg); core+=amt*np.exp(-(e/.42)**2)
    w=noise(l/170,a/45,b/45,seed+4)-.5
    r=np.hypot(a+da-a0,b-b0)+16*w+3*(noise(l/60,a/15,b/15,seed+5)-.5)
    band=.70*noise(r/9.5,l/520,0,seed+6)+.30*noise(r/2.9,l/300,3,seed+7)
    fine,pore=grain(l,a,b,seed)
    t=.50+(band-.5)*1.0+1.25*fine+rs.uniform(-.05,.05)-.18*pore
    c=ramp(np.clip(t,0,1),SOLID)
    hue=(noise(l/210,r/16,0,seed+9)-.5)[...,None]          # drifting red / olive cast
    c=c*(1+hue*np.array([.11,-.02,-.16]))
    d=np.clip(dark,0,1)[...,None]; c=c*(1-d)+np.array([88,46,22])*d*(1+.25*fine[...,None])
    d=np.clip(core,0,.85)[...,None]; c=c*(1-d)+np.array([46,24,13])*d
    return c,.55*pore-.8*fine

def veneer(side):
    """Seat faces: book-laid veneer leaves, grain front to back. s=0 is the front."""
    W=P.seat_width
    def fn(l,u):
        x=u/W; s=l/SEAT_LEN; sd=300+50*side; z=np.zeros_like(l)
        # leaves (joints as fraction of width) and light sapwood streaks
        joints=[.19,.515,.80] if side==0 else [.205,.44,.72]
        leaf=sum((x>j).astype(int) for j in joints)
        off=leaf*37.
        warp=5*(noise(l/150,u/60,off,sd)-.5)
        band=.72*noise((u+warp)/19,l/600,off,sd+1)+.28*noise((u+warp)/4.2,l/300,off,sd+2)
        fine,pore=grain(l,u,z,sd+3)
        shade=np.array([.02,-.01,-.05,.0])[leaf]
        t=.47+(band-.5)*.72+fine*1.25+shade-.16*pore
        wob=.012*(noise(l/70,0,1,sd+5)-.5)
        if side==0:   # centre streak: full width at the lip, tapering to a point near the front
            wd=.066*sm(.16,.52,s); m=sm(-.0025,.0025,x-(.515-wd+wob))*(x<.515)*(s>.16)
            t+=.40*m+.13*sm(.0,.02,x-.80)*sm(.885,.855,x)+.10*sm(.14,.165,x)*(x<.19)
        else:
            t+=.24*sm(-.002,.002,x-(.152+wob*.4))*(x<.205)+.08*(x>.72)*(x<.75)
        t-=.05*np.exp(-(np.minimum.reduce([abs(x-j) for j in joints])*W/.35)**2)
        c=ramp(np.clip(t,0,1),VENEER)
        hue=(noise(l/260,u/45,off,sd+6)-.5)[...,None]; c=c*(1+hue*np.array([.09,-.03,-.16]))
        for px,ps in ([(.33,.44),(.37,.63),(.24,.2)] if side==0 else [(.6,.9)]):   # pin knots
            e=np.hypot((x-px)*W/1.5,(l-ps*SEAT_LEN)/2.6); c=c*(1-.6*np.exp(-e*e))[...,None]
        return c,.5*pore-.6*fine
    return fn

def ply(l,v):
    """Plywood edge. l along the edge (periodic), v 0..1 through the thickness."""
    per=PLY_PERIOD; t=np.full(l.shape,.72,np.float32)
    ang=l/per*2*math.pi; cx,cy=np.cos(ang)*per/2/math.pi,np.sin(ang)*per/2/math.pi
    vv=v+.010*(noise(cx/40,cy/40,0,901)-.5)
    for i,(p,w,k) in enumerate([(.115,.018,.30),(.30,.030,.50),(.43,.016,.30),(.555,.030,.52),(.70,.022,.42),(.875,.016,.28)]):
        amt=k*(.55+.9*noise(cx/30,cy/30,i*5,902)); t-=amt*np.exp(-((vv-p)/w)**2)
    t+=.30*(noise(cx/9,cy/9,v*55,903)-.5)+.22*(noise(cx/2.2,cy/2.2,v*30,904)-.5)
    spk=sm(.86,.95,noise(cx/2.6,cy/2.6,v*12,905)); t-=.3*spk
    c=ramp(np.clip(t,0,1),[(110,66,26),(158,104,45),(203,145,72),(230,173,97),(243,192,118)])
    return c,.6*spk+.5*(.7-t)

def bake(w,h,fn,rows=64):
    """Evaluate fn(col,row)->(rgb,height) for all texels, multi-threaded."""
    col=np.zeros((h,w,3),np.float32); hgt=np.zeros((h,w),np.float32)
    def job(r0):
        r=np.arange(r0,min(h,r0+rows)); col[r],hgt[r]=fn((np.arange(w)+.5)/w,(r+.5)/h)
    with ThreadPoolExecutor(max(1,min(10,(os.cpu_count() or 2)-2))) as ex: list(ex.map(job,range(0,h,rows)))
    return col/255,hgt
def bake_atlas(A):
    def fn(cu,rv):
        U=cu*A.x; L=rv*A.len-4; C=np.zeros((len(L),len(U),3)); H=np.zeros((len(L),len(U)))
        for x0,wd,f in A.isl:
            m=np.where((U>=x0-2)&(U<x0+wd+2))[0]
            if len(m):
                l,u=np.meshgrid(L,U[m]-x0,indexing='ij'); c,hh=f(l,u); C[:,m]=c; H[:,m]=hh
        return C,H
    return bake(P.tex_w,P.tex_h,fn)

def image(name,arr,srgb):
    h,w=arr.shape[:2]; im=bpy.data.images.new(name,w,h,alpha=False)
    im.colorspace_settings.name='sRGB' if srgb else 'Non-Color'
    px=np.ones((h,w,4),np.float32); px[...,:3]=np.clip(arr,0,1); im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
    return im
def material(name,col,hgt,rough,mm_u,mm_v,bump=.05):
    """Principled material; colour, roughness and normal all come from the generated arrays."""
    H=hgt[:hgt.shape[0]//2*2,:hgt.shape[1]//2*2]; H=(H[::2,::2]+H[1::2,::2]+H[::2,1::2]+H[1::2,1::2])/4
    gx=-np.gradient(H,axis=1)/(2*mm_u)*-bump; gy=-np.gradient(H,axis=0)/(2*mm_v)*-bump
    n=np.stack([gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    orm=np.zeros(H.shape+(3,)); orm[...,0]=1; orm[...,1]=np.clip(rough+.16*H,.2,.9)
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=0
    def tex(im,y): t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; t.location=(-700,y); return t
    nt.links.new(tex(image(name+'_color',col,True),300).outputs[0],b.inputs['Base Color'])
    s=nt.nodes.new('ShaderNodeSeparateColor'); s.location=(-350,0); nt.links.new(tex(image(name+'_rough',orm,False),0).outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],b.inputs['Roughness'])
    nm=nt.nodes.new('ShaderNodeNormalMap'); nm.location=(-350,-300); nt.links.new(tex(image(name+'_normal',n*.5+.5,False),-300).outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],b.inputs['Normal'])
    return m

# ----------------------------------------------------------------- the seat
TOP_Y=P.seat_under_y+P.seat_thick; R=P.lip_bend_radius
LIP=P.height-TOP_Y                                      # height of the lip above the seat
if LIP<R:                                               # bend stops just short of upright
    BEND=math.acos(1-LIP/R)
    for _ in range(20): BEND=math.acos(1-(LIP+P.seat_edge_round*math.cos(BEND)*(1-math.sin(BEND)))/R)
    RISE=0.
else: BEND=math.pi/2; RISE=LIP-R                        # full quarter bend plus straight part
ZC=P.seat_back_z+(R+P.seat_thick)*math.sin(BEND)        # z of the bend centre
FLAT=P.seat_front_z-ZC; ARC=R*BEND
SEAT_LEN=FLAT+ARC+RISE
def seat_bend(s):
    """Point (z,y) on the upper surface at developed length s, and its normal."""
    if s<=FLAT: return P.seat_front_z-s,TOP_Y,0.,1.
    t=min((s-FLAT)/R,BEND); c,q=math.cos(t),math.sin(t); d=max(s-FLAT-ARC,0)
    return ZC-R*q-d*c,TOP_Y+R-R*c+d*q,q,c
def seat_outline(rows,inset):
    out=[]
    hw=P.seat_width/2
    for kind,q in rows:
        if kind=='f': r=P.seat_front_corner_r; e=r-inset; out.append((r-e*math.cos(q),hw-r+e*math.sin(q),-math.cos(q),math.sin(q)))
        elif kind=='b': r=P.seat_back_corner_r; e=r-inset; out.append((SEAT_LEN-r+e*math.cos(q),hw-r+e*math.sin(q),math.cos(q),math.sin(q)))
        else: out.append((q,hw-inset,0.,1.))
    return out                                          # (s, half width, outline normal ds, dx)
def build_seat(A,mats,root):
    M=Mesh(); T=P.seat_thick; e=P.seat_edge_round; nc=14; NC=24
    q=[math.pi/2*i/nc for i in range(nc+1)]
    s0,s1=P.seat_front_corner_r,SEAT_LEN-P.seat_back_corner_r
    mid=[FLAT*k/4 for k in range(1,4)]+[FLAT+ARC*i/28 for i in range(29)]
    rows=[('f',a) for a in q]+[('m',s) for s in mid if s0+1<s<s1-1]+[('b',a) for a in q[::-1]]
    def pos(s,x,d):          # d = depth below the upper surface
        z,y,nz,ny=seat_bend(s); return np.array([x,y-ny*d,z-nz*d]),np.array([0,ny,nz]),np.array([0,nz,-ny])
    # sheet faces
    O=seat_outline(rows,e); bnd={}
    for side,d in ((0,0.),(1,T)):
        g=[]
        for s,w,_,_ in O:
            r=[]
            for j in range(NC+1):
                x=-w+2*w*j/NC; p,n,_=pos(s,x,d); r.append((M.vert(p),A.uv(side,x+P.seat_width/2,s),n if side==0 else -n))
            g.append(r)
        for i in range(len(g)-1):
            for j in range(NC):
                c=[g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]]; M.face([k[0] for k in c],[k[1] for k in c],[k[2] for k in c],0)
        L=len(g); loop=[(0,j) for j in range(NC+1)]+[(i,NC) for i in range(1,L)]+[(L-1,j) for j in range(NC-1,-1,-1)]+[(i,0) for i in range(L-2,0,-1)]
        bnd[side]=[(g[i][j][0],i,j) for i,j in loop]
    # edge band: quarter round, flat, quarter round
    prof=[(e*(1-math.sin(a)),e*(1-math.cos(a)),math.sin(a),math.cos(a)) for a in np.linspace(0,math.pi/2,4)]
    prof+=[(i,T-d,n,-u) for i,d,n,u in prof[::-1]]        # (inset, depth, outward, up)
    N=len(bnd[0]); rng=[]
    base=seat_outline(rows,0); arc=[0.]; pts=[]
    for _,i,j in bnd[0]: s,w,_,_=base[i]; pts.append((s,-w+2*w*j/NC))
    for k in range(N): arc.append(arc[-1]+math.dist(pts[k],pts[(k+1)%N]))
    for k,(ins,d,no,nu) in enumerate(prof):
        O=seat_outline(rows,ins); r=[]
        for m,(vid,i,j) in enumerate(bnd[0]):
            s,w,ds,dx=O[i]; f=-1+2*j/NC; p,n,ts=pos(s,w*f,d)
            if j in(0,NC): o=ts*ds+np.array([dx*f,0,0])
            else: o=ts*(-1 if i==0 else 1)
            v=bnd[0][m][0] if k==0 else bnd[1][m][0] if k==len(prof)-1 else M.vert(p)
            r.append((v,o*no+n*nu))
        rng.append(r)
    for k in range(len(prof)-1):
        for m in range(N):
            j=(m+1)%N; c=[(k,m),(k,j),(k+1,j),(k+1,m)]
            M.face([rng[a][b][0] for a,b in c],
                   [(arc[b if not(x in(1,2)) else m+1]/arc[-1]*2,1-prof[a][1]/T) for x,(a,b) in enumerate(c)],
                   [rng[a][b][1] for a,b in c],1)
    return M.build('Seat_bent_plywood',mats,root)
def seat_perimeter():
    a,b=P.seat_front_corner_r,P.seat_back_corner_r
    return 2*P.seat_width+2*SEAT_LEN-(4-math.pi)*(a+b)
PLY_PERIOD=seat_perimeter()/2

# ----------------------------------------------------------------- the frame
def build_leg(name,sx,sz,A,mat,root,seed,knots):
    wx=lambda l:np.vectorize(lambda y:leg_w('x',y))(l[:,:1]); wz=lambda l:np.vectorize(lambda y:leg_w('z',y))(l[:,:1])
    mx,mz=P.leg_top_wx+4,P.leg_top_wz+4
    isl=[A.add(mx,lambda l,u:solid(l,u,0*u,seed,knots)),A.add(mz,lambda l,u:solid(l,0*u+wx(l),u,seed,knots)),
         A.add(mx,lambda l,u:solid(l,u,0*u+wz(l),seed,knots)),A.add(mz,lambda l,u:solid(l,0*u,u,seed,knots))]
    e=P.foot_ease; k,b=P.knee_y,P.knee_blend
    lev=[(e*(1-math.cos(t)),e*(1-math.sin(t))) for t in np.linspace(0,math.pi/2,4)]
    lev+=[(y,0) for y in np.linspace(e,k-b,6)[1:]]+[(y,0) for y in np.linspace(k-b,k+b,11)[1:]]+[(P.seat_under_y,0)]
    rings=[];loc=[];sec=[]
    for y,ins in lev:
        yy=max(y,e); ox,oz=leg_outer('x',yy),leg_outer('z',yy)
        rg=ring(leg_w('x',yy),leg_w('z',yy),P.leg_round,inset=ins)
        rings.append([np.array([sx*(ox-a),y,sz*(oz-c)]) for a,c,_,_ in rg]); loc.append([(a,c,y) for a,c,_,_ in rg]); sec.append([np.array([-sx*na,0,-sz*nb]) for _,_,na,nb in rg])
    nr=[]
    for l in range(len(rings)):
        r=[]
        for i,n in enumerate(sec[l]):
            if l<3: r.append(n*math.sin(math.pi/2*l/3)+np.array([0,-math.cos(math.pi/2*l/3),0]))
            else:
                d=rings[min(l+1,len(rings)-1)][i]-rings[l-1 if l>3 else l][i]; d/=np.linalg.norm(d); r.append(n-d*(n@d))
        nr.append(r)
    uvf=lambda l,i,f:A.uv(isl[f],loc[l][i][0] if f in(0,2) else loc[l][i][1],loc[l][i][2])
    M=Mesh(); loft(M,rings,nr,uvf); return M.build(name,[mat],root)

def build_bar(name,axis,side,yc,h,t,inset,A,mat,root,seed,upright=False):
    """Horizontal bar between two legs. axis = direction of its length ('x' or 'z')."""
    other='z' if axis=='x' else 'x'
    face=(leg_outer(other,P.seat_under_y) if upright else leg_outer(other,yc))-inset   # outer face
    L0=2*max(leg_inner(axis,yc-h/2),leg_inner(axis,yc+h/2))+2*P.joint_embed
    mk=lambda fa,fb:(lambda l,u:solid(l,u if fa is None else 0*u+fa,u if fb is None else 0*u+fb,seed))
    isl=[A.add(t,mk(None,0)),A.add(h,mk(t,None)),A.add(t,mk(None,h)),A.add(h,mk(0,None))]
    rg=ring(t,h,P.rail_round); rings=[];nr=[];loc=[]
    for end in(-1,1):
        r=[];q=[];lo=[]
        for a,b,na,nb in rg:
            y=yc-h/2+b; ln=end*(leg_inner(axis,y)+P.joint_embed); o=side*(face-a)
            r.append(np.array([ln,y,o] if axis=='x' else [o,y,ln])); q.append(np.array([0,nb,-side*na] if axis=='x' else [-side*na,nb,0])); lo.append((a,b,ln+L0/2))
        rings.append(r);nr.append(q);loc.append(lo)
    uvf=lambda l,i,f:A.uv(isl[f],loc[l][i][0] if f in(0,2) else loc[l][i][1],loc[l][i][2])
    M=Mesh(); loft(M,rings,nr,uvf); return M.build(name,[mat],root)

# ------------------------------------------------------------------- assembly
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; sc.unit_settings.system='METRIC'
    root=bpy.data.objects.new('Bar_stool',None); sc.collection.objects.link(root)
    for k,v in PARAMS.items(): root[k]=v
    mats={n:bpy.data.materials.new('tmp_'+n) for n in('veneer','ply','legs','bars')}
    # seat
    As=Atlas(SEAT_LEN); [As.add(P.seat_width,veneer(i)) for i in(0,1)]
    build_seat(As,[mats['veneer'],mats['ply']],root)
    # legs   (knot: height, a, b, radius a, radius l, strength)
    Al=Atlas(P.seat_under_y); s=P.seed*100
    kn={'front_left':[(44,13,0,9,17,.9)],'front_right':[(168,36,0,4,7,.35)],'back_right':[(262,34,0,5,10,.3)]}
    for i,(n,sx,sz) in enumerate([('front_left',-1,1),('front_right',1,1),('back_left',-1,-1),('back_right',1,-1)]):
        build_leg('Leg_'+n,sx,sz,Al,mats['legs'],root,s+20*i,kn.get(n,()))
    # apron and stretchers
    Ab=Atlas(2*leg_inner('x',P.rail_fb_y-P.rail_h/2)+2*P.joint_embed+40)
    ya=P.seat_under_y-P.apron_h/2
    for i,(n,ax,sd) in enumerate([('front','x',1),('back','x',-1),('left','z',-1),('right','z',1)]):
        build_bar('Apron_'+n,ax,sd,ya,P.apron_h,P.apron_t,P.apron_inset,Ab,mats['bars'],root,s+200+20*i,True)
        fb=ax=='x'
        build_bar('Stretcher_'+n,ax,sd,P.rail_fb_y if fb else P.rail_side_y,P.rail_h,P.rail_t,
                  P.rail_fb_inset if fb else P.rail_side_inset,Ab,mats['bars'],root,s+300+20*i)
    # materials
    for A,k in((As,'veneer'),(Al,'legs'),(Ab,'bars')): A.normalise(mats[k])
    W,H=P.tex_w,P.tex_h; final={}
    for key,name,A,ro in(('veneer','Acacia_veneer_satin',As,P.rough_seat),('legs','Acacia_solid_legs',Al,P.rough_solid),('bars','Acacia_solid_rails',Ab,P.rough_solid)):
        c,h=bake_atlas(A); final[key]=material(name,c,h,ro,A.x/W,A.len/H)
    c,h=bake(W,128,lambda u,v:ply(*np.meshgrid(u*PLY_PERIOD,1-v)))
    final['ply']=material('Plywood_edge',c,h,P.rough_edge,PLY_PERIOD/W,P.seat_thick/128)
    for ob in sc.objects:
        if ob.type=='MESH':
            for sl in ob.data.materials[:]:
                k=sl.name[4:]; ob.data.materials[ob.data.materials.find(sl.name)]=final[k]
    for m in mats.values(): bpy.data.materials.remove(m)
    bpy.ops.export_scene.gltf(filepath=os.path.join(HERE,'result.glb'),export_format='GLB',export_yup=True,
        export_apply=True,export_image_format='JPEG',export_jpeg_quality=92,export_normals=True,export_tangents=False)
    try:
        t=bpy.data.texts.load(os.path.join(HERE,'build_stool.py')); t.name='build_stool.py'
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'stool.blend'),compress=True)
    except Exception as ex: print('blend not saved:',ex)
main()
