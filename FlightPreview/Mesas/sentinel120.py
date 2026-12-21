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
dest=out/'Arrakis_1_20_0_Sentinel.blend'
assert not dest.exists()
for o in list(gid(242).objects)+[q for q in gid(251).objects if not q.name.startswith('Crown')]:
 o.hide_render=True;o.hide_set(True)
for o in gid(225).objects:
 a=pts(o);ids=[j for p in pieces(o) if a[p,2].max()>204 for j in p]
 if ids:
  bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
  bmesh.ops.delete(bm,geom=[bm.verts[j] for j in ids],context='VERTS')
  bm.to_mesh(o.data);bm.free()
c=group('361 | Sentinel • static models')
def matid(n):return next(m for m in D.materials if m.name.endswith('| '+n))
g,a,d,h,l,sand=[matid(n) for n in ['03 Atreides racing green','Gold inlay','Basalt','Slate','Landing • ice','Dust limestone']]
def turret(kind,x,y,z,side=-1):
 b=Batch(c,kind)
 def plate(m,u,v,w,W,L,H,cut=.17,taper=.85):
  def row(k,t):
   p=W*k/2;q=L*k/2;r=min(p,q)*cut
   return [(x+i+u,y+side*v+j,z+t) for i,j in [(-p+r,-q),(p-r,-q),(p,-q+r),(p,q-r),(p-r,q),(-p+r,q),(-p,q-r),(-p,-q+r)]]
  b.rings(m,[row(1,w),row(taper,w+H)])
 def rod(m,u,v,t,f,end,r,R):
  b.rings(m,[[(x+u+rad*cos(j),y+side*i,z+t+rad*sin(j)+.13*i) for j in np.arange(20)*tau/20] for i,rad in [(v,r),(end,R)]])
 k={'Rail':3.2,'Pod':1,'Cluster':.78}[kind]
 for m,r,t,H in [(d,2.35,-.04,.31),(a,2.2,.27,.08),(g,2.1,.35,.4),(h,1.75,.75,.32)]:
  b.drum(m,x,y,z+t*k,r*k,H*k,32)
 plate(g,0,-.23*k,1*k,3.55*k,3.15*k,1.2*k,.48,.72)
 for i in (-1,1):
  plate(a,1.54*k*i,-.16*k,1.15*k,.19*k,2*k,.49*k)
  plate(d,1.35*k*i,-.13*k,1.64*k,.31*k,1.67*k,.36*k)
 if kind=='Pod':
  for i in (-1,1):
   u=i*1.27
   plate(h,u,0,1.84,2.16,3.18,1.65,.34,.97)
   plate(g,u,-.18,3.48,2.15,2.83,.18)
   plate(d,u,1.62,1.99,1.96,.14,1.34)
   for j in (-1,0,1):
    for t in (2.35,2.96):
     rod(a,u+j*.6,1.68,t-.22,0,1.74,.255,.24)
     rod(d,u+j*.6,1.74,t-.22,0,1.79,.21,.21)
   for j in range(4):plate(d,u,-1+j*.45,3.66,1.5,.15,.04)
  plate(l,0,1.18,1.35,.56,.12,.11)
 elif kind=='Cluster':
  rod(h,0,.35,1.36,0,1.29,.69,.56)
  for t in np.arange(6)*tau/6:
   u=.31*cos(t);w=1.36+.31*sin(t)
   rod(d,u,1.22,w,0,2.8,.125,.125);rod(h,u,2.8,w,0,2.87,.127,.127);rod(d,u,2.87,w,0,2.88,.081,.081)
  for t,m in [(1.32,a),(2.32,h)]:rod(m,0,t,1.36,0,t+.16,.5,.5)
  plate(h,0,-.3,1.71,1.6,1.45,.44)
  plate(l,0,.44,1.83,.5,.1,.11)
 else:
  plate(d,0,1,5.5,6,9,2.2)
  for i in (-1,1):
   u=i*1.24
   plate(h,u,9,5.84,1.92,16,1.86,.42,.94)
   plate(g,u,6,7.7,2,10,.62)
   plate(a,u,11,7.7,1.9,.48,.26)
   plate(l,u*.33,10,6.56,.19,13,.16)
   for j in range(6):plate(d,u,3+j,8.3,1.54,.38,.18)
   plate(d,u,16,5.7,2.05,2.15,2.12)
 b.flush()
for x,A,Y1,B,Y2,z,side in [(-2270,-2470,-8330,-1150,-8170,112,-1),(3600,1980,-8150,4290,-8360,112,-1),(-2810,-3960,8510,-1930,8240,130,1),(1840,1140,8360,3240,8610,130,1)]:
 y=Y1+(Y2-Y1)*(x-A)/(B-A)
 turret('Rail',x,y,z,side)
 for sg in (-1,1):turret('Pod',x+sg*22,y+side*15,z,side)
for sg in (-1,1):
 turret('Rail',sg*403,8160,203,1)
 for j in [-1,1]:turret('Pod',sg*403+j*22,8175,203,1)
for o in gid(251).objects:
 if o.name.startswith('Crown | Gold'):
  v=pts(o);x,y,_=(v.min(0)+v.max(0))/2
  turret('Cluster' if y<500 else 'Pod',x,y,v[:,2].max(),-1 if y<500 else 1)
for o in c.objects:
 m=o.modifiers.new('Rim','BEVEL');m.width=.023;m.segments=2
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


out=out/'Sentinel120';out.mkdir(exist_ok=True)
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

look('Wall',(3643,-8368,139),(3600,-8312,115),47)
look('Pod',(3628,-8338,116.6),(3622,-8327,113.8),63)
look('Cluster',(-423,-157,147+5),(-428.77,-149.23,149.65),67)
look('Rail',(3621,-8339,126),(3600,-8317,117),44)
