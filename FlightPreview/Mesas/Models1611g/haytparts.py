import bpy,numpy as np
from mathutils import Vector
s=bpy.context.scene;print('PART file frame',s.frame_current)
for o in s.objects:
    if o.type=='EMPTY':continue
    b=np.array([list(o.matrix_world@Vector(c)) for c in o.bound_box]);n=len(o.data.vertices) if o.type=='MESH' else len(o.data.points)
    print('PART',o.name,o.type,n,'hid',o.hide_render,'lo',np.round(b.min(0),3).tolist(),'hi',np.round(b.max(0),3).tolist(),[m.type for m in o.modifiers],[g.name for g in o.vertex_groups][:6])