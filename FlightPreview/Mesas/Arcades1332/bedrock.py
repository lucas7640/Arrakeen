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

assert Path(D.filepath).name=='Arrakis_1_33_3_Masonry.blend'

route=root/'Efficiency132Route'
F=np.load(route/'frames.npy')
A=np.load(route/'moving.npy',mmap_mode='r')
inventory=json.loads((route/'inventory.json').read_text(encoding='utf8'))
names=[inventory['objects'][i]['name'] for i in inventory['dynamic']]
assert A.shape==(5760,len(names),6) and len(F)==5760

bounds=np.concatenate([A[:,0:51],A[:,100:355]],axis=1)
wings=bounds.reshape(5760,6,51,6)
fleet=np.concatenate([wings[:,:,:,:3].min(2),wings[:,:,:,3:].max(2)],axis=2)
fleet=np.concatenate([fleet,np.tile(F[:,None,2:5],(1,1,2))],1)
fl=fleet.reshape(-1,16,7,6)
sweep=np.concatenate([fl[:,:,:,:3].min(1),fl[:,:,:,3:].max(1)],axis=2).reshape(-1,6)

def fade(a):
 t=np.clip(a,0,1);return t*t*(3-2*t)
anchors=[]
for i in [357,358,359,360]:
 for ob in cg(i).objects:
  if ob.hide_render or ob.type!='MESH':continue
  for _,v,_,_ in section(ob):
   pts0=v@rt.T;anchors.append(pts0[:,:2].mean(0))
anchors=np.unique(np.round(np.array(anchors)/100,0)*100,axis=0)
report={}
for ob in [*cg(201).objects,*cg(202).objects]:
 if ob.hide_render or ob.type!='MESH':continue
 v=pts(ob)@rt.T;N=len(v);d=ob.data
 assert d.users==1 and N>50000
 x,y,z=v.T
 def noise(x,y,cell):
  a=x/cell;b=y/cell;i=np.floor(a);j=np.floor(b)
  def key(i,j):
   h=np.sin(i*57.378+j*93.256)*41452.083
   return 2*(h-np.floor(h))-1
  u=fade(a-i);w=fade(b-j)
  return (1-u)*((1-w)*key(i,j)+w*key(i,j+1))+u*((1-w)*key(i+1,j)+w*key(i+1,j+1))
 # Taper out before the original toe, summit seams and occupied shelves.
 gain=fade((z-115)/188)*fade((z.max()-z)/97)
 for i,j in anchors:
  gain=np.minimum(gain,fade((np.hypot(x-i,y-j)-217)/164))
 # All vertices within the camera and aircraft sweep stay pinned, including a 115 m buffer.
 # Tile the first broad-phase pass to avoid a dense vertex by frame matrix.
 cells=np.floor(v/420).astype(np.int64)
 gid=np.array([1000000,1000,1])
 def blocks(val):
  order=np.argsort(val)
  return [(val[t[0]],t) for t in np.split(order,np.flatnonzero(np.diff(val[order]))+1)]
 protects=np.zeros(N,dtype=bool)
 sw=sweep[sweep[:,5]>0]
 for _,ids in blocks(cells@gid):
  if not np.any(gain[ids]):continue
  a=cells[ids[0]]*420
  close=sw[((sw[:,3:]>a-205)&(sw[:,:3]<a+625)).all(axis=1)]
  if not len(close):continue
  p=v[ids,None,:]
  dist=np.max(np.maximum(close[:,:3]-p,p-close[:,3:]),axis=2).min(axis=1)
  gain[ids]*=fade((dist-115)/90)
  protects[ids]=dist<=115
 d.calc_loop_triangles()
 ts=np.empty(3*len(d.loop_triangles),np.int32);d.loop_triangles.foreach_get('vertices',ts);ts=ts.reshape(-1,3)
 def normals(q):
  a,b,c=q[ts].transpose(1,0,2)
  h=np.cross(b-a,c-a);return h/(np.linalg.norm(h,axis=1)[:,None]+1e-20)
 before=normals(v)
 # Long weathered bedding, then narrow broken gullies. Only height changes, preserving plan and triangle budget.
 fault=noise(x+z*.14,y,373)
 p=x+.18*y+34*fault; q=y-.28*x
 shelves=z+22*fault+.031*x-.019*y
 bed=np.tanh(2.6*np.sin(shelves*.052+.38*np.sin(shelves*.023)))
 broken=np.abs(noise(p,q,168)+.45*noise(q,p,83))-.39
 chips=noise(p+z*.28,q,49)
 incise=1.-np.minimum(1,np.abs(noise(x+.35*z,y-.23*z,210))*3.6)
 h=(6.05*bed+12*broken+4.5*chips-8.65*incise+1.96)*gain
 h=np.clip(h,-17.5,15.0)
 current=v.copy()
 for l in range(15):
  current[:,2]=z+h
  cosine=(before*normals(current)).sum(1)
  bad=cosine<.72
  if not bad.any():break
  h[np.unique(ts[bad])]*=.51
 assert cosine.min()>.715
 assert np.array_equal(current[protects],v[protects]) and np.all(h[z<115]==0)
 M=np.array(ob.matrix_world);co=np.empty(3*N,'f');d.vertices.foreach_get('co',co)
 co=co.reshape(-1,3)
 co0=co.copy()
 co+=(h/U)[:,None]*np.linalg.inv(M[:3,:3])[:,2]
 assert np.array_equal(co0[gain==0],co[gain==0])
 d.vertices.foreach_set('co',co.ravel());d.update()
 report[ob.name]=dict(vertices=N,triangles=len(ts),displaced=int((abs(h)>.001).sum()),pinned_near_route=int(protects.sum()),max_delta_m=round(float(abs(h).max()),4),min_normal_dot=round(float(cosine.min()),4),rms_displaced_m=round(float(np.sqrt(np.mean(h[gain>0]**2))),3))
 stamp(ob.name,report[ob.name])
assert len(report)==3
s['1.35.0 | Bedrock']='Erosion on three mountain grids. Pinned foothills, lookout shelves and six-craft corridor.'
dump(W/'bedrock.json',report)
check_parent()
save(root/'Arrakis_1_35_0_Bedrock.blend')
