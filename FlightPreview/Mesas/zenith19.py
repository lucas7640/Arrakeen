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

assert Path(D.filepath).stem=='Arrakis_1_8_0_Crown_and_Harbour'
dest=out/'Arrakis_1_9_0_Zenith_600m.blend' if '--release' in sys.argv else out/'Zenith19'/'fit.blend'
assert not dest.exists() or dest.stem=='fit'
folder=out/'Zenith19'
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
gold=D.materials['Basin | Gold inlay'];green=D.materials['Palette | 03 Atreides racing green']

beacon=D.materials['Basin | Landing • ice'];sunset=D.materials['Basin | Landing • orange'];alloy=D.materials['Basin | Carbon steel']
def base(b,m,x,y,z,w,d,h=16,k=.12,top=.94):
 def lp(z,s):
  return [(x+i*s*w,y+j*s*d,z) for i,j in [(-.5+k,-.5),(.5-k,-.5),(.5,-.5+k),(.5,.5-k),(.5-k,.5),(-.5+k,.5),(-.5,.5-k),(-.5,-.5+k)]]
 b.rings(m,[lp(z,1),lp(z+h,top)])

def turn(c):
 for o in c.objects:
  o.data.transform(Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0))))
  o.data.update()

# Share a fixed point on the rear wall with the existing approach.
root=group('330 | ZENITH   •   600 m')
terr=group('331 | Royal balcony • twin berths',root)
roof=group('332 | Keep • stair towers and roof access',root)
housing=group('333 | Palace neighbourhoods',root)
routes=group('334 | Palace and pilgrim streets',root)
moat=group('335 | Shaded court • moat and bridges',root)
shade=group('336 | Shaded court • canopy and screens',root)
def height(j):return max(pts(o)[:,2].max() for o in gid(j).objects if o.type=='MESH' and not o.hide_render)
orig=height(321);k=600/orig;dy=1000*(1-k)
def ys(y):return dy+y*k
print('Factor',k, 'anchor drift at centre',dy)
anchor=obj(root,'Palaces • rear wall datum')
origin=Vector(pos(*orient(0,1000,0)))
anchor.location=origin
anchor['source height m']=orig;anchor['scale factor']=k
anchor.empty_display_size=50
ids=[41,42,43,44,46,47,48,101,102,103,105,165,229,251,321,322,323,328]
def members():
 return {o for i in ids for o in gid(i).objects if not o.hide_render}
rng=np.random.default_rng(190)
def readattr(d,name):
 a=np.empty(3*len(d.vertices),np.float32)
 if name=='position':d.vertices.foreach_get('co',a)
 else:d.attributes[name].data.foreach_get('vector',a)
 return a.reshape((-1,3))
def pointdata(n,v,r,scale):
 d=D.meshes.new(n);d.vertices.add(len(v));d.vertices.foreach_set('co',np.asarray(v,np.float32).ravel())
 for name,data in [('Rotation',r),('Scale',scale)]:
  attr=d.attributes.new(name,'FLOAT_VECTOR','POINT')
  attr.data.foreach_set('vector',np.asarray(data,np.float32).ravel())
 d.update();return d
# Keep people full sized. Thin the old crowd across groups, preserving the gaps between sections.
from collections import defaultdict
bins=defaultdict(list);total=0
for o in gid(102).objects:
 d=o.data;a=loc(pts(o))*k;take=[]
 for i in rng.permutation(len(a)):
  x,y,z=a[i];ix,iy=floor(x/.65),floor(y/.65)
  if rng.random()>.54:continue
  if any((x-u)**2+(y-v)**2<.65**2 for xx in range(ix-1,ix+2) for yy in range(iy-1,iy+2) for u,v in bins.get((xx,yy),())):continue
  bins[ix,iy].append((x,y));take.append(i)
 total+=len(take)
 o.data=pointdata(o.name+' • 600',readattr(d,'position')[take],readattr(d,'Rotation')[take],readattr(d,'Scale')[take]/k)
gid(102)['Standing figures']=total
print('Pilgrims',total)
del bins
for o in gid(46).objects:
 a=loc(pts(o));ii=np.where(a[:,1]>-780)[0]
 if not len(ii):continue
 assert len(ii)%10==0
 v=a[ii].reshape((-1,10,3));p=v.mean(1,keepdims=True);p[:,:,2]=10.41
 a[ii]=(p+(v-p)/k).reshape((-1,3))
 M=np.array(o.matrix_world.inverted())
 arr=((a@rt.T/U+[X,Y,0])@M[:3,:3].T+M[:3,3])
 o.data.vertices.foreach_set('co',arr.astype('f').ravel());o.data.update()
for o in members()|{D.objects['Keep door axis']}:
 if not o.parent:
  assert not o.animation_data,(o.name,'animated')
  o.parent=anchor;o.matrix_parent_inverse=Matrix.Translation(-origin)
anchor.scale=(k,)*3
s.frame_set(1);bpy.context.view_layer.update()
print('tower and high keep',height(321),height(229))
assert abs(height(321)-600)<.002
# Retire the grounded apron and old parking marks. Keep both landing disks at their actual height.
for o in gid(211).objects:hide(o)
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


# A cantilevered stone loggia sprouting from the back wall. Leave open air below the outer lip.
b=Batch(terr,'Royal • flight balcony')
b.rings(lime,[rect(0,1037,12,152,78,12),rect(0,1045,18.5,180,101,14)])
for z,w,d,h,m in [(18.5,180,101,1.6,green),(20.1,181,102,.48,gold),(20.58,183,103,1.6,lime),(22.18,182,102,.71,slate)]:
 tapered(m,0,1045,z,w,d,h,14,0)
# Structural ribs sweep below both berths to the rear wall.
for x in [-73,-54,-30,-11,11,30,54,73]:
 def cut(xx):return [(xx,y,z) for y,z in [(997,.5),(1010,.5),(1064,11),(1085,17.7),(997,17.7)]]
 b.rings(green,[cut(x-3.25),cut(x+3.25)])
for sign in (-1,1):
 # Climbing elevator shafts tie the platform into the roof.
 x=sign*69
 tapered(lime,x,999,0,32,30,94,4,1.6)
 for j in (-1,0,1):b.box(green,x+j*6,1012.8,27,3.3,3,62)
 for z in [40,64,88]:
  for j in (-1,1):b.box(gold,x+j*9.1,1013,z,2,2,.57)
 tapered(green,x,999,92,32,31,2,4,.5)
 portico(x,1013.6,22.91,9,11,1)
 lantern(x,999,94,22,34)
 portico(x,988,94,5.4,7,-1)
 b.box(cream,x,982,92.8,9,12,1.2)
 for j in range(5):b.box(lime,x,974.7+.48*j,93.17,9,.49,.17*(j+1))
 # Edges and approach lights kept away from both wing envelopes.
 for x1 in [86,89]:
  b.box(green,sign*x1,1046,22.9,.64,68,1.28)
  b.box(gold,sign*x1,1046,24.18,.68,68,.13)
 for j in range(8):
  b.box(lime,sign*87.5,1014+j*9,22.88,4,2.25,1.92)
  b.box(beacon,sign*87.5,1014+j*9,24.8,2.25,.75,.11)
 for j in range(7):
  b.box(cream,sign*(13+j*5.9),1008,22.89,1.1,1.3,10.3)
  b.box(gold,sign*(13+j*5.9),1008,32.21,1.45,1.7,.79)
 b.box(green,sign*32,1005,33,43,12,1.07)
 b.box(gold,sign*32,1011,33.49,43.2,.27,.46)
 b.box(lime,sign*32,1005,34.07,44,13,.69)
 for x2 in [9,41,48]:
  b.box(gold,sign*x2,1017,22.923,.34,16,.026)
 b.line(cream,[(sign*5,1004),(sign*5,1015),(sign*23.5,1028),(sign*23.5,1034)],.61,22.936)
 for i in range(4):
  x2=sign*(23.5+i*12.5)
  b.box(gold,x2,1090,22.934,9,.3,.05)
  b.box(beacon,x2,1091,22.934,1.35,.54,.07)
portico(0,1000.1,22.91,16,14)
b.box(green,0,1006,37.1,24,15,1.58)
b.box(gold,0,1013.5,37.21,24.1,.24,.51)
for sign in [-1,1]:
 b.box(green,sign*10.35,1010,22.88,2,2.3,14.22)
 for i in range(3):
  b.box(gold,sign*10.35,1010,35.4+i*.55,2.36+.2*i,2.66+.2*i,.27)
# High rear parapet rhythm, following the existing 62 m and 93 m terraces.
for sign in (-1,1):
 for j in range(8):
  x=sign*(116+j*48)
  tapered(lime,x,999,0,15,14,61.7,2,2)
  b.box(green,x,1004.7,9,5,3.2,52.75)
  b.box(gold,x,1006.3,59,5.1,.42,.64)
 for j in range(28):
  x=sign*(15+j*14.5)
  b.box(green,x,988,61.62,5.1,10,28)
  b.box(gold,x,993,86,5.3,.64,1)
 b.box(lime,sign*245,1000,61.35,489,3,1.28)
 b.box(green,sign*260,1000,58,335,2,2.8)

# Deep inset windows and projecting lintels above the return gallery.
for a in [-1,1]:
 for i in range(1,7):
  x=a*(i*7.4+1.45)
  b.box(rock,x,1000.4,42,4.15,1.1,11.5)
  b.box(wood,x,1001.06,42,.4,.4,11.5)
  b.box(lime,x,1001.2,41.35,5.27,2.54,.69)
  b.box(green,x,1001.21,53.5,5.73,3.4,1.45)
  b.box(gold,x,1002.86,53.9,5.6,.23,.27)
  b.box(lamp,x,1001.35,43.31,1.07,.15,.27)
 for x in [15,49]:
  b.box(lamp,a*x,1006,32.72,1.7,7,.29)
 for j in range(5):
  x=a*(15+j*9)
  b.box(gold,x,1015,22.925,7,.26,.03)
finish(terr)
# Access towers with a repeated architectural language, sized by the terrace.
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
 # Low ventilated gallery on each side of the upper tier
 for j in range(11):
  x=sign*(135+5.6*j)
  for f in (-1,1):b.box(lime,x,ys(825)+f*5,z-.15,.94,1,7.7)
 b.box(green,sign*163,ys(825),z+7.5,62,15,1.08)
 b.box(gold,sign*163,ys(825),z+8.58,62,15,.28)
 b.box(awn,sign*163,ys(825),z+8.86,60.4,13.8,.34)

# North face, occupied loggias below the high keep. Each rib follows the slope of the room behind it.
def rib(m,x,sections,w,d):
 b.rings(m,[[(x-w/2,y-d,z),(x+w/2,y-d,z),(x+w/2,y,z),(x-w/2,y,z)] for z,y in sections])
for h in [-1,1]:
 for j in range(4):
  x=h*(49+j*14)
  rib(green,x,[(93.12,853),(145,825),(154,825),(192,788),(209,785),(254,737)],8,14)
  rib(gold,x,[(93.16,853.4),(145,825.4),(154,825.4),(192,788.4),(209,785.4),(254,737.4)],.9,1.2)
 for j in range(7):
  x=h*(112+j*13)
  rib(rock,x,[(108,839.5),(135,823.75)],5.3,3.5)
  rib(wood,x,[(108,840),(135,824.25)],.88,1.8)
  b.box(lime,x,840,107.4,7.8,4.5,1.3)
 for j in range(5):
  x=h*(112+j*12)
  rib(green,x,[(162,806.6),(184,787.2)],5,3)
  b.box(gold,x,806.5,161.7,6.6,5,.58)
# A stepped vestibule faces the flight deck, with shaded balconies on all three tiers.
for v,y,w,t in [(93.16,847,78,23),(154.17,813,65,17),(210.2,771,52,12)]:
 b.box(lime,0,y-10,v,w,33,t)
 b.box(green,0,y+6.6,v,w*.88,1.8,t)
 portico(0,y+7.5,v,min(15,w*.28),t*.8)
 for a in [-1,1]:
  for j in range(4):
   x=a*w*(.20+.071*j)
   b.box(cream,x,y+12,v,1.78,2,t)
   b.box(gold,x,y+12,v+t-2.5,2.3,2.6,1.46)
 b.box(green,0,y+6,v+t,w+4,21,1.86)
 b.box(gold,0,y+6,v+t+1.85,w+4.3,21.3,.6)
 b.box(lime,0,y+6,v+t+2.44,w+5,22,1.1)
 if v>100:
  b.box(lime,0,y+4,v-2.45,w+5,32,2.46)
  b.box(green,0,y+19,v,w+5,1,1.5)
  for j in range(-3,4):b.box(gold,j*7,y+19,v,1.1,1.15,1.68)
b.box(sand,0,912,93.16,22,118,.21)
for h in [-1,1]:
 b.box(gold,h*8.6,912,93.37,.37,118,.07)
 b.box(sand,h*22,ys(944),93.16,44,11,.19)
 for j in range(6):
  b.box(green,h*13.5,860+12*j,93.16,2,2,3.6)
  b.box(lamp,h*13.5,860+12*j,96.76,1.8,1.8,.32)
finish(roof)


# Octagonal upper water court. The water surface is one unbroken ribbon below both bridges.
cx,cy,z=0,ys(420),443*k
water=mat('Cistern • deep turquoise',(.025,.34,.315),.28,.29)
bs=water.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.19
nt=water.node_tree
tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=2.32;tex.inputs['Detail'].default_value=3.4
vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(1.3,3.36,1)
nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],vec.inputs[0])
nt.links.new(vec.outputs[0],tex.inputs[0])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.032
nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
bs.inputs['Metallic'].default_value=.47;bs.inputs['Roughness'].default_value=.117
bs.inputs['Emission Strength'].default_value=.16
def loop(a,h):return rect(0,cy,z+h,154+2*a,71+2*a,19+.45*a)
def band(m,inner,outer,h,t):
 for j in range(8):
  a=loop(outer,h);b0=loop(inner,h);l=(j+1)%8
  p=[a[j],a[l],b0[l],b0[j]];b.rings(m,[p,[(x,y,zz+t) for x,y,zz in p]])
b=Batch(moat,'Cistern • summit')
tapered(lime,0,cy,z-.5,221,131,.82,38,0)
tapered(cream,0,cy,z+.32,154,71,1.68,19,0)
tapered(sand,0,cy,z+2,149,66,.21,18,0)
band(rock,0,13,.32,1.15)
band(water,.25,12.75,1.47,.16)
for a in [0,12]:
 band(lime,a-.6,a+1,1.46,.77)
 band(gold,a-.25,a+.66,2.23,.08)
band(cream,13,20,.32,1.69);band(green,18,19,2.01,.13)
for sign in (-1,1):
 x=sign*83.5
 b.box(lime,x,cy,z+1.97,18.4,7.8,.52)
 for a in (-1,1):
  b.box(green,x,cy+a*3.65,z+2.49,17,.37,.84)
  b.box(gold,x,cy+a*3.65,z+3.33,17,.44,.11)
  for j in range(6):b.box(lime,x+sign*(j-2.5)*3.2,cy+a*3.65,z+2.46,.55,.51,1.13)
 # Roof access, on the short axis outside the water and its shade
 stairhouse(sign*103.2,cy,z+.32,11,16,7,-1)
 b.box(lime,sign*94,cy,z+.31,8,8,2.12)
 b.box(gold,sign*97.65,cy,z+2.4,.3,6.5,4.67)
 b.box(green,sign*97.4,cy,z+2.4,.24,5.86,4.4)
 for j in (-1,1):
  b.box(wood,sign*97.25,cy+j*1.23,z+2.4,.16,2.34,4.03)
  b.box(gold,sign*97.12,cy+j*.24,z+2.4,.1,.07,4.03)
  b.box(lamp,sign*97.34,cy+j*3.55,z+3.36,.26,.24,2.37)
 # Inside, two compact pavilion towers and a shared court.
 lantern(sign*53,cy,z+2.21,14,19)
 portico(sign*53,cy-7,z+2.21,4.3,5.6,-1)
 for j in (-1,1):b.box(gold,sign*35,cy+j*3,z+2.22,76,.22,.05)
tapered(lime,0,cy,z+2.21,50,30,1.34,8,1)
for a in (-1,1):
 for j in range(-3,4):b.box(cream,j*6,cy+a*10,z+3.55,1.16,1.16,8.58)
 for j in range(6):b.box(lime,0,cy+a*(16.8-.42*j),z+2.21,20,4.2-.48*j,.22*(j+1))
tapered(green,0,cy,z+12.1,50,31,2.4,8,2.4)
tapered(gold,0,cy,z+14.5,45,26,.45,7,.25)
b.drum(green,0,cy,z+14.96,12.6,6.92,40,True)
b.drum(gold,0,cy,z+21.72,.48,2.2,14)
finish(moat)
# Green eaves, colonnades and staggered low sun baffles.
b=Batch(shade,'Cistern • shade')
for ext in (-2.2,15.4):
 v=loop(ext,2)
 for a,c in zip(v,v[1:]+v[:1]):
  count=max(2,round(dist(a,c)/8))
  if abs(a[0]-c[0])<.1 and count%2==0:count+=1
  for j in range(count):
   x,y,_=np.array(a)+(np.array(c)-a)*j/count
   if abs(y-cy)<4.5:continue
   b.box(cream,x,y,z+1.94,.87,.87,7.94)
   for h in [2.22,9.22]:
    b.box(gold,x,y,z+h,1.34,1.34,.47)
# Outer screens extend down on the southeast, where the setting sun enters.
v=loop(15.9,2)
for i in [0,1,2,3,7]:
 a,c=v[i],v[(i+1)%8]
 if i==2:
  beam(green,a,(a[0],cy-4,a[2]),.38,7.91)
  beam(green,(c[0],cy+4,c[2]),c,.38,7.91)
  b.box(gold,a[0],cy,z+7.2,.84,8.13,2.72)
 else:beam(green,a,c,.38,7.91)
 count=int(dist(a,c)/2.5)
 for j in range(count):
  x,y,_=np.array(a)+(np.array(c)-a)*j/count
  if i!=2 or abs(y-cy)>=4:b.box(gold,x,y,z+2,.25,.5,7.76)
for m,lo,hi,h,t in [(green,-5,18.5,9.8,.82),(gold,-5.1,18.6,10.62,.21),(green,-4.8,18.3,10.83,.52),(awn,-3.3,16.8,11.35,.24),(green,5.7,7.3,11.6,.52),(gold,6,7,12.12,.15)]:
 band(m,lo,hi,h,t)
for i in range(8):
 a,c=loop(-4.7,11.59),loop(18.1,11.59);j=(i+1)%8
 n=max(2,round(dist(a[i],a[j])/8))
 for t in np.arange(n)/n:beam(green,np.array(a[i])*(1-t)+np.array(a[j])*t,np.array(c[i])*(1-t)+np.array(c[j])*t,.44,.27)

# Shallow ceiling beams and shaded soffits over the ring.
for e in (-2.21,15.41,.55,12.45):
 v=loop(e,9.11)
 for a,c in zip(v,v[1:]+v[:1]):
  beam(wood,a,c,1.45,.72)
  if e>0 and e<14:beam(gold,a,c,.54,.076)
for i in range(8):
 a,c=loop(-2.4,9.24),loop(15.6,9.24);j=(i+1)%8
 n=max(2,round(dist(a[i],a[j])/8))
 for f in np.arange(n)/n:
  r1,r2=np.array(a[i])*(1-f)+np.array(a[j])*f,np.array(c[i])*(1-f)+np.array(c[j])*f
  beam(wood,r1,r2,.47,.57)
  if f>0:
   x,y,h=r1*.92+r2*.08
   b.drum(gold,x,y,h-.23,.42,.29,12);b.drum(lamp,x,y,h-.44,.31,.25,12)
# Bond the two crossings to the inner and outer paving with shallow step nosings.
for a in (-1,1):
 for j in range(3):
  b.box(lime,a*(73.35+.31*j),cy,z+2.2,.33,7.38,.10*(j+1))
  b.box(lime,a*(90.3+.31*j),cy,z+2.008,.33,7.4,.15*(j+1))
finish(shade)


# Rejoin the two ceremonial routes to the new ends of the stairs. Keep existing streets outside the old footprint.
q=json.loads((out/'Crown/layout.json').read_text())
def street(i):
 path,w=q['roads'][i]
 return loc(np.c_[path,np.zeros(len(path))])[:,:2]
# The drawn spline in the old file predates a 76.75 m centering correction. Read the final road edge.
sv=loc(pts(next(o for o in gid(161).objects if o.name.endswith('Umber paving'))))
edge=sv[(abs(sv[:,0])<220)&(abs(sv[:,1]+1067.2)<.02),:2]
assert len(edge)==2
h1=edge.mean(axis=0);h2=street(0)[-1];print('Old street heads',h1,h2)
def curve(a,b,n=72):
 return np.array([(a[0]+(b[0]-a[0])*ease(t),a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,n)])
avenue=curve(h1,[0,ys(-1067)+1])
pilgrim=curve(h2,[1896.75*k,ys(-2467)+.1])
b=Batch(routes,'Court • approaches')
for a,w in [(avenue,56),(pilgrim,49)]:
 b.line(brown,a,w,.0575)
 b.line(road,a,w*.84,.0625)
 b.line(cream,a,w*.36,.0675)
 b.line(guide,a,w*.08,.0725)
 normals=np.gradient(a,axis=0);normals=normals[:,[1,0]]*[-1,1];normals/=np.linalg.norm(normals,axis=1)[:,None]
 for j in [-1,1]:

  for z0,n0 in zip(a[4:-4:4],normals[4:-4:4]):
   u,v=z0+j*n0*(w*.5-1.1)
   b.drum(lime,u,v,0,.94,1.21,10)
   b.drum(lamp,u,v,1.21,.78,.27,10)
small=[]
for i in [8,10,12,14,16]:
 small.append(np.array([street(i)[0],street(i+1)[0]]))
# Open perimeter walks with gently turning corners link the old and new frontages.
small.extend([np.array(a) for a in [
 [(-536,1000),(-536,-247),(-508,-278),(-50,-278),(61,-278),(734,-278),(793,-327),(793,-882),(856,-939),(1086,-939)],
 [(1190,-939),(1415,-939),(1510,-844),(1510,-362),(1600,-279),(1760,-279),(1800,-234),(1800,980)],
 [(2150,988),(2150,365),(2284,157),(2284,-1000)],
 [(2888,0),(2304,0),(2150,25),(1800,25)],
 [(2890,-642),(2255,-642),(1980,-585),(1510,-585)],
 [(-802,-829),(-535,-829),(87,-719),(460,-719),(793,-665)],
 [(478,-278),(478,-718),(526,-981)] ]])
for j,p in enumerate(small):
 b.line(brown,p,14,.032+j*.0005)
 b.line(road,p,10.8,.041+j*.0005)
finish(routes)
def test_dist(xy,path,r):
 near=np.zeros(len(xy),bool)
 for a,b0 in zip(path,path[1:]):
  delta=b0-a;t=np.clip(((xy-a)*delta).sum(1)/max(.0001,delta@delta),0,1)
  near|=((xy-a-t[:,None]*delta)**2).sum(1)<r*r
 return near
# Re-use the unscaled courtyard kit in the strips of land vacated by the smaller complexes.
def empty(xy):
 x,y=xy.T
 return ((x>805)&(x<1460)&(y>-884)&(y<-124))|((abs(x-1896.75*k)<89)&(y>-1111)&(y<-810))|test_dist(xy,pilgrim,58)|test_dist(xy,avenue,62)
adj=[];count=0
for i in [111,112]:
 for o in gid(i).objects:
  xy=loc(pts(o))[:,:2]
  idx=np.where((xy[:,0]>-1150)&(xy[:,0]<3020)&(xy[:,1]>-2540)&(xy[:,1]<1250))[0]
  keep=np.ones(len(xy),bool);keep[idx]=~empty(xy[idx])
  if not keep.all():
   d=o.data;count+=(~keep).sum();o.data=pointdata(o.name+' • approach',*[readattr(d,n)[keep] for n in ['position','Rotation','Scale']])
  adj.extend(xy[idx[keep[idx]]])
print('Cleared plots for walks',count)
sites=[]
# Follow the soft curves of the boundary streets, with secondary lanes dividing groups of houses.
for row in range(60):
 y0=-2036+row*49.5+7*sin(row*.53)
 for col in range(81):
  x=-1010+col*48.4+15*sin(y0/154.)+5*cos(.7*col)+(row//4%2)*8.5
  y=y0+11*sin(x/168.)+4*cos(x/64.)
  if not ((-1016<x<2841 and -1005<y<962) or (1485<x<2311 and -2036<y<-942)):continue
  if (-580<x<1850 and y>-317) or (787<x<1483 and y>-917):continue
  if abs(x)<72 and y<-205:continue
  if rng.random()<.045:continue
  angle=rot+rng.uniform(-.065,.065)+.07*cos(x/168.)+(pi if rng.random()<.5 else 0)
  sites.append((x,y,angle))
sites=np.array(sites);xy=sites[:,:2];avoid=empty(xy)
for a in small:avoid|=test_dist(xy,a,32)
adj=np.array(adj)
for i in range(0,len(adj),80):
 avoid|=np.min(((xy[:,None,:]-adj[None,i:i+80])**2).sum(2),axis=1)<61**2
unbuilt=sites[~avoid]
# Ensure a conservative free radius for every pair, including corner lots and bent streets.
accepted=[];dims=[];bins=defaultdict(list)
for x,y,a in unbuilt:
 ix,iy=floor(x/60),floor(y/60)
 near=[(u,v,r) for xx in range(ix-1,ix+2) for yy in range(iy-1,iy+2) for u,v,r in bins.get((xx,yy),())]
 f=min(rng.uniform(.799,.975),min((hypot(x-u,y-v)-r-1.0 for u,v,r in near),default=100)/27.1)
 if f<.731:continue
 bins[ix,iy].append((x,y,27.1*f));accepted.append((x,y,a));dims.append([f,f,rng.uniform(.84,1.25)])
print('Courts in freed ground',len(accepted))
for j,src in enumerate(gid(111).objects):
 data=accepted[j::8];v=[pos(*orient(x,y,0)) for x,y,a in data]
 d=pointdata('Freed plots '+str(j),v,[(0,0,a) for x,y,a in data],dims[j::8])
 o=obj(housing,'Arcade • '+str(j+1),d)
 md=o.modifiers.new('Courtyard kit','NODES');md.node_group=src.modifiers[0].node_group
bpy.context.view_layer.update()

# Match the existing moving chart to the actual port. Retain the orange shared path.
def refresh_chart():
 a=np.load(out/'Homecoming17'/'tracks.npz')['p']
 route=a[2:,:2833,:].mean(0);route[:2401]=a[0,:2401]
 exec((out/'chart19.py').read_text(encoding='utf-8-sig'),{'__file__':__file__,'positions':route})
refresh_chart()
chart=D.images.load(str(folder/'Arrakeen.png'));chart.name='Zenith • palace quarter';chart.pack()
next(n for n in D.materials['Atlas • position and heading'].node_tree.nodes if n.type=='TEX_IMAGE').image=chart


s.frame_set(1);s['Zenith • version']='1.9.0';s['Zenith • datum']='Rear palace wall, paired original landing targets. 600 m includes the cap.'
# The project lives in a managed directory. A separate OS thumbnail is unnecessary.
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
if dest.stem=='fit':bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
