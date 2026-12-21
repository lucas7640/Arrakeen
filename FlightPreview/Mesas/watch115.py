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

dest=out/'Arrakis_1_15_0_Watch_Galleries.blend'
assert not dest.exists()
k=600/1001.39996338
for o in gid(345).objects:
 a=loc(pts(o))
 for ids in pieces(o):
  x,y,z=a[ids].mean(0);sg=1 if x>0 else -1
  if abs(abs(x)-551*k)<19 and abs(y-(1000-1148*k))<20:dx,dy=348.715-551*k,287-(1000-1148*k)
  elif abs(abs(x)-663*k)<17 and abs(y-(1000-1317*k))<20:dx,dy=348.715-663*k,365-(1000-1317*k)
  else:continue
  d=Vector(orient(sg*dx,dy,0))/U
  for j in ids:o.data.vertices[j].co+=d
 o.data.update()
c=group('355 | Paired watch galleries')
b=Batch(c,'Watch galleries')
def pick(n):return next(m for m in D.materials if m.name.endswith('| '+n))
green,gold,gray,dark,glass=[pick(n) for n in ['03 Atreides racing green','05 Sun gold','08 Dove gray','Basalt','Slate']]
for sg in [-1,1]:
 x=sg*348.715
 for z,w,h,m in [(141.95,43,1.3,green),(143.25,38,.65,gold),(143.9,34,3.1,gray),(147,31,1,green),(154,26,6,dark),(160,29,1.2,green),(161.2,27,.45,gold)]:
  b.box(m,x,287,z,w,w,h)
 for j in range(4):
  t=j*pi/2
  def side(m,u,r,z,w,d,h):b.box(m,x+u*cos(t)-r*sin(t),287+u*sin(t)+r*cos(t),z,w,d,h,t)
  for i in range(-2,3):
   side(glass,i*5,13,154.6,4,.2,4.9)
   side(gold,i*5,13.2,154.4,4,.45,.22)
  for i in range(6):side(gray,(i-2.5)*5,13,154,1,1.2,6)
 for q in [-1,1]:
  b.box(green,x+q*4,323,142.02,.45,39,.08)
  for i in range(-2,3):b.box(dark,x+q*11,365+i*2.8,145.7,.45,1.6,3.7)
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


out=out/'Royal115';out.mkdir(exist_ok=True)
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


look('Front',orient(0,-1240,620),orient(0,406,99),40)
look('Watch',orient(468,110,216),orient(349,302,152),49)
