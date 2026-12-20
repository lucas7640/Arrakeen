import bpy, bmesh, math
from mathutils import Vector,Matrix
from math import sin,cos,pi,tau
from pathlib import Path
D=bpy.data;s=bpy.context.scene;out=Path(__file__).parent
assert Path(D.filepath).name=='Dunes.blend' and len(s.objects)==14
def group(name,parent):
 c=D.collections.new(name);parent.children.link(c);return c
fleet=group('Flight | Kestrel',s.collection)
hero=group('01 | Hero rig',fleet)
ext=group('02 | Hero exterior',fleet)
cab=group('03 | Cockpit and canopy',fleet)
wing=group('04 | Wing hinges',ext)
escort=group('05 | Optional left formation',fleet)
def empty(name,col,parent=None,p=(0,0,0)):
 o=D.objects.new(name,None);col.objects.link(o);o.parent=parent;o.location=p;o.empty_display_size=.085
 return o
rig=empty('Kestrel | Camera follower',hero)
con=rig.constraints.new('COPY_TRANSFORMS');con.target=s.camera
def mat(name,c,metal=.3,rough=.39,emit=0):
 m=D.materials.new('Kestrel | '+name);m.diffuse_color=(*c,1);m.use_nodes=True
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
ivory=mat('Limestone enamel',(.68,.51,.32))
dark=mat('Graphite',(.037,.046,.05),.56)
bronze=mat('Brushed brass',(.52,.25,.065),.73)
red=mat('Ochre ID',(.54,.105,.029))
blade=mat('Titanium',(.18,.23,.24),.66)
pad=mat('Leather',(.115,.048,.022),0,.73)
cyan=mat('Instruments',(.12,.8,.89),0,.45,2)
amber=mat('Signal',(1,.33,.045),0,.4,2)
glass=mat('Clear panels',(.15,.27,.32))
nt=glass.node_tree
tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.96,.985,1,1)
mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.026
nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
glass.surface_render_method='BLENDED'
def mesh(name,col,v,f,material,parent=rig,bev=0):
 m=D.meshes.new(name);m.from_pydata(v,[],f);m.update()
 assert not m.validate(),name
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 m.materials.append(material)
 o=D.objects.new(name,m);col.objects.link(o);o.parent=parent
 if material==glass:o.display_type='WIRE'
 if bev:
  b=o.modifiers.new('Rounded edges','BEVEL');b.width=bev;b.segments=2
 return o
def loft(name,col,rings,material,parent=rig,bev=.006):
 n=len(rings[0]);v=sum(rings,[]);f=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
 for j in range(0,len(v)-n,n):
  for i in range(n):
   k=(i+1)%n;f.append((j+i,j+k,j+k+n,j+i+n))
 return mesh(name,col,v,f,material,parent,bev)
def box(name,col,p,size,material,parent=rig,b=.004):
 x,y,z=p;a,h,d=[q*.5 for q in size]
 return loft(name,col,[[(x+i*a,y+j*h,z+k*d) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (-1,1)],material,parent,b)
def rod(name,col,a,b,r,material,parent=rig,n=8):
 A=Vector(a);B=Vector(b);q=(B-A).to_track_quat('Z','Y')
 return loft(name,col,[[tuple(p+q@Vector((r*cos(t*tau/n),r*sin(t*tau/n),0))) for t in range(n)] for p in [A,B]],material,parent,0)
def hull(name,spec,ma):
 return loft(name,ext,[[(w*i,y+j*h,z) for i,j in [(-.69,-1),(.69,-1),(1,-.32),(.91,.62),(.61,1),(-.61,1),(-.91,.62),(-1,-.32)]] for z,w,y,h in spec],ma,bev=.018)
hull('Keel | pressure body',[(-1.52,.105,-.35,.035),(-1.23,.39,-.34,.125),(-.58,.58,-.475,.13),(.22,.57,-.443,.158),(.63,.48,-.18,.41),(1.28,.38,-.13,.34),(1.92,.18,-.1,.16),(2.96,.08,-.04,.085)],ivory)
hull('Spine | turbine housing',[(.26,.38,.035,.23),(.58,.51,.045,.31),(1.16,.43,.028,.295),(1.68,.2,-.015,.18)],dark)
hull('Spine | dorsal armor',[(.29,.2,.267,.04),(.62,.39,.31,.09),(1.18,.32,.302,.067),(1.62,.12,.15,.05)],ivory)
# Cockpit glazing rails, ordered nose to rear bulkhead
stations=[(-1.24,.36,-.222,-.177),(-.86,.41,-.19,.225),(-.34,.515,-.185,.328),(.26,.49,-.16,.309)]
def rail(a,i,top):
 z,w,lo,hi=stations[i];return (a*w*(.82 if top else 1),hi if top else lo,z)
for a in [-1,1]:
 for j in range(3):
  for top in (0,1):rod('Canopy | longeron',cab,rail(a,j,top),rail(a,j+1,top),.019,dark)
  mesh('Glazing | side',cab,[rail(a,j,0),rail(a,j,1),rail(a,j+1,1),rail(a,j+1,0)],[(0,1,2),(0,2,3)],glass)
 for j in [1,3]:rod('Canopy | pillar',cab,rail(a,j,0),rail(a,j,1),.023,dark)
 rod('Canopy | brow brace',cab,(a*.295,-.185,-1.24),(a*.32,.225,-.86),.015,bronze)
 loft('Cheek armor',ext,[[(a*w,lo,z),(a*(w+.018),lo-.083,z),(a*(w*.75),-.41 if j else -.34,z),(a*(w*.63),-.35 if j else -.32,z),(a*(w-.04),lo,z)] for j,(z,w,lo,hi) in enumerate(stations)],ivory)
 box('Sill',cab,(a*.46,-.235,-.335),(.11,.145,1.21),dark)
 box('Side controls',cab,(a*.327,-.186,-.375),(.147,.073,.64),blade)
 for j in range(6):box('Toggle',cab,(a*.32,-.143,-.58+.049*j),(.057,.018,.025),bronze if j%3 else red)
 rod('Throttle',cab,(a*.28,-.2,-.36),(a*.255,-.075,-.33),.022,dark)
 box('Handgrip',cab,(a*.255,-.073,-.33),(.065,.047,.096),pad,b=.014)
for j in range(3):
 mesh('Glazing | overhead' if j else 'Glazing | windscreen',cab,[rail(-1,j,1),rail(1,j,1),rail(1,j+1,1),rail(-1,j+1,1)],[(0,1,2,3)],glass)
for j in [0,1,3]:rod('Canopy | hoop',cab,rail(-1,j,1),rail(1,j,1),.019,dark)
box('Cabin floor',cab,(0,-.323,-.24),(.76,.045,1.08),dark)
box('Seat back',cab,(0,-.105,.182),(.39,.55,.106),pad,b=.035)
box('Seat base',cab,(0,-.283,-.025),(.4,.084,.39),pad,b=.025)
box('Head rest',cab,(0,.11,.136),(.24,.17,.087),dark,b=.024)
box('Dash | binnacle',cab,(0,-.202,-.88),(.75,.182,.168),dark,b=.025)
for a in [-1,0,1]:
 x=a*.175
 box('MFD | bezel',cab,(x,-.155,-.786),(.174,.096,.032),bronze,b=.009)
 box('MFD | glass',cab,(x,-.155,-.766),(.162,.085,.015),dark)
 for j in range(15):
  box('Scale',cab,(x+(j-7)*.009,-.12,-.757),(.002,.009 if j%3==1 else .004,.002),amber if j==7 else cyan,b=0)
 for j in range(5):
  length=.023+.036*(.5+.5*sin(j*4+a))
  box('Telemetry',cab,(x-.066+length/2,-.132-j*.009,-.757),(length,.002,.002),cyan if j!=2 else amber,b=0)
for a in (-1,1):
 side='Port' if a<0 else 'Starboard'
 rod(side+' | drive',ext,(a*.43,.044,.36),(a*.39,.044,1.47),.168,blade,n=12)
 for j in range(6):rod('Cooling collar',ext,(a*.39,.045,1.2+j*.045),(a*.39,.045,1.22+j*.045),.177,bronze if j==1 else dark,n=12)
 rod('Intake',ext,(a*.43,.044,.323),(a*.43,.044,.37),.137,dark,n=12)
 rod('Exhaust',ext,(a*.39,.044,1.47),(a*.39,.044,1.49),.133,dark,n=12)
 rod('Running light',ext,(a*.415,.043,1.491),(a*.415,.043,1.499),.045,amber)
 for j in range(3):
  p=(a*.492,.168,.43+j*.36)
  pivot=empty(side+f' | Hinge {j+1}',wing,rig,p)
  pivot.rotation_euler.z=a*[.21,.035,-.14][j]
  pivot['Control']='Local Z for flap, local X for pitch'
  rod('Actuator',wing,(-.115,0,0),(.115,0,0),.098,bronze,pivot)
  length=[2.38,2.21,1.93][j];sweep=[-.09,.22,.74][j]
  def section(t):
   x=a*t*length;z=sweep*t+.15*t*t;w=.14*(1-.52*t)
   if t==1:w=.012
   return [(x,0,z-w),(x,.031*(1-.7*t),z-w*.36),(x,0,z+w),(x,-.02*(1-.7*t),z-w*.32)]
  foil=loft('Airfoil',wing,[section(t) for t in [0,.15,.55,.81,.86,.93,1]],blade,pivot,.002)
  foil.data.materials.append(red);foil.data.materials.append(ivory)
  for face in foil.data.polygons:
   t=abs(face.center.x)/length
   face.material_index=1 if .81<t<.86 else 2 if t>.86 else 0
  for t,u in [(0,.55),(.55,.93)]:rod('Leading spar',wing,section(t)[0],section(u)[0],.014,bronze,pivot)
 for j in [0,1]:
  dx,dy=[(.85,.18),(.34,.71)][j]
  loft('Tail | stabilizer',ext,[[(a*(.04+t*dx),-.04+t*dy+h,2.51+.48*t+d*(1-.73*t)) for h,d in [(0,-.35),(.036,0),(0,.42),(-.036,0)]] for t in (0,.8,1)],ivory if j==0 else red)
 rod('Landing runner',ext,(a*.34,-.61,-.8),(a*.34,-.61,.91),.038,dark)
 for z in [-.51,.68]:rod('Landing strut',ext,(a*.34,-.61,z),(a*.26,-.31,z+.09),.037,blade)
# Linked data, independent pose controls. Side aircraft have simplified instrument detail.
for label,pos,roll in [('L1',(-7.2,-.23,-2.65),-.11),('L2',(-10.8,1.46,-8.65),.13)]:
 g=group(label+' | Wingmate',escort);r=empty(label+' | Formation',g,rig,pos);r.rotation_euler.z=roll
 mapping={rig:r}
 for o in list(ext.all_objects)+list(cab.objects):
  if o.name.startswith(('Scale','Telemetry','Toggle')):continue
  cp=o.copy();cp.name=label+' | '+o.name;g.objects.link(cp);mapping[o]=cp
 for src,cp in mapping.items():
  if src!=rig:cp.parent=mapping[src.parent]
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Flight.blend'),copy=True,relative_remap=False)
