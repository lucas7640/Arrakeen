from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
W=out/'Cinder125'; W.mkdir(exist_ok=True)
source=out/'Arrakis_1_24_0_Bastion.blend'
DEST=out/'Arrakis_1_25_2_Cinder.blend'
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]

def verify():
 assert Path(D.filepath)==source
 assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((out/'Bastion124/verification.json').read_text())['sha256']
verify()
initial=s.frame_current
if '--save' in sys.argv and DEST.exists():raise FileExistsError(DEST)
root=group('400 | Cinder • 1.25.2')
hq=group('401 | Officers’ hall and garrison',root)
pool=group('402 | East • motor pool',root)
boats=group('403 | Rooks 07–40',root)
yard=group('404 | Saffron • west receiving lanes',root)
pyre=group('405 | Saffron • Cinder towers',root)
arc=group('406 | Saffron • recuperator hall',root)
cargo=group('407 | Parked harvesters',root)
audit=dict(version='1.25.2',source=source.name,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),modified=[],garages=[],lanes=[4680,4849])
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
def section_mesh(name,kit,bevel=0):
 vs=[];fs=[];idx=[];materials=[]
 for m,(v,f) in kit.b.items():
  base=len(vs);vs.extend(v);fs.extend([tuple(j+base for j in face) for face in f]);idx.extend([len(materials)]*len(f));materials.append(m)
 mesh=D.meshes.new(name);mesh.from_pydata((np.array(vs)/U).tolist(),[],fs)
 for m in materials:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(idx,np.int32));mesh.update()
 return mesh
def track(o):
 audit['modified'].append(o.name)

# Process architecture. Coordinates in world metres on the existing 32 m raised apron.
def bridge(b,A,B,width=16,depth=13):
 a=Vector(A);v=Vector(B);along=v-a;L=along.length;cross=Vector((along.y,-along.x,0)).normalized();up=Vector((0,0,1))
 def p(t,u=0,z=0):return a+along*t+cross*u+up*z
 b.beam(umber,a,v,width,depth)
 b.beam(rust,p(0,0,depth*.5),p(1,0,depth*.5),width+1,1.2)
 n=max(1,round(L/18))
 for q in [-1,1]:
  d=q*width*.5
  for z in (-depth*.48,depth*.49):b.beam(iron,p(0,d,z),p(1,d,z),2,1.8)
  b.beam(ochre,p(0,d*1.02,2.1),p(1,d*1.02,2.1),.71,.8)
  b.beam(dark,p(0,d*1.02,-.7),p(1,d*1.02,-.7),.61,3.27)
  for k in range(n):
   t=k/n;f=(k+1)/n
   b.beam(tan,p(t,d,-depth*.43),p(f,d,depth*.43),1.44,1.53)
   b.beam(grey,p(t,d,-depth*.43),p(t,d,depth*.41),.95,1)
   if k%2==0:b.beam(low,p(t+.56/n,d*1.08,2),p(t+.86/n,d*1.08,2),.58,.65)
  for k in range(1,ceil(L/81)):
   t=k/ceil(L/81);top=p(t,d,-depth*.5)
   b.slab(clay,top.x,top.y,32,6,7,top.z-32,1,.69)
   b.beam(iron,top,p(t,0,-depth*.5),3,2)
 for k in range(n):b.beam(tan,p(k/n,-width*.55,depth*.54),p(k/n,width*.55,depth*.54),.7,.71)
def linepipe(b,points,r,m=rust):
 # Flanged transfer lines with long straight runs and mitred joints.
 for a,v in zip(points,points[1:]):
  a=Vector(a);v=Vector(v);d=(v-a);L=d.length;u=d.normalized()
  if L<.2:continue
  b.tube(m,a-u*r*.36,v+u*r*.36,r,n=16)
  n=max(1,ceil(L/34))
  for k in range(n):
   p=a+d*((k+.15)/n)
   b.tube(iron,p,p+u*(r*.58),r*1.19)
   b.tube(tan,p+u*(r*.19),p+u*(r*.41),r*1.24)
def stack(b,x,y,z,r,h):
 drum=b.drum
 for m,v,d,k in [(umber,0,.16,1.1),(tan,.159,.08,1.02),(iron,.224,.69,.9),(rust,.91,.05,.99),(dark,.96,.04,.98)]:
  drum(m,x,y,z+v*h,r*k,d*h,28)
 for j in range(6):
  zz=z+(.28+j*.106)*h
  drum(tan if j%2 else grey,x,y,zz,r,.018*h,28)
  if j in [1,4]:drum(ochre,x,y,zz+1,r*1.03,.021*h,28)
 for j in range(12):
  a=j*tau/12
  b.box(umber,x+.925*r*cos(a),y+.925*r*sin(a),z+.23*h,r*.13,r*.091,h*.693,a)
 b.tor(tan,x,y,z+h,r*.9,r*.14)
 for j in range(6):
  a=j*tau/6
  b.drum(lit,x+r*.89*cos(a),y+r*.89*sin(a),z+h,.73,1.23,8)

def cubby(b,x,y,z,width,n):
 for row in range(n):
  zz=z+row*10
  b.box(dark,x,y,zz,width,3,5)
  b.box(glass,x,y-1.7,zz+.4,width-3,1.2,3.67)
  for k in range(int(width/9)):
   b.box(iron,x-width/2+5+9*k,y-2.73,zz,1.1,2,5)
  b.box(tan,x,y-1.88,zz+4.92,width+1,5,.92)
for file in ['garrison125','garage125','ramp1252','smelter1251']:
 exec(compile((out/(file+'.py')).read_text(encoding='utf-8-sig'),file+'.py','exec'))

s.frame_set(initial);bpy.context.view_layer.update()
assert len(geo(gid(394)))+len(geo(boats))==40
assert len(audit['garages'])==34 and len(audit['lanes'])==8
audit.update(carriers=40,original_service_bays=6,total_carrier_bays=40,ornithopter_bays=30)
s['Cinder manifest']=json.dumps(audit)
D.texts.new('Cinder • 1.25.2').write("""ARRAKEEN / CINDER
400 contains the changes since Bastion. The original garrison meshes in 227 and 358 are widened.
401 holds the new officers' hall behind the west wing. 402 and 403 are east of the barracks.
The 34 garages in the pool complement the six original service stalls. The 40 Rooks are static.
223 is water reclamation. 224 holds the two research institutes. 226 is the shield generator.
404 has six new receiving lanes west of the original pair, plus 407 for parked crawlers.
405 and 406 are the furnace towers and heat recovery building on the south apron.
The active drop, all four landing pads, wall geometry and the original flight are unchanged.
""")
print('Cinder',len(root.all_objects),'objects. Rooks',audit['carriers'],'lanes',len(audit['lanes']),flush=True)
if '--save' in sys.argv:
 if DEST.exists():raise FileExistsError(DEST)
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True)
 print(DEST,DEST.stat().st_size)
