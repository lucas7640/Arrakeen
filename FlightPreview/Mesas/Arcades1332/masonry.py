from pathlib import Path
import time,os,collections
W=Path(__file__).resolve().parent
root=W.parent
exec((root/'base.py').read_text(encoding='utf-8-sig'))
assert bpy.app.background
def snapshot():
 s=bpy.context.scene
 signature=hashlib.sha256()
 views=[(t.frame,t.name,t.camera.name if t.camera else '') for t in s.timeline_markers]
 for a in sorted(bpy.data.actions,key=lambda a:a.name):
  signature.update(a.name.encode())
  for layer in a.layers:
   for strip in layer.strips:
    for ch in strip.channelbags:
     for f in ch.fcurves:
      signature.update((f.data_path+str(f.array_index)).encode())
      v=np.empty(2*len(f.keyframe_points),np.float32)
      for key in ('co','handle_left','handle_right'):
       f.keyframe_points.foreach_get(key,v);signature.update(v.tobytes())
 return (s.camera.name,s.frame_start,s.frame_end,sorted(views),signature.hexdigest())



def dump(path,v):path.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def stamp(*a):print(*a,flush=True)

s.frame_set(1)
assert snapshot()[-1]=="f0886962deaf1a3df45ba2cf83f19e4c4ca00666ffe9d21860511cbac80982b6"
def label(o):return o.users_collection[0].name if o.users_collection else '-'
def xyz(o):
 a=np.array([unit(o.matrix_world@Vector(v)) for v in o.bound_box])
 return np.r_[a.min(0),a.max(0)]
def cg(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))

from mathutils import Matrix
rot=pi/18;rt=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def loc(p):return p@rt
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
def pts(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 M=np.array(o.matrix_world)
 return loc((a.reshape(-1,3)@M[:3,:3].T+M[:3,3]-[X,Y,0])*U)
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
def save(dest):
 assert not dest.exists(),dest
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
 stamp('SAVED',dest,dest.stat().st_size)

from mathutils.bvhtree import BVHTree
import bmesh
from collections import Counter
start=snapshot()
def suffix(i,tail):return next(o for o in cg(i).objects if not o.hide_render and o.name.endswith(tail))
def to_obj(ob,p):return ob.matrix_world.inverted()@Vector(pos(*orient(*p)))
def put(ob,idx,xyz):
 for h,v in zip(idx,xyz):ob.data.vertices[int(h)].co=to_obj(ob,v)
 ob.data.update()
def section(ob):
 p=pts(ob)
 for idx in pieces(ob):
  v=p[idx];yield idx,v,v.min(0),v.max(0)
def fold(c):
 a=Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0)))
 for ob in c.objects:
  ob.data.transform(a);ob.data.update()
def get(n):return D.materials['Basin | '+n]
cast,steel,black,bronze,ash,trim=[get('Citadel • '+i) for i in ['Cast apron','Tungsten','Milled graphite','Sand bronze','Pewter','Cut travertine']]
green=D.materials['Palette | 03 Atreides racing green']
gold=get('Gold inlay');ivory=get('Chalk coping');lim=get('Dust limestone');red=get('Citadel • Oxide enamel')
shade=get('Door shadow');glow=get('Lantern glass')
def bevel(c,w=0.24,seg=3):
 for ob in c.objects:
  mod=ob.modifiers.new('Milled edges','BEVEL')
  mod.limit_method='ANGLE';mod.angle_limit=.61;mod.harden_normals=True
  mod.width=w/U;mod.segments=seg;mod.use_clamp_overlap=True
def rect(x,y,z,w,d,r):
 a=w/2;b=d/2;r=min(r,a*.92,b*.92)
 return [(x+i,y+j,z) for i,j in [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]]
def plinth(m,x,y,z,w,d,h,cut,inset=0):
 b.rings(m,[rect(x,y,z,w,d,cut),rect(x,y,z+h,w-2*inset,d-2*inset,cut)])
def beam(m,p,q,w,h):
 a=np.array(p);j=np.array(q)
 b.box(m,*((a+j)*.5),np.linalg.norm(j[:2]-a[:2]),w,h,atan2(j[1]-a[1],j[0]-a[0]))
def check_parent():
 assert snapshot()==start

assert Path(D.filepath).name=='Arrakis_1_33_2_Arcades.blend'
# Reuse the twelve surveyed centreline segments of the current walls and the gate centres.
src=(root/'walls124.py').read_text(encoding='utf-8-sig')
exec(src[src.index('def gy('):src.index('for northern,path')])
assert len(runs)==4
master=group('Masonry | 1.33.3 • stone courses')
stone=get('Warm adobe');sand=get('Pale dune plaster');copper=get('Palm lattice')
counts=Counter()
for nr,(north,path) in enumerate(runs):
 H=157 if north else 139
 c=group(('North' if north else 'South')+(' | west' if path[0][0]<0 else ' | east')+' masonry',master)
 b=Batch(c,'Wall %d | bonded courses'%nr)
 for (x,y),(x1,y1) in zip(path,path[1:]):
  L=hypot(x1-x,y1-y);a=atan2(y1-y,x1-x);co=cos(a);si=sin(a)
  n=max(1,round(L/175));pitch=L/n
  def edge(u,v,z,w,d,rr=.42):
   return [(x+co*i-si*j,y+si*i+co*j,h) for i,j,h in rect(u,v,z,w,d,rr)]
  def course(m,u,q,z,w,h,v,d,r=.42,drop=0.):
   b.rings(m,[edge(u,q*v,z,w,d,r),edge(u,q*(v-drop),z+h,w,d,r)])
  for q in (-1,1):
   for j in range(n):
    mid=(j+.5)*pitch
    if abs(x+mid*co)<295:continue
    counts['dressed_bay_faces']+=1
    for row in range(2):
     # The broad foundation blocks stagger by half a stone.
     lo=mid-pitch*.5+16.3;hi=mid+pitch*.5-16.3
     t=(hi-lo)/5
     cut=[lo]+[lo+t*(i+row*.5) for i in range(1-row,5)]+[hi]
     for i,(l,h) in enumerate(zip(cut,cut[1:])):
      course(lim if row else stone,(l+h)*.5,q,.06+9.88*row,h-l-.30,9.68,36.66-.62*row,3.2,.86,.55)
      counts['foot_blocks']+=1
    # Shallow dressed faces stagger inside the existing three courses.
    for row,(z0,z1) in enumerate([(32.79,51.58),(52.75,71.55),(72.81,H-53)]):
     lo=mid-.284*pitch;hi=mid+.284*pitch
     if j%3==1:edges=[[lo,mid-21.5],[mid+21.5,hi]]
     else:edges=[[lo,mid-.155*pitch,mid+.103*pitch,hi] if row%2 else [lo,mid-.066*pitch,mid+.182*pitch,hi]]
     for stops in edges:
      for l,h in zip(stops,stops[1:]):
       course(lim,(l+h)/2,q,z0,h-l-.33,z1-z0,27.11,.96,.37)
       counts['inset_blocks']+=1
    course(sand,mid,q,30,pitch-26,1.31,29.48,5.25,.77)
    # Saddle stones around the principal battered buttresses, keyed to their original rake.
   for j in range(1,n):
    u=j*pitch
    if abs(x+u*co)<279:continue
    def saddle(z,extra,depth):
     f=(z+2)/(H+7)
     return edge(u,q*(60-28*f+depth/2-1.62),z,2*(16-7*f)+extra,depth,1.2)
    for ma,z0,z1,plus,dep in [(lim,0,12,4.12,4.8),(sand,12,14,4.7,5.2),(stone,14,17,3.1,3.9),(lim,H-23,H-12,2.2,4.1),(sand,H-12,H-10,4,5.2)]:
     b.rings(ma,[saddle(z0,plus,dep),saddle(z1,plus,dep)])
    for z in [30,52,74,H-24]:
     b.rings(copper,[saddle(z,.18,2.11),saddle(z+.59,.18,2.11)])
    counts['buttress_faces']+=1
 b.flush();bevel(c,.105,1)
# Dress the sloping side cheeks of both gates. No intrusion into either opening.
for north,y in [(False,-8059),(True,gy(0))]:
 c=group(('North' if north else 'South')+' | Gate abutments',master)
 b=Batch(c,('North' if north else 'South')+' | archivolts')
 z=141 if north else 165;ven=76 if north else 45
 for q in [-1,1]:
  for k in [-1,1]:
   def cheek(h,w,deep):
    f=(h+1)/(z+7)
    return rect(k*(184-10*f),y+q*(ven-7-15*f+44.5*(1-.35*f)+deep*.5-1.18),h,(76*(1-.35*f)-14)*w,deep,.72)
   for j in range(9):
    z0=1.6+(z+3)*j/9;z1=z0+(z+3)/9-.49
    b.rings(lim if j in (0,7,8) else stone,[cheek(z0,1,2.97),cheek(z1,1,2.97)])
   for z0 in (14,z-9):
    b.rings(sand,[cheek(z0,1.08,4.93),cheek(z0+1.9,1.08,4.93)])
   for j in range(6):
    ht=(z-19)/6
    b.box(lim,k*90,y+q*((81 if north else 57)+.15),1+j*ht,7.8,13,ht-.52)
   counts['gate_cheeks']+=1
  for i in range(17):
   b.box(lim,(i-8)*16.25,y+q*38.46,z+3,15.84,1.7,7.1)
 b.flush();bevel(c,.17,2)
check_parent()
dump(W/'masonry.json',dict(counts))
stamp('Masonry',counts)
s['1.33.3 | Masonry']='Both curtain walls, both gate abutments. South open, north sealed.'
save(root/'Arrakis_1_33_3_Masonry.blend')
