# Existing centres remain in place. Give the approaches progressively wider shoulders.
def shifted(p,d):
 out0=[]
 for j,(x,y) in enumerate(p):
  a=p[max(0,j-1)];b=p[min(len(p)-1,j+1)];t=atan2(b[1]-a[1],b[0]-a[0])
  out0.append((x-sin(t)*d,y+cos(t)*d))
 return out0
def linejoin(b,p,w,z,m):
 b.line(m,p,w,z)
for bid in range(5):
 b=Batch(twigs,'Shade streets %02d'%bid)
 for i,(p,w) in enumerate(plan['branches']):
  if i%5!=bid:continue
  z=.006+(i%13)*.0018
  b.line(wood,p,w,z);b.line(way,p,w-3,z+.0029)
 b.flush()
b=Batch(artery,'Caravan avenues')
for i,(p,w) in enumerate(plan['roads']):
 z=.042+.00045*(i%60)
 b.line(pitch,p,w,z);b.line(way,p,w*.84,z+.004)
 if w>40:
  for sign in (-1,1):b.line(salt,shifted(p,w*sign*.373),1.65,z+.006)
 if w>=52:b.line(guide,p,3.55,z+.008)
for i,(x,y) in enumerate(plan['hubs']):
 for m,r,z in [(pitch,53,.08),(way,47,.087)]:
  b.drum(m,x,y,-.08,r,z+.08,12)
 b.tor(salt,x,y,.09,39,2.5,24)
b.flush()
# Main route and its fork to the Keep. Leave full central carriage space.
b=Batch(avenue,'Pilgrim boulevard')
gate=plan['gate']
for p,w in [(gate[:2],27),(gate[1:3],56),(gate[2:],76),([[-520,-5740],[-520,-5637.2]],48)]:
 for m,ww,z in [(pitch,1,.093),(wheat,.89,.098),(sandpl,.65,.104),(honey,.29,.108),(guide,.096,.114)]:
  b.line(m,p,ww*w,z)
 for sign in (-1,1):b.line(guide,shifted(p,sign*.409*w),1.34,.107)
for x,y in gate[1:-1]:
 b.drum(guide,x,y,.107,3.9,.009,16)
for sg in (-1,1):
 for x,y in shifted(gate[2:10],sg*41):
  b.box(honey,x,y,-.08,5.6,6,9.7)
  b.box(salt,x,y,9.62,6.3,6.9,.91)
  b.box(guide,x,y,10.53,3.6,4.2,1.66)
 for j in range(6):
  x=sg*(24+1.25*j);y=-7925+j*33
  b.box(wheat,x,y,-.07,5.5,8,12+j)
  b.box(salt,x,y,11.93+j,6,8.8,1.15)
  b.box(light,x,y,13.08+j,3.7,6,.42)
b.flush()
# Markets face their road. Independent stall and shade pieces.
def market(b,x,y,t,z=0,n=6):
 def at(u,v):return x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t)
 def box(m,u,v,l,w,d,h):b.box(m,*at(u,v),z+l,w,d,h,t)
 box(pitch,0,0,-.09,n*7+5,20,.21)
 box(wheat,0,0,.12,n*7+3,18,.04)
 for j in range(n):
  u=(j-(n-1)*.5)*7
  box(honey,u,4.5,.16,6.9,7,4.6)
  box(salt,u,4.5,4.76,7,7.8,.36)
  box(wood,u,.9,.16,5.3,.21,3.6)
  box(way,u,-2,.16,5.3,1.65,1.08)
  box(wood,u,-2,1.24,5.58,1.87,.19)
  col=[amber,linen,D.materials['Basin | Red plaster'],linen,wood][j%5]
  box(col,u,-2.72,4.1,6.95,9.6,.26)
  box(col,u,-7.42,3.4,6.95,.16,.76)
  for side in [-1,1]:
   box(wood,u+side*3.19,-6.87,.16,.19,.19,3.95)
   box(light,u+side*2.91,-6.85,3.16,.29,.36,.42)
   box(gold,u+side*1.39,-2,1.43,1.4,.83,.34)
gold=D.materials['Basin | Gold inlay']
for k in range(5):
 b=Batch(souk,'Arcade market '+str(k+1))
 for j,(x,y,t) in enumerate(plan['markets']):
  if j%5==k:market(b,x,y,t)
 b.flush()
# Shade bridges over selected six metre lanes. The two facing houses can have a small offset.
sails=group('121 | Lane screens and residents',root)
b=Batch(sails,'Sailcloth')
table={(i,u,v):(x,y,t,k) for i,x,y,t,k,u,v in plan['lots']}
for i,x,y,t,k,u,v in plan['lots']:
 if v%2 or (i,u,v-1) not in table or ((k+v)%3==0 and i!=83):continue
 X1,Y1,_,_=table[i,u,v-1]
 mid=(x+X1)*.5,(y+Y1)*.5
 C,S=cos(t),sin(t)
 def point(a,b):return mid[0]+C*a-S*b,mid[1]+S*a+C*b
 for off in ([-14,14] if k%2 else [14]):
  col=linen if (v+u)%4 else amber
  vv,ff=b.b[col];n=len(vv)
  for j in range(5):
   for h in [-3.74,3.74]:vv.append((*point(off+h,1.66*(j-2)),4.85+.26*(j-2)**2+.045*h))
   if j:ff.append(tuple(n+2*j+p for p in [-2,-1,1,0]))
  for end in [-1,1]:
   b.box(wood,*point(off,3.17*end),5.67,7.7,.26,.43,t)
b.flush()
# A few figures in the actual inspection court and along its lane.
_,cx,cy,rot,*_=plan['test']
for j,(x,y,z) in enumerate([(-4.4,-5,.08),(-4.7,-4,.08),(4.3,-2.7,.08),(8,-20,-.06),(9.2,-20.3,-.06),(-15,-19,-.06)]):
 mo=D.objects['Pilgrim %02d'%j];o=obj(sails,'Resident %02d'%j,mo.data)
 o.location=pos(cx+cos(rot)*x-sin(rot)*y,cy+sin(rot)*x+cos(rot)*y,z)
 o.rotation_euler.z=rot+[.5,3.1,1.8,1,1.8,4][j]

