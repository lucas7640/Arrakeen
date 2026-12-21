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

dest=out/'Arrakis_1_16_0_High_Watch_Final.blend'
assert not dest.exists()
def pick(n):return next(m for m in D.materials if m.name.endswith('| '+n))
stone,cream,sand,green,gold,glass,dark,red,lamp,steel=[pick(n) for n in ['Warm adobe','Dust limestone','Pale dune plaster','03 Atreides racing green','Gold inlay','Slate','Door shadow','Red plaster','Landing • ice','Carbon steel']]
for o in s.objects:
 if o.name in ['Near Desert','Far Desert','Dike | Spire 01','Dike | Spire 02'] or o.name.startswith(('Near | Barchan','Far | Barchan')):
  o.hide_render=True;o.hide_set(True)
 if o.name.startswith('Talus') and o.type=='MESH':
  x,y,z=pts(o).mean(0)
  if abs(x)<105 and -8450<y<-8050:o.hide_render=True;o.hide_set(True)
for i in (321,322):
 for o in gid(i).objects:
  a=pts(o);z=a[:,2];a[:,2]=np.where(z>144,144+(z-144)*256/456,z)
  inv=o.matrix_world.inverted()
  o.data=o.data.copy()
  for v,p in zip(o.data.vertices,a):v.co=inv@Vector(pos(*p))
  o.data.update()
print('Height',max(pts(o)[:,2].max() for o in gid(321).objects))
c=group('356 | Oracle • audience step')
b=Batch(c,'Balcony dais')
floor=144+(805*600/1001.39996338-144)*256/456
cx=1136.46
for j in range(6):b.box(cream,cx,6.5-.425*j,floor+.18*j,7-.35*j,10-.85*j,.181)
b.box(gold,cx,4.375,floor+1.08,5.28,5.78,.055)
b.flush()
for o in c.objects:o.data.transform(Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0))))
for i in (252,253,254):
 for o in gid(i).objects:o.hide_render=True;o.hide_set(True)
c=group('357 | Ridge stations')
b=Batch(c,'Ridgeline')
def block(m,x,y,z,w,d,h,t=0):
 def row(a,l):
  return [(x+i*(w/2-l),y+j*(d/2-l),a) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 b.rings(m,[row(z,0),row(z+h,t)])
def drum(m,x,y,z,r,h):
 b.rings(m,[[(x+r*cos(t),y+r*sin(t),a) for t in np.arange(80)*tau/80] for a in (z,z+h)])
for n,(x,y,z) in enumerate([(-9850,-2010,1233),(-4930,11440,1234),(-6830,9150,1779)]):
 for j in [-1,0,1]:
  h=z-abs(j)*5
  u=x+j*33
  block(stone,u,y,h-106,55,99,106,10)
  block(sand,u,y,h,35,75,13,2)
  b.box(dark,u,y-37,h+6,31,2,4)
  for a in range(-3,4):
   b.box(steel,u+a*4.4,y-38,h+6,.4,1,4)
   b.box(gold,u+a*4.4,y-38,h+5.6,4.3,.6,.45)
  b.box(green,u,y,h+10,36,80,1)
  b.box(cream,u,y,h+13,36,77,1)
 block(stone,x+72,y-4,z-94,67,70,96,10)
 b.box(cream,x+72,y-4,z+2,48,49,1)
 drum(glass,x+72,y-4,z+3,22,.5)
 b.tor(gold,x+72,y-4,z+3.55,18,.66)
 for a in np.arange(12)*tau/12:drum(lamp,x+72+20*cos(a),y-4+20*sin(a),z+3.5,.38,.23)
 b.box(dark,x+49,y-4,z+3,2,10,5)
 for k in range(5):b.box(cream,x+51+k*.56,y-4,z+3,1,10,2.7-.5*k)
 if n<2:
  block(cream,x,y,z+14,32,36,6,1)
  b.box(glass,x,y,z+20,29,33,4)
  for i in (-1,1):
   for j in (-1,1):b.box(steel,x+i*14,y+j*16,z+20,1,1,4)
  b.box(green,x,y,z+24,35,39,2)
  drum(steel,x,y,z+26,4,3)
  drum(gold,x,y,z+29,.43,16)
  drum(lamp,x,y,z+45,.55,.65)
  continue
 for m,r,l,h in [(stone,32,7,13),(cream,30,20,6),(dark,29,26,3),(gold,30,29,1),(steel,29,30,2)]:drum(m,x,y,z+l,r,h)
 Z=z+32
 # segmented hemispherical shell, open meridian facing south
 for j in range(24):
  lo=-pi/2+tau*j/24;hi=lo+tau/24
  if j in (0,23):continue
  def skin(t):
   return [(x+r*cos(t)*cos(a),y+r*cos(t)*sin(a),Z+r*sin(t)) for r,a in [(27,lo),(29,lo),(29,hi),(27,hi)]]
  b.rings(green if j in (1,22) else cream,[skin(t) for t in np.linspace(0,1.565,35)])
 drum(gold,x,y,Z+28.9,2,.45)
 def tube(m,a,end,r):
  ang=.60
  b.rings(m,[[(x+r*cos(q),y-t*cos(ang)+r*sin(q)*sin(ang),Z+t*sin(ang)+r*sin(q)*cos(ang)) for q in np.arange(48)*tau/48] for t in (a,end)])
 tube(steel,-9,25,4);tube(gold,24,26,4.55);tube(dark,26,26.2,4);tube(glass,26.2,26.4,3.4)
b.flush()
c=group('358 | North Fort • upper barracks')
b=Batch(c,'Garrison')
for x in (-983,-731,731,983):
 for j in range(3):
  z=40+j*11;w=162-8*j;d=184-8*j
  b.box(red,x,7800,z,w,d,11)
  b.box(stone,x,7800,z+10,w+3,d+3,1)
  for sg in [-1,1]:
   for a in range(-6,7):
    b.box(dark,x+10*a,7800+sg*d/2,z+3,6,.6,4)
    b.box(dark,x+sg*w/2,7800+11*a,z+3,.6,7,4)
   for a in [-1,1]:block(red,x+sg*(w/2-4),7800+a*(d/2-4),z,13,13,12,1)
 b.box(green,x,7800,73,143,163,1)
 for a in [-1,1]:block(red,x+a*41,7800,74,45,130,6,2)
b.flush()
s.view_layers[0].update()
print('floor',floor)
def check(d,step):
 def pp(y,z):return Vector(pos(*orient(cx,y,z)))
 eye=pp(1.82-d,1.9)
 for h in (.1,.9,1.65):
  vec=pp(1.82 if step else 8,floor+step+h)-eye
  hit,co,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),eye,vec.normalized(),distance=vec.length-.003)
  print(d,step,h,o.name if hit else 'clear',round(vec.length*U))
for d in (200,350,500,700):
 for st in (0,1.135):check(d,st)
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


out=out/'Revision116';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=5;s.cycles.use_denoising=True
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


look('South',(-40,-8560,28),(0,-8050,53),36)
b=Batch(group('Scale only'),'1.75m marker')
x,y,z=orient(cx,1.82,floor+1.135)
for h,r,w in [(0,.28,0),(.9,.19,0),(1.41,.25,0),(1.5,.11,0),(1.64,.13,0),(1.75,.04,0)]:pass
b.rings(dark,[[(x+r*cos(t),y+r*sin(t),z+h) for t in np.arange(24)*tau/24] for h,r in [(0,.28),(.9,.19),(1.41,.25),(1.5,.11),(1.64,.13),(1.75,.04)]])
b.flush()
look('Scale',orient(cx,-348.18,1.9),orient(cx,1.82,z+.9),520)
look('Court',orient(cx,-348.18,1.9),orient(cx,1.82,145),19)
look('Platform',orient(cx+9,-12,z+5),orient(cx,5,z),32)
