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
s.frame_set(1)
def extent(v):return np.round(np.r_[v.min(0),v.max(0)],2).tolist()

def tree_for(*args,omit=()):
 v=[];tri=[];names=[]
 for j in args:
  for o in gid(j).objects:
   if o.type!='MESH' or o.hide_render or o.name.endswith(omit):continue
   start=len(v);v.extend(loc(pts(o)).tolist());tri.extend([tuple(start+i for i in t.vertices) for t in o.data.loop_triangles]);names.extend([o.name]*len(o.data.loop_triangles))
 return BVHTree.FromPolygons(v,tri,all_triangles=True),names
k=600/1001.4;dy=1000*(1-k)
def ys(y):return dy+k*y
z=443*k
roof,names=tree_for(41,229,103)
for x,y,t,w,d in [(350,894,155.5,35,35),(666,436,155.5,27,27),(551,-148,237,23,23),(188,874,155.5,37,28),(510,881,155.5,31,21),(663,-317,237,22,16),(465,-595,163.4,24,17),(664,117,163.4,27,16)]:
 top=[round(roof.ray_cast((x*k+a*w,ys(y)+e*d,400),(0,0,-1))[0].z-t*k,2) for a in (-.49,0,.49) for e in (-.49,0,.49)]
 print('roof',x,y,top);assert max(map(abs,top))<.04
for y in (980,985,987,988,989,990,995,999):
 print('rear gap',y,roof.ray_cast((0,y,200),(0,0,-1))[0].z)
def loop(a):
 l=77+a;b=35.5+a;r=19+.45*a
 return np.array([(-l+r,-b),(l-r,-b),(l,-b+r),(l,b-r),(l-r,b),(-l+r,b),(-l,b-r),(-l,-b+r)])
sun=loc(np.array(D.objects['Sun | late afternoon'].matrix_world.to_3x3()@Vector((0,0,1))))
for keys,omit in [([336],()),([336,335],('deep turquoise',))]:
 b,names=tree_for(*keys,omit=omit)
 for dr in [sun,(0,0,1)]:
  hits=[];allpts=[]
  for a in np.linspace(1.15,11.28,12):
   l=loop(a)
   for u,v in zip(l,np.roll(l,-1,axis=0)):
    for x,y in np.linspace(u,v,ceil(dist(u,v)),endpoint=False):
     hits.append(b.ray_cast((x,y+ys(420),z+1.645),dr,260)[0] is not None)
     allpts.append((x,y))
  if len(keys)==2:assert all(hits)
  print('Shade',keys,dr,sum(hits),len(hits),np.round(np.array(allpts)[~np.array(hits)][::50][:8],1).tolist())

def envelope(ids):
 return np.vstack([loc(pts(o)) for j in ids for o in gid(j).objects if o.type=='MESH' and not o.hide_render])
for ids in [(41,103,229,251),(43,44,321,322,328),(335,336,332,331),(41,103,229,251,331,332,335,336),(305,)]:
 q=envelope(ids);print(ids,extent(q),'dimensions',np.ptp(q,axis=0).round(2))
print('chart',next(n for n in D.materials['Atlas • position and heading'].node_tree.nodes if n.type=='TEX_IMAGE').image.name)
street=next(o for o in gid(334).objects if o.name.endswith('Umber paving'))
start=loc(pts(street))[:2]
assert np.linalg.norm(start[:,:2].mean(0)-[0,-1067.2])<.01
print('Streets',start.mean(0),loc(pts(street))[142:144].mean(0))
p=loc(np.load(out/'Homecoming17'/'tracks.npz')['p'])
h,n=tree_for(41,43,44,101,103,105,165,229,251,321,322,323,328,331,332,334,335,336)
for i,pp in enumerate(p[:2]):
 check=[]
 for j,u in enumerate(pp):
  pt,nn,idx,d=h.find_nearest(u,300)
  if pt is not None:check.append((d,j+1,n[idx]))
 print('closest changed geometry',i,min(check))
 # Check tall structures separately from floor-level surfaces during final descent.
assert abs(envelope([321])[:,2].max()-600)<.002
for o in gid(333).objects:assert o.modifiers[0].node_group
s.frame_set(5760)
for rig in ('Passage | Airframe','Return | Duncan'):
 u=D.objects[rig];xyz=loc(np.array(unit(u.matrix_world.translation)))
 deck,names=tree_for(305)
 hit,_,idx,d=deck.ray_cast(xyz,(0,0,-1))
 print('pad',rig,xyz,hit, names[idx],d);assert abs(hit.z-23.35)<.04 and abs(d-1.70802)<.05
print('Geometry checks passed')
