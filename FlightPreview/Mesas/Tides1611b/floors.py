from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

origin=np.array([7.5,8124.72,0])
out={}
for o in s.objects:
 if o.hide_render or o.type!='MESH':continue
 if o.name.startswith(('Court paving |','Shade and gate |','Oracle sanctuary |','Alia | watchtower |')):
  me=o.data;a=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',a.ravel())
  idx=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',idx.ravel())
  m=np.array(o.matrix_world)
  a=(a@m[:3,:3].T+m[:3,3])*1.5-origin
  t=a[idx]
  q=t[(t[:,:,2].min(1)<2.6)&(t[:,:,2].max(1)>.1)]
  if len(q):out[o.name]=q
np.savez(P/'court.npz',**out)
for k,t in out.items():print(k,len(t),t[:,:,2].min(),t[:,:,2].max())
for i in range(10):
 o=D.objects['Pilgrim %02d'%i]
 print(i,o.dimensions[:],o.location[:],o.rotation_euler[:],o.scale[:], [m.name for m in o.data.materials])
for typ in ['GeometryNodeSampleCurve','FunctionNodeAxesToRotation','FunctionNodeAlignEulerToVector','GeometryNodeGeometryToInstance','FunctionNodeAlignRotationToVector']:
 try:
  g=D.node_groups.new('check','GeometryNodeTree');n=g.nodes.new(typ)
  if hasattr(n,'use_all_curves'):n.use_all_curves=False;n.mode='LENGTH'
  print(typ,[(p.name,p.enabled)for p in n.inputs],[(p.name,p.enabled)for p in n.outputs])
 except Exception as e:print(e)
