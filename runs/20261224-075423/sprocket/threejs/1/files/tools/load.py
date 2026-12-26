import json,struct,numpy as np
b=open('/work/input/scan.glb','rb').read()
l=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+l]);o=20+l+8
print({k:(v if len(str(v))<700 else len(v)) for k,v in j.items()})
def acc(i,n):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
    t={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
    s=o+v.get('byteOffset',0)+a.get('byteOffset',0);c=a['count']
    st=v.get('byteStride')
    assert not st or st==4*n,st
    return np.frombuffer(b,t,c*n,s).reshape(c,n) if n>1 else np.frombuffer(b,t,c,s)
P=[];N=[];F=[];k=0
for m in j['meshes']:
  for p in m['primitives']:
    v=acc(p['attributes']['POSITION'],3);P.append(v);N.append(acc(p['attributes']['NORMAL'],3));F.append(acc(p['indices'],1).reshape(-1,3).astype('i8')+k);k+=len(v)
    if k==len(v):print(p)
P=np.concatenate(P);N=np.concatenate(N);F=np.concatenate(F)
print(P.shape,F.shape,P.min(0),P.max(0))
np.savez('/tmp/scan.npz',P=P*1000,N=N,F=F)
