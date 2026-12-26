import json,struct,sys
import numpy as np
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bo=28+n
print({k:j[k] for k in('nodes','materials','images','textures') if k in j})
for m in j['meshes']:
  for p in m['primitives']:
    a=j['accessors'][p['attributes']['POSITION']];print(m.get('name'),p.get('material'),list(p['attributes']),a['count'],np.array(a['min']).round(5),np.array(a['max']).round(5),j['accessors'][p['indices']]['count']//3)
