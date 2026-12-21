from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils import Matrix,Vector
import bmesh
assert Path(D.filepath).stem=='Arrakis_1_7_2_Homecoming'
dest=out/'Arrakis_1_8_0_Crown_and_Harbour.blend'
assert not dest.exists()
folder=out/'Crown18';folder.mkdir(exist_ok=True)
def gid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def retire(*ids):
 for i in ids:
  for o in list(gid(i).objects):
   if o.type=='MESH':hide(o)
def bevel(o,width,n=2):
 m=o.modifiers.new('Dressed arris','BEVEL');m.width=width/U;m.segments=n;m.limit_method='ANGLE';m.harden_normals=True
 return o
def world(o):return np.array([unit(o.matrix_world@v.co) for v in o.data.vertices])
s.frame_set(1)
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
gold=D.materials['Basin | Gold inlay'];green=D.materials['Palette | 03 Atreides racing green']

beacon=D.materials['Basin | Landing • ice'];sunset=D.materials['Basin | Landing • orange'];alloy=D.materials['Basin | Carbon steel']
def base(b,m,x,y,z,w,d,h=16,k=.12,top=.94):
 def lp(z,s):
  return [(x+i*s*w,y+j*s*d,z) for i,j in [(-.5+k,-.5),(.5-k,-.5),(.5,-.5+k),(.5,.5-k),(.5-k,.5),(-.5+k,.5),(-.5,.5-k),(-.5,-.5+k)]]
 b.rings(m,[lp(z,1),lp(z+h,top)])

root=group('320 | CROWN AND HARBOUR   •   1.8')
crown=group('321 | Alia • sanctuary and twin pylons',root)
terrace=group('322 | Alia • great balcony and shade',root)
seal=group('323 | Paul • emerald granite',root)
island=group('324 | Eight equal sides • six arrivals',root)
axis=group('325 | Central concourse • two terminals',root)
quay=group('326 | Guild • three heavy berths',root)
crawlers=group('327 | Refinery • crawler assemblies',root)
rot=pi/18
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
def local(p):return p@np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def turn(c):
 for o in c.objects:
  o.data.transform(Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0))))
  o.data.update()
def skin(b,m,pts,y,depth):
 b.rings(m,[[(x,a,z) for x,z in pts] for a in (y+.5*depth,y-.5*depth)])
def brass(b,x,y,z,w,d,h):
 b.box(gold,x,y,z,w,d,h)
# The survey puts the center of the upper plinth at (1896.75, -361) in the local temple grid.
retire(163,164)
tx=1896.75;ty=-361
b=Batch(crown,'Oracle • great cleft')
def shape(z):
 t=(z-240)/760
 return 108+128*(1-t)**3.05,106+107*(1-t)**3+11*t**5,24+13*t
def cham(x1,x2,y1,y2,k,z):
 return [(tx+x,ty+y,z) for x,y in [(x1+k,y1),(x2-k,y1),(x2,y1+k),(x2,y2-k),(x2-k,y2),(x1+k,y2),(x1,y2-k),(x1,y1+k)]]
def piece(m,fn,levels):b.rings(m,[fn(z) for z in levels])
def pier(z,k):
 w,d,g=shape(z);return cham(*sorted((k*g,k*w)),-d,d,6,z)
for k in (-1,1):
 levels=np.linspace(239.8,1000,107)
 piece(cream,lambda z:pier(z,k),levels)
 # Recessed vertical inner band and thin shadow lines following the taper
 for off,wid,m in [(9,7,gold),(17,9,green)]:
  def band(z):
   w,d,g=shape(z);return cham(*sorted((k*(g+off),k*(g+off+wid))),-d-1.6,-d+.2,.24,z)
  piece(m,band,levels)
 for j in range(3):
  def pilaster(z):
   w,d,g=shape(z);return cham(*sorted((k*(w-.6),k*(w+3.2))),-d*(.66-.18*j),-d*(.66-.18*j)+6,.5,z)
  piece(gold if j==0 else sand,pilaster,levels)
 for z in np.arange(265,989,17):
  w,d,g=shape(z)
  for j in (-.21,.07,.35,.63):b.box(wood,tx+k*(w+.8),ty+j*d,z,2.4,10,3.4)
  b.box(gold,tx+k*g,ty+1,z,2,4,1.5)
 for z in (974,987,997):
  piece(gold if z==997 else green,lambda h:pier(h,k),[z,z+2])
  w,d,g=shape(z)
  b.box(gold,tx+k*(w+g)*.5,ty-d-.9,z,w-g-12,2.4,1.9)
 b.box(green,tx+k*73,ty,1000,56,199,1.4)
# Lowest third of the slot is carved into the wider base. Keep daylight visible above.
def heel(z):
 w,d,g=shape(z);return cham(-g-7,g+7,-d+9,d-9,2,z)
piece(sand,heel,np.linspace(239.8,399,40))
piece(green,heel,[399,406])
b.box(gold,tx,ty,406,65,199,2)
# Lower buttress band and pillared upper windows on the retained temple
for k in (-1,1):
 for j in range(8):
  x=tx+k*(57+j*25)
  b.box(green,x,ty-222,140,13,4,64)
  b.box(gold,x,ty-224.4,142,1.4,1.1,60)
  b.box(lamp,x,ty-224.6,151,4,.77,5)
 for y in (-184,-109,-34,41,116,191):
  base(b,sand,tx+k*254,ty+y,189,32,24,51,.1,.82)
b.flush()
b=Batch(terrace,'Oracle • projecting pulpit')
# A concave soffit swept into both piers and a continuous platform at three quarters height
for sign in (-1,1):
 def rib(t):
  proj=176*(1-cos(t*pi/2));z=655+139*sin(t*pi/2)
  u=tx+sign*64
  return [(u+x,ty-108-proj+y,z+h) for x,y,h in [(-9,0,0),(9,0,0),(9,18,0),(-9,18,0)]]
 b.rings(sand,[rib(t) for t in np.linspace(0,1,38)])
 for j in range(17):
  x=tx+sign*(97+.035*j);y=ty-119-10*j
  b.box(gold,x,y,805,1.5,1.4,3.5)
for z,w,d,h,m in [(790,184,337,6,green),(796,205,350,5,cream),(801,210,354,2,gold),(803,208,353,2,lime)]:
 base(b,m,tx,ty-122,z,w,d,h,.045,1)
b.box(gold,tx,ty-295,805,196,1.2,2.1)
for j in range(-9,10):b.box(gold,tx+j*10,ty-295,805,1,1,3.4)
for k in (-1,1):
 b.box(green,tx+k*24,ty-183,805,3,177,.21)
 b.box(gold,tx+k*92,ty-198,806.7,1,167,1)
 b.box(green,tx+k*41,ty-114,806,4,19,49)
# A separate cantilever stone shade with a slight rake toward the city
for z,m,th in [(843,gold,2),(845,sand,6),(851,green,2)]:
 b.rings(m,[[(tx+x,ty+y,z+(y+224)*.051+h) for x,y in [(-67,-224),(67,-224),(84,-77),(-84,-77)]] for h in (0,th)])
b.box(rock,tx,ty-33,843,87,146,8);b.box(gold,tx,ty-33,851,87,146,2)

b.flush()
turn(crown);turn(terrace)
# A pair of colonnaded courts on the existing 370 by 760 m upper roofs
cloister=group('328 | Alia • courts of the pilgrims',root)
b=Batch(cloister,'Court • high arcades')
def arch(x,y,z,r,h,d):
 # Stepped stone archivolts around a true opening. Piers under both ends.
 for matl,extra,dep in [(lime,5,d),(gold,1.18,d+1)]:
  for k in [-1,1]:
   b.box(matl,x+k*(r+.5*extra),y,z,extra,dep,h)
  for i in range(18):
   a=i*pi/18;c=(i+1)*pi/18
   skin(b,matl,[(x+j*cos(t),z+h+j*sin(t)) for j,t in [(r,a),(r+extra,a),(r+extra,c),(r,c)]],y,dep)
for k in (-1,1):
 x=1896.75+k*665
 base(b,sand,x,-530,91.96,358,744,4,.027,1)
 for u in (-1,1):
  xx=x+u*151
  b.box(green,xx,-530,95.96,41,667,3)
  for y in range(-850,-199,30):
   b.box(lime,xx,y,98.96,34,4.4,19.5)
   b.box(gold,xx,y,116.46,36,5,2)
  b.box(green,xx,-534,118.46,46,665,3.8)
  b.box(gold,xx,-534,122.27,47,667,1)
  b.box(cream,xx,-534,123.26,49,670,1.7)
 for y in (-817,-274):
  base(b,cream,x,y,95.96,260,123,25,.08,.89)
  base(b,green,x,y,120.96,239,111,10,.1,.87)
  base(b,gold,x,y,130.96,211,98,1.6,.05,1)
  for j in range(-3,4):
   arch(x+32*j,y-79,95.96,11,12,9)
  b.box(lime,x,y-78,123.84,228,15,3)
  b.box(green,x,y-77,126.84,232,16,2)
  b.drum(green,x,y,132.56,42,17,48,True)
  b.drum(gold,x,y,149.5,2,6,12)
 for j in range(3):
  y=-676+j*130
  base(b,green,x,y,95.96,169,99,2.4,.15,1)
  base(b,cream,x,y,98.36,162,94,1,.15,1)
  base(b,brown,x,y,99.36,147,82,1,.12,1)
 for j in (-1,1):
  x1=x+j*161
  base(b,sand,x1,-876,95.96,33,38,38,.14,.79)
  b.drum(gold,x1,-876,133.96,15,3)
  b.drum(green,x1,-876,136.96,14,9,28,True)
b.flush();turn(cloister)
# Emerald granite. Object-space mineral bands and mica flecks move with the doors.
granite=mat('Imperial • emerald granite',(.018,.152,.073),0,.08)
nt=granite.node_tree;node=nt.nodes.new;link=nt.links.new
bs=nt.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.29
bs.inputs['Coat Weight'].default_value=.19
bs.inputs['Coat Roughness'].default_value=.25
tex=node('ShaderNodeTexCoord');tex.location=(-1100,220)
def field(scale,detail,h,y):
 n=node('ShaderNodeTexNoise');n.location=(-840,y);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.64;n.inputs['Distortion'].default_value=h
 link(tex.outputs['Object'],n.inputs[0]);return n
def color(n,cols,y):
 r=node('ShaderNodeValToRGB');r.location=(-540,y);r.color_ramp.elements.remove(r.color_ramp.elements[-1])
 for j,(t,c) in enumerate(cols):
  el=r.color_ramp.elements.new(t) if j else r.color_ramp.elements[0];el.position=t;el.color=(*c,1)
 link(n.outputs[0],r.inputs[0]);return r
mineral=field(.35,7,.49,330);mica=field(12,4,.33,-38)
r=color(mineral,[(.24,(.002,.027,.018)),(.384,(.003,.079,.051)),(.463,(.019,.26,.134)),(.51,(.013,.173,.09)),(.598,(.029,.34,.17)),(.628,(.095,.37,.212)),(.652,(.019,.182,.1)),(.76,(.005,.101,.04))],330)
flecks=color(mica,[(.32,(.08,.11,.08)),(.45,(.48,.54,.49)),(.6,(.94,.98,.89)),(.665,(1,.85,.53))],-33)
mix=node('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-190,271);mix.inputs[0].default_value=.76
link(r.outputs[0],mix.inputs[1]);link(flecks.outputs[0],mix.inputs[2]);link(mix.outputs[0],bs.inputs['Base Color'])
bump=node('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.005;bump.location=(-175,-93)
link(mica.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
doors=[]
for o in list(gid(42).objects):
 if o.type!='MESH':continue
 if not o.name.endswith(' | Cedar'):hide(o);continue
 a=local(world(o));print('LEAF',o.name,a.min(0),a.max(0))
 o.data.materials[0]=granite
 # sloping heads, maximum 80 m from finished sill
 for i,v in enumerate(o.data.vertices):
  if a[i,2]>101:v.co.z-=(abs(a[i,0])/20)*1.61/U
 o.data.update();bevel(o,.18,3);o.name=o.name.split(' |')[0]+' | Emerald granite'
 doors.append(o);seal.objects.link(o)
assert len(doors)==2
b=Batch(seal,'The tall doors • surround')
# Face of the hall is at local y = -630. Leave the centre clear and retain both tracks.
for k in (-1,1):
 x=k*22.1
 b.box(rock,x,-631,22,4.15,4,84);b.box(gold,x,-633.4,22,1.25,1,81)
 b.box(green,k*25.7,-633,22,3,6,86)
 for j in range(15):b.box(gold,k*25.6,-636.15,25+j*5.5,2.5,1,.4)
 b.box(lamp,k*20.3,-632.8,23,.4,.5,77)
b.box(rock,0,-631,102,56,5,6);b.box(gold,0,-634,103,55,1,1)
for j in range(-8,9):b.box(amber,j*2.7,-634.2,105,.7,.64,2)
b.flush()
for o in seal.objects:
 if o not in doors:o.data.transform(Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0))))
# Add restrained inlay on the granite face without blocking the original slide animation
for o in doors:
 k=-1 if 'West' in o.name else 1
 b=Batch(seal,'West • edging' if k<0 else 'East • edging')
 for x in (.53,19.34):b.box(gold,k*x,-629.07,22.3,.18,.16,77.85)
 for z in (22.5,23.2,99.6):
  b.box(gold,k*9.94,-629.09,z,19.05,.18,.18)
 skin(b,gold,[(k*2.1,51),(k*3,58),(k*2.1,66),(k*1.2,58)],-629.15,.24)
 before=set(seal.objects);b.flush()
 for line in set(seal.objects)-before:
  line.data.transform(Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0))))
  line.parent=o.parent;line.matrix_parent_inverse=o.parent.matrix_world.inverted()
retire(51,152,174,181)
hide(D.objects['Prior pad stripes'])
cx,cy=5185,-3910;apothem=645;radius=apothem/cos(pi/8)
def poly(r,n=8,theta=pi/8,x=cx,y=cy):return [(x+r*cos(theta+tau*j/n),y+r*sin(theta+tau*j/n)) for j in range(n)]
def disk(b,m,r,z,h):
 b.rings(m,[[(x,y,Z) for x,y in poly(r)] for Z in [z,z+h]])
def band(b,m,r1,r2,z):
 b.rings(m,[[(x,y,z) for x,y in poly(r)] for r in (r1,r2)],False)
def fieldpad(b,x,y,r,z,t=0,major=False):
 b.drum(rock,x,y,.71,r,z-.71,96)
 b.drum(alloy,x,y,z-.16,.885*r,.165,96)
 for rel,w,m in [(.966,.015,cream),(.913,.009,amber),(.724,.012,amber),(.412,.008,lime),(.365,.012,slate)]:
  b.tor(m,x,y,z+.011,r*rel,r*w,128)
 for j in range(32):
  a=t+tau*j/32
  b.box(beacon if j%4==0 else cream,x+.85*r*cos(a),y+.85*r*sin(a),z+.012,.021*r,(.083 if j%4==0 else .031)*r,.032,a)
 for j in (-1,1):
  b.box(gold,x+.18*r*j*cos(t),y+.18*r*j*sin(t),z+.018,.024*r,.39*r,.026,t)
  b.box(amber,x+j*.10*r*cos(t)-.205*r*sin(t),y+j*.10*r*sin(t)+.205*r*cos(t),z+.024,r*.22,r*.025,.024,t-j*.45)
 if major:
  for a in [-1,1]:
   for j in range(-6,7):b.box(lamp,x+201*a,y+29*j,z+.036,4,14,.18)
b=Batch(island,'Octagon • passenger field')
disk(b,slate,radius,.3,.69)
for r,w,m in [(4,10,cream),(22,4,amber),(37,2,cream)]:band(b,m,radius-r,radius-r-w,1)
small=poly(422,6,pi/6)
for i,(x,y) in enumerate(small):
 fieldpad(b,x,y,147,1.64,pi/6+tau*i/6+pi/2)
 sign=1 if y<cy else -1
 b.line(gold,[(x,y+sign*153),(x,cy-sign*54)],4,1.025)
for j in range(8):
 a=j*pi/4
 for d in range(-215,216,43):
  if abs(d)<70 and j%4==0:continue
  b.box(lamp,cx+cos(a)*617-sin(a)*d,cy+sin(a)*617+cos(a)*d,1.022,3,17,.38,a)
b.flush()
# Quay. Move each complete carrier including the animation parent and foot marks.
quayY=-5060
large=[(cx+d,quayY) for d in [-704,0,704]]
b=Batch(quay,'Guild • great landing grounds')
base(b,slate,cx,quayY,.2,2168,904,.74,.048,1)
for i,(x,y) in enumerate(large):
 fieldpad(b,x,y,338,1.74,major=True)
 for d in (-1,1):
  for j in range(6):b.box(cream,x+d*(68+31*j),y+381,.945,18,4,.04)
 for j in range(i+1):b.box(gold,x+21*(j-i*.5),y-385,.95,11,49,.03)
b.flush()
for o in gid(53).objects:
 if o.hide_render:continue
 west=' | 3 |' in o.name
 source=(5185,-3640) if west else (5690,-5060);target=large[0 if west else 2]
 o.data.transform(Matrix.Translation(Vector(pos(*target,0)))@Matrix.Rotation(-pi/2 if west else 0,4,'Z')@Matrix.Translation(-Vector(pos(*source,0))))
 o.data.update()
ship=D.objects['Meridian | Landing controls']
ship.location.x=pos(cx,0,0)[0]
# Compress only the Guild carrier's inherited descent to fit the four-minute scene.
ad=ship.animation_data
for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
 assert fc.data_path=='location' and fc.array_index==2
 for key in fc.keyframe_points:key.co.x=1+(key.co.x-1)*.8
 fc.update()

for o in gid(99).objects:o.location.x+=505/U
# Replace redundant central road stubs with a single freight link. Leave public roads in place.
for o in gid(205).objects:
 if o.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(o.data)
 gone=[v for v in bm.verts if unit(o.matrix_world@v.co)[0]>4150 and unit(o.matrix_world@v.co)[1]<-4400]
 bmesh.ops.delete(bm,geom=gone,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
b=Batch(axis,'Transit • central walk')
b.box(brown,cx,cy,.275,2350,102,.79)
for d,w,m in [(0,72,lime),(0,37,brown),(0,7,amber),(-42,2,cream),(42,2,cream)]:
 b.box(m,cx,cy+d,1.08,2350,w,.021+(96-w)*.0009)
for sign in [-1,1]:
 for j in range(-31,32):
  x=cx+34*j
  if abs(j)<2:continue
  b.box(rock,x,cy+41*sign,1.15,2.8,2.8,8.4)
  b.box(lamp,x,cy+41*sign,9.55,3.3,3.3,2.6)
 for k in [-1,1]:
  x=cx+sign*893;y=cy+k*157
  base(b,earth,x,y,.3,320,176,30,.12,.92)
  base(b,sand,x,y,30.3,301,163,11,.12,.86)
  b.box(green,x,y,41.3,214,104,4)
  for j in range(-6,7):
   b.box(dark,x+20*j,y-k*84,.65,12,8,19)
   b.box(amber,x+20*j,y-k*90,19.3,15,23,1.1)
  for j in range(-3,4):b.box(lime,x+29*j,y,45.3,17,92,3)
 # Twin passenger halls and arrival porches
 for k in [-1,1]:
  x=cx+sign*725
  b.box(lime,x,cy+sign*0+k*35,1.21,74,7,24)
  for i in range(-3,4):b.box(green,x+10*i,cy+k*35,25.21,7.4,8,6.5)
 b.box(lime,x,cy,31.71,87,95,4.8)
 b.box(gold,x,cy,36.51,84,88,1.3)
for x in (4104,6266):
 b.box(brown,x,-4498,.34,55,1182,.65)
 b.box(amber,x,-4517,.99,4,1136,.04)
b.box(road,3965,cy,.19,295,33,.24)
b.box(brown,3991,cy,.43,66,34,.29)
b.box(lime,4015,cy,.72,28,39,.37)
b.box(road,3980,-4518,.34,251,31,.25)
b.box(brown,cx,-4610,.33,2170,74,.68)
b.box(gold,cx,-4610,1.012,2168,4,.03)
for j in range(-10,11):
 b.box(lime,cx+j*30,-4582,1.023,15,17,5.3)
for x in (5185-352,5185+352):
 b.box(brown,x,-5032,.94,21,784,.07)
 b.box(amber,x,-5032,1.01,3,784,.02)
b.flush()
for o in gid(53).objects:
 if 'Basalt' in o.name:print('Guild',o.name,world(o).mean(0))
print('Port',poly(radius),small,large)
s.frame_set(1)
# Connect the eastern terminus to a depot and add shelter to the approach walks.
b=Batch(axis,'Gates • customs depot')
for k in (-1,1):
 for j in range(3):
  x=cx+k*(681+j*149)
  base(b,earth,x,-3385,.26,132,154,32,.13,.91)
  base(b,lime,x,-3385,32.26,127,141,5,.1,.98)
  for i in [-1,0,1]:
   b.box(wood,x+32*i,-3458,1,23,9,19)
   b.box(gold,x+32*i,-3465,20,26,18,1)
   b.box(slate,x+32*i,-3385,37.26,22,108,3)
 for j in range(24):
  x=cx+k*(222+37*j)
  b.box(sand,x,cy-32,1.25,4,5,9)
  b.box(sand,x,cy+32,1.25,4,5,9)
  for t in (-1,1):
   b.box(amber,x+8*k,cy+28*t,10.25,26,18,1)
b.flush()
# The terminal, both docked vessels, all pads and the animated Guild carrier can be moved as a unit.
hub=obj(root,'Harbour | All nine berths');hub.location=pos(cx,cy,0);hub.empty_display_size=35
bpy.context.view_layer.update()
lst=[ship,D.objects['Move | garrison courtyard']]
for c in [island,axis,quay]+[gid(i) for i in (52,53,99,118,153,154)]:
 lst.extend(o for o in c.objects if o.type=='MESH' and not o.hide_render and o.parent is None)
for o in lst:
 o.parent=hub;o.matrix_parent_inverse=hub.matrix_world.inverted()
s.frame_set(1)
# Both collectors use the existing transforms and share one mesh per finish.
for j in (230,231):retire(j)
b=Batch(crawlers,'Sand barge • six track')
oxide=D.materials['Basin | Spice copper'] if 'Basin | Spice copper' in D.materials else earth
# hull sections are chamfered loops in plan
def section(z,w,y0,y1,g):
 return [(x,y,z) for x,y in [(-w/2+g,y0),(w/2-g,y0),(w/2,y0+g),(w/2,y1-g),(w/2-g,y1),(-w/2+g,y1),(-w/2,y1-g),(-w/2,y0+g)]]
def slab(m,rows):b.rings(m,[section(*q) for q in rows])
slab(alloy,[(3.1,22,-32,33,3),(7,29,-37,36,4),(11,32,-37,37,3)])
slab(oxide,[(10,36,-36,37,2),(12.5,35,-36,37,3),(15,34,-34,36,3)])
slab(earth,[(14.8,34,-34,36,3),(20.7,30,-29,34,3),(22.4,26,-21,32,2)])
# armored raised command bridge, dark wraparound glazing
slab(rock,[(20.6,26,-29.5,-13,2),(24,24,-25,-11,2.4)])
slab(slate,[(24,25,-25.3,-10,1.7),(26.2,23,-24.2,-9,2)])
slab(amber,[(26.2,25,-24.9,-9,2),(27,24,-24.2,-9,2)])
for j in range(-6,7):
 b.box(alloy,j*1.51,-25.34,23.88,.15,1.9,2.42)
 b.box(lamp,j*1.51,-25.42,24.35,.8,.06,.18)
# exposed ore beds with protective ribs
for y in (-1,18):
 base(b,alloy,0,y,22.15,23,17,2,.07,.95)
 base(b,oxide,0,y,24.15,20,14,1.2,.06,.91)
 for j in range(-4,5):b.box(rock,0,y+j*1.37,25.22,19,.51,.55)
 for sign in (-1,1):b.box(amber,sign*10,y,24.2,.56,13,.43)
def axle(m,x,y,z,r,l):
 b.rings(m,[[(X,y+r*cos(j*tau/20),z+r*sin(j*tau/20)) for j in range(20)] for X in [x-l/2,x+l/2]])
for k in (-1,1):
 for j in (-24,0,24):
  # Pairs of cast side plates and stepped track shoes.
  def track(m,d,w,outline):
   b.rings(m,[[(x,j+a,h) for a,h in outline] for x in (k*d-w/2,k*d+w/2)])
  track(rock,15.8,7.3,[(-8,.11),(7.6,.11),(10.7,2.7),(10.7,6.5),(8,8.6),(-8,8.6),(-10.7,6.5),(-10.7,2.7)])
  track(slate,19.48,.16,[(-7,1),(7,1),(9,3),(9,5.9),(7,7.6),(-7,7.6),(-9,5.9),(-9,3)])
  for z in (0,8.5):
   for t in range(-7,8):b.box(alloy,k*15.82,j+t*1.11,z,7.67,.88,.43)
  for a in (-1,1):
   for z in np.arange(1.1,7.9,1.05):b.box(alloy,k*15.82,j+a*(10.7-max(0,abs(z-4.5)-1.8)*.99),z,7.78,.54,.67)
  for y in (-6.6,-2.2,2.2,6.6):
   axle(alloy,k*19.73,j+y,4.15,2.13,.47)
   axle(oxide,k*20,j+y,4.15,1.43,.16)
   axle(rock,k*20.12,j+y,4.15,.75,.18)
  base(b,oxide,k*16,j,9.3,8.35,22,2.5,.11,.85)
  b.box(amber,k*20,j,10,1,15,.39)
  for t in range(-4,5):b.box(slate,k*17.64,j+t*2,12,1.6,.51,3.3)
  b.box(rock,k*16.4,j,15,2,18,3)
  for t in range(-4,5):b.box(brown,k*17.6,j+t*1.8,15.1,.55,.41,2.85)
  b.box(sand,k*15.7,j,18.1,3.7,19,.38)
  for t in (-8,0,8):b.box(gold,k*17.44,j+t,18.48,.17,.2,1.37)
  b.box(gold,k*17.44,j,19.8,.16,16,.14)
 for y in (-12,12):
  b.box(rock,k*13,y,4,3,2,14)
 for y in (26,31):
  for z,r,h,m in [(19,1.47,5,alloy),(24,1.7,1,oxide),(25,1.25,.35,rock)]:
   b.drum(m,k*12,y,z,r,h)
 for y in (-18,18):b.drum(amber,k*9,y,21.8,1.2,1.2)
 b.box(rock,k*11,-35.5,12,7,2,3)
 for j in range(-2,3):b.box(lamp,k*11+j*.96,-36.63,13,.71,.42,.65)
 b.box(sunset,k*14,35.2,13,1.8,2,.4)
b.box(rock,0,-36.5,5,24,5,6)
for j in range(-12,13):
 b.box(oxide,j*.91,-39.08,3.2,.56,.75,7.8)
 b.box(alloy,j*.91,-39.55,2,.54,1.33,1.72)
b.box(amber,0,-39.37,10,24,.7,.94)
b.flush()
for o in list(crawlers.objects):
 o.data.transform(Matrix.Translation(-Vector(pos(0,0,0))));o.parent=D.objects['Collector • inbound control']
 bevel(o,.054,2)
 other=o.copy();crawlers.objects.link(other);other.parent=D.objects['Collector • waiting control']
# Match the existing moving chart to the actual port. Retain the orange shared path.
if not (folder/'Arrakeen.png').exists():
 a=np.load(out/'Homecoming17'/'tracks.npz')['p']
 route=a[2:,:2833,:].mean(0);route[:2401]=a[0,:2401]
 exec((out/'chart18.py').read_text(encoding='utf-8-sig'),{'__file__':__file__,'positions':route})
chart=D.images.load(str(folder/'Arrakeen.png'));chart.name='Crown • passenger docks';chart.pack()
next(n for n in D.materials['Atlas • position and heading'].node_tree.nodes if n.type=='TEX_IMAGE').image=chart
s.frame_set(1)
D.texts['START HERE.txt'].from_string("""CROWN AND HARBOUR 1.8
320 holds the new architecture. 321 and 322 replace the upper needle study. 323 shares the original two animated tracks. 324–326 organize six small landings and three Guild berths. The sealed northern entrance is in 308.
Homecoming timing and aircraft path retained. Open camera markers for the original cut. Earlier checkpoint notes follow.
"""+D.texts['START HERE.txt'].as_string())
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
