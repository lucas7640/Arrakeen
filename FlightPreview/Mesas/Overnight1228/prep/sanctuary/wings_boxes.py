# what stands on or against the side wings south of the height map: vertices of every other object inside the wing strips (frame of roof.py), no rays
import bpy,numpy as np
from mathutils import Matrix
s=bpy.context.scene;s.frame_set(4860);F=bpy.data.objects['Sanctuary site | frame'];I=(F.matrix_world@Matrix.Translation((-193.54,0,0))).inverted();dg=bpy.context.evaluated_depsgraph_get();n=0;out=[]
for i in dg.object_instances:
    o=i.object
    if o.type!='MESH':continue
    M=np.array(I@i.matrix_world);c=np.array(o.bound_box)@M[:3,:3].T+M[:3,3];a,b=c.min(0),c.max(0)
    if b[1]<-1100 or a[1]>-600 or b[2]<33 or a[0]>602 or b[0]<-602 or (a[0]>-536 and b[0]<536):continue
    m=o.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];x=np.abs(v[:,0]);k=(x>538)&(x<601)&(v[:,1]<-598)&(v[:,1]>-1100)&(v[:,2]>33.5);n+=1
    if k.any():w=v[k];out.append((o.name.encode('ascii','replace').decode()[:46],int(k.sum()),np.r_[w.min(0),w.max(0)].round(1).tolist()))
print('WING looked at',n,'objects near the strips')
for r in sorted(out,key=lambda r:-r[1])[:30]:print('WING',*r)
