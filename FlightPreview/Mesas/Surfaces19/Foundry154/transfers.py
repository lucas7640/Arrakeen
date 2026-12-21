# Straight heavy enclosed galleries with a clear change of direction only inside transfer houses.
spans=[];zones=[];ports={}
def node(label,x,y,z,base,w=48):
 assert label not in ports
 b=Kit(exchange,'Transfer | '+label,x,y,z)
 gap=z-base-18
 if gap>0:
  b.slab(umber,0,0,base-z,w*.72,w*.72,gap,4,.83)
  for k in [-1,1]:
   b.box(iron,k*w*.31,0,base-z,w*.14,w*.68,gap)
   b.box(dark,0,k*w*.315,base-z,w*.32,4,gap)
   if gap>24:
    for j in range(3):b.box(tan,0,k*w*.37,-24-j*4,w*.34,2,1.5)
 b.slab(iron,0,0,-18,w-3,w-3,5,4,1.06)
 b.slab(clay,0,0,-13,w,w,23,3)
 b.slab(dark,0,0,10,w+.6,w+.6,4.2,3)
 b.slab(tan,0,0,14.2,w+3,w+3,3.5,4)
 b.slab(umber,0,0,17.7,w-5,w-5,3,3,.89)
 for k in [-1,1]:
  for j in [-1,1]:
   b.box(iron,k*(w*.5-4),j*(w*.5-4),-12,6,6,26)
   b.box(ember,k*(w*.5-4),j*(w*.5-4),17.7,2,2,1.56)
 for j in range(-3,4):b.box(iron,j*3.2,0,20.7,2.4,w*.47,1.1)
 ports[label]=(x,y,z,w*.5);emit(b)
def span(A,B,w=29):
 x,y,z,r=ports[A];u,v,a,t=ports[B]
 assert a==z and (x==u or y==v)
 ang=atan2(v-y,u-x);length=hypot(u-x,v-y)-r-t
 assert length>0
 n=max(1,round(length/21))
 label=A+' to '+B
 b=Kit(galleries,'Gallery | '+label,x+r*cos(ang),y+r*sin(ang),z,ang)
 b.box(iron,length/2,0,-12,length,w,5)
 b.box(dark,length/2,0,-7,length,w-4,15)
 b.box(tan,length/2,0,8,length,w+1,3)
 for j in (-1,1):
  yside=j*(w/2-.4)
  b.box(umber,length/2,yside,-8,length,3,4)
  b.box(rust,length/2,yside,4,length,2.2,2.5)
  b.box(iron,length/2,yside,6.5,length,3.2,2.5)
  for i in range(n):
   dx=length/n;p=i*dx;f=p+dx
   b.box(clay,p+dx/2,j*w*.232,11,dx-.45,w*.45,1.6)
   b.box(iron,p+1,yside,-10,2.22,3.3,20)
   b.beam(tan,(p+1.5,yside,-6 if i%2 else 7),(f-1.1,yside,7 if i%2 else -6),2.62,2.55)
   if i%2==0:b.box(low,p+.5*dx,yside*1.069,-9,.49*dx,1.1,1.33)
   b.box(umber,p+dx/2,j*w*.382,-13,dx,4,1)
 for i in [0,length-4]:
  b.box(iron,i+2,0,11,4,w+3.5,2.8)
  for j in [-1,1]:b.box(iron,i+2,j*w*.5,-12,4,4,24)
 ob=emit(b);spans.append(ob)
 zones.append([label,verts(ob).min(0).tolist(),verts(ob).max(0).tolist()])
# West receiving comb. The narrow piers fit between the existing tank pairs.
for i,x in enumerate(range(3440,4261,164)):
 label='W'+str(i+1);node(label,x,-15195,137,75,37)
 if i:span('W'+str(i),label,31)
 if i in [1,3,5]:
  end='S'+str(i+1);node(end,x,-15348,137,62 if i!=5 else 32,38);span(label,end,26)
# Deck to heat recovery and a relay to the old north packing shed.
node('Kiln',4070,-15550,192,55)
node('Heat',4243,-15550,192,32)
span('Kiln','Heat',32)
node('Forebay',4677,-15282,137,32)
node('Switch',4677,-15192,137,32)
node('Packing',4677,-14894,137,74)
span('Forebay','Switch')
node('Crossing',4677,-15026,137,32)
span('Switch','Crossing');span('Crossing','Packing')
# Raised eastern rack. Sixteen metres or more above the highest curved silo returns.
node('E1',4680,-14733,167,149)
node('E2',4849,-14733,167,149)
node('E3',4952,-14733,167,54,42)
node('Main',5130,-14733,167,133,77)
for i,x in enumerate([4680,4849]):
 a='Lift '+str(i+1);node(a,x,-14614,167,55,48);span(a,'E'+str(i+1),31)
 b=Kit(exchange,'Transfer | Corbel '+str(i+1))
 for sg in [-1,1]:
  b.beam(iron,(x+sg*13,-14627,87),(x+sg*13,-14713,150),4.6,5)
  b.beam(tan,(x+sg*13,-14627,110),(x+sg*13,-14683,154),3.5,4)
 emit(b)
for pair in [('E1','E2'),('E2','E3'),('E3','Main')]:span(*pair,32)
node('Turn',5530,-14733,167,32,58)
node('Dispatch',5800,-14733,167,32)
node('Export',5800,-14899,167,94)
node('South berth',5530,-14594,167,32)
node('Mill west',5192,-14463,167,96)
node('Mill east',5868,-14463,167,96)
node('Northwest',5192,-14315,167,96)
node('Northeast',5868,-14315,167,96)
node('Intake',5130,-14582,167,32)
node('Offset',5192,-14582,167,32)
for pair in [('Main','Turn'),('Turn','Dispatch'),('Dispatch','Export'),('Turn','South berth'),('Main','Intake'),('Intake','Offset'),('Offset','Mill west')]:span(*pair)
for k in [-1,1]:
 for j in [-1,1]:
  key=('Mill west' if k<0 else 'Mill east') if j<0 else ('Northwest' if k<0 else 'Northeast')
  tag=key+' seat';node(tag,5530+119*k,-14389+74*j,167,149,40);span(tag,key,28)
# Short inlets at the machinery, separate from the belt housings.
b=Kit(exchange,'Transfer | Headwall receivers')
for k in [-1,1]:
 for j in [-1,1]:
  b.box(iron,5530+k*90,-14389+j*74,154,30,29,25)
  b.box(tan,5530+k*91,-14389+j*74,179,28,33,2)
b.box(iron,5530,-14548,156,26,46,22)
b.box(tan,5530,-14548,178,28,46,2)
emit(b)
