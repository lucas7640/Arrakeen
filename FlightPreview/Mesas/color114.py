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

def extent(v):return np.round(np.r_[v.min(0),v.max(0)],2).tolist()

dest=out/'Arrakis_1_14_0_Imperial_Colors.blend'
assert not dest.exists()
def pick(n):return next(m for m in D.materials if m.name.endswith('| '+n))
green,em,gold,gray,ice,slate,black,trim=[pick(n) for n in ['03 Atreides racing green','04 Emerald','05 Sun gold','08 Dove gray','Landing • ice','Slate','Basalt','Gold inlay']]
mapm=dict(Body=gray,Stone=gray,Chalk=gold,Plinth=green,Slate=slate,Border=gold,Infill=em)
for i in range(341,346):
 for o in gid(i).objects:
  for j,m in enumerate(o.data.materials):
   key=m.name.split(' • ')[-1]
   o.data.materials[j]=green if (i==343 and key=='Body') or (i==341 and key=='Stone') else mapm.get(key,black)
c=group('354 | Keep • standards and approach lights')
b=Batch(c,'Imperial silk')
top=443*600/1001.39996338;yc=1000-580*600/1001.39996338
for face in range(4):
 for sg in [-1,1]:
  for j in range(3 if face!=2 else 2):
   off=sg*((57 if face==0 else 103 if face==2 else 12)+j*14)
   def strip(m,x,w,d,z0=110,z1=262):
    levels=[]
    for z in (z0,z1):
     vs=[]
     for a,h in [(-w/2,0),(w/2,0),(w/2,d),(-w/2,d)]:
      u=off+x+a;v=(77 if face%2==0 else 122)+top-z+.38+h
      l,r=[(u,-v),(v,u),(u,v),(-v,u)][face]
      vs.append((l,yc+r,z))
     levels.append(vs)
    b.rings(m,levels)
   strip(green,0,12,2)
   strip(em,0,5,2.2)
   for sign in (-1,1):strip(gold,sign*5,.52,2.35)
   strip(gold,0,12,2.4,110,113)
b.flush()
b=Batch(c,'High court • lights')
for x in (-55,0,55):
 b.drum(black,x,834,197.09,18.66,.03,96)
 b.tor(trim,x,834,197.14,17.35,.44,96)
 b.tor(slate,x,834,197.145,14,.28,96)
 for j in range(16):
  t=tau*j/16
  b.box(ice,x+18*cos(t),834+18*sin(t),197.16,2.3 if j%4==0 else 1,.34,.09,t+pi/2)
 for d in (-1,1):
  b.box(trim,x+d*4,855.7,197.03,.26,6,.06)
  b.box(ice,x+d*4,857,197.12,.37,1,.08)
for sg in (-1,1):
 b.box(trim,sg*82,834,197.03,.38,47,.06)
 for j in range(8):b.box(ice,sg*91.5,813+j*6,199.28,1.1,2.5,.18)
for j in range(-14,15):
 b.box(trim,6*j,860.55,191,4.2,.44,1.2)
 b.box(ice,6*j,860.82,191.24,2.6,.18,.64)
b.flush()
for o in c.objects:o.data.transform(Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0))))
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True)
import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'Royal114';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=7;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=1440;s.render.resolution_y=810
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

look('Palace',(50,-1110,510),(-100,530,105),41)
look('Rear',(-540,1750,410),(-160,830,120),38,f=5760)
look('Balcony',(-320,1190,285),(-144,812,175),54,f=5760)
