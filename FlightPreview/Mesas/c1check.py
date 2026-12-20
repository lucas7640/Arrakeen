from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils.bvhtree import BVHTree
from itertools import combinations
root=D.collections['270 | NIGHTJAR   •   04 + 06']
def layer(k):return next(c for c in root.children if c.name.startswith(str(k)+' |'))
r=D.objects['Kestrel | Camera follower']
print('other',[(c.name,len(c.objects)) for c in D.collections if c.name.startswith(('26 |','27 |','28 |'))])
dg=bpy.context.evaluated_depsgraph_get()
def points(o):
 T=o.matrix_local if o.parent==r else o.parent.matrix_local@o.matrix_local
 return np.array([T@v.co for v in o.evaluated_get(dg).data.vertices])*U
def vec(o):
 p=points(o);return p[:,[0,2,1]]-[.78,0,0]
def arrays(ob):
 v=[];f=[]
 for o in ob:
  if o.type!='MESH':continue
  m=o.evaluated_get(dg).data;n=len(v)
  v.extend(vec(o));f.extend([tuple(n+i for i in t.vertices) for t in m.loop_triangles])
 return BVHTree.FromPolygons(v,f,all_triangles=True)
solid=[o for o in root.all_objects if o.type=='MESH' and not o.hide_render and o.name not in layer(278).objects]
verts=np.vstack([vec(o) for o in solid])
print('bounds',verts.min(0),verts.max(0),'size',np.ptp(verts,0))
print('radius',np.linalg.norm(verts+[.78,0,0],axis=1).max())
for n in [274,275]:
 print(n,len(layer(n).objects),2*min(np.min(np.abs(vec(o)[:,0])) for o in layer(n).objects))
bvh=arrays(solid)
mn=9;mx=0;floor=0;bad=0
for x in np.arange(-.38,.39,.02):
 for y in np.arange(-.49,6.96,.04):
  a=bvh.ray_cast((x,y,-.55),(0,0,-1))[0];b=bvh.ray_cast((x,y,-.55),(0,0,1))[0]
  if not a or not b:bad+=1;continue
  mn=min(mn,b.z-a.z);mx=max(mx,b.z-a.z);floor=max(floor,abs(a.z+1.11))
print('central strip 76 cm: height',mn,mx,'deviation',floor,'missing',bad)
print('hub poses',[(o.name,tuple(round(u,3) for u in o.location*U)) for o in layer(278).objects if o.type=='EMPTY'][:4])
blades=[o for o in layer(278).objects if o.type=='MESH']
collisions=set();minsep=100;span=0;maxr=0;poses=0
esc=[D.objects[n] for n in ['L1 | Formation','L2 | Formation']]
def escortBounds():
 ob=[]
 for par in esc:
  T=r.matrix_world.inverted()
  bounds=np.array([[T@o.matrix_world@Vector(p) for p in o.bound_box] for o in par.children_recursive if o.type=='MESH' and not o.hide_render])*U
  ob.extend([(a.min(0),a.max(0)) for a in bounds])
 return np.array(ob)
for k in range(40):
 s.frame_set(1+k//4,subframe=(k%4)/4);poses+=1
 boxes=escortBounds()
 if k==0:print('escort objects',len(boxes))
 trees=[arrays([o]) for o in blades]
 for i,j in combinations(range(8),2):
  if trees[i].overlap(trees[j]):collisions.add((k,i,j))
 vs=[points(o) for o in blades]
 for a in vs+[verts+[.78,0,0]]:
  d=np.maximum(0,np.maximum(a.min(0)-boxes[:,1],boxes[:,0]-a.max(0)))
  minsep=min(minsep,np.linalg.norm(d,axis=1).min())
 v=np.vstack(vs);span=max(span,np.ptp(v[:,0]));maxr=max(maxr,np.linalg.norm(v,axis=1).max())
print('sampled poses',poses,'collision count',len(collisions),'escort AABB lower gap',minsep,'span',span,'wing radius',maxr)
print('issues',sorted(collisions)[:4])
