
# Rook • square geared landing boat. Original static film prop with two tail states.
def rook(opened):
 b=Kit(haul,'Landing boat')
 box=b.box;sl=b.slab;fp=b.plate;side=b.side
 sl(dark,0,0,.64,14.8,31.8,1.22,1.9,1.05)
 sl(iron,0,.45,1.78,16.43,32.5,.99,1.32)
 box(ash,0,4.3,2.71,10.35,23.8,.13)
 # Boxer shoulders bracket a recessed, armored observation band.
 sl(tan,0,-10.16,2.43,15.9,12.54,5.43,1.39,.972)
 sl(iron,0,-9.51,7.75,14.43,11.86,1.24,1.82,.94)
 sl(dark,0,-9.58,8.9,12.37,10.19,1.79,1.49,.93)
 sl(glass,0,-9.61,9.26,12.39,10.31,.98,1.54,.94)
 sl(tan,0,-9.4,10.59,13.58,11.84,.87,2.13,.975)
 sl(grey,0,-8.8,11.4,11.49,9.25,.29,1.52)
 for x in (-4.62,-1.63,1.63,4.62):
  b.beam(iron,(x,-14.86,9),(x,-14.52,10.59),.25,.45)
 for k in (-1,1):
  for y in [-11.7,-9,-6.6]:box(iron,k*6.02,y,9,.41,.27,1.62)
  sl(dark,k*2.6,-9.9,11.65,3.7,4.65,.17,.53)
  for j in range(7):box(iron,k*2.6,-11.7+j*.6,11.82,3.31,.39,.14)
 fp(iron,0,-16.44,3.59,12.22,1.39,4.6,.78)
 fp(tan,0,-17.14,4.22,11.58,.55,3.63,.59)
 fp(dark,0,-17.36,4.45,6.19,.36,2.9,.47)
 fp(green,0,-17.59,4.58,5.81,.2,2.62,.43)
 b.emblem(0,-17.72,6,1.79)
 fp(dark,0,-16.56,2.1,13.12,1.02,1.5,.36)
 for i in range(17):box(iron,(i-8)*.64,-17.1,2.31,.35,.22,1.12)
 # The roof spans a hollow bay. A real opening and seated interior read from the ramp.
 sl(iron,0,5.87,8.26,16.41,23.17,1.18,1.3,.93)
 sl(tan,0,5.78,9.37,15.32,23.11,.86,1.43,.965)
 for j in range(6):
  y=-3.22+3.48*j
  sl(grey if j in (1,4) else tan,0,y,10.22,9.5,3.25,.37,.22,.993)
  for k in (-1,1):box(iron,k*5.18,y,10.22,.56,3.22,.23)
 for k in (-1,1):
  x=k*6
  box(iron,x,5.66,2.48,3.25,22.38,5.98)
  for j in range(8):
   y=-2.96+2.51*j
   box(iron,k*4.19,y,2.77,.54,.26,5.5)
   box(iron,k*2.07,y,8.02,4.34,.32,.38)
   box(low,k*2.62,y,7.96,1.32,.16,.19)
   fp(iron,k*3.45,y,2.84,1.5,1.12,.49,.096)
   side(umber,k*3.94,y,3.22,.37,1.28,1.62,.15)
   side(ash,k*3.29,y,3.25,1.22,1.31,.29,.14)
   for dy in [-.49,.49]:box(tan,k*3.74,y+dy,3.56,.205,.11,1.27)
  box(ochre,k*2.38,4.46,2.84,.16,22,.064)
  box(iron,k*4.77,16.9,2.01,1.16,1.22,6.65)
  box(lit,k*4.81,17.56,3.01,.137,.16,4.67)
  # Sectioned external shields, low runners, recessed lift housings and clamped side panels.
  x=k*8.02
  sl(dark,x,.29,.93,4.38,34.05,6.51,1.22)
  for j in [-1,1]:
   sl(iron,x,j*10.41,0,3.06,8.48,.61,.58)
   sl(dark,x,j*10.41,.61,2.01,7.49,.67,.29)
  side(iron,k*10,.32,1.31,.91,32,2.31,.91)
  side(dark,k*10.5,.32,1.7,.45,29.34,1.12,.39)
  for j in range(27):side(grey,k*10.75,(j-13)*1.045+.32,1.77,.25,.59,.88,.1)
  for j in range(5):
   y=-13.07+6.63*j
   c=tan if j in (0,2,4) else grey
   side(iron,x,y,3.07,5.49,6.53,5.7,.72)
   side(c,k*10.84,y,3.51,.84,6.24,4.89,.62)
   side(c,k*11.31,y,4.03,.26,5.67,3.66,.49)
   side(umber,k*11.46,y,4.66,.16,4.18,.25,.04)
   for h in (-2.46,2.46):
    for z in (4.6,7.13):b.tube(dark,(k*11.41,y+h,z),(k*11.55,y+h,z),.105,n=8)
   sl(c,x,y,8.73,4.86,6.33,.64,.45,.965)
   if j in (0,4):
    sl(dark,x,y,9.36,3.47,3.94,.26,.42)
    for r in range(6):box(iron,x,y+(r-2.5)*.56,9.58,3.06,.34,.22)
   if j==1:
    side(green,k*11.47,y,4.22,.19,2.69,3.42,.13)
    side(maroon,k*11.47,y+1.78,4.22,.19,.51,3.36,.04)
    b.beam(brass,(k*11.6,y-1,5.41),(k*11.6,y,6.57),.17)
    b.beam(brass,(k*11.6,y,6.57),(k*11.6,y+1,5.41),.17)
  # Corner bumpers, slit lamps and side running lights.
  for q in (-1,1):
   fp(iron,x,q*16.78+.2,1.55,5.38,1.58,7.18,1.16)
   fp(tan,x,q*17.61+.2,3.04,4.76,.56,5.27,.72)
   fp(dark,x,q*17.93+.2,5.32,3.98,.23,1.33,.25)
   for v in range(4):fp(bar if q<0 else lit,x+(v-1.5)*.81,q*18.07+.2,5.68,.56,.14,.54,.09)
   fp(grey,x,q*17.86+.2,3.57,3.7,.21,.71,.115)
   side(ochre,k*11.56,q*13.3,6.71,.13,3.57,.26,.05)
  for j in range(4):fp(iron,k*(3.83+.48*j),-17.47,4.93,.25,.33,2.12,.041)
 fp(iron,0,-4,2.84,6,.44,4.87,.71);fp(umber,0,-3.69,2.84,3.2,.22,4,.41)
 box(bar,0,-3.55,6.5,2.34,.23,.16)
 fp(iron,0,16.91,8.13,11.6,1.51,1.4,.24)
 for j in range(5):fp(bar,1.8*(j-2),17.71,8.58,1.15,.12,.28,.05)
 if opened:
  a=16.11;end=26.03
  def elev(y):return 2.84-2.73*(y-a)/(end-a)
  b.rings(grey,[[(-4.2,y,elev(y)),(4.2,y,elev(y)),(4.2,y,max(0,elev(y)-.39)),(-4.2,y,max(0,elev(y)-.39))] for y in (a,end)])
  for r in range(15):
   y=a+.38+r*.646
   box(iron,0,y,elev(y)-.033,7.8,.23,.097)
  for k in (-1,1):
   b.beam(ochre,(k*4,a,2.89),(k*4,end,.13),.24,.14)
   b.tube(iron,(k*4.28,17.43,5.36),(k*4.1,21.73,1.36),.11)
 else:
  fp(iron,0,16.61,2.24,8.7,1.17,5.89,.34)
  for k in (-1,1):
   fp(tan,k*2.07,17.29,2.62,3.99,.39,5.28,.3)
   for j in range(5):fp(umber,k*2.06,17.51,3.37+j*.76,2.76,.14,.24,.08)
 return section_mesh('Rook • '+('embarkation' if opened else 'closed'),b)
models=[rook(False),rook(True)]
for sign in (-1,1):
 b=Kit(motor,'Garrison • motor court',sign*845,7523,.17)
 b.slab(ash,0,0,0,472,61,.195,9)
 b.box(iron,0,28,.2,450,2,.09)
 b.box(ash,0,-32,.015,452,7,.05)
 for i in range(3):
  u=(i-1)*133
  closed=i!=1
  q=obj(haul,'Rook %02d • '%(i+1+3*(sign==1))+('sealed' if closed else 'ramp lowered'),models[int(not closed)])
  q.location=pos(u+sign*845,7523,.365);q.rotation_euler.z=0 if closed else pi
  bev=q.modifiers.new('Rolled edges','BEVEL');bev.width=.052/U;bev.segments=2;bev.use_clamp_overlap=False;bev.harden_normals=True
  q.modifiers.new('Plate normals','WEIGHTED_NORMAL')
  if not closed:
   lamp=D.lights.new('Embarkation • cabin','AREA');lamp.energy=381;lamp.size=4;lamp.shape='RECTANGLE';lamp.size_y=14;lamp.color=(1,.64,.34)
   ob=obj(haul,'Rook • interior wash',lamp);ob.parent=q;ob.location=(0,6/U,7.9/U);ob.rotation_euler=(0,0,0)
  for k in [-1,1]:
   b.box(ochre,u+k*17,-1,.196,.32,51,.019)
   b.box(linen,u+k*17,-24,.2,4,.36,.021)
   b.box(iron,u+k*21,20,.19,1,1,6)
   b.box(lit,u+k*21,20,6.18,1.1,1.1,.72)
  for k in range(6):b.box(linen,u+(k-2.5)*5,-26,.205,2.88,.49,.035)
  if i<2:
   v=u+66.5
   b.slab(tan,v,14,.185,39,24,6.7,1,.94)
   b.box(dark,v,1.7,.35,28,1.7,4.4)
   b.box(green,v,9,6.8,43,35,1.01)
   b.box(bar,v,.79,5.43,19,.23,.35)
   for k in (-1,1):
    b.box(iron,v+k*19,-7,.19,.44,.45,6.7)
    for j in range(3):b.slab(umber,v+k*(14+4*j),-13,.2,3.8,5,3.2,.26)
 for u in (-206,-181,-106,-31,31,106,181,206):
  b.slab(iron,u,12,.19,16,17,6.01,.42)
  for i in (-1,1):
   b.slab(tan,u+4*i,11,6.18,7.7,14,1.2,.71)
   b.box(grey,u+4*i,3,1.05,6.79,1.47,4.8)
  for j in range(6):b.box(umber,u,1.87,1.5+j*.57,14,.81,.3)
  b.box(lit,u,2.9,5.62,7.2,1.51,.34)
 for i in [-1,1]:
  x=i*126+sign*12
  for k in [-1,1]:
   b.slab(clay,x+62*k,171,-.01,22,42,46,1.5,.76)
   b.slab(bone,x+62*k,171,45.96,23,37,2,2)
   b.box(green,x+62*k,151,14,8,6,23)
   b.box(brass,x+62*k,147.94,18,1,.27,18)
  b.slab(umber,x,168,.16,71,22,22,2)
  b.plate(dark,x,156,1,45,3,18,2)
  b.slab(bone,x,156,19,81,38,2.7,1)
  b.box(lit,x,136.7,19,38,.77,1.1)
  for j in (-1,1):b.box(tan,x+j*34,142,.01,4.6,6,19)
  b.box(ash,x,102,.011,33,108,.1)
 for u in range(-214,217,7):b.box(bone,u,31,.083,3.77,4,.043)
 b.flush()
audit['carriers']=len(haul.objects)
