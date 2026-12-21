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
s.frame_set(1)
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
assert Path(D.filepath).stem=='Arrakis_1_9_0_Zenith_600m'
dest=out/'Arrakis_1_10_0_Imperial_Terrace.blend' if '--release' in sys.argv else out/'Terrace110/Study.blend'
folder=out/'Terrace110';folder.mkdir(exist_ok=True)
if '--release' in sys.argv:assert not dest.exists()
k=600/1001.39996338
def ys(y):return 1000+(y-1000)*k
root=group('340 | IMPERIAL TERRACE   •   1.10')
hull=group('341 | Keep • 45 degree mantle',root)
deck=group('342 | Irulan • upper landing platform',root)
shelter=group('343 | Irulan • overhead gallery',root)
columns=group('344 | Irulan • Roman colonnade',root)
roof=group('345 | Keep • rooftop circulation',root)
def tone(n,v):return mat('Massing • '+n,(v,v*.973,v*.928))
lime=tone('Stone',.46);sand=tone('Body',.35);cream=tone('Chalk',.71);green=tone('Plinth',.21)
rock=tone('Slate',.086);gold=tone('Border',.56);wood=tone('Infill',.138);dark=tone('Deep shadow',.038)
lamp=cream;awn=sand
def turn(c):
 for o in c.objects:
  o.data.transform(Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0))))
  o.data.update()

def rect(x,y,z,w,d,cut):
 a,b=w/2,d/2;r=cut
 return [(x+i,y+j,z) for i,j in [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]]
def tapered(m,x,y,z,w,d,h,r,sl):
 b.rings(m,[rect(x,y,z,w,d,r),rect(x,y,z+h,w-2*sl,d-2*sl,r)])
def beam(m,a,c,w,h):
 x,y,z=a;u,v,_=c
 b.box(m,(x+u)*.5,(y+v)*.5,z,hypot(x-u,y-v)+.025,w,h,atan2(v-y,u-x))
def frieze(m,x,y,z,w,d,cut,width,h):
 v=rect(x,y,z,w,d,cut)
 for a,c in zip(v,v[1:]+v[:1]):beam(m,a,c,width,h)
def finish(c):
 b.flush();turn(c)
def portico(x,y,z,w,h,face=1):
 # Double leaves and receding frames on a wall facing the rear or front.
 for l,m in enumerate((gold,green,dark)):
  b.box(m,x,y+face*(.14+.18*l),z,w*(1-.12*l),.35,h*(1-.057*l))
 for side in [-1,1]:
  b.box(wood,x+side*w*.163,y+face*.72,z,w*.308,.16,h*.813)
  for j in range(3):b.box(gold,x+side*w*(.051+.09*j),y+face*.815,z,w*.009,.07,h*.8)
  b.box(lamp,x+side*.57*w,y+face*.35,z+.42*h,.24,.17,h*.32)
 b.box(gold,x,y+face*.89,z+h*.82,.93*w,.6,.24)
 b.box(green,x,y+face*1.05,z+h,1.28*w,2.5,.55)
def lantern(x,y,z,w,h):
 # Tapered service tower, vertical shadow cuts, louver belt and green crown.
 tapered(lime,x,y,z-.3,w,w,h*.64+.3,.155*w,.055*w)
 tapered(green,x,y,z+h*.64,w*.935,w*.935,h*.04,w*.135,0)
 tapered(rock,x,y,z+h*.68,w*.831,w*.831,h*.188,w*.129,0)
 for q in (-1,1):
  for j in range(-2,3):
   i=j*w*.118
   for f in (0,1):
    b.box(cream,x+(i if f else q*w*.42),y+(q*w*.42 if f else i),z+h*.68,w*(.045 if f else .085),w*(.085 if f else .045),h*.188)
  for j in (-1,0,1):
   i=j*w*.155
   for f in (0,1):
    b.box(green,x+(i if f else q*w*.44),y+(q*w*.44 if f else i),z+h*.21,w*(.057 if f else .13),w*(.13 if f else .057),h*.43)
 tapered(cream,x,y,z+h*.868,w*.98,w*.98,h*.045,w*.153,.02*w)
 tapered(gold,x,y,z+h*.913,w*.935,w*.935,h*.016,w*.151,.01*w)
 tapered(green,x,y,z+h*.929,w*.83,w*.83,h*.071,w*.125,w*.106)
 b.drum(gold,x,y,z+h,w*.061,.63,12)
 b.drum(gold,x,y,z+h+.58,.24,w*.24,10)
def stairhouse(x,y,z,w,d,h,face):
 tapered(sand,x,y,z-.4,w,d,h+.4,2,0)
 frieze(green,x,y,z+.78*h,w,d,2,.68,1.1)
 tapered(green,x,y,z+h,w+2,d+2,1.1,2.4,.22)
 tapered(gold,x,y,z+h+1.1,w+.7,d+.7,.34,2.25,0)
 tapered(lime,x,y,z+h+1.44,w-2,d-2,.7,1.5,.4)
 portico(x,y+face*d*.5,z,min(6,w*.34),min(6,h*.73),face)
 for a in (-1,1):
  for j in range(-2,3):b.box(dark,x+a*w*.5,y+j*d*.128,z+h*.36,.2,.66,h*.32)
 for j in range(3):b.box(lime,x,y+face*(d/2+1.6-.55*j),z+.17*j,min(9,w*.6),3.4-j*1.1,.17)

# Clear only the component islands replaced by the new silhouette. Preserve the rigs and all adjacent shells.
def remove_parts(o,ids):
 parts=pieces(o);ix=np.concatenate([parts[i] for i in ids])
 o.data=o.data.copy()
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in ix],context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
def suffix(i,suf):
 return next(o for o in gid(i).objects if not o.hide_render and o.name.endswith('| '+suf))
for j in (229,332):
 for o in gid(j).objects:hide(o)
remove_parts(suffix(41,'Ivory'),[49,50,51,52,53,54,56,69,70,71,72])
remove_parts(suffix(41,'Bronze'),[67])
remove_parts(suffix(41,'Red plaster'),[11,12,13,14,15,16,19,20,21,22])
o=suffix(335,'03 Atreides racing green')
assert len(pieces(o)[69])==360
remove_parts(o,[69])
top=443*k;yc=ys(420)
# Every flat face including the two diagonals at each end rises a metre per metre of horizontal run.
def course(z,offset=0):
 delta=top-z+offset
 return rect(0,yc,z,244+2*delta,154+2*delta,33+(2-sqrt(2))*delta)
b=Batch(hull,'Keep • four sloped faces')
b.rings(sand,[course(92.9),course(top)])
# Shallow shadow joints define the masonry courses without changing the single slope.
for z in (98,137,179,221,257):
 b.rings(green,[course(z,-.2),course(z,.33),course(z+1.31,.33),course(z+1.31,-.2)],False)
# Projecting coping beneath the retained shaded moat.
for z,depth,m,h in [(top-6,.94,green,3.4),(top-2.6,3.5,lime,1.9),(top-.7,4.2,cream,.65)]:
 b.rings(m,[course(z,depth),course(z+h,depth)])
# Replace the old rounded front lantern and the central roof pavilion with angular caps.
def cap(x,y,z,a,d,h):
 r=.19*min(a,d)
 b.rings(lime,[rect(x,y,z,a,d,r),rect(x,y,z+h,a-2*h,d-2*h,max(1,r-(2-sqrt(2))*h))])
 tapered(green,x,y,z+h,a-2*h+2,d-2*h+2,1.18,min(5,.09*d),0)
 tapered(cream,x,y,z+h+1.18,a-2*h+3,d-2*h+3,.71,min(5,.09*d),.36)
cap(0,323,164.08,171,175,52)
cap(0,yc,top+14.90,31,23,6.99)
# Shallow rooflights on the side wings remain below the flight path.
for sg in (-1,1):
 for y in [545,784]:
  tapered(green,sg*330,y,93.07,71,69,2.68,16,.36)
  cap(sg*330,y,95.75,68,66,11)
finish(hull)
b=Batch(roof,'Keep • lanterns')
for sign in (-1,1):
 for x,y,z,w,h in [(350,894,155.5,35,61),(666,436,155.5,27,48),(551,-148,237,23,35)]:
  lantern(sign*x*k,ys(y),z*k,w,h)
  portico(sign*x*k,ys(y)-w/2,z*k,5.7,6,-1)
 for x,y,z,w,d,h,f in [(188,874,155.5,37,28,13,1),(510,881,155.5,31,21,10,1),(663,-317,237,22,16,10,-1),(465,-595,163.4,24,17,9,1),(664,117,163.4,27,16,11,-1)]:
  stairhouse(sign*x*k,ys(y),z*k,w,d,h,f)
 z=155.5*k
 # Paired promenade to the lifts. Connect new shaded roof doors across the rear terrace.
 b.box(sand,sign*167,ys(944),z-.08,253,11,.19)
 for j in (-1,1):b.box(gold,sign*167,ys(944)+4.3*j,z+.12,253,.28,.04)
 for x,y0 in [(69,976),(188*k,894),(350*k,921),(510*k,897)]:
  b.box(lime,sign*x,(ys(y0)+ys(944))*.5,z-.12,6,abs(y0-944)*k+1,.19)

# Back entrance, aligned with the low port.
b.box(lime,0,892,93.13,64,27,17)
b.box(green,0,903,110.12,68,16,1.65)
b.box(cream,0,903,111.77,69,17,.81)
portico(0,905.5,93.2,10,11)
for sg in (-1,1):
 for j in range(4):
  b.box(lime,sg*(11+5.7*j),909,93.11,1.75,1.81,17.17)
 b.box(sand,sg*22,ys(944),93.16,44,11,.19)
 b.box(green,sg*8,936,93.37,.36,61,.04)
b.box(lime,0,936,93.15,19,61,.19)
finish(roof)

# The new landing area is a still set. Coordinates and the three rings are art direction only.
b=Batch(deck,'Irulan • projecting terrace')
# The whole colonnade rests on a single sloped footing keyed into the pyramid.
b.rings(sand,[rect(0,831,140,183,39,4),rect(0,831,155.4,183,46,4)])
tapered(cream,0,831,155.4,185,48,1.6,4,0)
for z,w,d,h,m in [(183,184,80,1.2,green),(184.2,187,82,9.6,lime),(193.8,188,83,1.4,cream),(195.2,186,82,1.8,rock)]:
 tapered(m,0,819,z,w,d,h,3,0)
for sg in (-1,1):
 b.box(lime,sg*91.5,822,196.99,2.1,69,1.88)
 b.box(cream,sg*91.5,822,198.87,2.24,69,.4)
for x in (-55,0,55):
 b.drum(green,x,834,196.99,18.65,.067,96)
 b.tor(cream,x,834,197.08,17.2,1.31,96)
 b.tor(lime,x,834,197.083,18.58,.16,96)
for i in range(-4,5):
 b.box(green,i*20,860.075,185.02,.33,.31,7.76)
finish(deck)
b=Batch(columns,'Irulan • fluted colonnade')
def shaft(x,y,z,height,r):
 def section(lev,radius,depth=0):
  return [(x+r*radius*(1-depth*(1-cos(18*t)))*cos(t),y+r*radius*(1-depth*(1-cos(18*t)))*sin(t),z+lev*height) for t in np.arange(90)*tau/90]
 b.box(lime,x,y,z,3.16*r,3.16*r,height*.064)
 b.rings(cream,[section(t,r0) for t,r0 in [(.064,1.39),(.086,1.39),(.096,1.13),(.11,1.13)]])
 b.rings(lime,[section(t,r0,.045) for t,r0 in [(.11,1),(.28,1.01),(.81,.855),(.84,.855)]])
 b.rings(cream,[section(t,r0) for t,r0 in [(.84,.98),(.86,.98),(.87,.91),(.896,1.04),(.922,1.39),(.932,1.39)]])
 b.box(lime,x,y,z+height*.932,r*3.23,r*3.23,.068*height)
for x in np.linspace(-81,81,10):shaft(x,846,157,26,2.76)
finish(columns)
b=Batch(shelter,'Irulan • covered arrivals')
# Twin pairs at the two ends of the canopy. Open sky above all three roundels.
for sg in (-1,1):
 for x in (60,74):
  for y in (801,808):
   shaft(sg*x,y,197,18,1.48)
 b.box(lime,sg*29,791,197,31,14,18)
 b.box(green,sg*29,798,198,23,.74,10)
 for j in range(7):b.box(rock,sg*29+j*3.05-9.15,798.4,198.5,1.98,.53,9.1)
b.box(lime,0,790,197,27.6,17.2,18)
portico(0,798.6,197,10,11)
for z,w,d,m,h in [(215,157,33,green,1.3),(216.3,161,34,lime,3.3),(219.6,164,35,cream,1.13)]:
 tapered(m,0,795,z,w,d,h,2,.23)
for j in range(-9,10):b.box(wood,7.5*j,796,214.54,.59,29,.48)
finish(shelter)
for c in (hull,deck,shelter,columns,roof):
 for o in c.objects:
  o['revision']='1.10'
  if c in (columns,shelter,deck):
   mod=o.modifiers.new('Soft stone edge','BEVEL');mod.width=.075/U;mod.segments=2;mod.limit_method='ANGLE'
s['Imperial Terrace']='1.10.0 | Upper deck for Irulan. Lower active berths and flight preserved.'
s.frame_set(1);bpy.context.view_layer.update()
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
