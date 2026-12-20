import bpy
from mathutils import Vector
s=bpy.context.scene
print(s.frame_start,s.frame_end,s.frame_current,s.camera,s.render.engine,s.unit_settings.scale_length)
for o in s.objects:
 print(o.name,o.type,tuple(o.location),tuple(o.scale),tuple(o.rotation_euler),o.parent,o.animation_data,list(o.constraints),o.hide_render,o.hide_get())
 if o.type=='MESH':
  print(len(o.data.vertices),list(o.modifiers),list(o.data.materials),[tuple(round(a,2) for a in o.matrix_world@Vector(o.bound_box[i])) for i in (0,6)])
print(list(bpy.data.actions),list(bpy.data.images),list(bpy.data.libraries))
for m in bpy.data.materials:
 print(m.name,tuple(m.diffuse_color),[n.name for n in m.node_tree.nodes] if m.node_tree else None)
for f in range(s.frame_start,s.frame_end+1,max(1,(s.frame_end-s.frame_start)//10)):
 s.frame_set(f);c=s.camera;print(f,tuple(round(x,2) for x in c.matrix_world.translation),tuple(round(x,2) for x in c.matrix_world.to_quaternion()@Vector((0,0,-1))),c.data.lens,c.data.clip_end)
