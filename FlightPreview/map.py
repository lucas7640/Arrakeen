import bpy
from pathlib import Path
D=bpy.data;s=bpy.context.scene
print(bpy.app.version,s.name,s.unit_settings.scale_length,s.camera.name)
print([(c.name,len(c.objects)) for c in D.collections])
print([(l.filepath,l.is_missing) for l in D.libraries]);bpy.ops.file.report_missing_files()
print([(o.name,o.location[:],o.scale[:]) for o in s.objects if o.type=='CAMERA' or 'Formation' in o.name or 'Airframe' in o.name])
print(len(D.objects['Shield Wall | volcanic buttresses'].data.vertices))
for a in D.actions:
 if 'Airframe' in a.name:
  for c in a.layers[0].strips[0].channelbags[0].fcurves:
   k=c.keyframe_points;print(c.data_path,k[0].interpolation,len(k),max(abs(p.handle_right.y-p.co.y) for p in k))
