# metres. Great Square opens south from the Fane. The Keep forms its west wall.
r=random.Random(11)
holy=group('40 | Imperial precinct')
g=group('41 | Keep and audience courts',holy);doors=group('42 | Grand Reception Hall mechanisms',holy)
temple=group('43 | Fane of the Oracle',holy);tower=group('44 | Alia - keep and preaching loggia',holy)
court=group('45 | Pilgrim court and Great Square',holy);crowd=group('46 | Evening pilgrims and arrivals',holy)
jade=mat('Fremen green',(.016,.144,.089));cedar=mat('Cedar',(.173,.053,.024));gilt=mat('Gold inlay',(.91,.5,.119),.27,.64)
def pillar(b,x,y,z,h,w):
 b.drum(bronze,x,y,z,w,h,24)
 for k in [.045,.82,.89,.97]:b.drum(gilt,x,y,z+h*k,1.22*w,.023*h,24)
 for j in range(16):
  a=j*tau/16;b.drum(gilt,x+w*1.13*cos(a),y+w*1.13*sin(a),z+h*.86,w*.157,h*.04,6)
 b.drum(bronze,x,y,z+h,w*1.54,h*.067,16)
def arcade(b,x,y,z,n,step,h):
 for j in range(n):
  b.box(ivory,x+j*step,y,z,step*.33,step*.57,h)
  b.box(bronze,x+j*step,y,z+h*.89,step*.43,step*.67,.9)
 b.box(rose,x+(n-1)*step/2,y,z+h,step*n,step*.84,3)
def stair(b,x,y,z,w,d,h,n):
 for i in range(n):b.box(ivory,x,y+d*(i+.5)/n,z,w,d/n+.015,h*(i+1)/n)
def turret(b,x,y,z,w,h):
 b.drum(ivory,x,y,z,w,h,20)
 for j in [.17,.85,.935]:b.drum(gilt,x,y,z+j*h,1.024*w,.028*h,20)
 b.drum(rose,x,y,z+h,w,.126*w,20);b.drum(ivory,x,y,z+h+.126*w,.945*w,.71*w,28,True)
 b.drum(bronze,x,y,z+h+.8*w,.045*w,w*.76)
def banner(b,x,y,z,w,h):
 b.box(jade,x,y,z,w,.76,h);b.box(black,x,y-.46,z,w*.61,.25,h)
 for i in range(22):
  a=i*pi/22;b.box(gilt,x+.221*w*cos(a),y-.71,z+.69*h-.22*w*sin(a),w*.039,.24,w*.032)
# A broad compound with a stepped audience frontage, flanking wings and open courts.
b=Batch(g,'Audience Keep');K=-520;F=-5200
b.box(clay,-703,-4570,-.13,2006,2000,4)
b.box(rose,-703,-4090,3.87,2006,1040,81)
b.box(ivory,-703,-4050,84,1830,920,42)
for x in [-1450,62]:
 b.box(rose,x,-4940,3.87,440,1210,80)
 b.box(ivory,x,-4800,83,390,922,49)
 b.box(clay,x,-4760,132,300,525,36)
 for j in [-1,1]:turret(b,x+166*j,-5360,84,35,104)
 for i in range(13):b.box(clay,x-198+i*33,-5556,4,12,35,82)
 arcade(b,x-198,-5583,0,19,22,46)
b.box(rose,K,-4700,4,640,644,110)
b.box(rose,K,-5100,90,640,160,24)
for side in (-1,1):
 b.box(clay,K+side*205,-5100,4,230,161,91)
 for j in range(6):
  pillar(b,K+side*61,-5165+j*24,4,76,5)
  b.box(lit,K+side*58,-5166+j*24,6,1.7,2,48)
b.box(black,K,-5100,4,118,200,.2)
b.box(bronze,K,-5026,4,19,6,31)
for x in [-1540,-1210,-900,-593,-289,31]:
 for yy in [-3930,-4330]:
  b.drum(rose,x,yy,126,95,7,20);b.drum(ivory,x,yy,133,88,33,20,True)
for x in [-1055,-932,-934,-875,-805]:
 b.box(bronze,x,-5010,4,4,866,.26)
for xx in [-1001,-1070]:
 for yy in range(-5410,-4760,40):b.drum(ivory,xx,yy,4,8,25,12)

b.box(ivory,K,-4770,114,510,680,62)
b.drum(bronze,K,-4700,176,163,8,52);b.drum(ivory,K,-4700,184,160,67,56,True)
for d in [-1,1]:
 b.box(ivory,K+d*175,F+21,4,310,46,145)
 b.box(rose,K+d*295,F,4,54,83,178)
 for j in range(8):b.box(clay,K+d*(68+j*26),F-9,4,11,15,143)
 pillar(b,K+d*51,F-39,4,106,8)
 banner(b,K+d*96,F-21,36,17,89)

b.box(ivory,K,F+21,84,43,46,65)
b.box(bronze,K,F-4,84,51,7,6)
b.box(bronze,K,F-2,149,656,12,6)
for j in range(7):b.box(gilt,K,F-6,98+j*5,38-3*j,1.3,1.54)
stair(b,K,-5652,0,156,82,3.9,22)
for i in range(2):arcade(b,K+(-1 if i==0 else 1)*136-41,-5385,4,10,9,28)
b.flush()
for sign in (-1,1):
 side='West' if sign<0 else 'East'
 rail=obj(doors,'Concealed track | '+side);rail.empty_display_size=1
 b=Batch(doors,side+' leaf');x=K+sign*10
 b.box(cedar,x,F+3,4,20,4,80)
 for j in range(4):
  b.box(bronze,x,F+.82,5+j*19.65,18.8,.38,18.52)
  b.box(black,x,F+.51,6+j*19.65,16.5,.34,16.31)
  for a in [-1,1]:b.box(gilt,x+a*6.39,F+.21,7+j*19.65,.28,.42,14)
  b.box(gilt,x,F+.21,8+j*19.65,.38,.4,11)
  for k in [-1,1]:
   for l in range(4):b.box(gilt,x+2.42*k,F+.21,11+j*19.65+1.91*l,4.65,.4,.49)
 b.box(lit,x-sign*9.73,F+.41,4,.31,.35,80)
 old=set(doors.objects);b.flush()
 for o in set(doors.objects)-old:o.parent=rail
 for f,a in [(1,0),(4070,0),(4310,1),(5370,1),(5700,0)]:
  rail.location.x=sign*20*a/U;rail.keyframe_insert('location',frame=f)
# Two-kilometre perimeter. West edge x=300 shares Keep boundary.
B=1300;b=Batch(temple,'Oracle sanctuary')
b.box(sand,B,-4570,-.07,2000,2000,.48)
for x in [350,2250]:
 b.box(rose,x,-4570,.41,100,2000,63)
 for j in range(18):turret(b,x,-5500+j*109,63,21,32 if j%4 else 78)
b.box(ivory,B,-3670,.41,1850,200,86)
for a in (-1,1):
 b.box(clay,B+a*655,-5120,.4,470,890,62)
 b.box(ivory,B+a*665,-5100,62,370,760,30)
 arcade(b,B+a*650-216,-5567,.4,25,18,49)
 for j in range(5):banner(b,B+650*a-173+j*86,-5573,14,29,43)
b.box(rose,B,-4330,.41,1100,903,92)
b.drum(ivory,B,-4260,92,312,91,64);b.drum(gilt,B,-4260,183,318,12,64);b.drum(ivory,B,-4260,195,308,202,72,True)
for i in range(4):turret(b,B+(-1 if i%2 else 1)*459,-4630 if i<2 else -3950,92,40,147)
b.flush()
b=Batch(tower,'Alia | watchtower')
b.box(ivory,B,-4950,.4,720,635,32)
# Hollow passage to an open address balcony above the lower porch.
for side in (-1,1):
 b.box(rose,B+side*166,-4930,32.4,308,534,83)
 b.box(ivory,B+side*153,-4931,115,242,441,125)
 b.box(ivory,B+side*93,-4915,239,127,287,152)
 b.box(bronze,B+side*126,-5130,110,28,19,241)
 for j in range(4):banner(b,B+side*(42+j*63),-5201,46,33,61)
b.box(ivory,B,-4930,96,42,534,18)
for i in range(11):
 x=B-232+i*46.4
 b.box(umber,x,-5151.6,129,20,3,87);b.box(bronze,x,-5154,132,4,4,78)
for h in [117,223]:b.box(gilt,B,-5154,h,557,9,5)
for i in range(9):
 x=B-138+i*34.5
 b.box(black,x,-5060,249,13,6,114)
for j in range(32):
 a=j*tau/32
 b.drum(bronze,B+191*cos(a),-4915+191*sin(a),393,3.4,62,8)
b.box(rose,B,-4931,115,90,441,125)
b.box(rose,B,-4915,239,80,287,152)
b.drum(clay,B,-4915,391,192,67,48);b.drum(bronze,B,-4915,458,199,8,48)
for j in range(48):b.drum(ivory,B+167*cos(j*tau/48),-4915+167*sin(j*tau/48),466,4,34,10)
b.drum(bronze,B,-4915,500,196,10,48);b.drum(ivory,B,-4915,510,151,91,48,True);b.drum(gilt,B,-4915,601,3,42)
# 24m clear centre passage, continuous floor to 132m wide platform.
b.box(ivory,B,-5234,31.4,23.8,151,1)
b.box(rose,B,-5340,28.4,132,89,4)
for x in (B-57,B+57):b.box(clay,x,-5340,10,12,71,19.4)
for a in (-1,1):
 b.box(gilt,B+a*65,-5340,32.4,1.2,88,1.1)
 b.box(gilt,B+a*35,-5384,32.4,60,1.4,1.05)
 pillar(b,B+a*105,-5333,10.4,100,10)
b.box(bronze,B,-5345,27,134,85,1.4)
b.box(ivory,B,-5305,.41,746,268,10)
stair(b,B,-5549,.41,692,110,10,56)
for a in (-1,1):arcade(b,B+a*245-85,-5421,10.4,11,17,38)
b.flush()
b=Batch(court,'Gathering court');O=-6030
b.box(clay,B,-6085,-.07,1980,1030,.46)
b.box(ivory,B,-5573,.39,725,57,.12)
for i in range(13):
 pts=[(B+(142+i*47)*cos(j*tau/144),O+(105+i*29)*sin(j*tau/144)) for j in range(145)]
 b.line(rose if i%3 else bronze,pts,3,.424)
for a in [-1,1]:
 for j in range(61):
  t0=-1.24+2.48*j/60
  for k in range(4):
   x=B+a*(749+k*16)*cos(t0);y=O+(471+k*14)*sin(t0)
   b.drum(ivory,x,y,.4,4.15,41,8);b.drum(bronze,x,y,40,5,2,8)
  x=B+a*773*cos(t0);y=O+492*sin(t0)
  b.box(ivory,x,y,42,71,36,6,atan2(492*sin(t0),a*773*cos(t0)))
 for j in range(13):
  x=B+a*(181+(j%3)*18);y=-6645-j*19
  b.drum(rose,x,y,0,5,13,10);b.drum(lit,x,y,13,4,1,10)
b.box(ivory,B,-6800,-.05,375,406,.46)
for a in [-1,1]:
 b.drum(rose,B+412*a,O,.4,44,2,32);b.drum(bronze,B+412*a,O,2.4,22,13,24);b.drum(gilt,B+412*a,O,15.4,29,4,24)
b.flush()
def people(x,y,z,num,radius,b):
 for _ in range(num):
  a=r.uniform(0,tau);l=radius*sqrt(r.random());u=x+l*cos(a);w=y+l*sin(a);h=r.uniform(1.31,1.82)
  b.drum(r.choice([ivory,jade,cedar,clay,blue,rose]),u,w,z,.32,h,5)
  b.drum(r.choice([ivory,umber,black]),u,w,z+h,.19,.28,5)
b=Batch(crowd,'Pilgrims')
for i in range(76):
 a=i*2.4;l=sqrt((i+.5)/76)
 x=B+l*665*cos(a);y=O+l*395*sin(a)
 if abs(x-B)<55 or hypot(abs(x-B)-412,y-O)<73:continue
 people(x,y,.44,45,23,b)
for a in [-1,1]:
 for j in range(20):
  x=B+a*(150+j*9);y=-5399+j*1.94
  b.box(bronze,x,y,10.4,1.98,1.98,4);b.box([jade,rose,cedar][j%3],x,y,14.4,8.4,7,.42)
  b.box(lit,x,y-3.5,14,6,.27,.34)
 people(B+a*205,-5330,10.41,168,18,b)
b.flush()

