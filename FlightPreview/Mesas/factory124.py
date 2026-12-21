
# Process architecture. Coordinates in world metres on the existing 32 m raised apron.
def bridge(b,A,B,width=16,depth=13):
 a=Vector(A);v=Vector(B);along=v-a;L=along.length;cross=Vector((along.y,-along.x,0)).normalized();up=Vector((0,0,1))
 def p(t,u=0,z=0):return a+along*t+cross*u+up*z
 b.beam(umber,a,v,width,depth)
 b.beam(rust,p(0,0,depth*.5),p(1,0,depth*.5),width+1,1.2)
 n=max(1,round(L/18))
 for q in [-1,1]:
  d=q*width*.5
  for z in (-depth*.48,depth*.49):b.beam(iron,p(0,d,z),p(1,d,z),2,1.8)
  b.beam(ochre,p(0,d*1.02,2.1),p(1,d*1.02,2.1),.71,.8)
  b.beam(dark,p(0,d*1.02,-.7),p(1,d*1.02,-.7),.61,3.27)
  for k in range(n):
   t=k/n;f=(k+1)/n
   b.beam(tan,p(t,d,-depth*.43),p(f,d,depth*.43),1.44,1.53)
   b.beam(grey,p(t,d,-depth*.43),p(t,d,depth*.41),.95,1)
   if k%2==0:b.beam(low,p(t+.56/n,d*1.08,2),p(t+.86/n,d*1.08,2),.58,.65)
  for k in range(1,ceil(L/81)):
   t=k/ceil(L/81);top=p(t,d,-depth*.5)
   b.slab(clay,top.x,top.y,32,6,7,top.z-32,1,.69)
   b.beam(iron,top,p(t,0,-depth*.5),3,2)
 for k in range(n):b.beam(tan,p(k/n,-width*.55,depth*.54),p(k/n,width*.55,depth*.54),.7,.71)
def linepipe(b,points,r,m=rust):
 # Flanged transfer lines with long straight runs and mitred joints.
 for a,v in zip(points,points[1:]):
  a=Vector(a);v=Vector(v);d=(v-a);L=d.length;u=d.normalized()
  if L<.2:continue
  b.tube(m,a-u*r*.36,v+u*r*.36,r,n=16)
  n=max(1,ceil(L/34))
  for k in range(n):
   p=a+d*((k+.15)/n)
   b.tube(iron,p,p+u*(r*.58),r*1.19)
   b.tube(tan,p+u*(r*.19),p+u*(r*.41),r*1.24)
def stack(b,x,y,z,r,h):
 drum=b.drum
 for m,v,d,k in [(umber,0,.16,1.1),(tan,.159,.08,1.02),(iron,.224,.69,.9),(rust,.91,.05,.99),(dark,.96,.04,.98)]:
  drum(m,x,y,z+v*h,r*k,d*h,28)
 for j in range(6):
  zz=z+(.28+j*.106)*h
  drum(tan if j%2 else grey,x,y,zz,r,.018*h,28)
  if j in [1,4]:drum(ochre,x,y,zz+1,r*1.03,.021*h,28)
 for j in range(12):
  a=j*tau/12
  b.box(umber,x+.925*r*cos(a),y+.925*r*sin(a),z+.23*h,r*.13,r*.091,h*.693,a)
 b.tor(tan,x,y,z+h,r*.9,r*.14)
 for j in range(6):
  a=j*tau/6
  b.drum(lit,x+r*.89*cos(a),y+r*.89*sin(a),z+h,.73,1.23,8)
b=Kit(plant,'Separator hall • counterweight galleries')
box=b.box;sl=b.slab
# Twin tapered towers share a horizontal turbine screen and two high transfer galleries.
x=5530;y=-14389
sl(umber,x,y,32,241,373,14,16,.97)
sl(clay,x,y,46,222,329,58,13,.89)
sl(iron,x,y,103,208,314,9,12,.98)
sl(hall,x,y,112,214,322,10,12,.99)
for q in (-1,1):
 yy=y+q*76
 sl(clay,x,yy,121,179,137,87,13,.77)
 sl(umber,x,yy,207,149,117,13,8,.94)
 sl(tan,x,yy,220,156,119,6,8,.96)
 sl(iron,x,yy,226,125,91,10,6,.98)
 for dx in (-1,1):
  # Deep, shadowed vertical flutes on both sides.
  for j in range(-3,4):
   t=yy+j*12
   b.beam(iron,(x+dx*88,t,122),(x+dx*69,t,208),8.5,4.5)
   b.beam(tan,(x+dx*89,t+5.4,122),(x+dx*70,t+5.4,208),2.1,5)
   if j%3==0:b.beam(ochre,(x+dx*92,t,124),(x+dx*73,t,207),2,5)
  for j in range(-4,5):box(glass,x+dx*72,yy+j*10,210,6,8.44,6)
  for v in (-1,1):
   stack(b,x+dx*32,yy+v*22,234,15,24 if q>0 else 38)
 for i in (-1,1):
  b.beam(bone,(x+i*57,yy+q*66,122),(x+i*51,yy+q*50,207),11,12)
 box(umber,x,yy+q*58,123,66,19,84)
 box(red,x,yy+q*68,135,49,3,71)
 b.emblem(x,yy+q*70,171,19,brass)
 for i in (-1,1):box(ochre,x+i*21,yy+q*69.6,134,1.2,1,66)
 for k in range(7):box(iron,x,yy+q*68,128+k*2,55,6,.87)
 for k in range(-4,5):box(iron,x+k*19,y+q*156,53,12,16,44)
 box(brass,x,y+q*162,90,178,6,3)
bridge(b,(5530,-14431,190),(5530,-14347,190),41,18)
for dx in (-1,1):
 for j in range(-6,7):
  t=y+j*22
  box(umber,x+dx*103,t,53,12,14,36)
  box(rust,x+dx*110,t,57,4,4,36)
 for j in (-1,1):
  bridge(b,(x+dx*82,y+j*74,137),(x+dx*319,y+j*74,96),23,17)
  for k in range(3):
   xx=x+dx*(126+10*k)
   linepipe(b,[(xx,y+j*30,32),(xx,y+j*30,81+k*6),(xx-dx*14,y+j*30,95+k*6),(x+dx*73,y+j*30,95+k*6)],3.12)
 # Two existing sheds get thick sunshades, access courts, roof filters and ribbed ends.
 cx=x+dx*330;cy=-14350
 for q in (-1,1):
  box(dark,cx,cy+q*177.5,32,86,7,35)
  box(grey,cx,cy+q*181,32,72,2,28)
  for k in range(8):box(iron,cx,cy+q*182.3,33+k*3,72,1.9,1.68)
  for k in (-1,1):
   sl(hall,cx+k*65,cy+q*174,32,37,42,58,6,.8)
   box(red,cx+k*65,cy+q*193,47,15,8,33)
   box(brass,cx+k*65,cy+q*197.5,51,2,1,26)
   box(lit,cx+k*40,cy+q*182,34,1.44,2,31)
  box(iron,cx,cy+q*185,65,102,48,5)
  box(ochre,cx,cy+q*207,66,103,7,3)
  for k in range(-4,5):box(low,cx+k*10,cy+q*209,67,6,4,1.2)
  for j in range(10):
   xx=cx+q*100;yy=cy+(j-4.5)*34
   sl(tan,xx,yy,32,20,9,53,1,.78,-q*6)
  box(iron,cx+q*99,cy,73,6,313,8)
  for j in range(28):box(glass,cx+q*102,cy+(j-13.5)*11,74,1,9,5)
  for k in range(3):
   xx=cx+q*53;yy=cy-104+104*k
   sl(iron,xx,yy,87,65,82,9,5,.92)
   b.drum(dark,xx,yy,96,24,5,32)
   b.tor(ochre,xx,yy,101,22,2,32)
   for j in range(8):box(grey,xx,yy,101.3,43,1.6,1.4,j*pi/8)
   b.drum(tan,xx,yy,101.7,6,2.4,20)
 for k in range(4):
  xt=x+dx*493;yt=cy+(k-1.5)*84
  for z in [44,74,98,107]:
   b.drum(iron,xt,yt,z,35.6,1.55,32)
  for j in range(12):
   t=tau*j/12
   box(tan,xt+35*cos(t),yt+35*sin(t),33,1.6,2.5,69,t)
  b.drum(iron,xt,yt,117,13,4,24)
  b.drum(rust,xt,yt,121,11,2,24)
  b.drum(grey,xt,yt,123,6,3,24)
  for q in (-1,1):linepipe(b,[(xt,yt+q*8,119),(xt,yt+q*8,129),(xt-dx*42,yt+q*8,129),(xt-dx*48,yt+q*8,123),(xt-dx*48,yt+q*8,36)],2.08)
b.flush()
