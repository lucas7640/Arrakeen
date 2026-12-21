"""Deterministic plans, all dimensions in metres. See Wards123/README.md."""
from math import *
from collections import defaultdict,Counter
from pathlib import Path
from bisect import bisect_right
import sys,random,json,time,hashlib
import numpy as np
W=Path(__file__).resolve().parent/'Wards123'
def read(path):return json.loads((W/path).read_text(encoding='utf-8-sig'))
cfg=read('settings.json');survey=read('survey.json');catalog=read('library.json')
Z=cfg['districts'];cats=cfg['categories']
radii=cfg['radii'];seed=cfg['seed'];feather=cfg['feather']
g=random.Random(seed)
theta=pi/18
def transform(x,y):return x*cos(theta)-y*sin(theta),y*cos(theta)+x*sin(theta)
cx,cy=transform(0,390)
def radius(x,y):return hypot(x-cx,y-cy)
def soft(x):x=min(1,max(0,x));return x*x*(3-2*x)
def gradient(x,y):
 r=radius(x,y)
 # Only the planning bands are radial. Land use and building weights are feathered.
 z=bisect_right(radii,r)
 d=r+145*sin(x/505+y/277)+102*cos(y/677-x/331)
 for k,(v,w) in enumerate(zip(radii,feather)):
  if d<v+w:return z,k,soft(.5+.5*(d-v)/w)
 return z,3,1.
# Small hashed spatial index, oriented rectangle separation on all four axes.
def rect(x,y,w,d,a,pad=0):
 c=cos(a);s=sin(a);w=w*.5+pad;d=d*.5+pad
 return (x,y,w,d,c,s,abs(c)*w+abs(s)*d,abs(s)*w+abs(c)*d)
def hit(a,b):
 x,y,w,d,c,s,rx,ry=a;u,v,h,t,l,f,bx,by=b
 dx=u-x;dy=v-y
 if abs(dx)>=rx+bx or abs(dy)>=ry+by:return False
 r=abs(c*l+s*f);q=abs(s*l-c*f)
 return abs(dx*c+dy*s)<w+r*h+q*t and abs(dy*c-dx*s)<d+q*h+r*t and abs(dx*l+dy*f)<h+r*w+q*d and abs(dy*l-dx*f)<t+q*w+r*d
class Grid:
 def __init__(self):self.grid=defaultdict(list)
 def cells(self,b):
  x,y,_,_,_,_,rx,ry=b
  for i in range(floor((x-rx)/80),floor((x+rx)/80)+1):
   for j in range(floor((y-ry)/80),floor((y+ry)/80)+1):yield (i,j)
 def put(self,b):
  for k in self.cells(b):self.grid[k].append(b)
 def occupied(self,b):
  for k in self.cells(b):
   for a in self.grid.get(k,()):
    if hit(b,a):return True
  return False
def span(p,q,w,margin=0):
 x,y=p;u,v=q;return rect((x+u)/2,(y+v)/2,dist(p,q),w,atan2(v-y,u-x),margin)
res=Grid();roads=Grid();used=Grid()
def ban(u,v,x,y,rot=False,margin=12):
 p=transform((u+x)/2,(v+y)/2) if rot else ((u+x)/2,(v+y)/2)
 res.put(rect(*p,x-u,y-v,theta if rot else 0,margin))
# Local coordinates in the rotated royal precinct. Retain assembly courts and the touchdown corridor.
ban(-506,-244,1742,1014,True)
ban(-515,995,515,1128,True)
ban(844,-860,1426,-162,True)
ban(1070,-1090,1207,-834,True)
ban(-338,1015,-97,1310)
ban(-1160,6905,1160,8400)
ban(-195,-8400,195,-7760)
ban(3795,-5750,6455,-3170)
ban(3788,-3169,5495,-2636)
ban(4460,-7025,5910,-5690)
ban(4320,-15400,6390,-13816)
for x,y in np.load(W/'factory_relief.npy').tolist():res.put(rect(x,y,32,32,0))
for craft in np.load(W/'tracks.npy'):
 for x,y,z in craft[craft[:,2]<115][::2]:res.put(rect(float(x),float(y),94,94,0))
def inside(x,y,pad=0):
 if y<-12000:return 3250+pad<x<5670-pad and -14770+pad<y<-13300-pad
 limit=7960+45*sin(atan2(y,x)*13)+18*sin(x/230.)
 return hypot(x,y)<limit-pad
def fit(b):
 return inside(b[0],b[1],hypot(b[2],b[3])) and not (res.occupied(b) or roads.occupied(b) or used.occupied(b))
# The geometry of a trunk street is never regenerated. Cross streets can intersect it.
paths=[];central=[]
def push(p,w,new=True):
 l=[0.]
 for a,b in zip(p,p[1:]):
  l.append(l[-1]+dist(a,b));roads.put(span(a,b,w,2.9))
 if l[-1]>1:paths.append((p,w,l,new))
for p,w in survey['roads']:push(p,w,False)
def sample(path,s):
 p,w,l,_=path;i=max(0,min(len(p)-2,bisect_right(l,s)-1))
 x,y=p[i];u,v=p[i+1];t=(s-l[i])/max(.001,l[i+1]-l[i])
 return x+(u-x)*t,y+(v-y)*t,atan2(v-y,u-x)
def offset(path,s,side,gap):
 x,y,a=sample(path,s);a+=pi if side<0 else 0
 return x-gap*sin(a),y+gap*cos(a),a
# Rebuild two trading rows, with passages at side roads, as part of the new royal precinct.
for side in [-1,1]:
 for shift,ys in [(36,[-1000,-901,-842,-786,-634,-581,-529,-481,-435,-388,-340]),(47,[-599,-545,-492,-447,-400,-351])]:
  for y in ys:
   if side>0 and y==-634:continue
   x0,y0=transform(side*shift,y)
   a=theta+side*pi/2*(1 if shift==36 and y>=-599 else -1)
   b=rect(x0,y0,34,7,a,.75)
   if not roads.occupied(b) and not res.occupied(b):
    central.append([x0,y0,a,6,5.5]);res.put(b)
def parcel(name,x,y,a,sx,sy,sz,zone=None):
 kind,w,d,h,_=catalog[name];b=rect(x,y,sx*w,sy*d,a,1.8)
 if not fit(b):return False
 used.put(b)
 if zone is None:zone=bisect_right(radii,radius(x,y))
 places.append([zone,name,x,y,a,sx,sy,sz])
 return True
places=[]
for side in [-1,1]:
 for u in (265,330,177,402,114,571,720):
  if parcel('Headquarters',*transform(side*u,-353),theta+pi,1.10 if side<0 else 1.03,1.06,1.08 if side<0 else 1.0):break
assert len(places)==2,places
# Jittered, winding streets. Subdivide the larger irregular cells to create narrow cross lanes.
def branch(p,w,curve=0):
 chain=[]
 def end():
  if len(chain)>=2 and sum(dist(a,b) for a,b in zip(chain,chain[1:]))>=36:push(chain.copy(),w)
  chain.clear()
 for (x,y),(u,v) in zip(p,p[1:]):
  l=hypot(u-x,v-y)
  if l<1:continue
  n=ceil(l/22);prev=(x,y)
  for k in range(1,n+1):
   t=k/n;bend=curve*sin(pi*t)*(.77+.23*cos(pi*t))
   now=(x+(u-x)*t-bend*(v-y),y+(v-y)*t+bend*(u-x))
   if inside(*now,10) and inside(*prev,10) and not res.occupied(span(prev,now,w,3.0)) and not used.occupied(span(prev,now,w,3.0)):
    if not chain:chain.append(prev)
    chain.append(now)
   else:end()
   prev=now
 end()
# Treat secondary commercial streets near the two palace entrances explicitly.
for p in [[(-1600,-310),(-1080,-178),(-536,-247)], [(-1555,-614),(-981,-505),(-536,-455),(-78,-461)],[(65,-522),(478,-541),(799,-553)], [(-1370,1208),(-762,1125),(-509,1157),(-78,1185),(757,1185),(1880,1136),(2490,1215)], [(-805,-820),(-773,-342),(-957,110),(-900,671),(-762,1125)]]:
 branch([transform(*q) for q in p],14)
# Freight satellites occupy the flat apron margins. Stay off the eroded rock and the landing apron.
for path in [[(3420,-13705),(3730,-13661),(4040,-13606),(4440,-13640),(4780,-13664),(5100,-13656)],[(3540,-13500),(3730,-13661),(3910,-13890),(4030,-14145),(4060,-14488)],[(3980,-13430),(4040,-13606),(4180,-13745),(4240,-13994)],[(4700,-13400),(4780,-13664),(4760,-13800)],[(4030,-14145),(4270,-14154)]]:
 branch(path,12)
# Voronoi cells clipped by perpendicular bisectors. No external geometry packages.
centres=[];idx=defaultdict(list)
def addcenter(x,y):
 i=floor(x/630);j=floor(y/630)
 gap=255+245*soft((radius(x,y)-3400)/3800)
 for di in (-1,0,1):
  for dj in (-1,0,1):
   if any(hypot(x-a,y-b)<gap for a,b in idx[i+di,j+dj]):return
 idx[i,j].append((x,y));centres.append((x,y))
for _ in range(36000):
 a=g.random()*tau;r=8780*sqrt(g.random());addcenter(r*cos(a),r*sin(a))
def poly(x,y):
 i=floor(x/630);j=floor(y/630)
 near=sorted((hypot(u-x,v-y),u,v) for k in range(i-2,i+3) for m in range(j-2,j+3) for u,v in idx[k,m] if (x,y)!=(u,v))
 p=[(x-940,y-940),(x+940,y-940),(x+940,y+940),(x-940,y+940)];limit=2200
 for n,(r,u,v) in enumerate(near):
  if r>limit:break
  dx,dy=u-x,v-y;k=(u+x)*dx*.5+(v+y)*dy*.5
  q=[];a,b=p[-1];old=a*dx+b*dy-k
  for c,d in p:
   e=c*dx+d*dy-k
   if (e<=0)!=(old<=0):
    t=old/(old-e);q.append((a+t*(c-a),b+t*(d-b)))
   if e<=0:q.append((c,d))
   old=e;a,b=c,d
  p=q
  if n%5==4:limit=max(hypot(a-x,b-y) for a,b in p)*2+1
 return p
def warp(p):
 x,y=p;return x+46*sin(y/313)+21*sin((x+y)/223),y+59*sin(x/389)+17*sin((y-x)/211)
seen=set();hubs=[];divisions=[]
for x,y in centres:
 if hypot(x,y)>8480:continue
 p=poly(x,y);k=radius(x,y);q=list(map(warp,p))
 for j,pt in enumerate(q):
  other=q[j-1];key=tuple(sorted((tuple(round(c,1) for c in pt),tuple(round(c,1) for c in other))))
  if key in seen:continue
  seen.add(key)
  branch([pt,other],g.choice([9,10,12,13.5,16]),g.uniform(-.085,.085))
  if inside(*pt,110) and not res.occupied(rect(*pt,108,108,0)) and g.random()<.36 and all(dist(pt,old)>(850 if k>5100 else 575) for old in hubs):hubs.append(pt)
 if g.random()<(.9-.57*soft((k-4200)/3000)):
  # A short cut through the cell between opposite boundaries.
  j=max(range(len(q)),key=lambda h:dist(q[h-1],q[h]));s0=(j+len(q)//2)%len(q)
  def mid(j):
   return [(u+v)/2 for u,v in zip(q[j-1],q[j])]
  divisions.append([mid(j),warp((x+g.uniform(-24,24),y+g.uniform(-24,24))),mid(s0)])
for p in divisions:branch(p,g.choice([7,8,10]),g.uniform(-.077,.077))
hubs.extend([(3730,-13661),(4040,-13606),(4780,-13664),(4030,-14145)])
print('Network',len(centres),len(paths),len(hubs),len(central),'market banks',flush=True)

# Keep the street network and non-selected plots fixed on an individual district rebuild.
from argparse import ArgumentParser
args=ArgumentParser();args.add_argument('--district',type=int,choices=range(1,6));args.add_argument('--output',default='plan');args.add_argument('--from-plan',default='plan');opt=args.parse_args()
one=opt.district-1 if opt.district else None
network=[[p,w] for p,w,l,new in paths if new]
if one is not None:
 source=read(opt.from_plan+'.json')
 assert source['network']==json.loads(json.dumps(network)) and source['radii']==radii,'For a different street seed or radii, rebuild all five districts'
 for z,n,x,y,a,sx,sy,sz in source['plots']:
  if z!=one and n!='Headquarters':assert parcel(n,x,y,a,sx,sy,sz,z)
nearby=defaultdict(list)
for u,v in hubs:
 for i in range(floor(u/650)-1,floor(u/650)+2):
  for j in range(floor(v/650)-1,floor(v/650)+2):nearby[i,j].append((u,v))
def context(x,y):
 r=radius(x,y)
 z,k,a=gradient(x,y)
 hill=min((hypot(x-u,y-v) for u,v in nearby[floor(x/650),floor(y/650)]),default=900)
 attraction=soft((475-hill)/355)
 noise=sin(x/218+y/287)*.17+cos(y/126-x/297)*.16+cos(x/569+y/289)*.18+cos(x/447-y/544)*.165
 low=soft((r-3480)/3650)
 gain=cfg['density'][k]*(1-a)+cfg['density'][k+1]*a
 density=gain+(attraction-.46)*low*1.32+noise*(.1+low*.66)
 if y<-12000:density=.42+.47*attraction
 return z,k,a,min(1,max(.018,density)),attraction
def function(x,y,k,t,attract,rng):
 v=cfg['weights']
 weights=[(1-t)*a+t*b for a,b in zip(v[k],v[k+1])]
 # Give plots for public buildings enough area before filling the small leftover lots.
 # Correct for footprint bias (large halls lose more candidate sites than outposts).
 bias=[[1.0,.93,.46,2.67,1.06,1.24],[.93,1.05,.54,1.58,1.27,1.19],[1,.86,.65,1.4,1.07,1.08],[1.01,.82,.77,1.06,1.03,1.02],[1.07,.61,.73,.95,.94,1.04]]
 for j in range(6):weights[j]*=(1-t)*bias[k][j]+t*bias[k+1][j]
 weights[1]*=.90+.36*attract
 if y<-12000:weights=[25,6,5,0,39,25]
 f=max(soft((1700-hypot(x,y-7620))/950),soft((970-hypot(x,y+7890))/740))
 weights[2]+=9*f;weights[4]+=5*f;weights[5]+=9*f
 if hypot(x-4890,y+3660)<1600:
  weights[1]+=3;weights[5]+=10
 return rng.choices(cats,weights)[0]
def choose(kind,style,rng):
 p=rng.random()
 if kind=='Home':
  if style<=1 and p<.32 or style==2 and p<.11 or style==3 and p<.035:return 'Grand'+str(rng.randrange(12,16))
  if p<[.76,.70,.42,.18,.05][style]:return 'Terrace'+str(rng.randrange(8,12))
  if p<[.96,.94,.87,.68,.41][style]:return 'Court'+str(rng.randrange(8))
  return 'Cottage'+str(rng.randrange(8))
 if kind=='Trade':
  if style<2 and p<.23:return rng.choice(['Exchange0','Exchange7','Caravan'])
  return rng.choice(['Bazaar2','Tea3','Merchant1','Merchant4','Bazaar5','Tea6'])
 if kind=='Watch':return 'Watch' if p<(.52 if style<2 else .20 if style<=2 else .075) else 'Outpost'+str(rng.randrange(3))
 if kind=='Public':return rng.choice(['Hall1','Hall3','Square0','Square2'])
 if kind=='Works':return 'Fire' if p<.095 else 'Artisan'+str(rng.randrange(4))
 return 'Water' if p<.118 else 'Store'+str(rng.randrange(4))
def sizes(n,style,rng):
 v=cfg['variation'];k=1.04-.057*style
 if n in ('Watch','Fire','Water','Caravan'):k*=.92
 if n.startswith('Outpost'):k*=.78
 if n.startswith('Cottage'):k*=1.11
 sx=k*(1+v*rng.uniform(-.13,.18));sy=k*(1+v*rng.uniform(-.12,.17));sz=(1.05-.067*style)*(1+v*rng.uniform(-.15,.21))
 return sx,sy,sz
# Reserve gathering places at the road junctions. Use the same collision and setback tests as housing.
centers=[]
base_order=list(range(len(paths)));g.shuffle(base_order);base_order.sort(key=lambda i:-paths[i][1])
ends=defaultdict(list)
for i,(p,w,l,new) in enumerate(paths):
 for s in (0,l[-1]):
  x,y,a=sample(paths[i],s);ends[round(x,1),round(y,1)].append((i,s))
for j,pt in enumerate(hubs):
 x,y=pt;z,k,t,rho,attract=context(x,y)
 if one is not None and z!=one:continue
 rng=random.Random(seed+j+cfg['zone_seed'][z])
 keys=ends[round(x,1),round(y,1)]
 if y<-12000:
  keys=[(i,s) for i,(p,w,l,new) in enumerate(paths) for s in ([0,l[-1]] if p[0][1]<-12000 else []) if dist(pt,sample(paths[i],s)[:2])<145]
 for i,s in keys:
  path=paths[i];name=rng.choice(['Bazaar2','Square0','Caravan','Tea3'] if z<4 else ['Merchant4','Bazaar5','Tea3'])
  _,w,d,h,_=catalog[name];factor=.87 if z<3 else .72
  ok=False
  for v in (65,104,145,186):
   if path[2][-1]<v+12:continue
   for side in [-1,1]:
    u,vv,a=offset(path,v if s==0 else s-v,side,path[1]*.5+d*factor*.5+8)
    if bisect_right(radii,radius(u,vv))==z and parcel(name,u,vv,a,factor,factor,factor,z):
     centers.append([u,vv,name]);ok=True;break
   if ok:break
  if ok:break
# Narrow stepped rows follow curving streets, then deeper plots behind them. A lane always separates rows.
for band in (0,52,99):
 for idx in base_order:
  path=paths[idx];p,w,l,new=path
  if l[-1]<31:continue
  if band and radius(*p[0])>6850 and p[0][1]>-12000:continue
  for side in [-1,1]:
   s=2.5
   rnd=[random.Random(seed+cfg['zone_seed'][j]*1000003+idx*91+side*19+band*17) for j in range(5)]
   while s<l[-1]-18:
    x,y,a=offset(path,s+19,side,w*.5+band+21)
    z,k,t,rho,attract=context(x,y);r=rnd[z]
    if one is not None and one!=z:s+=16;continue
    if band:rho*=max(.06,1-.12*(band/52)-.24*max(0,k+t-2))
    if r.random()>rho:s+=r.uniform(23,67);continue
    style=k+int(r.random()<t)
    kind=function(x,y,k,t,attract,r)
    name=choose(kind,style,r);ok=False
    for trial in range(2):
     if trial:
      if kind=='Home':name='Court'+str(r.randrange(8)) if style<=2 and r.random()<.6 else 'Cottage'+str(r.randrange(8))
      elif kind=='Trade':name='Merchant'+r.choice(['1','4'])
      elif kind=='Public':name='Square2'
      elif kind=='Works':name='Artisan1'
      elif kind=='Utility':name='Store2'
      elif kind=='Watch':name='Outpost2'
     sx,sy,sz=sizes(name,style,r)
     if trial:sx*=.84;sy*=.84
     _,bw,bd,h,_=catalog[name];bw*=sx;bd*=sy
     if s+bw>l[-1]+7:continue
     x,y,a=offset(path,s+bw*.5,side,w*.5+band+bd*.5+r.uniform(6.65,9.58))
     a+=cfg['variation']*r.uniform(-.026,.026)
     if bisect_right(radii,radius(x,y))!=z:continue
     if band>0 and name.startswith(('Grand','Watch','Water','Fire')):continue
     if parcel(name,x,y,a,sx,sy,sz,z):
      s+=bw+r.uniform(4.8,7.2)+max(0,style-2)*r.uniform(.5,4.6);ok=True;break
    if not ok:s+=r.uniform(9.7,16.3)
 print('band',band,len(places),flush=True)
if one is not None:centers.extend(row for row in source['centers'] if bisect_right(radii,radius(*row[:2]))!=one)
# A second independent sweep checks all reserved volumes and buildings, including the headquarters.
bins=Grid();stats=[]
for z in range(5):
 data=[a for a in places if a[0]==z];c=Counter(catalog[a[1]][0] for a in data)
 stats.append([len(data),*[c[name] for name in cats]])
 print(Z[z],len(data),dict(c),[round(c[n]*100/max(1,len(data)),1) for n in cats])
 for _,n,x,y,a,sx,sy,sz in data:
  _,w,d,h,_=catalog[n];b=rect(x,y,w*sx,d*sy,a,1.25)
  assert not (res.occupied(b) or roads.occupied(b) or bins.occupied(b)),(n,x,y)
  bins.put(b)
print('centers',len(centers),'factory',Counter(catalog[row[1]][0] for row in places if row[3]<-12000))
assert all(s[0]>0 for s in stats) and sum(row[1]=='Headquarters' for row in places)==2
assert any(row[3]<-12000 for row in places)
plan={'config':cfg,'radii':radii,'central':central,'plots':places,'centers':centers,'network':network,'stats':stats}
(W/(opt.output+'.json')).write_text(json.dumps(plan,separators=(',',':')))
