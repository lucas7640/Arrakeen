from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
import bmesh
assert Path(D.filepath).resolve()==(out/'Procession/Before.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().upper()=='7F507869FBFEA5F8076DD9F13A84047D6DD970D855659132A4AEDA59701E2AF5'
dest=out/'Procession/Study.blend'
assert not dest.exists()
def use(n):exec((out/(n+'.py')).read_text(encoding='utf-8-sig'),globals())
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
sky,ice,royal,emerald,gold,red,grey,silver,slate=sorted([m for m in D.materials if m.name.startswith('Palette |')],key=lambda m:m.name)
ivory,clay,black,lit,cyan,cedar,linen,earth,rose=[D.materials['Basin | '+q] for q in ['Ivory','Ochre','Basalt','Amber lamps','Port beacons','Cedar','Lime wash','Sun-dried earth','Red plaster']]
review=group('100 | Procession study')
square=group('101 | Long court and gates',review)
people=group('102 | Pilgrim gatherings',review)
paul=group('103 | Castle flights and angled piers',review)
homes=group('104 | Neighbourhood infill',review)
ways=group('105 | Processional paths',review)
# Instanced robe silhouettes on editable points. +Y is toward the palace.
proto=group('106 | Pilgrim shapes - source',review)
rng=np.random.default_rng(3129)
def robe(i,col):
 b=Batch(proto,'Hood')
 def shape(m,levels,n=7):
  b.rings(m,[[(x+w*cos(tau*j/n),y+d*sin(tau*j/n),z) for j in range(n)] for x,y,z,w,d in levels])
 shape(col,[(0,0,0,.26,.22),(0,0,.94,.204,.147),(0,0,1.36,.247,.145),(0,0,1.48,.15,.127)])
 wrap=[slate,sky,ivory,grey,earth,ice,clay,black,red,silver][i]
 shape(wrap,[(0,-.024,1.14,.283,.19),(0,0,1.39,.30,.202),(0,0,1.51,.144,.166)])
 shape(col,[(0,0,1.46,.136,.138),(0,.027,1.69,.15,.162),(0,.034,1.78,.082,.085)])
 shape(black,[(0,.152,1.53,.09,.038),(0,.161,1.66,.108,.045),(0,.146,1.70,.069,.028)],5)
 if i%2==0:shape(wrap,[(0,.03,1.5,.142,.17),(0,.04,1.593,.152,.181)])
 for sign in [-1,1]:
  if i==6 and sign==1:
   shape(wrap,[(.20,0,1.24,.08,.1),(.275,.09,1.46,.07,.071),(.3,.14,1.76,.047,.052)],5)
  else:shape(col,[(.223*sign,.086,.88,.065,.077),(.248*sign,0,1.28,.071,.096)],5)
 verts=[];faces=[];ids=[]
 for n,(m,(v,f)) in enumerate(b.b.items()):
  k=len(verts);verts.extend([(x/U,y/U,z/U) for x,y,z in v]);faces.extend(tuple(k+t for t in face) for face in f);ids.extend([n]*len(f))
 mats=list(b.b)
 o=mesh(proto,'Pilgrim %02d'%i,verts,faces,mats[0],True)
 for m in mats[1:]:o.data.materials.append(m)
 o.data.polygons.foreach_set('material_index',np.array(ids,np.int32))
 o.hide_render=True;o.hide_set(True)
 return o
models=[robe(i,c) for i,c in enumerate([ivory,grey,sky,linen,slate,sky,earth,ice,clay,royal])]
ng=D.node_groups.new('Crowd | One robe per point','GeometryNodeTree')
ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
ng.interface.new_socket(name='Figure',in_out='INPUT',socket_type='NodeSocketObject')
ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
def node(typ,x,y):
 o=ng.nodes.new(typ);o.location=(x,y);return o
inp=node('NodeGroupInput',-600,160);outp=node('NodeGroupOutput',400,160)
ins=node('GeometryNodeInstanceOnPoints',120,160);ref=node('GeometryNodeObjectInfo',-350,40);ref.inputs['As Instance'].default_value=True
link=ng.links.new
link(inp.outputs[0],ins.inputs['Points']);link(inp.outputs[1],ref.inputs['Object']);link(ref.outputs['Geometry'],ins.inputs['Instance']);link(ins.outputs[0],outp.inputs[0])
for name,h in [('Rotation',-220),('Scale',-380)]:
 n=node('GeometryNodeInputNamedAttribute',-360,h);n.data_type='FLOAT_VECTOR';n.inputs['Name'].default_value=name;link(n.outputs['Attribute'],ins.inputs[name])
zones=[]
def patch(label,x,y,z,length,depth,dx,dy):
 xx,yy=np.meshgrid(np.arange(0,length,dx),np.arange(0,depth,dy))
 xx+=x+np.remainder(np.rint(yy/dy),2)*dx*.43;yy+=y
 vals=rng.uniform(-1,1,xx.shape)
 xx+=.054*vals;yy+=rng.uniform(-1,1,xx.shape)*(.04 if dy>.84 else .014)
 if label=='Courtyard':
  # Rounded, uneven edges of gatherings. Keep cross aisles and the central walk open.
  take=(abs(xx-B)<328+17*np.sin(yy*.032)+9*np.cos(yy*.17))&(abs(xx-B)>12+5*np.sin(yy*.018))
  for k in [-1,1]:
   take&=abs(xx-B-k*156)>5
   take&=abs(xx-B-k*253+8*np.cos(.04*yy))>3
  take&=(abs(yy+5550-np.rint((yy+5550)/107)*107)>5+1.6*np.sin(xx*.051))
  take&=rng.random(xx.shape)>.055
 elif label=='Porch':take=(abs(xx-B)>5)&(abs(xx-B)<133)
 else:take=(abs(xx-B)>6)&(abs(xx-B)<186)&(abs(abs(xx-B)-92)>4)
 zones.append((label,xx[take],yy[take],np.broadcast_to(z,xx.shape)[take]))
patch('Porch',1167,-5437.9,10.41,266,51,.85,.86)
# Every step is 1.964 m deep. One line on alternate treads, leaving circulation strips.
zz=.41+(np.arange(0,56,2)+1)*10/56
patch('Stair',1114,-5549+55/56,zz[:,None],372,109,.93,220/56)
patch('Courtyard',941,-6510,.411,718,954,1.17,1.31)
positions=[]
for label,x,y,z in zones:
 count=len(x);print('Gathering',label,count,flush=True)
 yaw=np.arctan2(x-B,-5382.5-y)+rng.normal(0,.32,count)
 turn=rng.random(count)<.17;yaw[turn]+=rng.uniform(-1.36,1.36,turn.sum())
 scale=rng.uniform(.902,1.077,count)
 choice=rng.choice(10,count,p=[.14,.1,.15,.12,.1,.1,.07,.09,.08,.05])
 for i,master in enumerate(models):
  ix=choice==i
  pts=np.column_stack([X+x[ix]/U,Y+y[ix]/U,z[ix]/U])
  d=D.meshes.new(label+' | Group %02d'%i);d.vertices.add(len(pts));d.vertices.foreach_set('co',pts.astype(np.float32).ravel())
  for prop,val in [('Rotation',np.column_stack([np.zeros((len(pts),2)),yaw[ix]])),('Scale',np.repeat(scale[ix,None],3,axis=1))]:
   attr=d.attributes.new(prop,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',val.astype(np.float32).ravel())
  d.update();o=obj(people,d.name,d);md=o.modifiers.new('Crowd','NODES');md.node_group=ng;print(dir(md));print(dir(md.properties) if hasattr(md,'properties') else 'no properties');print(ng.interface.items_tree['Figure'].identifier)
  if hasattr(md,'properties'):print([str(q) for q in md.properties.inputs]);print(dir(md.properties.inputs[0]))
  quit()
