from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
import bmesh
from mathutils import Matrix
assert Path(D.filepath).name=='Arrakis_Split_Octagon.blend'
q=json.loads((out/'Crown/layout.json').read_text())
C=cos(radians(10));S=sin(radians(10))
def turnpt(u,v):return C*u-S*v,S*u+C*v
def uv(x,y):return C*x+S*y,-S*x+C*y
def erase(x,y):
 return (-1810<x<3140 and -3340<y<-1090) or (-2010<x<3280 and -1190<y<2080) or (1360<x<2410 and -4510<y<-3250) or (3070<x<3408 and -1850<y<1740)
root=group('160 | Palace at the centre')
arms=group('161 | Five unequal avenues',root);marketC=group('162 | Branch traders',root)
needle=group('163 | Needle study - removable',root);ledge=group('164 | 100 m gallery study',root)
gate=group('165 | Diagonal entrance',root)
M=Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(radians(10),4,'Z')@Matrix.Translation(-Vector(pos(153.25,-2320,0)))
carrier=obj(root,'Keep door axis');carrier.matrix_world=M
for k in [41,42,43,44,46,47,48,101,102,103,105]:
 for o in list(layer(k).objects):
  if o.hide_render and k!=48:continue
  if k==42:
   if not o.parent:o.parent=carrier
   continue
  if o.type!='MESH':
   if k==48:o.location=M@(o.location+Vector((750/U,2250/U,0)))
   continue
  if k==44:
   # Leave the lower tower intact. Retain original upper mesh data in the backup.
   bm=bmesh.new();bm.from_mesh(o.data)
   remove=set()
   for v in bm.verts:
    if v.co.z*U>245:remove.add(v)
   for _ in range(3):remove|={e.other_vert(v) for v in remove for e in v.link_edges}
   bmesh.ops.delete(bm,geom=list(remove),context='VERTS');bm.to_mesh(o.data);bm.free()
  o.data.transform(M);o.data.update()
for k in [81,82,83,84,85,114,115,117,120,121,131,133]:
 for o in list(layer(k).objects):
  if o.type!='MESH' or o.hide_render:continue
  if o.name.startswith('Resident'):hide(o);continue
  bm=bmesh.new();bm.from_mesh(o.data)
  drop=[v for v in bm.verts if erase(*unit(v.co)[:2])]
  if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(o.data);o.data.update()
  bm.free()
pools=defaultdict(list)
for x,y,t,i in q['lots']:pools[(111 if abs(x-2010)<640 or abs(y)<425 else 112,i)].append((x,y,t))
for k in [111,112]:
 for o in list(layer(k).objects):
  mo=next(a for a in o.modifiers[0].node_group.nodes if a.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value
  idx=int(mo.name.split(' | ')[-1])-1
  a=o.data;v=np.empty(len(a.vertices)*3,np.float32);a.vertices.foreach_get('co',v);xy=(v.reshape(-1,3)-[X,Y,0])*U
  t=np.empty_like(v);a.attributes['Rotation'].data.foreach_get('vector',t)
  pts=[(x,y,ang) for (x,y,_),ang in zip(xy,t.reshape(-1,3)[:,2]) if not erase(x,y)]
  pts+=pools[k,idx]
  d=D.meshes.new('Inland '+o.name);d.from_pydata([pos(x,y,0) for x,y,_ in pts],[],[])
  for key,vals in [('Rotation',[(0,0,t) for _,_,t in pts]),('Scale',[(1,1,1)]*len(pts))]:
   att=d.attributes.new(key,'FLOAT_VECTOR','POINT');att.data.foreach_set('vector',np.array(vals,np.float32).ravel())
  d.update();o.data=d

sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving']]
green=D.materials['Palette | 03 Atreides racing green'];gold=D.materials['Basin | Gold inlay']
b=Batch(arms,'Five ways')
for i,(path,w) in enumerate(q['roads']):
 z=.128 if i==0 else .056+(i%28)*.0015
 b.line(brown,path,w,z);b.line(road,path,w*.84,z+.005)
 if w>37:b.line(cream,path,w*.36,z+.01);b.line(guide,path,w*.08,z+.015)
b.flush()
pitch=brown;linen=awn;wheat=lime;salt=cream;honey=earth;way=road;light=lamp
def market(b,x,y,t,z=0,n=6):
 def at(u,v):return x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t)
 def box(m,u,v,l,w,d,h):b.box(m,*at(u,v),z+l,w,d,h,t)
 box(pitch,0,0,-.09,n*7+5,20,.21)
 box(wheat,0,0,.12,n*7+3,18,.04)
 for j in range(n):
  u=(j-(n-1)*.5)*7
  box(honey,u,4.5,.16,6.9,7,4.6)
  box(salt,u,4.5,4.76,7,7.8,.36)
  box(wood,u,.9,.16,5.3,.21,3.6)
  box(way,u,-2,.16,5.3,1.65,1.08)
  box(wood,u,-2,1.24,5.58,1.87,.19)
  col=[amber,linen,D.materials['Basin | Red plaster'],linen,wood][j%5]
  box(col,u,-2.72,4.1,6.95,9.6,.26)
  box(col,u,-7.42,3.4,6.95,.16,.76)
  for side in [-1,1]:
   box(wood,u+side*3.19,-6.87,.16,.19,.19,3.95)
   box(light,u+side*2.91,-6.85,3.16,.29,.36,.42)
   box(gold,u+side*1.39,-2,1.43,1.4,.83,.34)


b=Batch(marketC,'Five ways shops')
for x,y,t in q['markets']:market(b,x,y,t)
b.flush()
def block(m,u,v,z,w,d,h):b.box(m,*turnpt(u,v),z,w,d,h,radians(10))
def pier(m,levels):
 b.rings(m,[[(*turnpt(x+i*w,y+j*d),z) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]] for x,y,z,w,d in levels])
B=1896.75
b=Batch(needle,'Split shaft')
for sign in [-1,1]:
 pier(cream,[(B+sign*79,-345,239.9,121,270),(B+sign*52,-311,725,66,170),(B+sign*43,-294,798 if sign==1 else 755,49,130)])
 pier(green,[(B+sign*80,-480,240,43,8),(B+sign*52,-396,724,15,6)])
 pier(gold,[(B+sign*59,-479,240,7,9),(B+sign*43,-396,724,3,8)])
pier(earth,[(B,-302,240,50,137),(B,-284,620,52,125)])
block(gold,B,-319,603,132,137,14)
b.flush()
b=Batch(ledge,'Sheltered outlook')
# Access study from the low deck through an offset lift core and covered bridge.
block(green,B+20,-765,32.4,15,18,67.58)
block(cream,B+20,-754,100,20,35,14)
block(earth,B,-790,97.4,55,40,2.6)
block(cream,B,-827,96,66,40,4)
block(green,B,-845,96.15,67,5,3.2)
for sign in [-1,1]:
 block(gold,B+sign*31,-830,100,1.2,29,1)
 block(cream,B+sign*23,-800,100,3,3,13)
block(sand,B,-793,113,53,38,2)
block(green,B+20,-771.7,100,5,.6,7)
b.flush()
b=Batch(gate,'Inclined piers')
for side in [-1,1]:
 pier(green,[(76.75+side*144,-731,22,49,103),(76.75+side*48,-659,211,23,43)])
 pier(gold,[(76.75+side*138,-784,22,7,6),(76.75+side*46,-681,211,4,5)])
b.flush()
s.frame_set(1)
D.texts['START HERE.txt'].write('\nCROWN STUDY. The Keep base is centered at the map origin. Collections 140, 150 and 160 contain the market pilot, Split Octagon and palace study. 163 and 164 are provisional until the drawing. The active pilot and frame range are unchanged.\n')
dest=out/'Arrakis_Crown_Fan.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
