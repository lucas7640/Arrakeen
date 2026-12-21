
def gy(x):return 8240+(x+1930)*120/3070
runs=[(False,[(-3850,-8580),(-2470,-8330),(-1150,-8170),(-91,-8059)]),(False,[(91,-8059),(1980,-8150),(4290,-8360),(6000,-8170),(7490,-8200)]),(True,[(-5070,9600),(-3960,8510),(-1930,8240),(-105,gy(-105))]),(True,[(105,gy(105)),(1140,8360),(3240,8610)])]
for northern,path in runs:
 H=157 if northern else 139
 for (x,y),(x1,y1) in zip(path,path[1:]):
  L=hypot(x1-x,y1-y);a=atan2(y1-y,x1-x)
  b=Kit(wall,('North' if northern else 'South')+' • stepped cornice',x,y,0,a)
  n=max(1,round(L/175))
  for q in (-1,1):
   for z,h,t,m in [(20,8,32,clay),(28,2,31,umber),(H-33,13,28,umber),(H-22,6,31,bone),(H-15,3,29,clay),(H-7,2,29,brass)]:
    b.box(m,L*.5,q*(t-2),z,L,4.5,h)
   for j in range(n):
    u=(j+.5)*L/n
    if abs(x+u*cos(a))<200:continue
    for k in range(-5,6):
     t=u+k*L/n*.066
     b.box(dark,t,q*28.14,H-31,L/n*.051,1.5,6.8)
     if k%5==0:b.box(low,t,q*28.95,H-29,2.2,.25,3)
    for sign in (-1,1):
     t=u+sign*L/n*.314
     b.slab(hall,t,q*32,2,12,18,H-35,1,.58,0,-4*q)
    for k in range(3):b.box(umber,u,q*27,32+20*k,L/n*.64,.44,.98)
    if j%3==1:
     b.slab(clay,u,q*33,0,43,44,H-26,4,.61,0,-5*q)
     b.slab(bone,u,q*32,H-26,31,30,7,2,.94)
     b.box(umber,u,q*42,H-64,12,13,38)
     b.box(brass,u,q*49,H-60,2.2,2,28)
    else:
     for k in (-1,0,1):b.box(umber,u+k*7,q*27.3,H-51,3.2,1,16)
  b.flush()
for north,y in [(False,-8059),(True,gy(0))]:
 z=141 if north else 165
 # Continuous roof across both historic piers. Contact with both the old lintel and the shaft.
 b=Kit(gates,('North' if north else 'South')+' • upper gate',0,y)
 b.slab(umber,0,0,z-3,346,77,15,6,.997)
 b.slab(clay,0,0,z+12,337,74,18,4,.94)
 b.slab(bone,0,0,z+30,326,82,5,7,.98)
 b.slab(umber,0,0,z+35,312,74,2,4)
 for q in (-1,1):
  b.box(dark,0,q*38,z+17,184,10,9)
  for i in range(-10,11):
   b.box(tan,i*8.7,41*q,z+17,2.3,5.1,10)
   if i%3==0:b.box(low,i*8.7+4,43*q,z+19,3,.3,1.22)
  b.box(brass,0,q*42,z+25,196,5,1.6)
 b.slab(hall,0,0,z+36,159,56,8,7,.91)
 for sign in (-1,1):
  x=sign*128
  b.slab(hall,x,0,z+28,103,89,17,8,.85)
  b.slab(bone,x,0,z+45,96,87,4,6,.96)
  b.slab(umber,x,0,z+49,78,68,4,5)
  for j in [-1,1]:
   ven=76 if north else 45
   b.slab(clay,sign*184,j*(ven-7),-1,76,89,z+7,7,.65,-10*sign,-j*15)
   b.slab(bone,sign*174,j*(ven-22),z+6,54,61,7,7)
   b.slab(umber,sign*219,0,-1,51,156,z-21,6,.72,-sign*13)
   b.slab(bone,sign*206,0,z-22,47,130,7,6)
   b.slab(umber,x,j*(ven-14),1,55,50,z+19,5,.9)
   b.box(green,x,j*(ven+11),29,38,4,z-21)
   b.box(maroon,x,j*(ven+13),29,30,2.4,6)
   for k in (-1,1):b.box(brass,x+17*k,j*(ven+13),29,1.7,2,z-21)
   b.emblem(x,j*(ven+15),z-41,14)
   b.box(brass,x,j*(ven+14),58,2.6,2,z-99)
   for k in [-1,1]:b.box(bone,x+k*25,j*(ven+9),0,7,10,z+18)
   b.box(lit,x-28*sign,j*(ven+15),13,2.8,2.8,z-46)
   b.box(bone,x,j*(ven+5),z+13,64,36,6)
   b.box(umber,x,j*(ven+7),z+12,58,33,2)
   for u in range(-2,3):
    b.box(umber,x+u*10,j*43,z+30,5,7,12)
  b.slab(clay,sign*90,0,0,35,115 if not north else 166,z-4,4,.81)
  b.slab(bone,sign*90,0,z-5,39,110 if not north else 159,7,5)
  for j in (-1,1):
   b.box(lit,sign*81,j*(81 if north else 57),25,2,6,z-43)
   b.box(umber,sign*91,j*(81 if north else 57),2,9,12,z-14)
 # Banded soffit and crest over the opening. The north door remains sealed.
 for j in (-1,1):
  B=113 if north else 148
  b.plate(umber,0,j*35,B,153,19,z+12-B,4)
  for i in range(-6,7):
   b.box(tan,10.65*i,j*45,B+1,4,3.8,z+10-B)
  b.box(brass,0,j*46,B+2,150,4,2.5)
  b.plate(green,0,j*48,B-4,42,7,z+18-B,6)
  b.emblem(0,j*52,B+12,16)
  b.box(lit,0,j*44,B-1,151,3,1.2)
 b.flush()
