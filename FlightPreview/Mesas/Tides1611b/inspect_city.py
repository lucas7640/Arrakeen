from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

from collections import Counter
s.frame_set(1);origin=np.array([7.5,8124.72,0])
def v(o):
 a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel())
 m=np.array(o.matrix_world);return (a@m[:3,:3].T+m[:3,3])*1.5-origin
print('Flight crowds',s.get('Flight crowds'))
out={}
for o in s.objects:
 if o.name.startswith(('Courtyard | Group','Porch | Group','Stair | Group')):
  pts=v(o);out[o.name]=pts
  if o.name.endswith('00'):
   print(o.name,len(pts),pts.min(0),pts.max(0),np.round(o.matrix_world,5), 'mod',[(m.name,m.node_group.name) for m in o.modifiers],[(a.name,a.data_type) for a in o.data.attributes])
   print('rot',np.array(o.data.attributes['Rotation'].data[0].vector),'scale',np.array(o.data.attributes['Scale'].data[0].vector))
   if o.name.startswith('Courtyard'):
    print([(z.bl_idname,z.name)for z in o.modifiers[0].node_group.nodes])
    print('links',[(l.from_node.name,l.to_node.name,l.to_socket.name)for l in o.modifiers[0].node_group.links])
np.savez(P/'congregation.npz',**out)
for o in s.objects:
 if o.type!='MESH' or o.hide_render or 'Group' in o.name or o.get('road type'):continue
 m=np.array(o.matrix_world)
 p=np.array(o.bound_box);p=(p@m[:3,:3].T+m[:3,3])*1.5-origin
 lo=p.min(0);hi=p.max(0)
 if np.any(hi<[500,-650,-2]) or np.any(lo>[1650,430,25]) or max(hi[:2]-lo[:2])<120:continue
 print('floor',o.name,lo.round(2),hi.round(2),len(o.data.vertices))
print('ok',flush=True)
