# Reads the city and records where every moving vehicle and crane part is near the factory. Saves only movers.npz.
import bpy,numpy as np,time
from pathlib import Path
P=Path(__file__).resolve().parent;T=time.time();s=bpy.context.scene;D=bpy.data;U=1.5;O=np.array([7.5,8124.72,0])
s.frame_set(1);slide=D.objects['1.6.12 | World slide']
names={o.name for c in D.collections if c.name.startswith(('173a','327 |','Harvester carrier','303 |','230 |','231 |')) for o in c.objects}
def anc(o):
    while o:
        yield o;o=o.parent
need=set()
for n in names:need|=set(anc(D.objects[n]))
for o in s.objects:
    if o not in need and o.type in('MESH','CURVE','CURVES','POINTCLOUD','VOLUME') and not o.hide_viewport:o.hide_viewport=True
fr=sorted(set(range(1,6673,120))|set(range(560,1081,20)));B=[];N=[];F=[]
for f in fr:
    if time.time()-T>150:print('STOPPED EARLY at',f);break
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();S=np.array(slide.matrix_world.inverted())
    for k in dg.object_instances:
        ow=k.parent.original.name if k.is_instance and k.parent else k.object.original.name
        if ow not in names or k.object.type!='MESH':continue
        M=S@np.array(k.matrix_world);b=np.array(k.object.bound_box);w=(b@M[:3,:3].T+M[:3,3])*U-O
        a,c=w.min(0),w.max(0)
        if c[0]<4300 or a[0]>6300 or c[1]<-15350 or a[1]>-13650:continue
        B.append((a,c));N.append(ow);F.append(f)
B=np.array(B);np.savez_compressed(P/'movers.npz',B=B,N=np.array(N),F=np.array(F))
print('MOVERS',len(B),'t',round(time.time()-T,1))
for n in sorted(set(N)):
    k=np.array(N)==n;print('  ',n,k.sum(),B[k,0].min(0).round(1).tolist(),B[k,1].max(0).round(1).tolist())
g=set()
for (a,c),n in zip(B,N):
    if n.startswith('173a') and a[2]<60:
        for x in range(int(a[0]//20),int(c[0]//20)+1):
            for y in range(int(a[1]//20),int(c[1]//20)+1):g.add((x,y))
print('GRID 20 m cells touched by 173a, x from 4400, y from -13900 down')
for y in range(-13900//20,-15240//20,-1):print(y*20,''.join('#' if (x,y) in g else '.' for x in range(4400//20,6240//20)))
