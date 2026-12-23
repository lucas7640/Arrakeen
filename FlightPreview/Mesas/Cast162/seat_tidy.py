# Seated Paul, last cloth fixes on the finished figure: no torn robe strips beside the thighs, shin wraps closed around the bent leg. Metres from the pilot's eye. Never saves over the input.
# blender -b --factory-startup SEATED.blend --python seat_tidy.py -- OUT.blend
import bpy, sys, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT=sys.argv[sys.argv.index("--")+1]; U=1.5; ob=lambda n:next(o for o in bpy.data.objects if o.name.endswith("| "+n) and "HAIR_OLD" not in o.name); low=ob("robe skirt").parent.get("low",0.); off=np.array((0,0,1.11-low))
def get(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)*U-off
def put(o,q): o.data.vertices.foreach_set("co",((q+off)/U).astype("f").ravel()); o.data.update()
s=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smooth(o,q,w,n):
    e=np.empty(len(o.data.edges)*2,"i"); o.data.edges.foreach_get("vertices",e); e=e.reshape(-1,2); c=np.maximum(np.bincount(e.ravel(),minlength=len(q)),1)[:,None]
    for k in range(n): a=np.zeros_like(q); np.add.at(a,e[:,0],q[e[:,1]]); np.add.at(a,e[:,1],q[e[:,0]]); q=q+(a/c-q)*w[:,None]
    return q
o=ob("robe skirt"); p=get(o); cut=(p[:,2]<-.578)&(np.abs(p[:,0])>.17)          # what hangs below the armrest pad beside the thigh
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(cut)[0]],context="VERTS"); seen=set(); isl=[]
for v in bm.verts:
    if v in seen: continue
    st=[v]; seen.add(v); g=[]
    while st:
        a=st.pop(); g.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    isl.append(g)
big=max(len(g) for g in isl); bmesh.ops.delete(bm,geom=[v for g in isl if len(g)<big*.2 for v in g],context="VERTS"); bm.to_mesh(o.data); bm.free(); o.data.update(); q=get(o); q=smooth(o,q,.7*s(-q[:,2],.540,.572)*s(np.abs(q[:,0]),.15,.19),40); put(o,q); print("TIDY robe cut",int(cut.sum()),"kept",len(q),"islands",len(isl),"z",q[:,2].min().round(3),q[:,2].max().round(3))
leg=[ob("trousers"),ob("boot -1"),ob("boot 1")]; trees=[BVHTree.FromPolygons(get(l).tolist(),[tuple(f.vertices) for f in l.data.polygons]) for l in leg]
for side in("-1","1"):
    o=ob("shin wrapping "+side); q=get(o); near=[min((t.find_nearest(Vector(x.tolist())) for t in trees),key=lambda h:h[3] if h[3] is not None else 9.) for x in q]; d=np.array([h[3] for h in near]); c=np.array([h[0] for h in near]); far=d>.011; t=np.where(far,(.011+.25*(np.minimum(d,.03)-.011))/np.maximum(d,1e-6),1.); r=c+(q-c)*t[:,None]; r=smooth(o,r,.5*s(d,.008,.014),6); put(o,r); print("TIDY shin",side,"loose points",int(far.sum()),"of",len(q),"largest gap mm",round(d.max()*1000,1),"moved mm",round(np.linalg.norm(r-q,axis=1).max()*1000,1))
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("TIDY saved",flush=True)
