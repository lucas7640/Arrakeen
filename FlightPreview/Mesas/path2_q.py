from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
plan=json.loads((out/'Sunward/plan2.json').read_text())
from collections import Counter
p=plan['gate']+[[1300,-7000],[1268,-6900],[1273,-6790],[1300,-6720],[1300,-6650],[1300,-5550],[1300,-5549],[1300,-5439],[1300,-5414]]
coords=[]
for a,b in zip(p,p[1:]):
 n=ceil(dist(a,b)/.35)
 coords.extend((1-j/n)*np.array(a)+(j/n)*np.array(b) for j in range(n))
coords=np.array(coords)
print('Total route to porch',sum(dist(a,b) for a,b in zip(p,p[1:])),len(coords),flush=True)
coords2=coords[::9]
minv=1e10
for c in (111,112,102):
 for o in list(layer(c).objects):
  o.hide_viewport=True
  v=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',v)
  xy=(v.reshape(-1,3)[:,:2]-[X,Y])*U
  if c!=102:
   for x,y in xy[(xy[:,1]<-5340)&(xy[:,0]>-90)&(xy[:,0]<1450)]:minv=min(minv,np.hypot(coords2[:,0]-x,coords2[:,1]-y).min())
  else:assert min(abs(xy[:,0]-1300))>3.39
print('Nearest housing centre to route samples',minv);assert minv>33
s.frame_set(4320)
dg=bpy.context.evaluated_depsgraph_get()
def floor(x,y):
 h,p0,n,i,o,m=s.ray_cast(dg,Vector(pos(x,y,25)),Vector((0,0,-1)),distance=26/U)
 return (o.name,round(p0.z*U,4)) if h else ('MISSING',-50)
for side in [0,-2,2]:
 data=[floor(x+side,y) for x,y in coords]
 levels=np.array([z for name,z in data])
 jumps=np.where(abs(np.diff(levels))>.19)[0]
 print('Track',side,'steps over .19',len(jumps),'worst',np.max(abs(np.diff(levels))),Counter(name for name,z in data).most_common(4))
 for j in jumps[:4]:print(coords[j],data[j],data[j+1])
print('Road meshes',[(o.name,len(o.data.polygons)) for o in layer(114).objects])
# Test primary centreline connectivity from the actual saved road ribbons, before their paving caps.
o=next(o for o in layer(114).objects if o.name.endswith('Umber paving'))
v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
v=(v.reshape(-1,3)-[X,Y,0])*U
k=0;parent=list(range(198));hubs=np.array(plan['hubs'])
def root(i):
 while parent[i]!=i:i=parent[i]
 return i
err=0
for path,w in plan['roads']:
 n=len(path);q=v[k:k+n*2,:2].reshape(-1,2,2).mean(1);k+=2*n
 err=max(err,np.max(abs(q-path)))
 if n==2:continue
 a,b=[np.linalg.norm(hubs-t,axis=1).argmin() for t in q[[0,-1]]]
 assert dist(hubs[a],q[0])<.01 and dist(hubs[b],q[-1])<.01
 parent[root(a)]=root(b)
print('Components',len(set(root(i) for i in range(198))),'max error m',err)
assert len(set(root(i) for i in range(198)))==1 and err<.01

