# do legs come through the green tails? Every point of trousers near the tails: does the tail cloth lie between it and the leg's own middle. Runs on work/light.blend with WEAR=new. -- first last step
import bpy,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import walk_apply;walk_apply.apply();import wardrobe
D=bpy.data;s=bpy.context.scene;a=[int(x) for x in sys.argv[sys.argv.index('--')+1:]];C=D.collections[wardrobe.NEW].objects;rig=D.objects['Hayt 1.6.2 rig'];tr=next(o for o in C if 'trousers' in o.name);T=[o for o in C if 'Side tail' in o.name];B0={b.name:np.array(b.matrix_local) for b in rig.data.bones};worst=(0,0)
def ev(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);M=np.linalg.inv(np.array(rig.matrix_world))@np.array(o.matrix_world);e.to_mesh_clear();return (v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*1.5,t.reshape(-1,3)
for f in range(a[0],a[1]+1,a[2]):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();v,_=ev(tr,dg);v=v[::9];J={k:np.array(rig.pose.bones[k].matrix.translation)*1.5 for k in('thigh_l','calf_l','thigh_r','calf_r','pelvis')};V=[];F=[];n=0
    for o in T:p,t=ev(o,dg);V.append(p);F.append(t+n);n+=len(p)
    bv=BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist());k=0;dm=0;where=None
    for q in v[(v[:,2]>.68)&(v[:,2]<1.10)]:
        S=[(J['thigh_l'],J['calf_l']),(J['thigh_r'],J['calf_r'])];b=min(((np.linalg.norm(q-(c:=u+np.clip((q-u)@(w-u)/((w-u)@(w-u)),0,1)*(w-u))),c) for u,w in S),key=lambda x:x[0]);d=(q-b[1])/max(b[0],1e-9);h=bv.ray_cast(b[1].tolist(),d.tolist(),b[0]-.0012)
        if h[0] is not None:
            e=(b[0]-h[3])*1000;k+=1
            if e>dm:dm=e;where=q.round(3).tolist()
    if k:print('LT',f,'points through',k,'deepest mm',round(float(dm),1),where,flush=True)
    if dm>worst[0]:worst=(round(float(dm),1),f)
print('LT worst mm, frame',worst)
