# Rebuild in memory from 1.22.1, preserve a checked backup and consolidate the approved designs first.
from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
verify_base()
from collections import Counter
# Read the approved prototypes before removing the old district placements.
kits=[]
for i in [372,373]:
 for o in sorted(gid(i).objects,key=lambda o:int(o.name.split(' • ')[1])):
  ng=o.modifiers[0].node_group
  target=next(n for n in ng.nodes if n.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value
  kits.append((target,ng))
layout=json.loads((ROOT/'Quarter1221/layout.json').read_text())
civic={}
for typ,i in [('Watch',375),('Water',374),('Caravan',377),('Fire',376)]:
 row=next(a for a in layout['facilities_type_x_y_rotation_width_depth'] if a[0]==typ)
 _,x,y,a,w,d=row
 data=defaultdict(lambda:([],[]));ca,sa=cos(a),sin(a)
 for o in gid(i).objects:
  if not o.name.startswith(typ+' • '+str(round(x))+' east'):continue
  v=pts(o)-[x,y,0];v=v@np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]])
  vs,fs=data[o.data.materials[0]];k=len(vs);vs.extend(v.tolist())
  fs.extend([tuple(k+u for u in p.vertices) for p in o.data.polygons])
 assert len(data)>4,typ
 civic[typ]=(data,w,d)
# Dropping all of the dated placement layers leaves terrain, landmarks, cameras and trunk roads intact.
retired={i:len(gid(i).objects) for i in CLEAR}
for i in CLEAR:
 for o in list(gid(i).objects):
  if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
assert not any(o.type=='MESH' for i in CLEAR for o in gid(i).objects)
print('Cleared in working copy',retired,flush=True)
root=group('380 | Arrakeen • Five districts')
library=group('381 | Shared architectural modules',root)
routes=group('382 | Cross streets, lanes and paths',root)
def material(n):return D.materials['Basin | '+n]
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[material(n) for n in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
gold,indigo,madder,ochre,jade,copper,shell,pave=[material(n) for n in ['Gold inlay','Indigo linen','Madder','Cumin','Tarnished copper','Beaten copper','Buff render','Packed silt']]
rng=random.Random(123);rand=rng.uniform;pick=rng.choice
def local(x,y,a,u,v):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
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

# The local -Y frontage is the datum for each module. All modules are measured, not assumed.
catalog={};sources={};parts={};matkeys={}
def unpack(template):
 mesh0=template.data;vs=np.empty(len(mesh0.vertices)*3,np.float32);mesh0.vertices.foreach_get('co',vs)
 vv=(vs.reshape(-1,3)*U).tolist();ff=defaultdict(list)
 for p in mesh0.polygons:ff[mesh0.materials[p.material_index]].append(tuple(p.vertices))
 return vv,ff
def add_module(name,b,category,wear='town',base=None):
 v=[];polys=[];index=[];materials=[]
 if base:
  v,ff=unpack(base)
  for m,faces in ff.items():
   index.extend([len(materials)]*len(faces));materials.append(m);polys.extend(faces)
 for m,(vv,ff) in b.b.items():
  if not vv:continue
  k=len(v);v.extend(vv)
  index.extend([len(materials)]*len(ff));materials.append(m);polys.extend([tuple(u+k for u in face) for face in ff])
 a=np.array(v);hi=a.max(0);lo=a.min(0);a[:,:2]-=(hi[:2]+lo[:2])/2
 a[:,2]-=lo[2]+.025
 d=D.meshes.new('Wards • '+name);d.from_pydata((a/U).tolist(),[],polys)
 for m in materials:d.materials.append(m)
 d.polygons.foreach_set('material_index',np.asarray(index,np.int32));d.update()
 master=obj(library,'Module • '+name,d);hide(master)
 ng=kits[0][1].copy();ng.name='Wards | '+name
 next(n for n in ng.nodes if n.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value=master
 ng.use_fake_user=True
 catalog[name]=[category,*np.round(hi-lo,3).tolist(),wear];sources[name]=ng;parts[name]=master
def shade(l,x,y,z,w,d,m,sag=.67):
 l.cloth(m,x,y,z,w,d,sag)
 for sign in (-1,1):
  for side in (-1,1):
   l.box(wood,x+sign*w*.499,y+d*.495*side,.05,.15,.15,z+.29)
  l.box(wood,x+sign*w*.5,y,z-.23,.125,d+.14,.47)
def porch(l,x,y,w,h,m):
 l.box(wood,x,y,h-.35,w+1,3.82,.43)
 for a in (-1,1):l.box(m,x+a*(w*.5-.52),y-1.18,.08,.82,.94,h)
 l.box(m,x,y-1.86,h,w+.77,.49,.58)
def facade(l,x,y,w,h,m,variant=0):
 # A recessed door and shutter groups under the limestone brow.
 l.box(wood,x,y,1.72,w*.86,.62,h-2.82)
 for u in np.linspace(x-w*.43,x+w*.43,max(3,round(w/(4.2+.4*(variant%3))))):
  l.box(m,u,y,.21,1.63,1.11,h-.2)
 for z0 in np.arange(4.4,h-.17,3.85):
  l.box(m,x,y,z0,w*.95,1.15,2.25 if z0+2.25<h else .55)
  l.box(lime,x,y,z0,w*.96,1.54,.26)
 u=x+[-.19,0,.2][variant%3]*w
 l.box(dark,u,y-.45,.15,3.3,.83,4.27)
 l.box(copper,u,y-.88,.19,2.52,.17,3.56)
 l.box(cream,u,y-.88,4.13,4.2,1.91,.41)
 if h>10:
  l.box(shell,x,y-1.23,5.72,w*.74,2.6,.49)
  l.box(m,x,y-2.46,6.19,w*.74,.38,1.07)
  for i in [-1,1]:l.box(m,x+i*w*.357,y-1.4,6.19,.38,2.3,1.12)
def add_custom(name,cat,i):
 b=Batch(library,name);l=Lot(b)
 m=[sand,shell,earth,lime][i%4];accent=[ochre,indigo,awn,madder,jade,red][i%6]
 pr=l.prism;box=l.box;dr=l.drum
 worn='town'
 if cat=='Home':
  # Low, adjoining courtyard compounds. One-storey variants and a raised family wing.
  w=26+3*(i%4);d=23+2*(i%3);h=[4.7,5.2,8.9,6.1][i%4]
  box(pave,0,0,-.11,w,d,.26)
  pr(m,0,d/2-6,.14,w-1,11,h,.05,.97)
  facade(l,0,d/2-11.39,w-2,h,m,i)
  sx=1 if i%2 else -1
  pr(shell if i%2 else m,sx*(w/2-4.8),-5.1,.14,8.6,d-11.6,h+1.1,.04,.95)
  for v in [-1,1]:box(lime,0,d/2-6+v*4.97,h+.13,w-1,.47,.72)
  if i%3==0:l.vent(0,d/2-6,h+.12,2.4,3.2,m)
  else:pr(earth,-w*.15,d/2-6,h+.08,6,4,1.71,.11,.96)
  box(shell,0,-d/2+.52,.15,w*.42,.67,1.33)
  shade(l,-sx*(w*.5-5.9),-d*.26,3.88,8.3,6.1,accent)
  worn='edge'
 elif cat=='Trade':
  hall=name.startswith('Exchange');side=name.startswith('Bazaar')
  w,d=(76,56) if hall else ((54,39) if side else (39,32))
  box(shell,0,0,-.12,w,d,.27)
  if not side:
   h=(20+i%3*3) if hall else (9+3.6*(i%3))
   pr(m,0,d*.235,.12,w-2,d*.46,h,.08,.974)
   facade(l,0,d*.015,w*.91,h,m,i)
   pr(lime,0,d*.235,h+.06,w*.97,d*.45,.83,.04,.98)
   pr(m,w*.14,d*.24,h+.88,w*.52,d*.31,3.02,.05,.97)
   l.vent(-w*.29,d*.21,h+.79,3.5,4.4,sand)
   if hall:
    dr(lime,w*.19,d*.24,h+3.85,8.4,4.6,20,True)
    for side0 in [-1,1]:
     pr(lime,side0*(w/2-6),-11,.14,10.4,29,11,.07,.92)
     box(wood,side0*(w/2-6),-25.26,1.1,5,1,6)
    worn='fine'
  for j in range(6 if hall else 4):
   u=(j-(2.5 if hall else 1.5))*(9 if hall else w/4.32)
   for v in ([-10,10] if side else [-d*.26]):
    shade(l,u,v,5.4 if hall else 4.36,8.72 if hall else w/4.4,13 if hall else 10.6,[accent,awn,ochre,accent][j%4],.94)
    if 'Tea' in name:
     dr(wood,u,v,.12,1.48,1.07,12)
     for q in (-1,1):box(earth,u,v+q*2,.13,3,.79,.61)
    else:
     box(wood,u,v-2,.13,6.9,1.6,1.13)
     box(m,u,v+3,.13,7.5,1.5,2.6)
     for q in (-2,0,2):
      dr(earth,u+q,v-2,1.24,.73,.36,10)
      pr([red,ochre,cream][j%3],u+q,v-2,1.59,1.24,1.24,.79,.26,.06)
 elif cat=='Watch':
  box(pave,0,0,-.14,30,26,.28)
  pr(shell,0,4,.13,28,16,7.4)
  facade(l,0,-3.7,24,7.2,shell,i)
  pr(m,5,5,7.36,9,10,8+i%2*5,.11,.81)
  z=15.3+i%2*5
  box(indigo,5,5,z,8.7,9,1.3)
  pr(lime,5,5,z+1.27,11,11.5,1.34)
  porch(l,-3,-6.3,8,5.5,m)
  for q in [-1,1]:box(indigo,5+q*1.65,.6,9,.88,1.2,4.78)
  worn='edge'
 elif cat=='Public':
  plaza=name.startswith('Square');w=64 if plaza else 66+6*i
  box(lime,0,0,-.13,w,52,.34)
  box(pave,0,-4,.21,w-6,39,.12)
  if not plaza:
   pr(m,0,10,.23,w-6,27,17,.11,.95)
   facade(l,0,-3,w-11,17,m,i)
   pr(lime,0,10,17.22,w-5,26,1)
   dr(shell,0,11,18.18,11,3.14,24);dr(cream,0,11,21.31,10,6.43,24,True)
   for u in range(-21,22,6):l.prism(lime,u,-9,.24,2.2,2.2,9.23)
   box(shell,0,-8,9.37,48,10,2.1)
   worn='fine'
  else:
   for u in [-22,22]:
    for j in range(3):shade(l,u,-14+14*j,5.8,10,13.63,accent)
   for v in [-13,10]:box(shell,0,v,.29,17,1.61,.67)
   dr(earth,0,0,.29,6.5,1.26);dr(jade,0,0,1.53,6.1,.6);dr(lime,0,0,2.1,4.7,1.81,16,True)
 else:
  box(pave,0,0,-.09,48,36,.25)
  workshop=cat=='Works'
  pr(m,0,5,.12,46,23,10.1,.065,.975)
  box(lime,0,5,10.22,45.1,22.72,.64)
  for u in (-14,0,14):
   box(dark,u,-6.48,.15,11.55,.58,7.45)
   box(wood,u,-6.79,.15,9.1,.29,6.16)
   box(accent,u,-7.2,6.69,12,3.4,.65)
   if workshop:
    l.vent(u,6,10.84,2.4,3.9,earth)
    box(earth,u,-12,.17,9,4,.52)
   else:
    box(shell,u,6,10.83,10,14,2.2)
    for k in (-1,1):dr(copper,u+3*k,-12,.14,2.15,4.29,12);dr(lime,u+3*k,-12,4.42,2.3,.58,12)
  worn='edge'
 add_module(name,b,cat,worn)
def build_library():
 for j,(target,ng) in enumerate(kits):
  b=Batch(library,'Housing');label='Court' if j<8 else ('Terrace' if j<12 else 'Grand')
  add_module(label+str(j),b,'Home','fine' if j>=12 else 'town',target)
 for typ,(data,w,d) in civic.items():
  b=Batch(library,typ);b.b=data
  add_module(typ,b,{'Watch':'Watch','Fire':'Works','Water':'Utility','Caravan':'Trade'}[typ])
 if True:
  b=Batch(library,'Headquarters')
  for m,(v,fs) in civic['Watch'][0].items():
   dst,polys=b.b[m];dst.extend(v);polys.extend(fs)
  l=Lot(b)
  l.box(pave,0,0,-.15,138,85,.24)
  for side in [-1,1]:
   u=side*51
   l.prism(shell,u,0,.07,26,56,17,.12,.91)
   facade(l,u,-27.5,22,17,sand,0)
   l.prism(lime,u,0,17.06,26,54,1.77,.1,.93)
   l.vent(u,14,18.77,4.1,5.6,earth)
   l.cloth(indigo,u,-10,23.42,19,14,1.94)
   for i in [-1,1]:
    for j in [-1,1]:l.box(wood,u+i*9.46,-10+j*6.97,18.8,.23,.23,4.91)
    l.box(wood,u+i*9.46,-10,23.15,.26,14.2,.53)
   l.box(indigo,side*44,-28.37,7,3.1,1.03,4.5)
  for u in [-31,-20,20,31]:l.prism(earth,u,-35,.08,3.1,3.1,6.4);l.box(lime,u,-35,6.44,3.5,3.5,.62)
  add_module('Headquarters',b,'Watch','fine')
 for cat,prefixes in [('Home',['Cottage']*8),('Trade',['Exchange','Merchant','Bazaar','Tea','Merchant','Bazaar','Tea','Exchange']),('Public',['Square','Hall','Square','Hall']),('Watch',['Outpost']*3),('Works',['Artisan']*4),('Utility',['Store']*4)]:
  for i,prefix in enumerate(prefixes):add_custom(prefix+str(i),cat,i)
 assert len(catalog)>=50
 (W/'library.json').write_text(json.dumps(catalog,indent=1))
 print('Registered',len(catalog),'modules',flush=True)
build_library()
