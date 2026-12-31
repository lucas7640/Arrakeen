# Takes the new uniform (and the hands at the 55 cm shoulders) out of the uniform file as still pieces in the standing rest pose.
# blender -b --factory-startup UNIFORM.blend --python-exit-code 1 --python uniform_out.py -- PARTS.blend [frame]      (the uniform file itself is only read)
import bpy, sys, os, math, numpy as np
from mathutils import Matrix
A=sys.argv[sys.argv.index("--")+1:]; OUT=A[0]; assert not os.path.exists(OUT),"never overwrite"
D=bpy.data; sc=bpy.context.scene; rig=D.objects["Hayt 1.6.2 rig"]; fr=int(A[1]) if len(A)>1 else 6480; sc.frame_set(fr)
# how far the head is turned against the chest while he walks and shakes hands
P=rig.pose.bones; B=rig.data.bones
def turn(f):
    sc.frame_set(f); h=P["head"].matrix@B["head"].matrix_local.inverted(); s=P["spine_03"].matrix@B["spine_03"].matrix_local.inverted(); r=(s.inverted()@h).to_euler(); return [round(math.degrees(x),1) for x in r]
print("TURN head against chest (nod, tilt, turn)",{f:turn(f) for f in(6360,6420,6480,6520,6560,6580,6600,6640,6672)}); sc.frame_set(fr)
rig.data.pose_position="REST"; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); iv=rig.matrix_world.inverted(); new=[]
todo=[o for o in D.collections["Hayt | new uniform"].objects if o.type=="MESH" and not o.hide_render]+[D.objects["Hayt | hands"]]
for o in todo:
    k=o.data.shape_keys
    if k: print("KEYS",o.name,[(q.name,round(q.value,3)) for q in k.key_blocks][:6])
    odd=[(m.type,m.name) for m in o.modifiers if m.type not in("ARMATURE","SOLIDIFY")]
    if odd: print("MODS",o.name,odd)
    me=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(iv@o.matrix_world); n=D.objects.new("NU "+o.name,me); new.append(n)
    if not len(me.materials) and len(o.material_slots): [me.materials.append(s.material) for s in o.material_slots]
c=D.collections.new("NU"); [c.objects.link(o) for o in new]
v=np.concatenate([np.array([q.co[:] for q in o.data.vertices][::7]) for o in new if len(o.data.vertices)>50])*1.5; up=v[(v[:,2]>1.45)]
print("PARTS",len(new),"height",v[:,2].min().round(3),v[:,2].max().round(3),"widest above 1.45 m",round(float(np.ptp(up[:,0])),3)); D.libraries.write(OUT,{c},fake_user=True,compress=False); print("SAVED",os.path.getsize(OUT)>>20,"MB")
