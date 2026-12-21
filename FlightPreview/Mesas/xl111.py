import bpy, math
from math import *
from pathlib import Path
target=Path(__file__).with_name('Arrakis_1_11_0_Grand_Berth.blend')
assert not target.exists()
D=bpy.data;s=bpy.context.scene
c=D.collections.new('351 | Grand berth • reserved for single carrier');s.collection.children.link(c)
def point(x,y,z):return 5+x/1.5,52+(8046.72+y)/1.5,z/1.5
def loop(r,z,n=8,start=pi/8):
 return [point(5185+r*cos(start+tau*i/n),-7240+r*sin(start+tau*i/n),z) for i in range(n)]
def piece(name,m,a,b,cap=False):
 n=len(a);faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
 if cap:faces+=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 mesh=D.meshes.new(name);mesh.from_pydata(a+b,[],faces);mesh.update()
 o=D.objects.new('Grand berth | '+name,mesh);c.objects.link(o);mesh.materials.append(D.materials['Basin | '+m])
r=645/cos(pi/8)
piece('Single deck','Slate',loop(r,-.5),loop(r,2),True)
for j,(rad,w,mat,n) in enumerate([(r-4,12,'Chalk coping',8),(r-23,6,'Saffron lining',8),(r-40,14,'Basalt',8),(568,10,'Chalk coping',128),(548,5,'Saffron lining',128),(255,5,'Chalk coping',128),(48,7,'Saffron lining',64)]):
 piece('Guidance %02d'%j,mat,loop(rad,2.06,n),loop(rad-w,2.06,n))
for j in range(8):
 a=j*pi/4
 def tick(d):return [point(5185+d*cos(a)-u*sin(a),-7240+d*sin(a)+u*cos(a),2.1) for u in (-7,7)]
 piece('Index %02d'%j,'Landing • ice',tick(600),tick(477))
bpy.ops.wm.save_as_mainfile(filepath=str(target),copy=True)
import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'CityMap';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=7;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=1400;s.render.resolution_y=1800
s.render.image_settings.file_format='PNG'

for m in list(s.timeline_markers):s.timeline_markers.remove(m)
cam=obj(s.collection,'Plate camera',D.cameras.new('Plate'));cam.data.clip_start=.2;cam.data.clip_end=42000
s.camera=cam;rot=0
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
look('Port',(5185,-5550,6000),(5185,-5550,0),ort=5520)
