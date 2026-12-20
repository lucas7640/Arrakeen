from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))

C=cos(pi/18);S=sin(pi/18)
def rot(x,y):return C*x-S*y,S*x+C*y
def top(x,y,ns):
 return max([unit(p)[2] for n in ns for o in layer(n).objects if o.type=='MESH' and not o.hide_render for h,p,_,idx in [o.ray_cast(Vector(pos(x,y,9000)),Vector((0,0,-1)))] if h],default=0)
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
def slab(m,x,y,z,w,d,h,ratio=.87,ch=.12,ang=0):
 p=[];C=cos(ang);S=sin(ang)
 for a,Z in [(1,z),(ratio,z+h)]:
  l=w*a/2;k=d*a/2;r=min(l,k)*ch
  p.append([(x+i*C-j*S,y+i*S+j*C,Z) for i,j in [(-l+r,-k),(l-r,-k),(l,-k+r),(l,k-r),(l-r,k),(-l+r,k),(-l,k-r),(-l,-k+r)]])
 b.rings(m,p)
def pipe(m,p,q,r,r2=None):
 a=Vector(p);d=Vector(q)-a;u=d.normalized().orthogonal().normalized();v=d.normalized().cross(u)
 b.rings(m,[[tuple(o+R*(u*cos(tau*i/16)+v*sin(tau*i/16))) for i in range(16)] for o,R in [(a,r),(a+d,r if r2==None else r2)]])

dest=out/'Arrakis_1_4_1_High_Watch.blend'
assert not dest.exists() and Path(D.filepath).name=='Arrakis_1_3_Arcade.blend'
green=D.materials['Palette | 03 Atreides racing green'];gold=D.materials['Basin | Gold inlay']
for o in layer(243).objects:hide(o)
for o in layer(41).objects:
 if not o.name.endswith(('Ivory','Bronze')):continue
 for v in o.data.vertices:
  x,y,z=unit(v.co)
  if hypot(abs(C*x+S*y)-748,C*y-S*x+790)<36 and z>243:v.co.z=243/U
 o.data.update()
wall=group('250 | Curtain bastions')
royal=group('251 | Outer towers and royal port guard')
def gun(c,label,x,y,z,side,f):
 global b
 b=Batch(c,label)
 for m,r,h,l in [(lime,33,-7,10),(green,29,3,5),(gold,30,8,1),(rock,24,9,4),(slate,20,13,6)]:
  b.drum(m,x,y,z+h*f,r*f,l*f,16)
 slab(green,x,y,z+18*f,35*f,32*f,13*f,.66,.38)
 for sign in [-1,1]:
  slab(gold,x+sign*13*f,y,z+18*f,3*f,26*f,9*f)
 def tip(d):return (x,y+side*d*f,z+(25+.22*d)*f)
 for m,a,b1,r,t in [(rock,6,34,8,6),(slate,34,65,5,4),(gold,29,32,7,7),(rock,60,68,5,5),(dark,68,68.4,3.5,3.5)]:pipe(m,tip(a),tip(b1),r*f,t*f)
 b.flush()
for x,a,y1,e,y2,z,side in [(-2270,-2470,-8330,-1150,-8170,110,-1),(3600,1980,-8150,4290,-8360,110,-1),(-2810,-3960,8510,-1930,8240,128,1),(1840,1140,8360,3240,8610,128,1)]:

 y=y1+(y2-y1)*(x-a)/(e-a)
 b=Batch(wall,'Rampart '+str(x))
 slab(earth,x,y,-3,164,159,z+1,.79,.52)
 slab(lime,x,y,z-5,132,132,7,1,.54)
 for r in [-1,1]:
  slab(sand,x+r*38,y+side*58,-1,14,45,z-6,.54)
 b.flush()
for sign in [-1,1]:
 for front in [True,False]:
  x,y=rot(sign*(748 if front else 649),-790 if front else 735)
  z=243 if front else top(x,y,[41,103])
  b=Batch(royal,'Crown')
  b.drum(green,x,y,z-3,34,7,32);b.drum(gold,x,y,z+4,34,1,32);b.flush()
  gun(royal,('Tower ' if front else 'Airside ')+str(sign),x,y,z+6,-1 if front else 1,.88)
for n,(name,x,y,z) in enumerate([('West lookout',-9850,-2010,1233),('North watch',-4930,11440,1234),('Orbital observatory',-6830,9150,1779)]):
 b=Batch(group(str(252+n)+' | '+name),name)
 def foot(i,j,w,d,h):
  floor=min(top(x+i+p*w/2,y+j+q*d/2,[201]) for p in [-1,0,1] for q in [-1,0,1])-12
  slab(earth,x+i,y+j,floor,w*1.13,d*1.13,h-floor,.89,.23)
  slab(lime,x+i,y+j,h-2,w+2,d+2,3,1,.23)
 for i in range(-2,3):
  h=z-abs(i)*[5,9,6][n]
  foot(i*19,0,20,48,h)
  slab(sand,x+i*19,y,h,19.2,46,16,.94)
  b.box(dark,x+i*19,y-22.9,h+7,18,.9,5)
  for r in range(-2,3):
   b.box(earth,x+i*19+r*3.6,y-23.6,h+6,.6,2,7)
   b.box(lamp,x+i*19+r*3.6+1,y-23.45,h+7.4,1.4,.2,.23)
  slab(green,x+i*19,y-2,h+12,19.4,49,1.3,1)
  slab(cream,x+i*19,y,h+16,19.7,47,1,1)
 foot(64,-6,43,44,z-6)
 b.drum(slate,x+64,y-6,z-5,20,.65,40);b.tor(amber,x+64,y-6,z-4.3,16,.7)
 for r in range(8):b.drum(lamp,x+64+18*cos(r*pi/4),y-6+18*sin(r*pi/4),z-4.4,.48,.45)
 if n==2:
  b.drum(lime,x,y,z+10,21,12,40);b.drum(green,x,y,z+22,21,13,48,True)
  b.drum(gold,x,y,z+21,21.4,1,48)
  def lens(t):return (x-t*.57,y-t*.8,z+29+t*.52)
  for m,u,v,r in [(rock,0,32,10),(cream,15,30,11),(gold,29,31,11.4),(dark,32,32.2,9),(slate,32.2,32.4,7)]:pipe(m,lens(u),lens(v),r)
 else:
  slab(lime,x,y,z+17,18,25,9,.89)
  b.drum(green,x,y,z+26,8,5,24,True)
  for i in [-1,1]:
   pipe(wood,(x+i*16,y,z+8),(x+i*16,y,z+37+i*4),.55,.19)
   b.drum(lamp,x+i*16,y,z+37+i*4,.37,.7)
 b.flush()
s.frame_set(1)
note=D.texts['START HERE.txt'];note.from_string('High Watch 1.4 | 250 wall supports, 251 royal guard, 252-254 mountain sites. 243 hidden. Outer crowns flattened in 41.\n'+note.as_string())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
