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
  if o.type!='MESH' or any(c.name.split(' |')[0] in skip for c in o.users_collection):continue
  values=np.empty(3*len(o.data.vertices),np.float32)
  o.data.vertices.foreach_get('co',values)
  old[o.name]=[hashlib.sha256(values.tobytes()).hexdigest(),np.array(o.matrix_world).round(5).tolist(),o.hide_render]
 return old
def count(i):
 return sum(len(o.data.vertices) for c in bpy.data.collections if c.name.startswith(str(i)+' |') for o in c.objects if o.type=='MESH')

CLEAR=(54,81,82,83,84,85,111,112,115,117,120,121,133,141,142,143,144,145,146,147,148,149,154,162,240,241,333,371,372,373,374,375,376,377,378)
skip={str(i) for i in CLEAR}
ref=snapshot();original=digest()
base=Path(__file__).parent
dst=base/'Arrakis_1_23_2_Five_Districts.blend'
backup=(base/'Wards123/backup.sha256').read_text(encoding='utf-8-sig').strip().lower()
assert backup==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==hashlib.sha256((base/'Wards123/Backup_1_22_1_East_Quarter.blend').read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(dst),use_scripts=False)
s=bpy.context.scene
print('Reopened',s.camera.name,'markers',len(s.timeline_markers),'actions',len(bpy.data.actions),'identical',ref==snapshot(),flush=True)
assert ref==snapshot()
reloaded=digest()
changes=[k for k,v in original.items() if reloaded.get(k)!=v]
print('Protected meshes',len(original),'changed',len(changes),changes[:8],flush=True)
assert not changes
assert not any(count(i) for i in CLEAR)
stats=json.loads(s['Five districts • distribution'])
plan=json.loads((base/'Wards123/plan.json').read_text())
from collections import defaultdict
plots=defaultdict(list)
for z,n,x,y,a,sx,sy,sz in plan['plots']:
 plots[z,n].append([x,y,a,sx,sy,sz])
def fetch(d,key):
 a=np.empty(len(d.vertices)*3,np.float32)
 if key=='co':d.vertices.foreach_get(key,a)
 else:d.attributes[key].data.foreach_get('vector',a)
 return a.reshape(-1,3)
cnt=0
for o in s.objects:
 if 'settlement module' not in o:continue
 z=int(o.users_collection[0].name[:3])-383;n=o['settlement module']
 master=next(a for a in o.modifiers[0].node_group.nodes if a.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value
 assert master.name=='Module • '+n
 a=np.array(plots.pop((z,n)))
 assert np.max(abs((fetch(o.data,'co')[:,:2]-[5.,52.+1609.344*5/1.5])*1.5-a[:,:2]))<.002
 assert np.max(abs(fetch(o.data,'Rotation')[:,2]-a[:,2]))<1.e-5
 assert np.max(abs(fetch(o.data,'Scale')-a[:,3:]))<1.e-5
 bottom=fetch(master.data,'co')[:,2].min()*1.5
 assert (bottom*a[:,5]<-.06).all(),n
 assert np.isclose(bottom,-.24),n
 cnt+=len(a)
assert not plots and cnt==stats['plots']
print('Verified plots',cnt,'retired layers empty, original and backup SHA match',flush=True)
audit=dict(verified_plots=cnt,protected_meshes=len(original),markers=len(ref[3]),actions=len(bpy.data.actions),animation_sha256=ref[-1],camera=ref[0],frames=ref[1:3],sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),backup_sha256=backup,checkpoint_bytes=dst.stat().st_size,**stats)
(base/'Wards123/verification.json').write_text(json.dumps(audit,indent=2))
