from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

from collections import Counter
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
origin=np.array([7.5,8124.72,0])
owners=Counter();ids={};bb=[];names=[];refs=[]
for i in dg.object_instances:
 if not i.is_instance or not i.show_self:continue
 ob=i.object
 if ob.type!='MESH' or i.parent.hide_render:continue
 if ob.name not in ids:
  ids[ob.name]=len(bb)
  bb.append(np.array(ob.bound_box));names.append(ob.name)
 owners[i.parent.name]+=1
 refs.append((ids[ob.name],np.array(i.matrix_world)))
print('all instances',len(refs),owners.most_common(10),len(names),flush=True)
idx=np.array([r[0] for r in refs]);M=np.array([r[1] for r in refs])
a=np.array(bb)[idx]@M[:,:3,:3].transpose(0,2,1)+M[:,None,:3,3]
a=a*1.5-origin
ok=(a[:,:,2].min(1)<5.3)&(a[:,:,2].max(1)>.5)
print('relevant',ok.sum())
np.savez(P/'sites.npz',bounds=a[ok],ids=idx[ok],names=np.array(names))
print('done',flush=True)
