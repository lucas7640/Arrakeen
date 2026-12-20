import bpy,sys,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
import baseline
s=bpy.context.scene;D=bpy.data
baseline.check();cam=s.camera
dg=bpy.context.evaluated_depsgraph_get()
for f in [1,80,145,159,240,288]:
 s.frame_set(f);inv=cam.matrix_world.inverted();flags=[]
 for o in D.collections['Flight | Kestrel'].all_objects:
  if o.type!='MESH' or o.hide_render:continue
  ev=o.evaluated_get(dg);depth=[-(inv@ev.matrix_world@Vector(v)).z for v in ev.bound_box]
  if min(depth)<=cam.data.clip_start<=max(depth):flags.append(o.name)
 print(f,'near-plane candidates',flags)
 n=0;hits=set()
 for a in range(-16,17):
  for b in range(-8,9):
   ray=cam.matrix_world.to_quaternion()@Vector((a/40*18/cam.data.lens,b/20*10.125/cam.data.lens,-1))
   hit,p,norm,idx,o,mat=s.ray_cast(dg,cam.matrix_world.translation,ray.normalized(),distance=.52)
   if hit:n+=1;hits.add(o.name)
 print('Central obstructions',n,hits)
for name in ['Sirocco | monocoque','R2 | Continuous hull']:
 o=D.objects[name];ev=o.evaluated_get(dg);print(name,'hull Z',min(v.co.z for v in ev.data.vertices),max(v.co.z for v in ev.data.vertices))
print('all 6 dunes: ',[o.name for o in s.objects if 'Barchan' in o.name])
