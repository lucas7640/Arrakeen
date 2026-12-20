from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
o=D.objects['Shield Wall | terraced rim']
print(len(o.data.vertices),len(o.data.polygons),o.hide_render)
for j in (826,1120,1390,1493):
 print(j,[tuple(round(x,1) for x in unit(o.data.vertices[j*15+k].co)) for k in (0,7,14)])
for o in s.objects:
 if any(t in o.name for t in ['Barchan','Concourse | Slate']):print(o.name,unit(o.matrix_world@sum([Vector(p) for p in o.bound_box],Vector())/8),o.hide_render)

