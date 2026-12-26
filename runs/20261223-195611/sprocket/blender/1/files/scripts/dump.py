import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/work/scripts/scan.blend')
V=[];F=[];n=0
for o in bpy.data.objects:
    if o.type!='MESH':continue
    m=o.data;v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3]
    f=np.empty(len(m.loops),int);m.loops.foreach_get('vertex_index',f);V.append(v);F.append(f.reshape(-1,3)+n);n+=len(v)
np.savez('/work/scripts/scan.npz',v=np.vstack(V),f=np.vstack(F))
