import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene;C=D.collections['Hayt | new uniform'].objects;rig=D.objects['Hayt 1.6.2 rig'];T=[o for o in C if 'Side tail' in o.name];H=next(o for o in rig.children if o.name.startswith('Hayt | hands'))
def ev(o,dg,iv):
    e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);M=iv@np.array(e.matrix_world);v=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*1.5;F=[tuple(q.vertices) for q in m.polygons];e.to_mesh_clear();return v,F
def run(tag):
    for f in(6384,6390,6396,6468,6522):
        s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();iv=np.linalg.inv(np.array(rig.matrix_world));h,_=ev(H,dg,iv);out=[]
        for o in T:
            v,F=ev(o,dg,iv);B=BVHTree.FromPolygons(v.tolist(),F);r=[(B.find_nearest(p.tolist())[3]*1000,p) for p in h[::12]];m=min(r,key=lambda a:a[0]);out.append((o.name[-2:],len(v),round(m[0],1),(m[1]*1000).round().tolist()))
        print('GAP',tag,f,out,flush=True)
run('as is')
for o in T:
    for m in o.modifiers:
        if m.type in('SUBSURF','SHRINKWRAP'):m.show_viewport=m.show_render=False
run('plain')
