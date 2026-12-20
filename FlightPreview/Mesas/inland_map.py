from pathlib import Path
import math,random,json
from math import *
from collections import defaultdict
r=random.Random(552);out=Path(__file__).parent
roads=[]
def smooth(a):
 for i in range(3):a=[a[0]]+[tuple(u*(1-t)+v*t for u,v in zip(x,y)) for x,y in zip(a,a[1:]) for t in [.25,.75]]+[a[-1]]
 return a
p=smooth([(0,-7680),(150,-7540),(640,-7360),(1010,-7100),(1080,-6510),(875,-5790),(1270,-5230),(1820,-4920),(2050,-4787)])
roads.append((p,72))
def road(a,w):roads.append((smooth(a),w))
road([p[31],(615,-6210),(-70,-5660),(-364,-5210),(-275,-4580),(222,-4050),(230,-3387.2)],55)
road([(-1880,-3990),(-1050,-4250),(-235,-4500),(435,-4615),(1130,-4455),(1810,-4700),p[-1],(2650,-4910),(3220,-5230)],36)
road([(-1860,-6390),(-965,-6000),(270,-5960),(1100,-6260),(1925,-6560),(3040,-6190)],39)
road([(-1220,-7460),(-780,-6500),(-900,-5480),(-1450,-4450),(-975,-3280),(-1130,-2110),(-990,-1130)],38)
road([(2315,-7450),(1960,-6530),(2420,-5540),(2925,-4900),(3050,-4210),(3140,-3310)],34)
for x,y in [(1585,-3501.5-173*i) for i in range(5)]:road([(x,y),(1430,y),(1200,y+r.uniform(-42,42)),(960,y+(y+3870)*.47),(640,-4220+1.2*(y+3870)),(230,-3950+(y+3850)*.83)],15)
for x,y in [(2515,-3501.5-173*i) for i in range(5)]:road([(x,y),(2630,y),(2850,y+(y+3870)*.26),(3210,y+r.uniform(-73,82))],16)
for a,b in [((-1810,-2360),(-895,-2140)),((-1810,-2940),(-800,-2760)),((-1680,-5120),(-358,-5060)),((680,-5800),(2620,-5400)),((-1115,-6800),(580,-7050))]:
 road([a,((a[0]+b[0])/2,(a[1]+b[1])/2+225),b],25)
plan=json.loads((out/'Sunward/plan2.json').read_text())
def inside(x,y):return -1810<x<3190 and -7400<y<-1150
# Reconnect severed primary roads to a ring around the new centre.
rim=[(-1730,-7220),(-1730,-1250),(3110,-1250),(3110,-7220)]
for i,(a,b) in enumerate(zip(rim,rim[1:]+rim[:1])):
 if i==3:continue
 roads.append(([a,b],29))
for pts,w in plan['roads']:
 for a,b in zip(pts,pts[1:]):
  if inside(*a)==inside(*b):continue
  x,y=b if inside(*a) else a
  targets=[(-1730,max(-7220,min(-1250,y))),(3110,max(-7220,min(-1250,y))),(min(3110,max(-1730,x)),-1250),(min(3110,max(-1730,x)),-7220)]
  t=min(targets,key=lambda u:dist(u,(x,y)))
  road([(x,y),t],w)
roads.append(([(-1730,-7220),(3110,-7220)],29))
# Reserve a variable width for each street, plus the service courts.
occ=defaultdict(list)
def nearby(x,y):
 for i in range(int(x//64)-1,int(x//64)+2):
  for j in range(int(y//64)-1,int(y//64)+2):yield from occ[i,j]
def add(x,y,z):occ[int(x//64),int(y//64)].append((x,y,z))
for pts,w in roads:
 for a,b in zip(pts,pts[1:]):
  n=max(1,ceil(dist(a,b)/12))
  for j in range(n+1):add(a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n,w/2+2)
def usable(x,y):
 return -1700<x<3070 and -7150<y<-1340 and not(-850<x<3120 and y>-3425) and not(1530<x<2570 and -4470<y<-3310) and not(1945<x<2145 and -4830<y<-4400) and hypot(x,y)<7995
markets=[]
for pts,w in roads[:6]:
 for i in range(3,len(pts)-1,3):
  a,b=pts[i-1],pts[i+1];t=atan2(b[1]-a[1],b[0]-a[0])
  for sign in [-1,1]:
   x=pts[i][0]-sin(t)*sign*(w/2+34);y=pts[i][1]+cos(t)*sign*(w/2+34)
   if usable(x,y) and all((x-u)**2+(y-v)**2>(25+d)**2 for u,v,d in nearby(x,y)):
    markets.append((x,y,t+(pi if sign<0 else 0)));add(x,y,26)
# Fit short, turning rows by oriented rectangle separation. No equal-pitch district grids.
lots=[];cells=defaultdict(list)
def place(x,y,t):
 if not usable(x,y) or any((x-u)**2+(y-v)**2<(27.2+d)**2 for u,v,d in nearby(x,y)):return False
 c,s=cos(t),sin(t)
 for i in range(int(x//64)-1,int(x//64)+2):
  for j in range(int(y//64)-1,int(y//64)+2):
   for u,v,C,S in cells[i,j]:
    a=x-u;b=y-v
    if a*a+b*b>=3450:continue
    co=abs(c*C+s*S);si=abs(c*S-s*C)
    if max(abs(a*c+b*s),abs(a*C+b*S))<22.2*(1+co)+18.2*si and max(abs(a*s-b*c),abs(a*S-b*C))<18.2*(1+co)+22.2*si:return False
 cells[int(x//64),int(y//64)].append((x,y,c,s));lots.append((x,y,t,r.randrange(8)));return True
for pts,w in roads:
 for a,b in zip(pts,pts[1:]):
  t=atan2(b[1]-a[1],b[0]-a[0])
  for sign in [-1,1]:
   for d in [w/2+32,w/2+74,w/2+119]:
    n=max(1,ceil(dist(a,b)/47))
    for j in range(n):place(a[0]+(b[0]-a[0])*j/n-sign*d*sin(t),a[1]+(b[1]-a[1])*j/n+sign*d*cos(t),t+(pi if sign<0 else 0))
for j in range(115000):
 x=r.uniform(-1700,3070);y=r.uniform(-7150,-1340);t=.54*sin(x/237+y/654)+.62*cos(y/231)+r.uniform(-.25,.25)+r.choice([0,pi])
 if place(x,y,t):
  for i in range(r.randrange(2,8)):
   x+=49*cos(t);y+=49*sin(t);t+=r.uniform(-.14,.14)
   if not place(x,y,t):break
print('Courts',len(lots),'markets',len(markets),'roads',len(roads),'gate',sum(dist(a,b) for a,b in zip(p,p[1:])))
(out/'Inland/layout.json').write_text(json.dumps(dict(lots=lots,roads=roads,markets=markets)))

