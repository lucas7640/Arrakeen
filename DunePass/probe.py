import bpy
for lib in bpy.data.libraries:print(lib.filepath)
for key in ['Near Desert','Far Desert']:
 o=bpy.data.objects[key].evaluated_get(bpy.context.evaluated_depsgraph_get())
 print(o.modifiers[0].texture,o.modifiers[0].strength,o.modifiers[0].show_render)
 for y in range(45,-50,-5):
  print(y+o.location.y,' '.join('%4.1f'%o.ray_cast((x,y,25),(0,0,-1))[1].z for x in range(-45,50,5)))
