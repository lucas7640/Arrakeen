from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
def vertices(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 return (a.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+o.matrix_world.translation[:]-np.array(pos(0,0,0)))*U
v0=[]
for c in D.collections:
 if c.name.startswith(('81 ','82 ','83 ','84 ','85 ','86 ')):
  for o in c.objects:
   if o.name.endswith((' | Umber',' | Kiln plaster')):
    k=int(c.name[:2])
    v=vertices(o).reshape(-1,8,3)
    v=v[v[:,:,2].min(axis=1)<0]
    for box in v:
     x,y,z=box.mean(0);r=max(np.linalg.norm(box[:,:2]-[x,y],axis=1))
     v0.append([k,x,y,r])
     if y<-6930 and -740<x<1510:print('South',k,round(x),round(y),round(r))
 if c.name.startswith(('0','Gate','Southern')) and 'Hero' not in c.name:
  for o in list(c.objects)[:2]:
   if o.type=='MESH' and not o.hide_render:
    v=vertices(o);print(o.name,v.min(0).round(),v.max(0).round(),c.hide_render)
from collections import Counter
print(Counter(a[0] for a in v0))
(out/'Sunward/existing.json').write_text(json.dumps(v0))
print([(o.name,o.hide_render) for o in D.collections['Southern arrival district | preserved pilot set'].all_objects][:4])
