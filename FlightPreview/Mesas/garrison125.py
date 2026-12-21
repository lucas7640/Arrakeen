
# Widen each existing hall about its own axis. Keep the squared-off gate courts and the flag line.
for o in geo(gid(227))+geo(gid(358)):
 a=pts(o);x,y,z=a.T
 sel=(y>7696)&(y<7901)
 if not sel.any():continue
 track(o);o.data=o.data.copy()
 old=np.sign(x)*np.where(abs(x)<857,731,983)
 new=np.sign(x)*np.where(abs(x)<857,687,1051)
 inv=np.array(o.matrix_world.inverted())
 v=np.zeros(3*len(x),np.float32);o.data.vertices.foreach_get('co',v)
 v.reshape(-1,3)[sel]+=((new-old+.65*(x-old))[sel,None]/U*inv[:3,0]).astype(np.float32)
 o.data.vertices.foreach_set('co',v);o.data.update()
for sign in (-1,1):
 b=Kit(hq,'Long barracks',sign*869,7800,0)
 b.slab(ash,0,0,-.26,684,288,.40,12)
 b.box(ash,0,134,.16,67,132,.09)
 # Repeated service cores and a walk between the two upper galleries.
 for side0 in [-1,1]:
  x=side0*182
  for k in [-1,1]:
   u=x+k*113
   b.slab(clay,u,-96,.1,21,19,68,2,.76,0,5)
   b.slab(tan,u,-91,68,18,17,4,2)
   b.plate(green,u,-105.8,18,9,1.5,42)
   b.box(brass,u,-106.6,32,.96,.68,27)
  for k in [-1,0,1]:
   u=x+k*76
   b.slab(umber,u,65,79.8,45,23,6,2)
   b.slab(bone,u,65,85.8,49,26,1.8,2)
   for j in range(5):b.box(iron,u+(j-2)*7,53.5,81,4.71,1,3)
 b.box(umber,0,35,41,115,34,21)
 cubby(b,0,17,47,86,1)
 b.box(bone,0,35,62,103,39,3)
 b.box(green,0,35,65,99,36,1)
 b.flush()
# A separate stepped officers' hall directly behind the west barracks.
b=Kit(hq,'Officers • West loggia',-869,8055,.19)
B=b.box;S=b.slab
S(ash,0,0,-.24,534,188,.38,14)
S(umber,0,0,.13,472,128,13,15,.95)
S(clay,0,0,13,443,124,51,14,.922)
S(bone,0,0,64,425,128,4,12)
S(green,0,0,68,417,120,2,11)
for k in [-1,1]:
 x=k*153
 cubby(b,x,-59,28,98,3)
 for j in range(6):
  u=k*(101+j*21)
  S(tan,u,-69,.1,7.5,22,64,1,.7,-k*3,5)
 B(maroon,x,-64,58.6,90,3,2)
 S(umber,x,6,70,93,62,14,5,.86)
 S(bone,x,6,84,95,61,3,6)
 for j in range(6):B(iron,x-30+j*12,6,87,6,34,1.33)
# Tiered command balcony set back between bookends.
S(clay,0,0,64,201,104,65,10,.68,0,5)
S(umber,0,4,118,172,99,10,8,1.056)
S(glass,0,5,128,188,102,14,9,1.05)
S(bone,0,5,142,217,130,7,8,.982)
S(green,0,5,149,206,119,3.5,8)
S(tan,0,14,152.45,102,57,7,6)
for i in range(-8,9):B(iron,i*10.34,-47,128,1.8,9,14)
for k in [-1,1]:
 S(hall,k*82,-54,.12,39,50,109,5,.77,-k*11,4)
 S(bone,k*71,-50,109,39,45,4,4)
 B(green,k*80,-78.7,15,14,6,83)
 B(brass,k*80,-82,33,1.61,1,56)
 B(lit,k*69,-79,6,1.51,2,53)
 for j in range(2):
  x=k*(38+j*22)
  b.drum(iron,x,22,151.9,1.42,32-j*16)
  b.drum(lit,x,22,183-j*16,1.83,1.7)
B(umber,0,-55,9,117,38,81)
b.plate(green,0,-75,43,63,4,50,4)
b.emblem(0,-78,72,24)
b.plate(dark,0,-76,6,57,6,32,4)
for k in [-1,1]:
 b.plate(iron,k*12.6,-80,6,25,3,27,2)
 B(brass,k*2,-82,6,.94,1.15,24)
S(bone,0,-80,36,122,25,6,2)
B(bar,0,-92,36,67,1.5,1)
for j in range(12):B(tan,0,-98+j*1.51,.11,81,1.65,(j+1)*.495)
b.flush()
# The four water cisterns get restrained ribs and a collar to make the blue lids readable.
b=Kit(hq,'Cisterns • inspection rings')
for x in (-337,-186):
 for y in (7138,7302):
  for z,r in [(6,67.65),(16,67.68),(22,64.9)]:
   b.drum(tan,x,y,z,r,1.6,48)
  for j in range(12):
   a=j*pi/6
   def rib(rad,h):return (x+rad*cos(a),y+rad*sin(a),h)
   b.beam(iron,rib(67,1),rib(67,20),2,2)
   for k in range(6):
    a1,a2=k*1.4/6,(k+1)*1.4/6
    b.tube(tan,rib(63.4*cos(a1),21.6+13*sin(a1)),rib(63.4*cos(a2),21.6+13*sin(a2)),.79,n=6)
  b.drum(iron,x,y,37.9,11.3,1.33)
  b.tor(brass,x,y,39.29,9,1)
b.flush()
