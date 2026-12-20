import bpy,json,hashlib
from pathlib import Path
D=bpy.data;s=bpy.context.scene
out=Path(__file__).parent/'Review'
def deps():
 assert bpy.app.version[:2]==(5,3) and s.name=='Scene' and s.unit_settings.scale_length==1
 bpy.ops.file.report_missing_files()
 lib=[str(Path(bpy.path.abspath(i.filepath)).resolve(strict=True)) for i in D.libraries]
 assert len(lib)==2 and all(Path(p).samefile(Path(bpy.app.binary_path).parent/'5.3/datafiles/assets/nodes/geometry_nodes_essentials.blend') for p in lib)
 return lib
def signature():
 names=['Camera','Flight | Airframe motion','Flight | Pilot glance','Kestrel | Camera follower','L1 | Formation','L2 | Formation']+sorted(o.name for o in s.objects if 'Hinge' in o.name)
 objects=[D.objects[n] for n in names]
 h=hashlib.sha256()
 def put(x):h.update(str(x).encode())
 put((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,s.camera.name,[(m.frame,m.name,getattr(m.camera,'name',None)) for m in s.timeline_markers]))
 for o in objects:
  put((o.name,getattr(o.parent,'name',None),[(c.type,c.target.name,c.influence) for c in o.constraints],getattr(getattr(o.animation_data,'action',None),'name',None)))
 for a in sorted(D.actions,key=lambda x:x.name):
  for curve in a.layers[0].strips[0].channelbags[0].fcurves:
   put((a.name,curve.data_path,curve.array_index,[(k.co[:],k.handle_left[:],k.handle_right[:],k.interpolation) for k in curve.keyframe_points]))
 for f in range(1,289):
  s.frame_set(f);assert s.camera==objects[2]
  for o in objects:
   put(tuple(round(a,5) for r in o.matrix_world for a in r))
   if o.type=='CAMERA':put((o.data.lens,o.data.clip_start,o.data.clip_end))
 s.frame_set(1)
 return [deps(),h.hexdigest()]
def check():
 assert signature()==json.loads((out/'baseline.json').read_text()),'shot changed'
if __name__=='__main__':
 with (out/'baseline.json').open('x') as f:json.dump(signature(),f)
