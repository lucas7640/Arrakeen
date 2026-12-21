from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils import Euler,Matrix,Quaternion
dest=out/'Arrakis_1_7_2_Homecoming.blend'
assert Path(D.filepath).stem=='Arrakis_1_6_6_Spearpoint_Atlas' and not dest.exists()
folder=out/'Homecoming17';folder.mkdir(exist_ok=True)
N=5760;s.frame_start=1;s.frame_end=N;s.render.fps=24;s.render.fps_base=1;s.frame_step=1
s.use_preview_range=False
T=np.arange(N)/24.
def gid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def release(o):
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True
 o.animation_data_clear()
def curve(o,prop,j,vals,step=1,loop=False):
 frames=list(range(1,len(vals)+1,step))
 if frames[-1]!=len(vals):frames.append(len(vals))
 o.keyframe_insert(prop,index=-1 if prop=='lens' else j,frame=1)
 ad=o.animation_data;bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot);fc=bag.fcurves.find(prop,index=j);k=fc.keyframe_points
 k.add(len(frames)-1);k.foreach_set('co',np.column_stack([frames,np.asarray(vals)[np.array(frames)-1]]).flatten())
 for pt in k:pt.interpolation='LINEAR'
 fc.update()
 if loop:fc.modifiers.new('CYCLES')
def smooth(v,d):return np.convolve(np.pad(v,d,mode='edge'),np.ones(d*2+1)/(d*2+1),mode='valid')

def tween(a,b,t=T):
 v=np.clip((t-a)/(b-a),0,1)
 return v*v*(3-2*v)
def path(nodes,tt=T,rest=False):
 a=np.array(nodes,float);t=a[:,0];p=a[:,1:];m=np.gradient(p,t,axis=0)
 m[1:-1]=(p[2:]-p[:-2])/(t[2:]-t[:-2])[:,None]
 # Avoid overshoot at stops
 if rest:
  m[-1]=0
  m[-2]=np.sign(p[-1]-p[-2])*np.minimum(abs(m[-2]),2*abs(p[-1]-p[-2])/(t[-1]-t[-2]))
 j=np.clip(np.searchsorted(t,tt)-1,0,len(t)-2)
 h=(t[j+1]-t[j])[:,None];u=np.clip((tt-t[j])[:,None]/h,0,1)
 return (1-u)**2*((1+2*u)*p[j]+u*h*m[j])+u**2*((3-2*u)*p[j+1]-(1-u)*h*m[j+1])
def xyz(o,p,step=3):
 for j,a in enumerate((p/U+np.array([X,Y,0])).T):curve(o,'location',j,a,step)
def rotations(o,p,step=3):
 o.rotation_mode='XYZ'
 for j,a in enumerate(p.T):curve(o,'rotation_euler',j,a,step)
def filled(a):return np.zeros(N)+a
def blend(a,b,k):return a+(b-a)*k[:,None]
def offset(q,yaw,x,a,z):
 return q+np.c_[np.cos(yaw)*x+np.sin(yaw)*a,np.sin(yaw)*x-np.cos(yaw)*a,filled(z)]
def heading(p,end,at):
 dx,dy,dz=np.gradient(p,axis=0).T
 v=np.hypot(dx,dy)
 i=int(at*24)
 y=np.unwrap(np.arctan2(-dx,dy));y[i:]=y[i-1]
 y=smooth(y,10);y+=(end+tau*round((y[i-1]-end)/tau)-y)*tween(at-2,at+1)
 roll=np.clip(smooth(np.gradient(y)*96,20),-.32,.32)*(1-tween(at-4,at))
 pitch=pi/2+np.clip(smooth(np.arctan2(dz,v+.012),14)*.64,-.32,.30)*(1-tween(at-5,at-.5))
 return np.c_[pitch,roll,y]
rot=pi/18
def royal(x,y):return (x*cos(rot)-y*sin(rot),x*sin(rot)+y*cos(rot))
def land(x):return (*royal(x+.78,1051),25.07602)
way=[
(0,-7120,-19100,439),(10,-3380,-18030,364),(21,1380,-18020,487),(26,3450,-17140,418),(30,4180,-15460,280),
(33,4210,-14350,262),(36,3860,-13280,445),(44,1830,-11370,495),(51,380,-9780,350),(57,0,-8059,274),
(62,462,-6630,348),(70,2660,-5050,498),(76,3810,-3850,545),(82,5390,-1850,573),(89,5730,1330,576),(96,4420,4540,616),
(100,3250,5950,600),(105,1570,7550,625),(110,0,8730,820),(117,-2120,10060,1210),(123,-4200,10800,1630),
(128,-5670,10380,2010),(133,-6180,8770,2090),(142,-6740,5170,1460),(151,-7880,2040,1213),(159,-8840,-640,1490),
(164,-8960,-2240,1590),(170,-7610,-3130,1330),(178,-4340,-2620,884),(185,-1980,-1750,602),
(192,0,-1430,403),(198,1480,-1410,369),(203,2620,-1230,409),(207,3250,-710,471),
(211,3440,40,519),(215,3160,910,540),(219,2420,1560,530),(222,1680,1815,482),
(226,690,1830,354),(229,65,1660,251),(231,-168,1450,172),(233,-239,1260,98),
(235,*royal(-23.22,1116),51),(237,*royal(-23.22,1057),28),(238.4,*land(-24))]
Q=path(way,rest=True);A=heading(Q,pi+rot,235.2);YAW=A[:,2]
wing=offset(Q,YAW,42,19,6)
wing=blend(wing,path([(229,80,1700,266),(231,-104,1475,180),(233,*royal(24.78,1280),107),(235,*royal(24.78,1123),55),(237,*royal(24.78,1060),30),(238.7,*land(24))],rest=True),tween(229,233))
paths=[Q,wing];angles=[A,heading(wing,pi+rot,235.5)];ends=[238.4,238.7]
# Escort fan. All four enter the fort from the south and settle at staggered times.
spine=path(way[:way.index((100,3250,5950,600))+1]+[(104,1780,6810,468),(108,478,7090,281),(111,65,7360,143),(114,0,7590,82),(116,0,7692,55),(118,0,7725,46.72602)],rest=True)
spine=blend(Q,spine,tween(96,100))
az=heading(spine,0,114)[:,2]
for k,(l,a,z) in enumerate([(-84,100,20),(-41,45,9),(82,63,12),(123,121,21)]):
 target=[-305,-155,155,305][k]
 p=offset(spine,az,l,a,z)
 d=.48*[2,0,1,3][k]
 q=path([(104,1780+target,6810,468),(108,478+target,7090,281),(111,65+target,7360,143),(114,target-.78,7590,82),(116+d,target-.78,7692,55),(118+d,target-.78,7725,46.72602)],rest=True)
 p=blend(p,q,tween(104,112))
 paths.append(p);angles.append(heading(p,0,114));ends.append(118+d)
for i,q in enumerate(paths):
 print('path',i,'maximum deg/frame',np.degrees(np.abs(np.diff(angles[i],axis=0)).max(0)),'end',q[-1])
 for j,w in enumerate(paths[:i]):
  delta=np.linalg.norm(q-w,axis=1)
  print(i,j,'spacing',round(delta.min(),2),'at',delta.argmin()/24)
np.savez_compressed(folder/'tracks.npz',p=paths,a=angles)
main=group('300 | HOMECOMING   •   01–5760')
apron=group('301 | Saffron • SE receiving yard',main)
spur=group('302 | Saffron • southeast spur',main)
carrier=group('303 | Carryall • refinery arrival',main)
fort=group('304 | North Fort • four bays',main)
court=group('305 | Royal Court • twins',main)
shots=group('306 | The return • cameras',main)
haze=group('307 | Dustfront',main)
craft=D.objects['Passage | Airframe'];r=D.objects['Kestrel | Camera follower']
old=craft.copy();old.name='Archive • 1.6.6 carrier';shots.objects.link(old)
D.objects['Passage | Pilot'].parent=old
release(craft)
for key in ['L1 | Formation','L2 | Formation']:
 for o in D.objects[key].children_recursive:hide(o)
for o in list(gid(212).all_objects):hide(o)
wings=[o for o in gid(278).objects if o.type=='EMPTY']
def feathers(o,i):
 for d in o.animation_data.drivers:
  if d.data_path=='rotation_euler':
   e=d.driver.expression.replace('0.355*sin',f'0.355*min(1,max(0,({round(ends[i]*24-22)}-frame)/58))*sin').replace('frame-1)',f'frame-1+{i*1.19:.3f})')
   d.driver.expression=e
names=['Paul','Duncan','Escort 1','Escort 2','Escort 3','Escort 4']
rigs=[craft]
for i in range(1,6):
 g=group(str(310+i)+' | '+names[i]+' • Spearpoint',main)
 pilot=obj(g,'Return | '+names[i]);rigs.append(pilot);lut={r:pilot}
 for j in range(271,285):
  for o in list(gid(j).all_objects):
   if o.hide_render or o.type not in ('MESH','EMPTY'):continue
   q=o.copy();q.name=names[i]+' • '+o.name;g.objects.link(q);lut[o]=q
 for o,q in lut.items():
  if o!=r:q.parent=lut[o.parent]
 for o in wings:feathers(lut[o],i)
for o in wings:feathers(o,0)
for i,o in enumerate(rigs):
 xyz(o,paths[i]);rotations(o,angles[i]);o.animation_data.action.name='HOME • '+names[i];o['crew']=names[i]
# Re-bake cockpit dials from the new keys. Heading and map have direct position drivers.
speed,alt,horizon=[D.objects['NJ | '+n] for n in ('Indicated speed','Height above datum','Moving horizon • bank and climb')]
for o in (speed,alt,horizon):release(o)
tilt=Matrix.Rotation(-.211,3,'X')
def mount(o,x,y,z,bank=0):
 o.location=(Vector((0,-.244,-1.181))+tilt@Vector((x,z,y)))/U
 o.rotation_mode='QUATERNION';o.rotation_quaternion=tilt.to_quaternion()@Quaternion((0,0,1),bank)
for j in [*range(0,N,6),N-1]:
 up=Euler(A[j].tolist()).to_matrix().row[2].copy()
 kmh=np.linalg.norm(Q[min(N-1,j+2)]-Q[max(0,j-2)])*21.6
 a=atan2(-up.x,up.y);dz=max(-.0089,min(.0089,.054*up.z))
 mount(horizon,-dz*sin(a),0,dz*cos(a),a)
 mount(speed,-.152,.019,-.005,radians(134-268*min(800,kmh)/800));mount(alt,.328,.019,-.014,-tau*Q[j,2]/1000)
 for o in (speed,alt,horizon):o.keyframe_insert('rotation_quaternion',frame=j+1)
 horizon.keyframe_insert('location',frame=j+1)
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
gold=D.materials['Basin | Gold inlay'];green=D.materials['Palette | 03 Atreides racing green']
beacon=mat('Landing • ice',(.14,.74,1),4);sunset=mat('Landing • orange',(1,.26,.044),3);alloy=mat('Carbon steel',(.064,.081,.084),0,.63)
def base(b,m,x,y,z,w,d,h=16,k=.12,top=.94):
 def lp(z,s):
  return [(x+i*s*w,y+j*s*d,z) for i,j in [(-.5+k,-.5),(.5-k,-.5),(.5,-.5+k),(.5,.5-k),(.5-k,.5),(-.5+k,.5),(-.5,.5-k),(-.5,-.5+k)]]
 b.rings(m,[lp(z,1),lp(z+h,top)])
def pad(b,x,y,z,r,a=0,light=beacon):
 b.drum(rock,x,y,z-.44,r*1.16,.36,32);b.drum(slate,x,y,z-.08,r*1.08,.08,40)
 for size,w,m in [(1,.032,cream),(.93,.012,gold),(.55,.013,cream),(.47,.025,rock)]:
  b.tor(m,x,y,z+.012,size*r,r*w,64)
 for j in range(12):
  t=j*tau/12+a
  b.box(light if j%3==0 else gold,x+cos(t)*1.04*r,y+sin(t)*1.04*r,z+.02,r*.034,r*(.24 if j%3==0 else .09),.038,t)
 for sign in (-1,1):
  b.box(cream,x+sign*r*.315*cos(a),y+sign*r*.315*sin(a),z+.01,r*.043,r*.53,.008,a)
  b.box(gold,x+sign*r*.09*cos(a),y+sign*r*.09*sin(a),z+.01,r*.205,r*.042,.008,a+sign*.68)
b=Batch(court,'Royal • touchdown')
b.box(rock,*royal(0,1054),22.18,152,60,.73,rot)
for x in (-24,24):
 pad(b,*royal(x,1056),23.35,18,rot)
 for j in range(8):
  for l in (-1,1):b.box(gold if j%3 else beacon,*royal(x+l*10,1075+j*1.18),22.92,.5,.69,.032,rot)
for x in [-68,-60,60,68]:
 b.box(gold,*royal(x,1056),22.916,.41,51,.018,rot)
b.flush()
b=Batch(fort,'North Fort • Flight terrace')
for a in (-1,1):
 base(b,earth,a*300,7730,-2,448,330,44,.08,.96)
 base(b,slate,a*300,7730,42,432,308,2.56,.08,.99)
 for y in range(7586,7876,22):
  b.box(gold,a*96,y,44.57,1,12,.03)
  b.box(lamp,a*104,y,44.58,2,5,.08)
 for y in (7593,7860):
  b.box(green,a*299,y,42.7,396,8,2.3)
 # Service ramps along the outer edge join the original garrisons
 def section(y,z):
  return [(a*500-24,y,-.1),(a*500+24,y,-.1),(a*500+24,y,z),(a*500-24,y,z)]
 b.rings(lime,[section(7595,44.58),section(7370,.28)])
 for y in range(7380,7580,16):
  b.box(cream,a*500,y,.29+44.3*(y-7370)/225,27,1,.2)

for j,x in enumerate([-305,-155,155,305]):
 pad(b,x,7720,45,34)
 for k in range(9):
  b.box(cream,x,7672-k*9,44.57,1.6,5,.05)
  for a in [-1,1]:b.box(beacon,x+28*a,7672-k*9,44.58,1.4,3,.16)
 base(b,lime,x,7830,44.56,142,87,34,.08,.89)
 b.box(dark,x,7789,44.62,103,8,27)
 b.box(green,x,7825,78.56,127,81,3.6)
 b.box(gold,x,7783,75,112,8,2)
 for a in (-1,1):
  b.box(lamp,x+49*a,7784,47,1.25,1,21)
 for k in range(j+1):b.box(gold,x+(k-j*.5)*8,7805,82.17,4,22,.13)
for a in [-1,1]:
 for i in range(5):
  x=a*(395+17*i);base(b,lime,x,7710,44.56,15,114,20)
 base(b,sand,a*448,7822,44.56,93,91,61,.12,.79)
 base(b,green,a*448,7822,105.56,85,82,9)
 b.drum(dark,a*448,7822,114.56,31,11);b.drum(lime,a*448,7822,125.56,35,5)
 b.drum(gold,a*448,7822,130.56,1.4,29);b.drum(sunset,a*448,7822,159.56,2,2)
for x in range(-450,451,30):
 if abs(x)<110:continue
 base(b,lime,x,7575,0,14,34,42,.08,.76)
 b.box(amber,x,7581,42,5,5,1)
b.flush()
# Move the whole set, retaining the relative positions of every hall and pipe.
for o in gid(222).all_objects:
 assert not o.parent and o.type=='MESH'
 o.location+=Vector((5530,-22100,32))/U
gid(222).name='222 | SE processing • spice halls and docks'
gid(220).name='220 | Works • garrisons and industry'
# Low-angle, wind-carved scarp beyond the plant
yy,xx=np.mgrid[-18600:-10700:221j,5920:8320:87j]
v=(yy+18600)/7900
u=(xx-5930)/2400
rng=np.random.default_rng(17)
front=np.sin(pi*v)**1.2
y=yy+np.sin(xx/320)*93+np.sin(xx/74+yy/171)*22
x=xx+165*np.sin(v*12)+45*np.sin(v*34+u*10)
z=front*np.maximum(0,np.sin(pi*u))**1.45*(480+85*np.sin(yy/220)+46*np.sin(yy/57+xx/143)+46*np.sin(yy/168+xx/73)+52*np.cos(yy/422-xx/110)+16*np.cos(yy/16+xx/45)+rng.normal(0,7,u.shape))-18
z-=np.maximum(0,6270-x)*.39
rv=np.stack([x,y,z],axis=-1).reshape(-1,3).tolist()
ridge=mesh(spur,'Saffron • eroded ridge',rv,[(i,i+1,i+88,i+87) for i in range(len(rv)-87) if i%87<86],D.materials['Ridge | Windblown sandstone'])
ridge.data.polygons.foreach_set('use_smooth',np.ones(len(ridge.data.polygons),dtype=bool))
b=Batch(apron,'Spice • recovery apron')
base(b,earth,5330,-14600,-30,1910,1420,60,.085,.935)
base(b,road,5330,-14600,30,1786,1327,2,.085,.998)
fx=4680;fy=-14350
for ax in (fx,fx+169):
 b.box(brown,ax,fy-68,32.01,133,380,.13)
 for sign in (-1,1):
  b.box(amber,ax+sign*49,fy-68,32.15,1.6,374,.022)
  b.box(rock,ax+sign*16,fy-68,32.15,10,374,.024)
  for k in range(19):b.box(cream,ax+sign*38,fy+104-20*k,32.15,.86,14,.032)
  for k in range(15):
   b.box(rock,ax+sign*57,fy+97-24*k,32.15,5,12,1)
   b.box(sunset,ax+sign*57,fy+97-24*k,33.15,3,8,.36)
 for k in range(7):
  b.box(amber,ax,fy-178-k*10,32.17,19,4,.022)
 for sign in (-1,1):
  base(b,slate,ax+sign*40,fy-145,32.15,14,25,41)
  b.box(amber,ax+sign*40,fy-145,73.15,12,22,3)
 b.box(rock,ax,fy-145,76.15,101,22,8)
 for k in range(-4,5):b.box(sunset,ax+k*9,fy-133,79,5,2,1)
for k in range(5):
 tx=4640+63*k
 b.drum(earth,tx,fy-383,32,27,54,24);b.drum(rock,tx,fy-383,86,28,4,24);b.drum(amber,tx,fy-383,90,26,9,24,True)
 for h in (39,68,81):b.drum(lime,tx,fy-383,h,27.5,3,24)
for k in range(4):
 b.box(slate,4900,fy-395-13*k,47,669,7,6)
 b.box(amber,4900,fy-395-13*k,53,669,6,1)
for k in range(10):b.box(earth,4975+k*27,fy-410,32,10,68,15)
b.flush()
har=D.objects['Collector • inbound control'];release(har)
D.objects['Collector • waiting control'].location=pos(fx+169,fy-87,32.18)
collector=np.c_[filled(fx),fy+330*(1-tween(16,29))-107*tween(38,55),32.18+196*(1-tween(19,33))]
xyz(har,collector)
# Carryall and retraction of the four lines
b=Batch(carrier,'Tern • ore lift')
base(b,alloy,0,0,0,27,108,11,.20,.76)
base(b,slate,0,1,11,20,83,6,.21,.75)
base(b,amber,0,-35,12,19,26,8,.22,.70)
b.box(dark,0,-46,14,15,4,3)
for i in (-1,1):
 for j in (-1,1):
  k=j*26
  base(b,slate,i*23,k,4,45,13,6,.09,.84)
  base(b,alloy,i*42,k,-4,18,31,16,.21,.8)
  b.drum(amber,i*42,k,-6,8,3)
  b.drum(beacon,i*42,k,-6.4,6.25,.44)
  for l in range(5):b.box(rock,i*42,k+l*3-6,12,10,1.6,1)
  b.box(sunset,i*49,k,4,2,6,2)
b.flush()
lift=obj(carrier,'Tern • control')
for o in list(carrier.objects):
 if o.type=='MESH':o.data.transform(Matrix.Translation(-Vector(pos(0,0,0))));o.parent=lift
p=collector.copy();p[:,2]+=64+252*tween(35,47);p[:,1]+=107*tween(38,55)+607*tween(39,55)
xyz(lift,p)
for i in (-1,1):
 for j in (-1,1):
  b=Batch(carrier,'Tern • hoist');b.box(rock,i*9,j*18,-42,.7,.7,42);o_count=set(carrier.objects);b.flush()
  rope=(set(carrier.objects)-o_count).pop();rope.data.transform(Matrix.Translation(-Vector(pos(0,0,0))));rope.parent=lift
  curve(rope,'scale',2,1-.996*tween(34,36),2)
# Local dust volume behind the formation. Density fades toward the leading edge.
dust=mat('Sirocco',(.74,.27,.08));nt=dust.node_tree;nodes=nt.nodes;link=nt.links.new
nodes.remove(nodes['Principled BSDF'])
scatter=nodes.new('ShaderNodeVolumePrincipled');scatter.inputs['Color'].default_value=(.89,.55,.32,1);scatter.inputs['Anisotropy'].default_value=.32
scatter.inputs['Emission Color'].default_value=(1,.408,.134,1)
link(scatter.outputs[0],nodes['Material Output'].inputs['Volume'])
tex=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');link(tex.outputs['Generated'],sep.inputs[0])
noise=nodes.new('ShaderNodeTexNoise');link(tex.outputs['Generated'],noise.inputs[0]);noise.inputs['Scale'].default_value=8;noise.inputs['Detail'].default_value=3
def mathnode(t,x,y):
 n=nodes.new('ShaderNodeMath');n.operation=t
 for i,q in enumerate((x,y)):
  if isinstance(q,float):n.inputs[i].default_value=q
  else:link(q,n.inputs[i])
 return n.outputs[0]
link(mathnode('MULTIPLY',mathnode('POWER',noise.outputs[0],3.),mathnode('MULTIPLY',.032,mathnode('SUBTRACT',1.,sep.outputs[0]))),scatter.inputs['Density'])
link(mathnode('MULTIPLY',scatter.inputs['Density'].links[0].from_socket,.34),scatter.inputs['Emission Strength'])
b=Batch(haze,'Sirocco • western edge');b.box(dust,-7140,-19100,-50,5270,5880,2450);b.flush()
fog=haze.objects[0]
for f,h in [(1,False),(330,True)]:fog.hide_render=h;fog.keyframe_insert('hide_render',frame=f)
fog.display_type='WIRE'
s.frame_set(1);bpy.context.view_layer.update()
if not (folder/'Arrakeen.png').exists():
 exec((out/'chart17.py').read_text(encoding='utf-8-sig'),{'__file__':__file__,'positions':spine[:2833]})
chart=D.images.load(str(folder/'Arrakeen.png'));chart.name='Homecoming • route to North Fort';chart.pack()
next(n for n in D.materials['Atlas • position and heading'].node_tree.nodes if n.type=='TEX_IMAGE').image=chart
print('chart in place',flush=True)
# North Gate • fully closed, paired leaves and an interlocking spine
door=group('308 | North Gate • sealed',main)
b=Batch(door,'North • closed gate')
gy=8240+1930*120/3070
def faceplate(m,pts,y,h):
 b.rings(m,[[(x,j,z) for x,z in pts] for j in [y+h/2,y-h/2]])
def mirror(m,pts,k,y,h):
 p=[(k*x,z) for x,z in pts]
 faceplate(m,p if k>0 else p[::-1],y,h)
b.box(rock,0,gy,-1,159,24,102)
b.box(rock,0,gy,.29,156,51,.54)
for side in [-1,1]:
 def skin(mm,poly,k,off,h):
  mirror(mm,poly,k,gy+side*off,h)
 for k in (-1,1):
  skin(alloy,[(.57,.55),(71,.55),(78,99.5),(.57,99.5)],k,12.6,2.1)
  skin(green,[(3,6),(65,6),(70,92),(3,92)],k,14,1.4)
  for j in range(6):
   x=5+j*10
   skin(slate,[(x,8),(x+8.8,8),(x+13,89),(x+4,89)],k,15,1.2)
  for j in range(3):
   h=16+j*26
   skin(alloy,[(3,h),(66,h+12),(66,h+16),(3,h+4)],k,16.8,3)
  skin(rock,[(1,0),(70,0),(69,9),(1,6)],k,17.5,4)
  skin(rock,[(1,91),(74,89),(74,99),(1,99)],k,18,5)
  skin(green,[(2,14),(58,58),(58,82),(2,46)],k,19,5)
  skin(gold,[(1.3,26),(55,62),(55,67),(1.3,36)],k,22,1.45)
  skin(gold,[(1.3,53),(39,78),(20,78),(1.3,68)],k,19.9,2.2)
  skin(alloy,[(61,0),(74,0),(81,99),(69,99)],k,18.6,7)
  skin(gold,[(60,0),(61.4,0),(69.4,99),(68,99)],k,22.5,1.1)
  b.box(rock,k*2.4,gy+side*22.4,.7,3.85,2.8,98.2)
  b.box(gold,k*3.7,gy+side*24.1,1.1,.7,.8,96)
  for z in (11,50,87):
   b.box(rock,k*4,gy+side*24.8,z,6.5,2.7,4.8)
   b.box(sunset,k*4,gy+side*26.3,z+1.4,4.2,.6,1.8)
  for j in range(5):
   b.box(gold,k*(18+10*j),gy+side*20.5,2,4,2,2.7)
 # Wide transom and recessed lamps above the seal
 b.box(rock,0,gy+side*41,98.8,158,5,7)
 b.box(gold,0,gy+side*43.8,103,153,2,1)
 for j in range(-5,6):
  b.box(lamp,j*13,gy+side*43.5,100,6,2,1.8)
 for k in (-1,1):
  for j in range(5):
   b.box(amber,k*(8+9*j),gy+side*65,.31,6,2,.04)
b.flush()
# Editorial cut. Separate cameras and motion for every beat. Original camera retains its archived parent and action.
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
cut=[]
def newcam(t,n,lens):
 name='%02d • '%(len(cut)+1)+n
 cam=obj(shots,name,D.cameras.new(name));cam.data.clip_start=.065;cam.data.clip_end=39000;cam.data.lens=lens;cam.data.display_size=1
 f=round(t*24)+1
 s.timeline_markers.new(name,frame=f).camera=cam
 cut.append((f,name,cam));return cam
def keys(o,prop,v,j0,step=3):
 for ii in [*range(0,len(v)-1,step),len(v)-1]:
  setattr(o,prop,v[ii]);o.keyframe_insert(prop,frame=j0+ii+1)
 for fc in o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
def view(t,end,n,p,q,lens=35):
 cam=newcam(t,n,lens);cam.rotation_mode='QUATERNION'
 i=max(0,round(t*24)-2);j=min(N,round(end*24)+3)
 v=(p+np.zeros((N,3)))[i:j];a=(q+np.zeros((N,3)))[i:j]-v
 rot=[]
 for d in a:
  w=Vector(d).to_track_quat('-Z','Y')
  if rot and w.dot(rot[-1])<0:w.negate()
  rot.append(w)
 keys(cam,'location',v/U+np.array([X,Y,0]),i);keys(cam,'rotation_quaternion',rot,i)
def eye(t,end,n,turn=0,pitch=-5,lens=21):
 cam=newcam(t,n,lens);cam.parent=craft;cam.rotation_mode='YXZ';cam.data.clip_start=.019;cam.data.display_size=.08
 i=max(0,round(t*24)-2);j=min(N,round(end*24)+3)
 w=tween(t+.3,t+(end-t)*.45)-tween(t+(end-t)*.72,end+.5)
 keys(cam,'rotation_euler',np.radians(np.c_[-5+(pitch+5)*w,-turn*w,-turn*w*.025][i:j]),i)
 keys(cam,'location',np.c_[turn*w*.0024,-np.abs(w)*.027,-np.abs(w)*.053][i:j]/U,i)
def fly(x,a,z):return offset(Q,YAW,x,a,z)
def convoy(t,end,n,x,a,z,lens=35):view(t,end,n,fly(x,a,z),fly(15,51,6),lens)
convoy(0,10,'Out of the storm',-109,352,80,32)
convoy(10,18,'Six returning',53,-265,97,37)
eye(18,25,'Desert approach',10,-7)
view(25,30,'Saffron Ridge',(-295,-362,202)+collector*.0+np.array([fx,fy,32]),(fx+105,fy,118),31)
view(30,36,'Return from the fields',np.c_[fx-108+tween(30,36)*50,fy-140-tween(30,36)*11,96-tween(30,36)*29],collector+[0,0,37],31)
convoy(36,44,'Beyond the spur',-205,311,105,38)
eye(44,51,'Across the dunes',-14,-7)
convoy(51,56,'Wall approach',-122,351,160,33)
eye(56,60,'Above South Gate',5,-15,20)
view(60,67,'The southern basin',fly(81,198,110),fly(0,-100,-28),33)
view(67,73,'Civilian berths',fly(-530,240,505),blend(Q,[5080,-4300,0],filled(.74)),34)
eye(73,79,'Starboard glance',62,-8,21)
view(79,86,'Split Octagon',fly(-680,465,558),[5184,-4020,30],33)
convoy(86,94,'Eastern sweep',-52,294,66,34)
eye(94,100,'Northbound',-10,-11)
convoy(100,104,'Break formation',216,439,204,33)
view(104,109,'The fork',np.array([2690,5530,1605]),.50*Q+.50*spine,31)
view(109,114,'North Fort',spine+[270,-406,244],spine+[0,36,-21],35)
view(114,120,'Four home',np.array([8,7240,267]),spine+[0,78,28],24)
view(120,126,'Northern watch',fly(110,154,145),blend(Q,[-4930,11440,1220],filled(.62)),28)
view(126,133,'Orbital observatory',np.c_[-6890+tween(126,133)*365,filled(8650),filled(2240)],[-6830,9150,1780],49)
view(133,142,'Down the pass',fly(72,129,44),fly(16,4,0),47)
eye(142,151,'Looking into the basin',-35,-15)
view(151,158,'Western escarpment',fly(44,113,38),fly(18,1,0),44)
view(158,165,'West lookout',fly(-175,111,135),[-9850,-2010,1220],37)
view(165,176,'Arrakeen revealed',fly(-49,137,50),fly(7,-135,-44),36)
eye(176,183,'Descent',-15,-12)
view(183,190,'The court axis',fly(90,133,53),fly(12,0,0),41)
view(190,196,'Front of the palace',Q+[25,-155,36],np.array([0,-260,139]),33)
eye(196,202,'Alia ahead',-44,1,21)
view(202,208,'The counterclockwise turn',fly(74,114,35),fly(15,4,0),34)
view(208,216,'Alia’s tower',Q+.115*(Q-[1928,-10,410])+[0,0,36],[1928,-10,360],30)
view(216,222,'The north face',fly(-42,93,20),fly(11,3,0),36)
view(222,229,'Behind the palace',fly(40,155,48),fly(5,-115,-45),32)
eye(229,233,'Royal approach',6,-16,21)
view(233,235,'Twin approach',fly(18,107,29),.5*(Q+wing)+[0,-46,-17],36)
view(235,237,'Side by side',Q+[-69,-49,23],.5*(Q+wing)+[0,3,0],31)
view(237,240,'Royal Court',np.array([*royal(4,1139),52]),.5*(Q+wing)+[0,6,1],32)
s.camera=cut[0][2];s.frame_set(1)
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.filepath='//Homecoming17/Frames/Return_'
s.render.image_settings.file_format='PNG';s.cycles.samples=32
(folder/'cut.json').write_text(json.dumps([[f,n] for f,n,c in cut],indent=1),encoding='utf-8')
D.texts['START HERE.txt'].from_string("""HOMECOMING   /   Arrakeen 1.7.2
Four minutes at 24 fps. Use camera view and play from 1. The markers cut between pilot, follow and fixed cameras.
300 holds the six-ship return sets, five linked airframes and camera cut. Paul uses the original Spearpoint rig, with its old action archived. The pilot chart shows the flight to the fort only.
222, 230, 231 and 301–303 form the southeast recovery yard. 304 holds North Fort. 308 closes North Gate. 305 holds the two Royal Court landing circles.
This is a cinematic blocking pass. All earlier notes below refer to their own versions.

"""+D.texts['START HERE.txt'].as_string())
print('cut',len(cut),s.camera.name)
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
