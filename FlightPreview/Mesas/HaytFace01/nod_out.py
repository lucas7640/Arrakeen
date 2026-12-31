# measurement only: how the head stands against the collar's bone in every 4th film frame. Saves only a list of numbers.
# blender -b --factory-startup UNIFORM.blend --python-exit-code 1 --python nod_out.py -- OUT.npz
import bpy, sys, numpy as np
D=bpy.data; sc=bpy.context.scene; rig=D.objects["Hayt 1.6.2 rig"]; P=rig.pose.bones; B=rig.data.bones
g=[v.name for v in D.objects["Hayt | original collar"].vertex_groups]; print("COLLAR BONE",g); assert len(g)==1
M=[]; F=list(range(6352,6673,4))
for f in F:
    sc.frame_set(f); h=P["head"].matrix@B["head"].matrix_local.inverted(); s=P[g[0]].matrix@B[g[0]].matrix_local.inverted(); M.append(np.array(s.inverted()@h))
np.savez(sys.argv[-1],f=F,m=M); print("NOD",len(F))
