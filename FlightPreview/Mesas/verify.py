from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
D=bpy.data;dg=bpy.context.evaluated_depsgraph_get()
assert s.camera.name=='Passage | Pilot' and s.frame_end==7200 and s.render.fps==24 and s.unit_settings.scale_length==1.5
assert dunehash()==json.loads((out/'six.json').read_text())
bpy.ops.file.report_missing_files()
def signature():
 h=hashlib.sha256()
 for a in sorted(D.actions,key=lambda x:x.name):
  for layer in a.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      h.update(str((a.name,fc.data_path,fc.array_index,[(p.co[:],p.interpolation) for p in fc.keyframe_points])).encode())
 return h.hexdigest()
print('Motion',signature())
print('Fane bounds',[(o.name,tuple(round(x*U,2) for x in o.dimensions)) for o in D.collections['43 | Fane of the Oracle'].objects if o.name.endswith('sand')])
for o in D.collections['42 | Grand Reception Hall mechanisms'].objects:
 if 'Cedar' in o.name:print(o.name,tuple(round(x*U,2) for x in o.dimensions))
for o in D.collections['60 | Integration anchors'].objects:print(o.name,tuple(round(x,5) for x in o.location),tuple(o['usable metres']))
for f in [1,4220,4450,5780]:
 s.frame_set(f)
 print('leaf offsets m',f,[round(o.location.x*U,3) for o in D.collections['42 | Grand Reception Hall mechanisms'].objects if o.type=='EMPTY'])
for y in range(-4770,-5371,-2):
 for x in [1297,1300,1303]:
  hit,p,n,idx,o,m=s.ray_cast(dg,Vector(pos(x,y,35)),Vector((0,0,-1)),distance=3/U)
  assert hit and abs(p.z*U-32.4)<.006,(x,y,p,o)
print('Tower passage walkable deck contact passed 903 rays')
for j in (1,2):
 for f in [2054,2045,2060,2051,2058,5000]:
  s.frame_set(f);cam=s.camera;P=np.array(cam.calc_matrix_camera(dg,x=1152,y=648)@cam.matrix_world.inverted())
  if cam.rotation_euler.y<1:continue
  margins=[]
  for o in D.collections['Flight | Kestrel'].all_objects:
   if o.type!='MESH' or o.hide_render or o not in D.objects[f'L{j} | Formation'].children_recursive:continue
   ev=o.evaluated_get(dg)
   a=np.array([(*p.co,1) for p in ev.data.vertices])@(P@np.array(ev.matrix_world)).T
   margins.append((1-np.max(abs(a[:,:2]/a[:,3:4])))/2)
  print('Glance',j,f,min(margins))
  assert min(margins)>0
print('VERIFIED')
