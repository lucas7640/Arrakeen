from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def gid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def pts(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 M=np.array(o.matrix_world)
 return (a.reshape(-1,3)@M[:3,:3].T+M[:3,3]-[X,Y,0])*U
rot=pi/18;rt=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def loc(p):return p@rt
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)

def extent(v):return np.round(np.r_[v.min(0),v.max(0)],2).tolist()

# Arrakeen 1.22.1 • East quarter. Run headless on 1.21.0 with -- --save for a separate checkpoint.
assert Path(D.filepath).stem=='Arrakis_1_21_0_House_Colors'
dest=out/'Arrakis_1_22_1_East_Quarter.blend'
folder=out/'Quarter1221';folder.mkdir(exist_ok=True)
if '--save' in sys.argv:assert not dest.exists()
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
gold=D.materials['Basin | Gold inlay']
indigo=mat('Indigo linen',(.052,.112,.17));madder=mat('Madder',(.38,.077,.037));ochre=mat('Cumin',(.72,.31,.062));jade=mat('Tarnished copper',(.043,.207,.2));copper=mat('Beaten copper',(.44,.175,.067),0,.35)
shell=mat('Buff render',(.64,.422,.267));pave=mat('Packed silt',(.436,.256,.155))
root=group('370 | EAST QUARTER   •   1.22')
streets=group('371 | Lanes and cross streets',root)
housing=group('372 | Court houses • linked roofs',root)
blocks=group('373 | Stepped tenements • shared courts',root)
water=group('374 | Water houses • covered condensers',root)
ward=group('375 | Ward watch • shaded towers',root)
rescue=group('376 | Fire houses • sand tenders',root)
shops=group('377 | Caravan courts and workshops',root)
market=group('378 | Souks • palace and avenues',root)
library=group('379 | Courtyard masters • instance sources',root)
rng=random.Random(12207);pick=rng.choice;rand=rng.uniform
def attr(d,n):
 a=np.empty(3*len(d.vertices),np.float32)
 if n=='position':d.vertices.foreach_get('co',a)
 else:d.attributes[n].data.foreach_get('vector',a)
 return a.reshape((-1,3))
def pdata(n,v,r,scale):
 d=D.meshes.new(n);d.vertices.add(len(v));d.vertices.foreach_set('co',np.asarray(v,np.float32).ravel())
 for name,data in [('Rotation',r),('Scale',scale)]:
  a=d.attributes.new(name,'FLOAT_VECTOR','POINT')
  a.data.foreach_set('vector',np.asarray(data,np.float32).ravel())
 d.update();return d
def plant(c,n,ng,rows):
 a=np.array(rows)
 d=pdata(n,[pos(x,y,0) for x,y in a[:,:2]],np.c_[np.zeros((len(a),2)),a[:,2]],a[:,3:])
 o=obj(c,n,d);o.modifiers.new('Linked buildings','NODES').node_group=ng
 return o
# One metre occupancy raster. Ground is clear on the inside of the former landing reserve.
board=np.zeros((3550,3650),bool)
def plot(x,y,w,d,a,force=False,margin=0.):
 x-=2900;y-=100
 u=cos(a);v=sin(a);w=w/2+margin;d=d/2+margin
 rx=abs(u)*w+abs(v)*d;ry=abs(u)*d+abs(v)*w
 i=max(0,floor(x-rx));j=max(0,floor(y-ry));q=board[j:max(j,ceil(y+ry)+1),i:max(i,ceil(x+rx)+1)]
 if q.size==0:return False
 if not force and q[int(round(y))-j,int(round(x))-i]:return False
 X0=np.arange(i,i+q.shape[1])-x;Y0=np.arange(j,j+q.shape[0])[:,None]-y
 mask=(np.abs(X0*u+Y0*v)<=w)&(np.abs(Y0*u-X0*v)<=d)
 if not force and np.any(mask&q):return False
 q|=mask;return True
removed=0
for i in (111,112):
 for o in gid(i).objects:
  assert o.matrix_world==Matrix.Identity(4)
  p=pts(o);x,y=p[:,:2].T
  change=(x>3830)&(x<5920)&(y>500)&(y<2800)
  if change.any():
   removed+=int(change.sum())
   o.data=pdata(o.name+' • preserved',*[attr(o.data,n)[~change] for n in ['position','Rotation','Scale']])
  p=p[~change];x,y=p[:,:2].T
  for j in np.where((x>3100)&(x<6200)&(y>210)&(y<3080))[0]:
   sc=o.data.attributes['Scale'].data[j].vector;t=o.data.attributes['Rotation'].data[j].vector.z
   plot(x[j],y[j],abs(sc.x)*42,abs(sc.y)*34,t,True,2.5)
print('Relocated old plots',removed,flush=True)
# Reserve edge buildings and retained service paths. Sample footprint above the paving.
for i in (81,82,83,84,85,115,120,121,161):
 for o in gid(i).objects:
  if o.type!='MESH' or o.hide_render:continue
  p=pts(o);x,y,z=p.T
  sel=(x>3100)&(x<6180)&(y>250)&(y<3120)
  if i not in (115,161):sel&=z>1
  for x,y in np.unique((p[sel,:2]/8).round(),axis=0)*8:
   r=12 if i in (115,161) else 25
   plot(x,y,r,r,0,True)
roads=[]
b=Batch(streets,'Quarter • paved lanes')
def ribbon(points,w,existing=False):
 p=np.array(points,dtype=float)
 q=np.vstack((2*p[0]-p[1],p,2*p[-1]-p[-2]))
 res=[]
 for a,h,k,d in zip(q,q[1:],q[2:],q[3:]):
  t=np.linspace(0,1,ceil(np.linalg.norm(k-h)/12),endpoint=False)[:,None]
  res.extend(h+(k-h)*t*t*(3-2*t)+.5*t*(1-t)*((1-t)*(k-a)-t*(d-h)))
 p=np.vstack((res,p[-1]))
 if not existing:
  z=.032+len(roads)*.0017
  b.line(wood if w>=15 else shell,p,w,z)
  b.line(road if w>=15 else pave,p,w-1.35,z+.0012)
  if w>22:b.line(cream,p,w*.18,z+.0026)
 for (x,y),(u,v) in zip(p,p[1:]):
  plot((x+u)/2,(y+v)/2,hypot(u-x,v-y)+3,w+4,atan2(v-y,u-x),True)
 dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 roads.append((p,w,dist))
# Keep the existing boulevards and extend the abandoned links into the adjoining street fabric.
ribbon([(3370,1610),(5920,1610)],33,True)
ribbon([(4810,520),(4810,2790)],33,True)
ribbon([(3930,1966.4),(5890,2397.6)],33,True)
ribbon([(3830,310),(3830,1610)],33,True)
ribbon([(3200,310),(3181,980),(3198,1340),(3240,1510),(3310,1608),(3370,1610)],69,True)
ribbon([(5919,1610),(5980,1615),(6058,1640)],21)
ribbon([(4810,2789),(4798,2890),(4740,2960),(4715,3075)],18)
ribbon([(3931,1966.6),(3750,1936),(3515,1820),(3370,1610)],24)
ribbon([(5889,2397.4),(5945,2405),(5980,2335),(5930,2130),(5975,1890),(5978,1615)],16)
ribbon([(4810,521),(4940,477),(5235,460),(5630,568),(5895,660),(6060,639)],21)
# Lower fan of streets and several short transverse cuts.
ribbon([(3200,1110),(3500,1150),(3830,1285),(4110,1300),(4335,1210),(4540,1100),(4810,1070),(5160,1140),(5510,1330),(5720,1360),(6100,1340),(6180,1375)],16)
ribbon([(3200,366),(3500,473),(3830,568),(4060,735),(4300,825),(4560,806),(4810,715),(5110,670),(5490,781),(5800,963),(6062,899)],13)
ribbon([(3490,425),(3500,700),(3440,957),(3500,1150),(3640,1360),(3650,1610)],10)
ribbon([(3829,1014),(4085,1100),(4420,1320),(4570,1611)],10)
ribbon([(3970,220),(4060,735),(4100,983),(4005,1269),(4015,1610)],12)
ribbon([(3828,402),(4150,483),(4380,485),(4640,419),(4810,520)],10)
ribbon([(4573,434),(4405,682),(4335,940),(4335,1210),(4250,1610)],14)
ribbon([(4560,806),(4628,1005),(4540,1100),(4515,1450)],8)
ribbon([(5110,460),(5174,823),(5160,1140),(5015,1415),(5000,1610)],10)
ribbon([(5460,510),(5490,781),(5565,1080),(5510,1330),(5360,1610)],14)
ribbon([(5815,624),(5800,963),(5750,1180),(5720,1360),(5845,1610)],10)
ribbon([(4810,1325),(5110,1390),(5350,1480),(5605,1505),(5798,1480)],8)
ribbon([(3181,729),(3550,845),(3830,920),(4112,998),(4335,940)],9)
ribbon([(4810,887),(5180,943),(5360,1000),(5565,1080),(5770,1092),(5990,1224),(5980,1340)],9)
# North fan breaks the old square into curved perimeter blocks.
ribbon([(3320,1748),(3650,1740),(3980,1792),(4280,1880),(4590,1885),(4810,1820),(5120,1810),(5390,1890),(5740,2075),(5945,2074)],14)
ribbon([(3340,1895),(3460,2160),(3800,2340),(4110,2340),(4500,2220),(4810,2160)],13)
ribbon([(3350,2450),(3360,2700),(3630,2680),(3955,2560),(4200,2555),(4520,2640),(4810,2790),(5140,2815),(5410,2760),(5645,2650),(5945,2405)],16)
ribbon([(3350,2450),(3550,2420),(3680,2235),(3750,1936),(3700,1610)],12)
ribbon([(3210,2935),(3380,2905),(3670,2805),(4000,2815),(4220,2870),(4535,2815),(4810,2790)],9)
ribbon([(3975,2975),(4000,2815),(3955,2560),(4000,2300),(4040,1990),(3950,1610)],11)
ribbon([(4375,2990),(4300,2780),(4290,2390),(4380,2065),(4470,1610)],14)
ribbon([(4590,3013),(4535,2815),(4520,2640),(4640,2340),(4810,2160)],9)
ribbon([(3830,1610),(3750,1936),(3825,2220),(3780,2540),(3630,2680),(3560,2947),(3640,3006)],8)
ribbon([(4810,2465),(5050,2440),(5360,2530),(5580,2540),(5800,2320),(5940,2050)],11)
ribbon([(5030,1610),(5120,1810),(5190,2145),(5050,2440),(4960,2630),(5060,2890),(5140,2815)],15)
ribbon([(5310,1610),(5390,1890),(5435,2150),(5370,2445),(5410,2760),(5560,2910),(5750,2910),(5790,2870)],10)
ribbon([(5620,1610),(5590,1860),(5740,2075),(5760,2420),(5645,2650),(5740,2910)],12)
ribbon([(4810,2020),(5100,1980),(5390,2005),(5740,2075)],8)
ribbon([(5590,1820),(5975,1890),(6064,1894)],9)
ribbon([(3222,1512),(3318,1748),(3480,1820),(3515,1820)],9)
ribbon([(3360,2700),(3435,2840),(3520,2965)],9)
ribbon([(3780,2540),(3860,2640),(4000,2815)],7)
ribbon([(3955,2560),(4042,2480),(4290,2390)],7)
ribbon([(3350,2450),(3342,2240),(3460,2160)],9)
ribbon([(3830,568),(3910,462),(3970,405),(4150,483)],7)
b.flush()
def sample(i,t,side=1,off=0):
 p,w,l=roads[i];j=max(1,min(len(p)-1,int(l.searchsorted(t))))
 x,y=p[j-1]+(p[j]-p[j-1])*((t-l[j-1])/(l[j]-l[j-1]))
 a=atan2(*(p[j]-p[j-1])[::-1])+(pi if side<0 else 0)
 return float(x-sin(a)*off),float(y+cos(a)*off),float(a)


# Place small public institutions on real frontages. All share an inset shaded court.
facilities=[];housing_rows=defaultdict(list);baz=[];stalls=[]
def inside(x,y,w,d):
 r=max(w,d)*.54
 return 3218+r<x<6040-r and 344+r<y<2947-r and (x>3350+r or y<1540-r or y>2230+r)
def reserve(typ,i,t,side,w,d):
 for s0 in (side,-side):
  for dt in [0,35,-35,70,-70,105,-105,140,-140,175,-175,210,-210,245,-245,280,-280,315,-315]:
   if not 0<t+dt<roads[i][2][-1]:continue
   x,y,a=sample(i,t+dt,s0,roads[i][1]/2+d/2+10)
   if inside(x,y,w,d) and plot(x,y,w,d,a,margin=3):
    facilities.append((typ,x,y,a,w,d));return
 print('Site skipped',typ,i,t)
for i,t,side in [(0,657,-1),(2,1445,1),(10,1950,-1),(26,345,1)]:reserve('Water',i,t,side,102,78)
for i,t,side in [(0,1260,1),(10,365,-1),(2,260,1)]:reserve('Watch',i,t,side,78,62)
for i,t,side in [(1,275,1),(0,2080,-1),(26,845,1)]:reserve('Fire',i,t,side,105,76)
for i,t,side in [(0,225,1),(1,824,-1),(2,800,-1),(10,2334,1),(11,685,-1),(26,1805,1),(11,1310,-1),(24,405,1)]:reserve('Caravan',i,t,side,92,70)
for v in facilities:print('New site',v,flush=True)
def local(x,y,a,u,v):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
for i,t in [(0,345),(0,780),(1,680),(2,1160),(10,940),(10,2150),(24,599),(26,1140),(11,2230)]:
 for j in [-1,1]:
  for k in range(-2,3):
   x,y,a=sample(i,t+k*42,j,roads[i][1]/2+11.0)
   if inside(x,y,35,11) and plot(x,y,35,11,a,margin=1.7):
    baz.append((x,y,a))
# Housing made from continuous rows with different street depths. Fronts face the nearest lane.
def homes(i,side,band,spare=False):
 p,w,l=roads[i];t=rand(4,31);res=0
 while t<l[-1]:
  x,y,a=sample(i,t,side,w/2+band+22)
  if not (3210<x<6050 and 340<y<2950):t+=12;continue
  large=rand(0,1)<(.33 if w>=14 else .17)
  medium=rand(0,1)<.42
  opts=[]
  if not spare:
   if large:opts.extend([('great',rand(75,100),rand(54,72)),('court',rand(53,72),rand(40,51))])
   elif medium:opts.append(('court',rand(52,69),rand(39,51)))
   opts.append(('house',rand(35,49),rand(27,38)))
  opts.append(('house',rand(27,34),rand(22,28)))
  for typ,bw,bd in opts:
   x,y,a=sample(i,t+bw/2,side,w/2+band+bd/2+rand(6.4,8.2))
   if inside(x,y,bw,bd) and plot(x,y,bw,bd,a,margin=1.85):
    if typ=='house':
     key=rng.randrange(8);sc=(bw/42,bd/34,rand(.71,1.28))
    elif typ=='court':
     key=8+rng.randrange(4);sc=(bw/60,bd/45,rand(.86,1.09))
    else:
     key=12+rng.randrange(4);sc=(bw/87,bd/62,rand(.84,1.13))
    housing_rows[key].append((x,y,a,*sc))
    res+=1;t+=bw+rand(4.6,7.0);break
  else:t+=9 if spare else 8
 return res
order=[(i,side) for i in range(len(roads)) for side in [1,-1]]
order.sort(key=lambda v:-roads[v[0]][1])
for band in (0,50,92,136,178,223,264):
 for i,j in order:homes(i,j,band)
for band in (15,32,56,76,109,151,190,211,251,299):
 for i,j in order:homes(i,j,band,True)
print('Housing', {k:len(v) for k,v in sorted(housing_rows.items())},'Stalls rows',len(baz),'land used incl clearance',board[250:2840,360:3100].mean(),flush=True)


# Local metre geometry dispatch. Stucco wings taper into deep horizontal sun hoods.
class Lot:
 def __init__(self,b,x=0,y=0,a=0):self.b=b;self.x=x;self.y=y;self.a=a
 def xy(self,u,v):return local(self.x,self.y,self.a,u,v)
 def box(self,m,x,y,z,w,d,h,a=0):self.b.box(m,*self.xy(x,y),z,w,d,h,self.a+a)
 def drum(self,m,x,y,z,r,h,n=20,cap=False):self.b.drum(m,*self.xy(x,y),z,r,h,n,cap)
 def tor(self,m,x,y,z,r,w):self.b.tor(m,*self.xy(x,y),z,r,w)
 def prism(self,m,x,y,z,w,d,h,k=.09,f=.91):
  seg=[(k-.5,-.5),(.5-k,-.5),(.5,k-.5),(.5,.5-k),(.5-k,.5),(k-.5,.5),(-.5,.5-k),(-.5,k-.5)]
  self.b.rings(m,[[(*self.xy(x+i*w*t,y+j*d*t),q) for i,j in seg] for t,q in [(1,z),(f,z+h)]])
 def cloth(self,m,x,y,z,w,d,drop=.7):
  # Edges of cloth rise onto the frame, with a soft catenary across the span.
  v,f=self.b.b[m];k=len(v)
  for i in range(9):
   t=i/8
   for j in (-1,1):
    v.append((*self.xy(x+w*(t-.5),y+j*d/2),z-4*drop*t*(1-t)+.24*j))
   a=k+i*2
   if i:f.append((a-2,a,a+1,a-1))
 def vent(self,x,y,z,h,w,m):
  self.prism(m,x,y,z,w,w,h,.075,.79)
  self.box(dark,x,y,z+h,w*.78,w*.78,w*.6)
  for j in (-.38,0,.38):
   self.box(m,x+w*j,y,z+h,.115*w,w*.85,.67*w)
   if j:self.box(m,x,y+w*j,z+h,w*.83,.115*w,.67*w)
  self.box(cream,x,y,z+h+.60*w,w*.99,w*.99,.17*w)
def master(j):
 b=Batch(library,'');l=Lot(b);box=l.box
 f=j%4;big=j>=12;w,d=(87,62) if big else (60,45)
 m=[sand,shell,lime,sand][f];m2=[shell,lime,sand,earth][f]
 h1=([29,35,25,31] if big else [18,23,18,21])[f];h2=h1-3*(f%3+1)
 aw=[madder,awn,ochre,indigo][f]
 box(pave,0,0,-.1,w,d,.22)
 def wing(x,y,bw,bd,h,matl):
  l.prism(matl,x,y,.08,bw,bd,h,.04,.98)
  box(lime,x,y,h,bw*.99,bd*.99,.48)
  box(matl,x,y,h+.48,bw*.89,bd*.82,.19)
  for sign in (-1,1):
   for zz in np.arange(3.1,h-1.,4.1):
    box(wood,x,y+sign*bd*.496,zz,bw*.88,.42,1.12)
    box(matl,x,y+sign*bd*.5,zz+1.06,bw*.92,1.15,.26)
    box(wood,x+sign*bw*.496,y,zz,.52,bd*.76,1.1)
   for xx in np.linspace(-bw*.4,bw*.4,max(3,int(bw/4.3))):
    box(matl,x+xx,y+sign*bd*.488,.24,1.38,1.15,h-.4)
   for yy in np.linspace(-bd*.37,bd*.37,max(3,int(bd/5))):
    box(matl,x+sign*bw*.492,y+yy,.24,1.15,1.55,h-.4)
  for sign in [-1,1]:
   box(matl,x+sign*bw*.483,y,h+.46,.52,bd*.973,.87)
   box(matl,x,y+sign*bd*.475,h+.46,bw*.961,.56,.87)
  if h>20:
   l.prism(matl,x,y,h+.66,bw*.71,bd*.77,3.9,.04,.98)
   box(lime,x,y,h+4.55,bw*.73,bd*.78,.39)
   for yy in [-1,1]:
    box(wood,x,y+yy*bd*.38,h+2.1,bw*.51,.64,.94)
   if bw>30:
    for k in [-1,1]:
     box(m2,x+k*bw*.20,y,h+4.93,5.2,5.6,1.68)
     box(lime,x+k*bw*.20,y,h+6.61,5.6,5.8,.38)
    for k in range(3):
     l.cloth(aw,x-5,y+3*(k-1),h+7.11,10,2.9,1.1)
    for q in [0,-10]:
     box(wood,x+q,y,h+6.96,.19,9.14,.26)
     for yy in [-4.5,4.5]:box(wood,x+q,y+yy,h+4.92,.18,.18,2.54)
   elif bd>25:
    for k in [-1,1]:
     box(m2,x,y+bd*.21*k,h+4.93,bw*.58,bd*.24,2.9)
     box(lime,x,y+bd*.21*k,h+7.82,bw*.60,bd*.26,.49)
 span,wid=(18,17) if big else (13,12)
 wing(0,(d-span)/2-1,w-2,span,h1,m)
 for side in [-1,1]:
  height=h2 if side<0 else h1-3
  wing(side*((w-wid)/2-1),-span/2,wid,d-span-2,height,m if f%2 else m2)
  for y in [-d*.33,-d*.15,0]:
   box(wood,side*(w*.5-wid-1),y,2,.95,2.2,2.8)
  if side<0 or big:l.vent(side*(w*.5-wid/2-1),-d*.19,height+(4.88 if height>20 else .64),5,4.15,m)
 if big or f in (1,2):
  side=w/2-wid-1;bw=side-4.1
  for a in (-1,1):wing(a*(4.1+bw/2),-d/2+6.4,bw,10,h2-3,m2)
  box(m,0,-d/2+6.4,5.5,8.5,10,3.45)
  for a in (-1,1):box(wood,a*3.85,-d/2+1.35,.2,.52,.72,5.4)
 if f%2==0:
  l.drum(lime,w*.207,d*.305,h1+(6.93 if h1>20 else .64),4.8,3.3,14,True)
 for a in [-1,1]:
  x=a*(w*.5-wid-4.1)
  l.cloth(aw,x,0,7.9,6.4,12,1.25)
  for v in [-6,6]:box(wood,x-3.2*a,v,0,.26,.26,8.2)
 box(pave,0,0,.125,w*.32,d*.38,.12)
 l.drum(lime,0,0,.24,2.3,.78,12);l.drum(copper,0,0,1,1.91,.25,12)
 v=[];faces=[];mi=[]
 for idx,(matl,(vv,ff)) in enumerate(b.b.items()):
  off=len(v);v.extend([(x/U,y/U,z/U) for x,y,z in vv]);faces.extend([tuple(off+u for u in face) for face in ff]);mi.extend([idx]*len(ff))
 title=('Great court ' if big else 'Terraced court ')+str(f+1)
 d0=D.meshes.new(title);d0.from_pydata(v,[],faces)
 for matl in b.b:d0.materials.append(matl)
 d0.polygons.foreach_set('material_index',np.array(mi,np.int32));d0.update()
 templ=obj(library,title,d0);hide(templ)
 ng=gid(111).objects[0].modifiers[0].node_group.copy();ng.name='East • '+title
 next(n for n in ng.nodes if n.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value=templ
 return ng
for j,rows in sorted(housing_rows.items()):
 ng=master(j) if j>=8 else gid(111).objects[j].modifiers[0].node_group
 plant(blocks if j>=8 else housing,['House','Terrace','Great court'][int(j>=8)+int(j>=12)]+' • '+str(j+1),ng,rows)


# Street-side silhouettes, no contemporary lettering or imported models.
def civic(typ,x,y,a,w,d):
 col={'Water':water,'Fire':rescue,'Watch':ward,'Caravan':shops}[typ]
 b=Batch(col,typ+' • '+str(round(x))+' east');l=Lot(b,x,y,a)
 box=l.box;drum=l.drum;pr=l.prism;cloth=l.cloth
 box(pave,0,0,-.12,w,d,.27)
 box(pave,0,-d/2-4.9,-.03,30,10,.07)
 def pier(u,v,z,h,r,m):
  pr(m,u,v,z,r,r,h,.12,.69)
  box(lime,u,v,z+h,r*1.05,r*1.05,.6)
 def rib(u,v,z,w,h,n=8):
  for i in np.linspace(-w*.5,w*.5,n):
   pr(lime,i+u,v,z,1.18,2.25,h,.06,.79)
 def seal(u,v,z,m,k=1):
  box(m,u,v,z,4*k,.23,5.6*k)
  for j in [-1,1]:
   for h in [1.3,2.7]:
    box(cream,u+j*.73*k,v-.16,z+h*k,1.8*k,.13,.54*k,j*.46)
  box(gold,u,v-.2,z+4.1*k,.48*k,.18,.48*k)
 if typ=='Water':
  pr(shell,0,23,.15,94,25,10,.15,.95)
  box(jade,0,10.85,6,78,.91,1.3);rib(0,10.5,.16,78,10,14)
  for u in [-2.2,2.2]:
   box(dark,u,9.81,.15,4.3,.55,6.44)
   box(jade,u,9.42,.15,3.85,.41,6.08)
   box(copper,u,9.17,4.1,3.54,.13,.44)
  box(lime,0,8.4,6.51,10,4,1.02)
  box(lamp,0,6.35,6.82,3,.21,.17)
  box(lime,0,-9,.15,6.9,40,.22)
  for u in (-35,35):l.vent(u,23,10.1,11,8,lime)
  for u in (-23,23):
   drum(earth,u,-6,.14,17.6,5.1,32)
   drum(jade,u,-6,5,17.88,1.25,32)
   drum(lime,u,-6,6.25,18.1,.69,32)
   drum(sand,u,-6,6.91,17.2,5.4,32,True)
   drum(copper,u,-6,12.15,3.18,.92,22);l.tor(cream,u,-6,13.08,2.58,.27)
   for j in range(12):
    t=j*tau/12;box(shell,u+17.5*cos(t),-6+17.5*sin(t),.18,1.23,1.4,5.1,t)
   for t in (-1,1):
    box(copper,u+t*5,-26,.3,1.2,10,1);box(copper,u+t*5,-22,.7,1.2,2.1,2.8)
   box(earth,u,-31,.15,14,4,2.7)
  for u in [-18,18]:
   for k in range(6):box(jade,u+(k-2.5)*4.4,23,10.15,3.58,13,1.1)
   box(copper,u,23,11.27,27,.98,.49)
  for u in (-4,4):pier(u,-29,.13,9,2,sand)
  box(shell,0,-29,9,11,4,2.5);seal(0,-31.18,9.3,jade,.34)
  for u in (-44,44):
   for j in range(4):drum(jade,u,-24+8*j,.15,3.25,7,16);drum(lime,u,-24+8*j,7,3.38,1.3,16,True)
 if typ=='Watch':
  pr(shell,0,12,.16,74,32,13,.11,.91)
  box(dark,0,-2.77,8.3,60,2,1.32);rib(0,-4,.2,57,12.8,10)
  for u in (-23,23):
   pr(earth,u,-6,.15,24,34,10,.13,.84)
   pr(lime,u,-6,10,21,30,1.6,.12,.98)
   box(dark,u,-21.31,7,15,1.82,1.14)
   for v in [-1,1]:pier(u+v*8,-22,.2,10.5,2.55,shell)
  box(dark,0,-4.2,.2,13,.42,8.45)
  for j in (-1,1):
   box(copper,4*j,-4.53,.2,3,.4,8)
   pier(8.5*j,-14,.14,11.4,3.3,lime)
   seal(j*8.5,-15.64,4.45,indigo,.72)
  box(shell,0,-11,10.9,21,13,2.65)
  for u in (-3,0,3):box(lamp,u,-17.6,11.7,1,.28,.29)
  pr(lime,14,11,12.95,18,20,22,.17,.7)
  pr(indigo,14,11,34,14,16,1.7,.12,1.07)
  pr(shell,14,11,35.68,18,18,3.5,.13,1.20)
  pr(dark,14,11,39.12,17,17,2.37,.15,1.)
  for j in (-1,1):
   for k in (-1,1):box(sand,14+7*j,11+7*k,39,1.25,1.25,3)
  pr(lime,14,11,41.45,22,22,2.75,.16,.87)
  for u in [10.2,14,17.8]:
   box(indigo,u,3.00,20.4,1.15,3.10,11.8)
   box(copper,u,1.43,20.4,1.17,.12,1.16)
  for sign in [-1,1]:
   for h in [17,22,27]:
    for k in range(3):box(wood,14+sign*(8.68-.12*(h-14)),8+3*k,h,1.29,1.53,2.19)
   for u in [17,25]:
    cloth(indigo,u*sign,-9,14.26,7.68,10,1.42)
    for dx in [-3.8,3.8]:box(wood,u*sign+dx,-9,14.13,.18,10.25,.27)
    for v in [-14,-4]:
     for dx in [-3.8,3.8]:box(wood,u*sign+dx,v,11.38,.25,.25,3.42)
   for k in range(5):
    box(copper,sign*(16+3*k),-22.31,7,.29,.49,1.12)
  for u in [8,13,18]:
   box(copper,u,12,44,.34,.36,6+u*.25);drum(lamp,u,12,49.84+u*.25,.35,.44)
  for u in (-26,-17):l.vent(u,13,13,5,5,sand)
  for u in (-29,-23,-17,17,23,29):
   drum(shell,u,-27,.14,1.12,1.4);drum(indigo,u,-27,1.53,.92,.55)
 if typ=='Fire':
  # Frustum-banked apron, recessed shadows, low-profile sand carriers.
  pr(earth,0,21,.15,101,27,14.4,.06,.94)
  for u in (-28,-6,16):
   box(dark,u,6.98,.15,19,2.8,9.7)
   for j in (-1,1):
    box(rock,u+j*8.75,1,.2,.62,15,9.3)
    box(copper,u+j*7.8,5,.2,.52,1,9.4)
   box(shell,u,1,9.7,21,18,4.88)
   box(madder,u,-8.2,10.52,19.4,.69,1.4)
   for k in [-1,1]:box(lamp,u+7*k,-8.63,10.85,.86,.29,.33)
   for i in range(3):box(wood,u,1+i*3.8,14.65,15,2.34,.95)
  for u in (-39,-17,5,27):
   pr(sand,u,-1,.15,4.8,20,14.95,.07,.73)
   pr(earth,u,-10,.15,4,13,9.8,.08,.42)
  for u in (-28,-6,16):
   for sign in [-1,1]:
    box(wood,u+sign*7.82,-19,.16,.41,33,.03)
    box(shell,u+sign*7.22,-19,.16,.53,33,.03)
    for k in range(4):
     box(ochre,u+sign*7.24,-33+k*3,.2,.57,1.23,.02)
  for u in (-47,39):
   for v in (-15,-1,13):
    drum(shell,u,v,.15,5.9,14.4);drum(madder,u,v,11,6,2)
    for h in (2.2,8.4,13.4):drum(copper,u,v,h,6.03,.54)
    drum(copper,u,v,14.58,5.92,2.4,20,True)
  for j in range(3):
   l.vent(-26+j*20,22,14.5,5,6,earth)
  pr(sand,36,20,14.4,14,17,14,.07,.72)
  seal(36,11.56,17,madder,1.35)
  for u,v in [(-28,-20),(-6,-2),(16,-8)]:
   for j in [-1,1]:
    pr(rock,u+4.6*j,v,.19,2.7,15,2.2,.18,.87)
    pr(shell,u+4.6*j,v,2.19,3.1,16,1.12,.15,.83)
   pr(madder,u,v,1.38,9,16,2.4,.17,.96)
   pr(slate,u,v-4.83,3.72,7.42,6.3,2.22,.24,.67)
   pr(lime,u,v-4.1,5.89,6.73,5.46,.51,.2,.93)
   for i in [-1,0,1]:box(rock,u+1.05*i,v-7.99,2.07,.49,.25,1.36)
   box(copper,u,v-4.44,6.34,2.83,1.6,.32)
   for j in (-1,1):
    box(ochre,u+j*4.78,v-2,3.29,.96,8,.094)
    box(lamp,u+j*1.0,v-5.08,6.36,.82,.41,.38)
    box(lamp,u+2.51*j,v-7.84,2.37,.92,.32,.39)
    for i in [0,4.3]:
     drum(copper,u+2.1*j,v+i+.6,3.72,1.89,2.2,12)
     drum(earth,u+2.1*j,v+i+.6,5.94,1.93,.8,12,True)
 if typ=='Caravan':
  pr(earth,0,21,.15,87,21,11,.09,.94)
  rib(0,10,.15,75,10.85,12)
  box(wood,0,11,3,78,2.5,6)
  for j in [-1,1]:
   pr(shell,j*36,-5,.15,15,42,8.4)
   l.vent(j*32,22,11.1,3.6,5,sand)
  for j in range(6):
   u=-25+10*j;cloth(pick([ochre,awn,red,indigo]),u,-3,7.8,9.88,26,1.8)
   for v in [-16,10]:box(wood,u-5,v,.15,.41,.41,8)
   for v in [-12,1]:box(wood,u,v,.15,6,3,2)
  for v in [-16,10]:box(wood,30,v,.15,.41,.41,8)
  for j in [-1,1]:
   box(wood,j*36,-25.68,.15,7,1.1,5.7)
   box(lime,j*36,-26.3,5.79,10,2.5,1)
   for v in [-17,-7,3]:
    box(shell,j*36,v,8.46,10,6.7,.8)
    box(wood,j*36,v,9.25,7.8,4.2,.25)
   for k in range(5):
    for h in [0,1]:
     box(pick([earth,wood,red,ochre]),j*(25+3*k),-29,.15+1.6*h,2.84,3.4,1.58)
  for u in [-28,-18,-8,2,12,22]:
   for i in range(3):
    drum(pick([slate,copper,earth]),u+i*2,-12,2.16,.88,1.32,12)
    drum(lime,u+i*2,-12,3.47,.76,.25,12)
 b.flush()
for fac in facilities:civic(*fac)


# Souks. True canopy geometry, tied valances, cargo, censers and spice bowls.
def souk(collection,rows,detail):
 b=Batch(collection,'Palace • spice and textile stalls' if detail else 'Neighbourhood • traders')
 count=0
 for x,y,a,n,step in rows:
  l=Lot(b,x,y,a)
  box=l.box;drum=l.drum
  box(shell,0,0,-.1,n*step,6.4,.24)
  mbase=pick([awn,ochre,indigo,madder,awn,earth,jade])
  for j in range(n):
   count+=1
   u=(j-(n-1)/2)*step;w=step-rand(.05,.33);h=rand(3.48,4.62);m=pick([mbase,mbase,mbase,awn,madder,ochre,jade,indigo])
   l.cloth(m,u,0,h,w,6.1,.52)
   for du in [-1,1]:
    for vv in [-2.9,2.9]:box(wood,u+du*w*.49,vv,.14,.119,.126,h+.2)
    box(wood,u+du*w*.49,0,h-.24,.125,6.36,.27)
   box(wood,u,-1.3,.14,w*.82,1.32,1.03)
   box(earth,u,-1.3,1.16,w*.86,1.41,.12)
   box(wood,u,2.22,.14,w*.86,1.25,1.89)
   if detail:
    box(wood,u,1.32,2.01,w*.86,.96,.16)
    box(copper,u,-2.02,1.16,w*.84,.076,.055)
    # Edge stitch follows the curve of the canopy, leaving open air at the counter.
    for k in range(8):
     u1=u+w*(k/8-.5);u2=u1+w/8
     def e(v):return h-.24-.52*(1-4*((v-u)/w)**2)
     v0,ff=b.b[mbase if k%3 else cream];k0=len(v0)
     v0.extend([(*l.xy(p,-3.05),e(p)-r) for p,r in [(u1,0),(u1,.29),(u2,.29),(u2,0)]])
     ff.append((k0,k0+1,k0+2,k0+3))
    for k in range(4):
     xx=u+(.19*w)*(k-1.5)
     drum(wood,xx,-1.4,1.27,.411,.27,10)
     l.prism(pick([ochre,copper,madder,earth,lime]),xx,-1.4,1.54,.71,.71,rand(.24,.55),.28,.06)
     drum(copper,xx,-1.4,1.502,.426,.049,10)
     if j%3==1:
      box(wood,xx,1.32,2.18,.075,.19,1.16)
      for pp in range(2):box(pick([ochre,awn,indigo,earth]),xx,1.30,2.15+.2*pp,.72,.53,.18)
     box(pick([m,mbase,red,awn]),xx,1.49,.75,.81,.21,rand(1,1.96))
     if k%2==0:
      box(ochre,xx,1.366,1.22,.75,.052,.061)
      box(ochre,xx,1.366,1.08,.75,.052,.038)
    for v in [-.26,.7]:
     drum(earth,u+w*.36,v,.14,.42,.74,12);drum(lime,u+w*.36,v,.85,.36,.14,12)
    box(wood,u+w*.394,-2.44,h-.97,.052,.052,.72)
    box(wood,u+w*.398,-2.44,h-.26,1.34,.09,.116)
    drum(lamp,u+w*.394,-2.44,h-1.23,.147,.34,8)
   else:
    box(pick([ochre,red,awn]),u,-1.27,1.27,w*.66,.85,.43)
 b.flush();return count
outer=souk(market,[(x,y,a,5,6.22) for x,y,a in baz],False)
# Preserve the entire 56 m wide road. Densest stretch has a merchants' lane behind each front row.
near=[]
def lane(x,y,a,n=6,step=5.6):
 near.append((*orient(x,y,0)[:2],a+rot,n,step))
for sign in (-1,1):
 for yy in [-1000,-901,-842,-786,-634,-581,-529,-481,-435,-388,-340]:
  if sign>0 and yy==-634:continue
  lane(sign*36,yy,sign*pi/2 if yy>=-599 else -sign*pi/2)
 for yy in [-599,-545,-492,-447,-400,-351]:
  lane(sign*47,yy,-sign*pi/2,6,5.2)
 for xx in [93,148,221,276,351,412]:
  lane(sign*xx,-292,pi,7,5.9)
for xx in [543,605,674]:lane(xx,-292,pi,6)
# Branch lanes at the southern edge of the residential courts. No elevated market geometry in the avenue.
for x in (104,166,242,295,365,418):
 lane(x,-733,pi,6)
for x in (-100,-165,-228,-281,-348,-405,-479):
 lane(x,-719+.177*(x-87)-14,pi+.175,6)
# Avoid existing homes at the edges of the side roads.
obstacles=[]
for g in [333,111,112]:
 for o in gid(g).objects:
  p=pts(o);k=np.where((np.abs(p[:,0])<1000)&(p[:,1]>-1200)&(p[:,1]<200))[0]
  r=attr(o.data,'Rotation');sc=attr(o.data,'Scale')
  for j in k:
   obstacles.append((float(p[j,0]),float(p[j,1]),r[j,2],42*abs(sc[j,0]),34.2*abs(sc[j,1])))
def collides(A,B):
 x,y,a,w,d=A;u,v,b,h,t=B
 if abs(x-u)+abs(y-v)>170:return False
 for f in [a,a+pi/2,b,b+pi/2]:
  dr=abs((x-u)*cos(f)+(y-v)*sin(f))
  if dr>(abs(w*cos(a-f))+abs(d*sin(a-f))+abs(h*cos(b-f))+abs(t*sin(b-f)))*.5+.52:return False
 return True
def filter_lanes(rows):
 for x,y,a,n,sp in rows:
  plot0=(x,y,a,n*sp,6.4)
  if any(collides(plot0,other) for other in obstacles):continue
  obstacles.append(plot0)
  yield x,y,a,n,sp
near=list(filter_lanes(near))
nearcount=souk(market,near,True)
# Woven shading over short sections of the inner aisles keeps the central ceremonial way clear.
b=Batch(market,'Spice lane • evening shade')
for sign in [-1,1]:
 for j,y in enumerate([-570,-505,-424,-365]):
  l=Lot(b,*orient(41.5*sign,y,0)[:2],rot)
  for v in [-4,4]:
   for u in [-2.7,2.7]:
    l.box(wood,u,v,-.02,.17,.17,6.14)
    l.drum(shell,u,v,-.04,.245,.42,8)
    l.drum(copper,u,v,6,.136,.37,8)
   l.box(wood,0,v,5.0,5.71,.16,.19)
  for u in [-2.7,2.7]:
   l.box(wood,u,0,5.73,.20,8.42,.32)
   for v in [-4,-1.37,1.37,4]:
    l.box(copper,u,v,5.65,.225,.14,.69)
  for k in [-1,0,1]:l.cloth([awn,ochre,red,awn][j],0,k*2.74,6.02,5.53,2.59,.92)
b.flush()
print('Trading rows',len(near),len(baz),'stands',nearcount,outer,flush=True)


# Record the layout separately from the inspection cameras.
bpy.context.view_layer.update()
from collections import Counter
stats={'parent':'Arrakis_1_21_0_House_Colors.blend','version':'1.22.1','removed_points':removed,
 'houses':sum(len(housing_rows[j]) for j in range(8)),'terraces':sum(len(housing_rows[j]) for j in range(8,12)),
 'great_courts':sum(len(housing_rows[j]) for j in range(12,16)),'new_street_curves':len(roads)-5,
 'facilities':dict(Counter(row[0] for row in facilities)),'east_stalls':outer,'palace_stalls':nearcount}
assert stats['great_courts']>70 and stats['terraces']>150
assert stats['facilities']=={'Water':4,'Caravan':8,'Fire':3,'Watch':3}
assert nearcount>=270
for row in near:
 x,y,a,n,step=row
 assert min(abs(loc(np.array([*local(x,y,a,i*n*step,j*6.4),0.]))[0]) for i in (-.5,.5) for j in (-.5,.5))>28
s['East quarter • layout']=json.dumps(stats)
print('EAST SUMMARY',stats,flush=True)
if '--save' in sys.argv:
 assert not dest.exists()
 if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
 (folder/'layout.json').write_text(json.dumps({'summary':stats,'units':'metres relative to city center, X east Y north, rotation radians','facilities_type_x_y_rotation_width_depth':facilities,'palace_markets_x_y_rotation_count_spacing':near,'east_markets_x_y_rotation':baz},indent=2),encoding='utf-8')
# Inspection only. Everything below here is discarded on exit.

import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'Quarter1221';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=7;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=1440;s.render.resolution_y=1100
s.render.image_settings.file_format='PNG'

if '--plates' in sys.argv:
 s.render.resolution_x=1600;s.render.resolution_y=900
 s.frame_set(2148);print('Original flight frame',s.frame_current,s.camera.name,flush=True)
 s.render.filepath=str(out/'Overflight.png');bpy.ops.render.render(write_still=True)
 img=D.images.load(s.render.filepath);img.scale(768,432);img.filepath_raw=str(out/'checkOverflight.png');img.save()
 s.render.resolution_x=1440;s.render.resolution_y=1100
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
cam=obj(s.collection,'Plate camera',D.cameras.new('Plate'));cam.data.clip_start=.2;cam.data.clip_end=42000
s.camera=cam;rot=-pi*5/6
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
def look(n,eye,tar,lens=42,ort=0,f=1):
 s.frame_set(f);s.camera=cam
 cam.data.lens=lens;cam.data.type='ORTHO' if ort else 'PERSP'
 if ort:cam.data.ortho_scale=ort/U
 cam.location=pos(*eye)
 cam.rotation_euler=(Vector(tar)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 if ort:cam.rotation_euler.z=rot
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
 a=D.images.load(str(out/(n+'.png')));a.scale(768,432);a.filepath_raw=str(out/('check'+n+'.png'));a.save()

if '--plates' in sys.argv:
 look('After',(4820,1840,6000),(4820,1840,0),ort=4200)
rot=0
if '--plates' in sys.argv:look('Site',(4900,1600,6000),(4900,1600,0),ort=4050)
s.render.resolution_x=1600;s.render.resolution_y=900
if '--plates' in sys.argv:look('Homes',(5430,1170,264),(5160,1430,0),47)

def study(typ,du,dv,dz,target,lens):
 kind,x,y,a,w,d=next(f for f in facilities if f[0]==typ)
 look(typ,(*local(x,y,a,du,dv),dz),(*local(x,y,a,*target[:2]),target[2]),lens)
s.view_settings.exposure+=.29
study('Watch',37,-96,47,(0,0,21.4),26)
study('Fire',-35,-102,42,(0,0,6),28)
study('Water',63,-103,83,(0,0,6),35)
study('Caravan',-49,-89,56,(0,0,4),30)
rot=pi/18
look('Souk',orient(41.5,-520,1.87),orient(41.5,-418,10.2),27)
look('Promenade',orient(-8,-885,120),orient(0,-284,66),33)
look('Trade',orient(199,-775,175),orient(-24,-406,5),49)

s.view_settings.exposure+=.48
look('Counter',orient(40.3,-481.1,1.9),orient(37.5,-476,1.69),27)
