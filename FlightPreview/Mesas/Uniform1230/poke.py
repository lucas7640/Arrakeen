# does the trouser cloth come through the green skirt? poke.py -- frame frame ...
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene;C=D.collections['Hayt | new uniform'].objects;f_=lambda n:next(o for o in C if o.name.startswith(n));rig=D.objects['Hayt 1.6.2 rig'];tr=f_('Hayt | trousers');T=[o for o in C if 'Side tail' in o.name];belt=f_('Hayt | sash')
def ev(o,dg,iv):
    e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);M=iv@np.array(e.matrix_world);v=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*1.5;F=[tuple(q.vertices) for q in m.polygons];e.to_mesh_clear();return v,F
for f in [int(x) for x in sys.argv[sys.argv.index('--')+1:]]:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();iv=np.linalg.inv(np.array(rig.matrix_world));b,_=ev(belt,dg,iv);v,_=ev(tr,dg,iv);v=v[(v[:,2]<b[:,2].min()+.004)&(v[:,2]>.70)][::9];V=[];F=[];n=0
    for o in T:
        a,q=ev(o,dg,iv);V.append(a);F+=[tuple(i+n for i in x) for x in q];n+=len(a)
    B=BVHTree.FromPolygons(np.concatenate(V).tolist(),F);J={q:[np.array(rig.pose.bones[x+q].head)*1.5 for x in('thigh','calf')] for q in('_l','_r')};bad=[]
    for p in v:
        a,c=J['_l' if p[0]>0 else '_r'];u=c-a;t=np.clip((p-a)@u/(u@u),0,1);r=p-a-u*t;l=np.linalg.norm(r);r/=l;h=B.ray_cast(p.tolist(),(-r).tolist(),.025)
        if h[0] and not B.ray_cast((p+r*1e-4).tolist(),r.tolist(),.3)[0]:bad.append(h[3]*1000)
    print('POKE',f,'points',len(v),'through',len(bad),'deepest mm',round(max(bad),1) if bad else 0,flush=True)
