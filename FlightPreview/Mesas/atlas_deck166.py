# Run after atlas166.py in a fresh background session on the same 1.6.5 copy.
# Only the cosmetic display reads the prerecorded shot. Save to a separate file.
from pathlib import Path
import bpy,bmesh
from mathutils import Vector as V,Matrix
from math import *
D=bpy.data;s=bpy.context.scene;U=s.unit_settings.scale_length
dest=Path(__file__).parent/'Atlas_Display_Only.blend'
if not bpy.app.background or dest.exists() or Path(D.filepath).name!='Arrakis_1_6_5_Flight_Deck.blend':
 raise RuntimeError('Use a disposable 1.6.5 Flight Deck copy in background mode with no existing output')
pilot=D.objects['Kestrel | Camera follower']
root=D.collections['270 | NIGHTJAR   •   04 + 06']
deck=next(a for a in root.children if a.name.startswith('285 |'))
c=D.collections.new('287 | Atlas  •  Navigation and inscriptions');root.children.link(c)
def local(a):
 x,y,z=a;return V((x+.78,z,y))/U
def start(c,n,center=(0,0,0),par=None):
 global vs,fs,mi,mats,C,N,O,PAR
 vs=[];fs=[];mi=[];mats=[];C=c;N=n;O=V(center);PAR=par
def face(m,idx):
 if m not in mats:mats.append(m)
 fs.append(tuple(idx));mi.append(mats.index(m))
def loft(m,loops,caps=True,loop=False):
 n=len(loops[0]);k=len(vs)
 for l in loops:vs.extend(l)
 for t in range(len(loops)-1+int(loop)):
  a=k+t*n;b=k+((t+1)%len(loops))*n
  for j in range(n):
   h=(j+1)%n;face(m,[a+j,a+h,b+h,b+j])
 if caps:
  face(m,range(k,k+n));face(m,range(len(vs)-n,len(vs)))
def quad(m,p):
 k=len(vs);vs.extend(p);face(m,range(k,k+len(p)))
def profile(m,ax,lo,hi,poly):
 def pt(h,x,y):return [(h,x,y),(x,h,y),(x,y,h)][ax]
 loft(m,[[pt(h,x,y) for x,y in poly] for h in (lo,hi)])
def end(bev=.009):
 mesh=D.meshes.new('NJ | '+N)
 o=D.objects.new(mesh.name,mesh);C.objects.link(o)
 o.parent=PAR or pilot;o.location=local(O) if not PAR else (0,0,0)
 for m in mats:mesh.materials.append(m)
 mesh.from_pydata([local(p)-local(O) for p in vs],[],fs)
 mesh.polygons.foreach_set('material_index',mi)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
 if bev:
  mod=o.modifiers.new('Edge roll','BEVEL');mod.width=bev/U;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.48;mod.harden_normals=True
  norm=o.modifiers.new('Panel normals','WEIGHTED_NORMAL');norm.keep_sharp=True
 return o


iv,cyan,gold,dim,relief,black,dial=[D.materials['NJ • '+n] for n in ['Pearl lume','Jade lume','Honey lume','Laser markings','Atlas lines','Recess','Instrument enamel']]
A=-.78
from mathutils import Quaternion
T=Matrix.Rotation(-.211,3,'X');origin=local((A,-1.181,-.244))
def mount(o,x,y,z,bank=0):
 o.location=origin+T@V((x,z,y))/U
 o.rotation_mode='QUATERNION'
 o.rotation_quaternion=T.to_quaternion()@Quaternion((0,0,1),bank)
def finish(bev=0):
 o=end(bev);mount(o,*O);return o
def plate(m,x,z,w,h,y0,y1,cut=.003):
 a=w/2;b=h/2;q=cut
 profile(m,1,y0,y1,[(x+u,z+v) for u,v in [(-a+q,b),(a-q,b),(a,b-q),(a,-b+q),(a-q,-b),(-a+q,-b),(-a,-b+q),(-a,b-q)]])
def band(m,x,z,r1,r2,y,t0,t1,n=36):
 def arc(r,t):return (x+r*sin(radians(t)),y,z+r*cos(radians(t)))
 for i in range(n):
  a,b=[t0+(t1-t0)*j/n for j in (i,i+1)]
  quad(m,[arc(r1,a),arc(r2,a),arc(r2,b),arc(r1,b)])
def line(m,points,y,w):
 for (a,b),(e,f) in zip(points,points[1:]):
  dx=e-a;dz=f-b;k=.5*w/hypot(dx,dz);u=-k*dz;v=k*dx
  quad(m,[(a-u,y,b-v),(a+u,y,b+v),(e+u,y,f+v),(e-u,y,f-v)])
def flat(m,x,z,w,h,y):
 line(m,[(x-w/2,z),(x+w/2,z)],y,h)

# Original fictional panel script. Each emblem is a group of two or three cut strokes.
# Unit grid. The base mark is repeated on related switches.
glyphs={
 0:['061350','0747','3543'],1:['0007463042','2646'],2:['040646420200','1335'],3:['002740','052345','2022'],
 4:['07370140','1525'],5:['0206124246','4042','2225'],6:['000747','2345','2030'],7:['0735421204','2010'],
 8:['00234547','0634','2040'],9:['020527453212','0010'],10:['0725400027','2320'],11:['07034047','143437'],
 12:['0217274240','0444','2022'],13:['0012020646','324047'],14:['010546421200','2736'],15:['002740','1232']}
def tokens(ids,x,z,y,h,m):
 w=h*.61;spacing=h*.89
 for i,g in enumerate(ids):
  x0=x+spacing*(i-(len(ids)-1)/2)
  for stroke in glyphs[g]:
   pts=[(x0+(int(a)/4-.5)*w,z+(int(b)/7-.5)*h) for a,b in zip(stroke[::2],stroke[1::2])]
   # blunt ends
   line(m,pts,y,h*.122)
start(c,'Inlaid cockpit glyphs')
lex={'L   N1':[6,0],'R   N1':[2,0],'SYNC':[10,5],'KM / H':[7,3],'M  ×  100':[1,4],'SPEED':[7,11,0],'ALT':[1,11,0],'BUS':[0,12],'FUEL':[8,6],'PUMP':[5,6],'VENT':[10,14],'LAMP':[4,9],'TRIM':[0,11],'MODE':[7,14],'COM  1':[5,15,5],'AUX':[3,12],'VHF':[3,11],'NAV':[3,5],'SQ':[3,0],'ARM':[4,12,1],'GEAR':[15,9,1]}
for o in list(deck.objects):
 if o.type!='FONT' or o.hide_render:continue
 label=o.data.body
 if label.replace('.','').isdigit():continue
 x,z,y=T.inverted()@(o.location-origin)*U
 o.hide_render=True;o.hide_set(True)
 if label in ('NAV   /   SOUTH GATE','N','S - 01'):continue
 if label.startswith('ARRAKEEN'):
  for sign in [-1,1]:
   line(dim,[(x+sign*.005,z-.006),(x+sign*.011,z+.002),(x+sign*.026,z+.009),(x+sign*.017,z-.003),(x+sign*.009,z-.004)],y,.00165)
   line(dim,[(x+sign*.018,z+.003),(x+sign*.028,z+.004)],y,.001)
  line(gold,[(x-.004,z+.005),(x,z-.008),(x+.004,z+.005),(x-.004,z+.005)],y,.0016)
  tokens([4,12,5,2,0,13],x-.073,z,y,.0135,dim);tokens([8,12,5,2,0,6],x+.073,z,y,.0135,dim)
  continue
 assert label in lex,label
 tokens(lex[label],x,z,y,max(.0066,o.data.size*U*.83),o.data.materials[0])
finish()
old=D.objects['NJ | Nav • south gate approach chart'];old.hide_render=True;old.hide_set(True)
# A packed chart and camera-independent heading-up coordinates. The carrier has no parent.
car=D.objects['Passage | Airframe'];assert car.parent is None and car.rotation_mode=='XYZ'
chart=D.images.load(str(dest.parent/'Deck166'/'Arrakeen.png'));chart.name='Atlas • Arrakeen and approaches'
chart.pack()
tex=D.materials.new('Atlas • position and heading');tex.use_nodes=True
nt=tex.node_tree;nt.nodes.clear()
def node(t,x,y):
 n=nt.nodes.new(t);n.location=(x,y);return n
L=nt.links.new
uv=node('ShaderNodeTexCoord',-905,115)
proj=node('ShaderNodeMapping',-570,115);proj.name='Aircraft to chart';proj.vector_type='POINT'
im=node('ShaderNodeTexImage',-280,115);im.image=chart;im.interpolation='Linear';im.extension='EXTEND'
em=node('ShaderNodeEmission',80,115);em.inputs[1].default_value=1.44
output=node('ShaderNodeOutputMaterial',320,115)
L(uv.outputs['UV'],proj.inputs['Vector']);L(proj.outputs[0],im.inputs['Vector']);L(im.outputs[0],em.inputs[0]);L(em.outputs[0],output.inputs[0])
def follow(inp,j,expr,prop):
 fc=proj.inputs[inp].driver_add('default_value',j);d=fc.driver;d.type='SCRIPTED'
 v=d.variables.new();v.name='a';v.type='SINGLE_PROP';target=v.targets[0];target.id=car;target.data_path=prop
 d.expression=expr
follow('Location',0,'0.5+(a-5.0)*1.5/49152.0','location[0]')
follow('Location',1,'0.5+(a-5416.48)*1.5/49152.0','location[1]')
follow('Rotation',2,'a','rotation_euler[2]')
mx=.171;mz=-.003;pointer=mz-.015;scale=5400/.145/49152
# Screen UVs are expressed relative to the fixed aircraft reticle.
start(c,'Heading-up navigation screen')
quad(tex,[(mx+x,.023,mz+z) for x,z in [(-.063,.059),(.063,.059),(.072,.05),(.072,-.05),(.063,-.059),(-.063,-.059),(-.072,-.05),(-.072,.05)]])
screenobj=finish()
mesh=screenobj.data;lay=mesh.uv_layers.new(name='Projected route')
for l in mesh.loops:
 p=mesh.vertices[l.vertex_index].co*U;lay.data[l.index].uv=((p.x-mx)*scale,(p.y-pointer)*scale)
start(c,'Atlas • heading reticle')
for r in [.026,.051]:
 for i in range(4):
  a=i*90-40;b=i*90+40
  if i==2 and r>.04:continue
  band(relief,mx,pointer,r,r+.00084,.025,a,b,28)
for i in range(-5,6):
 a=radians(i*15)
 line(iv if i==0 else cyan,[(mx+q*sin(a),pointer+q*cos(a)) for q in (.051,.0543 if i%3 else .057)],.026,.00136)
for i in [-1,1]:
 for j in range(3):
  flat(iv,mx+.065*i,pointer+j*.009,.008 if j==0 else .004,.0013,.026)
for i in [-1,1]:
 plate(dial,mx+i*.046,mz+.05,.036,.015,.025,.026,.002)
tokens([3,5,6],mx-.046,mz+.05,.028,.009,cyan)
tokens([10,5],mx+.046,mz+.05,.028,.009,iv)
for q,m,y in [(1.32,black,.027),(1,iv,.029)]:
 quad(m,[(mx+.001*x*q,y,pointer+.001*z*q) for x,z in [(-8,-8),(0,11),(8,-8),(0,-4)]])
finish()
assert all(o.data.body.replace('.','').isdigit() for o in deck.objects if o.type=='FONT' and not o.hide_render)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
