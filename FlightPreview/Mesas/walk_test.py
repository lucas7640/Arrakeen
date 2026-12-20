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
for label,x,y in [('Front',1300,-5645),('Rear',1300,-6450),('East',1870,-6030),('West',730,-6030)]:
 assert ray((x,y,2.05),(1300,-5382.5,34.05)) is None
print('Main four lines pass')

