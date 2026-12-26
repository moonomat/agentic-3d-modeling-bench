# two-way surface deviation, scan <-> result (subsampled), mm
import bpy,numpy as np,sys
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/work/result.glb'))
V=[];F=[];n=0
for o in bpy.data.objects:
    if o.type=='MESH':
        M=o.matrix_world;v=[(M@x.co)*1e3 for x in o.data.vertices];V+=v;F+=[tuple(i+n for i in p.vertices) for p in o.data.polygons];n+=len(v)
v=np.array(V);print('result bbox',v.min(0),v.max(0),'faces',len(F))
import bmesh
bm=bmesh.new();vs=[bm.verts.new(p) for p in V]
for q in F:
    try:bm.faces.new([vs[i] for i in q])
    except ValueError:print('dup face')
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);print('glb welded: non-manifold',sum(not e.is_manifold for e in bm.edges),'zero-area',sum(f.calc_area()<1e-9 for f in bm.faces),'volume',bm.calc_volume(signed=True))
a_=[len(f.verts) for f in bm.faces];st=[bm.verts[0]] if not bm.verts.ensure_lookup_table() else 0;seen={st[0]}
while st:
    x=st.pop()
    for e in x.link_edges:
        y=e.other_vert(x)
        if y not in seen:seen.add(y);st.append(y)
print('connected',len(seen)==len(bm.verts))
d=np.load('/work/scripts/scan.npz');sv=d['v']*1e3;print('scan bbox  ',sv.min(0),sv.max(0))
R=BVHTree.FromPolygons(V,F);z=np.load('/work/scripts/tri.npz');C=np.load('/work/scripts/ctr.npy')
rng=np.random.default_rng(1);k=rng.choice(len(z['A']),60000,p=z['A']/z['A'].sum());c=z['c'][k];nn=z['n'][k]
D=[];
for p,m in zip(c,nn):
    l,nr,i,dd=R.find_nearest(p);D.append(((p-np.array(l))@np.array(nr),float(np.dot(nr,m))))
D=np.array(D);e=D[:,0];r=np.hypot(c[:,0]-C[0],c[:,1]-C[1]);zz=c[:,2];hz=abs(nn[:,2])<.3
print('scan->model |e| mean %.4f p50 %.4f p95 %.4f p99 %.4f max %.3f; normal flips %.4f'%(abs(e).mean(),*np.percentile(abs(e),[50,95,99]),abs(e).max(),(D[:,1]<0).mean()))
G={'plate top':(nn[:,2]>.99)&(r>18)&(r<28)&(zz<6),'plate bot':(nn[:,2]<-.99)&(r<28),'boss top':(nn[:,2]>.99)&(zz>8),'boss wall':hz&(r>16.5)&(r<17.5),'fillet':(r>17)&(r<18)&(nn[:,2]>.1),
'spline':hz&(r<12.8),'bore cham':~hz&(r<12.9),'holes':hz&(r>18)&(r<24),'flanks':hz&(r>27),'bevel top':(nn[:,2]>.5)&(r>31),'bevel bot':(nn[:,2]<-.5)&(r>31),'pocket top':(nn[:,2]>.3)&(nn[:,2]<.97)&(r>25)&(r<29),'pocket bot':(nn[:,2]<-.3)&(nn[:,2]>-.97)&(r>25)&(r<29)}
for g,m in G.items():print('%-10s n %5d signed med %+.3f |e| p50 %.3f p95 %.3f max %.3f'%(g,m.sum(),np.median(e[m]),*np.percentile(abs(e[m]),[50,95]),abs(e[m]).max()))
# reverse
S=BVHTree.FromPolygons(sv.tolist(),d['f'].tolist())
T=np.array([[v[q[0]],v[q[i]],v[q[i+1]]] for q in F for i in range(1,len(q)-1)]);a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);k=rng.choice(len(T),30000,p=a/a.sum())
u=rng.random((30000,2));f=u.sum(1)>1;u[f]=1-u[f];Q=T[k,0]+u[:,:1]*(T[k,1]-T[k,0])+u[:,1:]*(T[k,2]-T[k,0])
e=np.array([S.find_nearest(q)[3] for q in Q]);print('model->scan mean %.4f p95 %.4f p99 %.4f max %.3f at'%(e.mean(),*np.percentile(e,[95,99]),e.max()),Q[e.argmax()].round(2))
