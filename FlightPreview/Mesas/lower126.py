import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'Transit126';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=12;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.image_settings.file_format='PNG'

for m in list(s.timeline_markers):s.timeline_markers.remove(m)
cam=obj(s.collection,'Plate camera',D.cameras.new('Plate'));cam.data.clip_start=.2;cam.data.clip_end=42000
s.camera=cam;rot=pi/18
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

rot=0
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

rows=json.loads(s['Transit placements'])
def photo(n,i,e,t,lens):
 r=rows[i-1];a=r['heading']
 def p(x,y,z):return x*cos(a)-y*sin(a)+r['x'],x*sin(a)+y*cos(a)+r['y'],z+r['z']
 look(n,p(*e),p(*t),lens)

# Review-only standing passengers in cloaks, 1.8 m to crown
pax=group('Review only • human scale')
def traveler(i,x,y,a,cloth,trim):
 b=Kit(pax,'Queue '+str(i),x,y,1.123,a)
 for t in (-1,1):b.plate(dark,.087*t,.024*t-.03,0,.129,.28,.133,.03)
 def shape(m,levels):
  b.rings(m,[[(w*cos(j*pi/8)+dx,d*sin(j*pi/8)+dy,z) for j in range(16)] for z,w,d,dx,dy in levels])
 shape(cloth,[(.101,.281,.203,0,.025),(.23,.269,.19,0,.023),(.87,.178,.132,-.012,0),(1.06,.154,.126,-.004,0),(1.341,.209,.155,0,0),(1.454,.201,.13,0,0),(1.51,.127,.086,0,0)])
 shape(trim,[(1.07,.173,.133,-.005,0),(1.135,.178,.144,0,0)])
 shape(cloth,[(1.44,.161,.12,0,0),(1.56,.148,.166,0,0),(1.7,.134,.169,0,-.008),(1.787,.075,.113,0,0),(1.8,.028,.053,0,.013)])
 shape(dark,[(1.52,.069,.026,0,-.147),(1.635,.100,.042,0,-.14),(1.723,.064,.024,0,-.154)])
 shape(trim,[(1.37,.224,.173,0,0),(1.44,.229,.195,0,0),(1.548,.147,.18,0,0)])
 for t in (-1,1):
  b.tube(cloth,(.153*t,0,1.397),(.239*t,0,1.099),.1,.081)
  b.tube(cloth,(.239*t,0,1.1),(.205*t,-.122,.862),.084,.084)
  b.tube(umber,(.201*t,-.122,.87),(.193*t,-.137,.77),.047,.036)
 b.flush()
for i,(x,y,a,m,t) in enumerate([(4349.14,-3936.45,2.35,green,hall),(4345.81,-3936.59,3.86,linen,tan),(4345.45,-3937.42,2.1,umber,maroon),(4343.25,-3938.38,2.41,red,clay),(4317,-3936,2,hall,brass),(4334.81,-3936,2.6,grey,maroon),(4336,-3936,-1.6,maroon,umber),(4374,-3935,1.41,tan,green)]):traveler(i,x,y,a,m,t)
s.view_settings.exposure+=.53
def panel(n,e,t,size,watts):
 light=D.lights.new(n,'AREA');light.energy=watts;light.size=size/U
 o=obj(pax,n,light);o.location=pos(*e);o.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler()
panel('Bounce',(4344,-3942,9.8),(4347,-3934,3),11,380)
panel('Ceiling',(4349,-3928,9),(4347,-3934,3),9,222)

look('Civic',(4360,-3946.7,4.6),(4347.7,-3933.8,3.08),38)
look('Trio',(4350,-3868,50),(4344,-3925,3),27)
look('Queue',(4387,-3890,9),(4342,-3929,3),34)
look('Scale',(4371,-3896,22),(4344,-3931,3),37)
look('Lower',(4390,-3912,27),(4341,-3921,3),31)
look('Transit',(4412,-3910,21),(4342,-3922,2),38)
s.view_settings.exposure-=.35
photo('Stalls',7,(23,-9,5.2),(0,0,2.8),36)
photo('Two',4,(22,14,10),(-12,0,3),35)
photo('Turn',6,(-22,6,8),(3,0,2.6),38)
