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

def pieces(o):
 d=o.data;ids=np.arange(len(d.vertices))
 def root(i):
  while i!=ids[i]:i=ids[i]
  return i
 for e in d.edges:
  a,b=e.vertices[:];ids[root(b)]=root(a)
 parts=defaultdict(list)
 for j in range(len(ids)):parts[root(j)].append(j)
 return [np.array(a) for a in parts.values()]

dest=out/'Arrakis_1_18_0_Observatory_Hall.blend'
assert not dest.exists()
x,y,z=-6830,9150,1779
for o in gid(357).objects:
 a=pts(o)
 for ids in pieces(o):
  v=a[ids]-[x,y,z]
  if np.linalg.norm(v[:,:2],axis=1).max()<33 and v[:,2].min()>6.9:
   for j in ids:o.data.vertices[j].co.z+=14/U
 o.data.update()
def pick(n):return next(m for m in D.materials if m.name.endswith('| '+n))
stone,cream,sand,green,gold,glass,dark,red,lamp,steel=[pick(n) for n in ['Warm adobe','Dust limestone','Pale dune plaster','03 Atreides racing green','Gold inlay','Slate','Door shadow','Red plaster','Landing • ice','Carbon steel']]

c=group('359 | Observatory • instrument hall')
b=Batch(c,'Meridian hall')
def band(m,h,r,d):
 b.rings(m,[[(x+r*cos(a)/cos(pi/8),y+r*sin(a)/cos(pi/8),z+t) for a in np.arange(8)*pi/4+pi/8] for t in (h,h+d)])
for m,h,r,d in [(stone,8.9,35,6.1),(green,15,35,1),(sand,16,33,12),(green,28,35,1.3),(gold,29.3,35,.35),(cream,29.65,34,1),(sand,30.65,33,3.6),(green,34.25,33.6,.5)]:band(m,h,r,d)
for j in range(8):
 t=j*pi/4
 def box(m,u,r,h,w,d,l):b.box(m,x+u*cos(t)+r*sin(t),y+u*sin(t)-r*cos(t),z+h,w,d,l,t)
 box(dark,0,33,19,24,.5,7)
 for i in range(-3,4):
  box(glass,i*3.4,33.3,19.5,3,.18,6)
  box(steel,i*3.4,33.45,23.9,3.1,.2,.24)
  box(cream,i*3.4-1.7,33.6,18,.36,1.45,10)
 box(cream,11.9,33.6,18,.36,1.45,10)
 box(gold,0,33.6,18.5,25,1.5,.35)
 for i in (-1,1):box(cream,i*12.8,33.4,16,1.3,1.6,12)
 if j in (0,2):
  box(green,0,33.8,15.9,7,2,9)
  box(dark,0,35,16,5,.5,7)
  box(gold,0,35.4,16,.18,.3,7)
  box(cream,0,36,24,9,6,.7)
  for i in range(6):box(cream,0,35+i*.6,14,7,.7,2-i*.32)
b.flush()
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


out=out/'Hall118';out.mkdir(exist_ok=True)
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

look('Ridge',(-6725,8928,1875),(-6821,9150,1803),37)
look('Hall',(-6773,9020,1836),(-6830,9150,1815),50)
