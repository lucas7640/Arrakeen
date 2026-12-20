from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
print(s.unit_settings.system,s.unit_settings.scale_length,s.camera.name,s.frame_start,s.frame_end,s.render.fps)
print([(a.name,a.frame) for a in s.timeline_markers])
for c in sorted(D.collections,key=lambda x:x.name):
 if not c.name[:2].isdigit() or len(c.objects)==0:continue
 print(c.name,len(c.objects),','.join(o.name for o in list(c.objects)[:2]))
 if c.name[0] in '3859' or c.name[:2] in ['10','61','62']:
  for o in list(c.objects)[:55]:
   if o.type!='MESH':continue
   v=np.array([unit(o.matrix_world@Vector(u)) for u in o.bound_box])
   print('  ',o.name,len(o.data.vertices),np.round(v.min(0),1),np.round(v.max(0),1),o.hide_render)
for f in (3940,4050,4150,4250,4400,5000,5500,5800,6028,6300,6500,6792):
 s.frame_set(f);print(f, np.round(unit(s.camera.matrix_world.translation),1), np.round(s.camera.matrix_world.to_quaternion()@Vector((0,0,-1)),2))

