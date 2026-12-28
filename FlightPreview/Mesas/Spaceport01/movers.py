# Reads the city and records where everything that moves is near the port. Saves only movers_N.npz.
# blender -b --factory-startup CITY.blend --python movers.py -- PART PARTS     (run the parts side by side)
import bpy,sys,numpy as np,time
from pathlib import Path
P=Path(__file__).resolve().parent;I,K=map(int,sys.argv[sys.argv.index('--')+1:][:2]);T=time.time();s=bpy.context.scene;D=bpy.data;U=1.5;O=np.array([7.5,8124.72,0])
s.frame_set(1);slide=D.objects['1.6.12 | World slide']
want=('174a','411 |','412 |','413 |','Lower • Supply','Arrival 04','23 | Escort','23 | Duncan','171 |')
names={o.name for c in D.collections if c.name.startswith(want) for o in c.objects}
need=set()
for n in names:
    o=D.objects[n]
    while o:need.add(o);o=o.parent
for o in s.objects:
    if o not in need and o.type in('MESH','CURVE','CURVES','POINTCLOUD','VOLUME') and not o.hide_viewport:o.hide_viewport=True
fr=sorted(set(range(1,6673,240))|set(range(1400,1941,20)))[I::K];B=[];N=[];F=[];done=[]
lo=np.array([3780,-7000]);hi=np.array([6560,-2600])
for f in fr:
    if time.time()-T>75:print('STOPPED EARLY before',f);break
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();S=np.array(slide.matrix_world.inverted());done.append(f)
    for k in dg.object_instances:
        ow=k.parent.original.name if k.is_instance and k.parent else k.object.original.name
        if ow not in names or k.object.type!='MESH':continue
        M=S@np.array(k.matrix_world);c=M[:2,3]*U-O[:2]
        if (c<lo-400).any() or (c>hi+400).any():continue
        b=np.array(k.object.bound_box);w=(b@M[:3,:3].T+M[:3,3])*U-O;a,c=w.min(0),w.max(0)
        if (c[:2]<lo).any() or (a[:2]>hi).any():continue
        B.append((a,c));N.append(ow);F.append(f)
np.savez_compressed(P/f'movers_{I}.npz',B=np.array(B),N=np.array(N),F=np.array(F),done=np.array(done))
print('MOVERS',len(B),'frames',len(done),'of',len(fr),'t',round(time.time()-T,1))
