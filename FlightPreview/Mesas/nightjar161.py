"""Swift / Nightjar — 4 crew plus 6 troops. Run in Blender 5.3 on the named Swift copy only.
Sketch axes in metres: x right, y aft, z up. Pilot at (-0.78,0,0)."""
from pathlib import Path
import bpy, bmesh, hashlib, json
from math import *
from mathutils import Vector as V, Matrix
from collections import defaultdict
D=bpy.data; s=bpy.context.scene
out=Path(__file__).parent
if not bpy.app.background: raise RuntimeError('Run in background mode on a disposable copy')
dest=out/'Arrakis_1_6_1_Nightjar.blend'
src=Path(D.filepath)
# Accept the archived checkpoint or the corresponding output of this release.
assert src.name == 'Arrakis_1_5_1_Swift_Prototype.blend' and not dest.exists()
assert s.get('arrakeen_15_stage') == 'swift151' or hashlib.sha256(src.read_bytes()).hexdigest().startswith('1ed128449ed9')
if 'arrakeen_15_stage' in s:
 del s['arrakeen_15_stage']
U=s.unit_settings.scale_length
assert U==1.5 and s.camera.name=='Passage | Pilot'
pilot=D.objects['Kestrel | Camera follower']
old, = [c for c in D.collections if c.name.startswith('260 | Swift • ')]
old.hide_render=True;old.hide_viewport=True
def col(name,par=None):
 c=D.collections.new(name);(par or s.collection).children.link(c);return c
root=col('270 | NIGHTJAR   •   04 + 06')
keel,top,glass,seats,troops,ctrl,arms,wings,tail,trim,doors=[col(str(i+271)+' | '+label,root) for i,label in enumerate(['Chassis and folded gear','Roof and canopy cage','Laminated panes','Crew • two by two','Troops • facing banks','Pilot • grips and pedals','Stacked shoulders','Wing pairs • animated','Tail drive and fins','Cabin • deck and trim','Boarding doors'])]
def paint(name,rgb,m=.1,r=.4,emit=0,grain=False):
 a=D.materials.new('NJ • '+name);a.diffuse_color=(*rgb,1);a.use_nodes=True
 tr=a.node_tree;bs=tr.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*rgb,1)),('Metallic',m),('Roughness',r),('Emission Color',(*rgb,1)),('Emission Strength',emit)]:bs.inputs[k].default_value=v
 if grain:
  noise=tr.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=95;noise.location=(-650,80)
  co=tr.nodes.new('ShaderNodeTexCoord');co.location=(-860,100);tr.links.new(co.outputs['Object'],noise.inputs['Vector'])
  bump=tr.nodes.new('ShaderNodeBump');bump.location=(-340,0);bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.0018
  tr.links.new(noise.outputs['Fac'],bump.inputs['Height']);tr.links.new(bump.outputs[0],bs.inputs['Normal'])
 return a
shell=paint('Storm grey',(.084,.115,.156),.59,.363,grain=True)
panel=paint('Ceramic armour',(.052,.075,.103),.52,.4,grain=True)
steel=paint('Brushed titanium',(.32,.383,.423),.78,.276)
edge=paint('Smoked nickel',(.097,.108,.124),.78,.3)
carbon=paint('Graphite',(.025,.035,.049),.35,.405,grain=True)
rubber=paint('Boot',(.009,.013,.019),.01,.58)
void=paint('Recess',(.003,.006,.009),.02,.68)
jade=paint('Deep Atreides',(.012,.102,.088),.55,.29)
ochre=paint('Ochre oxide',(.68,.247,.043),.38,.34)
white=paint('Stencils',(.59,.68,.69),.28,.43)
fabric=paint('Flight pads',(.077,.135,.15),.02,.81,grain=True)
fabric2=paint('Troop webbing',(.136,.161,.165),.02,.78,grain=True)
belt=paint('Seat belt',(.024,.031,.039),.04,.73)
screen=paint('Black glass',(.002,.008,.012),.42,.22)
ice=paint('Legends',(.23,.78,1),.03,.22,2.6)
warm=paint('Amber', (1,.329,.057),.12,.28,3)
led=paint('Search lamp',(.66,.87,1),.03,.22,9)
glassmat=paint('Visor',(.035,.102,.154),.39,.24)
nt=glassmat.node_tree
def node(n,x,y):
 a=nt.nodes.new('ShaderNode'+n);a.location=(x,y);return a
mix=node('MixShader',365,70);trans=node('BsdfTransparent',100,220);lw=node('LayerWeight',-450,310)
mp=node('MapRange',-210,320)
mp.inputs['To Min'].default_value=.049;mp.inputs['To Max'].default_value=.45
nt.links.new(lw.outputs['Facing'],mp.inputs[0]);nt.links.new(mp.outputs[0],mix.inputs[0])
nt.links.new(trans.outputs[0],mix.inputs[1]);nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[2])
nt.nodes.get('Material Output').location=(590,50);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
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
def box(m,p,size,F=None,cut=.0):
 x,y,z=[q/2 for q in size];a=min(x,y)*cut
 rect=[(-x+a,-y),(x-a,-y),(x,-y+a),(x,y-a),(x-a,y),(-x+a,y),(-x,y-a),(-x,-y+a)] if cut else [(-x,-y),(x,-y),(x,y),(-x,y)]
 loft(m,[[V(p)+(F@V((i,j,h)) if F else V((i,j,h))) for i,j in rect] for h in [-z,z]])
def profile(m,ax,lo,hi,poly):
 def pt(h,x,y):return [(h,x,y),(x,h,y),(x,y,h)][ax]
 loft(m,[[pt(h,x,y) for x,y in poly] for h in (lo,hi)])
def rod(m,a,b,r,r2=None,n=16):
 a=V(a);b=V(b);w=(b-a).normalized();u=w.orthogonal().normalized();v=w.cross(u)
 loft(m,[[p+R*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)] for p,R in [(a,r),(b,r if r2==None else r2)]])
def beam(m,a,b,w,h=None):
 d=V(b)-V(a);box(m,(V(a)+V(b))*.5,(w,h or w,d.length),d.to_track_quat('Z','Y').to_matrix())
def ring(m,p,outer,inner,d,axis=1,n=48):
 def co(t,r,i):
  a=r*cos(i*tau/n);b=r*sin(i*tau/n);return V(p)+V([(t,a,b),(a,t,b),(a,b,t)][axis])
 loft(m,[[co(t,r,i) for i in range(n)] for t,r in [(-d/2,outer),(d/2,outer),(d/2,inner),(-d/2,inner)]],False,True)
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
def hx(m,sections):
 loft(m,[[(x*w,y,l+(h-l)*t) for x,t in [(-.64,0),(.64,0),(.86,.1),(.995,.42),(.995,.64),(.86,.91),(.58,1),(-.58,1),(-.86,.91),(-.995,.64),(-.995,.42),(-.86,.1)]] for y,w,l,h in sections])
def turn(axis,theta):return Matrix.Rotation(theta,3,axis)
# Load-bearing undercarriage, flat walkable deck and fluted armour
start(keel,'01 • ventral tub')
hx(carbon,[(-2.06,.93,-.936,-.57),(-1.51,1.32,-1.321,-.66),(-.79,1.494,-1.49,-1.151),(1.59,1.62,-1.54,-1.153),(6.98,1.58,-1.495,-1.15),(7.61,1.44,-1.34,-1.13),(8.47,1.04,-.935,-.77)])
box(panel,(0,3.025,-1.21),(2.96,8.61,.135),cut=.27)
box(carbon,(0,7.38,-.142),(2.73,.148,2.04),cut=.09)
for i in (-1,1):
 for a,b in [(-1.18,1.56),(1.59,2.53),(2.56,4.16),(4.19,5.43),(5.46,7.43)]:
  profile(panel,1,a,b,[(i*x,z) for x,z in [(1.26,-1.44),(1.53,-1.269),(1.58,-1.08),(1.45,-1.04),(1.2,-1.33)]])
 for y in [-.47,5.94]:
  box(rubber,(i*.956,y,-1.485),(.483,1.66,.18),cut=.6)
  box(shell,(i*.956,y,-1.59),(.385,1.55,.12),cut=.69)
  rod(edge,(i*.95,y-.66,-1.65),(i*.95,y+.66,-1.65),.058)
  for a in [-.42,.42]:box(steel,(i*.954,y+a,-1.649),(.31,.067,.061))
end(.021)
start(trim,'02 • non-slip continuous aisle')
for j in range(15):
 y=-.93+.541*j
 box(edge,(0,y,-1.131),(.792,.53,.036),cut=.069)
 for a in range(5):box(rubber,(0,y-.18+.09*a,-1.11),(.58,.025,.009))
 for i in [-1,1]:
  box(steel,(i*.357,y,-1.11),(.018,.527,.009))
  if not j%2:box(warm,(i*.356,y,-1.103),(.012,.134,.007))
for i in [-1,1]:
 for x in [.55,1.01,1.244]:box(edge,(i*x,3.08,-1.122),(.036,8.38,.035))
end(.002)
# Nose and transparent windscreen
start(keel,'03 • raked chin')
hx(shell,[(-2.08,.914,-.81,-.53),(-1.94,1.188,-.973,-.524),(-1.52,1.359,-1.244,-.59),(-1.22,1.453,-1.39,-.812)])
box(carbon,(0,-2.064,-.71),(1.68,.125,.201),cut=.52)
for i in [-1,1]:
 for x in [.425,.621,.812]:
  rod(edge,(i*x,-2.081,-.707),(i*x,-2.141,-.707),.095,.082)
  rod(led,(i*x,-2.143,-.707),(i*x,-2.149,-.707),.058)
 for z in [-.649,-.698,-.747]:box(panel,(i*.128,-2.13,z),(.222,.014,.02))
 # lower cheek contours
 loft(panel,[[(i*x,y,z) for x,z in [(w-.12,h),(w,h),(w,l+.17),(w-.14,l),(w-.22,l)]] for y,w,l,h in [(-1.977,1.133,-.96,-.51),(-1.21,1.45,-1.24,-.558),(.38,1.553,-1.257,-.55),(1.67,1.61,-1.26,-.534)]])
 # run dark chine across the lower cockpit
 for a,b in [((1.18,-1.942,-.68),(1.474,-1.2,-.738)),((1.474,-1.2,-.738),(1.571,.371,-.74)),((1.571,.371,-.74),(1.628,1.639,-.74))]:
  beam(carbon,(i*a[0],a[1],a[2]),(i*b[0],b[1],b[2]),.054)
 for j in range(7):beam(steel,(i*1.589,.672+j*.101,-.863),(i*1.594,.73+j*.101,-.948),.027)
end(.016)
# Each cabin has an open interior. Roof, doors and glass separately removable.
def pt(j,i,up):
 y,w,h,base,yb=[(-1.08,1.175,.736,1.108,-1.994),(.49,1.349,.894,1.547,.389),(1.69,1.403,.895,1.599,1.67)][j]
 return (i*(w if up else base),y if up else yb,h if up else -.528)
start(glass,'04 • panoramic brow')
for i in [-1,1]:
 quad(glassmat,[pt(0,0,0),pt(0,i,0),pt(0,i,1),pt(0,0,1)])
 for j in range(2):
  quad(glassmat,[pt(j,i,0),pt(j,i,1),pt(j+1,i,1),pt(j+1,i,0)])
  quad(glassmat,[pt(j,0,1),pt(j,i,1),pt(j+1,i,1),pt(j+1,0,1)])
end(0)
start(top,'05 • raked canopy frame')
for j in range(3):
 beam(carbon,pt(j,-1,1),pt(j,1,1),.07 if j<2 else .145,.09)
 if j:
  beam(panel,pt(j-1,0,1),pt(j,0,1),.14,.08)
 for i in [-1,1]:
  beam(shell,pt(j,i,0),pt(j,i,1),.084 if j!=2 else .151)
  if j:
   beam(carbon,pt(j-1,i,1),pt(j,i,1),.129,.118)
   beam(shell,pt(j-1,i,0),pt(j,i,0),.113)
   a=V(pt(j-1,i,1));c=V(pt(j,i,1))
   beam(steel,a+V((i*.055,0,.032)),c+V((i*.055,0,.032)),.024)
beam(carbon,pt(0,0,0),pt(0,0,1),.043,.061)
beam(edge,pt(0,-1,0),pt(0,1,0),.072,.11)
end(.012)

# Transport cabin. Fixed rails and inward seats, plug doors can be hidden individually
for i in [-1,1]:
 side='port' if i<0 else 'starboard'
 start(keel,side+' • shoulder and sill')
 box(panel,(1.51*i,4.537,-.168),(.178,3.43,2.063))
 for y in [1.71,2.79,6.28,7.29]:
  beam(shell,(1.45*i,y,-1.158),(1.45*i,y,.83),.127,.136)
 box(carbon,(1.527*i,4.493,-1.096),(.177,5.615,.105))
 box(steel,(1.607*i,4.493,-1.081),(.027,5.611,.026))
 for y in [3.08,3.94,4.98,6.02]:
  box(edge,(1.394*i,y,-.086),(.068,.105,1.79))
  box(steel,(1.347*i,y,.293),(.045,.074,.33))
 for h in range(3):
  y=3.444+h*1.1
  box(carbon,(i*1.378,y,.354),(.107,.81,.317))
  box(ice,(i*1.318,y,.309),(.017,.587,.015))
  for t in range(7):box(edge,(i*1.322,y-.26+t*.085,.421),(.021,.028,.081))
 end(.012)
 for j,y in enumerate([2.25,6.775]):
  start(doors,side+(' • crew hatch' if j==0 else ' • aft hatch'),(1.49*i,y,0))
  box(edge,(1.478*i,y,-.168),(.195,1.024,1.932))
  for k in [-1,1]:
   profile(shell,0,i*1.575,i*1.605,[(y+dy,z) for dy,z in [(-.465,.014),(-.465,.518),(-.314,.758),(.464,.758),(.464,.014)]] if k==1 else [(y+dy,z) for dy,z in [(-.47,-.016),(-.47,-.879),(-.297,-1.028),(.466,-1.028),(.466,-.016)]])
  for k in [-1,1]:
   box(rubber,(i*(1.505+.108*k),y,.373),(.043,.742,.429),cut=.39)
   box(screen,(i*(1.505+.137*k),y,.373),(.024,.654,.331),cut=.46)
  box(carbon,(i*1.611,y+.23,-.285),(.04,.276,.114))
  box(ochre,(i*1.642,y+.23,-.28),(.032,.169,.032))
  # integral two-bar ensign and handle surround
  for u in (-1,1):
   beam(white,(i*1.614,y+.148*u,-.547),(i*1.614,y+.018*u,-.627),.028)
   beam(ochre,(i*1.614,y+.138*u,-.471),(i*1.614,y+.018*u,-.549),.019)
   for a in [-.86,-.101,.051,.649]:
    rod(steel,(i*1.601,y+u*.371,a),(i*1.616,y+u*.371,a),.014,n=8)
  for h in range(4):beam(steel,(1.613*i,y-.361+h*.097,-.939),(1.613*i,y-.31+h*.097,-.869),.028)
  box(steel,(i*1.34,y,-.205),(.056,.378,.048))
  end(.009)
start(top,'06 • reinforced dorsal shield')
hx(shell,[(1.59,1.411,.776,.883),(2.97,1.584,.788,1.146),(5.71,1.587,.788,1.185),(7.48,1.496,.736,1.043),(8.56,1.333,.63,.829)])
for i in [-1,1]:
 beam(panel,(1.378*i,1.665,.787),(1.48*i,7.367,.764),.161,.157)
 beam(ice,(.994*i,1.727,.76),(.994*i,7.287,.76),.018)
 for y in [2.4,3.745,5.09,6.435]:
  box(panel,(1.139*i,y,.984),(.554,1.313,.113),cut=.38)
  for j in range(6):box(carbon,(1.156*i,y+.062*j,.994),(.384,.033,.111))
 # paired intake trunks with louvres
 for y,R,d,m in [(2.326,.325,.219,shell),(2.211,.301,.053,steel),(2.189,.274,.029,carbon)]:
  ring(m,(i*.601,y,1.045),R,R-.039,d)
 rod(void,(i*.601,2.25,1.046),(i*.601,2.3,1.046),.254)
 for h in range(-3,4):
  box(edge,(i*.601,2.212,1.045+h*.057),(.48*sqrt(1-(h*.057/.253)**2),.018,.031))
 rod(panel,(.601*i,2.368,1.045),(.601*i,5.802,1.057),.319,.278,40)
 for y in [2.695,4.32,5.1]:ring(carbon,(i*.601,y,1.048),.323,.29,.06)
 for h in range(8):box(edge,(i*.6,5.898+h*.118,1.214),(.481,.059,.128),turn('X',-.41))
hx(panel,[(1.81,.236,.88,.972),(3.18,.38,1.034,1.409),(5.71,.391,1.011,1.457),(7.39,.293,.86,1.225),(9.24,.15,.58,.794)])
for y in [3.33,3.61,3.89,4.17,4.45,4.73,5.01,5.29]:
 box(carbon,(0,y,1.418+(y-3.33)*.018),(.409,.142,.033),cut=.34)
end(.014)
# Rear bulkhead and bench-end stowage
start(trim,'07 • pressure bulkhead and jump kits')
for i in [-1,1]:
 box(panel,(.675*i,7.262,-.145),(1.306,.079,1.861),cut=.108)
 for h in range(4):
  box(carbon,(.791*i,7.194,-.804+.419*h),(.927,.091,.381),cut=.23)
  box(steel,(.791*i,7.135,-.782+.419*h),(.206,.042,.038))
  box(ochre,(.526*i,7.139,-.803+.419*h),(.074,.021,.062))
 rod(steel,(.191*i,7.169,-.878),(.191*i,7.169,.52),.026)
end(.014)
# Ten sculpted seats. Local -Y faces forward.
def chair(c,label,x,y,theta,cloth):
 R=turn('Z',theta);center=V((x,y,0));start(c,label,center)
 def p(a,b,z):return center+R@V((a,b,z))
 def q(m,a,b,z,w,d,h,angle=0):box(m,p(a,b,z),(w,d,h),R@turn('X',angle),.28)
 def strap(m,a,b,w,h):beam(m,p(*a),p(*b),w,h)
 q(carbon,0,0,-.935,.494,.479,.37)
 q(edge,0,.002,-.765,.612,.621,.096)
 q(cloth,0,-.031,-.683,.523,.506,.115)
 q(carbon,0,.269,-.341,.606,.117,.907,-.12)
 for j in range(4):q(cloth,0,.142+.022*j,-.541+.174*j,.422,.116,.165,-.12)
 q(edge,0,.302,.068,.308,.123,.253)
 q(cloth,0,.235,.077,.39,.162,.212)
 for k in [-1,1]:
  q(panel,k*.267,.2,-.337,.105,.195,.671,-.142)
  q(cloth,k*.263,-.048,-.659,.075,.531,.111)
  q(edge,k*.314,.095,-.519,.073,.125,.375)
  q(rubber,k*.314,-.037,-.398,.072,.396,.062)
  strap(belt,(k*.165,.146,.021),(k*.101,.048,-.491),.062,.022)
  strap(belt,(k*.101,.048,-.491),(k*.24,-.024,-.592),.055,.022)
  q(steel,k*.125,.072,-.31,.076,.027,.046)
  q(belt,k*.125,.057,-.31,.046,.018,.017)
  q(ochre,k*.081,.006,-.507,.047,.027,.062)
 q(belt,0,.032,-.507,.165,.044,.082)
 rod(steel,p(0,.019,-.5),p(0,-.012,-.5),.046)
 end(.014)
for i in [-1,1]:
 for j in range(2):chair(seats,('Pilot' if i<0 else 'Observer') if j==0 else 'Crew '+str(2+(1 if i<0 else 2)),i*.78,1.133*j,0,fabric)
 for j in range(3):chair(troops,'Troop '+str(1+j+(3 if i>0 else 0)),i*1.008,3.46+j*1.095,-i*pi/2,fabric2)
# Front-left only. Instrument faces slope back towards the pilot
A=-.78
start(ctrl,'08 • pilot avionics only',(A,-.825,-.426))
box(carbon,(A,-.986,-.586),(.785,.367,.655),cut=.34)
box(panel,(A,-.961,-.272),(.819,.442,.053),cut=.29)
box(rubber,(A,-.777,-.449),(.726,.104,.327),cut=.17)
for j in range(3):
 x=A+(j-1)*.226
 box(edge,(x,-.716,-.414),(.211,.028,.207))
 box(screen,(x,-.699,-.412),(.194,.013,.181))
 for k in range(6):box(ice,(x-.071+.029*k,-.684,-.494),(.012,.006,.003))
 if j==1:
  ring(ice,(x,-.687,-.404),.061,.058,.005,1,48)
  for k in range(12):
   t=k*pi/6
   box(steel,(x+.071*sin(t),-.687,-.404+.071*cos(t)),(.003,.004,.014),turn('Y',t))
  for i in [-1,1]:beam(warm,(x+.012*i,-.683,-.402),(x+.05*i,-.683,-.393),.004)
  box(ice,(x,-.68,-.404),(.007,.005,.007))
 else:
  for k in range(9):
   w=.046+.03*sin(k*1.31+j)
   box(ice if k!=2 else warm,(x-.078+w/2,-.687,-.346-.014*k),(w,.003,.004))
   box(steel,(x+.057,-.687,-.346-.014*k),(.037,.003,.004))
 for k in range(4):
  rod(edge,(x-.077+k*.05,-.72,-.549),(x-.077+k*.05,-.676,-.549),.016)
  box(warm if k==j else white,(x-.077+k*.05,-.671,-.548),(.003,.005,.014))
# low combing, speed tape and sidelights
box(rubber,(A,-1.017,-.23),(.722,.11,.1),cut=.32)
for k in range(39):box(ice if k%5 else white,(A-.317+k*.01668,-.959,-.206),(.004,.009,.008+(k%5==0)*.019))
box(warm,(A,-.949,-.194),(.008,.009,.02))
end(.003)
for i in [-1,1]:
 x=A+i*.233
 start(ctrl,('Left' if i<0 else 'Right')+' • pilot grip',(x,-.438,-.443))
 rod(steel,(x,-.837,-.619),(x,-.533,-.586),.03)
 rod(edge,(x,-.534,-.586),(x,-.417,-.538),.04)
 a=V((x,-.417,-.538));b=V((x+i*.011,-.48,-.351))
 rod(rubber,a,b,.028,.034)
 for k in range(8):
  rod(carbon,a.lerp(b,k*.102+.035),a.lerp(b,k*.102+.077),.031+.00064*k)
 box(edge,b,(.083,.085,.071),cut=.47)
 rod(ochre,b+V((-.013*i,.039,.004)),b+V((-.013*i,.051,.004)),.014)
 rod(rubber,b+V((.008*i,0,.035)),b+V((.008*i,0,.049)),.019)
 beam(steel,(x,-.493,-.453),(x,-.526,-.387),.016)
 x=A+i*.141
 box(carbon,(x,-.683,-1.085),(.206,.432,.053),cut=.17)
 rod(edge,(x,-.807,-1.077),(x,-.715,-.936),.026)
 box(steel,(x,-.712,-.919),(.164,.059,.245),turn('X',.31),.23)
 for k in range(-3,4):box(rubber,(x,-.682-.009*k,-.915+.028*k),(.154,.019,.012))
 end(.005)

# Four sockets on each flank in two slightly offset tiers. Spin around local longitudinal axis.
for i in [-1,1]:
 name='L' if i<0 else 'R'
 start(arms,name+' • drive saddle')
 profile(panel,0,i*1.529,i*1.72,[(2.792,-.788),(3.27,-1.094),(5.726,-1.02),(6.23,-.661),(6.232,.286),(5.78,.81),(3.411,.873),(2.791,.574)])
 profile(carbon,0,i*1.699,i*1.761,[(2.94,-.679),(3.311,-.998),(5.699,-.912),(6.094,-.593),(6.103,.29),(5.724,.724),(3.523,.739),(2.948,.461)])
 for k in range(8):
  y=4.141+k*.098;beam(steel,(i*1.785,y,-.601),(i*1.785,y+.144,.407),.037,.072)
 for h in [-.91,.799]:beam(steel,(i*1.712,3.444,h),(i*1.712,5.68,h),.027)
 end(.012)
 for row in [0,1]:
  for j in range(2):
   y=3.447+j*1.816+.304*row-.153*j*row;z=-.556+row*.988
   hub=(i*2.039,y,z);label=name+' • '+['Lower','Upper'][row]+' '+['fore','aft'][j]
   start(arms,label+' • bearing',hub)
   for a,d,R,m in [(1.676,.16,.375,shell),(1.817,.113,.288,rubber),(1.925,.057,.244,steel),(1.976,.04,.232,ochre),(2.009,.072,.195,edge)]:
    rod(m,(i*a,y,z),(i*(a+d),y,z),R,R*.978,32)
   for k in range(10):
    t=k*tau/10;rod(steel,(i*1.823,y+.326*cos(t),z+.326*sin(t)),(i*1.856,y+.326*cos(t),z+.326*sin(t)),.019,n=8)
   rod(carbon,(i*2.04,y-.237,z),(i*2.04,y+.237,z),.151)
   end(.006)
   h=D.objects.new('NJ joint '+label,None);wings.objects.link(h);h.parent=pilot;h.location=local(hub);h.empty_display_size=.086
   h.driver_add('rotation_euler',2).driver.expression=f'{i}*({.119 if row else -.04}+0.355*sin((frame-1)*pi/5+{j*1.32+row*.21}))'
   start(wings,label+' • foil',hub,h)
   # the two tiers never cross, upper tier has more dihedral
   L=7.22-(1-row)*.565-j*.277
   def section(u,v,dz=0):
    w=.339+.628*sin(u*pi*.94)**.69
    return (i*(2.039+L*u), y+(.534+1.087*j-1.16*row)*u+.82*u*u+v*w,z+.147*sin(u*pi)+dz)
   def blade(m,u,v,lo=-.5,hi=.5):
    rings=[]
    for t in (u,v):
     a=.082*(1-.79*t)
     rings.append([section(t,k,h*a) for k,h in [(lo,0),(lo+.033,.61),((hi+lo)*.5,1),(hi,.08),(hi,-.18),((hi+lo)*.5,-.44),(lo,-.26)]])
    loft(m,rings)
   stations=[0,.088,.13,.21,.34,.48,.62,.74,.8,.83,.87,.89,.923,.931,.99,1]
   for k,(u,v) in enumerate(zip(stations,stations[1:])):
    blade([edge,shell,carbon,panel,panel,panel,panel,panel,jade,shell,carbon,carbon,white,carbon,edge][k],u,v)
    beam(steel,section(u,-.49,.011),section(v,-.49,.011),.031)
    beam(edge,section(u,.482,.003),section(v,.482,.003),.021)
    if 2<k<8:
     for t in [u,(u+v)/2]:
      beam(carbon,section(t,-.43,.045*(1-t*.8)),section(t+.037,.415,.018*(1-t*.8)),.019)
   rod(carbon,hub,section(.175,0),.127,.046)
   end(.003)
# Tail boom • flared leading shoulders, two fin roots and a large annular tail drive
start(tail,'09 • tapered tail boom')
hx(shell,[(7.311,1.468,-1.253,1.014),(7.801,1.374,-1.19,.983),(8.977,.871,-.711,.772),(10.53,.474,-.163,.634),(12.44,.38,.028,.597),(13.17,.51,-.067,.654)])
hx(panel,[(7.327,1.308,-1.316,-1.065),(8.042,1.159,-1.161,-.74),(9.441,.62,-.62,-.264),(10.77,.382,-.218,.144),(12.78,.296,-.038,.25)])
for i in [-1,1]:
 for p,q in [((1.47,7.339,-.06),(1.38,7.801,-.064)),((1.38,7.801,-.064),(.865,8.977,.119)),((.865,8.977,.119),(.47,10.531,.251)),((.47,10.531,.251),(.38,12.49,.298))]:
  a,b,c=p;d,e,f=q
  rod(jade,(i*a,b,c),(i*d,e,f),.091,.073)
 for j in range(8):
  y=8.051+j*.108;x=1.261-.046*j
  beam(carbon,(i*x,y,-.095),(i*(x-.191),y+.308,.46),.061,.089)
 rod(edge,(i*.337,11.382,.291),(i*.996,13.674,.272),.138,.191)
 rod(steel,(i*.353,11.658,.319),(i*1.003,13.674,.34),.059)
end(.011)
T=(0,14.044,.378)
start(tail,'10 • vector drive shroud',T)
for t,d,R,ap,m in [(13.322,.249,.986,.801,edge),(13.5,.672,1.037,.812,shell),(14.011,.339,1.062,.817,carbon),(14.31,.114,1.05,.827,steel),(14.405,.11,1.012,.819,jade),(14.524,.209,.992,.829,panel),(14.655,.054,.966,.817,steel),(14.62,.054,.824,.791,ice)]:
 ring(m,(0,t,.378),R,ap,d,1,64)
for j in range(20):
 a=j*tau/20
 box(edge,(1.047*sin(a),13.867,.378+1.047*cos(a)),(.085,.388,.074),turn('Y',a))
for i in [-1,1]:
 # swept stabilizer blades
 loft(shell,[[(i*x,y,z+d) for y,d in [(f,0),(f+.19,.099),(e,.015),(e,-.031),(f+.22,-.063)]] for x,f,e,z in [(.936,13.12,14.49,.29),(1.441,13.153,14.45,.397),(3.022,14.295,14.899,.778),(3.248,14.621,14.865,.808)]])
 rod(edge,(i*1.445,13.215,.438),(i*3.091,14.361,.807),.061,.025)
 rod(ice if i>0 else warm,(i*3.192,14.598,.823),(i*3.192,14.834,.823),.024)
 loft(panel,[[(i*(x+d),y,z) for d,y in [(0,f),(.086,f+.175),(.024,e),(-.024,e),(-.062,f+.175)]] for x,f,e,z in [(.836,12.884,14.082,.396),(1.147,13.541,14.389,1.183),(1.544,14.487,14.911,2.129)]])
 rod(steel,(i*.868,12.992,.469),(i*1.523,14.492,2.084),.044,.015)
# trailing shroud index studs
for k in range(36):
 a=k*tau/36
 rod(edge,(.926*cos(a),14.664,.378+.926*sin(a)),(.926*cos(a),14.696,.378+.926*sin(a)),.018,n=8)
end(.009)
start(tail,'11 • ducted fan',T)
for k in range(14):
 def tip(a,r,y):return (r*cos(a),y,.378+r*sin(a))
 a=k*tau/14
 loft(edge if k%2 else steel,[[tip(a+t+d,r,y+q) for t,q in [(-w,-.07),(-w+.09,-.01),(w,.053),(w,.024),(-w,-.101)]] for r,d,y,w in [(.21,0,14.229,.285),(.498,.19,14.23,.224),(.784,.489,14.265,.19)]])
rod(edge,(0,13.09,.378),(0,14.469,.378),.356,.274,40)
rod(steel,(0,14.47,.378),(0,14.703,.378),.267,.171,40)
rod(carbon,(0,14.703,.378),(0,14.82,.378),.172,.083,40)
ring(ochre,(0,14.556,.378),.245,.217,.042)
rotor=end(.004)
rotor.driver_add('rotation_euler',2).driver.expression='(frame-1)*.173'
# Permanent low-level interior lighting, hidden sources in roof rails
for y in [2.3,4.5,6.6]:
 d=D.lights.new('Cabin wash','AREA');d.color=(.66,.85,1);d.energy=3.6;d.shape='RECTANGLE';d.size=1.7/U;d.size_y=.137/U
 o=D.objects.new('NJ • louvre wash',d);top.objects.link(o);o.parent=pilot;o.location=local((0,y,.70));o.rotation_euler.x=-pi/2
s.frame_set(4250)
root['Cabin']='Pilot left • 4 flight seats + 6 aft side-facing seats. Boarding hatches 281.'
note=D.texts['START HERE.txt'];note.from_string('NIGHTJAR • pilot prototype, 270–281. Previous 260 Swift hidden. Switch back by reopening 1.5.1. Hide 272, 273, 277, 278 for plan. Hatches closed; landing gear stowed. Flight unchanged.\n'+note.as_string())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
