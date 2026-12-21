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

import bmesh
dest=out/'Arrakis_1_19_0_Observatory_Terrace.blend'
assert not dest.exists()
x,y,z=-6830,9150,1779
count=0
for o in gid(359).objects:
 a=pts(o)-[x,y,z];cut=[]
 for ids in pieces(o):
  p=a[ids];u,v,h=p.mean(0)
  if abs(p[:,2].min()-14)<.01 and 34.9<max(u,-v)<38.1 and abs(min(abs(u),abs(v)))<.01:
   cut.extend(ids);count+=1
 if cut:
  bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
  bmesh.ops.delete(bm,geom=[bm.verts[i] for i in cut],context='VERTS')
  bm.to_mesh(o.data);bm.free()
assert count==12,count
def pick(n):return next(m for m in D.materials if m.name.endswith('| '+n))
stone,cream,sand,green,gold,glass,dark,red,lamp,steel=[pick(n) for n in ['Warm adobe','Dust limestone','Pale dune plaster','03 Atreides racing green','Gold inlay','Slate','Door shadow','Red plaster','Landing • ice','Carbon steel']]

c=group('360 | Observatory • level terrace')
b=Batch(c,'Summit promenade')
def box(m,u,v,h,w,d,l,t=0):b.box(m,x+u,y+v,z+h,w,d,l,t)
box(stone,0,0,9,100,80,5)
box(stone,72,-4,3,48,48,11)
box(green,0,0,13.85,101,81,.5)
box(cream,0,0,14.35,102,82,.65)
box(green,73,-4,13.85,46,49,.5)
box(cream,74,-4,14.35,46,50,.65)
box(stone,0,-46,12.5,38,12,1.4)
box(green,0,-46,13.9,39,12,.45)
box(cream,0,-47,14.35,40,12,.65)
for u in (-16,-8,0,8,16):
 b.rings(stone,[[(x+u+k,y+v,z+h) for v,h in [(-37,1),(-38,13),(-51,13),(-51,12)]] for k in (-1,1)])
b.drum(glass,x+73,y-4,z+14.51,22,.51,80)
b.tor(gold,x+73,y-4,z+15.04,18,.63,80)
for a in np.arange(12)*tau/12:b.drum(lamp,x+73+20*cos(a),y-4+20*sin(a),z+15.03,.32,.16)
def rail(u,v,a,d,h=15,k=15):
 L=hypot(a-u,d-v);t=atan2(d-v,a-u);n=ceil(L/2)
 for j in range(n+1):
  f=j/n;box(steel,u+(a-u)*f,v+(d-v)*f,h+(k-h)*f-.18,.13,.13,1.36)
 for dh,m in [(.51,green),(1.11,gold)]:
  b.rings(m,[[(x+xx-sin(t)*p,y+yy+cos(t)*p,z+zz+dh+q) for p,q in [(-.09,0),(.09,0),(.09,.1),(-.09,.1)]] for xx,yy,zz in [(u,v,h),(a,d,k)]])
edge=[(50.5,-28.5),(50.5,-40.5),(19.5,-40.5),(19.5,-52.5),(-19.5,-52.5),(-19.5,-40.5),(-50.5,-40.5),(-50.5,40.5),(50.5,40.5),(50.5,20.5)]
for p,q in zip(edge,edge[1:]):rail(*p,*q)
for side in (0,1):
 def uv(u,r):return (r,u) if side else (u,-r)
 def step(m,r,h,w,d,l):box(m,*uv(0,r),h,w,d,l,side*pi/2)
 step(cream,36.5,15,6,3,1)
 for j in range(6):
  r=38+.18+.36*j;h=16-j/6
  step(sand,r,15,6,.36,h-15)
  step(gold,r+.14,h-.04,6,.075,.045)
 for i in (-1,1):
  rail(*uv(i*2.88,35.1),*uv(i*2.88,38.2),16,16)
  rail(*uv(i*2.88,38.2),*uv(i*2.88,40.36),16,15)
b.flush()
s.view_layers[0].update()
for axis in (0,1):
 for u in (-2,0,2):
  for r in np.arange(35.6,51,.09):
   pt=(r,u) if axis else (u,-r)
   hit,p,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),pos(x+pt[0],y+pt[1],z+19),(0,0,-1))
   expected=16-min(6,max(0,int((r-38)/.36)))/6
   assert hit and abs(p.z*U-z-expected)<.02,(axis,u,r,o.name,p.z*U-z,expected)
print('Both access routes passed')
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


out=out/'Hall119';out.mkdir(exist_ok=True)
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
look('Deck',(-6819,9099,1801),(-6830,9112,1797),30)
look('Access',(-6771,9139,1801),(-6794,9150,1797),30)
