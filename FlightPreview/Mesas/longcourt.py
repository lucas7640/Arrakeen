B=1300; CY=-6100
b=Batch(square,'Court paving')
def corners(w,d,r):
 pts=[]
 for i in range(4):
  t=pi*i/2
  for j in range(13):
   ang=t+j*pi/24
   pts.append((B+copysign(w-r,cos(t+.3))+r*cos(ang),CY+copysign(d-r,sin(t+.3))+r*sin(ang)))
 return pts
b.rings(grey,[[(x,y,z) for x,y in corners(464,550,66)] for z in [-.06,.41]])
for w,m in [(430,slate),(423,gold),(388,silver),(363,royal)]:
 p=corners(w,550-(464-w),w-320)
 b.line(m,p+[p[0]],2,.443)
# Cross streets and processional inlays with a clear central way
for x in [-308,-156,-12,12,156,308]:
 b.box(gold if abs(x)==12 else ivory,B+x,CY,.412,1.5,1098,.025)
for j in range(1,10):
 y=-5550-j*107
 for sign in [-1,1]:
  b.box(silver,B+sign*191,y,.412,344,2,.018)
  b.box(gold,B+sign*8,y,.413,5,5,.025,.7854)
b.box(ivory,B,-5550,0,692,2.11,.41)
b.flush()
# Shaded galleries with chamfered portals and short rounded returns.
b=Batch(square,'Shade and gate')
for sign in [-1,1]:
 for j in range(6):
  x=B+sign*415;y=-5665-173*j
  for t in [-1,1]:
   for k in range(7):
    u=x+t*15;v=y-66+22*k
    taper(b,ivory,u,v,.41,10,12,29,2,-sign*3,0,.63)
    b.box(gold,u-sign*3,v,29.4,9,12,2)
  b.box(royal,x,y,31.4,53,151,6)
  b.box(gold,x,y,37.4,54,152,1.2)
  b.box(silver,x,y,38.6,41,148,3)
  for k in [-1,1]:
   taper(b,grey,x-sign*8,y+77*k,.41,54,13,54,4,sign*10,0,.47)
   b.box(emerald,x-sign*36,y+77*k,13,1,9,25)
 for j in range(4):
  x=B+sign*(98+j*78)
  taper(b,royal,x,-6605,.41,49,51,40,12,0,-9,.74)
  taper(b,gold,x,-6614,40,39,39,3,5)
 for yy in [-5594,-6598]:
  for x in [B+sign*367,B+sign*391]:
   taper(b,ivory,x,yy,.41,18,18,39,4,0,0,.77)
   b.drum(gold,x,yy,39,9,3)
b.flush()
b=Batch(ways,'Temple approach')
# Tie the old south hub to the court through the long opening.
p=[(1300,-7037),(1300,-7000),(1268,-6900),(1273,-6790),(1300,-6720),(1300,-6650)]
for m,w,z in [(slate,82,.055),(linen,62,.085),(gold,5,.11)]:b.line(m,p,w,z)
for j in range(3):b.box(grey,1300,-6650.4-j*.8,0,84,.81,.41-j*.117)
for sign in [-1,1]:
 for x,y in p[1:-1]:
  taper(b,royal,x+sign*47,y,0,8,8,21,1)
  b.drum(gold,x+sign*47,y,21,4,2)
  b.drum(lit,x+sign*47,y,23,3,.7)
# Arcades leave the east and west openings clear for street connections.
for j in range(5):
 y=-5751.5-173*j
 for sign in [-1,1]:
  b.line(ivory,[(B+sign*464,y),(B+sign*529,y),(B+sign*705,y+8*sin(j)),(B+sign*944,y+31*sin(j))],14,.06)
b.flush()

