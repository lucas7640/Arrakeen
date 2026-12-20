from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
def trace():
 actions={}
 for a in D.actions:
  values=[]
  for l in a.layers:
   for sp in l.strips:
    for b in sp.channelbags:
     for fc in b.fcurves:values.append((fc.data_path,fc.array_index,[(k.co[:],k.interpolation) for k in fc.keyframe_points]))
  actions[a.name]=hashlib.sha256(str(values).encode()).hexdigest()
 return actions
def current():
 sc=bpy.context.scene
 return (sc.camera.name,sc.camera.data.name,sc.camera.parent.name,sc.frame_end,sc.render.fps,sc.unit_settings.scale_length)
def court():
 return {o.name:(len(o.data.vertices),len(o.data.polygons)) for o in bpy.data.collections['45 | Pilgrim court and Great Square'].objects}
def meshcheck():
 bpy.context.scene.frame_set(1)
 result={}
 for col in bpy.data.collections:
  if not col.name.startswith(('81 |','86 |','95 |','Flight | Kestrel','92 |','93 |')):continue
  h=hashlib.sha256()
  for o in sorted(col.all_objects,key=lambda o:o.name):
   if o.type!='MESH':continue
   h.update(str((o.name,[tuple(v) for v in o.matrix_world],[x.name if x else None for x in o.data.materials])).encode())
   for items,field,n,kind in [(o.data.vertices,'co',3,np.float32),(o.data.loops,'vertex_index',1,np.int32),(o.data.polygons,'material_index',1,np.int32)]:
    buf=np.empty(len(items)*n,kind);items.foreach_get(field,buf);h.update(buf.tobytes())
  result[col.name]=h.hexdigest()[:20]
 print(result)
 return result
a=trace();b=current();m=meshcheck()
bpy.ops.wm.open_mainfile(filepath=str(out/'Arrakis_Pilgrim_Court.blend'),use_scripts=False)
prev=trace()
print('Changed', [n for n in prev if a.get(n)!=prev[n]])
print('Added',set(a)-set(prev))
assert all(a.get(n)==prev[n] for n in prev)
assert b==current() and m==meshcheck()
print('PASS',len(prev),b,m)


