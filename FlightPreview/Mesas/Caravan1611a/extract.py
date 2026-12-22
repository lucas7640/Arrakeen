from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

from collections import Counter
s.frame_set(1)
origin=np.array([7.5,8124.72,0])
def xyz(a,M):
 m=np.asarray(M)
 return a@m[:3,:3].T*U+m[:3,3]*U-origin
def verts(mesh):
 a=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',a.ravel());return a
def tris(mesh):
 a=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',a.ravel());return a
def emit(name,data):(P/name).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding="utf8")
for k in ['profiles','network']:
 t=next(t for t in D.texts if 'Crossroads' in t.name and k+'.json' in t.name)
 (P/(k+'.json')).write_text(t.as_string(),encoding='utf8')
for o in s.objects:
 k=o.get('road type')
 if not k or o.type!='MESH' or o.hide_render:continue
 a=xyz(verts(o.data),o.matrix_world)
 t=tris(o.data)[:o['triangles']]
 np.savez(P/(k+'.npz'),v=a[:t.max()+1],t=t)
 print('Surface',k,len(t),np.min(a[t.ravel()],axis=0),np.max(a[t.ravel()],axis=0),flush=True)
fleet={}
for o in s.objects:
 if not o.get('Dray ID'):continue
 i=o['Dray ID']
 print(i,o.name,o.rotation_mode,o.rotation_euler.z,len(o.children),o.animation_data,o.scale[:],o.hide_render)
 a=np.vstack([xyz(verts(c.data),o.matrix_world.inverted()@c.matrix_world)+origin for c in o.children])
 fleet[i]=dict(name=o.name,start=list(np.array(o.matrix_world.translation)*U-origin),matrix=np.array(o.matrix_world).tolist(),heading=o.matrix_world.to_euler().z,low=a.min(0).tolist(),high=a.max(0).tolist(),parent=o.parent.name if o.parent else None)
assert len(fleet)==40
emit('fleet.json',fleet)
print(fleet[2],flush=True)
emit('original.json',json.loads(s['Transit placements']))
print('camera',cam.name,cam.data.lens,cam.data.sensor_width,s.render.resolution_x,s.render.resolution_y,flush=True)
dg=bpy.context.evaluated_depsgraph_get()
classes=Counter();regions=Counter()
# Catalogue realized geometry and the point-instanced city
obstacles=[];objects={};models={};idx=0;owners=Counter()
for inst in dg.object_instances:
 ob=inst.object
 if ob.type!='MESH' or ob.hide_render or ob.name.startswith('Dray') or ob.get('road type'):continue
 owner=inst.parent if inst.is_instance else ob
 if owner.hide_render or not inst.show_self:continue
 bb=xyz(np.asarray(ob.bound_box),inst.matrix_world)
 if bb[:,2].min()>5 or bb[:,2].max()<.31:continue
 if np.max(np.abs(bb[:,:2].mean(0))-np.ptp(bb[:,:2],axis=0)*.5)>8600:continue
 key=ob.data.as_pointer()
 if key not in models:
  mesh=ob.data
  models[key]=len(models)
  idx=models[key]
  np.savez(P/'geo'/(str(idx)+'.npz'),v=verts(mesh),t=tris(mesh))
 idx=models[key]
 owners[owner.name]+=1;classes[ob.name]+=1
 obstacles.append((idx,ob.name,owner.name,np.array(inst.matrix_world).tolist()))
emit('obstacles.json',obstacles)
print('Instances',len(obstacles),'models',len(models),flush=True)
print(owners.most_common(10),flush=True)
print(classes.most_common(10),flush=True)
# actual camera, animation, and local framing sampled at 1s intervals using the approved poses
src=np.load(P.parent/'Sirocco167c'/'PreviewCache'/'cast.npy',mmap_mode='r')
def curves(d):return d.animation_data.action.layers[0].strips[0].channelbag(d.animation_data.action_slot).fcurves
cur={f.data_path:f for f in curves(cam.data)}
frames=np.arange(1,s.frame_end+1,6)
np.savez(P/'pilot.npz',frames=frames,matrix=src[frames-1,0],lens=[cur['lens'].evaluate(i) for i in frames],shift=[[cur[t].evaluate(i) for t in ('shift_x','shift_y')] for i in frames])
print('Done',flush=True)
