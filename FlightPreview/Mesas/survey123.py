from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def gid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def pts(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 M=np.array(o.matrix_world)
 return (a.reshape(-1,3)@M[:3,:3].T+M[:3,3]-[X,Y,0])*U
rot=pi/18;rt=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def loc(p):return p@rt
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
s.frame_set(1)
def extent(v):return np.round(np.r_[v.min(0),v.max(0)],2).tolist()

out=out/'Wards123';out.mkdir(exist_ok=True)
from collections import Counter
with (out/'inventory.txt').open('w',encoding='utf8') as file:
 for c in sorted(D.collections,key=lambda c:c.name):
  os=[o for o in c.objects if o.type=='MESH' and not o.hide_render and len(o.data.vertices)]
  if not os:continue
  corners=np.array([unit(o.matrix_world@Vector(p)) for o in os for p in o.bound_box])
  print(c.name,('OFF' if c.hide_render else ''),len(os),sum(len(o.data.vertices) for o in os),np.r_[corners.min(0),corners.max(0)].round().astype(int).tolist(),os[0].name,file=file)
for i in [111,112,333,372,373]:
 for o in gid(i).objects:
  print(i,o.name,len(o.data.vertices),o.modifiers[0].node_group.name,flush=True)
print('flight',s.camera.name,s.frame_end)
import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'Wards123';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=3;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=1600;s.render.resolution_y=1600
s.render.image_settings.file_format='PNG'

for m in list(s.timeline_markers):s.timeline_markers.remove(m)
cam=obj(s.collection,'Plate camera',D.cameras.new('Plate'));cam.data.clip_start=.2;cam.data.clip_end=42000
s.camera=cam;rot=pi/18
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
def look(n,eye,tar,lens=42,ort=0,f=1):
 s.frame_set(f);s.camera=cam
 cam.data.lens=lens;cam.data.type='ORTHO' if ort else 'PERSP'
 if ort:cam.data.ortho_scale=ort/U
 cam.location=pos(*eye)
 cam.rotation_euler=(Vector(tar)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 if ort:cam.rotation_euler.z=rot
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
 a=D.images.load(str(out/(n+'.png')));a.scale(768,432);a.filepath_raw=str(out/('check'+n+'.png'));a.save()

rot=0
look('Before',(0,0,15000),(0,0,0),ort=17300)
s.render.resolution_y=900
look('WestBefore',(-3800,-250,6000),(-3800,-250,0),ort=3400)
look('CentralBefore',(0,-700,5500),(0,-700,0),ort=5400)
