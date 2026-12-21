from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
W=out/'Bastion124';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_23_2_Five_Districts.blend'
DEST=out/'Arrakis_1_24_0_Bastion.blend'
def verify():
 assert Path(D.filepath)==source
 assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((out/'Wards123/verification.json').read_text())['sha256']
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
def localair():
 ctrl=D.objects['Return | Escort 1']
 inv=ctrl.matrix_world.inverted()
 def vv(o):
  a=pts(o)/U+[X,Y,0]
  return (a@np.array(inv)[:3,:3].T+np.array(inv)[:3,3])*U
 return [(o,vv(o)) for o in geo(gid(312))]

verify()
import bmesh
initial=s.frame_current
assert not DEST.exists() or '--save' not in sys.argv
root=group('390 | Bastion • 1.24.0')
deck=group('391 | North • Thirty aircraft shelters',root)
park=group('392 | North • Parked Spearpoints',root)
motor=group('393 | North • Troop carrier apron',root)
haul=group('394 | North • Ramp carriers',root)
plant=group('395 | Southeast • Refinery',root)
yard=group('396 | Southeast • Recovery works',root)
wall=group('397 | Northern and southern curtains',root)
gates=group('398 | Monumental portals',root)
audit={'version':'1.24.0','source':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'modified':[]}
def surface(n,c,metal=0,rough=.65,scale=.29):
 m=mat('Citadel • '+n,c,metal=metal);nt=m.node_tree;N=nt.nodes.new;L=nt.links.new;bs=nt.nodes['Principled BSDF']
 g=N('ShaderNodeNewGeometry');g.location=(-1060,90)
 t=N('ShaderNodeTexNoise');t.location=(-829,190);t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=5;t.inputs['Roughness'].default_value=.71
 L(g.outputs['Position'],t.inputs[0])
 r=N('ShaderNodeValToRGB');r.location=(-542,160)
 for e,k,p in zip(r.color_ramp.elements,[.63,1.22],[.27,.73]):
  e.position=p;e.color=(*(min(1,v*k) for v in c),1)
 L(t.outputs[0],r.inputs[0]);L(r.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=rough
 n=N('ShaderNodeTexNoise');n.location=(-830,-201);n.inputs['Scale'].default_value=scale*38;n.inputs['Detail'].default_value=3
 L(g.outputs['Position'],n.inputs[0]);b=N('ShaderNodeBump');b.location=(-303,-205);b.inputs['Distance'].default_value=.02;b.inputs['Strength'].default_value=.21
 L(n.outputs[0],b.inputs['Height']);L(b.outputs[0],bs.inputs['Normal'])
 return m
bone=surface('Cut travertine',(.75,.56,.386),0,.76,.078)
clay=surface('Kiln beds',(.46,.244,.141),0,.86,.13)
umber=surface('Scoured shale',(.221,.12,.078),.15,.65,.18)
tan=surface('Sand bronze',(.52,.37,.228),.39,.5)
hall=surface('Pale ochre',(.646,.418,.255),.04,.7,.085)
red=surface('Scoria',(.424,.111,.049),.22,.59)
maroon=surface('Oxide enamel',(.25,.029,.033),.15,.44)
dark=surface('Milled graphite',(.043,.048,.052),.56,.46,.63)
iron=surface('Tungsten',(.141,.158,.158),.55,.49,.74)
grey=surface('Pewter',(.306,.319,.294),.44,.47,1.1)
brass=surface('Pale brass',(.87,.51,.14),.57,.4)
rust=surface('Burnished copper',(.65,.252,.092),.49,.46)
ochre=surface('Ochre stripe',(.89,.425,.067),.19,.56)
green=surface('Fir enamel',(.028,.143,.094),.29,.51)
ash=surface('Cast apron',(.234,.208,.174),.08,.83,.06)
linen=surface('Dust canvas',(.71,.649,.471),.15,.6)
black=mat('Shadow well',(.009,.012,.016))
glass=mat('Smoked indigo',(.022,.066,.104),.24,.66);glass.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.16
lit=mat('Brazier',(1,.33,.065),4)
ice=mat('Horizon',(.265,.744,1),3)
bar=mat('Lantern glass',(1,.72,.37),3.8)
low=mat('Sodium',(.92,.26,.049),1.8)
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
# Translate the installed wall caps and their display pieces, without stretching the fittings.
def raise_walls():
 for i in (204,221):
  for o in geo(gid(i)):
   if 'curtain' not in o.name:continue
   track(o);o.data=o.data.copy()
   for v in o.data.vertices:
    if v.co.z*U>30:v.co.z+=32/U
   o.data.update()
 for o in s.objects:
  if o.name.startswith('Wall terrace ') or (o.name.startswith('Wall ') and o.type=='EMPTY' and abs(unit(o.location)[0])>1500):
   track(o);o.location.z+=32/U
raise_walls()

for part in ["walls","hang","motor","annex","factory","yard"]:
 exec(compile(Path(__file__).with_name(part+"124.py").read_text(encoding="utf-8-sig"),part+"124.py","exec"))

s.frame_set(initial);bpy.context.view_layer.update()
assert len(park.objects)==26 and sum(row['vacant'] for row in bays)==4
assert len([o for o in haul.objects if o.type=='MESH'])==6
audit.update(carriers=6,open_ramps=2,wall_rise_metres=32,wall_cornices=[142,160],gate_tops=[218,194])
s['Bastion version']='1.24.0'
s['Bastion manifest']=json.dumps(audit)
D.texts.new('Bastion • review notes').write("""ARRAKEEN 1.24.0   /   BASTION
390 contains the new set pieces. Shelters 01–15 are west, 16–30 east.
Blue entries are free for the four returning escorts. The return animation still ends on the pads.
392 holds 26 linked parked copies of the actual landed escort. 393–394 hold the depot and six Rook transports.
395–396 are the separator towers, process galleries and receiving yard. 397–398 hold both crowns and gates.
The existing curtain meshes and wall fittings rise by 32 m and the old false hangar faces have been retired.
City placements and flight keys remain those of 1.23.2. There is no new landing or vehicle animation.
""")
print('Set complete',len(root.all_objects),len(audit['modified']),flush=True)
if '--save' in sys.argv:
 if DEST.exists():raise FileExistsError(DEST)
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True)
 print(DEST,DEST.stat().st_size)
