import bpy,bmesh,numpy as np
from pathlib import Path
from math import *
D=bpy.data;s=bpy.context.scene
target=Path(__file__).with_name('Arrakis_1_12_0_Four_Spires_Clear.blend')
assert not target.exists()
U=1.5;X=5;Y=52+8046.72/U

def gid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def pts(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 M=np.array(o.matrix_world)
 return (a.reshape(-1,3)@M[:3,:3].T+M[:3,3]-[X,Y,0])*U

for o in gid(351).objects:o.location.y+=960/U
s.view_layers[0].update()
for o in list(s.objects):
 if o.type!='MESH' or o.hide_render or o.name.startswith(('Grand berth','Sky shell')):continue
 a=pts(o);x,y,z=a.T;u=abs(x-5185);v=abs(y+6280);inside=(u<672)&(v<672)&(u+v<950)
 if o.name.startswith('Rows |'):
  inside=(u<713)&(v<713)&(u+v<1005)
  if not inside.any():continue
 elif not np.any(inside & (z>.5)):continue
 print('contact',o.name,z[inside].max())
 if not o.name.startswith(('Sailcloth','Arcade market','Rows |')):continue
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 cut={bm.verts[i] for i in np.flatnonzero(inside)};todo=list(cut)
 while todo:
  vert=todo.pop()
  for e in vert.link_edges:
   w=e.other_vert(vert)
   if w not in cut:cut.add(w);todo.append(w)
 assert len(cut)<len(a)*.2
 o.data=o.data.copy();bmesh.ops.delete(bm,geom=list(cut),context='VERTS');bm.to_mesh(o.data);bm.free()
c=D.collections.new('352 | Four gravity spires');s.collection.children.link(c)
for i in range(4):
 t=pi/4+i*pi/2
 def form(n,m,levels):
  vs=[];fs=[]
  for z,r,h,w in levels:
   for j in range(8):
    q=pi/8+j*pi/4
    d=r+h*cos(q)/cos(pi/8);l=w*sin(q)/cos(pi/8)
    vs.append((X+(5185+d*cos(t)-l*sin(t))/U,Y+(-6280+d*sin(t)+l*cos(t))/U,z/U))
  for k in range(0,len(vs)-8,8):
   for j in range(8):
    a=k+j;b=k+(j+1)%8;fs.append((a,b,b+8,a+8))
  fs.extend([tuple(reversed(range(8))),tuple(range(len(vs)-8,len(vs)))])
  mesh=D.meshes.new(n);mesh.from_pydata(vs,[],fs);mesh.update()
  ob=D.objects.new('Spire %d | '%(i+1)+n,mesh);c.objects.link(ob);mesh.materials.append(D.materials['Basin | '+m])
  bevel=ob.modifiers.new('Edge light','BEVEL');bevel.width=.65;bevel.segments=2
 form('Socket','Carbon steel',[(1,580,64,58),(9,580,64,58),(15,580,59,53)])
 form('Collar','Gold inlay',[(14,580,59,53),(19,580,57,51)])
 form('Shaft','Chalk coping',[(18,580,56,50),(85,595,33,32),(153,602,21,23),(355,602,19,20),(387,588,33,22),(399,576,45,24)])
 form('Spine','Basalt',[(18,602,31,18),(95,610,18,12),(350,613,12,9),(399,610,14,11)])
 form('Crown','Carbon steel',[(398,576,46,25),(410,572,50,25)])
 form('Beacon','Landing • ice',[(409,572,48,22),(414,572,48,22)])
 form('Inner seam','Gold inlay',[(125,580,5,6),(350,583,4,6),(384,555,5,6),(398,533,6,6)])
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

look('Spire',(6220,-8410,930),(5185,-6110,133),43)
s.render.resolution_x=1120;s.render.resolution_y=1500
look('Plan112',(5185,-5160,4500),(5185,-5160,0),ort=4090)
