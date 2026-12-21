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

from mathutils import Matrix
import json
def digest():
 s=bpy.context.scene
 old={}
 for o in s.objects:
  if o.type!='MESH' or any(c.name.split(' |')[0] in {'111','112'} or c.name.startswith('37') and len(c.name.split(' |')[0])==3 for c in o.users_collection):continue
  values=np.empty(3*len(o.data.vertices),np.float32)
  o.data.vertices.foreach_get('co',values)
  old[o.name]=[hashlib.sha256(values.tobytes()).hexdigest(),np.array(o.matrix_world).round(5).tolist(),o.hide_render]
 return old
def count(i):
 return sum(len(o.data.vertices) for c in bpy.data.collections if c.name.startswith(str(i)+' |') for o in c.objects if o.type=='MESH')
ref=snapshot();original=digest()
previous=count(111)+count(112)
rev=Path(__file__).with_name('Arrakis_1_22_1_East_Quarter.blend')
bpy.ops.wm.open_mainfile(filepath=str(rev),use_scripts=False)
stats=json.loads(bpy.context.scene['East quarter • layout'])
assert ref==snapshot()
reloaded=digest()
changes=[k for k,v in original.items() if reloaded.get(k)!=v]
print('Existing meshes outside residential placement layers',len(original),'changed',len(changes),changes[:8])
assert not changes
assert previous-count(111)-count(112)==stats['removed_points']
assert count(372)==stats['houses'] and count(373)==stats['terraces']+stats['great_courts']
assert count(374)>0 and count(375)>0 and count(376)>0 and count(377)>0 and count(378)>0
assert not any(o.name=='Plate camera' for o in bpy.data.objects)
for c in bpy.data.collections:
 if c.name.startswith(('372 |','373 |')):
  for o in c.objects:
   target=next(n for n in o.modifiers[0].node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value
   assert target is not None and len(target.data.vertices)>0
print('MATCH camera',ref[:3],len(ref[3]),'markers and',len(bpy.data.actions),'action keyframe sets')
print('CHECKED',rev.name,rev.stat().st_size,stats)
