
# Motor pool block with two opposing ranks of real open garages and a through aisle.
b=Kit(pool,'East • parade ground',1660,7785,0)
b.slab(ash,0,0,-.25,862,496,.59,28)
b.slab(iron,0,0,.34,825,98,.035,12)
b.box(ash,-464,-191,-.065,173,46,.32)
b.box(ash,-408,-82,-.06,40,261,.39)
b.box(ash,-354,-236,-.061,486,48,.36)
b.box(ash,-579,-257,-.037,120,32,.33)
for q in [-1,1]:
 b.box(ochre,0,q*42,.382,782,.61,.051)
 for j in range(-24,25):b.box(linen,j*16,q*4,.382,8.5,.56,.06)
 for j in [-1,0,1]:
  x=j*240
  b.box(linen,x,q*21,.389,29,1.07,.09)
  for k in [-1,1]:b.box(linen,x+10*q,q*21+k*3,.389,11,.97,.09,-q*k*.64)
 for j in range(3):
  y=q*(93+j*42)
  b.box(iron,382,y,.3,29,27,8)
  b.slab(tan,382,y,8.3,34,35,2,3)
  for k in [-1,1]:b.box(ochre,382+7*k,y,.34,2.6,28,7.98)
b.flush()
original=next(o for o in geo(gid(394)) if o.name.startswith('Rook 01'))
for row,sign in enumerate([1,-1]):
 a=0 if sign==1 else pi
 b=Kit(pool,'East • '+('north arcade' if sign==1 else 'south arcade'),1660,7785+sign*167,.34,a)
 B=b.box;S=b.slab
 B(iron,0,43,0,722,18,21)
 S(clay,0,52,.05,736,26,22,4,.95)
 for j in range(18):
  u=(j-8.5)*42
  B(umber,u,4,.01,3.8,63,22)
  S(tan,u,-30,.01,5.7,15,23,1,.75,0,2)
  B(low,u,-37.2,3,1.2,1.4,14)
  B(maroon,u,-38,2,4.8,1.2,2)
  if j in (0,4,8,9,13,17):
   S(bone,u,-27,21,7,21,12,1)
   B(green,u,-38.2,23,6.8,2,9)
   b.emblem(u,-39.3,28,2.81)
 for j in range(17):
  u=(j-8)*42
  idx=row*17+j+7
  inside=j in ([0,1,2,6,7,8,9,10,15,16] if row==0 else [0,1,5,6,7,10,11,12,16])
  B(iron,u,0,20,42,71,5.5)
  B(dark,u,33,0,36,2.1,18)
  B(grey,u,-30,17.55,38,3,4.1)
  for k in [-1,1]:
   B(tan,u+k*16,-47,.01,.77,141,.032)
   for p in (-22,16):
    B(bar,u+k*11,p,19.55,1.01,19,.56)
   B(iron,u+k*16.66,21,.01,3,15,6)
   for p in range(5):B(linen,u+k*16,-39-19*p,.052,1.15,6,.043)
  B(bar if inside else lit,u,-32,17.92,26,1,.68)
  S(bone,u,2,25,42.03,79,4,1)
  S(green,u,2,29,39,73,1.6,2)
  for k in [-1,1]:B(tan,u+k*12,2,30.6,.8,68,.27)
  if j%4==2:
   S(iron,u,22,30,31,23,5,2)
   for p in range(6):B(grey,u+(p-2.5)*4,22,35,2,19,1.22)
  for p in range(j%4+1):B(brass,u+(p-j%4*.5)*2.7,-37.65,25,1,1,3.56)
  slot=b.tr(u,0,0)
  pose=b.tr(u,0 if inside else -84,.015)
  copy=original.copy();copy.name='Rook %02d • '%idx+('in shelter' if inside else 'on apron')
  boats.objects.link(copy);copy.location=pos(*pose);copy.rotation_euler.z=a;copy['bay']=idx
  audit['garages'].append(dict(index=idx,center=slot,staged=list(pose),inside=inside))
  if j%2==0:
   m=D.lights.new('Motor depot • gantry','AREA');m.size=27;m.energy=4350;m.color=(1,.79,.55)
   lamp=obj(pool,'Under canopy',m);lamp.location=pos(*b.tr(u,-14,19.12))
 for k in [-1,1]:
  S(clay,367*k,11,.1,19,103,29,3,.8)
  S(hall,367*k,11,29,23,105,3.4,3)
  B(iron,367*k,-35,32,1.2,1.2,18)
  B(lit,367*k,-35,50,2,2,1.6)
 b.flush()

# Keep the arrival lane visually continuous through both barracks courts.
b=Kit(pool,'Pool • return lanes')
for k in [-1,1]:
 b.box(ash,k*898,7465,.16,678,45,.127)
 b.box(ash,k*845,7484,.21,462,23,.099)
 for j in range(22):b.box(tan,k*(570+j*30),7463,.296,13,.9,.04)
 for j in range(7):b.box(linen,k*(593+j*4),7463,.312,2,29,.05)
b.box(ash,1210,7506,.12,46,112,.185)
b.box(ash,1197,7605,.122,111,41,.16)
b.box(ash,-1229,7694,-.15,46,495,.39)
b.box(ash,-1160,8043,-.16,180,39,.39)
b.box(ash,-1229,7986,-.16,46,152,.39)
b.box(ash,0,6975,.17,1182,38,.074)
for k in [-1,1]:
 b.box(ash,k*575,7219,.18,26,505,.08)
 for i in range(30):b.box(tan,k*(92+i*16),6975,.25,8,.86,.05)
 for i in range(24):b.box(tan,k*575,6998+i*19,.27,.71,9,.04)
for k in [-1,1]:
 for i in [-1,1]:
  x=1660+394*k;y=7785+69*i
  b.slab(umber,x,y,.33,19,21,17,2,.85)
  b.slab(iron,x,y,17,26,24,1,3)
  b.slab(glass,x,y,18,26,24,5,3,1.05)
  b.slab(tan,x,y,23,31,28,2,3)
  b.box(brass,x,y,25,1,1,9)
  b.drum(lit,x,y,34,1,1,8)
  b.box(lit,x,y-10*i,4,1.2,3,11)
b.flush()
