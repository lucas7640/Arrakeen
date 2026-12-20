import bpy
from pathlib import Path
s=bpy.context.scene
s.render.resolution_percentage=33
s.render.filepath=str(Path(__file__).parent/'SavedLighting.png')
s.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
