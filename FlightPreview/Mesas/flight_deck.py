from pathlib import Path
import bpy,bmesh
from mathutils import Vector as V,Matrix
from math import *
D=bpy.data;s=bpy.context.scene;U=s.unit_settings.scale_length
if not bpy.app.background: raise RuntimeError('Run in background mode on a disposable copy')
dest=Path(__file__).parent/'Arrakis_1_6_5_Flight_Deck.blend'
assert not dest.exists() and Path(D.filepath).name=='Arrakis_1_6_4_Spearpoint_Twin_Fins.blend'
pilot=D.objects['Kestrel | Camera follower']
root=D.collections['270 | NIGHTJAR   •   04 + 06']
c=D.collections.new('285 | Pilot  •  Flight deck');root.children.link(c)
shell,carbon,edge,steel,panel,jade=[D.materials['NJ • '+a] for a in ['Storm grey','Graphite','Smoked nickel','Brushed titanium','Ceramic armour','Deep Atreides']]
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

rubber,void,ochre,screen,jacket=[D.materials['NJ • '+a] for a in ['Boot','Recess','Ochre oxide','Black glass','Stencils']]
iv=paint('Pearl lume',(.72,.91,.85),.06,.44,1.28)
cyan=paint('Jade lume',(.078,.8,.596),.12,.35,1.7)
gold=paint('Honey lume',(1,.394,.057),.16,.4,1.95)
red=paint('Caution',(.94,.058,.01),.15,.38,.74)
dim=paint('Laser markings',(.41,.55,.53),.28,.47,.62)
sky=paint('Petrol sky',(.012,.198,.39),.02,.35,.96)
sand=paint('Umber terrain',(.285,.088,.019),.02,.35,.81)
sea=paint('Glass phosphor',(.006,.042,.049),.1,.34,.67)
grid=paint('Graticule',(.014,.115,.123),.1,.44,.66)
relief=paint('Atlas lines',(.049,.387,.287),.13,.4,1.08)
cont=paint('Atlas shadow',(.017,.173,.134),.06,.42,.79)
dial=paint('Instrument enamel',(.009,.016,.022),.13,.42,.46)
gun=paint('Oxidized aluminium',(.059,.079,.098),.46,.5,.081,True)
old=D.objects['NJ | 08 • pilot avionics only']
old.hide_render=True;old.hide_set(True)
# Keep the C glass and the strut centerlines. Retain the old mesh for rollback.
frame=D.objects['NJ | Structure C']
source=frame.data;source.use_fake_user=True
frame.data=source.copy();frame.data.name='C • narrow sight bars'
v=frame.data.vertices
assert len(v)==240 and not frame.hide_render
for k in range(0,len(v),8):
 a,b=[sum([v[i].co for i in range(j,j+4)],V())/4 for j in (k,k+4)]
 width=(v[k].co-v[k+1].co).length*U
 # Beams start and end with identical 4-point rings.
 assert .04<width<.145
 ratio=.64 if width<.1 else .9
 if abs(a.y*U+.528)<.002 and abs(b.y*U+.528)<.002:ratio=1.0
 for j,p in ((k,a),(k+4,b)):
  for i in range(j,j+4):v[i].co=p+(v[i].co-p)*ratio
frame.modifiers['Edge roll'].width=.0045/U
frame.data.update()
A=-.78
# Stand for the central binnacle, clear of the two original toe pedals.
start(c,'Instrument pedestal and grip mounts',(A,-1.1,-.68))
box(carbon,(A,-1.292,-.764),(.494,.260,.711),cut=.28)
box(panel,(A,-1.19,-1.095),(.563,.403,.048),cut=.33)
box(rubber,(A,-1.139,-.765),(.376,.058,.462),cut=.2)
for i in [-1,1]:
 x=A+i*.233
 box(gun,(x,-1.102,-.657),(.074,.248,.264),cut=.36)
 rod(edge,(x,-1.127,-.619),(x,-.868,-.619),.059,.054,24)
 rod(rubber,(x,-.909,-.619),(x,-.816,-.619),.055,.048,24)
 for j in range(4):rod(carbon,(x,-.901+.021*j,-.619),(x,-.891+.021*j,-.619),.057-.0017*j)
 beam(edge,(x,-1.176,-.685),(A+i*.332,-1.241,-.358),.054)
for i in range(7):box(edge,(A,-1.106,-.704-.029*i),(.28,.012,.012))
end(.005)
# Meter space on the inclined panel. X right, y relief toward pilot, z up.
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
def disk(m,x,z,r,y0,y1,n=48):
 rod(m,(x,y0,z),(x,y1,z),r,n=n)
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
def tag(body,x,z,y,h,m=dim):
 font=D.curves.new(body,'FONT');font.body=body;font.align_x='CENTER';font.align_y='CENTER';font.size=h/U;font.space_character=1.12;font.resolution_u=5
 o=D.objects.new('Engraving • '+body,font);c.objects.link(o);o.parent=pilot;mount(o,x,y,z);font.materials.append(m)
def bolt(x,z,y,r=.0036):
 disk(steel,x,z,r,y-.001,y+.002,12)
 disk(void,x,z,r*.54,y+.002,y+.0037,6)
def click(x,z,y,r=.015):
 disk(edge,x,z,r*1.16,y,y+.009)
 disk(rubber,x,z,r,y+.008,y+.031,28)
 for i in range(16):
  t=tau*i/16;disk(carbon,x+r*.97*cos(t),z+r*.97*sin(t),r*.075,y+.011,y+.028,6)
 disk(gun,x,z,r*.83,y+.03,y+.033,24)
 flat(iv,x,z+r*.52,.0023,r*.705,y+.0348)
# Swept shoulder with a fine metal lip and a return under the sun hood.
top=[(-.407,-.018),(-.399,.018),(-.378,.047),(-.354,.058),(-.253,.074),(-.118,.084),(-.044,.089),(0,.09)]
top=top+[(-x,z) for x,z in reversed(top[:-1])]
shape=top+[(.401,-.117),(.354,-.166),(.219,-.175),(.189,-.219),(-.189,-.219),(-.219,-.175),(-.354,-.166),(-.401,-.117)]
start(c,'Contoured glare shield')
loft(carbon,[[(x*k,y,(z+.055)*k-.055) for x,z in shape] for k,y in [(.91,-.213),(1,-.075),(1,-.009)]])
profile(edge,1,-.01,-.006,shape)
profile(gun,1,-.006,0,[(x*.986,z*.969-.002) for x,z in shape])
finish(.0035)
start(c,'Brow • trim and seals')
for mat,y1,y2,h,k in [(rubber,-.136,.049,.014,0),(edge,.048,.052,.004,.003),(carbon,.051,.064,.009,.001)]:
 loft(mat,[[(x,y,z+k+e) for y,e in [(y1,-.005),(y2,-.005),(y2,h),(y1,h)]] for x,z in top])
finish(.002)
# Physical instruments. Dial printing sits behind the moving hands.
start(c,'Machined instrument cases')
for x,z,r in ((0,0,.074),(-.152,-.005,.063),(.328,-.014,.056)):
 if x:
  disk(rubber,x,z,r+.002,-.003,.009,64)
  disk(dial,x,z,r-.004,.008,.011,64)
 else:
  ring(rubber,(x,.007,z),r+.002,r-.020,.009,1,88)
 ring(edge,(x,.013,z),r,r-.008,.009,1,80)
 ring(steel,(x,.018,z),r-.002,r-.0035,.0023,1,80)
 ring(carbon,(x,.017,z),r-.005,r-(.019 if not x else .011),.01,1,80)
 for t in [45,135,225,315]:
  bolt(x+(r-.006)*sin(radians(t)),z+(r-.006)*cos(radians(t)),.021,.0024)
finish(.00062)
start(c,'Airspeed and altimeter • dial faces')
def ticks(x,z,r,n,major,span,offset,y):
 for i in range(n+1):
  t=radians(offset+span*i/n);k=i%major==0
  line(iv if k else dim,[(x+q*sin(t),z+q*cos(t)) for q in (r-(.006 if k else .0029),r)],y,.00185 if k else .00094)
for x,z,r,n,title in ((-.152,-.005,.050,8,'KM / H'),(.328,-.014,.043,10,'M  ×  100')):
 span,offset=(268,-134) if x<0 else (360,0)
 ticks(x,z,r,n*5,5,span,offset,.013)
 for i in range(n+int(x<0)):
  t=radians(offset+span*i/n)
  tag(str(i*100 if x<0 else i),x+(r-.013)*sin(t),z+(r-.013)*cos(t),.014,.0107,iv)
 tag(title,x,z-.021,.014,.0088,dim)
 tag('SPEED' if x<0 else 'ALT',x,z+(-.032 if x<0 else .016),.014,.009,cyan)
 band(cyan,x,z,r-.002,r,.0147,-105 if x<0 else 36,42 if x<0 else 121)
 band(red,x,z,r-.002,r,.0147,93 if x<0 else -39,134 if x<0 else -1)
 disk(edge,x,z,.007,.016,.024,24)
 disk(steel,x,z,.004,.024,.026)
 disk(rubber,x,z,.002,.026,.028,10)
finish()
def hand(name,x,z,r):
 start(c,name,(x,.019,z))
 profile(iv,1,.017,.019,[(x-.0027,z-.010),(x-.0014,z+r-.005),(x,z+r),(x+.0014,z+r-.005),(x+.0027,z-.010)])
 flat(gold,x,z-.010,.005,.006,.021)
 return finish()
speed=hand('Indicated speed',-.152,-.005,.046)
alt=hand('Height above datum',.328,-.014,.039)
start(c,'Moving horizon • bank and climb')
for sign,m in [(1,sky),(-1,sand)]:
 quad(m,[(.066*cos(pi*i/60),.003,sign*.066*sin(pi*i/60)) for i in range(61)])
flat(iv,0,0,.128,.0015,.005)
for i in [-1,1]:
 for j in range(1,6):
  w=.012 if j%2 else .028
  flat(iv,0,.009*i*j,w,.00125,.005)
  if j%2==0:
   for k in [-1,1]:flat(iv,k*w/2,.009*i*j-.0015*i,.0012,.003,.005)
horizon=finish()
start(c,'Fixed horizon index')
for i in (-1,1):
 line(void,[(.052*i,0),(.025*i,0),(.025*i,-.008)],.022,.007)
 line(gold,[(.052*i,0),(.025*i,0),(.025*i,-.008)],.024,.0035)
line(gold,[(-.012,-.005),(0,.001),(.012,-.005)],.025,.0025)
ticks(0,0,.063,12,3,120,-60,.024)
quad(gold,[(-.004,.025,.054),(.004,.025,.054),(0,.025,.047)])
band(dim,0,0,.057,.058,.024,151,209)
disk(iv,0,-.057,.0027,.0248,.0265,16)
finish()
# Twin drives, clear readouts in independent instrument wells.
start(c,'Port and starboard power')
for j,x in enumerate([-.346,-.265]):
 z=-.013
 plate(rubber,x,z,.077,.111,-.002,.008,.013)
 plate(edge,x,z,.073,.107,.007,.011,.012)
 plate(dial,x,z,.069,.103,.011,.014,.011)
 band(grid,x,z+.004,.023,.029,.016,-130,130)
 band(cyan,x,z+.004,.024,.028,.018,-130,71-5*j)
 band(red,x,z+.004,.024,.028,.018,103,130,8)
 ticks(x,z+.004,.031,20,5,260,-130,.020)
 tag(['L','R'][j]+'   N1',x,z+.041,.017,.0088,dim)
 tag(['81','79'][j],x,z+.004,.019,.023,iv)
 for a in [-1,1]:bolt(x+a*.026,z-.042,.014,.0022)
 flat(relief,x,z-.032,.033,.002,.017)
 tag('SYNC',x,z-.042,.018,.009,cyan)
finish(.0007)
# Navigation plate, inset screen and switch rails.
mx=.171;mz=-.003
start(c,'Nav • gasket and bezel')
for w,h,a,b,mat in [(.182,.146,0,.008,rubber),(.176,.140,.007,.014,edge),(.172,.137,.013,.017,carbon),(.153,.126,.016,.019,screen),(.146,.12,.018,.021,sea)]:
 plate(mat,mx,mz,w,h,a,b,.009)
for i in [-1,1]:
 for j in range(5):
  plate(gun,mx+i*.082,mz-.042+j*.021,.006,.013,.016,.021,.001)
  flat(dim,mx+i*.082,mz-.042+j*.021,.0033,.0011,.022)
finish(.00057)
start(c,'Nav • south gate approach chart')
def path(m,p,d,w):
 line(m,[(mx+x*.001,mz+z*.001) for x,z in p],d,.001*w)
for i in range(-3,4):path(grid,[(18*i,-53),(18*i,53)],.0221,.6)
for i in range(-2,3):path(grid,[(-69,i*18),(69,i*18)],.0221,.6)
for side in [-1,1]:
 for j in range(10):
  ps=[]
  for v in range(-52,47,2):
   x=35+4.3*j+8*sin(v*.09+side*.7)+6*sin(v*.052+j*.22)+3*sin(v*.24+side)+1.8*cos(v*.46+j*.34)
   if x>69:
    if len(ps)>1:path(relief if j%3==0 else cont,ps,.0231,.92)
    ps=[]
   else:ps.append((side*x,v))
  if len(ps)>1:path(relief if j%3==0 else cont,ps,.0231,.92)
for r in (.024,.047):band(relief,mx,mz-.003,r,r+.00076,.0242,0,360,72)
for j in [-1,1]:
 path(dim,[(j*6,9),(j*32,9),(j*43,15)],.025,.9)
 path(dim,[(j*6,13),(j*30,13),(j*43,19)],.025,.8)
 for a in [10,16,22,28]:flat(dim,mx+j*a*.001,mz+.012,.001,.007,.025)
path(gold,[(-19,-54),(-19,-41),(0,-17),(0,11),(16,31),(16,40)],.026,1.9)
for x,z in [(-19,-41),(0,11),(16,31)]:
 path(gold,[(x-4,z),(x,z+4),(x+4,z),(x,z-4),(x-4,z)],.027,1.5)
 disk(void,mx+x*.001,mz+z*.001,.0027,.027,.028)
quad(iv,[(mx+.001*x,.029,mz+.001*z) for x,z in [(-7,-25),(0,-8),(7,-25),(0,-21)]])
flat(dial,mx,mz+.051,.128,.014,.026)
tag('NAV   /   SOUTH GATE',mx-.011,mz+.051,.028,.0103,cyan)
tag('N',mx+.058,mz+.051,.028,.01,iv)
flat(dial,mx+.024,mz+.01,.030,.012,.027)
tag('S - 01',mx+.024,mz+.01,.029,.010,iv)
finish()
# Mechanical switchgear, knurled knobs, stamped plates.
start(c,'Switch rail and radio')
for x,w in [(-.29,.194),(-.105,.154),(.088,.212),(.29,.17)]:
 plate(carbon,x,-.119,w,.078,.0,.007,.012)
 plate(gun,x,-.119,w-.006,.073,.007,.009,.011)
 for i in [-1,1]:
  for j in [-1,1]:bolt(x+i*(w/2-.01),-.119+.024*j,.009,.0026)
for i,word in enumerate(['BUS','FUEL','PUMP','VENT','LAMP']):
 x=-.36+.035*i
 tag(word,x,-.095,.011,.0076,iv)
 disk(void,x,-.128,.0105,.009,.013)
 disk(steel,x,-.128,.008,.013,.016,6)
 disk(rubber,x,-.128,.006,.016,.021,12)
 st=(x,.018,-.128);b=(x,.045,-.116-(i in [2,4])*.025)
 rod(steel,st,b,.0028,.004,12)
 rod(ochre if i==1 else carbon,b,(x,.051,b[2]),.005)
for x in [-.3425,-.2725,-.2025]:
 rod(edge,(x,.006,-.148),(x,.04,-.148),.0028)
 rod(edge,(x,.006,-.103),(x,.04,-.103),.0028)
 rod(steel,(x,.04,-.148),(x,.04,-.103),.0028)
click(-.14,-.127,.009,.020)
click(-.07,-.127,.009,.020)
tag('TRIM',-.14,-.094,.011,.009,dim)
tag('MODE',-.07,-.094,.011,.009,dim)
plate(rubber,.07,-.113,.137,.041,.009,.015,.004)
plate(screen,.07,-.113,.131,.037,.015,.017,.003)
tag('COM  1',.027,-.113,.019,.011,dim)
tag('121.850',.09,-.113,.019,.021,gold)
click(.164,-.119,.009,.017)
for i,t in enumerate(['AUX','VHF','NAV','SQ']):
 x=.019+.033*i
 plate(carbon,x,-.144,.029,.015,.009,.016,.002)
 tag(t,x,-.144,.018,.008,cyan if i==1 else dim)
for i in [-1,1]:
 x=.29+.034*i
 plate(rubber,x,-.126,.051,.046,.01,.016,.006)
 plate(ochre if i>0 else jade,x,-.126,.038,.037,.015,.033,.005)
 for j in range(-1,2):flat(carbon,x,-.126+.007*j,.03,.002,.035)
 tag('ARM' if i>0 else 'GEAR',x,-.094,.012,.01,iv)
plate(rubber,0,-.191,.353,.037,.001,.006,.009)
tag('ARRAKEEN    /    SPEARPOINT     •     C 01',0,-.191,.008,.012,dim)
for i in [-1,1]:
 bolt(i*.162,-.191,.006)
 for j in range(3):flat(ochre,i*(.127+j*.008),-.191,.004,.016,.008)
for x,z in [(-.394,-.014),(-.219,.041),(-.085,.056),(-.082,-.061),(.079,.063),(.079,-.068),(.272,.046),(.39,-.011)]:bolt(x,z,.001)
finish(.00072)
# Local fill from the shading lip.
data=D.lights.new('Binnacle bounce','AREA');data.shape='RECTANGLE';data.size=.57/U;data.size_y=.082/U
data.energy=.7;data.color=(.69,.845,1);data.specular_factor=.55
fill=D.objects.new('NJ | Cockpit instrument wash',data);c.objects.link(fill);fill.parent=pilot
fill.location=local((A,-.77,.033));fill.rotation_euler=(origin-fill.location).to_track_quat('-Z','Y').to_euler()
footlight=data.copy();footlight.name='Footwell bounce';footlight.energy=.34;footlight.size=.4/U;footlight.size_y=.12/U
fo=D.objects.new('NJ | Wash • footwell',footlight);c.objects.link(fo);fo.parent=pilot
fo.location=local((A,-.87,-.392));fo.rotation_euler=(local((A,-.54,-.79))-fo.location).to_track_quat('-Z','Y').to_euler()
# Bake only instrument motion from the existing aircraft transform, no drivers or rig edits.
samples=[]
for f in [*range(s.frame_start,s.frame_end,8),s.frame_end]:
 s.frame_set(f);mat=pilot.matrix_world
 samples.append((f,mat.translation.copy()*U,mat.to_3x3().normalized().row[2].copy()))
for j,(f,pos,up) in enumerate(samples):
 f0,p0,_=samples[max(0,j-1)];f1,p1,_=samples[min(len(samples)-1,j+1)]
 kmh=(p1-p0).length/(f1-f0)*s.render.fps*3.6
 a=atan2(-up.x,up.y);dz=max(-.0089,min(.0089,.054*up.z))
 mount(horizon,-dz*sin(a),0,dz*cos(a),a)
 mount(speed,-.152,.019,-.005,radians(134-268*min(800,kmh)/800))
 mount(alt,.328,.019,-.014,-tau*pos.z/1000)
 for o in (speed,alt,horizon):
  o.keyframe_insert('rotation_quaternion',frame=f)
 horizon.keyframe_insert('location',frame=f)
s.frame_set(4250)
note=D.texts['START HERE.txt'];note.from_string('1.6.5   /   Flight deck. Open 285 for instruments. Original pilot camera remains active. Bank, pitch, groundspeed and elevation cues sampled from this take. Navigation and secondary indications are set decoration.\n'+note.as_string())
assert s.camera.name=='Passage | Pilot' and s.frame_end==7200
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
