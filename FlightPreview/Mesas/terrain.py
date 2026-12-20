rng=random.Random(43)
for name in ['World | Arrakeen Basin','Cliffs']:
 for o in list(D.collections[name].all_objects):hide(o)
world=group('20 | Fifteen mile basin')
floor=group('21 | Datum and dome',world);cliffs=group('22 | Shield Wall mesas',world);gorges=group('23 | Outer scarps and wadis',world);erg=group('24 | Aeolian field',world)
def disk(c,name,r,z,m):
 return mesh(c,name,[(r*cos(i*tau/512),r*sin(i*tau/512),z) for i in range(512)],[tuple(range(512))],m)
land=disk(floor,'Sand plain | radius 24140.16 m',R,-.06,sand)
domeMat=D.materials['Outer dome | transparent sky']
v=[];f=[]
for j in range(96):
 a=j*pi/192
 for i in range(384):
  v.append((R*cos(a)*cos(i*tau/384),R*cos(a)*sin(i*tau/384),R*sin(a)-.06));k=j*384+i;l=j*384+(i+1)%384
  if j:f.append((k-384,l-384,l,k))
v.append((0,0,R-.06))
for i in range(384):f.append((len(v)-385+i,len(v)-385+(i+1)%384,len(v)-1))
dome=mesh(floor,'Sky shell | 15 mi hemisphere',v,f,domeMat);dome.display_type='WIRE';dome.hide_select=True;dome.hide_set(True);dome['Radius m']=R
guide=group('25 | Survey lines - viewport only',world)
for name,r in [('15 miles | 24140.16 m',R),('5 miles | 8046.72 m',CITY)]:
 o=mesh(guide,name,[(0,0,0),(r,0,0),(r,.25,0)],[(0,1,2)],ivory);o.hide_render=True;o['Length m']=r;o.hide_set(True)
def limits(a):
 d=abs((a+pi/2+pi)%tau-pi)
 t=1-exp(-(d/.165)**2)
 inner=CITY+4+t*(490+191*sin(6*a)+70*cos(13*a))
 outer=inner+34+t*(930+262*cos(5*a)+115*sin(17*a))
 return inner,outer
v=[];f=[];mats=[];n=2048
profile=[(0,-.04),(.116,.11),(.16,.32),(.179,.36),(.204,.68),(.224,.74),(.288,.94),(.42,.987),(.64,1),(.73,.98),(.77,.89),(.815,.43),(.89,.37),(.94,.085),(1,-.04)]
stride=len(profile)
for i in range(n):
 a=tau*i/n;inner,outer=limits(a);x=inner*cos(a)
 g=ease((abs(x)-16)/39) if sin(a)<-.9 else 1
 h=.22+g*(32+ease(abs(x)/1300 if sin(a)<-.9 else 1)*(183+48*sin(7*a)+39*cos(14*a)+12*sin(38*a)))
 for j,(u,z) in enumerate(profile):
  r=inner+(outer-inner)*(u+(.012*sin(75*a+j*.29)+rng.uniform(-.003,.003) if 0<u<1 else 0))
  v.append((r*cos(a),r*sin(a),h*(z+.008*sin(143*a))-.22))
  if j:
   k=i*stride+j;l=((i-1)%n)*stride+j;f.append((l-1,l,k,k-1));mats.append(1 if j in (1,3,6,9,13) else 0)
wall=mesh(cliffs,'Shield Wall | terraced rim',v,f,stone);wall.data.materials.append(foothill)
for p,j in zip(wall.data.polygons,mats):p.material_index=j
# Refine the passage at a higher angular resolution than the regional wall.
for side in [-1,1]:
 v=[];f=[]
 for i in range(126):
  x=side*(17+i*1.12);h=ease(i/16)*(23+7*cos(i*.14)+.16*i)
  for j,(u,z) in enumerate(profile):
   v.append((x, -CITY-36+30*u+2.5*sin(i*.09)+rng.uniform(-.26,.26),h*(z+rng.uniform(-.012,.012))-.25))
   k=len(v)-1
   if i and j:f.append((k-16,k-1,k,k-15) if side==1 else (k-15,k,k-1,k-16))
 mesh(cliffs,'South pass | stepped shoulder',v,f,foothill)
# Spatial masks in metres
cells=defaultdict(list)
def block(x,y,r):
 cells[floor_num(x),floor_num(y)].append((x,y,r))
def floor_num(x):return int(x//480)
def blocked(x,y,r):
 for i in range(floor_num(x)-2,floor_num(x)+3):
  for j in range(floor_num(y)-2,floor_num(y)+3):
   for a,b,d in cells.get((i,j),()):
    if (x-a)**2+(y-b)**2<(r+d)**2:return True
 return False
for x,y,z in q[::5]:block(x,y,112)
for x in [-50,50]:
 for y in range(-8280,-7970,70):block(x,y,90)
# Canyon pairs with irregular lengths, courses and terraced side slopes.
for i in range(32):
 a=rng.uniform(0,tau);r=rng.uniform(12400,20900);L=rng.uniform(2400,6800);p0=rng.uniform(0,tau);w=rng.uniform(145,342);h=rng.uniform(76,221)
 mid=np.array([r*cos(a),r*sin(a)]);d=a+rng.uniform(.55,1.85);A=np.array([cos(d),sin(d)]);B=np.array([-sin(d),cos(d)])
 for side in [-1,1]:
  v=[];f=[];prev=False
  for k in range(117):
   t=k/116;p=mid+A*((t-.5)*L)+B*(430*sin(6*t+p0)+134*sin(13*t)+side*(w+170+111*cos(8*t+i)+105*sin(11*t+side*i)+34*cos(32*t+i)))
   x,y=p
   if hypot(x,y)>R-w-330 or hypot(x,y)<limits(atan2(y,x))[1]+w+210 or np.min((q[::10,0]-x)**2+(q[::10,1]-y)**2)<(w+199)**2 or abs(x)<w+125 and -8400<y<-7900:prev=False;continue
   block(x,y,w+65)
   for j,(u,z) in enumerate(profile):
    scallop=(.45+.27*sin(t*18+i*7)+.21*cos(t*27+side*2)+.105*cos(t*63))*ease(min(t,1-t)*9)
    px,py=p+B*w*(2*u-1)*(.28+.76*scallop);v.append((px,py,h*(.08+1.3*scallop)*(z+.042*cos(26*t)+rng.uniform(-.027,.027))-4));l=len(v)-1
    if j and prev:f.append((l-stride-1,l-1,l,l-stride))
   prev=True
  if f:mesh(gorges,'Wadi %02d | %s'%(i+1,'West' if side<0 else 'East'),v,f,stone)
bpy.context.view_layer.update();base=land.evaluated_get(bpy.context.evaluated_depsgraph_get())
rows=[];v=[];f=[]
for attempt in range(260000):
 if len(rows)>=2600:break
 a=rng.uniform(-pi,pi);r=R*sqrt(rng.random());x=r*cos(a);y=r*sin(a);foot=rng.uniform(65,292)
 dist=r-limits(a)[1];peak=exp(-.5*((dist-2950)/3160)**2)
 if dist<foot+130 or r+foot+60>R:continue
 pockets=(.57+.25*cos(3*a+.8)+.14*cos(7*a-1.4))*(.57+.43*sin(x/1437+1.7*sin(y/1638))*cos(y/1175))
 if rng.random()>(.047+.92*peak)*pockets or blocked(x,y,foot):continue
 h=(.65+.35*peak)*rng.uniform(.094,.295)*foot
 hit,p,*_=base.ray_cast(pos(x,y,200),(0,0,-1));assert hit and abs(p.z*U+.06)<.02
 block(x,y,foot);rows.append([x,y,h,foot]);angle=.18+.31*sin(x/4500)+.28*sin(y/4800)+rng.uniform(-.155,.155)
 asym=rng.uniform(-.23,.23);horn=rng.uniform(.22,.49);wind=rng.uniform(.38,.64)
 for i in range(17):
  u=i/8-1
  for j in range(11):
   b=j/5-1;dx=.71*foot*u;dy=foot*(horn*u*u+.6*asym*u+(.0+wind if b<0 else .24)*b*(1-.37*u*u)-.066)
   Z=p.z*U+h*(1-u*u)**1.18*(1+asym*u+.055*sin(8*u+angle))*(1-abs(b))**(1.52 if b<0 else 1.1)-.64
   v.append((x+dx*cos(angle)-dy*sin(angle),y+dx*sin(angle)+dy*cos(angle),Z))
   l=len(v)-1
   if i and j:f.append((l-12,l-1,l,l-11))
 if len(rows)%200==0:
  field=mesh(erg,'Crescents %04d'%len(rows),v,f,sand)
  for face in field.data.polygons:face.use_smooth=True
  v=[];f=[]
assert len(rows)==2600,len(rows)
(out/'dunes.json').write_text(json.dumps(rows))
print('Crescents',len(rows),'height',min(i[2] for i in rows),max(i[2] for i in rows),flush=True)

