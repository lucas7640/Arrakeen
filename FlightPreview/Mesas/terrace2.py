from collections import Counter
import heapq
r0=json.loads((out/'Procession/sites.json').read_text())
hubs=json.loads((out/'districts.json').read_text())['hubs']
edges=r0['edges']
graph=defaultdict(list)
for ix,(i,j) in enumerate(edges):
 d=math.dist(hubs[i],hubs[j]);graph[i].append((d,j,ix));graph[j].append((d,i,ix))
def pathmap(target):
 seen={};pq=[(0,target,None,None)]
 while pq:
  d,u,v,ix=heapq.heappop(pq)
  if u in seen:continue
  seen[u]=(d,v,ix)
  for w,k,e in graph[u]:heapq.heappush(pq,(d+w,k,u,e))
 return seen
castle=pathmap(0);oracle=pathmap(1)
assert len(castle)==len(oracle)==198
routes=set();west=set()
for k in range(len(hubs)):
 dest=int(r0['ways'][str(k)][0]) if k>1 else k
 if hypot(hubs[k][0]+520,hubs[k][1]+5740)<3390:west.add(k)
 for end,tree in [(dest,[castle,oracle][dest])]+([(0,castle)] if k in west else []):
  j=k
  while j!=end:
   _,n,ix=tree[j];routes.add((end,ix));j=n
print('Destinations',len(west),'in Keep catchment. Marked segments',Counter(d for d,ix in routes))
for end in [0,1]:
 b=Batch(ways,['Gold | Keep route','Blue | Fane route'][end])
 for dest,ix in sorted(routes):
  if end!=dest:continue
  q=r0['curves'][ix];pts=[]
  for j,(x,y) in enumerate(q):
   start=q[max(j-1,0)];stop=q[min(j+1,len(q)-1)];a=atan2(stop[1]-start[1],stop[0]-start[0])
   off=7.4 if end else -7.4
   pts.append((x+off*sin(a),y-off*cos(a)))
  b.line([gold,sky][end],pts,2.2,.195)
 b.flush()
# Joined homes share a terrace. End gaps between rows form connecting lanes.
r=random.Random(212);tot=[0,0]
def build_row(b,x,y,a,n,detail=False):
 w=14.4 if detail else 11.2;W=w*n
 C,S=cos(a),sin(a)
 def box(m,u,v,z,width,d,h):
  b.box(m,x+C*u-S*v,y+S*u+C*v,z,width,d,h,a)
 box(grey,0,1,-.07,W+2,20,1.51)
 box(linen,0,1,1.44,W+2,20,.06)
 box(earth,0,3,1.5,W+.4,15,1.35)
 for j in range(n):
  u=(j-(n-1)/2)*w
  m=r.choice([linen,sky,grey,earth,rose,silver,clay]);h=r.choice([7.7,9.5,11,13,14.5])
  box(m,u,3,2.85,w,14,h)
  box(ivory,u,3,h+2.85,w-.04,14.4,.38)
  box(black,u,-4.09,2.85,2.4,.22,3.25)
  box(gold,u,-4.67,6.17,3.6,1.57,.27)
  if j%3!=1:box(r.choice([silver,linen,sky,clay]),u,5,h+3.23,w-2.4,8.6,4.6)
  box(r.choice([sky,sky,ice,emerald]),u,6,h+(7.83 if j%3!=1 else 3.23),w-4,4.3,.25)
  if detail:
   for side in [-1,1]:
    box(slate,u+side*4.4,-4.08,4.6,3.9,.22,1.6)
    box(lit,u+side*4.4,-4.24,6.18,3.6,.16,.17)
   box(red if j%4==0 else grey,u,-3.73,h+3.23,w-.8,.4,.65)
   for k in range(8):box(ivory,u,-7.295+k*.38,1.5,4,.39,(k+1)*1.35/8)
  else:box(silver,u,-5.7,1.5,4,2.45,1.35)
 for k in range(9 if detail else 1):
  if detail:box(ivory,0,-12.21+k*.38,0,8,.39,(k+1)*1.5/9)
  else:box(clay,0,-10.4,-.06,7,2.9,.97)
 tot[int(detail)]+=n
for sector in range(11):
 b=Batch(homes,'Joined homes %02d'%(sector+1))
 for i,x,y,a,n,g in r0['rows']:
  if i%11==sector:build_row(b,x,y,a,n)
 b.flush()
# Local courtyard compounds. One end opens to a lane. Rotate alternate blocks so adjoining courts share the way.
for side in [-1,1]:
 for j in range(6):
  b=Batch(homes,('Sunrise' if side>0 else 'Evening')+' lane %02d'%(j+1))
  for i in range(5):
   x=B+side*(521+98*i+2*sin(j+i))
   y=-5665-173*j+4*cos(2*j+i)
   a=(pi if j%2 else 0)+.08*sin(1.71*i+j)
   C,S=cos(a),sin(a)
   def at(u,v):return x+C*u-S*v,y+S*u+C*v
   def put(m,u,v,z,w,d,h):b.box(m,*at(u,v),z,w,d,h,a)
   top=r.uniform(40,49)
   put(earth,0,0,-.07,84,133,.133)
   put(linen,0,-6,.063,39,115,.025)
   build_row(b,*at(0,top),a,3,True)
   for sg in [-1,1]:
    nn=r.choice([4,5,6,6,7])
    mid=top-9-nn*7.2
    build_row(b,*at(sg*30,mid),a-sg*pi/2,nn,True)
    # A shared corner joins the residences while the entrances open into the yard.
    ht=r.choice([14,18,22,25])
    put(r.choice([slate,grey,earth,rose]),sg*30,top,-.07,16.8,18,ht+.07)
    put(ivory,sg*30,top,ht,17.4,18.5,.56)
    put(r.choice([ice,sky,linen]),sg*30,top+1,ht+.56,12,14,4)
    put(gold,sg*30,top-5,ht+4.56,12,1,.35)
    if nn<6:
     # shade bays front the open end
     for k in range(3):
      put(r.choice([sky,emerald,red,ivory]),sg*30,-58+9*k,4.15,18,8.9,.44)
      for end in [-1,1]:put(grey,sg*30+end*7,-58+9*k,.063,.6,.6,4.1)
   for sg in [-1,1]:put(gold,sg*5,-15,.088,.28,94,.022)
   if (i+j)%3==0:
    for sg in [-1,1]:put(royal,sg*11,-54,.088,2,6,6)
    put(r.choice([sky,red,emerald]),0,-54,6.088,25,8,.45)
  b.flush()
 b=Batch(homes,'Southern approach '+str(side))
 for j in range(5):
  for i in range(6):
   x=B+side*(160+i*141+9*sin(j+i))
   y=-6700-64*j+13*sin(i*.83)+3*sin(i+j)
   build_row(b,x,y,.11*side*sin(j+i)+(pi if j%2 else 0),r.choice([6,7,8]),True)
 b.flush()
print('Homes by level of detail',tot)
homes['Infill homes']=tot[0];homes['Forecourt homes']=tot[1]
b=Batch(ways,'Approach courts')
for side in [-1,1]:
 for i in range(5):
  b.line(earth,[(B+side*(570+i*98+2*sin(j+i)),-5584-j*173) for j in range(7)],6,.026)
 for j in range(4):
  b.line(grey,[(B+side*(80+i*141),-6732-64*j+13*sin(i*.83)) for i in range(7)],9,.042)
 for j in range(5):
  y=-5751.5-173*j
  for i in range(3):
   b.box(ivory,B+side*(464.34+i*.69),y,0,.71,7,.41-.133*i)
b.flush()

