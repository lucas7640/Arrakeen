import bpy
from pathlib import Path
out=Path('Hayt_uniform_sharp_v16.blend').resolve();assert not out.exists(),'never overwrite'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,copy=True);print('SAVED',out.stat().st_size>>20,'MB')



