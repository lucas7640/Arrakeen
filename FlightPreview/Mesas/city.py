r=random.Random(228)
metro=group('30 | Arrakeen - five mile capital')
hg=group('31 | Interchanges and trunk routes',metro);local=group('32 | Branch streets and courtyards',metro)
res=group('33 | Dense housing and roof terraces',metro);hub=group('34 | Market domes and district towers',metro)
glow=group('35 | Dusk traffic and arcade lights',metro)
# Exact projected guides. Old palace-and-market block remains a southern gate district.
old=D.collections['Arrakeen | Messiah'];old.name='Southern arrival district | preserved pilot set'
for n in ['02 | Imperial Keep','03 | Alia and the Fane']:D.collections[n].name='Gate district | '+n[5:]
blocks=[(-1730,2330,-5610,-3540),(272,2320,-7015,-5520),(3410,6000,400,2920),(-127,130,-8180,-7780)]
def inside(x,y,pad=0):
 return hypot(x,y)<=CITY-pad and not any(a-pad<=x<=b+pad and c-pad<=y<=d+pad for a,b,c,d in blocks)
def segok(a,b,margin=15):
 if max(hypot(*a),hypot(*b))>CITY-margin:return False
 for xmin,xmax,ymin,ymax in blocks:
  lo=0;hi=1
  for u,v,A,B in [(a[0],b[0],xmin-margin,xmax+margin),(a[1],b[1],ymin-margin,ymax+margin)]:
   if u==v:
    if u<A or u>B:lo=2
   else:
    aa,bb=sorted(((A-u)/(v-u),(B-u)/(v-u)));lo=max(lo,aa);hi=min(hi,bb)
  if lo<=hi:return False
 return True
points=[(-520,-5740),(1300,-7150),(3300,1610),(0,0),(0,-7680),(-2360,-4900)]
for i in range(12000):
 a=r.uniform(0,tau);dist=CITY*sqrt(r.random());x=dist*cos(a);y=dist*sin(a)
 if inside(x,y,148) and all(hypot(x-u,y-v)>r0 for u,v in points for r0 in [725]):points.append((x,y))
 if len(points)>=198:break
parent=list(range(len(points)))
def root(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
def curve(a,b,wobble):
 x,y=a;dx=b[0]-x;dy=b[1]-y
 for scale in [1,.5,0]:
  v=[(x+t*dx-dy*wobble*sin(pi*t)*scale,y+t*dy+dx*wobble*sin(pi*t)*scale) for t in np.linspace(0,1,18)]
  if all(segok(p,q1) for p,q1 in zip(v,v[1:])):return v
edges=sorted((math.dist(a,b),i,j) for i,a in enumerate(points) for j,b in enumerate(points[:i]) if math.dist(a,b)<=2400 and segok(a,b))
trees=[];branches=[]
for dst,i,j in edges:
 u,v=root(i),root(j)
 if u!=v:parent[v]=u;trees.append((i,j))
 elif dst<1350:branches.append((i,j))
assert len({root(k) for k in range(len(points))})==1,len(points)
r.shuffle(branches);edges=trees+branches[:len(points)//3]
trunk=Batch(hg,'Radial trunk');lanes=Batch(local,'Filaments');towers=Batch(hub,'Civic hearts');lights=Batch(glow,'Evening lamps')
street=defaultdict(list)
def reserve(pts,w):
 for (x,y) in pts:street[int(x//96),int(y//96)].append((x,y,w))
def nearroute(x,y,radius):
 return any((x-u)**2+(y-v)**2<(radius+w)**2 for i in range(int(x//96)-1,int(x//96)+2) for j in range(int(y//96)-1,int(y//96)+2) for u,v,w in street.get((i,j),[]))
def trail(pts,w,major):
 b=trunk if major else lanes
 b.line(black,pts,w*1.64,.086 if major else .034)
 b.line(road if major else ivory,pts,w,.15 if major else .078)
 if major:b.line(bronze,pts,w*.18,.179)
 for a,e in zip(pts,pts[1:]):
  reserve([(a[0]+(e[0]-a[0])*t,a[1]+(e[1]-a[1])*t) for t in np.arange(0,1,1/ceil(math.dist(a,e)/15))],w*.85)
 if major:
  for x,y in pts[::2]:lights.box(lit,x,y,.21,7,7,2)
for i,j in edges:trail(curve(points[i],points[j],r.uniform(-.21,.21)),23,True)
for a,z in [((3300,1610),(3380,1610)),((-520,-5740),(-520,-5630)),((1300,-7150),(1300,-7035))]:
 assert segok(a,z);trail([a,z],22,True)
groups=[]
for i,(x,y) in enumerate(points):
 size=r.uniform(350,615)
 if i in [0,1,2,4]:size=290
 groups.append((x,y,size))
 for k in range(3):
  rad=size*(.185+.261*k);pts=[]
  for j in range(75):
   a=j*tau/74;d=rad*(1+.124*cos(a*3+i)+.061*sin(a*5-i))
   p=(x+d*cos(a),y+d*sin(a))
   if pts and not segok(pts[-1],p):
    if len(pts)>1:trail(pts,8,False)
    pts=[]
   pts.append(p)
  if len(pts)>1:trail(pts,8,False)
 for j in range(5):
  a=i+j*tau/5;v=curve((x,y),(x+size*cos(a),y+size*sin(a)),.24)
  if v:trail(v,8,False)
 trunk.drum(clay,x,y,0,56,.29,24);trunk.tor(road,x,y,.34,49,6)
 if i not in (0,1,2,4):
  h=r.uniform(28,91);towers.drum(rose,x,y,.31,29,h,12);towers.drum(ivory,x,y,h,29,21,14,True)
  lights.tor(lit,x,y,h+.4,30,2,16)
 else:towers.tor(bronze,x,y,.37,29,6)
for b in [trunk,lanes,towers]:b.flush()
# Street-aligned building clusters. Capacity convention: one aggregate courtyard block per 48-90 people.
occ=defaultdict(list);count=0;weights=[]
tiles=Batch(local,'Settled ground')
for index,(x,y,size) in enumerate(groups):
 bed=[umber,blue,umber,clay][index%4];k1=.003+(index%7)*.0023
 for i in range(48):
  angles=[i*tau/48,(i+1)*tau/48]
  coords=[(x,y,k1)]
  for a in angles:
   d=size*(1+.129*sin(3*a+index)+.09*cos(7*a))*1.06
   while d>1 and not inside(x+d*cos(a),y+d*sin(a),5):d*=.9
   coords.append((x+d*cos(a),y+d*sin(a),k1))
  verts,faces=tiles.b[bed];l=len(verts);verts.extend(coords);faces.append((l,l+1,l+2))
 b=Batch(res,'Ward %03d'%index)
 for j in range(680):
  a=r.uniform(0,tau);d=size*sqrt(r.random())*(1+.15*sin(3*a+index))
  if d<66:continue
  u=x+d*cos(a);v=y+d*sin(a)
  w=r.uniform(18,42);depth=r.uniform(15,33);rad=hypot(w,depth)*.51
  if not inside(u,v,rad+10) or nearroute(u,v,rad):continue
  I=int(u//70);J=int(v//70)
  if any((u-A)**2+(v-B)**2<(rad+C+3)**2 for i in [I-1,I,I+1] for k in [J-1,J,J+1] for A,B,C in occ[i,k]):continue
  occ[I,J].append((u,v,rad))
  h=r.uniform(7,24)*(1.5-.63*d/size);m=r.choice([ivory,clay,clay,rose,umber])
  b.box(m,u,v,-.08,w,depth,h,a)
  if j%3==0:b.box(ivory,u,v,h-.08,w*.69,depth*.72,h*.42,a)
  elif j%7==0:b.drum(ivory,u,v,h-.08,w*.26,6,8)
  if j%4==0:lights.box(lit,u,v,h*(1.42 if j%3==0 else 1),3.6,2,1.2,a)
  count+=1;weights.append(w*depth*max(1,int(h/4)))
 if index%10==0 or index==len(groups)-1:pass
 b.flush()
lights.flush();tiles.flush()
allocation=[int(1e6*w/sum(weights)) for w in weights] if False else np.array(weights)*1e6/sum(weights)
stats={'hubs':len(points),'trunks':len(trees),'loops':len(edges)-len(trees),'housing_blocks':count,'population_target':1000000,'gross_floor_area_m2':sum(weights),'people_per_block':1e6/count}
for k,v in stats.items():metro[k]=v
print(stats,flush=True)
(out/'districts.json').write_text(json.dumps(dict(stats,hubs=points,network=edges)))

