from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
# Static route audit. Crowd occupancy is measured separately from actual point positions.
for o in D.collections['102 | Pilgrim gatherings'].objects:o.hide_viewport=True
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

from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
 p,q=[Vector(pos(*v)) for v in (a,b)];d=q-p
 hit,t,n,i,o,m=s.ray_cast(dg,p,d.normalized(),distance=d.length)
 return (o.name,tuple(round(v,3) for v in unit(t))) if hit else None
def audit():
 pts=np.array([unit(o.matrix_world@v.co) for o in D.collections['44 | Alia - keep and preaching loggia'].objects if o.type=='MESH' for v in o.data.vertices])
 print('top',pts[:,2].max(),'widths')
 for h in [32,116,250,400,520,625]:
  high=pts[pts[:,2]>=h]
  print(h, high[:,0].min(),high[:,0].max())
 for x in [1297,1300,1303]:
  print('route to temple',x,ray((x,-5382,34),(x,-3810,34)),'out',ray((x,-4660,34),(x,-5382,34)))
 for y in [-3805,-4590,-4730,-4780,-4782,-5100,-5235,-5382]:
  print('support',y,ray((1300,y,35),(1300,y,0)))
 for label,x,y in [('Front',1300,-5645),('Rear',1300,-6450),('East',1870,-6030),('West',730,-6030),('Outer east',1900,-5880),('Outer west',700,-5880)]:
  print(label,ray((x,y,2.05),(1300,-5382.5,34.05)))
audit()
for o in D.collections['43 | Fane of the Oracle'].objects:print(o.name,len(o.data.vertices))

for x in range(1297,1304):
 for j in range(178):
  y=-3807.3-.4*(j+.5);z=.41+31.99*(j+1)/178
  p=ray((x,y,z+2.3),(x,y,z-.08))
  assert p and abs(p[1][2]-z)<.002,(x,y,p)
 assert ray((x,-3807.3,2),(x,-3878.5,34)) is None
 for y in range(-3879,-5383,-1):
  p=ray((x,y,34.75),(x,y,32.3))
  assert p and abs(p[1][2]-(32.42 if p[0]=='Walk-out | 05 Sun gold' and 1.32<hypot(x-1300,y+5382.5)<1.52 else 32.4))<.003,(x,y,p)
 for z in [32.45,33.4,34.05,34.7]:assert ray((x,-3878.6,z),(x,-5382.5,z)) is None
print('Checked steps, deck and headroom')
print('Platform',ray((1300,-5382.5,35),(1300,-5382.5,30)))
def grid(x0,y0):
 return ray((x0,y0,2.06),(1300,-5382.5,34.05))
obs=Counter('clear' if not a else a[0] for x in range(950,1651,25) for y in range(-6510,-5550,25) if (a:=grid(x,y)) or a is None)
print('Static sightlines',obs)
# Audition original two-way test, shifted by the new gate rise.
for direction in [1,-1]:
 def hit(x,z):
  q=ray((-520+x,-5203-12*direction,z+18),(-520+x,-5203+12*direction,z+18))
  return q[0] if q else None
 for f in [4065,4190,4320,5705]:
  s.frame_set(f)
  print(f,[hit(x,44) for x in [-20.1,-19.9,-.1,.1,19.9,20.1]],flush=True)
  if f==4320:
   for x in (-19.98,-9,.1,9,19.98):
    for z in [4.01,30,62,83.98]:assert hit(x,z)==None,(x,z,hit(x,z))
    assert hit(x,84.1)
   assert hit(-20.1,50) and hit(20.1,50)
  elif f in (4065,5705):
   for x in (-19.98,-9,.1,9,19.98):
    for z in [4.01,30,62,83.98]:assert 'leaf' in hit(x,z),(x,z,hit(x,z))
s.frame_set(4320)
# Measure the procession path through the center and near each side
for x in [-528,-520,-512]:
 for j in range(3):
  for k in range(41):
   y=-5637.2+23.6*j+.4*(k+.5);z=(41*j+k+1)*22/123
   a=ray((x,y,z+2.3),(x,y,z-.1))
   assert a and abs(a[1][2]-z)<.002,(x,y,z,a)
  assert not ray((x,-5637.2+23.6*j,22*j/3+1.7),(x,-5620.8+23.6*j,22*(j+1)/3+1.7))
 for y in range(-5573,-5030):
  a=ray((x,y,24.3),(x,y,21.5))
  assert a and abs(a[1][2]-22)<.002,(x,y,a)
 assert ray((x,-5573,23.6),(x,-5030,23.6))==None
print('Castle path passed')
for n in ['41','42','43','44','101','104']:
 c=next(c for c in D.collections if c.name.startswith(n+' |'))
 mins=[];maxs=[]
 for o in c.objects:
  if o.type!='MESH':continue
  v=np.array([unit(o.matrix_world@Vector(p)) for p in o.bound_box]);mins.append(v.min(0));maxs.append(v.max(0))
 print('Bounds',n,np.min(mins,0),np.max(maxs,0))
print('DONE')

