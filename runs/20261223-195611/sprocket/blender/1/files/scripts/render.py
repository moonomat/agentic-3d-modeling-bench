# usage: blender -b -P render.py -- file.(blend|glb) prefix [clay]
import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
if a[0].endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=a[0])
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
sc=bpy.context.scene
clay='clay' in a
bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box]
mn=Vector([min(p[i] for p in pts) for i in range(3)]);mx=Vector([max(p[i] for p in pts) for i in range(3)])
c=(mn+mx)/2;R=(mx-mn).length/2;print('BB',mn,mx)
sc.render.engine='BLENDER_WORKBENCH' if clay else 'CYCLES'
if clay:
    sc.display.shading.light='STUDIO';sc.display.shading.show_cavity=True;sc.display.shading.color_type='SINGLE'
    sc.display.shading.show_shadows=False
else:
    sc.cycles.samples=20;sc.cycles.use_denoising=True
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True
    nt=w.node_tree;s=nt.nodes.new('ShaderNodeTexGradient');s.gradient_type='SPHERICAL'
    nt.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1);nt.nodes['Background'].inputs[1].default_value=.6
    for d,e,sz in (((1,-1,1.5),14,1.5),((-1.5,.3,1),7,2),((.3,1,-1.2),7,2)):
        l=bpy.data.lights.new('a','AREA');l.size=sz*R;l.energy=e*R*R*4;ob=bpy.data.objects.new('a',l);sc.collection.objects.link(ob)
        ob.location=c+Vector(d)*2.5*R;ob.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
cam.type='ORTHO';cam.clip_start=R*.01;cam.clip_end=R*20
sc.render.resolution_x=sc.render.resolution_y=900
sc.view_settings.view_transform='Standard'
V={'top':((0,0,1),1.75),'bot':((0,0,-1),1.75),'front':((0,-1,0),1.75),'iso':((.6,-1,.8),1.7),'isob':((.6,-1,-.8),1.7),'close':((.5,-1,.6),.8)}
VV=[x[2:] for x in a if x.startswith('v=')]
V['macro']=((.5,-1,.7),.33);V['macrob']=((.5,-1,-.7),.33)
for k,(d,s) in V.items():
    if VV and k not in VV: continue
    d=Vector(d).normalized();co.location=c+d*5*R
    if k[:5] in('close','macro'): co.location+=Vector((0,-R*(.45 if k=='close' else .62),0))
    if abs(d.z)>.99: co.rotation_euler=(0 if d.z>0 else math.pi,0,0)
    else: co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.ortho_scale=s*R
    sc.render.filepath=f'/work/renders/{a[1]}_{k}.png';bpy.ops.render.render(write_still=True)
