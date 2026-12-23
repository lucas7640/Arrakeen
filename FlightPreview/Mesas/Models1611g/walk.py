# Hayt's boots against the stone through his whole walk, and his legs against his skirt. Saves nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
import re
from mathutils.bvhtree import BVHTree
fr=D.objects['Palace landing decks | frame'];hc=D.collections['1.6.11g | Hayt'];dk=[o for o in D.collections['1.6.11g | Palace landing decks 2.0'].all_objects if o.type=='MESH']
me=[o for o in hc.all_objects if o.type=='MESH'];print('WALK parts',[(o.name,len(o.data.polygons)) for o in me][:40])
far=next(o for o in me if o.name=='1.6.11g | Hayt, distant');boots=[o for o in me if re.search('boot|shoe',o.name,re.I)] if 're' in globals() else [o for o in me if 'boot' in o.name.lower() or 'shoe' in o.name.lower()]
keep={far,*boots}
for o in s.objects:
    if o.type!='EMPTY' and o.type!='ARMATURE' and o not in keep:o.hide_viewport=True
for o in keep:o.hide_viewport=False;o.hide_render=False;o.hide_set(False)
s.frame_set(6100);iv=fr.matrix_world.inverted();V=[];F=[];k=0
for o in dk:
    if o.hide_render:continue
    a=coords(o.data);M=np.array(iv@o.matrix_world);a=a@M[:3,:3].T+M[:3,3];V+=a.tolist();F+=[tuple(v+k for v in p.vertices) for p in o.data.polygons];k+=len(a)
T=BVHTree.FromPolygons(V,F);R=[]
for f in range(6030,6673,6):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();iv=fr.matrix_world.inverted();r=[f]
    for L in ([far],boots):
        z=9
        for o in L:
            e=o.evaluated_get(dg);m=e.to_mesh();a=coords(m);M=np.array(iv@e.matrix_world);a=a@M[:3,:3].T+M[:3,3];e.to_mesh_clear();a=a[np.argsort(a[:,2])[:60]]
            for p in a[::6]:
                h=T.ray_cast(Vector(p)+Vector((0,0,.3)),Vector((0,0,-1)))
                if h[0]:z=min(z,p[2]-h[0].z)
        r.append(round(z*1000))
    R.append(r)
A=np.array(R)
for i,k in ((1,'distant'),(2,'near')):print('WALK',k,'lowest boot point above stone mm: min',A[:,i].min(),'median',np.median(A[:,i]),'max',A[:,i].max(),'worst',A[np.argsort(-abs(A[:,i]-np.median(A[:,i])))[:8]][:,[0,i]].tolist())