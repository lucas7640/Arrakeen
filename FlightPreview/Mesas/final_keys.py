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
a=trace();b=current();c=court()
bpy.ops.wm.open_mainfile(filepath=str(out/'Arrakis_Basic_Atreides.blend'),use_scripts=False)
prev=trace()
print('Changed', [n for n in prev if a.get(n)!=prev[n]])
print('Added',set(a)-set(prev))
assert all(a.get(n)==prev[n] for n in prev)
assert b==current() and c==court()
print('PASS',len(prev),b,c)
