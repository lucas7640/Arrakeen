# Visual, fixed industrial forms. All measurements in scene metres.
def shaft(b,x,y,z,w,d,h,major):
 # Battered plinth, deep corner pilasters, vents in the recesses and a square ceramic liner.
 def layer(m,t,dh,k,s=1):
  b.slab(m,x,y,z+t*h,k*w,k*d,dh*h,.079*k*w,s)
 layer(umber,0,.22,1,.84);layer(iron,.212,.034,.868);layer(red,.246,.032,.846)
 layer(iron,.278,.577,.745,.84)
 for axis in range(2):
  u,v=(w,d) if axis==0 else (d,w)
  def pt(xx,yy,t):return (x+xx*u,y+yy*v,z+t*h) if axis==0 else (x+yy*v,y+xx*u,z+t*h)
  for sign in (-1,1):
   for j in (-1,1):
    b.beam(clay if major else umber,pt(j*.29,sign*.35,.264),pt(j*.232,sign*.298,.864),.195*u,.191*v)
   b.beam(umber,pt(0,sign*.361,.275),pt(0,sign*.301,.86),.29*u,.086*v)
   if major:
    b.beam(dark,pt(0,sign*.409,.36),pt(0,sign*.363,.807),.099*u,.024*v)
    for j in range(9):
     t=.38+j*.049;b.beam(tan,pt(-.053,sign*(.457-.104*t),t),pt(.053,sign*(.457-.104*t),t),.020*v,.006*h)
    for j in (-1,1):
     b.beam(umber,pt(j*.405,sign*.32,.025),pt(j*.322,sign*.304,.66),u*.119,v*.16)
    b.beam(rust,pt(0,sign*.383,.747),pt(0,sign*.379,.781),.038*u,.02*v)
 layer(red,.835,.036,.77,.947)
 layer(tan,.871,.019,.746)
 layer(iron,.89,.04,.663)
 layer(coke,.928,.014,.65)
 def ring(k,t):return [(x+i,y+j,z+h*t) for i,j in octagon(w*k,d*k,w*k*.071)]
 b.rings(iron,[ring(.66,.918),ring(.75,.985),ring(.75,1),ring(.489,1),ring(.489,.94)],False)
 b.rings(clay,[ring(.765,.974),ring(.765,1.003),ring(.734,1.003)],False)
 b.rings(ember if major else rust,[ring(.485,.952),ring(.485,.962)],False)
 for j in (-1,1):
  for k in (-1,1):b.box(lit if major else ochre,x+j*.298*w,y+k*.3*d,z+1.003*h,.048*w,.048*d,min(1.25,.021*h))
def cheek(b,x,y,base,top,length,width):
 # Narrow plascement baffles rise on each side, with their open ends facing the yard.
 h=top-base
 b.slab(umber,x,y,base,width,length,h,.14*width,.78,0,-.081*length)
 b.slab(tan,x,y-.081*length,top,width*.93,length*.818,1.3,.125*width)
 for i in (-1,1):
  b.beam(clay,(x+i*width*.44,y+length*.34,base+1),(x+i*width*.34,y+length*.19,top-1),.25*width,.155*length)
  for k in [0,1,2]:
   t=.11+.15*k;b.box(iron,x,y+length*(.5-.19*t),base+h*t,width*.96,1.1,.024*h)
for idx,x in enumerate([3509,3712,3915]):
 b=Kit(stove,'Foundry | Mast and uptake %02d'%(idx+1))
 shaft(b,x,-15669,99,123,103,[290,347,303][idx],True)
 # Three returns end in receipt collars at the north face of the uptake.
 for shift,r,ht,skin in [(0,15,287,rust),(-41,8,215,grey),(41,8,215,grey)]:
  u=x+shift
  duct(b,[(u,-15508,225 if not shift else 164),(u,-15508,ht),(u,-15619,ht)],r,skin)
  b.plate(iron,u,-15628,ht-1.54*r,3.1*r,24,3.08*r,3)
  b.tube(tan,(u,-15618,ht),(u,-15613,ht),1.35*r,n=24)
 for k in (-1,1):cheek(b,x+64*k,-15585,99,302,98,14)
 emit(b)
b=Kit(stove,'Foundry | Recovery chimney bank')
for i in range(4):
 x=4368+i*159
 shaft(b,x,-15681,177,74,68,[127,149][i%2],True)
emit(b)
b=Kit(wind,'Foundry | Recovery pipe fins')
for i in range(5):
 x=4380+i*114
 for k in (-1,1):cheek(b,x+43*k,-15354,32,173,73,11)
emit(b)
b=Kit(stove,'Foundry | Filter vents and satellite shafts')
for x,y,z,r,h in small:
 if x in (5098,5162):continue
 shaft(b,x,y,z+1,2.02*r,1.96*r,h-1,False)
 if y<-14850:
  # Separate supply and exhaust at different sides of each pair. Single short elbow to the bed.
  sign=1 if y>-14930 else -1
  duct(b,[(x+sign*11,y,75),(x+sign*26,y,75),(x+sign*26,y,48)],2.55,rust)
  for k in (-1,1):cheek(b,x+sign*26,y+k*8,49,78,5,8)
emit(b)
b=Kit(wind,'Foundry | Shielded crossover mains')
for k in [-1,1]:
 yy=-15560+k*92
 for x in [4086,4276]:
  b.slab(umber,x,yy,32,47,63,99,4,.85)
  b.slab(tan,x,yy,131,45,59,5,2)
 for j in range(3):
  z=80+j*17;linepipe(b,[(4101,yy,z),(4260,yy,z)],5,grey if j==0 else rust)
 for sg in [-1,1]:
  y=yy+sg*16;b.slab(umber,4181,y,62,153,9,64,1,.964)
  b.box(tan,4181,y,126,151,10,2)
  for x in range(4113,4250,24):
   b.box(iron,x,y,58,5,13,71)
   b.box(ochre,x,y,106,5.45,14,3)
 b.box(iron,4181,yy,59,157,40,5)
 b.slab(clay,4181,yy,32,31,43,27,4,.78)
emit(b)
b=Kit(wind,'Foundry | Six shielded inlet pairs')
for x in range(3440,4261,164):
 for j in (-1,1):
  u=x+j*62
  for k in (-1,1):
   a=u+9.6*k
   b.box(umber,a,-14844,32.21,2.6,224,12)
   b.box(tan,a,-14844,44.21,3,224,1)
   b.beam(umber,(a,-14955,56),(a,-15022,56),3.2,43)
   b.beam(iron,(a,-14955,78),(a,-15022,78),3.8,2.4)
   b.beam(umber,(a,-15022,71),(a,-15195,93),3.2,20)
   b.beam(tan,(a,-15022,81),(a,-15195,103),3.7,2)
   for t in [0,.65,1]:
    if t==.65:t=.72
    y=-15022-173*t;b.slab(iron,a,y,32,4,7,50+t*22,.7)
  b.box(iron,u,-15195,67,21,13,38)
  b.box(tan,u,-15195,105,22,14,1.7)
emit(b)
