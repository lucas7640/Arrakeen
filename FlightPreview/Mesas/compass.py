from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
import bmesh
from mathutils import Matrix
dest=out/'Arrakis_Compass.blend'
assert not dest.exists() and hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().startswith('e76c5e10')
root=group('200 | Arrakeen • drawn perimeter')
west=group('201 | West and north mountains',root);east=group('202 | Eastern spine',root)
north=group('203 | North wall',root);south=group('204 | South wall and gate',root);portC=group('205 | Southeast docks and freight link',root)
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
m=D.materials['Ridge | Windblown sandstone']
for k in [191,192]:
 for o in layer(k).objects:hide(o)
for o in layer(22).objects:
 if o.name.startswith('South pass'):hide(o)
o=D.objects['Western divide | folded sandstone']
v=np.array([unit(p.co) for p in o.data.vertices]).reshape(684,269,3)
def grid(c,n,v):
 a,w,_=v.shape;k=np.arange((a-1)*w).reshape(-1,w)[:,:-1].ravel()
 f=np.stack([k,k+1,k+w+1,k+w],axis=1)
 obj0=mesh(c,n,v.reshape(-1,3),f.tolist(),m)
 obj0.data.polygons.foreach_set('use_smooth',np.ones(len(f),bool));obj0.data.update()
 print(n,v[:,:,2].max(),np.linalg.norm(v,axis=2).max())
 assert np.max(np.linalg.norm(v,axis=2))<R
# Preserve the surveyed relief, feather only the two end joins.
v[:,:,2]=(v[:,:,2]+12)*easearr((-v[:,:,0]-2180)/870)*easearr(np.arange(684)[:,None]/20)-12
grid(west,'West | retained massif',v)
rng=np.random.default_rng(4837)
def noise(x,y,n):
 a=x/n+300;b=y/n+300
 i=np.floor(a).astype(int);j=np.floor(b).astype(int);u=easearr(a-i);v=easearr(b-j)
 g=rng.uniform(-1,1,(int(i.max())+2,int(j.max())+2))
 return (1-v)*((1-u)*g[i,j]+u*g[i+1,j])+v*((1-u)*g[i,j+1]+u*g[i+1,j+1])
def spine(c,name,knots,height,width,n,w):
 a=np.linspace(knots[0][0],knots[-1][0],n)[:,None]
 d=np.linspace(0,1,w)[None,:];u=(a-a.min())/(a.max()-a.min())
 inner=np.interp(a,*zip(*knots))
 t=np.radians(a)
 span=width*(1+.17*np.sin(t*11)+.09*np.cos(t*29))
 r=inner+span*d
 x=r*np.cos(t);y=r*np.sin(t)
 def F(h):return noise(x,y,h)
 j=d+.096*F(810)+.055*F(326)+.034*F(138)
 lobe=.52+.12*np.sin(t*16)+.04*np.sin(t*32)
 h=(.83+.19*F(1420)+.17*np.sin(t*21)+.19*np.cos(t*9)+.19*F(590))*np.exp(-((j-lobe)/.34)**2)
 h*=1.18-.45*abs(F(490))-.24*abs(F(209))-.17*abs(F(93))
 h*=easearr(d/.26)*easearr((1-d)/.26)*easearr(np.minimum(u,1-u)/.085)
 z=h*height-12
 for i in range(2):z[1:-1,1:-1]=.5*z[1:-1,1:-1]+.125*(z[1:-1,2:]+z[1:-1,:-2]+z[2:,1:-1]+z[:-2,1:-1])
 grid(c,name,np.stack([x,y,z],axis=2))
spine(west,'North | high spur',[(105,11430),(112,8790),(124,8370),(139,8190),(150,8350),(163,9300),(169,10070)],1570,6910,463,189)
spine(east,'East | narrow watershed',[(-54,11650),(-47,10520),(-36,9170),(-22,8420),(-7,8280),(10,8560),(25,8260),(43,8190),(61,8220),(72,8310),(81,9020)],814,1750,886,69)
# Wall segments run into the ridgelines. Gate uses independent jambs.
def rampart(c,n,p,H):
 b=Batch(c,n)
 for j,((x,y),(X1,Y1)) in enumerate(zip(p,p[1:])):
  t=atan2(Y1-y,X1-x);L=hypot(X1-x,Y1-y)
  def box(m,u,v,z,a,d,h):b.box(m,x+cos(t)*u-sin(t)*v,y+sin(t)*u+cos(t)*v,z,a,d,h,t)
  for mat,z,d,h in [(earth,-5,72,25),(lime,20,54,H-27),(wood,H-7,56,4),(cream,H-3,61,6)]:
   box(mat,L/2,0,z,L+2,d,h)
  for a in np.linspace(0,L,max(2,round(L/175)+1)):
   b.rings(earth,[[(x+cos(t)*(a+i*l)-sin(t)*k*w,y+sin(t)*(a+i*l)+cos(t)*k*w,z) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,l,w in [(-2,16,60),(H+5,9,32)]])
   box(sand,a,0,H+5,22,68,4)
 b.flush()
rampart(north,'North | high causeway',[(-5070,9600),(-3960,8510),(-1930,8240),(1140,8360),(3240,8610)],125)
rampart(south,'South | west curtain',[(-3850,-8580),(-2470,-8330),(-1150,-8170),(-91,-8059)],107)
rampart(south,'South | east curtain',[(91,-8059),(1980,-8150),(4290,-8360),(6000,-8170),(7490,-8200)],107)
b=Batch(south,'South | great portal')
for side in [-1,1]:
 for mat,x,z,w,d,h in [(earth,121,-3,110,78,136),(sand,121,133,112,79,10),(wood,121,143,99,72,5),(cream,121,148,102,74,4),(lamp,84,35,5,80,76)]:
  b.box(mat,side*(x+6),-8059,z if z<0 else z+14,w,d,h+14 if z<0 else h)
for mat,z,h,w,d in [(wood,132,8,142,55),(lime,140,17,144,61),(cream,157,4,148,63)]:b.box(mat,0,-8059,z+14,w+12,d,h)
b.flush()
# Shift the passenger terminal as one rigid group. Freight stays on its filmed ground marks.
dx,dy=430,-6130
for k in [181,152,154,174,53]:
 for o in list(layer(k).objects):
  if o.hide_render or (k==53 and not o.name.startswith('Guild | 3')):continue
  assert o.parent==None and o.type=='MESH'
  o.data.transform(Matrix.Translation((dx/U,dy/U,0)));o.data.update()
def conflict(x,y):
 return (3765<x<6260 and -4830<y<-3140) or (3780<x<3890 and -4590<y<468) or (3320<x<3880 and 378<y<461)
count=0
for k in [111,112]:
 for o in layer(k).objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  drop=[v for v in bm.verts if conflict(*unit(v.co)[:2])]
  if drop:
   count+=len(drop);bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(o.data);o.data.update()
  bm.free()
print('vacated sites',count)
for k in [81,82,83,84,85,114,115,117,120,121,131,133,162]:
 for o in layer(k).objects:
  if o.type!='MESH' or o.hide_render:continue
  bm=bmesh.new();bm.from_mesh(o.data)
  drop=set(v for v in bm.verts if conflict(*unit(o.matrix_world@v.co)[:2]))
  if drop:
   if k not in (114,115,131):
    stack=list(drop)
    while stack:
     v=stack.pop()
     for e in v.link_edges:
      b=e.other_vert(v)
      if b not in drop:drop.add(b);stack.append(b)
   bmesh.ops.delete(bm,geom=list(drop),context='VERTS');bm.to_mesh(o.data);o.data.update()
  bm.free()
b=Batch(portC,'Passenger plaza')
b.box(D.materials['Basin | Drifting sand'],5010,-3990,-.1,2340,1570,.42)
# Old freight entrance, revised direct link from the original road to the new concourse.
def pave(x,y,X1,Y1,z,z1):
 for mat,w,h in [(brown,33,0),(road,28,.007),(cream,6,.014)]:
  t=atan2(Y1-y,X1-x)
  b.rings(mat,[[(a-sin(t)*side*w/2,f+cos(t)*side*w/2,g+dz+h) for a,f,g,side in [(x,y,z,-1),(X1,Y1,z1,-1),(X1,Y1,z1,1),(x,y,z,1)]] for dz in [-.33,0]])
pave(3370,1610,3412,1610,.08,.36)
pave(3412,1610,3750,1610,.36,.38)
pave(3750,1610,3750,1562,.38,.82)
pave(3750,1562,3750,516,.82,.82)
pave(3750,516,3750,420,.82,.37)
pave(3750,420,3830,420,.37,.37)
pave(3830,420,3830,310,.37,.135)
pave(3830,310,3830,-4450,.135,.135)
pave(3830,-4450,3830,-4502,.135,.41)
pave(3830,-4502,3830,-4520,.41,.41)
pave(3830,-4520,3854,-4520,.41,.597)
for y in (-4678,-4358):b.box(lime,3957,y,.28,220,46,.24)
b.box(earth,3830,-4520,.02,24,24,.405)
for x,y,z in [(3750,1610,.41),(3750,420,.403),(3830,420,.403),(3830,-4520,.44)]:b.box(road,x,y,-.08,34,34,z+.08)
b.flush()
D.texts['START HERE.txt'].from_string('COMPASS • top = north. Collections 200–205 replace the ring. Main port southeast, filmed freight annex retained. For the previous layout reopen Arrakis_West_Ridge.blend. Earlier notes below.\n'+D.texts['START HERE.txt'].as_string())
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
