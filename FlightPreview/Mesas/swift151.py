from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))

if not bpy.app.background: raise RuntimeError('Run in background mode on a disposable copy')
dest=out/'Arrakis_1_5_1_Swift_Prototype.blend'
assert not dest.exists() and Path(D.filepath).name=='Arrakis_1_4_1_High_Watch.blend'
r=D.objects['Kestrel | Camera follower']
for o in r.children:
 if o.name.startswith(('L1 |','L2 |')) or o.type=='CAMERA':continue
 for a in [o,*o.children_recursive]:
  if a.type=='MESH':hide(a)
root=group('260 | Swift • 2x2')
body,glass,cabin,wing,roof=[group(str(261+i)+' | '+n,root) for i,n in enumerate(['Airframe','Glazing','Four seats and avionics','Eight blades','Roof and frames'])]
shell=mat('Swift titanium',(.39,.35,.29),0,.56);black=mat('Swift carbon',(.036,.044,.05),0,.42);edge=mat('Swift alloy',(.18,.21,.22),0,.72);gold=mat('Swift brass',(.75,.37,.092),0,.6);teal=mat('Swift enamel',(.026,.15,.117),0,.42);seat=mat('Swift saddle',(.29,.117,.051));light=mat('Swift headlamp',(1,.78,.45),6);blue=mat('Swift display',(.09,.62,.83),2)
pane=mat('Swift laminated',(.1,.27,.34),0,.7)
nt=pane.node_tree;mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.13
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1]);nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
def pos(x,y,z):return ((x+.46)/U,y/U,z/U)
def finish():
 for m,(v,f) in b.b.items():
  o=mesh(b.c,b.n+' • '+m.name[8:],v,f,m);o.parent=r
  if m!=pane:
   mod=o.modifiers.new('Soft seams','BEVEL');mod.width=.006;mod.segments=2
def box(m,x,y,z,w,h,d):b.box(m,x,y,z-d/2,w,h,d)
def pipe(m,p,q,r,r2=None):
 a=Vector(p);d=Vector(q)-a;u=d.normalized().orthogonal().normalized();v=d.normalized().cross(u)
 b.rings(m,[[tuple(o+R*(u*cos(tau*i/16)+v*sin(tau*i/16))) for i in range(16)] for o,R in [(a,r),(a+d,r if r2==None else r2)]])

def hull(m,rows):
 rings=[]
 for z,w,bot,top in rows:
  rings.append([(w*x,bot+(top-bot)*y,z) for x,y in [(-.68,0),(.68,0),(.94,.16),(1,.48),(.91,.79),(.65,.96),(0,1),(-.65,.96),(-.91,.79),(-1,.48),(-.94,.16)]])
 b.rings(m,rings)
b=Batch(body,'Keel')
hull(black,[(-1.76,.66,-.84,-.56),(-1.4,.98,-1.08,-.55),(.4,1.15,-1.24,-.56),(1.77,1.17,-1.23,-.55),(3.4,1.07,-1.12,-.18),(4.6,.7,-.7,.04),(6,.28,-.21,.13),(8.48,.13,-.02,.21)])
hull(shell,[(1.72,1.12,-.94,.55),(2.2,1.18,-1.01,.59),(3.6,1.03,-.9,.45),(4.68,.71,-.56,.29),(6,.3,-.16,.22),(8.55,.14,.01,.25)])
hull(edge,[(1.8,.45,.32,.59),(2.19,.56,.35,.79),(3.53,.42,.27,.66),(4.47,.18,.18,.32)])
for i in [-1,1]:
 pipe(black,(i*.39,.53,1.76),(i*.39,.53,2.52),.213,.18)
 pipe(shell,(i*.39,.53,1.8),(i*.39,.53,1.88),.224)
 for k in range(5):box(edge,i*.39,.41+.06*k,1.755,.285,.018,.025)
 pipe(teal,(i*.87,-.67,-1.26),(i*1.07,-.67,2),.064)
 box(edge,i*.68,-1.176,.7,.285,.145,1.9)
 box(black,i*.68,-1.248,.7,.195,.05,1.72)
 for k in range(4):pipe(gold,(i*.46,-1.15,.12+k*.25),(i*.85,-1.15,.12+k*.25),.025)
 pipe(black,(i*.18,.1,7.72),(i*1.53,.24,8.29),.13,.045)
 b.rings(teal,[[(i*x,y,z) for x,z in [(0,7.37),(1.57,8.18),(1.47,8.53),(0,8.45)]] for y in [.14,.21]])
 pipe(edge,(i*.13,.16,7.67),(i*.54,.75,8.44),.12,.04)
box(black,0,-.762,-1.76,1.15,.203,.16)
for k in range(6):pipe(light,((k-2.5)*.167,-.765,-1.845),((k-2.5)*.167,-.765,-1.86),.054)
finish()
# glazing
rows=[(-1.73,.75,-.62),(-1.24,.89,.27),(.41,.99,.47),(1.74,1.05,.53)]
def P(j,i,h):
 z,w,y=rows[j];return (i*(w if h else min(1.114,w+.13)),y if h else -.62,z)
b=Batch(glass,'Clear view')
def quad(m,*v):
 p,f=b.b[m];k=len(p);p.extend(v);f.append(tuple(range(k,k+4)))
quad(pane,P(0,-1,1),P(1,-1,1),P(1,1,1),P(0,1,1))
for j in [1,2]:
 for i in [-1,1]:quad(pane,P(j,i,0),P(j,i,1),P(j+1,i,1),P(j+1,i,0))
 quad(pane,P(j,-1,1),P(j+1,-1,1),P(j+1,1,1),P(j,1,1))
finish()
b=Batch(roof,'Canopy')
for j in range(4):
 pipe(black,P(j,-1,1),P(j,1,1),.027)
 if j:
  for i in [-1,1]:
   pipe(shell,P(j-1,i,1),P(j,i,1),.048)
   pipe(shell,P(j,i,0),P(j,i,1),.05)
  pipe(edge,P(j-1,0,1),P(j,0,1),.017)
for i in [-1,1]:
 pipe(shell,P(0,i,1),P(1,i,0),.062)
 pipe(shell,P(1,i,0),P(3,i,0),.067)
finish()
for i in [-1,1]:
 for j in range(2):
  x=i*.46;z=j*1.025
  b=Batch(cabin,('Front ' if not j else 'Rear ')+('left' if i<0 else 'right'))
  box(black,x,-.69,z,.68,.48,.65);box(seat,x,-.442,z-.054,.595,.12,.54)
  box(black,x,-.18,z+.253,.658,.93,.14);box(seat,x,-.13,z+.17,.55,.65,.1)
  box(seat,x,.102,z+.15,.418,.225,.16)
  for k in [-1,1]:
   pipe(black,(x+.194*k,.06,z+.102),(x+.099*k,-.345,z+.076),.035)
   box(gold,x+.098*k,-.315,z+.044,.057,.059,.022)
   box(edge,x+k*.32,-.29,z,.068,.08,.48)
  finish()
b=Batch(cabin,'Instruments')
box(black,0,-.442,-.929,1.94,.345,.442)
for i in [-1,1]:
 x=i*.46
 box(edge,x,-.367,-.701,.59,.229,.04)
 box(black,x,-.367,-.678,.56,.203,.018)
 for k in range(18):box(blue,x+(k-8.5)*.028,-.317,-.664,.009,.014+.026*(k%4==0),.005)
 for k in range(4):box(blue if k!=1 else gold,x-.114,-.36-k*.023,-.665,.223-k*.031,.008,.006)
 for k in range(6):box(light if k==1 else teal,x+.067+.029*k,-.406,-.665,.014,.039,.008)
 pipe(black,(x,-.756,-.412),(x,-.287,-.33),.037)
 box(edge,x,-.292,-.33,.11,.088,.08)
 for k in range(20):
  box(blue if k%5 else light,x+(k-9.5)*.021,-.237,-.983,.006,.013+.022*(k%5==0),.009)
 box(black,x,-.284,-.993,.51,.146,.026)
 for k in range(3):box(blue,x-.12,-.26-k*.015,-.974,.14-.027*k,.005,.005)
 for k in range(6):box(gold if k==2 else blue,x+.08+.021*k,-.277,-.974,.009,.02,.005)
box(edge,0,-.59,-.088,.185,.56,1.287)
for k in range(9):box(gold if k%3==0 else black,0,-.296,-.645+.069*k,.131,.04,.029)
finish()
for i in [-1,1]:
 for k in range(4):
  z=2.04+k*.715
  b=Batch(wing,'Rotor '+str(i)+' '+str(k))
  pipe(edge,(i*.76,.016,z),(i*1.36,.016,z),.212,.165)
  pipe(gold,(i*1.25,.016,z),(i*1.31,.016,z),.185)
  finish()
  b=Batch(wing,'Blade '+str(i)+' '+str(k))
  def blade(m,start,end):
   b.rings(m,[[(i*(1.31+u),.016+h,z+u*(k-.8)*.119+v*w+.014*u*u) for v,h in [(-.5,0),(-.22,.039),(.5,0),(-.22,-.026)]] for u,w in [start,end]])
  a=[(0,.21),(.7,.41),(3.45,.58),(4.41,.37),(4.56,.32),(4.99,.044)]
  for l in range(5):blade([black,edge,teal,gold,black][l],a[l],a[l+1])
  hinge=obj(wing,'Sweep '+str(i)+' '+str(k));hinge.parent=r;hinge.location=pos(i*1.31,.016,z)
  for m,(v,f) in b.b.items():
   o=mesh(wing,b.n,[Vector(pos(*p))-hinge.location for p in v],f,m,True);o.parent=hinge
   if i<0:o.data.flip_normals()
  fc=hinge.driver_add('rotation_euler',2);fc.driver.expression=f'{i}*(0.09+0.43*sin(frame*0.78539816+{k*.81}))'
s.frame_set(4250)
note=D.texts['START HERE.txt'];note.from_string('SWIFT | 260-265 pilot only. Left front camera. Hide 265 and 262 for cabin cutaway. Original aircraft in High Watch.\n'+note.as_string())
s['arrakeen_15_stage'] = 'swift151'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
