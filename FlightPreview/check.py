import bpy
s=bpy.context.scene
print(s.render.fps,s.render.filepath,s.world.node_tree.nodes.keys(),bpy.app.build_options)
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices();print([(d.type,d.name) for d in p.devices])
print(s.render.ffmpeg.format,s.render.image_settings.file_format,hasattr(s.render,'media_type'))
print([o.name for o in s.objects if 'Hinge' in o.name])
print([i.filepath for i in bpy.data.libraries])
