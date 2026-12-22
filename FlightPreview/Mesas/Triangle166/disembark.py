# The ship uses local X starboard, Y up and Z aft. All dimensions here are metres.
import bmesh
from mathutils import Quaternion
END=266*24
s.frame_end=END
def link(o):
 grp.objects.link(o);return o
def empty(label,parent,xyz):
 o=link(D.objects.new('166 | '+label,None));o.parent=parent;o.location=Vector(xyz)/1.5
 o.empty_display_size=.05;return o
def alloy(name):
 return D.materials[name]
body=D.objects['Ornithopter 2.3 | Body']
mats=list(body.data.materials)
iron,black,lining,seam,silver,steel,amber,green,pearl,lamp=mats[:10]
floor=mats[17]
def solid(label,parent,mat,V,F,bev=0):
 mesh=D.meshes.new(label);mesh.from_pydata([(i/1.5,j/1.5,k/1.5) for i,j,k in V],[],F);mesh.update()
 o=link(D.objects.new('166 | '+label,mesh));o.parent=parent;mesh.materials.append(mat)
 if bev:
  mod=o.modifiers.new('Eased corners','BEVEL');mod.width=bev/1.5;mod.segments=3
 return o
def box(name,pa,mat,c,d,b=.0):
 v=[(c[0]+i*d[0]/2,c[1]+j*d[1]/2,c[2]+k*d[2]/2)for k in [-1,1]for j in [-1,1]for i in [-1,1]]
 return solid(name,pa,mat,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(3,2,6,7),(2,0,4,6),(1,3,7,5)],b)
def tube(name,pa,mat,levels,n=18):
 v=[];fs=[]
 for j,(x,y,z,rx,ry) in enumerate(levels):
  v.extend([(x+rx*cos(tau*i/n),y+ry*sin(tau*i/n),z)for i in range(n)])
  if j:
   for i in range(n):
    a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
    fs.append((a,b,b+n,a+n))
 fs.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
 o=solid(name,pa,mat,v,fs)
 for f in o.data.polygons:f.use_smooth=True
 return o
def ease1(t):u=min(1.,max(0.,t));return u*u*(3.-2*u)
def tv(t,a,b):return ease1((t-a)/(b-a))
def keys(o,func,start=240,end=266,loc=False):
 for j in range(24*start,24*end):
  k=func(j/24.)
  if loc:o.location=Vector(k[0])/1.5;o.keyframe_insert('location',frame=j+1);k=k[1]
  o.rotation_euler=k;o.keyframe_insert('rotation_euler',frame=j+1)
 for c in fc(o):
  for pnt in c.keyframe_points:pnt.interpolation='LINEAR'
s.frame_set(5760)
# Preserve the source hull datablock shared by the other five aircraft.
body.data=body.data.copy()
toCabin=follow.matrix_world.inverted()@body.matrix_world
bm=bmesh.new();bm.from_mesh(body.data)
bm.transform(toCabin)
for k,bound in [(2,5.57),(0,.15),(0,1.41),(1,.86)]:
 geom=[v for v in bm.verts if v.co.z*1.5>5.45]+[e for e in bm.edges if any(v.co.z*1.5>5.45 for v in e.verts)]+[f for f in bm.faces if any(v.co.z*1.5>5.45 for v in f.verts)]
 axis=Vector((0,0,0));axis[k]=1
 bmesh.ops.bisect_plane(bm,geom=geom,dist=1.e-6,plane_co=axis*(bound/1.5),plane_no=axis)
def cut(f):
 x,y,z=f.calc_center_median()*1.5
 return z>5.569 and .149<x<1.411 and y<.861
bmesh.ops.delete(bm,geom=[f for f in bm.faces if cut(f)],context='FACES')
bm.transform(toCabin.inverted());bm.to_mesh(body.data);bm.free();body.data.update()
D.objects['Ornithopter 2.3 | Rear bulkhead'].hide_render=True
D.objects['Ornithopter 2.3 | Rear bulkhead'].hide_viewport=True
for x,sgn in [(.177,-1),(1.383,1)]:
 box('Rear shoulder',follow,iron,(x+sgn*.32,-.12,5.73),(.64,2.03,.24),.035)
 box('Jamb',follow,silver,(x,-.14,5.69),(.071,1.99,.26),.017)
 box('Jamb gasket',follow,black,(x-sgn*.04,-.147,5.73),(.027,1.93,.17),.006)
 box('Amber reveal',follow,amber,(x,-.12,5.552),(.022,1.36,.016),.005)
 box('Sill runner',follow,steel,(x,-1.105,3.81),(.05,.04,3.46),.008)
 box('Inner tail liner',follow,black,(x+sgn*.036,.40,8.82),(.08,.95,5.94),.035)
 for z in [5.65,6.16,7.57,9.24,10.91]:
  box('Frame lug',follow,steel,(x+sgn*.011,.58,z),(.15,.44,.085),.011)
for z in [2.92,3.67,4.42,5.17]:
 box('Ceiling crossmember',follow,iron,(.78,.912,z),(1.91,.076,.118),.021)
 for x in (.35,1.21):box('Cabin practical',follow,lamp,(x,.87,z),(.24,.016,.048),.007)
box('Door lintel',follow,black,(.78,.932,5.73),(2.12,.24,.34),.024)
box('Inset strip',follow,lamp,(.78,.855,5.551),(.72,.049,.016),.009)
for side in ['port','starboard']:
 for line in ['Emerald line ','Pearl line ']:
  ob=D.objects.get('Ornithopter 2.3 | '+line+side)
  if ob:
   ob.data=ob.data.copy();bm=bmesh.new();bm.from_mesh(ob.data)
   tr=follow.matrix_world.inverted()@ob.matrix_world;bm.transform(tr)
   bmesh.ops.delete(bm,geom=[f for f in bm.faces if .135<f.calc_center_median().x*1.5<1.425],context='FACES')
   bm.transform(tr.inverted());bm.to_mesh(ob.data);bm.free()
for z in [6.3,7.85,9.4,10.95]:
 box('Underside crossmember',follow,steel,(.78,.841,z),(1.24,.06,.12),.01)
 box('Recessed luminaire',follow,lamp,(.78,.802,z),(.36,.014,.038),.004)
box('Tail soffit',follow,iron,(.78,.896,8.76),(1.35,.1,6.3),.03)
box('Threshold',follow,floor,(.78,-1.16,5.64),(1.27,.06,.20),.006)
for z in [2.33,3.06,3.79,4.52,5.25]:
 for x in (.46,1.1):
  box('Guide light',follow,amber,(x,-1.112,z),(.028,.009,.18),.003)
ramp=empty('Ramp pivot',follow,(.78,-1.133,5.757))
# Interior surface is towards the nose when closed. In the open position it faces up.
box('Rear ramp',ramp,steel,(0,.947,.046),(1.098,1.90,.102),.02)
box('Tread field',ramp,floor,(0,.95,-.008),(1.01,1.82,.028),.012)
for i in range(16):
 box('Anti-slip rib',ramp,black,(0,.092+i*.114,-.025),(.81,.046,.015),.004)
for x in [-.486,.486]:
 box('Ramp rail',ramp,iron,(x,.936,-.018),(.079,1.857,.058),.009)
 for i in range(6):box('Ramp marker',ramp,amber,(x,.172+.30*i,-.053),(.016,.148,.011),.004)
for x in [-.27,0,.27]:box('Outer sheathing',ramp,iron,(x,.95,.104),(.243,1.70,.037),.012)
keys(ramp,lambda t:(radians(108.58)*tv(t,248.9,251.39),0,0))
seat=D.objects['Ornithopter 2.3 | Pilot seat']
pivot=empty('Swivel',follow,(0,0,.071))
s.frame_set(5760);m=seat.matrix_world.copy();seat.parent=pivot;seat.matrix_parent_inverse=pivot.matrix_world.inverted()@m@seat.matrix_basis.inverted()
keys(pivot,lambda t:(0,-radians(111)*tv(t,244.55,247.14),0))
ring=tube('Seat bearing',pivot,steel,[(0,0,0,.25,.25),(0,0,.036,.25,.25),(0,0,.05,.21,.21)],40);ring.rotation_euler[0]=-pi/2;ring.location.y=-1.123/1.5
# Staging Duncan on the landing deck, after a compressed ground interval.
s.frame_set(5760)
actor=D.objects['Duncan']
actor.animation_data_clear();actor.scale=(1,1,1)
D.objects['Paul'].hide_render=True
for part in list(D.collections['Paul'].all_objects):part.hide_render=True
actor.location=pov.matrix_world@(Vector((-4.15,-1.73,-1.14))/1.5)
delta=(pov.matrix_world.translation-actor.location);actor.rotation_euler=(0,0,atan2(delta.x,-delta.y))
for j,v in [(1,0),(5760,0),(5761,1)]:
 actor.scale=(v,v,v);actor.keyframe_insert('scale',frame=j)
for f in fc(actor):
 for pt in f.keyframe_points:pt.interpolation='CONSTANT'
s.frame_set(5800)
for suffix in ['glove -1','gauntlet -1','gauntlet edge -1']:
 obj=D.objects['Duncan | '+suffix];obj.hide_render=True;obj.hide_viewport=True
coat=D.objects['Duncan | jacket'];coat.data=coat.data.copy()
bm=bmesh.new();bm.from_mesh(coat.data);tr=coat.matrix_local.copy();bm.transform(tr)
def sleeve(f):
 x,y,z=f.calc_center_median()*1.5
 return x<-(.174+.012*max(0,1.37-z)) and z>.897 and z<1.49
bmesh.ops.delete(bm,geom=[f for f in bm.faces if sleeve(f)],context='FACES')
bm.transform(tr.inverted());bm.to_mesh(coat.data);bm.free()
wool=coat.data.materials[0];kid=alloy('Heroes | pale kid leather');cord=alloy('Heroes | old gold cord');red=alloy('Heroes | carmine cloth')
upper=empty('Duncan • right shoulder',actor,(-.207,.004,1.423))
elbow=empty('Duncan • right elbow',upper,(0,0,-.303))
wrist=empty('Duncan • wave',elbow,(0,0,-.255))
tube('Service sleeve',upper,wool,[(0,0,z,r,r*1.13) for z,r in [(-.341,.037),(-.311,.065),(-.26,.071),(-.18,.081),(-.07,.096),(.006,.103),(.06,.081),(.085,.048),(.092,.021)]])
tube('Wool gusset',actor,wool,[(-.169,0,z,r*.61,r) for z,r in [(.87,.044),(1.06,.094),(1.22,.12),(1.39,.124),(1.48,.074)]])
tube('Cuff sleeve',elbow,wool,[(0,0,z,r,r) for z,r in [(-.23,.046),(-.145,.062),(-.06,.072),(0,.071),(.032,.045)]])
tube('Gauntlet',elbow,kid,[(0,0,z,r,r) for z,r in [(-.27,.04),(-.226,.049),(-.13,.065),(-.119,.065)]])
for z,mat in [(-.141,red),(-.246,cord)]:
 r=.066 if mat==red else .048
 tube('Rank piping',elbow,mat,[(0,0,z,r,r),(0,0,z+.012,r,r)])
tube('Waving palm',wrist,kid,[(0,0,z,rx,ry) for z,rx,ry in [(-.119,.041,.014),(-.09,.053,.021),(-.044,.044,.026),(-.006,.035,.022),(.017,.036,.023)]])
for i in range(4):
 x=(i-1.5)*.023;l=[.077,.094,.102,.088][i]
 tube('Gloved digit',wrist,kid,[(x*(1+.51*u),-.008*u,-.095-l*u,r,r*.91) for u,r in [(0,.012),(.44,.011),(.8,.01),(.96,.007),(1,.002)]],12)
tube('Thumb',wrist,kid,[(-.084,.001,-.112,.006,.007),(-.078,0,-.101,.013,.012),(-.059,0,-.076,.016,.015),(-.036,0,-.038,.016,.021)],12)
def raisehand(t):return tv(t,241.24,242.13)*(1-tv(t,243.61,244.49))
keys(upper,lambda t:(-.25*raisehand(t),.151+1.019*raisehand(t),.16*raisehand(t)))
keys(elbow,lambda t:(-.23,.02+1.70*raisehand(t),.09*raisehand(t)))
keys(wrist,lambda t:(-.02,raisehand(t)*(.18+.44*sin((t-242.14)*tau*1.38)),.04))
# Long dark hair locks also give the raster proof a readable silhouette.
hair=alloy('Heroes | cape, charcoal')
for i in range(17):
 a0=i*pi/16;x=.097*cos(a0);y=.114*sin(a0)+.011
 tube('Hair lock',actor,hair,[(x*width+.009*sin(j*1.5+i),y*width,z,r,r)for j,(z,r,width)in enumerate([(1.40+.048*cos(i),.006,1.31),(1.49,.03,1.14),(1.59,.026,1.15),(1.73,.027,1.01),(1.792,.035,.73),(1.824,.029,.37),(1.846,.012,.06)])],9)
# Seated turn, stand, walk the aisle, descend to the pad, then look back.
def eye(t):
 look=tv(t,240.06,241.64)*(1-tv(t,243.75,245.35))
 chair=tv(t,244.55,247.14);stand=tv(t,246.85,248.47);align=tv(t,247.05,248.85)
 w=tv(t,251.60,252.43)*(1-tv(t,261.5,262.58))
 def integrated(t,a,b):
  x=min(1,max(0,(t-a)/(b-a)));return (b-a)*(x*x*x-.5*x**4)+max(t-b,0)
 travel=1.62*(integrated(t,251.60,252.43)-integrated(t,261.5,262.58))
 walk=travel/.74*pi
 x=-.106*look+.052*sin(chair*1.94)+.73*stand+.036*sin(walk)*w+.63*tv(t,258,262)
 z=-.063*look+.071*(1-cos(chair*1.94))+.49*stand+travel
 incline=max(0,min(1,(z-5.64)/1.96))
 y=.027*look-.053*sin(stand*pi)+.505*stand-.603*incline+.026*sin(2*walk+.4)*w
 turn=tv(t,262,265.5)
 yaw=76*look-111*chair-69*align-177*turn
 pitch=-9.1+1.65*look-2.3*chair+1*stand-6*tv(t,249,251.24)-12*tv(t,252,254.55)+23*tv(t,255,257.72)+5.5*tv(t,258.1,260.3)+6*turn
 yaw+=w*(1.25*sin(walk)+3.4*sin(t*1.4))
 pitch+=.35*sin(t*1.81)-w*.59*cos(walk*2)
 return (x,y,z),(radians(pitch),radians(yaw),radians(.6*sin(walk)*w-1.7*sin(look*pi)))
for j in range(5760,END):
 xyz0,ang0=eye(j/24.)
 cam.location=Vector(xyz0)/1.5;cam.rotation_euler=Euler(ang0,'XYZ').to_matrix().to_euler('YXZ',cam.rotation_euler)
 for prop in ('location','rotation_euler'):cam.keyframe_insert(prop,frame=j+1)
for f in fc(cam):
 for pt in f.keyframe_points:pt.interpolation='LINEAR'
for t,label in [(240,'Port • Duncan'),(244,'Swivel'),(248,'Release ramp'),(251,'Aisle'),(255,'Deck'),(262,'Look back')]:s.timeline_markers.new(label,frame=t*24+1)
