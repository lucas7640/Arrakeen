
b=Kit(yard,'Receiving • enclosed transfer')
box=b.box;sl=b.slab
# Keep the incoming harvester, the lift and the southern track gates unobstructed.
for cx in (4680,4849):
 for side0 in (-1,1):
  x=cx+side0*67
  box(iron,x,-14410,32,9,326,1.35)
  for j in range(6):
   yy=-14564+58*j
   sl(umber,x,yy,33,12,12,12,2,.8)
   box(ochre,x,yy,45,12,11,1)
   box(low,x,yy,46,5,6,1)
  for z in [39,42]:linepipe(b,[(x,-14566,z),(x,-14274,z)],1.1)
  x=cx+side0*40
  box(tan,x,-14495,46,15,26,6)
  box(iron,x,-14495,65,15,26,5)
  for j in range(6):box(iron,x,-14507,35+6*j,7,1.8,3)
  box(ochre,x,-14483,50,7,1.6,14)
  for yy in [-14573,-14642]:
   sl(tan,cx+side0*38,yy,32,16,26,46,2,.82)
   sl(dark,cx+side0*38,yy,77,18,28,3,2)
   box(ochre,cx+side0*38,yy,57,16,27,4)
  linepipe(b,[(cx+side0*45,-14505,73),(cx+side0*45,-14564,73),(cx+side0*45,-14586,54),(cx+side0*45,-14675,54)],3)
  for j in range(3):
   box(tan,cx+side0*44,-14596-13*j,53,6,2,12)
  b.rails((cx+side0*47,-14581,78),(cx+side0*47,-14634,78),2.3)
  box(iron,cx+side0*44,-14610,74,9,75,4)
 sl(iron,cx,-14609,32.15,61,89,10,4)
 sl(red,cx,-14609,42,60,85,12,5,.79)
 for j in range(13):box(iron,cx,-14646+6*j,54,42,3.71,1.74)
 box(iron,cx,-14495,84,97,24,3)
 b.rails((cx-47,-14506,87),(cx+47,-14506,87),2.6)
 for j in range(-5,6):box(tan,cx+j*8,-14495,87,3.1,21,.87)
 box(iron,cx,-14506,74,63,2,4)
 box(lit,cx,-14507,75,54,1,1.23)
 bridge(b,(cx,-14607,60),(cx,-14709,84),28,18)
for x in (4640,4703,4766,4829,4892):
 b.drum(iron,x,-14733,98,13,4,24)
 b.drum(ochre,x,-14733,102,9,2,24)
 for j in range(10):
  a=j*tau/10
  box(umber,x+26.5*cos(a),-14733+26.5*sin(a),34,2.7,1.88,51,a)
 linepipe(b,[(x,-14731,102),(x,-14731,118),(x,-14749,130),(x,-14785,130),(x,-14785,57)],2.45)
bridge(b,(4660,-14733,106),(5095,-14733,106),25,19)
# High trunk transfer house linking the recovery yard to the main separator and vaults.
sl(clay,5130,-14734,32,137,157,83,9,.89)
sl(umber,5130,-14734,114,133,151,12,6)
sl(hall,5130,-14734,126,142,161,7,7)
for sg in [-1,1]:
 for j in range(-4,5):
  box(iron,5130+j*12,-14734+sg*75,116,8,4,7)
  box(iron,5130+sg*66,-14734+j*14,116,4,9,7)
 for j in [-1,1]:stack(b,5130+sg*32,-14734+j*38,132,21,37)
 for j in range(-3,4):
  sl(umber,5130+j*16,-14734+sg*74,32,8,28,82,2,.72)
  sl(tan,5130+sg*65,-14734+j*18,32,29,8,82,2,.71)
bridge(b,(5130,-14685,98),(5192,-14476,78),25,18)
bridge(b,(5170,-14685,98),(5491,-14515,100),26,21)
bridge(b,(5170,-14740,91),(5769,-14848,78),23,18)
for k in range(3):
 x=5004-13*k
 linepipe(b,[(x,-14757,34),(x,-14757,82),(x,-14699,82),(x,-14630,54),(x,-14476,54),(5042,-14476,54)],3.95,grey if k==1 else rust)
# Tall and short filter banks tucked behind the transfer building.
for j in range(5):
 x=4927+j*70
 sl(hall,x,-14930,32,63,125,17,4,.95)
 for k in (-1,1):stack(b,x,-14930+k*28,48,21,72+17*((j+1)%3))
 for t in [1,-1]:linepipe(b,[(x,-14930+t*31,70),(x+26,-14930+t*31,70),(x+26,-14836,70),(x+26,-14836,32)],2.55)
for j in [0,1]:
 x=5350+163*j
 sl(umber,x,-14921,32,153,252,39,8,.94)
 sl(red,x,-14921,71,150,247,9,8)
 sl(hall,x,-14921,80,153,252,6,7)
 for k in range(10):
  yy=-15021+k*22
  box(tan,x,yy,86,132,6,2.1)
  box(iron,x-72,yy,41,8,9,26)
 for k in (-1,1):
  box(dark,x+37*k,-15041,32,52,16,30)
  box(iron,x+37*k,-15031,62,55,53,4)
  box(ochre,x+37*k,-15058,62,54,2,2)
bridge(b,(5465,-14910,98),(5876,-14910,91),16,14)
for x in [5860,5960]:
 for j in range(5):sl(iron,x,-14961+46*j,94,73,34,7,3)
 for j in range(8):box(tan,x,-14990+j*31,32,5,8,5)
# Northern dispatch lane and service tower set off the descent axis.
sl(clay,4514,-14354,32,94,138,33,9,.96)
sl(umber,4514,-14354,65,90,131,8,8,.97)
sl(hall,4514,-14354,73,96,138,5,9)
sl(tan,4514,-14370,78,60,81,47,7,.69)
sl(dark,4514,-14370,125,65,71,5,6)
sl(glass,4514,-14370,130,65,71,11,6,1.12)
sl(bone,4514,-14370,141,82,89,6,7,.94)
for i in range(-3,4):
 for sign in [-1,1]:
  box(tan,4514+sign*34,-14370+i*8,130,6,1.5,11)
  box(tan,4514+i*8,-14370+sign*38,130,1.5,5,11)
for i in range(3):
 box(iron,4514+i*7,-14370,147,1.1,1.1,23-i*4)
 b.drum(lit,4514+i*7,-14370,170-i*4,1.25,1.6,8)
# Sunk lanes, perimeter retaining ribs, inspection booths and cargo on the north apron.
for x in range(4640,6030,66):
 if abs(x-4763)<32:continue
 sl(umber,x,-13925,-.4,18,48,32.7,2,.74,0,-9)
 box(hall,x,-13934,32,24,23,3.2)
 box(lit,x,-13925,34,9,5,1.8)
for x in [4617,4880,5370,5850]:
 for y in [-14050,-15151]:
  if x==4617 and y==-15151:continue
  sl(ash,x,y,32,183,111,.37,8)
  sl(umber,x,y,32.36,133,59,13,4,.96)
  sl(tan,x,y,45.36,137,64,3,4)
  for i in range(-3,4):
   box(iron,x+i*17,y+29,32.3,12,3,9)
   box(low,x+i*17,y+31,42,9,2,1.2)
   box(ochre,x+i*17,y+41,32.38,.36,22,.062)
for k in [0,1]:
 y=-14123 if k==0 else -15003
 x=5290 if k==0 else 4645
 L=1410 if k==0 else 333
 box(ash,x,y,32,L,23,.14)
 for j in range(int(L/18)):box(bone,x-L/2+11+j*18,y,32.14,11,.57,.05)
for i in range(8):
 for j in range(4):
  x=5550+i*22;y=-14080+j*16
  sl(iron if i%3==0 else rust,x,y,32,20,13,10,1)
  for sign in [-1,1]:box(umber,x+sign*6,y,32,1.14,13.22,10.25)

# Incorporate two existing crests into the retaining work without modifying terrain.
sl(umber,5064,-14026,31.9,178,131,19,6,.983)
sl(hall,5064,-14026,50.9,180,132,3.4,5)
for x in [5018,5063,5108]:
 b.drum(iron,x,-14023,54.3,20,2,24)
 b.drum(umber,x,-14023,56.3,17,2,24)
 b.drum(tan,x,-14023,58.3,15,6,24,True)
 for k in range(3):
  box(iron,x-7+7*k,-14089,35,4,6,13)
sl(umber,5981,-14285,31.87,142,46,12.8,3)
sl(tan,5981,-14285,44.64,145,47,2.15)
# Connect the reserved approach from the workers' quarter to the flat dispatch lane.
cx=4763
def ramp(y):return .043+32.151*(-13779-y)/188
b.rings(ash,[[(cx-17,y,ramp(y)),(cx+17,y,ramp(y)),(cx+17,y,-.62),(cx-17,y,-.62)] for y in [-13779,-13967]])
box(ash,cx,-14045,32,34,158,.194)
for sign in (-1,1):
 x=cx+sign*16
 b.beam(tan,(x,-13779,.22),(x,-13967,32.61),2.36,1.02)
 for j in range(11):
  yy=-13785-17*j
  box(umber,x,yy,ramp(yy),2.64,2.65,2.21)
  box(lit,x,yy,ramp(yy)+2.19,2.68,2.67,.64)
 for j in range(9):box(ochre,cx+sign*13,-13975-17*j,32.193,.6,10,.07)
for x in [4880,5370,5850]:
 box(ash,x,-15089,32,23,61,.19)
 for j in range(-2,3):
  sl(iron,x+j*29,-15190,32.25,22,8,6.6,.61)
# Packing sheds at the far end of the silo yard and a row of sun baffles along the scarp.
for k in range(3):
 x=4556+k*121
 sl(umber,x,-14894,32,111,124,31,6,.97)
 sl(iron,x,-14894,63,110,121,6,3)
 sl(tan,x,-14894,69,117,127,4,3)
 for j in [-1,1]:
  box(dark,x+j*26,-14955,32,36,7,23)
  box(ochre,x+j*26,-14958,53,41,7,3)
  for r in range(6):box(iron,x+j*26,-14958,34+r*3,35,2,2)
 for j in range(-4,5):box(tan,x+10*j,-14953,63,2.7,4,6)
 for j in range(-3,4):box(iron,x+j*13,-14894,73,6,106,1.4)
 for j in range(5):
  box(ochre,x+(j-2)*23,-14978,32.11,.63,37,.14)
for j in range(18):
 y=-14250-j*44
 sl(umber,4440,y,-1,45,16,34,1,.89)
 box(tan,4440,y,33,49,18,3)
 box(low,4420,y,36,6,7,1.2)
# Join the service court and lift plaza.
box(ash,4474,-14554,32,22,882,.114)
box(ash,4520,-15003,32,117,23,.125)
box(ash,4529,-14123,32,132,23,.107)
for y in [-14200,-14560,-14790]:
 box(ash,4538,y,32,132,22,.15)
 for k in range(6):box(bone,4480+21*k,y,32.15,11,.66,.04)
b.flush()
