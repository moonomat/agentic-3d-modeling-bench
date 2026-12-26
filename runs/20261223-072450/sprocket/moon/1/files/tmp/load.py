import json,struct,time
import numpy as np
b=open('/work/input/scan.glb','rb').read()
n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bo=20+n+8
bv=j['bufferViews'];V=[];F=[];N=[];o=0
def acc(i):
  a=j['accessors'][i];v=bv[a['bufferView']];off=bo+v.get('byteOffset',0)+a.get('byteOffset',0)
  if a['type']=='VEC3':return np.frombuffer(b,'<f4',a['count']*3,off).reshape(-1,3)
  return np.frombuffer(b,'<u4',a['count'],off).reshape(-1,3)
for m in j['meshes']:
  for p in m['primitives']:
    v=acc(p['attributes']['POSITION']);V.append(v);N.append(acc(p['attributes']['NORMAL']));F.append(acc(p['indices'])+o);o+=len(v)
V=np.concatenate(V);N=np.concatenate(N);F=np.concatenate(F)
np.savez('/work/tmp/scan.npz',V=V,F=F,N=N)  # local frame: x,y in plane, z axis; world = (x, z, -y)
print(V.shape,F.shape,V.min(0),V.max(0))
