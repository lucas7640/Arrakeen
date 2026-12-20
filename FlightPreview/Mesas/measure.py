from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
for k in [41,42,103,114,115,51,52,53,118,153]:
 for o in layer(k).objects:
  if o.type!='MESH' or o.hide_render:continue
  v=np.array([unit(o.matrix_world@Vector(p)) for p in o.bound_box]);print(k,o.name,len(o.data.vertices),np.round(v.min(0),1),np.round(v.max(0),1))
for o in s.objects:
 if o.name.startswith('Sand plain'):print(o.name,o.data.materials[0].name)

