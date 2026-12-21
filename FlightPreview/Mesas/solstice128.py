from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))

source=out/'Arrakis_1_27_0_High_Harbour.blend'
DEST=out/'Arrakis_1_28_0_Solstice.blend'
W=out/'Port127'
assert Path(D.filepath)==source
assert hashlib.sha256(source.read_bytes()).hexdigest()=='65ba6e78208d09a784a3b9b8cf9215d7f13945c6ddd81fd82ee70deca2ad2b8e'
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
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

old=gid(353)
assert len(old.objects)==41
for o in old.objects:o.hide_render=True;o.hide_viewport=True
old.hide_render=True;old.hide_viewport=True
root=group('430 | Solstice • grand carrier')
shell=group('431 | Pressure shell and armour',root)
vent=group('432 | Shadow reveals and lights',root)
under=group('433 | Landing shoes',root)
ramp=group('434 | Processional ramp',root)
cx=5185;cy=-6280
ctrl=obj(root,'Solstice | Ship and lowered ramp')
ctrl.location=pos(cx,cy,0);ctrl.empty_display_size=68
bpy.context.view_layer.update()
def colour(n,base,c,metal=.32,r=.53):
 m=base.copy();m.name='Solstice | '+n;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF')
 if p:
  for link in list(p.inputs['Base Color'].links):m.node_tree.links.remove(link)
  p.inputs['Base Color'].default_value=(*c,1)
  p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=r
 return m
hull=colour('Porcelain alloy',bone,(.58,.547,.481),.38,.43)
iv=colour('Soft nickel',bone,(.466,.439,.385),.47,.51)
inset=colour('Aged bronze',brass,(.215,.152,.086),.61,.49)
seam=colour('Anodized ribs',dark,(.047,.051,.052),.6,.47)
night=colour('Shadow core',dark,(.013,.017,.02),.35,.54)
blade=colour('Dark titanium',grey,(.137,.142,.139),.56,.49)
# Oval shoulders, cylindrical midbody and undercut keel. Piecewise cubic Hermite interpolation.
profile=[(81,164,2.12),(118,247,2.06),(172,338,1.29),(232,393,.65),(314,422,.178),(400,429,.024),(484,429,-.023),(566,424,-.126),(652,400,-.454),(725,349,-1.05),(782,265,-2.07),(816,165,-4.1),(831,79,-8.4),(834,38,-16)]
def R(z):
 for (a,r,da),(b,t,db) in zip(profile,profile[1:]):
  if z<=b:
   f=(z-a)/(b-a)
   return (1-f)**2*((1+2*f)*r+f*(b-a)*da)+f**2*((3-2*f)*t+(f-1)*(b-a)*db)
 return 38
def strip(c,n,mat,zs,rads,start=0,end=tau,num=384,curve=True,thick=0):
 verts=[];faces=[]
 def A(t,z):return t(z) if callable(t) else t
 for z,r in zip(zs,rads):
  l,u=A(start,z),A(end,z)
  for j in range(num+1):
   a=l+(u-l)*(j/num)
   verts.append((r*sin(a),-r*cos(a),z))
 for i in range(len(zs)-1):
  for j in range(num):
   a=i*(num+1)+j;faces.append((a,a+1,a+num+2,a+num+1))
 d=D.meshes.new(n);d.from_pydata((np.array(verts)/U).tolist(),[],faces);d.materials.append(mat)
 o=obj(c,n,d);o.parent=ctrl
 if curve:d.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
 d.update()
 if thick:
  mod=o.modifiers.new('Returns','SOLIDIFY');mod.thickness=thick/U;mod.offset=-1
 return o
def band(c,n,m,z0,z1,a=0,b=tau,off=0,steps=384,thick=0):
 zz=np.linspace(z0,z1,max(3,ceil((z1-z0)/4)+1))
 return strip(c,n,m,zz,[R(z)+off for z in zz],a,b,steps,True,thick)
band(shell,'Deep casing',night,81,834)
# The core is seen through an uninterrupted forward cleft and a smaller aft seam.
def gap(z):
 return .038+.034*exp(-((z-472)/119)**2)+.083*exp(-((z-141)/88)**2)+.044*exp(-((z-811)/58)**2)
def front(z):return gap(z)
def left(z):return tau-front(z)
for s0,l,r in [('East',front,pi-.026),('West',pi+.026,left)]:
 for a,b,m,offset in [(117,191,blade,6),(193,267,iv,9),(268,297,hull,9),(300,574,hull,9.6),(575,633,hull,9.3),(635,754,hull,8.9),(755,810,hull,8.6),(811,829,iv,7.4)]:
  band(shell,s0+' fairing '+str(a),m,a,b,l,r,offset,192,8)
 for i in range(1,8):
  t=(0 if s0=='East' else pi)+i*pi/8
  for z0,z1 in [(195,266),(270,295),(301,573),(577,632),(636,752),(757,810)]:
   width=.0013 if i%2 else .0024
   band(shell,s0+' joint '+str(i)+' • '+str(z0),inset if i%2==0 else iv,z0,z1,t-width,t+width,10.21,3)
 for z in [188,294,572,631,753,808]:
  band(shell,s0+' rolled edge '+str(z),inset,z,z+1.43,l,r,10.31,192,.8)
# Ceramic return lips at the sides of the vertical recess
for k in [-1,1]:
 for z0,z1 in [(128,274),(278,582),(585,814)]:
  def a0(z):return k*(gap(z)+.003)-.003
  def a1(z):return k*(gap(z)+.003)+.003
  band(vent,'Seam rim',brass,z0,z1,a0,a1,10.4,4,1.66)
 band(vent,'Spine',blade,160,796,k*.022-.006,k*.022+.006,2.4,5,1.4)
 for i in range(25):
  z=281+14.5*i
  band(vent,'Cleft rib',inset,z,z+2.4,min(k*.031,k*gap(z)),max(k*.031,k*gap(z)),4.45,6)
for z0,z1,m,off in [(88,100,iron,5),(101,115,brass,5),(118,134,seam,8),(147,162,night,8.1),(162,166,brass,7.8),(193,196,inset,10.3)]:
 band(vent,'Keel reveal',m,z0,z1,0,tau,off)
# A segmented bridge frieze follows the curvature. The main shell keeps broad quiet areas.
for j in range(24):
 t=(j+.5)*tau/24;w=.106
 if j in (0,11,12,23):w=.051
 for z0,z1,m,off in [(237,255,inset,10.2),(239,253,seam,10.55),(241,251,night,10.81)]:
  band(vent,'Transfer gallery '+str(j),m,z0,z1,t-w,t+w,off,16,1)
 for i in range(-4,5):
  a=t+i*w/4.8
  band(vent,'Recessed light',low if i%4 else bar,245.1,246.46,a-w*.064,a+w*.064,11.42,3)

# Crown, narrow observatory in the front seam, lower keel and four sculpted landing pylons.
def finish(b):
 idx={o.name for o in b.c.objects}
 b.flush()
 for o in b.c.objects:
  if o.name not in idx:
   o.parent=ctrl;o.matrix_parent_inverse=ctrl.matrix_world.inverted()
b=Kit(vent,'Solstice • polar cap',cx,cy)
b.drum(seam,0,0,828,104,6,128)
b.drum(inset,0,0,834,77,3,128)
b.drum(blade,0,0,837,63,1.6,128)
b.tor(brass,0,0,838.7,58,1.88,128)
b.drum(night,0,0,838.6,47,1,128)
b.tor(low,0,0,839.7,31,.92,96)
for i in range(32):
 a=i*tau/32
 b.box(iron,68*sin(a),-68*cos(a),837,6,7,1.7,a)
for m,y0,r,length in [(seam,421,38,13),(inset,434,31,4),(brass,438,27,2),(night,440,24,3),(glass,443,19,2)]:
 b.tube(m,(0,-y0,475),(0,-y0-length,475),r,r*.95,72)
for i in range(12):
 a=i*tau/12
 b.tube(iron,(23*cos(a),-440,475+23*sin(a)),(23*cos(a),-443,475+23*sin(a)),.83,.83)
b.box(low,0,-445.3,474,26,1.4,1.38)
for z in [320,348,625,663]:
 b.box(brass,0,-R(z)-1,z,11,4,3.7)
finish(b)
b=Kit(under,'Keel • docking drum',cx,cy)
for z,r,h0,m in [(2.12,147,9,iron),(11,142,16,seam),(26,139,47,blade),(73,147,14,night),(87,167,5,brass),(91,182,18,seam)]:
 b.drum(m,0,0,z,r,h0,96)
for j in range(72):
 a=j*pi/36
 if abs(sin(a))<.43:continue
 b.box(iron,142*sin(a),-142*cos(a),14,4.5,12,72,a)
 b.box(low,148*sin(a),-148*cos(a),32,1.49,2.4,26,a)
finish(b)
for j in range(4):
 b=Kit(under,'Landing pier %d'%(j+1),cx,cy,0,pi/4+j*pi/2)
 b.slab(night,0,-352,2.12,116,153,9,24,.96)
 b.slab(blade,0,-354,11,108,146,10,21,.88)
 b.slab(inset,0,-357,21,98,127,4,16)
 b.slab(seam,0,-358,25,88,119,76,14,.87,0,16)
 b.slab(blade,0,-339,101,76,103,59,14,1.33,0,31)
 b.slab(seam,0,-307,160,109,140,61,17,1.17,0,27)
 for t in [-1,1]:
  b.beam(iron,(t*25,-335,27),(t*25,-258,155),29,26)
  b.tube(brass,(t*25,-327,38),(t*25,-264,142),6.6)
  b.slab(iv,t*42,-359,24,19,123,69,7,.91,0,13)
  b.slab(hull,t*40,-346,93,19,113,96,7,1.42,t*9,50)
  b.beam(inset,(t*50,-390,32),(t*54,-336,180),5,3)
  for z in range(33,76,8):b.box(brass,t*51,-377,z,2.3,26,3)
 b.slab(iron,0,-403,25,49,32,69,6,.83,0,14)
 for n in range(-2,3):b.beam(lit,(7*n,-419,39),(7*n,-412,70),1.3,1.3)
 finish(b)
b=Kit(ramp,'Solstice • boarding hall',cx,cy)
b.box(iron,0,-179,16,138,112,64)
b.slab(seam,0,-182,72,161,140,14,13)
b.slab(blade,0,-198,86,172,142,12,13,.95)
b.plate(night,0,-238,39,103,8,40,6)
b.plate(glass,0,-242,44,87,5,32,6)
b.plate(low,0,-245,48,74,4,23,4)
for t in [-1,1]:
 b.slab(blade,t*62,-223,13,21,84,75,5,.93)
 b.box(inset,t*57,-258,34,12,19,50)
 b.box(bar,t*54,-268,49,3,3,27)
 for i in range(5):
  b.beam(iron,(t*(49+i*2),-249-i*6,46),(t*(44+i*2),-249-i*6,80+i*2),4,6)
  b.box(tan,0,-249-i*6,78+i*2,93+4*i,5,4)
# The landing apron is 645 m from centre on the cardinal axes.
def path(d):return 2.13+(620-d)*46/385
def plank(m,x,w,d1,d2,dh,h1,h2=None):
 if h2==None:h2=h1
 b.rings(m,[[(x+xx*w*.5,-d,path(d)+dh+q*t) for d,t,xx in [(d2,h2,-1),(d2,h2,1),(d1,h1,1),(d1,h1,-1)]] for q in [-1,0]])
plank(iron,0,98,232,620,0,12,.01)
plank(brass,0,89,234,619,.13,.18)
plank(umber,0,83,234,619,.24,.15)
plank(maroon,0,22,236,619,.34,.15)
for t in [-1,1]:
 plank(tan,t*47,5,242,618,2.41,4,2.41)
 plank(lit,t*45,1.12,244,614,2.52,.2)
 plank(brass,t*12,1.42,244,618,.37,.14)
 for d in range(276,590,17):
  b.box(brass,t*47,-d,path(d),7,2,4.5)
  b.box(lit,t*47,-d,path(d)+4.5,5,1.5,.54)
  b.box(bone,t*32,-d,path(d)+.26,15,1,.24)
 for d in (293,367,441,515):
  b.slab(blade,t*33,-d,2.12,24,22,path(d)-7,4,.78)
finish(b)
bpy.context.view_layer.update()
s['Solstice hull']='Circular section • four landing shoes • south ramp. Previous hull preserved in collection 353, hidden.'
print('Solstice',len(geo(root)),flush=True)

def measures():
 allpts=np.vstack([pts(o) for o in geo(root)])
 print('extent',extent(allpts))
 inside=np.vstack([pts(o) for o in geo(gid(352))])
 mspire=np.linalg.norm(inside[:,:2]-[cx,cy],axis=1).min()
 # nearest point of any spire face is bounded below by projection along its diagonal
 mspire=np.min(np.sum(abs(inside[:,:2]-[cx,cy]),axis=1)/sqrt(2))
 radial=np.linalg.norm(allpts[:,:2]-[cx,cy],axis=1)
 hullrad=np.linalg.norm(np.vstack([pts(o) for o in geo(shell)]+[pts(o) for o in geo(vent)])[:,:2]-[cx,cy],axis=1).max()
 othermax=max(np.linalg.norm(pts(o)[:,:2]-[cx,cy],axis=1).max() for o in geo(under))
 margin=mspire-max(hullrad,othermax)
 print('radius incl trim',hullrad,'shoe reach',othermax,'pier support',mspire,'margin',margin,flush=True)
 assert margin>47 and np.all(radial<644)
 assert abs(allpts[:,2].min()-2.12)<.03 and allpts[:,2].max()<850
 tr=np.load(out/'Wards123/tracks.npy')
 xy=tr[:,:,:2]-[cx,cy];ds=np.linalg.norm(xy,axis=2)
 step=np.linalg.norm(np.diff(xy,axis=1),axis=2).max()
 clear=ds.min()-step-644-22
 print('travel horizontal margin',clear)
 assert clear>20
 return dict(ship_extents=extent(allpts),landing_shoes=4,pier_margin_m=float(margin),ground_radius_m=float(radial.max()),fleet_margin_m=float(clear))
measure=measures()
assert not DEST.exists(),DEST
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True)
print(DEST,hashlib.sha256(DEST.read_bytes()).hexdigest())
