import bpy,hashlib,numpy as np
from pathlib import Path
def snapshot():
 s=bpy.context.scene
 signature=hashlib.sha256()
 views=[(t.frame,t.name,t.camera.name if t.camera else '') for t in s.timeline_markers]
 for a in sorted(bpy.data.actions,key=lambda a:a.name):
  signature.update(a.name.encode())
  for layer in a.layers:
   for strip in layer.strips:
    for ch in strip.channelbags:
     for f in ch.fcurves:
      signature.update((f.data_path+str(f.array_index)).encode())
      v=np.empty(2*len(f.keyframe_points),np.float32)
      for key in ('co','handle_left','handle_right'):
       f.keyframe_points.foreach_get(key,v);signature.update(v.tobytes())
 return (s.camera.name,s.frame_start,s.frame_end,sorted(views),signature.hexdigest())
ref=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(Path(__file__).with_name('Arrakis_1_21_0_House_Colors.blend')),use_scripts=False)
assert snapshot()==ref
col=next(c for c in bpy.data.collections if c.name.startswith('362 |'))
assert len([o for o in col.objects if o.type=='EMPTY'])==22
assert not any(o.name.startswith('Temporary comparison') for o in bpy.data.objects)
print('22 static models; verified camera, frame range,',len(ref[3]),'markers and',len(bpy.data.actions),'action keyframe sets')
