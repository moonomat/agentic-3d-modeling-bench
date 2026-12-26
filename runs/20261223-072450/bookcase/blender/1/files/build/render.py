# blender -b --python render.py -- view outfile [crop x0 y0 x1 y1 in 2000px-high units] 
import bpy,sys,json,numpy as np
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];k,out=a[:2];crop=list(map(float,a[2:6]));sc=float(a[6]) if len(a)>6 else .5
CC=json.load(open('/work/build/cams.json'))
def look(c,t,f,W,H):
    c,t=np.array(c,float),np.array(t,float);z=c-t;z/=np.linalg.norm(z);x=np.cross([0,0,1],z);x/=np.linalg.norm(x);y=np.cross(z,x)
    return dict(W=W,H=H,M=[x.tolist(),y.tolist(),z.tolist()],c=c.tolist(),fx=f*H,fy=f*H,cx=0,cy=0)
CC['06']=look((-.19,-1.25,1.50),(-.20,-.15,1.735),2.6,1213,2000)
CC['05']=look((-.36,-1.25,.62),(-.32,-.15,.24),2.1,1248,2000)
CC['09']=look((.06,-.85,1.45),(-.29,.0,1.36),1.7,1382,2000)
CC['crown']=look((-.75,-.75,1.75),(-.36,-.12,1.86),2.6,1400,1000)
CC['foot']=look((-.75,-.75,.35),(-.36,-.12,.08),2.4,1400,1000)
CC['top']=look((.9,-1.3,2.7),(0,0,1.5),1.3,1400,1000)
C=CC[k]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/work/result.glb')
s=bpy.context.scene
cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);s.collection.objects.link(c);s.camera=c
M=np.eye(4);M[:3,:3]=np.array(C['M']).T;M[:3,3]=C['c'];c.matrix_world=Matrix(M.tolist())
W,H=C['W'],C['H'];r=s.render
r.resolution_percentage=100;r.resolution_x=int(W*sc);r.resolution_y=int(H*sc)
# pixel aspect: fx/fy = aspect_y/aspect_x
ar=C['fy']/C['fx'];
if ar>=1:r.pixel_aspect_x=ar;r.pixel_aspect_y=1
else:r.pixel_aspect_x=1;r.pixel_aspect_y=1/ar
cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=C['fy']/H*24
cd.shift_y=C['cy']/H; cd.shift_x=-C['cx']/C['fx']*C['fy']/H; cd.clip_end=500;cd.clip_start=.05
if crop:
    r.use_border=True;r.use_crop_to_border=True
    r.border_min_x,r.border_max_x=crop[0]/W,crop[2]/W;r.border_min_y,r.border_max_y=1-crop[3]/H,1-crop[1]/H
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.65
f=np.array(C['M'])[2];cp=np.array(C['c'])
from mathutils import Vector
def area(p,e,sz):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;o=bpy.data.objects.new('l',l);s.collection.objects.link(o);o.location=p
    o.rotation_euler=(Vector((0,0,1))-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
d=f/np.linalg.norm(f);side=np.array([-d[1],d[0],0])
area(tuple(d*2.6+side*1.0+np.array([0,0,2.3])),70,1.2)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=True
s.view_settings.view_transform='Standard';r.film_transparent=False;r.threads_mode='FIXED';r.threads=5
r.filepath=out;bpy.ops.render.render(write_still=True)
