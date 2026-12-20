from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 v=np.array([unit(o.matrix_world@Vector(p)) for p in o.bound_box])
 if v[:,1].min()<-7990 and v[:,1].max()>-8160 and v[:,0].min()<80 and v[:,0].max()>-80 and np.ptp(v[:,0])<18000:print(o.name,v.min(0).round(2),v.max(0).round(2))
for o in D.objects:
 if o.name in ['Arrival | processional way','Waymarkers','Piedmont | eroded fan']:
  print(o.name,o.users_collection[0].name,o.matrix_world)

