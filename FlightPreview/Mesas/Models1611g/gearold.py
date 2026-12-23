# How the film's old legs move, on every ship that has them, and when each is seen. Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
for o in D.objects:
    if 'Landing gear' in o.name or 'gear' in o.name.lower() and o.type=='EMPTY':
        dr=o.animation_data.drivers if o.animation_data else [];print('OLDGEAR',o.name,o.type,'par',o.parent and o.parent.name,[(d.data_path,d.array_index,d.driver.expression,[(v.name,[(t.id and t.id.name,t.data_path) for t in v.targets]) for v in d.driver.variables]) for d in dr])
g=[o for o in D.objects if o.name.endswith(('Landing blade port','Gear well port')) ];print('BLADES',[(o.name,o.parent and o.parent.name,o.hide_render,o.users_collection[0].name) for o in g])
h=D.objects['Ornithopter 2.3 | Landing gear port hinge'];a=None;last=None
for o in s.objects:
    if o.type!='EMPTY' and o is not h:o.hide_viewport=True
for f in range(5200,6673,6):
    s.frame_set(f);r=tuple(round(math.degrees(v),1) for v in h.matrix_local.to_euler())
    if r!=last:print('BLADE',f,r) if last is None or abs(r[0]-last[0])+abs(r[1]-last[1])+abs(r[2]-last[2])>6 else None;last=r
for c in D.collections:
    if '2.3' in c.name and c.all_objects:print('COLL',c.name,len(c.all_objects),c.hide_render)