# Seated Paul: the robe skirt is tucked in beside his thighs, it no longer hangs over the armrests of the pilot seat. Metres from the pilot's eye. Never saves over the input.
# blender -b --factory-startup SEATED.blend --python tuck.py -- OUT.blend
import bpy, sys, bmesh, numpy as np
OUT=sys.argv[sys.argv.index("--")+1]; U=1.5; SIDE,BACK,TOP=.2625,.212,-.547          # inner side of the armrests, front of the backrest, top of the armrests
o=next(o for o in bpy.data.objects if o.name.endswith("| robe skirt")); low=o.parent.get("low",0.); off=np.array((0,0,1.11-low)); me=o.data
get=lambda: (lambda a:(me.vertices.foreach_get("co",a),a.reshape(-1,3).astype(float)*U-off)[1])(np.empty(len(me.vertices)*3,"f"))
p=get(); cut=(np.abs(p[:,0])>SIDE)|(p[:,1]>BACK); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(cut)[0]],context="VERTS"); isl=[]; seen=set()
for v in bm.verts:          # loose scraps go too
    if v in seen: continue
    st=[v]; seen.add(v); g=[]
    while st:
        a=st.pop(); g.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    isl.append(g)
big=max(len(g) for g in isl); bmesh.ops.delete(bm,geom=[v for g in isl if len(g)<big*.2 for v in g],context="VERTS"); bm.to_mesh(me); bm.free(); me.update(); p=get(); q=p.copy()
e=np.empty(len(me.edges)*2,"i"); me.edges.foreach_get("vertices",e); e=e.reshape(-1,2); cnt=np.maximum(np.bincount(e.ravel(),minlength=len(p)),1)[:,None]; s=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); w=np.maximum(s(np.abs(p[:,0]),.195,.235),s(p[:,1],.13,.18))
for k in range(40): ac=np.zeros_like(q); np.add.at(ac,e[:,0],q[e[:,1]]); np.add.at(ac,e[:,1],q[e[:,0]]); q=q+(ac/cnt-q)*(w*.7)[:,None]
q[:,2]-=np.maximum(q[:,2]-(TOP-.030),0)*s(np.abs(q[:,0]),.205,.255)          # the edge sinks between thigh and armrest
me.vertices.foreach_set("co",((q+off)/U).astype("f").ravel()); me.update(); print("TUCK cut",int(cut.sum()),"kept",len(q),"islands",len(isl),"range",q.min(0).round(3),q.max(0).round(3)); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("TUCK saved",flush=True)
