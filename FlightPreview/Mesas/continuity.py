from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
 p,q=[Vector(pos(*v)) for v in (a,b)];d=q-p
 hit,t,n,i,o,m=s.ray_cast(dg,p,d.normalized(),distance=d.length)
 return (o.name,tuple(round(v,3) for v in unit(t))) if hit else None
from collections import Counter
strip=[];hits=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or o.name.startswith('Kit |'):continue
 ev=o.evaluated_get(dg)
 bounds=np.array([unit(ev.matrix_world@Vector(p)) for p in ev.bound_box])
 if np.any(bounds.max(0)<[1297,-5382.5,.41]) or np.any(bounds.min(0)>[1303,-3807,34.75]):continue
 v=np.empty(len(ev.data.vertices)*3,np.float32);ev.data.vertices.foreach_get('co',v)
 v=(v.reshape(-1,3)@np.array(ev.matrix_world.to_3x3()).T+np.array(ev.matrix_world.translation)-np.array(pos(0,0,0)))*U
 tri=np.empty(len(ev.data.loop_triangles)*3,np.int32);ev.data.loop_triangles.foreach_get('vertices',tri)
 t=v[tri.reshape(-1,3)];lo=t.min(1);hi=t.max(1)
 hit=(hi>=[1297,-5382.5,32.426]).all(1)&(lo<=[1303,-3878.5,34.75]).all(1)
 if np.any(hit):hits.append((o.name,np.sum(hit)))
 if o.users_collection[0].name[:2] in ['44','47']:
  for p in ev.data.polygons:
   if len(p.vertices)!=4:continue
   a=v[list(p.vertices)];l=a.min(0);h=a.max(0)
   if l[0]>1297 or h[0]<1303 or abs(l[2]-h[2])>.001 or not .5<l[2]<32.401:continue
   if len(set((round(x,3),round(y,3)) for x,y,z in a))!=4 or np.max(np.minimum(abs(a-l),abs(a-h)))>.001:continue
   if h[1]<-5383 or l[1]>-3807:continue
   if p.normal.z>.9:strip.append((h[1],l[1],h[2],o.name))
print('Overhead intersections',hits);assert not hits
end=-3807.3;z=.41;count=0
for a,b,h,n in sorted(strip,reverse=True):
 if b>=end or h<z-.001:continue
 assert a>=end-.002,(end,a,n)
 assert -.001<h-z<.181,(z,h,n)
 z=h;end=b;count+=1
 if count>176:print(a,b,h,n)
print('Continuous deck to',end,'using',count,'top faces');assert end<=-5382.5

