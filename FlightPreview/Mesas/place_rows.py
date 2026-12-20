from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
def group(*a):return None
def mat(*a):return None
class NullBatch:
 def __init__(self,*a):self.b=defaultdict(lambda:([],[]))
 def __getattr__(self,n):return lambda *a,**k:None
for key,label in [('ivory','Ivory'),('rose','Red plaster'),('clay','Ochre'),('umber','Umber'),('bronze','Bronze'),('black','Basalt'),('blue','Slate'),('lit','Amber lamps'),('cyan','Port beacons'),('road','Promenade'),('jade','Fremen green'),('cedar','Cedar'),('gilt','Gold inlay')]:globals()[key]=D.materials['Basin | '+label]
Batch=NullBatch
source=(out/'city.py').read_text(encoding='utf-8-sig')
scope={**globals(),'Batch':NullBatch,'hg':0,'local':0,'hub':0,'glow':0,'res':0}
curves=[];scope["curves"]=curves
source=source.replace("for i,j in edges:trail(curve(points[i],points[j],r.uniform(-.21,.21)),23,True)","for i,j in edges:\n pts0=curve(points[i],points[j],r.uniform(-.21,.21));curves.append(pts0);trail(pts0,23,True)")
exec('r=random.Random(228)\n'+source[source.index('blocks='):source.index('allocation=')],scope)
assert scope['count']==21168 and np.allclose(scope['points'],json.loads((out/'districts.json').read_text())['hubs'])
inside=scope['inside'];occ=scope['occ'];street=scope['street'];groups=scope['groups']
rng=random.Random(618);master=group('80 | Living city')
stoneware=mat('Sun-dried earth',(.522,.242,.145));linen=mat('Lime wash',(.83,.596,.405));terracotta=mat('Kiln plaster',(.353,.12,.063));gold=mat('Canopy saffron',(.91,.363,.055))
for x,y,d in groups:occ[int(x//70),int(y//70)].append((x,y,60))
def clear(x,y,r):
 if not inside(x,y,r+20):return False
 if abs(x)<141+r and y<-7400:return False
 I=int(x//70);J=int(y//70)
 if any((x-u)**2+(y-w)**2<(radius+r+4)**2 for i in range(I-2,I+3) for j in range(J-2,J+3) for u,w,radius in occ[i,j]):return False
 I=int(x//96);J=int(y//96)
 return not any((x-u)**2+(y-w)**2<(radius+r+4)**2 for i in range(I-2,I+3) for j in range(J-2,J+3) for u,w,radius in street.get((i,j),[]))
def add(x,y,r):occ[int(x//70),int(y//70)].append((x,y,r))
def pt(x,y,a,u,v):return x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v
class Site:
 def __init__(self,b,x,y,a):self.b=b;self.x=x;self.y=y;self.a=a
 def box(self,m,u,v,z,w,d,h):
  self.b.box(m,*pt(self.x,self.y,self.a,u,v),z,w,d,h,self.a)
 def drum(self,m,u,v,z,w,h,n=12,cap=False):
  self.b.drum(m,*pt(self.x,self.y,self.a,u,v),z,w,h,n,cap)
def civic(p,k):
 p.box(umber,0,0,-.06,124,100,.28)
 if k==0:
  p.box(rose,0,0,.22,119,96,.25)
  for a in (-1,1):
   for j in range(9):
    x=-48+12*j;col=[gold,rose,jade,ivory,clay][(j+a)%5]
    p.box(cedar,x,31*a,.47,11.6,17,7.1)
    p.box(col,x,25*a,7.57,11.86,27,1.04)
    p.box(lit,x,a*11.5,7.38,10,.6,.47)
    p.box(bronze,x,a*14,.47,.47,.47,7.1)
    p.box(clay,x,a*18,.47,8,2.1,1.35)
  for a in (-1,1):p.drum(ivory,a*55,0,.47,3,19);p.drum(lit,a*55,0,19,4,.74)
 if k==1:
  for j in [-1,0,1]:
   p.box(blue,j*37,5,.22,33,70,13);p.box(terracotta,j*37,3,13.22,31,62,5)
   for l in (-1,1):p.box(bronze,j*37+8*l,3,18.22,5,55,1)
   p.box(black,j*37,-30,.22,22,1,9)
   p.box(lit,j*37,-31,9.18,20,.57,.46)
 if k==2:
  p.box(ivory,0,11,.22,108,57,18);p.drum(rose,0,7,18.22,25,9);p.drum(ivory,0,7,27.22,24,15,20,True)
  for j in range(-4,5):p.box(rose,11*j,-26,.22,4,6,13)
  p.box(terracotta,0,-26,13.22,100,9,2.3)
 if k==3:
  for j in (-1,1):
   p.drum(blue,j*27,5,.22,23,21,16);p.drum(bronze,j*27,5,21.22,24,2,16);p.drum(blue,j*27,5,23.22,22,6,16,True)
   p.box(cyan,27*j,-19,12,21,.65,.54)
 if k==4:
  p.box(linen,0,0,.22,110,85,.4)
  for j in (-1,1):
   p.box(rose,j*41,0,.62,21,78,9)
   p.box(jade,j*39,0,9.62,25,80,.8)
  p.drum(gilt,0,0,.62,14,2)
  p.drum(blue,0,0,2.62,7,19);p.drum(lit,0,0,21.62,7,1)
def houses(p,n,detail=False):
 # Joined dwellings share a street-level terrace and stepped retaining courses.
 w=n*16
 p.box(terracotta,0,0,-.07,w+5,35,1.57)
 p.box(linen,0,1,1.5,w+3,30,1.55)
 p.box(stoneware,0,5,3.05,w+1,21,2.4)
 for j in range(n):
  u=16*(j-(n-1)/2);h=rng.choice([8,10,11,12.5,15]);m=rng.choice([rose,clay,linen,stoneware])
  p.box(m,u,4,5.45,16,18,h)
  p.box(black,u,-5.07,5.45,2.55,.34,3.7)
  p.box(linen,u,4,5.45+h,15.8,18.7,.52)
  if j%3!=2:p.box(rng.choice([ivory,stoneware,clay]),u,6,h+5.97,12.2,11,4.8)
  if detail:
   p.box(bronze,u,-5.5,9.24,5,2,.34)
   for sign in (-1,1):
    p.box(blue,u+sign*4.7,-5.1,8.3,3.3,.28,1.55)
    p.box(lit,u+sign*4.7,-5.26,9.73,3.1,.21,.2)
   p.box(terracotta,u,-4.6,h+6,14,.48,.63)
   p.box(jade,u,9,h+10.76 if j%3!=2 else h+6,10,4,.31)
   for l in range(13):p.box(ivory,u,-10.02+l*.36,3.05,4.6,.365,(l+1)*2.4/13)
 # Open forecourt with two short shaded side galleries. Keep the center accessible.
 for end in (-1,1):
  p.box(clay,end*(w/2-2),-10,3.05,4,9,3.2)
  p.box(linen,end*(w/2-2),-10,6.25,5,10,.48)
 if detail:
  for l in range(17):p.box(clay,0,-20+l*.36,0,10,.37,(l+1)*3.05/17)
 else:p.box(clay,0,-15,.05,8,6,2.04)
names=['Market streets','Workshops and depots','Civic halls','Water storage','Public squares']
layers=[group('8'+str(i+1)+' | '+name,master) for i,name in enumerate(names)]
district=group('86 | Connected terrace homes',master)
sites=[];counters=[0]*5;blocks=0;homes=0
# Favor edges of districts. Fit local uses before smaller residential parcels.
for passNo in range(2):
 for idx,(x,y,w) in enumerate(groups):
  for j in range(56):
   a=j*2.39996+idx*3.17+passNo;radius=rng.uniform(.82,1.64)*w
   u,v=x+radius*cos(a),y+radius*sin(a)
   if not clear(u,v,81):continue
   add(u,v,81)
   k=0 if passNo==0 else 1+idx%4
   sites.append([k,u,v,a]);counters[k]+=1;break
for index in range(5):
 b=Batch(layers[index],names[index])
 for k,x,y,a in sites:
  if k==index:civic(Site(b,x,y,a-pi/2),k)
 b.flush()
# Second ring of mixed uses in unbuilt blocks
for i in range(4):
 b=Batch(layers[i+1],names[i+1]+' annex')
 for j in range(2900):
  x,y,w=rng.choice(groups);a=rng.random()*tau;d=rng.uniform(.55,1.99)*w
  u=x+d*cos(a);v=y+d*sin(a)
  if not clear(u,v,81):continue
  add(u,v,81);civic(Site(b,u,v,a-pi/2),i+1);counters[i+1]+=1
  if counters[i+1]>=276:break
 b.flush()
# Terraces connect laterally, with the detailed rows concentrated on the arrival route.
for k in range(12):
 b=Batch(district,f'Sector {k+1:02}')
 for j in range(10000):
  x,y,w=rng.choice(groups);a=rng.uniform(0,tau);d=w*rng.uniform(.32,1.88)
  u=x+d*cos(a);v=y+d*sin(a)
  n=rng.choice([3,3,4,5,6]);r0=hypot(n*8+3,21)
  if not clear(u,v,r0):continue
  add(u,v,r0);detail=(abs(u)<1100 and v<-5800) or (abs(u-2300)<1050 and abs(v+500)<730) or blocks%37==0
  houses(Site(b,u,v,a-pi/2),n,detail)
  if detail:sites.append([6,u,v,a])
  homes+=n;blocks+=1
  if blocks>=(k+1)*580:break
 b.flush()

print('REBUILT',blocks,homes,counters,flush=True)
assert homes==6498 and blocks==1813 and np.allclose(sites,json.loads((out/'land_use.json').read_text())['locations'])
import heapq
# Select a preferred approach for each district on the existing graph.
hubs=scope['points'];edges=scope['edges']
graph=defaultdict(list)
for ix,(i,j) in enumerate(edges):
 d=math.dist(hubs[i],hubs[j]);graph[i].append((d,j,ix));graph[j].append((d,i,ix))
dist={};to={};corridors={}
pq=[(0,1,1,-1,-1),(920,0,0,-1,-1)]
while pq:
 d,k,dest,pre,idx=heapq.heappop(pq)
 if k in dist:continue
 dist[k]=d;to[k]=dest
 if pre>=0:corridors[k]=[dest,pre,idx]
 for w,j,e in graph[k]:heapq.heappush(pq,(d+w,j,dest,k,e))
print('Network',len(corridors),sum(to.values()))
# Look for small parcels adjoining at least one existing structure, keeping markets and roads clear.
rows=[];limits=[0]*198
for step in range(240000):
 i=rng.randrange(len(groups));x,y,w=groups[i]
 if len(rows)>=2650:break
 if limits[i]>=25:continue
 a=rng.uniform(0,tau);d=rng.uniform(.45,1.92)*w
 u=x+cos(a)*d;v=y+sin(a)*d
 if v<-7300:continue
 n=rng.choice([3,3,4,4,5]);rr=hypot(5.6*n+1.25,13)
 if not clear(u,v,rr):continue
 I,J=int(u//70),int(v//70)
 gap=min([hypot(x1-u,y1-v)-rr-ra for ii in range(I-2,I+3) for jj in range(J-2,J+3) for x1,y1,ra in occ[ii,jj]]+[200])
 if gap>21:continue
 # Angle toward a local circulation point or the next hub.
 dr=corridors.get(i,[0,i])[1];px,py=hubs[dr];fac=atan2(py-v,px-u)+pi/2
 if rng.random()<.62:fac=a-pi/2
 if abs(u+520)<185 and v<-5480:continue
 add(u,v,rr);rows.append([i,u,v,fac,n,gap]);limits[i]+=1
print('INFILL',len(rows),sum(r[4] for r in rows),np.median([r[5] for r in rows]),sum(1 for k in limits if k))
(out/'Procession/sites.json').write_text(json.dumps(dict(rows=rows,ways=corridors,edges=edges,curves=curves)))

