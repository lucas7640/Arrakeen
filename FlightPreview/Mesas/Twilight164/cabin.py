# All new fittings and area lights follow the pilot's physical airframe reference.
from mathutils import Matrix, Vector as V
root=D.objects['Kestrel | Camera follower']
equip=D.collections.new('164 | Flight deck • low light kit')
s.collection.children.link(equip)
Xv,Yv,Zv=V((1,0,0)),V((0,1,0)),V((0,0,1))
def mount(title,data):
 obj=D.objects.new('164 | '+title,data);equip.objects.link(obj)
 obj.parent=root
 return obj
def stock(title,c,metal,rough,e=0):
 m=D.materials.new('164 | '+title)
 m.use_nodes=True;m.diffuse_color=(*c,1)
 start(m.node_tree)
 b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 connect(b,'Metallic',metal);connect(b,'Roughness',rough)
 if e:
  connect(b,'Base Color',(*c,1))
  connect(b,'Emission Color',(*c,1));connect(b,'Emission Strength',e)
 else:
  p=node('TexCoord').outputs['Object']
  mill=noise(vec('MULTIPLY',p,(.34,1.,2.8)),222,2,.53,.06,'Tooling')
  worn=noise(p,18,3,.62,.12,'Patina')
  connect(b,'Base Color',vec('MULTIPLY',c,rem(worn,.30,.73,.67,1.32)))
  connect(b,'Roughness',rem(add(mul(.72,worn),mul(.28,mill)),.26,.71,rough-.08,rough+.10))
  connect(b,'Normal',bump(mill,.24,.00006))
 arrange()
 return m
alloy=stock('Edge nickel',(.315,.317,.29),.86,.29)
brass=stock('Copper ferrules',(.47,.214,.063),.82,.325)
black=stock('Moulded rubber',(.009,.012,.015),.08,.53)
steel=stock('Blued steel',(.074,.105,.129),.765,.37)
grip=stock('Oxide graphite',(.042,.048,.053),.43,.35)
burn=stock('Trigger ceramic',(.37,.033,.012),.27,.31)
ice=stock('Backlit switches',(.10,.655,.82),.12,.28,2.35)
ember=stock('Amber filament',(1.,.28,.044),.16,.26,3.15)
paper=stock('Pale legend',(.76,.69,.54),.13,.43)
# Give the hand controls softer, finely milled shoulders and contrasting inserts.
for o in D.objects:
 if not o.name.startswith('Ornithopter 2.3 | Panel | NJ |') or not o.name.endswith('pilot grip'):continue
 for sl in o.material_slots:
  if sl.material and 'Smoked nickel' in sl.material.name:sl.link='OBJECT';sl.material=steel
  elif sl.material and 'Ochre oxide' in sl.material.name:sl.link='OBJECT';sl.material=burn
  elif sl.material and 'Brushed titanium' in sl.material.name:sl.link='OBJECT';sl.material=alloy
  elif sl.material and 'Boot' in sl.material.name:sl.link='OBJECT';sl.material=black
 for p in o.data.polygons:
  if len(p.vertices)==4:p.use_smooth=True
 bev=o.modifiers.new('Grip shoulders','BEVEL');bev.width=.00057;bev.segments=3;bev.limit_method='ANGLE';bev.angle_limit=.59;bev.harden_normals=True
 o.modifiers.new('Grip face normals','WEIGHTED_NORMAL')
def begin():
 global verts,faces,indices,pal
 verts=[];faces=[];indices=[];pal=[]
def profile(c,axis,levels,mt,n=16,phase=0,across=None):
 c=V(c);ax=V(axis).normalized()
 u=ax.orthogonal().normalized() if across is None else V(across).normalized()
 v=ax.cross(u).normalized();u=v.cross(ax).normalized()
 if not mt in pal:pal.append(mt)
 prev=None
 for z,r in levels:
  ring=[]
  for j in range(n):
   angle=2*pi*j/n+phase
   ring.append(len(verts))
   verts.append(tuple(c+ax*z+u*(r*cos(angle))+v*(r*sin(angle))))
  if prev is None:faces.append(tuple(reversed(ring)));indices.append(pal.index(mt))
  else:
   for j in range(n):
    faces.append((prev[j-1],prev[j],ring[j],ring[j-1]));indices.append(pal.index(mt))
  prev=ring
 faces.append(tuple(ring));indices.append(pal.index(mt))
def tube(a,b,r,mt,n=16):
 a=V(a);b=V(b);h=(b-a).length
 profile(a,b-a,[(0,r*.8),(min(h*.18,r*.18),r),(max(h*.82,h-r*.18),r),(h,r*.8)],mt,n)
def plate(c,x,z,w,l,h,mt,cut=.0005):
 c=V(c);x=V(x).normalized();z=V(z).normalized();y=z.cross(x).normalized();x=y.cross(z).normalized()
 w*=.5;l*=.5;h*=.5;k=min(cut,w*.5,l*.5)
 if not mt in pal:pal.append(mt)
 a=len(verts)
 for d in [-h,h]:
  for dx,dy in [(-w+k,-l),(w-k,-l),(w,-l+k),(w,l-k),(w-k,l),(-w+k,l),(-w,l-k),(-w,-l+k)]:verts.append(tuple(c+dx*x+dy*y+d*z))
 faces.extend([tuple(a+i for i in reversed(range(8))),tuple(a+8+i for i in range(8))])
 for j in range(8):faces.append((a+j,a+(j+1)%8,a+8+(j+1)%8,a+8+j))
 indices.extend([pal.index(mt)]*10)
def finish(name,roll):
 mesh=D.meshes.new(name);mesh.from_pydata(verts,[],faces)
 for m in pal:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(indices,dtype=np.int32));mesh.update()
 obj=mount(name,mesh)
 if roll:
  mod=obj.modifiers.new('Machined radius','BEVEL');mod.width=roll;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.61;mod.harden_normals=True
  obj.modifiers.new('Planar normals','WEIGHTED_NORMAL')
 return obj
def fastener(c,ax,r):
 ax=V(ax).normalized();c=V(c)
 profile(c,ax,[(-r*.26,r),(0,r),(r*.21,r*.81)],alloy,18)
 profile(c,ax,[(r*.207,r*.45),(r*.217,r*.398)],black,6)
# The windscreen frame is splayed and raked. Fit two dark covers, edge beads,
# a cable channel and restrained service markings inside its existing silhouette.
begin()
N=V((0,.68081,.73246)).normalized()
for side in [-1,1]:
 def rib(y):return V((.52+side*(.191-.544*y),y,-1.905-.92949*y))
 p=rib(-.697);q0=rib(.143)
 long=(q0-p).normalized();across=long.cross(N).normalized()
 def pt(t,u=0,z=0):return p.lerp(q0,t)+across*u+N*z
 for ta,tb in [(.01,.19),(.193,.789),(.792,.996)]:
  plate(pt((ta+tb)/2,0,.001),across,N,.078,(q0-p).length*(tb-ta),.014,steel,.009)
  plate(pt((ta+tb)/2,0,.008),across,N,.052,(q0-p).length*(tb-ta)-.009,.005,grip,.006)
  for edge in [-1,1]:
   tube(pt(ta,.034*edge,.007),pt(tb,.034*edge,.007),.0037,black)
 for t in [.06,.1915,.7905,.951]:
  plate(pt(t,0,.011),across,N,.083,.042,.009,grip,.006)
  for dx in [-.028,.028]:fastener(pt(t,dx,.016),N,.006)
 for j in [-1,1]:
  tube(pt(.212,j*.010,.0125),pt(.77,j*.010,.0125),.0044,black if j==side else steel)
 for t in [.225,.395,.738]:
  plate(pt(t,0,.0168),across,N,.044,.012,.005,alloy,.002)
 for t in [.867,.875,.883]:
  plate(pt(t,0,.011),across,N,.028,.004,.002,brass,.001)
# Louvered lower sill, inset light at the bottom edge of the glass.
for dx in [-1,1]:
 c=V((.52+dx*.225,-.726,-1.220))
 plate(c,Xv,N,.43,.064,.029,steel,.012)
 plate(c+N*.016,Xv,N,.399,.039,.008,black,.004)
 for j in range(-11,12):
  plate(c+N*.021+Xv*(j*.0166),Xv,N,.005,.035,.004,grip,.001)
 for end in [-1,1]:fastener(c+N*.015+Xv*(end*.203),N,.005)
 for j in [-1,1]:
  plate(c+N*.017+V((j*.103,.018,-.016)),Xv,N,.194,.003,.002,ember,.0006)
finish('Windscreen • inner rails and defroster',.00068)
begin()
for side in [-1,1]:
 dx=.00024+side*.16792
 c=V((dx,-.20138,-.3192))
 profile(c,Yv,[(-.006,.016),(-.005,.016),(-.004,.0152),(-.003,.0143)],alloy,40)
 profile(c,Yv,[(-.001,.0118),(.0005,.0118),(.0015,.0106)],black,40)
 profile(c,Yv,[(.0014,.0093),(.002,.0093),(.00235,.0085)],burn if side<0 else grip,40)
 for j in range(-2,3):
  plate(c+Yv*.00237+Zv*(j*.0025),Xv,Yv,.0105,.00065,.00048,black,.00011)
 for sign in (-1,1):
  fastener((.00024+side*.145,-.21043,-.3192+sign*.014),Yv,.00167)
 for j in range(3):
  plate((.00024+side*.146,-.21018,-.3192+(j-1)*.004),Xv,Yv,.0058,.0015,.00085,(ice if side==1 else ember) if j<2 else black)
 # Lock ring and inset push switch facing the pilot
 c=V((.00024+side*.15391,-.2314,-.2892))
 profile(c,Zv,[(-.004,.01135),(-.0025,.01135),(-.002,.0106)],alloy,32)
 profile(c,Zv,[(.0033,.0068),(.0041,.0068),(.00465,.0058)],burn if side<0 else black,24)
 plate(c+Zv*.0047,Xv,Zv,.0048,.00092,.00026,ember if side==-1 else ice)
 for k in range(3):
  plate((.00024+side*.177,-.232+(k-1)*.0051,-.29064),Xv,Zv,.011,.002,.0012,black)
 # Bright shoulder on the sliding arm, black gaiter and copper lock.
 for z in [-.628,-.62,-.612]:
  c=V((.001+side*.15533,-.41275,z))
  profile(c,Zv,[(-.0018,.0393),(-.0012,.0401),(.001,.0401),(.0018,.0393)],brass if z==-.62 else black,48)
finish('Control grips • toggles and stops',.00016)
begin()
# Visor, lip and backlit controls. Reuse the original moving displays.
for side in [-1,1]:
 for x1,x2 in [(.005,.045),(.047,.141)]:
  c=V((side*(x1+x2)/2,-.198,-.5291))
  plate(c,Xv,Zv,x2-x1,.006,.0036,steel)
  plate(c+Zv*.00192,Xv,Zv,x2-x1-.003,.0011,.0006,alloy)
  for sign in [-1,1]:fastener(c+Xv*((x2-x1)/2-.003)*sign+Zv*.002,Zv,.00135)
 for j in range(5):
  x=side*(.091+j*.008)
  c=V((x,-.2058,-.541))
  plate(c,Xv,Zv,.0065,.0027,.006,black)
  plate(c+.0031*Zv,Xv,Zv,.004,.0012,.0005,ember if j==0 else paper if j<3 else steel)
for x in [-.158,-.089,-.030,.031,.107,.158]:
 d=V((0,.392,.92))
 for y in [-.2165,-.2635]:
  z=-.54552-(y+.22)*.426
  fastener((x,y,z+.00055),d,.00186)
for j in range(2):
 c=V((.0255+.0272*j,-.287,-.50664))
 plate(c,Xv,Zv,.008,.0012,.00045,ember if j else ice)
finish('Binnacle • layered visor and hardware',.00013)
lamps={}
def soft(name,pt,to,w,h,col,watts):
 data=D.lights.new('164 | '+name,'AREA')
 obj=mount(name,data);obj.location=pt;obj.rotation_euler=(V(to)-V(pt)).to_track_quat('-Z','Y').to_euler()
 data.shape='RECTANGLE';data.size=w;data.size_y=h
 data.color=col;data.energy=watts;data.spread=radians(118)
 data.use_custom_distance=True;data.cutoff_distance=2.85;data.volume_factor=0
 obj.visible_camera=False
 lamps[name]=data
 return data
# Three paired colour cues on the pilot station and a grazing source on the
# machined canopy. Short falloffs restrict the lamps to the flight deck.
soft('Hood',(-.047,-.172,-.46),(0,-.272,-.57),.255,.034,(.28,.74,1),.44)
soft('Dials',(.03,-.224,-.492),(.02,-.29,-.22),.23,.049,(.11,.72,.93),.24)
soft('Roof',(.17,.165,-.218),(-.08,-.344,-.57),.45,.18,(.40,.62,1),2.55)
soft('Port',(-.285,.068,-.48),(.076,-.24,-.298),.076,.31,(1,.365,.112),1.95)
soft('Seal',(.53,-.636,-1.104),(.43,-.09,-1.858),.69,.036,(1,.27,.078),4.1)
soft('Header',(.06,.138,-.983),(.86,-.036,-1.84),.224,.522,(.24,.52,1),4.7)
soft('Footwell',(.392,-.59,-.54),(.03,-.43,-.75),.19,.08,(.1,.54,.75),.81)
soft('Starboard',(.32,-.06,-.578),(.14,-.32,-.378),.068,.15,(.09,.54,.92),.78)
# Mild lens scatter, kept below the level where dial faces merge.
ng=D.node_groups.new('164 | Lens • halation','CompositorNodeTree')
ng.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=ng.nodes.new('CompositorNodeRLayers');rl.location=(-390,0)
gl=ng.nodes.new('CompositorNodeGlare');gl.location=(-50,0)
gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
gl.inputs['Threshold'].default_value=.89;gl.inputs['Size'].default_value=.43
gl.inputs['Strength'].default_value=.18
go=ng.nodes.new('NodeGroupOutput');go.location=(220,0)
ng.links.new(rl.outputs['Image'],gl.inputs['Image']);ng.links.new(gl.outputs['Image'],go.inputs['Image'])
s.compositing_node_group=ng
if hasattr(s.render,'use_compositing'):s.render.use_compositing=True
def dimmers(d):
 for name,value in d['cabin'].items():lamps[name].energy=value
 gl.inputs['Strength'].default_value=d['glow']
 log('LIGHTING',[(n,round(b.energy,3)) for n,b in lamps.items()])
