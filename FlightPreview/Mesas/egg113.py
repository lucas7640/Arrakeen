import bpy
from math import *
from pathlib import Path
D=bpy.data;s=bpy.context.scene
target=Path(__file__).with_name('Arrakis_1_13_0_Ovoid.blend')
assert not target.exists()
c=D.collections.new('353 | Ovoid • grand carrier');s.collection.children.link(c)
mats=[D.materials['Basin | '+n] for n in ['Chalk coping','Dust limestone','Basalt','Carbon steel','Gold inlay','Landing • ice','Slate']]
def radius(z):
 u=(z-553)/535
 return 432*sqrt(max(0,1-u*u))*(1-.18*u)
def shell(name,rings,mat,panels=False):
 v=[];f=[];ids=[];N=384
 for z,r in rings:
  for i in range(N):
   a=i*tau/N
   v.append((5+(5185+r*cos(a))/1.5,52+(8046.72-6280+r*sin(a))/1.5,z/1.5))
 for j in range(len(rings)-1):
  z=(rings[j][0]+rings[j+1][0])/2
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
   k=mat
   if panels:
    k=1 if (i//32)%3==0 else 0
    if i%48 in (0,47):k=6
    if i%48 in (1,46):k=4
    if z<164:k=6
    if z>1050:k=3
   ids.append(k)
 mesh=D.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
 for m in mats:mesh.materials.append(m)
 for p,k in zip(mesh.polygons,ids):p.material_index=k;p.use_smooth=True
 o=D.objects.new('Carrier | '+name,mesh);c.objects.link(o)
shell('Pressure hull',[(553-535*cos(pi*i/180),radius(553-535*cos(pi*i/180))) for i in range(181)],0,True)
for j,(z,w,m,d) in enumerate([(160,17,3,6),(178,5,4,5),(240,4,6,2),(330,3,6,2),(425,28,3,5),(430,4,5,6),(453,5,4,5),(470,3,3,3),(630,3,6,2),(780,4,6,2),(917,13,3,4),(930,4,4,4),(1047,6,4,3)]):
 shell('Latitude %02d'%j,[(h,radius(h)+t) for h,t in [(z,-1),(z+.6,d),(z+w-.6,d),(z+w,-1)]],m)
shell('Landing cradle',[(2.1,244),(12,244),(20,220),(53,206),(108,267),(118,241)],3)
shell('Cradle trim',[(10,245),(15,245)],4)
shell('Crown',[(1072,105),(1086,92),(1092,65),(1092,0)],3)
for i in range(24):
 a=tau*i/24
 bpy.ops.mesh.primitive_cube_add(location=(5+(5185+237*cos(a))/1.5,52+(8046.72-6280+237*sin(a))/1.5,31/1.5))
 o=bpy.context.object;o.name='Carrier | Dock shoe';o.rotation_euler.z=a;o.scale=(22,11,19.9)
 for cc in list(o.users_collection):cc.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(mats[6])
print('WIDTH',2*max(radius(z) for z in range(19,1088)))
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
s.render.resolution_percentage=100;s.render.resolution_x=1440;s.render.resolution_y=810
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

look('Egg',(6040,-9450,1240),(5185,-6280,486),45)
look('EggHigh',(6200,-8070,2740),(5185,-5950,280),37)
look('EggPlan',(5185,-5710,4500),(5185,-5710,0),ort=4850)
