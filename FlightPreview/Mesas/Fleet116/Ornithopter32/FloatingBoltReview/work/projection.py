from pathlib import Path
import bpy,numpy as np, json, math
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
from collections import Counter
P=Path(__file__).resolve().parent
S=bpy.context.scene;D=bpy.data
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
cam=S.camera;eye=cam.matrix_world.translation
assert S.frame_current==1 and cam.name=="Paul's eye"
def px(v):
 q=world_to_camera_view(S,cam,Vector(v))
 return np.array([960*q.x,540*(1-q.y),1000*q.z])
def world(o):
 o=o.evaluated_get(dg)
 mx=np.array(o.matrix_world)
 v=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',v)
 return v.reshape(-1,3)@mx[:3,:3].T+mx[:3,3]
def shoot(x,y):
 # Pixel coords from upper left. Same near clip as the review.
 corners=cam.data.view_frame(scene=S)
 u,v=x/960,y/540
 xs,ys,z=zip(*corners)
 w=Vector((min(xs)+(max(xs)-min(xs))*u,max(ys)+(min(ys)-max(ys))*v,z[0]))
 ray=cam.matrix_world.to_3x3()@w
 p=eye+ray*(.18/-z[0]);ray.normalize()
 b,q,n,j,o,m=S.ray_cast(dg,p,ray,distance=1.)
 return (o.name,round((q-eye).length*1000,3)) if b else ('empty',None)
targets=[o for o in S.objects if o.name.startswith(('C 167 | Recess','C 167 | Hex fastener')) and not o.hide_render]
tab={}
for o in sorted(targets,key=lambda o:o.name):
 v=world(o)
 c=(v.min(0)+v.max(0))*.5
 q=np.stack([px(w) for w in v])
 print(o.name,len(v),'center mm',(1000*c).round(2),'pixel',px(c).round(2),'bounds',q.min(0).round(2),q.max(0).round(2),'parent',o.parent,'view',o.hide_viewport,'render',o.hide_render)
 tab[o.name]={'center_mm':(1000*c).tolist(),'px':px(c).tolist(),'bounds_min':q.min(0).tolist(),'bounds_max':q.max(0).tolist(),'render':o.hide_render,'viewport':o.hide_viewport}
for k in range(4,8):
 for name in ['Recess','Hex fastener']:
  key=f'C 167 | {name}.{k:03d}'
  if key in tab:print('at center',key,shoot(*tab[key]['px'][:2]))
legend={}; counts=Counter()
for j in range(395,414):
 row=''
 for i in range(567,640):
  key=shoot(i+.5,j+.5)[0];counts[key]+=1
  row+=legend.setdefault(key,'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'[len(legend)])
 print(j,row)
print(legend,counts)
(P/(Path(D.filepath).stem+'_proj.json')).write_text(json.dumps(tab,indent=2))
