import bpy,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/work/input/scan.glb')
for o in bpy.data.objects:
    print(o.name,o.type,o.matrix_world,o.parent)
    if o.type=='MESH':
        m=o.data; print(len(m.vertices),len(m.polygons),[a.name for a in m.attributes],[x.name for x in m.materials])
        v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)
        print(v.min(0),v.max(0))
for i in bpy.data.images: print(i.name,i.size[:])
bpy.ops.wm.save_as_mainfile(filepath='/work/scripts/scan.blend')
