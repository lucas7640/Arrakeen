portRoot=group('50 | Guild trade harbour')
pads=group('51 | Four landing aprons',portRoot);trade=group('52 | Customs and freight',portRoot);ships=group('53 | Guild carriers',portRoot);arrivals=group('54 | Immigrant arrivals',portRoot)
b=Batch(pads,'Flight pavement');b.box(umber,4705,1660,-.07,2590,2520,.39)
b.box(blue,4740,1660,.32,2010,2350,.42)
for i,(x,y) in enumerate([(4250,1070),(5260,1070),(4250,2240),(5260,2240)]):
 b.drum(black,x,y,.74,450,1,80)
 for k,w,m in [(438,8,road),(391,29,blue),(323,5,lit),(290,9,ivory),(231,7,road),(82,6,bronze)]:b.tor(m,x,y,1.79,k,w,96)
 for j in range(36):
  a=j*tau/36;b.box(cyan if j%3==0 else road,x+416*cos(a),y+416*sin(a),1.78,31,5,1,a)
 for j in range(8):
  a=j*tau/8;b.box(clay,x+364*cos(a),y+364*sin(a),1.74,35,37,4,a)
 if i not in (0,3):continue
 c=Batch(ships,'Guild | '+str(i))
 def shipprofile(name,m,X,z,W,H,L):
  rings=[]
  for v,d in [(-1,.18),(-.94,.55),(-.77,.85),(-.4,1),(.56,1),(.88,.89),(1,.74)]:
   rings.append([(x+X+W*d*cos(a*tau/20),y+v*L,z-H*d*sin(a*tau/20)) for a in range(20)])
  c.rings(m,rings)
 shipprofile('core',ivory if i else clay,0,67,122,57,324)
 for a in [-1,1]:
  shipprofile('outrigger',blue,a*148,49,55,44,245)
  for j in range(12):
   c.box(bronze,x+a*147,y+(j-6)*32,83,86,12,9)
   c.box(cyan,x+a*189,y+(j-6)*32,58,12,21,7)
  for j in range(4):c.box(black,x+a*85,y+(j-1.5)*111,1.74,42,74,43)
  c.box(black,x+a*57,y,113,15,328,8)
 c.box(bronze,x,y+45,118,71,344,19);c.box(blue,x,y-133,121,96,48,22)
 c.box(cyan,x,y-158,131,77,3,4)
 c.flush()
b.flush()
b=Batch(trade,'Trade exchanges')
for x in [3765,4755,5720]:b.box(road,x,1655,.74,21,2380,.05)
for y in [1548,1765]:b.box(road,4740,y,.75,2020,18,.05)
for j in range(12):
 x=3870+j*158
 b.box(ivory,x,1640,.74,94,119,22);b.box(rose,x,1640,22.74,79,101,8)
 for k in range(3):b.box(lit,x,1580,5+5*k,77,2,1)
for j in range(8):
 for k in range(10):
  for x in [3495,5810]:
   b.box([rose,ivory,clay,blue][(j+k)%4],x+19*k,545+j*83,.32,14,66,7+5*(k%3))
for j in range(5):
 b.box(ivory,3550,1980+j*182,.32,223,115,28)
 b.box(rose,3550,1980+j*182,28,163,78,11)
for x,y in [(3690,1510),(3690,1760),(5750,1720)]:
 b.drum(rose,x,y,.32,29,116,16);b.drum(blue,x,y,116,53,17);b.drum(ivory,x,y,133,58,6);b.drum(cyan,x,y,139,4,13)
b.box(ivory,3530,1610,.32,240,383,.19)
b.box(road,3355,1610,.19,110,26,.18)
for a in [-1,1]:
 for j in range(9):
  x=3425+23*j;y=1610+a*122
  b.box(blue,x,y,.51,3,3,12);b.box([bronze,rose][j%2],x,y,12.5,22,27,1)
  b.box(lit,x,y,10,16,2,1)
b.flush()
b=Batch(arrivals,'Families and baggage')
for j in range(24):
 x=3440+25*(j%8);y=1498+69*(j//8);people(x,y,.51,13,5,b)
 for k in range(4):b.box(clay,x-5+k*1.2,y+6,.51,.87,.64,.82)
b.flush()
anchors=group('60 | Integration anchors')
for label,x,y,z,w,d in [('East court',2185,-6120,.39,110,44),('West court',407,-6120,.39,108,40),('Customs north',3530,1694,.51,172,36),('Freight plaza',3550,1340,.32,180,72)]:
 a=obj(anchors,'Anchor | '+label);a.location=pos(x,y,z);a['usable metres']=[w,d];a.empty_display_size=2

