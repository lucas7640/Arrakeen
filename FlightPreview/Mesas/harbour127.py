from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
W=out/'Port127';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_26_0_Transit.blend'
DEST=out/'Arrakis_1_27_0_High_Harbour.blend'
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
assert Path(D.filepath)==source
assert hashlib.sha256(source.read_bytes()).hexdigest()=='2816bf548fede3f0a1f8c082c097ea58ee568ad6b9e6bb2aa116406e916dda8c'
from mathutils import Matrix
bone=D.materials['Basin | Citadel • Cut travertine']
clay=D.materials['Basin | Citadel • Kiln beds']
umber=D.materials['Basin | Citadel • Scoured shale']
tan=D.materials['Basin | Citadel • Sand bronze']
hall=D.materials['Basin | Citadel • Pale ochre']
red=D.materials['Basin | Citadel • Scoria']
maroon=D.materials['Basin | Citadel • Oxide enamel']
dark=D.materials['Basin | Citadel • Milled graphite']
iron=D.materials['Basin | Citadel • Tungsten']
grey=D.materials['Basin | Citadel • Pewter']
brass=D.materials['Basin | Citadel • Pale brass']
rust=D.materials['Basin | Citadel • Burnished copper']
ochre=D.materials['Basin | Citadel • Ochre stripe']
green=D.materials['Basin | Citadel • Fir enamel']
ash=D.materials['Basin | Citadel • Cast apron']
linen=D.materials['Basin | Citadel • Dust canvas']
glass=D.materials['Basin | Smoked indigo']
lit=D.materials['Basin | Brazier']
ice=D.materials['Basin | Horizon']
bar=D.materials['Basin | Lantern glass']
low=D.materials['Basin | Sodium']
black=dark
def octagon(w,d,c):
 u=w*.5;v=d*.5;c=min(u*.92,v*.92,c)
 return [(-u+c,-v),(u-c,-v),(u,-v+c),(u,v-c),(u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c)]
class Kit(Batch):
 def __init__(self,col,n,x=0,y=0,z=0,a=0):
  super().__init__(col,n);self.x=x;self.y=y;self.z=z;self.a=a;self.cs=cos(a);self.sn=sin(a)
 def tr(self,x,y,z):return self.x+self.cs*x-self.sn*y,self.y+self.sn*x+self.cs*y,self.z+z
 def rings(self,m,rs,cap=True):super().rings(m,[[self.tr(*p) for p in r] for r in rs],cap)
 def slab(self,m,x,y,z,w,d,h,c=1,k=1,dx=0,dy=0):
  self.rings(m,[[(x+a*s+q*dx,y+b*s+q*dy,z+h*q) for a,b in octagon(w,d,c)] for q,s in [(0,1),(1,k)]])
 def tube(self,m,p,q,r,r2=None,n=12):
  v=Vector(p);w=Vector(q);d=(w-v).normalized();u=d.orthogonal().normalized();l=d.cross(u)
  self.rings(m,[[tuple(o+f*(u*cos(j*tau/n)+l*sin(j*tau/n))) for j in range(n)] for o,f in [(v,r),(w,r if r2==None else r2)]])
 def beam(self,m,p,q,w,h=None):
  v=Vector(p);t=Vector(q);d=(t-v).normalized();u=d.cross(Vector((0,0,1)))
  if u.length<.001:u=Vector((1,0,0))
  u.normalize();l=d.cross(u)
  self.rings(m,[[tuple(o+i*u*w*.5+j*l*(h if h else w)*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for o in (v,t)])
 def plate(self,m,x,y,z,w,d,h,c=.25):
  self.rings(m,[[(x+i,t,z+h*.5+j) for i,j in octagon(w,h,c)] for t in (y+d*.5,y-d*.5)])
 def side(self,m,x,y,z,w,d,h,c=.25):
  self.rings(m,[[(t,y+i,z+h*.5+j) for i,j in octagon(d,h,c)] for t in (x-w*.5,x+w*.5)])
 def emblem(self,x,y,z,r,m=brass):
  for a in (-1,1):
   for j in range(3):
    self.beam(m,(x+a*.05*r,y,z-j*r*.21),(x+a*r*(1-.2*j),y,z+r*.39-j*r*.21),r*.07,r*.117)
  self.plate(m,x,y,z-.65*r,.14*r,.11*r,r*.9,.065*r)
 def rails(self,p,q,h=1.45):
  p=Vector(p);q=Vector(q);up=Vector((0,0,h));n=max(1,ceil((p-q).length/4.7))
  for j in range(n+1):
   v=p.lerp(q,j/n);self.beam(dark,v,v+up,.125)
  for j in (.52,1):self.beam(ochre,p+up*j,q+up*j,.124)
 def line(self,*args):raise NotImplementedError

cx,cy=5185,-3910
hub=D.objects['Harbour | All nine berths']
root=group('420 | High Harbour • 1.27')
tarmac=group('421 | Six arrivals • petals',root)
quay=group('422 | The Guild • raised docks',root)
walk=group('423 | Passenger galleries',root)
arch=group('424 | The imperial gates',root)
spire=group('425 | The signal house',root)
yard=group('426 | Customs and service road',root)
audit={'modified':[],'docks':[]}
# Move the old inlaid decks, keeping plaza slabs, the outer octagon and ground graphics in place.
def lift(k):
 for o in geo(gid(k)):
  assert o.data.users==1 and np.allclose(np.array(o.matrix_world)[:3,:3],np.eye(3))
  x,y,z=pts(o).T
  if k==324:
   active=(z>1.415) | ((abs(z-.71)<.01)&('Basalt' in o.name))
   rise=72.
   if 'Niche lamp' in o.name:active[:]=False
  elif k==326:
   active=(abs(x-cx)>350)&((z>1.42)|((abs(z-.71)<.01)&('Basalt' in o.name)))
   rise=104.
  if active.any():
   # A piece must move rigidly including the underside
   for face in o.data.polygons:
    q=active[list(face.vertices)]
    assert q.all() or not q.any(),(o.name,face.index)
   a=np.empty(3*len(x),np.float32);o.data.vertices.foreach_get('co',a)
   a[2::3]+=np.where(active,rise/U,0)
   o.data.vertices.foreach_set('co',a);o.data.update()
   audit['modified'].append(o.name)
lift(324);lift(326)
for o in geo(gid(53)):
 o.location.z+=104/U;audit['modified'].append(o.name)


def ringstack(b,m,levels,n=96):
 b.rings(m,[[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)] for z,r in levels])
def support(col,name,x,y,r,h,major=False):
 b=Kit(col,name,x,y)
 audit['docks'].append([x,y,r,h])
 ringstack(b,umber,[(.7,.84*r),(5,.84*r),(h*.22,.713*r),(h*.73,.69*r)],48)
 ringstack(b,ash,[(h*.18,r*.735),(h*.28,r*.695)])
 ringstack(b,dark,[(h*.28,r*.691),(h*.72,r*.696),(h*.88,r*.885)])
 ringstack(b,glass,[(h*.55,r*.701),(h*.64,r*.701)])
 ringstack(b,brass,[(h*.57,r*.705),(h*.58,r*.705)])
 ringstack(b,hall,[(h*.67,.731*r),(h*.85,.96*r),(h*.903,.99*r)])
 ringstack(b,dark,[(h*.893,r*.984),(h*.977,r*.984)])
 ringstack(b,brass,[(h*.89,r*.992),(h*.908,r*.992)])
 ringstack(b,bone,[(h*.965,r),(h+.8,r)])
 ringstack(b,iron,[(h+.75,r*.996),(h+1.56,r*.996)])
 # radial voussoirs, warm lens on each second rib
 n=48 if major else 24
 def prof(a,levels,m):
  b.rings(m,[[(cos(a)*(d+t*dx)-sin(a)*w*u,sin(a)*(d+t*dx)+cos(a)*w*u,z) for t,u in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,d,dx,w in levels])
 for j in range(n):
  a=(j+.5)*tau/n
  prof(a,[(1,.77*r,.102*r,6.2),(.29*h,.739*r,.057*r,5.9),(.5*h,.738*r,.045*r,5.5),(.86*h,.86*r,.105*r,7.6)],tan if major else clay)
  prof(a,[(2,.86*r,.023*r,2.7),(.32*h,.789*r,.013*r,2.25),(.498*h,.77*r,.017*r,2.15),(.865*h,.961*r,.013*r,3)],bone)
  prof(a,[(h*.898,r*.992,1.6,5.2),(h*.987,r*.992,1.6,5.2)],tan)
  b.box(ice if j%3==0 else low,(r+1)*cos(a),(r+1)*sin(a),h*.925,1.6,5,h*.019,a)
  for k in [-1,1]:
   t=a+k*.267*tau/n
   b.box(brass if j%2 else lit,(r*.988)*cos(t),r*.988*sin(t),h*.918,2.4,r*.32*tau/n,.8,t)
   b.box(iron,.697*r*cos(t),.697*r*sin(t),.3*h,.04*r,1.6,.374*h,t)
   b.box(low,.717*r*cos(t),.717*r*sin(t),.39*h,1.2,1.1,.13*h,t)
  b.box(ash,r*.894*cos(a),r*.894*sin(a),1,r*.074,6.0,.19,a)
 b.tor(ash,0,0,1.06,r+3,2,128)
 b.tor(brass,0,0,1.07,r+6,1.2,128)
 b.flush()
for i in range(6):
 a=pi/6+i*pi/3
 support(tarmac,'Arrival %02d'%(i+1),cx+422*cos(a),cy+422*sin(a),147,72)
for i in (-1,1):support(quay,'Guild dock '+('East' if i>0 else 'West'),cx+i*704,-5060,338,104,True)


# Central viaduct. The original street, shelters, lamps and Drays run below its open arcade.
h=73.64
b=Kit(walk,'Processional way',cx,cy)
b.slab(umber,0,0,h-10,1470,88,5,10,1.008)
b.slab(dark,0,0,h-5,1486,99,4,13)
b.slab(bone,0,0,h-1,1488,104,1,13)
b.box(ash,0,0,h,1476,68,.069)
b.box(tan,0,0,h+.07,1475,22,.04)
for i in range(-43,44):
 for k in [-1,1]:
  b.box(brass,i*16,k*16,h+.11,8,1.1,.069)
  b.box(linen,i*16,k*27,h+.11,15.55,10.5,.08)
for k in (-1,1):
 b.box(brass,0,k*50,h-3.8,1455,1.6,1.85)
 b.box(lit,0,k*49.9,h-2,1456,.9,.41)
 b.box(umber,0,k*34,h+.01,1456,2.1,.22)
 for lo,hi in [(-647,-406),(-325,-51),(51,325),(406,647)]:
  for m,dy,ht,w in [(bone,0,2.6,0),(brass,2.6,.35,1)]:
   b.box(m,(lo+hi)*.5,k*49,h+dy,hi-lo,4.2+w,ht)
 for i in range(-9,10):
  x=67*i
  # flared abutments sit beyond the lamp row
  b.slab(umber,x,k*55,1,25,15,5,3,.92)
  b.slab(hall,x,k*55,6,22,13,30,2,.66,0,-k*3)
  b.slab(bone,x,k*52,36,14.6,8.65,28,1.7,1.97,0,-k*9.5)
  b.beam(tan,(x,k*61,5),(x,k*56,36),4,2)
  b.beam(tan,(x,k*56,36),(x,k*50,64),4,2)
  for t in (-1,1):
   b.beam(hall,(x+4*t,k*52,36),(x+26*t,k*44,65),6,5)
  b.box(brass,x,k*45,60,31,15,2.5)
  b.box(bar,x,k*56.8,38,1.2,.84,5)
for j in (-1,1):
 for k in (-1,1):
  x=j*422*cos(pi/6)
  b.box(iron,x,k*58,h-8,70,32,6)
  b.box(bone,x,k*58,h-2,66,30,2)
  b.box(tan,x,k*57,h+.005,51,29,.12)
  for q in [-1,1]:
   b.box(brass,x+q*30,k*59,h,2.4,23,2.2)
   b.box(low,x+q*30,k*59,h+2.2,1,23,.28)
 # clerestory, split roof and graduated portals
 for i in range(12):
  x=j*(178+i*40)
  for k in (-1,1):
   b.slab(umber,x,k*37,h,8,8,2,1)
   b.slab(hall,x,k*37,h+2,6,6,13,1,.83)
   b.beam(bone,(x,k*37,h+14),(x,k*20,h+28),5,5)
   b.beam(brass,(x,k*40,h+14),(x,k*21,h+30),2,1.2)
   b.box(iron,x,k*36,h+10,6.5,7,2)
  b.box(tan,x,0,h+27,5,46,3.4)
 for k in (-1,1):
  b.box(dark,j*398,k*30,h+15,475,24,2)
  b.box(green,j*398,k*30,h+17,476,21,1.4)
  b.box(brass,j*398,k*41,h+16,476,1.6,2)
  b.box(low,j*398,k*40.9,h+15,476,1.2,.62)
  b.box(bone,j*398,k*19,h+27,479,4,4.5)
  b.box(brass,j*398,k*20,h+31,479,3,1)
 b.box(glass,j*398,0,h+29,472,36,1)
 for i in range(23):
  b.box(tan,j*(178+20*i),0,h+30,2,36,.91)
# opposite lift cores, nested within the two north/south bridges
for k in [-1,1]:
 b.slab(dark,0,k*166,h-10,83,244,8,7)
 b.box(bone,0,k*165,h-2,87,243,2)
 b.box(tan,0,k*163,h+.093,49,241,.1)
 for j in (-1,1):
  b.box(hall,j*41,k*166,h,4,236,3)
  b.box(brass,j*41,k*166,h+3,4,236,.61)
  for n in range(5):
   b.box(lit,j*41,k*(73+n*43),h+3.61,2,13,.65)
  b.slab(hall,j*31,k*248,1,14,16,43,2,.76)
  b.slab(bone,j*31,k*248,44,11,12,20,2,1.6)
b.flush()


# Each pylon has a walk-through portico at deck height, twin piers, a recessed observation chamber
# and an angled crown. Thin bronze blades pick up the sunlight on both the long and short elevations.
def pylon(c,name,x,y,z0,a,scale=1):
 b=Kit(c,name,x,y,z0,a)
 def flank(m,x0,y0,levels,c=3):
  b.rings(m,[[(x0+i+dx,y0+j+dy,z) for i,j in octagon(w,d,c)] for z,w,d,dx,dy in levels])
 for j in [-1,1]:
  X0=j*42
  flank(clay,X0,0,[(.9,66,104,0,0),(12,63,98,0,0),(53,48,77,-j*4,0),(67,53,84,-j*3,0)],8)
  b.slab(umber,X0,0,1,68,108,7,10,.96)
  b.slab(brass,X0,0,8,65,103,1.7,10)
  b.slab(dark,X0,0,66,56,83,8,6)
  flank(hall,X0,0,[(73,49,89,0,0),(103,44,80,0,0),(143,46,73,-j*5,0),(204,36,63,-j*8,6),(235,31,51,-j*9,10)],5)
  flank(bone,X0,-34,[(73,19,29,j*18,0),(115,17,27,j*14,0),(185,16,21,j*6,6),(246,14,15,j*3,19)],2)
  flank(tan,X0,0,[(75,19,48,j*18,0),(162,17,42,j*10,6),(240,15,32,j*3,9)],2)
  flank(bone,X0,36,[(73,17,27,j*18,0),(159,17,25,j*8,0),(240,14,12,j*3,0)],2)
  for sign in [-1,1]:
   b.beam(brass,(j*65,sign*39,75),(j*51,sign*27+9,235),2,3)
   b.beam(tan,(j*72,sign*32,9),(j*60,sign*25,63),6,4)
   b.beam(dark,(j*59,sign*31,9),(j*53,sign*25,65),9,6)
   b.beam(bone,(j*57,sign*47,8),(j*51,sign*36,65),5,8)
  for m,w,d,z,ht in [(dark,25,52,102,110),(brass,18,53,113,92),(green,15,54,115,88)]:
   b.box(m,j*34,-19,z,w,d,ht)
  b.plate(maroon,j*34,-46.15,117,12,.65,14,1)
  b.emblem(j*34,-46.8,184,6.1)
  for z in (146,150,154):b.box(brass,j*34,-46.44,z,8,.92,.81)
  # Shaded, deeply fluted side windows
  for n in range(-2,3):
   b.beam(glass,(j*68,n*7,87),(j*54,n*5+7,222),5.8,5)
   b.beam(brass,(j*70,n*7+2.9,87),(j*56,n*5+9.5,222),1.5,1.9)
   for z in (96,121,146,171,196):
    t=(z-87)/135
    b.box(tan,j*(70.5-14*t),n*(7-2*t)+7*t,z,2,6.5,2)
    if (n+z)%3!=0:b.box(low,j*(71.45-14*t),n*(7-2*t)+7*t,z+1.08,1.5,2,.77)
  b.box(brass,j*45,-10,245,10,10,3)
  b.drum(lit,j*45,-10,248,2.1,2.6)
 b.slab(dark,0,0,42,68,72,24,4)
 b.slab(tan,0,0,65,110,86,8,6)
 b.slab(dark,0,0,102,66,56,103,5)
 b.slab(glass,0,0,110,43,64,96,3)
 b.slab(tan,0,0,105,70,88,5,6)
 for j in range(-3,4):
  b.box(brass,4.5*j,-33,111,1.35,4,104)
  b.box(iron,4.5*j,32,111,1.3,4,88)
  b.box(low,4.5*j,-35,118+abs(j)*6,.88,1,48-abs(j)*6)
 b.slab(dark,0,3,202,98,79,15,9,.97)
 b.slab(brass,0,3,217,98,79,2.1,8)
 b.slab(glass,0,3,219,89,76,10,6,1.06)
 for i in (-1,1):
  for t in range(-7,8):b.box(tan,t*5.8,3+i*39,219,1.1,3,10)
  b.box(ice,0,3+i*39,227,78,1.5,.93)
 b.slab(bone,0,4,229,101,85,7,8,1.08)
 b.slab(tan,0,4,236,110,92,3,8)
 b.slab(umber,0,4,239,75,68,7,6,.85)
 b.slab(brass,0,4,246,63,55,2.5,5,.9)
 b.slab(dark,0,4,248.5,31,45,6,4,.76)
 b.tube(brass,(0,4,254),(0,4,283),1.55,.39)
 b.drum(bar,0,4,282,.81,2)
 if scale!=1:
  for m,(v,f) in b.b.items():
   v[:]=[(x+(xx-x)*scale,y+(yy-y)*scale,z0+(zz-z0)*scale) for xx,yy,zz in v]
 b.flush()
for k in (-1,1):
 pylon(spire,'Solar gate '+str(k),cx,cy+151*k,0,0 if k==1 else pi)
# A bronze annulus at the crossing. Layered ribs converge into the upper chambers of both piers.
b=Kit(spire,'Oculus • Meridian',cx,cy)
def iris(m,r,w,t,z):
 n=128
 b.rings(m,[[(d,q*cos(i*tau/n),z+q*sin(i*tau/n)) for i in range(n)] for d,q in [(-t,r),(t,r),(t,r+w),(-t,r+w),(-t,r)]],False)
for j in [-1,1]:
 for k in [-1,1]:
  b.beam(tan,(k*19,j*119,195),(k*9,j*33,144),9,13)
  b.beam(bone,(k*19,j*113,156),(k*10,j*42,144),7,8)
  b.beam(brass,(k*23,j*118,187),(k*7,j*43,149),4,3)
 b.box(umber,0,j*87,153,36,65,8)
 b.box(brass,0,j*87,161,37,66,1.5)
 b.box(dark,0,j*87,162.5,27,66,4)
 b.box(brass,0,j*83,166.5,26,62,2)
iris(umber,48,12,10,174)
iris(bone,55,6,11,174)
iris(brass,47,4,12.4,174)
iris(brass,58,1.8,12,174)
iris(low,46.7,.55,10,174)
iris(brass,40,1.8,4,174)
for j in range(24):
 a=j*pi/12
 for sign in [-1,1]:
  b.beam(brass,(sign*3,41*cos(a),174+41*sin(a)),(sign*12,54*cos(a),174+54*sin(a)),1.4,1.4)
b.flush()


# Lift halls at each end of the viaduct. The road passes between them.
def terminal(c,n,x,y,a,Z,w=1):
 b=Kit(c,n,x,y,0,a)
 for k in [-1,1]:
  d=86*k
  b.slab(umber,0,d,1,99,66,8,9,.96)
  b.slab(tan,0,d,9,96,63,4,8)
  b.slab(hall,0,d,13,94,60,Z-13,8,.86,0,-5*k)
  b.slab(dark,0,d-k*5,Z-8,88,54,8,6)
  b.slab(tan,0,d-k*5,Z-3,91,57,3,6)
  b.slab(iron,0,d-k*5,Z,82,47,39,6)
  b.slab(glass,0,d-k*5,Z+18,86,48,11,6)
  b.slab(bone,0,d-4*k,Z+29,97,59,8,8,1.11)
  b.slab(brass,0,d-4*k,Z+37,109,66,3,9)
  b.slab(clay,0,d-4*k,Z+40,82,46,7,7,.78)
  b.slab(green,0,d-4*k,Z+47,63,35,3,3)
  for j in [-1,1]:
   b.box(dark,45*j,d,10,7,30,Z+8)
   b.box(green,49*j,d,23,2.4,20,Z-9)
   b.box(brass,50*j,d,19,2.1,21,4)
   for i in (-1,1):
    b.beam(bone,(j*48,d+22*i,11),(j*40,d-k*5+19*i,Z+31),8,9)
    b.beam(brass,(j*49,d+i*13,12),(j*49,d+i*13,Z+19),2,2)
   b.box(low,50.2*j,d,Z+7,1.8,3,5)
  for i in range(-3,4):
   b.beam(tan,(i*11,k*117,7),(i*10,k*109,Z+33),5,6)
   b.box(brass,i*10,k*56,Z,2,3,29)
  b.box(iron,0,57*k,Z,45,18,18)
  for i in [-1,1]:
   b.box(brass,i*12,47*k,Z,1.4,3,16)
  b.box(bar,0,47*k,Z+16,25,2,.65)
 b.box(umber,0,0,Z+25,68,130,6)
 b.box(brass,0,0,Z+24,66,130,1)
 b.box(bone,0,0,Z+31,73,135,4)
 b.box(tan,0,0,Z+35,74,136,1)
 for i in range(-4,5):
  b.box(hall,0,i*11,Z+36,65,7,4)
 b.flush()
for j in [-1,1]:
 terminal(arch,'Arrivals hall '+str(j),cx+675*j,cy,pi if j<0 else 0,h)
 x=cx+j*704
 # Lower freight boulevard to high side pads
 terminal(quay,'Guild customs '+str(j),x,-4666,pi/2,105.74)
 b=Kit(quay,'Guild ramp '+str(j),x,-4666)
 b.box(umber,0,-5,119-28,119,121,11)
 b.box(bone,0,-5,102,116,120,3.74)
 b.box(tan,0,-6,105.74,64,119,.12)
 for k in [-1,1]:
  b.box(brass,k*50,-7,105.74,4,113,2.2)
  b.box(low,k*50,-7,107.94,1.3,108,.3)
 b.flush()
# Faceted landing perimeter, illuminated wayfinding lines and paired entrance causeways to the terminal.
b=Kit(yard,'Apron brasswork',cx,cy)
for k in [-1,1]:
 for j in (-1,1):
  for d,m,w in [(228,ash,39),(250,brass,1.6),(206,brass,1.6)]:
   b.box(m,j*d,k*257,1.011,w,396,.06)
  for i in range(12):b.box(tan,228*j,k*(80+i*33),1.071,34,1,.05)
  for m,n0,width in [(ash,321,36),(brass,303,1.5),(brass,339,1.5)]:
   b.box(m,j*491,k*n0,1.006,115,width,.068,j*k*pi/4)
 for d in [-1,1]:
  x=k*517
  y=d*85
  b.slab(ash,x,y,1,106,25,2,5)
  for i in range(-4,5):b.slab(tan,x+i*10,y,3,6,15,2,1,.86)
b.flush()

# The lower road is sheltered from sun. Lit coffers and inlaid ceiling ribs mark each bay.
b=Kit(walk,'Arcade • lanterns and coffered soffit',cx,cy)
for i in range(-9,10):
 x=i*67
 b.box(clay,x,0,h-12.9,9,86,3.3)
 b.box(brass,x,0,h-13.2,5,67,.45)
 b.box(low,x,0,h-13.44,2.2,49,.33)
 for j in [-1,1]:
  b.beam(tan,(x,j*40,54),(x,j*26,h-11),6,6)
  b.box(iron,x,j*47,25,7,3,12)
  b.box(lit,x,j*45.45,26,3.1,2,9)
  b.box(brass,x,j*45.95,34,6,3.3,1.5)
  b.box(brass,x,j*45.95,25,6,3.3,1.5)
  b.box(iron,x,j*19,h-12,66,4,2.15)
  b.box(lit,x,j*19,h-12.3,53,2.3,.6)
# Rosette laid into the central raised crossing
b.drum(umber,0,0,h+.199,39,.11,72)
for r,w,m in [(37,1.2,brass),(34,.58,bone),(22,1,brass),(12,2,tan)]:b.tor(m,0,0,h+.312,r,w,96)
for n in range(24):
 a=n*pi/12
 b.box(hall,28*cos(a),28*sin(a),h+.315,9,2 if n%3 else 4,.09,a)
for j in [-1,1]:
 # Partially screened observation balconies at the two ends
 x=j*729
 b.box(hall,x,0,h,4,99,3.2)
 b.box(brass,x,0,h+3.2,4,99,.58)
 b.box(lit,x+j*2,0,h+1.75,1,87,.48)
 for k in [-1,1]:
  b.box(hall,j*714,50*k,h,34,5,3.2)
  b.box(brass,j*714,50*k,h+3.2,34,5,.58)
  b.slab(tan,j*730,k*46,37,13,13,h-37,2,.82)
  b.slab(bone,j*729,k*46,h,11,11,22,2,.76)
  b.beam(tan,(j*730,k*46,h+21),(j*705,k*46,h+32),6,8)
  for n in range(5):b.box(iron,j*727,k*(6+7*n),h+3.5,3,1.4,15)
 b.box(tan,j*727,0,h+18.5,7,92,2)
 b.box(umber,j*727,0,h+20.5,8,95,3)
 b.box(brass,j*727,0,h+23.5,9,96,.82)
 b.box(green,j*715,0,h+25,33,95,2)
 for k in (-1,1):b.box(brass,j*716,45*k,h+24,36,4,4)
 for k in (-1,1):
  # Architectural relief is inset onto the two original passenger halls, outside the lanes
  for i in range(-6,7):
   x=j*893+i*20
   b.box(iron,x,k*76,2.1,9,5,14.8)
   b.box(brass,x,k*73.15,15.3,9,1.1,.71)
   b.box(low,x,k*72.99,14.65,8,1.1,.6)
   for l in (-1,1):
    b.box(hall,x+6.8*l,k*74,1,1.8,6.2,18.3)
    b.box(brass,x+6.8*l,k*70.8,2.8,.57,.66,14.2)
   b.box(green,x,k*79,21,15,10,5)
   for e in (-2,-1,0,1,2):b.box(tan,x+2.7*e,k*73.8,21,.65,1,5)
  b.box(tan,893*j,77*k,26,259,10,2)
  b.box(brass,893*j,72*k,27.4,259,1.4,1)
  b.box(glass,893*j,k*83,31,249,15,6.6)
  for i in range(-18,19):
   b.box(hall,893*j+6.7*i,k*75.5,30,1.6,3.9,9)
  b.box(tan,j*893,k*78,38,254,14,2.3)
  b.box(brass,j*893,k*70.8,38.1,254,1.2,.6)

b.flush()

def section_mesh(name,kit,bevel=0):
 vs=[];fs=[];idx=[];materials=[]
 for m,(v,f) in kit.b.items():
  base=len(vs);vs.extend(v);fs.extend([tuple(j+base for j in face) for face in f]);idx.extend([len(materials)]*len(f));materials.append(m)
 mesh=D.meshes.new(name);mesh.from_pydata((np.array(vs)/U).tolist(),[],fs)
 for m in materials:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(idx,np.int32));mesh.update()
 return mesh

# Replace the rectangular post and canopy pairs by vertex island, retaining everything else in the concourse.
import bmesh
shelters=group('427 | Wind shades • linked street furniture',root)
removed=0
for o in geo(gid(325)):
 if not o.name.startswith('Gates • customs depot |') or not o.name.endswith(('Pale dune plaster','Saffron lining')):continue
 p=pts(o)
 u,v=abs(p[:,0]-cx),abs(p[:,1]-cy)
 pick=np.isclose(v,29.5,atol=.01)|np.isclose(v,34.5,atol=.01) if 'Pale dune' in o.name else ((abs(v-19)<.01)|(abs(v-37)<.01))&(p[:,2]>10.24)&(p[:,2]<11.26)
 print('Remove simple shelters',o.name,pick.sum(),flush=True)
 assert pick.sum()==768
 removed+=pick.sum()
 assert pick.all()
 o.hide_render=True;o.hide_viewport=True
 audit['modified'].append(o.name)
assert removed==1536
# Linked shade kits with bifurcated piers, pleated canopies, fin screens, three-seat benches and backlit route glyphs.
def shade(d):
 b=Kit(shelters,'Sun vault')
 for j in (-1,1):
  x=j*8.65
  b.slab(umber,x,0,0,2.64,3.09,.35,.38,.92)
  b.slab(tan,x,0,.35,2.4,2.9,.75,.3,.78)
  b.slab(brass,x,0,1.10,1.94,2.36,.13,.22)
  b.slab(bone,x,0,1.23,1.68,2,4.1,.28,.71,-j*.34,0)
  b.box(green,x,1,1.36,.75,.22,3.6)
  b.box(bar,x,1.15,3,.105,.21,1.7)
  for sign in (-1,1):
   b.beam(hall,(x-j*.28,sign*.48,4.47),(x,sign*3.8,7.46),.81,.66)
   b.beam(brass,(x-j*.28,sign*.74,4.43),(x,sign*3.86,7.24),.23,.19)
   b.beam(tan,(x,sign*2.46,6.17),(x,sign*6.8,7.12),.41,.4)
   b.beam(brass,(x,.15,4.76),(x+j*sign*3.63,.15,7.26),.39,.36)
  b.box(iron,x,0,6.96,.74,15.1,.56)
  b.box(green,x,0,7.27,1,15.41,.31)
  b.box(lit,x,0,6.84,.17,12,.17)
  b.box(brass,x,0,5.09,1.62,1.91,.28)
  # seating banks face the kerb
  for t in (-1,1):
   p=j*(4.15+t*1.55)
   b.box(iron,p,0,0,.27,.89,.43)
   b.box(tan,p,0,.41,.33,1.01,.31)
  b.slab(umber,j*4.15,0,.56,4.22,1.08,.19,.13)
  for i in range(-2,3):
   p=j*4.15+.82*i
   b.slab(linen,p,.1,.74,.785,.87,.12,.072)
   b.beam(green,(p,-.42,.63),(p,-.61,1.48),.72,.14)
  for i in [-1,0,1]:b.box(brass,j*4.15+i*2.09,.09,.82,.095,.83,.35)
  for r in range(13):
   p=j*(2.17+r*.376)
   b.box(tan,p,-1.32,.22,.172,.47,4.3+(.35 if r%2 else 0),.36)
  b.box(dark,j*4.44,-1.32,.025,5.15,.6,.29)
  b.box(brass,j*4.44,-1.32,4.48,5.15,.64,.28)
  b.box(dark,j*4.44,-1.32,4.8,5.15,.48,.3)
 # Cantilevered edges in three tapering planes
 for u in range(-6,7):
  x=u*2
  for k in (-1,1):
   run=(7.35+.94*(abs(u)/6)**2)*k
   b.beam(green if d==0 else maroon,(x,0,8.4),(x,run,7.31),1.98,.37)
   b.beam(tan,(x,0,8.14),(x,run,7.06),1.97,.19)
   b.beam(brass,(x-.974,0,8.56),(x-.974,run,7.49),.079,.17)
   b.box(brass,x,run,6.99,2.06,.37,.65)
   b.box(linen,x,run,6.61,1.94,.21,.38 if u%2 else .49)
   b.box(bar,x,run*.82,7.03,1.91,.25,.13)
   b.beam(iron,(x-.93,k*.1,8.02),(x-.93,run,6.94),.13,.26)
 b.box(tan,0,0,8.31,26.55,.84,.51)
 b.box(brass,0,0,8.82,26.59,.36,.14)
 for j in (-1,1):
  b.box(dark,0,j*4.9,5.32,5.17,.37,1.56)
  for k in (-1,1):
   b.box(brass,k*2.31,j*4.9,6.4,.11,.2,1.16)
   b.box(brass,0,j*4.9,6.76 if k==1 else 5.25,5.36,.42,.137)
   b.box(lit,k*1.45,j*5.1,5.82,.8,.08,.123)
   b.beam(bar,(k*.82,j*5.11,6.4),(0,j*5.11,5.79),.103,.103)
 return section_mesh('Transit | Wind shade '+str(d),b)
sets=[shade(i) for i in range(2)]
for k in (-1,1):
 for j in range(24):
  x=cx+k*(230+37*j)
  for t in [-1,1]:
   if j in (13,14,23):continue # occupied by the existing terminal gate
   o=obj(shelters,'Shelter %d %d %d'%(k,j,t),sets[int(j%6==2)])
   o.location=pos(x,cy+31.0*t,1.117);o.rotation_euler.z=pi if t==1 else 0
audit['shelters']=len(shelters.objects)

for o in root.all_objects:
 o.parent=hub;o.matrix_parent_inverse=hub.matrix_world.inverted()
bpy.context.view_layer.update()
s['High Harbour']=json.dumps(audit)
print('Harbour',len(geo(root)),len(audit['modified']),flush=True)
assert not DEST.exists(),DEST
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True)
print(DEST,hashlib.sha256(DEST.read_bytes()).hexdigest())
