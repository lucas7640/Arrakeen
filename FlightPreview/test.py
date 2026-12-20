import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=bpy.data;s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
v=[];tri=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or o.name in D.collections['Flight | Kestrel'].all_objects:continue
 ev=o.evaluated_get(dg);m=ev.data;start=len(v)
 v.extend([ev.matrix_world@pt.co for pt in m.vertices])
 tri.extend([tuple(start+i for i in t.vertices) for t in m.loop_triangles])
terrain=BVHTree.FromPolygons(v,tri,all_triangles=True)
roots=[D.objects[n] for n in ['Kestrel | Camera follower','L1 | Formation','L2 | Formation']]
wings=[o for o in s.objects if 'Hinge' in o.name]
assert len(wings)==18
samples={}
for o in D.collections['Flight | Kestrel'].all_objects:
 if o.type!='MESH' or o.hide_render:continue
 base=o.parent
 while base not in roots+wings:base=base.parent
 tf=base.matrix_world.inverted()@o.matrix_world
 samples.setdefault(base,[]).extend([tf@Vector(c) for c in o.bound_box])
gmin=999;space=999;clear=999;wing=set()
for f in range(1,289):
 s.frame_set(f)
 inv=roots[0].matrix_world.inverted()
 wing.add(round(wings[0].rotation_euler.z,3))
 assert (s.camera.matrix_world.translation-roots[0].matrix_world.translation).length<.001
 ranges=[[],[],[]]
 for base,points in samples.items():
  j=roots.index(base if base in roots else base.parent)
  M=base.matrix_world.copy()
  for p in points:
   wp=M@p;ranges[j].append(inv@wp)
   q=terrain.ray_cast((wp.x,wp.y,60),(0,0,-1))[0]
   if q and wp.z-q.z<gmin:
    gmin=wp.z-q.z
    if gmin<.3:print(f,base.name,wp,q,gmin)
 for a,b in [(0,1),(0,2),(1,2)]:
  gap=max(max(min(p[k] for p in ranges[a])-max(p[k] for p in ranges[b]),min(p[k] for p in ranges[b])-max(p[k] for p in ranges[a])) for k in range(3))
  space=min(space,gap)
 if 147<=f<=180:
  for root in roots[1:]:
   x,y,z=world_to_camera_view(s,s.camera,root.matrix_world.translation)
   assert z>0;clear=min(clear,x,y,1-x,1-y)
 if f in (1,169,288):print(f,tuple(roots[0].matrix_world.translation))
print('min vertical terrain margin',gmin,'separation',space,'glance center margin',clear,'wing poses',len(wing))
assert gmin>0 and space>0 and clear>.1 and len(wing)>100
