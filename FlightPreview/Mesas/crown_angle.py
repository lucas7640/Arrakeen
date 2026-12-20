from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
from mathutils.bvhtree import BVHTree
track=(np.loadtxt(out/'formation.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3)-[X,Y,0])*U
v=[];t=[]
for k in [41,43,44,103]:
 for o in layer(k).objects:
  if o.type!='MESH':continue
  n=len(v);v.extend([(x-153.25,y+2320,z) for x,y,z in [unit(o.matrix_world@p.co) for p in o.data.vertices]])
  t.extend([tuple(n+i for i in f.vertices) for f in o.data.loop_triangles])
tree=BVHTree.FromPolygons(v,t,all_triangles=True)
for a in range(-50,51,5):
 c=cos(radians(a));s0=sin(radians(a))
 ar=track.reshape(-1,3,3)[5220:6810:4].reshape(-1,3)
 ar=ar@np.array([[c,-s0,0],[s0,c,0],[0,0,1]])
 print(a,round(min(tree.find_nearest(p)[3] for p in ar),2),np.round([1896.75*c+540*s0,1896.75*s0-540*c]))

