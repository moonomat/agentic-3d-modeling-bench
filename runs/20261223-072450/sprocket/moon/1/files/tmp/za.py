import json,struct,numpy as np
b=open('/work/result.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bo=28+n
for p in j['meshes'][0]['primitives']:
  def g(i,t,c):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=bo+v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride') or np.dtype(t).itemsize*c
    return np.array([np.frombuffer(b,t,c,o+k*s) for k in range(a['count']//(1 if c>1 else 1))]).reshape(-1,3)
  a=j['accessors'][p['indices']];V=g(p['attributes']['POSITION'],'<f4',3)*1e3;V[:,2]+=.5
  I=g(p['indices'],{5123:'<u2',5125:'<u4'}[a['componentType']],1);T=V[I]
  A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;k=A<1e-6;c=T[k].mean(1)
  print(k.sum());print(np.c_[np.hypot(c[:,0],c[:,2]),c[:,1],np.degrees(np.arctan2(-c[:,2],c[:,0]))].round(3)[:14])
