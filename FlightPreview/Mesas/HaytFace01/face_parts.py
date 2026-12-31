# The approved new head with its hair grown once at full strand count, as plain pieces for the film (face_apply.py reads them).
# blender -b --factory-startup Hayt_face2_v03.blend --python-exit-code 1 --python face_parts.py -- PARTS.blend      (the figure itself is only read)
import bpy, sys, os, numpy as np
OUT=sys.argv[-1]; assert not os.path.exists(OUT),"never overwrite"
D=bpy.data; k=0
for x in D.objects["Hayt | hair"].modifiers["Groom"].node_group.nodes:                                   # all strands, not only the share shown while working
    for i in x.inputs:
        if i.name=="Viewport Amount" and not i.is_linked: print("PART amount was",i.default_value); i.default_value=1.; k+=1
assert k; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); new=[]; c=D.collections.new("NF")
for n in("head","eyes","teeth","hair","hair flyaways","hair loose locks","hair baby hairs","beard hairs","brow hairs","lash hairs"):
    o=D.objects["Hayt | "+n]; assert np.abs(np.array(o.matrix_world)-np.eye(4)).max()<1e-5,n
    d=o.evaluated_get(dg).data.copy() if n=="hair" else o.data.copy(); d.name="Hayt new face | "+n
    if n=="hair" and not any(d.materials): [d.materials.append(m) for m in o.data.materials if m]
    q=D.objects.new("NF Hayt | new face, "+n,d); c.objects.link(q); new.append(q); print("PART",n,len(d.points) if o.type=="CURVES" else len(d.vertices),[m and m.name for m in d.materials])
D.libraries.write(OUT,{c},fake_user=True,compress=False); print("SAVED",os.path.getsize(OUT)>>20,"MB")
