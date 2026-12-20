from pathlib import Path
import math,random,json
from math import *
from collections import defaultdict
r=random.Random(552);out=Path(__file__).parent
roads=[]
def smooth(a):
 for i in range(3):a=[a[0]]+[tuple(u*(1-t)+v*t for u,v in zip(x,y)) for x,y in zip(a,a[1:]) for t in [.25,.75]]+[a[-1]]
 return a
C=cos(radians(10));S=sin(radians(10))
def xy(u,v):return C*u-S*v,S*u+C*v
def uv(x,y):return C*x+S*y,-S*x+C*y
# Temple, Keep, customs, west and north approaches
p=smooth([(2050,-4787),(2190,-4240),(1720,-3560),(1905,-3015),xy(1896.75,-2540),xy(1896.75,-2467)])
roads.append((p,78))
def road(a,w):roads.append((smooth(a),w))
road([(230,-3387.2),(-266,-2980),(-306,-2470),(105,-1770),xy(76.75,-1245),xy(76.75,-1067.2)],56)
road([(3410,1610),(3235,1610),(3170,1210),(3200,315),(3220,-810),(3030,-1710),xy(1896.75,-2467)],62)
road([xy(76.75,-1200),(-730,-1745),(-1620,-1930),(-2150,-1280),(-2330,-320)],47)
road([(-1450,-1840),(-1535,-820),(-1420,760),(-990,1610),(115,1910),(972,2350)],49)
road([(-2190,1500),(-1670,1210),(-1210,1520),(0,1880),(1590,2000),(2280,1720),(3235,1610)],31)
road([(-1850,-3470),(-450,-2900),(690,-3150),(1660,-3540),(3200,-2690)],32)
road([xy(76.75,-1245),xy(600,-1440),xy(980,-2170),xy(1670,-2580),xy(1896.75,-2467)],42)
for i in range(5):
 for sign in [-1,1]:
  v=-1181-173*i
  road([xy(1896.75+sign*464,v),xy(1896.75+sign*600,v),xy(1896.75+sign*810,v+18*(i-1)),xy(1896.75+sign*1000,v+58*(i-2))],14)
for j in range(6):
 path=roads[j][0]
 for i in range(6,len(path)-6,7):
  x,y=path[i];u,v=path[i+1];a=atan2(v-y,u-x)+r.choice([-1,1])*1.05
  for angle in [a-.21,a+.21]:
   pts=[(x,y),(x+106*cos(a),y+106*sin(a)),(x+288*cos(angle),y+288*sin(angle))]
   if all(not(-1000<uv(*q)[0]<2910 and -1090<uv(*q)[1]<1060) and q[0]<3340 for q in pts):road(pts,17)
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
 u,v=uv(x,y)
 ok=(-1710<x<3050 and -3290<y<-1130) or (-1920<x<3190 and -1120<=y<1990)
 return ok and not (-1075<u<2950 and -1110<v<1050) and not(1370<u<2420 and -2135<v<-950) and not (1790<u<2010 and -2510<v<-2020)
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
for j in range(118000):
 x=r.uniform(-1920,3190);y=r.uniform(-3290,1990);t=.54*sin(x/237+y/654)+.62*cos(y/231)+r.uniform(-.25,.25)+r.choice([0,pi])
 if place(x,y,t):
  for i in range(r.randrange(2,8)):
   x+=49*cos(t);y+=49*sin(t);t+=r.uniform(-.14,.14)
   if not place(x,y,t):break
print('Courts',len(lots),'markets',len(markets),'roads',len(roads),'gate',sum(dist(a,b) for a,b in zip(p,p[1:])))
(out/'Crown/layout.json').write_text(json.dumps(dict(lots=lots,roads=roads,markets=markets)))

