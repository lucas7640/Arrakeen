import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent))
import baseline
D=bpy.data;s=bpy.context.scene
def audit():
 baseline.check()
 dg=bpy.context.evaluated_depsgraph_get();v=[];tri=[]
 for o in s.objects:
  if o.type!='MESH' or o.hide_render or o.name in D.collections['Flight | Kestrel'].all_objects:continue
  ev=o.evaluated_get(dg);m=ev.data;start=len(v)
  v.extend([ev.matrix_world@pt.co for pt in m.vertices])
  tri.extend([tuple(start+i for i in t.vertices) for t in m.loop_triangles])
 terrain=BVHTree.FromPolygons(v,tri,all_triangles=True)
 roots=[D.objects[n] for n in ['Kestrel | Camera follower','L1 | Formation','L2 | Formation']]
 wings=[o for o in s.objects if 'Hinge' in o.name];assert len(wings)==18
 samples={};sil={}
 for o in D.collections['Flight | Kestrel'].all_objects:
  if o.type!='MESH' or o.hide_render:continue
  base=o.parent
  while base not in roots+wings:base=base.parent
  tf=base.matrix_world.inverted()@o.matrix_world
  samples.setdefault(base,[]).extend([tf@Vector(c) for c in o.bound_box])
  ev=o.evaluated_get(dg)
  sil.setdefault(base,[]).extend([(*tuple(tf@p.co),1) for p in ev.data.vertices])
 sil={k:np.array(a) for k,a in sil.items()}
 margins=[1e5]*3;space=999;clear=999;radius=0;tracks=[[],[],[]];maxstep=0
 for step in range(1149):
  f=1+step/4;s.frame_set(int(f),subframe=f%1)
  inv=roots[0].matrix_world.inverted()
  assert (s.camera.matrix_world.translation-roots[0].matrix_world.translation).length<.001
  ranges=[[],[],[]]
  glance=147<=f<=180
  if glance:
   P=np.array(s.camera.calc_matrix_camera(dg,x=960,y=540)@s.camera.matrix_world.inverted())
  for j,r in enumerate(roots):
   q=r.matrix_world.translation.copy()
   if tracks[j]:maxstep=max(maxstep,(q-tracks[j][-1]).length)
   tracks[j].append(q)
  for base,points in samples.items():
   j=roots.index(base if base in roots else base.parent);M=base.matrix_world.copy()
   if glance and j:
    clip=sil[base]@(P@np.array(M)).T
    assert np.min(clip[:,3])>0
    clear=min(clear,(1-np.max(np.abs(clip[:,:2]/clip[:,3:4])))/2)
   for p in points:
    wp=M@p;ranges[j].append(inv@wp)
    radius=max(radius,(wp-tracks[j][-1]).length)
    q=terrain.ray_cast((wp.x,wp.y,75),(0,0,-1))[0]
    if q:margins[j]=min(margins[j],wp.z-q.z)
  for a,b in [(0,1),(0,2),(1,2)]:
   gap=max(max(min(p[k] for p in ranges[a])-max(p[k] for p in ranges[b]),min(p[k] for p in ranges[b])-max(p[k] for p in ranges[a])) for k in range(3))
   space=min(space,gap)
 print('Quarter-frame test',margins,space,clear,radius,maxstep,flush=True)
 assert min(margins)>0 and space>0 and clear>0 and radius<6.5
 s.frame_set(1)
 return tracks
if __name__=='__main__':audit()
