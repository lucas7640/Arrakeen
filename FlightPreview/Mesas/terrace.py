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
# Keep the long court's main and side aisles clear. Align outer streets to side gates.
for side in [-1,1]:
 b=Batch(homes,'East courts' if side==1 else 'West courts')
 for j in range(6):
  y=-5665-j*173
  for i in range(8):
   x=B+side*(510+i*55+6*sin(j+i*.51))
   a=-side*pi/2+.035*sin(j*.7+i*.74)
   for sign in [-1,1]:
    build_row(b,x,y+sign*35,a,r.choice([3,4,4]),True)
 for j in range(4):
  for i in range(6):
   x=B+side*(165+i*131+4*sin(j+i))
   y=-6714-74*j+11*sin(i*.83)
   build_row(b,x,y,.04*side*sin(j+i)+pi,r.choice([5,6,7]),True)
 b.flush()
print('Homes by level of detail',tot)
homes['Infill homes']=tot[0];homes['Forecourt homes']=tot[1]
# Link the five lateral courts to each other, retaining courtyards between terraces.
b=Batch(ways,'Approach courts')
for side in [-1,1]:
 for i in range(8):
  b.line(clay,[(B+side*(535+i*55+6*sin(j+i*.51)),-5665-j*173) for j in range(6)],6,.042)
 for j in range(4):
  b.line(grey,[(B+side*(80+i*131),-6678-74*j+11*sin(i*.83)) for i in range(7)],9,.042)
b.flush()

