import numpy as np,random,math,json,heapq
from math import *
from pathlib import Path
out=Path(__file__).parent
read=lambda p:json.loads((out/p).read_text())
hubs=read('districts.json')['hubs'];a=read('Procession/sites.json');edges=a['edges'];curves=a['curves']
keep=read('Sunward/existing.json');rng=random.Random(3200)
CITY=8046.72
# Eight-metre lookup. Tests use buffered reservations at finer than one cell along each line.
M=2101
mask=np.zeros((M,M),np.uint8)
def disk(x,y,r,bit):
 i,j=round(x/8)+1050,round(y/8)+1050;n=ceil(r/8)
 a,b=np.ogrid[-n:n+1,-n:n+1]
 tile=mask[i-n:i+n+1,j-n:j+n+1]
 tile[(a*a+b*b)<=(r/8)**2]|=bit
def free(x,y,bits=255):
 return hypot(x,y)<CITY-36 and not mask[round(x/8)+1050,round(y/8)+1050]&bits
def rect(x,y,x1,y1):
 mask[round((x-40)/8)+1050:round((x1+40)/8)+1051,round((y-40)/8)+1050:round((y1+40)/8)+1051]|=1
rect(-1730,-5642,2330,-3540);rect(272,-7040,2320,-5520);rect(3410,400,6000,2920)
rect(-128,-8120,128,-7800)
for k,x,y,r in keep:
 if k!=86:disk(x,y,r+38,1)
# Keep the prior detailed terrace samples and reserve their foundations.
detail=[(x,y) for k,x,y,ang in read('land_use.json')['locations'] if k==6 and not(-800<x<1750 and y<-6960)]
for x,y in detail:disk(x,y,99,1)
def samples(p,spacing=13):
 for u,v in zip(p,p[1:]):
  n=ceil(dist(u,v)/spacing)
  for i in range(n):yield tuple(a+(b-a)*i/n for a,b in zip(u,v))
 yield p[-1]
def mark(p,w,bit):
 for x,y in samples(p,17):disk(x,y,w/2+37,bit)
gate=[[0,-8089],[0,-7890],[0,-7680],[81,-7613],[220,-7570],[470,-7528],[748,-7465],[1000,-7392],[1160,-7315],[1251,-7234],[1300,-7150],[1300,-7037]]
for k,x,y,r in keep:
 if k!=86:
  gap=min(dist((x,y),p) for p in samples(gate))-r
  if gap<65:print('Gate risk',k,x,y,gap)
mark(gate,76,2)
# Rank trunks by downstream catchment on the two destination trees.
weights=[0]*len(edges)
for start in range(2,len(hubs)):
 i=start
 for _ in range(len(hubs)):
  if i<2:break
  _,i,e=a['ways'][str(i)];weights[e]+=1
 assert i<2
roads=[];side=[];markets=[]
for j,pts in enumerate(curves):
 w=64 if weights[j]>=16 else 52 if weights[j]>=5 else 41 if weights[j] else 32
 roads.append([pts,w]);mark(pts,w,2)
for p in [[[-520,-5740],[-520,-5637]],[[3300,1610],[3410,1610]]]:
 mark(p,46,2);roads.append([p,46])
for p in hubs:disk(*p,87,2)
def branch(x,y,t,L,k):
 pts=[[x,y]];w=[11,16,23][k];v=rng.uniform(-.43,.43)
 for i in range(1,11):
  ang=t+v*i/10;u=x+cos(ang)*L/10;v0=y+sin(ang)*L/10
  if not free(u,v0,1) or (i>3 and not free(u,v0,2) and not k==2):break
  pts.append([u,v0]);x,y=u,v0
 if len(pts)<4:return
 side.append([pts,w]);mark(pts,w,4)
 if k and len(pts)>6:
  for sign in [-1,1]:branch(x,y,ang+sign*rng.uniform(.46,1.13),L*rng.uniform(.56,.82),k-1)
for i,(x,y) in enumerate(hubs):
 n=rng.randint(3,5)
 for j in range(n):branch(x,y,j*tau/n+i*.73,rng.uniform(170,266),2)
# Small roadside groups, on clear frontage beside existing arteries.
for p,w in [[gate,76]]+sorted(roads,key=lambda r:-r[1]):
 if len(p)<6 or w<41:continue
 for j in ([4,5,6,7,8] if p is gate else [5,11]):
  x,y=p[j];t=atan2(p[j+1][1]-p[j-1][1],p[j+1][0]-p[j-1][0])
  for sign in [-1,1]:
   u=x-sign*(w/2+24)*sin(t);v=y+sign*(w/2+24)*cos(t)
   if not free(u,v,1|4|8):continue
   if any(min(dist((u,v),q) for q in path)<z*.5+38 for path,z in roads if path is not p and dist(path[0],(u,v))<1800):continue
   markets.append([u,v,t+(pi if sign<0 else 0)])
   disk(u,v,75,8)
   if p is not gate:break
# Distinct grain in each ward. The 42 by 34 m courts share four-metre and six-metre lanes.
lots=[];r0=random.Random(829);centres=np.array(hubs)
for i,(x,y) in enumerate(hubs):
 near=centres[np.linalg.norm(centres-[x,y],axis=1)<2250]
 links=[p if j==i else p[::-1] for (j,k),p in zip(edges,curves) if j==i or k==i]
 dx,dy=np.subtract(links[0][3],links[0][0]);rot=atan2(dy,dx)+r0.uniform(-.21,.21)
 C,S=cos(rot),sin(rot)
 radius=r0.uniform(662,887) if i!=83 else 645
 ii,jj=np.mgrid[-18:19,-21:22];ii=ii.ravel();jj=jj.ravel()
 du=ii*46+np.sin(jj*.69+i)*11;dv=jj*40
 xx=x+C*du-S*dv;yy=y+S*du+C*dv
 ang=np.arctan2(dv,du);rr=np.hypot(du,dv)
 good=(rr<radius*(1+.17*np.sin(3*ang+i)+.09*np.cos(5*ang-i)))&(np.hypot(xx,yy)<CITY-34)
 for cx,cy in near:
  span=hypot(cx-x,cy-y)
  if span>0:good &= ((xx-(x+cx)/2)*(cx-x)+(yy-(y+cy)/2)*(cy-y)) < -31*span
 cells={(u,v):(a1,b1) for u,v,a1,b1 in zip(ii[good],jj[good],xx[good],yy[good]) if free(a1,b1)}
 for (u,v),(x1,y1) in cells.items():
  buddies=sum((u+dx,v+dy) in cells for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)])
  if not buddies:continue
  theta=rot+pi*(v%2)
  lots.append([int(i),float(x1),float(y1),float(theta),r0.randrange(8),int(u),int(v)])
from collections import Counter
counts=Counter(q[0] for q in lots)
print('Lots',len(lots),len(counts),'District 83',counts[83],'Markets',len(markets),'forks',len(side),'road weights',Counter(w for p,w in roads))
print('First markets',markets[:5])
lookup={(i,u,v) for i,x,y,t,k,u,v in lots}
test=min((q for q in lots if q[0]==83 and q[6]%2==0 and all((83,q[5]+a,q[6]+b) in lookup for a in [-1,0,1] for b in [-1,0,1])),key=lambda q:dist(q[1:3],(1470,-425)))
print('Test',test)
(out/'Sunward/plan2.json').write_text(json.dumps(dict(hubs=hubs,gate=gate,roads=roads,branches=side,markets=markets,lots=lots,test=test,detail=detail)))

