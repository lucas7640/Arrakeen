# gold cuff buttons: do they touch Paul in the clasp, or the skirt, belt and sheath in the walk?
import bpy,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent));import walk_apply;walk_apply.apply()
D=bpy.data;s=bpy.context.scene;C=[o for o in D.collections['Hayt | new uniform'].objects if o.type=='MESH']
def ev(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);M=np.array(e.matrix_world);v=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*1.5;F=[tuple(q.vertices) for q in m.polygons];e.to_mesh_clear();return v,F
paul=[o for o in D.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Paul | hands','Paul | coat','Paul | sleeve','Paul | forearm'))];low=[o for o in C if 'Side tail' in o.name or o.name.startswith(('09g','Hayt | sash','Hayt | trousers','Hayt | folded front'))]
B={sg:next(o for o in C if o.name.startswith('Hayt | cuff buttons %d'%sg)) for sg in(1,-1)}
for f,L,w in [(f,paul,'Paul') for f in(6588,6592,6604,6620)]+[(f,low,'own clothes') for f in(6378,6390,6420,6456,6480,6522,6598)]:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();b={sg:ev(o,dg)[0] for sg,o in B.items()};r={1:(9e9,''),-1:(9e9,'')}
    for o in L:
        v,F=ev(o,dg)
        for sg in(1,-1):
            if np.linalg.norm(v-b[sg].mean(0),axis=1).min()>.12:continue
            T=BVHTree.FromPolygons(v.tolist(),F)
            for p in b[sg][::20].tolist():
                h=T.find_nearest(p)
                if h[0] is not None and h[3]*1000<r[sg][0]:r[sg]=(round(h[3]*1000,1),o.name)
    print('BTN',f,w,'left cuff',r[1] if r[1][1] else 'over 120 mm away','right cuff',r[-1] if r[-1][1] else 'over 120 mm away',flush=True)
