import bpy
from mathutils import Vector
D=bpy.data;s=bpy.context.scene
print(s.unit_settings.system,s.unit_settings.scale_length,s.camera.data.clip_end)
for c in D.collections:
 os=[o for o in c.objects if not o.hide_render and o.type=='MESH']
 if os:
  vs=[o.matrix_world@Vector(v) for o in os for v in o.bound_box];print(c.name,len(os),[(round(min(q),2),round(max(q),2)) for q in zip(*vs)])
for o in s.objects:
 if o.type=='LIGHT':print(o.name,o.data.type,o.data.energy)
print([(m.name,[a.type for a in m.node_tree.nodes]) for m in D.materials if m.name.startswith(('ARRAKIS','Erg','City | Gold'))])

