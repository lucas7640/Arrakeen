from pathlib import Path
import bpy,json,numpy as np, sys
P=Path(__file__).parent;C=P/'PreviewCache';D=bpy.data;s=bpy.context.scene
dest=P/'Arrakis_1_6_6b_Triangle.blend'
assert bpy.app.background and 'build' in sys.argv
if 'build' in sys.argv:
 assert not dest.exists() and Path(D.filepath).name=='Arrakis_1_6_6_Triangle.blend'
 o=D.objects['Return | Duncan']
 ad=o.animation_data
 fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves.find('rotation_euler',index=1)
 for kp in fc.keyframe_points:
  t=(kp.co.x-1)/24
  if t>=229.4 and t<237.9:
   u=min(1.,(t-229.4)/2.35)
   kp.co.y*=1-u*u*(3-2*u)
 fc.update()
 s.frame_set(1)
 bpy.context.preferences.filepaths.file_preview_type='NONE';bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True,relative_remap=True)
