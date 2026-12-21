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

def pieces(o):
 d=o.data;ids=np.arange(len(d.vertices))
 def root(i):
  while i!=ids[i]:i=ids[i]
  return i
 for e in d.edges:
  a,b=e.vertices[:];ids[root(b)]=root(a)
 parts=defaultdict(list)
 for j in range(len(ids)):parts[root(j)].append(j)
 return [np.array(a) for a in parts.values()]

import bmesh
assert Path(D.filepath).stem=='Arrakis_1_20_0_Sentinel'
dest=out/'Arrakis_1_21_0_House_Colors.blend'
assert not dest.exists()
before=(s.camera.name,s.frame_current,s.frame_start,s.frame_end,len(D.actions),len(s.timeline_markers))
# Local finishes only. No material owned by the source scene is modified.
def finish(name,rgb,metal=.1,rough=.5,light=0):
 m=mat('House • '+name,rgb,light,metal)
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Roughness'].default_value=rough
 if not light:
  nodes=m.node_tree.nodes;links=m.node_tree.links
  tc=nodes.new('ShaderNodeTexCoord');tc.location=(-840,-240)
  noise=nodes.new('ShaderNodeTexNoise');noise.location=(-620,-220);noise.inputs['Scale'].default_value=84;noise.inputs['Detail'].default_value=2
  remap=nodes.new('ShaderNodeMapRange');remap.location=(-350,-220)
  remap.inputs['To Min'].default_value=rough-.13;remap.inputs['To Max'].default_value=rough+.13
  links.new(tc.outputs['Object'],noise.inputs[0]);links.new(noise.outputs['Fac'],remap.inputs[0]);links.new(remap.outputs[0],p.inputs['Roughness'])
 return m
tan=finish('Dune ceramic',(.49,.345,.212),.18,.54)
bone=finish('Pale stone',(.652,.519,.36),.14,.49)
gray=finish('Grey ceramic',(.265,.265,.254),.3,.49)
edge=finish('Burnished edge',(.369,.344,.295),.62,.32)
brown=finish('Burnt umber',(.151,.093,.058),.29,.5)
blk=finish('Carbon',(.024,.025,.028),.33,.45)
iron=finish('Iron',(.081,.084,.088),.56,.39)
void=finish('Recess',(.006,.007,.008),.12,.57)
jade=finish('Atreides green',(.012,.102,.057),.28,.45)
wine=finish('Maroon lacquer',(.233,.016,.029),.27,.4)
light=finish('Pale signal',(.38,.76,.85),.1,.34,1.6)
bronze=finish('Aged bronze',(.48,.29,.117),.51,.42)
stone=finish('Warm limestone',(.56,.51,.438),.01,.76)
ash=finish('Pearl grey',(.449,.463,.466),.02,.72)
sandstone=finish('Sandstone',(.50,.354,.226),.03,.72)
# Preserve material assignments outside of the royal precinct.
def minor(o,rule,mat2):
 v=loc(pts(o)); idx=set()
 for p in pieces(o):
  a=v[p]
  if rule(a.mean(0),np.ptp(a,axis=0)):idx.update(map(int,p))
 if not idx:return
 o.data.materials.append(mat2);slot=len(o.data.materials)-1
 for f in o.data.polygons:
  if f.vertices[0] in idx:f.material_index=slot
for i in [41,43,44,47,48,101,103,251,305,321,322,323,328,331,335,336,341,342,343,344,345,354,355]:
 for o in gid(i).objects:
  if o.type!='MESH' or o.hide_render or not o.data.materials:continue
  if o.data.users>1:o.data=o.data.copy()
  key=o.data.materials[0].name.split('| ')[-1]
  repl={'08 Dove gray':ash,'Pale dune plaster':sandstone,'Ochre':brown,'Gold inlay':bronze,'05 Sun gold':bronze,'04 Emerald':jade,'03 Atreides racing green':jade,'Ivory':stone,'Dust limestone':stone,'Chalk coping':stone,'Palm lattice':brown}.get(key)
  if i==341 and key=='08 Dove gray':repl=stone
  if i==321 and key=='Chalk coping':repl=ash
  if i==354 and o.name.startswith('Imperial silk') and key in ('03 Atreides racing green','04 Emerald'):repl=None
  if i==41 and o.name.endswith('Fremen green'):repl=wine
  if i==43 and o.name.endswith('Fremen green'):repl=wine
  if i==343 and o.name.endswith('Infill'):repl=wine
  if i==101 and key=='04 Emerald':repl=wine
  if i==322 and key=='Chalk coping':repl=wine
  if repl:o.data.materials[0]=repl
  if i==354 and o.name.startswith('Imperial silk') and key=='05 Sun gold':minor(o,lambda p,e:e[2]<5,wine)
  if i==41 and key=='Gold inlay':minor(o,lambda p,e:p[2]>135 and 35<e[0]<45,wine)
  if i==342 and key=='05 Sun gold':minor(o,lambda p,e:e[0]>180 and p[2]>190,wine)
  if i==331 and key=='Gold inlay':minor(o,lambda p,e:e[0]>179,wine)
  if i==355 and key=='05 Sun gold':minor(o,lambda p,e:e[0]>30,wine)
  if i==321 and key=='Gold inlay':minor(o,lambda p,e:1<e[2]<2.6 and e[0]>18,wine)
  if i==305 and key=='Gold inlay':minor(o,lambda p,e:e[1]>4 and e[0]<1,wine)
old=gid(361)
old.hide_render=True;old.hide_viewport=True
root=group('362 | House guard • static miniatures')
# Artwork in a local frame, shared by all instances of the same finish.
class Sculpt:
 def __init__(self,name,k=1):
  self.name=name;self.k=k;self.b=Batch(None,name)
 def loft(self,m,rings):
  self.b.rings(m,rings)
 def box(self,m,x,y,z,w,d,h,ang=0):
  self.b.box(m,x,-y,z-h/2,w,d,h,ang)
 def lathe(self,m,sections,x=0,f=0,n=64):
  self.loft(m,[[(x+r*cos(a),-f+r*sin(a),z) for a in np.arange(n)*tau/n] for z,r in sections])
 def fore(self,m,x,z,sections,n=48,phase=0):
  self.loft(m,[[(x+r*cos(a),-y,z+r*sin(a)) for a in np.arange(n)*tau/n+phase] for y,r in sections])
 def flank(self,m,sign,f,z,sections,n=48):
  self.loft(m,[[(sign*x,-f+sign*r*cos(t),z+r*sin(t)) for t in np.arange(n)*tau/n] for x,r in sections])
 def shell(self,m,x,levels):
  # Forward-facing chamfered sections. Each row is a slice of the silhouette.
  def row(f,w,zc,h,v):
   r=min(w,h)*v;w/=2;h/=2
   return [(x+a,-f,zc+b) for a,b in [(-w+r,-h),(w-r,-h),(w,-h+r),(w,h-r),(w-r,h),(-w+r,h),(-w,h-r),(-w,-h+r)]]
  self.loft(m,[row(*line) for line in levels])
 def side(self,m,sign,start,end,path):
  self.loft(m,[[(sign*x,-y,z) for y,z in path] for x in [start,end]])
 def finish(self):
  data=[]
  for m,(verts,faces) in self.b.b.items():
   mesh=D.meshes.new(self.name+' / '+m.name.split('• ')[-1])
   mesh.from_pydata([(x*self.k/U,y*self.k/U,z*self.k/U) for x,y,z in verts],[],faces)
   mesh.materials.append(m)
   bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(mesh);bm.free()
   mesh.update()
   data.append(mesh)
  return data
def foundation(b):
 b.lathe(blk,[(-.045,2.32),(.065,2.32),(.13,2.19)])
 b.lathe(gray,[(.12,2.2),(.18,2.24),(.30,2.14)])
 b.lathe(iron,[(.28,2.1),(.59,2.04)])
 b.lathe(edge,[(.564,2.06),(.62,2.095),(.65,2.04)])
 b.lathe(blk,[(.63,1.78),(.83,1.74)])
 for j in range(20):
  t=tau*j/20
  b.loft(brown if j%5==0 else gray if j%5==1 else b.main, [[(r*cos(t+a),r*sin(t+a),z) for a in np.linspace(-.143,.143,5)]+[(1.97*cos(t+a),1.97*sin(t+a),z) for a in np.linspace(.143,-.143,5)] for z,r in [(.307,2.145),(.536,2.115)]])
  b.lathe(blk,[(.30,.048),(.32,.048)],1.9*cos(t),-1.9*sin(t),8)
 b.lathe(iron,[(.78,1.98),(.84,2.01),(.94,1.87)])
 b.lathe(b.main,[(.928,1.88),(1.10,1.72),(1.21,1.48)])
 b.lathe(blk,[(1.2,1.49),(1.3,1.35)])
def create(kind,royal=False):
 b=Sculpt(kind+(' • court' if royal else ' • wall'),{'Rail':3.2,'Cluster':.78,'Pod':1}[kind])
 b.main=jade if royal else tan
 cover=b.main
 foundation(b)
 sh=b.shell;side=b.side;box=b.box;fore=b.fore
 if kind=='Rail':
  sh(iron,0,[(-1.96,2.01,1.9,1.05,.21),(-1.4,3.32,1.92,1.68,.26),(.81,3.29,1.79,1.62,.22),(1.44,2.06,1.69,1.04,.25)])
  sh(cover,0,[(-1.94,1.98,2.23,.59,.2),(-1.42,3.29,2.41,1.09,.31),(-.4,3.28,2.38,1.17,.32),(.66,2.21,2.07,.88,.33)])
  sh(blk,0,[(-1.47,1.28,2.76,.65,.22),(-1,1.56,2.64,1.50,.21),(.48,1.57,2.52,1.99,.21),(1.57,1.26,2.46,1.95,.21)])
  for j,sg in enumerate([-1,1]):
   # Two vertically separated, blunt, tapered blades
   z=2.46+sg*.481
   sh(iron,0,[(.15,1.24,z,.84,.18),(1.68,1.14,z,.78,.23),(2.15,.93,z,.7,.22),(4.72,.88,z,.67,.22),(5.18,.78,z,.59,.2)])
   sh(gray,0,[(1.28,1.17,z,.65,.26),(1.85,1.13,z,.69,.24),(2.39,.98,z,.64,.25),(4.85,.955,z,.58,.29)])
   sh(cover,0,[(-.96,.93,z+.24*sg,.36,.24),(-.60,1.32,z+.32*sg,.43,.22),(1.59,1.33,z+.34*sg,.45,.2),(2.7,1.05,z+.30*sg,.28,.24),(3.92,1.0,z+.27*sg,.20,.23),(4.31,.85,z+.245*sg,.11,.21)])
   sh(blk,0,[(4.82,1.013,z,.73,.19),(5.11,1.012,z,.73,.19),(5.32,.84,z,.55,.22)])
   sh(edge,0,[(5.318,.81,z,.52,.22),(5.36,.774,z,.48,.24)])
   sh(void,0,[(5.355,.706,z,.39,.23),(5.37,.67,z,.345,.25)])
   box(gray,0,5.384,z+.056*sg,.47,.023,.043)
   box(light,0,5.385,z-.098*sg,.37,.027,.024)
   for sign in [-1,1]:
    side(blk,sign,.438,.501,[(2.4,z-.119),(4.73,z-.119),(4.83,z+.042),(2.6,z+.042)])
    side(edge,sign,.5,.511,[(2.58,z-.088),(4.69,z-.088),(4.74,z-.058),(2.61,z-.058)])
    box(blk,sign*.366,3.25,z-.29*sg,.17,3.14,.116)
    box(light,sign*.45,3.22,z-.321*sg,.018,2.63,.026)
    for ii in range(3):
     box(brown,sign*.531,2.52+.118*ii,z+.30*sg,.062,.063,.132)
  for sign in [-1,1]:
   side(cover,sign,1.06,1.68,[(-1.6,1.38),(-1.6,2.36),(-1.17,2.71),(-.09,2.75),(.98,2.36),(1.4,1.57),(1.15,1.26),(-.96,1.26)])
   side(brown,sign,1.679,1.71,[(-1.56,1.52),(.97,1.52),(1.24,1.73),(-1.56,1.73)])
   for r,a,v,m in [(.627,1.69,1.76,blk),(.534,1.75,1.81,edge),(.455,1.8,1.83,iron),(.31,1.82,1.86,gray),(.195,1.85,1.88,brown)]:
    b.flank(m,sign,.054,2.05,[(a,r),(v,r*.96)])
   for j in range(6):
    box(iron,1.714*sign,-1.393+.117*j,2.068,.072,.072,.45)
   for j in range(5):
    box(blk,sign*.9,-1.19+.173*j,2.979,.41,.102,.046)
  for j in range(7):box(iron,0,-.416+j*.233,3.492,.90,.13,.062)
  sh(brown,0,[(1.15,1.367,3.278,.422,.3),(1.38,1.367,3.278,.422,.30)])
 if kind=='Pod':
  sh(iron,0,[(-1.46,1.54,1.41,.58,.21),(-.85,3.26,1.52,.91,.24),(.76,3.25,1.56,.99,.27),(1.2,2.45,1.46,.64,.28)])
  sh(cover,0,[(-1.61,.64,1.79,.86,.29),(-.65,1.2,2.07,1.95,.24),(.86,.88,2,1.82,.22),(1.45,.38,1.67,.92,.25)])
  sh(blk,0,[(.94,.37,2.15,.59,.19),(1.51,.27,1.83,.55,.21)])
  for z in [1.78,1.87]:box(light,0,1.518,z,.17,.019,.036)
  for sign in [-1,1]:
   x=sign*1.292
   sh(iron,x,[(-1.61,1.41,2.46,1.26,.23),(-1.26,2.04,2.54,1.79,.21),(1.51,2.04,2.54,1.79,.21)])
   sh(cover,x,[(-1.68,1.36,2.61,1.18,.27),(-1.27,2.16,2.63,1.94,.22),(.73,2.16,2.63,1.94,.22),(1.48,2.122,2.61,1.90,.22)])
   sh(brown,x,[(.83,2.18,2.63,1.96,.22),(1.032,2.18,2.63,1.96,.22)])
   sh(edge,x,[(1.46,2.127,2.61,1.91,.22),(1.56,2.1,2.61,1.86,.22)])
   sh(blk,x,[(1.553,1.986,2.61,1.75,.24),(1.595,1.966,2.61,1.73,.24)])
   sh(cover,x,[(.22,1.60,3.61,.13,.21),(1.60,1.61,3.601,.15,.21),(1.83,1.31,3.56,.076,.22)])
   for r in range(2):
    for j in range(-1,2):
     u=x+j*.604;z=2.61+(r-.5)*.667
     fore(gray,u,z,[(1.59,.332),(1.641,.327)],6,pi/6)
     fore(edge,u,z,[(1.64,.28),(1.673,.267)],24)
     fore(void,u,z,[(1.671,.244),(1.682,.236)],32)
     fore(iron,u,z,[(1.681,.189),(1.702,.171)],24)
     fore(blk,u,z,[(1.701,.164),(1.721,.144)],12)
     box(brown if not royal else wine,u,1.722,z,.027,.013,.221)
   for j in range(6):
    box(blk,x,-1.04+.19*j,3.608,.966,.125,.021)
    box(gray,x,-1.04+.19*j,3.626,.91,.05,.035)
   side(iron,sign,2.37,2.409,[(-1.1,2.05),(.1,2.05),(.61,2.57),(.61,3.12),(-1.1,3.12)])
   for r in range(5):box(edge,sign*2.421,-.96+r*.166,2.59,.06,.078,.88)
   box(wine if royal else gray,sign*2.404,1.259,2.641,.067,.244,.981)
   if royal:box(wine,x,1.305,3.675,1.45,.109,.025)
 if kind=='Cluster':
  # Folded wing profile surrounding a compact, scalloped nose
  sh(iron,0,[(-1.69,1.47,1.66,.89,.22),(-.78,3.34,1.74,1.31,.26),(.8,2.64,1.83,1.57,.25),(1.59,1.46,1.83,1.20,.32)])
  sh(blk,0,[(-1.87,1.18,1.97,.65,.22),(-1.31,2.16,2.18,1.19,.28),(.27,2.21,2.14,1.20,.23),(1.67,1.46,2.02,.92,.27)])
  sh(jade,0,[(-1.94,.88,2.31,.43,.22),(-1.32,1.85,2.56,.75,.26),(.20,1.6,2.56,.645,.32),(1.58,.85,2.57,.32,.32),(1.86,.47,2.55,.15,.28)])
  sh(iron,0,[(-1.5,.66,2.83,.11,.28),(-1.24,.82,2.92,.135,.3),(.15,.68,2.89,.11,.28),(1.16,.4,2.775,.11,.29)])
  for j in range(5):box(edge,0,-1.14+j*.182,2.996-j*.004,.52,.085,.032)
  for sign in (-1,1):
   side(jade,sign,1.03,1.59,[(-1.61,1.84),(-1.2,2.56),(-.76,2.74),(.74,2.44),(1.74,1.52),(.94,1.28),(-.69,1.25)])
   side(brown,sign,1.59,1.617,[(-1.35,1.74),(.55,1.53),(1.24,1.67),(.79,2.17),(-1.0,2.47)])
   side(tan,sign,1.61,1.675,[(-1.19,1.86),(.48,1.65),(1.10,1.72),(.7,2.075),(-.99,2.35)])
   side(wine,sign,1.674,1.69,[(-.45,1.80),(-.19,1.766),(.12,2.182),(-.15,2.226)])
   sh(jade,sign*.875,[(.32,1,1.89,1.1,.36),(1.15,.89,2.01,1.28,.32),(1.93,.57,1.99,1.09,.36),(2.31,.31,1.92,.67,.36)])
   sh(wine,sign*.875,[(1.32,.837,2.002,1.256,.32),(1.46,.78,2.002,1.22,.32)])
   box(light,sign*.875,2.32,1.94,.061,.025,.31)
  fore(iron,0,1.9,[(.56,.87),(1.57,.808),(2.23,.72)],12,pi/12)
  fore(blk,0,1.9,[(2.20,.735),(2.42,.737)],12,pi/12)
  fore(gray,0,1.9,[(2.42,.75),(2.52,.698)],12,pi/12)
  fore(light,0,1.9,[(2.518,.664),(2.549,.654)],48)
  fore(void,0,1.9,[(2.548,.624),(2.578,.61)],48)
  for j in range(6):
   t=j*pi/3;u=.407*cos(t);v=1.9+.407*sin(t)
   fore(gray,u,v,[(2.575,.177),(2.69,.168)],8,pi/8)
   fore(iron,u,v,[(2.683,.164),(2.775,.149)],16)
   fore(void,u,v,[(2.771,.119),(2.78,.109)],16)
  fore(edge,0,1.9,[(2.575,.204),(2.69,.17)],6)
  fore(blk,0,1.9,[(2.69,.147),(2.722,.13)],6)
  fore(light,0,1.9,[(2.722,.093),(2.726,.086)],6)
 return b.finish()
library={}
spots=[]
def place(kind,x,y,z,side,royal=False):
 key=kind,royal
 if key not in library:library[key]=create(kind,royal)
 idx=len(spots)+1;spots.append((kind,x,y,z,side,royal))
 parent=obj(root,('Court' if royal else 'Wall')+' %02d • '%idx+kind)
 parent.location=pos(x,y,z);parent.rotation_euler.z=pi if side==1 else 0
 parent.empty_display_size=.05
 k={'Rail':3.2,'Pod':1,'Cluster':.78}[kind]
 for mesh in library[key]:
  o=obj(root,('%02d | '%idx)+mesh.name,mesh);o.parent=parent
  mod=o.modifiers.new('Edge highlights','BEVEL');mod.width=.016*k/U;mod.segments=3;mod.harden_normals=True
  mod=o.modifiers.new('Broad faces','WEIGHTED_NORMAL');mod.keep_sharp=True
for x,A,Y1,B,Y2,z,side in [(-2270,-2470,-8330,-1150,-8170,112,-1),(3600,1980,-8150,4290,-8360,112,-1),(-2810,-3960,8510,-1930,8240,130,1),(1840,1140,8360,3240,8610,130,1)]:
 y=Y1+(Y2-Y1)*(x-A)/(B-A)
 plinth=Batch(root,'Wall terrace '+str(x))
 def boundary(Z,w,q,r):
  return [(x+u,y+side*6+v,z+Z) for u,v in [(-w+r,-q),(w-r,-q),(w,-q+r),(w,q-r),(w-r,q),(-w+r,q),(-w,q-r),(-w,-q+r)]]
 plinth.rings(sandstone,[boundary(-.15,36,23,7),boundary(4.06,33.9,20.9,7)])
 plinth.rings(brown,[boundary(4.05,34,21,7),boundary(4.21,34,21,7)])
 plinth.rings(stone,[boundary(4.2,34.2,21.2,7),boundary(4.52,34,21,7)])
 plinth.flush()
 z+=4.52
 place('Rail',x,y,z,side)
 for sg in (-1,1):place('Pod',x+sg*22,y+side*15,z,side)
for sg in (-1,1):
 place('Rail',sg*403,8160,203,1)
 for j in [-1,1]:place('Pod',sg*403+j*22,8175,203,1)
for o in gid(251).objects:
 if o.name.startswith('Crown | Gold'):
  v=pts(o);x,y,_=(v.min(0)+v.max(0))/2
  place('Cluster' if y<500 else 'Pod',x,y,v[:,2].max(),-1 if y<500 else 1,True)
assert len(spots)==22
s.view_layers[0].update()
for key,meshes in library.items():
 verts=np.vstack([np.array([v.co[:] for v in mesh.vertices])*U for mesh in meshes])
 print(key,np.round(np.ptp(verts,axis=0),3),flush=True)
for o in root.objects:
 if o.parent:o.hide_set(True)
s.view_layers[0].update()
for kind,x,y,z,side,royal in spots:
 hit,p,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),pos(x,y,z+20),(0,0,-1))
 assert hit and abs(p.z*U-z)<.025,(kind,x,y,z,p.z*U,o)
for o in root.objects:
 if o.parent:o.hide_set(False)
s.view_layers[0].update()
print('22 supports checked',flush=True)
assert before==(s.camera.name,s.frame_current,s.frame_start,s.frame_end,len(D.actions),len(s.timeline_markers))
if '--save121' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True)
import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))


out=out/'House121';out.mkdir(exist_ok=True)
s.render.use_persistent_data=True;s.cycles.samples=24;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.volume_bounces=0
s.render.resolution_percentage=100;s.render.resolution_x=2560;s.render.resolution_y=1440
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
look('Rail',(3627,-8331,130),(3600,-8303,122),46)
look('Pod',(3630,-8325,123.82),(3622,-8312.27,118.3),55)
s.view_settings.exposure+=.48
look('Mini',(-422,-158,153),(-428.77,-149.75,149.74),59)
look('Royal',(-538,773,103.2),(-529,760.9,97.98),55)
s.view_settings.exposure-=.48
look('Side',(3636,-8309,126.52),(3600,-8302,122.52),42)
look('Wall',(3630,-8376,148),(3600,-8306,120),39)
look('Palace',orient(0,-1240,620),orient(0,406,99),40)
look('Alia',(1430,-1449,318),(1117,140,260),39)
s.view_settings.exposure+=.28
look('Deck',(-320,1190,285),(-144,812,175),54,f=5760)
look('Court',(-135,1300,155),(-180,1030,28),48,f=5760)
look('Terrace',(-540,1750,410),(-160,830,120),38,f=5760)
s.view_settings.exposure-=.28

# Detached review stage only, created after saving.
rot=0
for kind,x0,f0,royal in [('Rail',-10,0,False),('Pod',5,0,False),('Cluster',13,0,True)]:
 place(kind,x0,-10500+f0,20,-1,royal)
b=Batch(root,'Temporary comparison plinth')
b.box(stone,0,-10500,17.96,150,150,2)
b.flush()
look('Lineup',(0,-10556,52),(0,-10504,24),ort=41)
