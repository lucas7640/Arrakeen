from pathlib import Path
import time,os,collections
W=Path(__file__).resolve().parent
root=W.parent
exec((root/'base.py').read_text(encoding='utf-8-sig'))
assert bpy.app.background
def snapshot():
 s=bpy.context.scene
 signature=hashlib.sha256()
 views=[(t.frame,t.name,t.camera.name if t.camera else '') for t in s.timeline_markers]
 for a in sorted(bpy.data.actions,key=lambda a:a.name):
  signature.update(a.name.encode())
  for layer in a.layers:
   for strip in layer.strips:
    for ch in strip.channelbags:
     for f in ch.fcurves:
      signature.update((f.data_path+str(f.array_index)).encode())
      v=np.empty(2*len(f.keyframe_points),np.float32)
      for key in ('co','handle_left','handle_right'):
       f.keyframe_points.foreach_get(key,v);signature.update(v.tobytes())
 return (s.camera.name,s.frame_start,s.frame_end,sorted(views),signature.hexdigest())



def dump(path,v):path.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def stamp(*a):print(*a,flush=True)

s.frame_set(1)
assert snapshot()[-1]=="f0886962deaf1a3df45ba2cf83f19e4c4ca00666ffe9d21860511cbac80982b6"
def label(o):return o.users_collection[0].name if o.users_collection else '-'
def xyz(o):
 a=np.array([unit(o.matrix_world@Vector(v)) for v in o.bound_box])
 return np.r_[a.min(0),a.max(0)]
def cg(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))

from mathutils import Matrix
rot=pi/18;rt=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def loc(p):return p@rt
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
def pts(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 M=np.array(o.matrix_world)
 return loc((a.reshape(-1,3)@M[:3,:3].T+M[:3,3]-[X,Y,0])*U)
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
def save(dest):
 assert not dest.exists(),dest
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
 stamp('SAVED',dest,dest.stat().st_size)

from mathutils.bvhtree import BVHTree
import bmesh
from collections import Counter
start=snapshot()
def suffix(i,tail):return next(o for o in cg(i).objects if not o.hide_render and o.name.endswith(tail))
def to_obj(ob,p):return ob.matrix_world.inverted()@Vector(pos(*orient(*p)))
def put(ob,idx,xyz):
 for h,v in zip(idx,xyz):ob.data.vertices[int(h)].co=to_obj(ob,v)
 ob.data.update()
def section(ob):
 p=pts(ob)
 for idx in pieces(ob):
  v=p[idx];yield idx,v,v.min(0),v.max(0)
def fold(c):
 a=Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0)))
 for ob in c.objects:
  ob.data.transform(a);ob.data.update()
def get(n):return D.materials['Basin | '+n]
cast,steel,black,bronze,ash,trim=[get('Citadel • '+i) for i in ['Cast apron','Tungsten','Milled graphite','Sand bronze','Pewter','Cut travertine']]
green=D.materials['Palette | 03 Atreides racing green']
gold=get('Gold inlay');ivory=get('Chalk coping');lim=get('Dust limestone');red=get('Citadel • Oxide enamel')
shade=get('Door shadow');glow=get('Lantern glass')
def bevel(c,w=0.24,seg=3):
 for ob in c.objects:
  mod=ob.modifiers.new('Milled edges','BEVEL')
  mod.limit_method='ANGLE';mod.angle_limit=.61;mod.harden_normals=True
  mod.width=w/U;mod.segments=seg;mod.use_clamp_overlap=True
def rect(x,y,z,w,d,r):
 a=w/2;b=d/2;r=min(r,a*.92,b*.92)
 return [(x+i,y+j,z) for i,j in [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]]
def plinth(m,x,y,z,w,d,h,cut,inset=0):
 b.rings(m,[rect(x,y,z,w,d,cut),rect(x,y,z+h,w-2*inset,d-2*inset,cut)])
def beam(m,p,q,w,h):
 a=np.array(p);j=np.array(q)
 b.box(m,*((a+j)*.5),np.linalg.norm(j[:2]-a[:2]),w,h,atan2(j[1]-a[1],j[0]-a[0]))
def check_parent():
 assert snapshot()==start

gray=suffix(103,'07 Blue gray');posts=suffix(41,'Ivory');bands=suffix(41,'Bronze')
roofline=suffix(41,'Red plaster');ribs=suffix(41,'Ochre')
def shafts():
 return [(idx,v,float((lo[0]+hi[0])/2),float((lo[1]+hi[1])/2)) for idx,v,lo,hi in section(posts) if -210<lo[1]<-209 and 224<abs(hi[0])<480 and len(idx)==8 and abs(hi[2]-38.35)<.1]
def contact():
 v=pts(gray);gt=BVHTree.FromPolygons(v.tolist(),[list(f.vertices) for f in gray.data.polygons])
 overlaps={}
 for obj in (posts,bands,roofline,ribs):
  v=pts(obj);it=BVHTree.FromPolygons(v.tolist(),[list(f.vertices) for f in obj.data.polygons])
  pairs=gt.overlap(it);vertices={i for _,fi in pairs for i in obj.data.polygons[fi].vertices}
  affected=[int(len(p)) for p in pieces(obj) if vertices.intersection(p)]
  overlaps[obj.name]=dict(parts=len(affected),face_pairs=len(pairs),shafts=sum(1 for ix,_,_,_ in shafts() if obj==posts and vertices.intersection(ix)))
 return overlaps
def fit():
 assert gray.data.users==1 and posts.data.users==1
 before=contact()
 stamp('BEFORE',before)
 assert len(shafts())==38
 c=group('Arcades | Fitted brace shoes and column bases',master)
 b=Batch(c,'Twin porticos')
 roofs=[hi[2] for ix,v,lo,hi in section(roofline) if abs(hi[2]-61.037)<.02 and lo[1]<-180]
 assert len(roofs)==2
 top=float(np.mean(roofs));shoe=top+1.85
 count=0
 for ix,v,lo,hi in list(section(gray)):
  assert len(ix)==16 and abs(lo[1]+215.997)<.01
  # Cut each leading edge at the landing, and let the back return clear the corner turrets.
  t=(shoe-lo[2])/(hi[2]-lo[2])
  startpts=v[:8]+(v[8:]-v[:8])*t
  startpts[:,2]=shoe
  end=v[8:].copy()
  for row,back in [(startpts,-99.5),(end,-102)]:
   row[3:7,1]=back
   row[3,1]-=2.59;row[6,1]-=2.59
  put(gray,ix,np.vstack([startpts,end]))
  # Neutral stone shoes sit flush on the green slab, preserving the visible leading rake.
  mn=startpts.min(0);mx=startpts.max(0);x,y,_=(mn+mx)/2;w,d,_=mx-mn
  for material,z,extra,h,inset in [(cast,top,4.2,1.15,.45),(gold,top+1.15,3.28,.22,.05),(steel,top+1.37,3.16,.48,.18)]:
   b.rings(material,[rect(x,y,z,w+extra,d+extra,4.4),rect(x,y,z+h,w+extra-inset*2,d+extra-inset*2,4.35)])
  count+=1
 assert count==8
 # The stepped column base replaces the buried part of each shaft.
 for ix,v,x,y in shafts():
  for material,z,w,d,h,dr,cut in [(cast,13.097,6.3,8.93,.59,.12,.61),(gold,13.687,6.04,8.67,.155,.02,.56),(trim,13.842,5.97,8.59,.806,.49,.54),(bronze,14.648,4.99,7.61,.22,.035,.29)]:
   b.rings(material,[rect(x,y,z,w,d,cut),rect(x,y,z+h,w-2*dr,d-2*dr,cut)])
  v[v[:,2]<1,2]=14.868
  put(posts,ix,v)
 b.flush();fold(c);bevel(c,.046,2)
 after=contact();stamp('AFTER',after)
 assert sum(u['parts'] for u in after.values())==0
 dump(W/'joinery.json',dict(before=before,after=after,braces=count,columns=len(shafts()),roof_height=top,shoe_height=shoe))
 return c

assert Path(D.filepath).stem=='Arrakis_1_33_1_Palms_and_Plinths_Study'
master=group('Arcades | Palace and tower • 1.33.2')
fitted=fit()
check_parent()

pearl=posts.data.materials[0];green=roofline.data.materials[0];gold=bands.data.materials[0]
madder=suffix(41,'Fremen green').data.materials[0]
ivory=suffix(103,'Ivory').data.materials[0]
brown=ribs.data.materials[0]
# Temporary builders use palace coordinates in metres. All new geometry is independent of the flight rig.
def finish(c,w=.16):
 b.flush();fold(c)
 if w:bevel(c,w,2)
def bevel_selected(ob,accept,radius,segments=2,vertical=False):
 v=pts(ob)
 focus=set(int(j) for ids,u,lo,hi in section(ob) if accept(u,lo,hi) for j in ids)
 assert focus,(ob.name,radius)
 assert ob.data.users==1
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table()
 edges=[e for e in bm.edges if e.verts[0].index in focus and (not vertical or abs(v[e.verts[0].index,2]-v[e.verts[1].index,2])>.01)]
 assert edges
 scale=ob.matrix_world.to_scale()[0]*U
 bmesh.ops.bevel(bm,geom=edges,offset=radius/scale,segments=segments,affect='EDGES',clamp_overlap=True,profile=.5)
 bm.normal_update();bm.to_mesh(ob.data);bm.free();ob.data.update()
def facesmooth(ob,where):
 ids=set(int(j) for ix,u,lo,hi in section(ob) if where(u,lo,hi) for j in ix)
 for p in ob.data.polygons:
  if p.vertices[0] in ids and len(p.vertices)<=4:p.use_smooth=True
 ob.data.update()
# Recesses on an oriented plane, with a projecting stone screen and small bronze lintels.
def screen(origin,ang,width,H,qty,mat,deep=2.8,vertical=0):
 X0,Y0,Z=origin
 def block(m,u,v,z,w,d,h):
  b.box(m,X0+cos(ang)*u-sin(ang)*v,Y0+sin(ang)*u+cos(ang)*v,Z+z,w,d,h,ang)
 pitch=width/qty
 block(black,0,-.18,.03*H,width,.42,H*.91)
 block(mat,0,-deep*.38,0,width+1.3,deep*.88,H*.091)
 block(gold,0,-deep*.595,.087*H,width+1,deep*.57,.032*H)
 block(mat,0,-deep*.43,.87*H,width+1,deep*1.02,H*.13)
 for i in range(qty+1):
  u=(i-.5*qty)*pitch
  block(mat,u,-deep*.42,.086*H,pitch*(.26 if vertical else .18),deep*.89,.79*H)
  if i==qty:continue
  if vertical:
   block(green,u+pitch*.50,-.68,.121*H,pitch*.34,.77,.75*H)
   block(gold,u+pitch*.5,-1.13,.29*H,pitch*.054,.18,.56*H)
  else:
   for j in (.34,.66):
    block(bronze,u+j*pitch,-deep*.25,.12*H,.037*pitch,deep*.48,.75*H)
   block(brown,u+pitch*.5,-deep*.26,.61*H,.84*pitch,deep*.47,H*.046)
def round_shell(m,x,y,levels,num=48):
 b.rings(m,[[(x+r*cos(i*tau/num),y+r*sin(i*tau/num),z) for i in range(num)] for z,r in levels])
# The four turrets keep their old roof shapes. Add a stepped foot, shallow flutes and a shaded upper gallery.
facade=group('Arcades | Wing galleries',master);b=Batch(facade,'Audience wings')
for sign in [-1,1]:
 angle=sign*pi/2;cx=sign*348.71
 # Main side wall and the clerestory of the pearl wing.
 for xx,sy,low,width in [(480.53,98,13.105,531),(491.31,688,13.105,580)]:
  screen((sign*xx,sy,low+31),angle,width,11.9,round(width/17),ivory,3.82)
  for i in np.linspace(-width*.5,width*.5,round(width/53)+1):
   y=sy+i
   def heel(z,X0,X1,d):
    xa,xb=sorted([sign*(xx+X0),sign*(xx+X1)])
    return [(xa,y-d*.5,z),(xb,y-d*.5,z),(xb,y+d*.5,z),(xa,y+d*.5,z)]
   b.rings(green,[heel(low,-.56,8.2,10),heel(low+3,-.4,7.8,9.6),heel(low+31,-.35,3.6,6.7)])
   b.box(gold,sign*(xx+2.2),y,low+30.95,4.55,7.1,.87)
  b.box(gold,sign*(xx+.45),sy,low+44.4,1.22,width+4,.82)
 screen((sign*465.55,263,72),angle,523,15.45,26,pearl,3.55)
 screen((sign*438.59,756,71),angle,426,13.9,21,pearl,3.45)
 screen((cx,-13.18,73),0,209,14.2,11,pearl,2.9)
 for cy,w,d,z in [(263,233.68,552.4,97.93),(287,179.75,314.56,126.4)]:
  # Corners on the coping follow the old trim with a thin shadow underneath.
  for dz,dw,ma,h in [(-3.1,2.1,cast,1.4),(-1.7,3.1,gold,.81),(-.89,3.88,green,.92)]:
   ring=rect(cx,cy,z+dz,w+dw,d+dw,10)
   for v,e in zip(ring,ring[1:]+ring[:1]):beam(ma,v,e,2.12,h)
 # Inner faces on the two uncovered sides of the royal entrance.
 screen((sign*216.9,63,36.5),-angle,207,15.7,10,green,2.7)
 # Side towers.
 for x in [sign*249.25,sign*448.17]:
  y=-72.498
  for m,z0,z1,r0,r1 in [(steel,61.04,63.2,24.15,23.7),(gold,63.2,63.8,23.74,23.55),(pearl,63.8,69.6,23.55,21.26),(green,120.0,120.98,21.4,22.05),(gold,129.45,130.14,21.32,22.4)]:
   round_shell(m,x,y,[(z0,r0),(z1,r1)])
  round_shell(black,x,y,[(120.98,21.08),(129.45,21.08)])
  for i in range(24):
   a=tau*i/24
   def slat(m,r,z,w,d,h):b.box(m,x+r*cos(a),y+r*sin(a),z,d,w,h,a)
   slat(pearl,21.31,120.98,1.76,1.15,8.47)
   if i%2==0:
    slat(ivory,21.06,77.25,1.3,.92,42.75)
    slat(gold,21.18,117.7,1.78,.91,2.09)
 # A pair of recessed bands on the central keep beneath the 45-degree mantle.
 screen((sign*152.78,238,97.7),angle,286,21.8,13,pearl,3.45,1)
 screen((sign*191.74,265,57),angle,220,16.8,11,green,2.15)
# Tops of inclined buttresses and their front faces. The seam is set into the leading edge.
for ix,v,lo,hi in section(gray):
 center0=v[:2].mean(0);center1=v[8:10].mean(0)
 for f1,f2,w0,w1,ma,j in [(.12,.88,6,3.65,steel,.24),(.18,.83,1.28,.9,bronze,.34)]:
  rings=[]
  for f,w in [(f1,w0),(f2,w1)]:
   x,y,z=(1-f)*center0+f*center1
   rings.append([(x-w,y-j,z),(x+w,y-j,z),(x+w,y+.11,z),(x-w,y+.11,z)])
  b.rings(ma,rings)
 x,y,_=v[8:].mean(0)
 plinth(steel,x,y,hi[2]-.04,14.3,18.87,.84,2.45,.43)
 plinth(bronze,x,y,hi[2]+.80,12.1,16.67,.32,1.83,.13)
# Stepped abaci and long friezes join the colonnades at both ends.
for ix,v,x,y in shafts():
 for m,z,w,d,h,r0 in [(ivory,34.2,4.52,7.68,1.115,-.46),(gold,35.855,5.75,8.92,.34,-.014),(pearl,36.195,5.8,8.96,2.151,-.56)]:
  plinth(m,x,y,z,w,d,h,.52,r0)
for d in [-1,1]:
 b.box(gold,348.71*d,-211.82,39.54,250.59,.46,.46)
 b.box(ivory,348.71*d,-211.78,38.4,250.6,.38,.38)
finish(facade,.13)
# Preserve the structural envelope, softening only selected exterior profiles.
bevel_selected(gray,lambda v,l,h:True,.53,3)
bevel_selected(posts,lambda v,l,h:len(v)==8 and 224<abs(l[0])<479 and -210<l[1]<-209,.32,3,True)
bevel_selected(posts,lambda v,l,h:len(v)==8 and 220<h[0]-l[0]<240 and abs(l[1]+13.18)<.1,9,1,True)
bevel_selected(ribs,lambda v,l,h:len(v)==8 and 179<h[0]-l[0]<181 and l[2]>97,18,1,True)
bevel_selected(roofline,lambda v,l,h:len(v)==8 and 262<h[0]-l[0]<265 and l[1]<-180,6.3,1,True)
facesmooth(posts,lambda v,l,h:len(v)>30 and h[0]-l[0]>38 and h[0]-l[0]<43 and l[1]<-40)
# Protect the silhouette of the palace, and continue the recessed courses out to the eight slopes.
cap=group('Arcades | Mantle mouldings',master);b=Batch(cap,'The high keep')
for z in [98,137,179,221,257]:
 for m,offset,h,d0 in [(gold,1.42,.44,.53),(ivory,1.9,1.16,.71)]:
  delta=265.427-z-offset+d0
  edge=rect(0,652.487,z+offset,244+2*delta,154+2*delta,33+(2-sqrt(2))*delta)
  strip=rect(0,652.487,z+offset+h,244+2*(delta-h),154+2*(delta-h),33+(2-sqrt(2))*(delta-h))
  inner=rect(0,652.487,z+offset+h,244+2*(delta-h-1),154+2*(delta-h-1),33+(2-sqrt(2))*(delta-h-1))
  baseedge=rect(0,652.487,z+offset,244+2*(delta-1),154+2*(delta-1),33+(2-sqrt(2))*(delta-1))
  b.rings(m,[edge,strip,inner,baseedge,edge],False)
finish(cap,.12)
stamp('Arcades fitted',contact())

def remove_parts(ob,match,n):
 parts=[ids for ids,v,lo,hi in section(ob) if match(v,lo,hi)]
 assert len(parts)==n and ob.data.users==1,(len(parts),ob.name)
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for ids in parts for i in ids],context='VERTS')
 bm.to_mesh(ob.data);bm.free();ob.data.update()
 stamp('Retired',n,ob.name)
# Retain both inclined green/gold piers from collection 165. Remove only the obsolete sawtooth fan and its trim.
for mat in ['03 Atreides racing green','05 Sun gold']:
 remove_parts(suffix(103,mat),lambda v,l,h:len(v)==16 and -66<l[1]<-63 and abs(l[2]-13.104)<.02 and 87<h[2]<119,8)
kept=[o for o in cg(165).objects if not o.hide_render and o.type=='MESH']
stamp('Inclined piers retained',[(o.name,len(o.data.vertices)) for o in kept])
assert len(kept)>=2
# Plain finished stone returns on the two end posts. No extra ornament in the cleared bays.
terminals=[idx for idx,v,l,h in section(roofline) if -1.51<l[1]<-1.48 and 137<h[2]<138]
assert len(terminals)==2
js=set(np.concatenate(terminals))
roofline.data.materials.append(pearl)
for p in roofline.data.polygons:
 if p.vertices[0] in js:p.material_index=len(roofline.data.materials)-1
bevel_selected(roofline,lambda v,l,h:-1.51<l[1]<-1.48 and 137<h[2]<138,4,2,True)
bevel_selected(ribs,lambda v,l,h:len(v)==8 and 13.44<l[1]<13.52 and 109<h[2]<110,.76,2,True)

# Alia's tower. Take the horizontal sections from the built pylons so the offset of each reveal follows the curve.
tower=group('Arcades | Sanctuary',master)
old=suffix(321,'Palm lattice')
assert len(pieces(old))==344
hide(old)
b=Batch(tower,'Tower | ribs and loggias')
tx=1896.75*600/1001.4;ty=1000-1361*600/1001.4
towerdata=suffix(321,'Chalk coping')
for ix,v,lo,hi in section(towerdata):
 k=1 if lo[0]>tx else -1
 r0=v.reshape(-1,8,3)
 assert len(r0)==107 and np.all(np.diff(r0[:,0,2])>0)
 Z=r0[:,:,2].mean(1);half=(r0[:,:,0]-tx)*k
 W0=half.max(1);G0=half.min(1);D0=r0[:,:,1].max(1)-ty
 def wd(z):return tuple(np.interp(z,Z,a) for a in (W0,D0,G0))
 def pier(z,ext):
  w,d,g=wd(z);return rect(tx+k*(w+g)*.5,ty,z,w-g+2*ext,2*d+2*ext,3.6+.59*ext)
 def strip(which,m,a,q,inner,outer,z0,z1):
  def face(z):
   w,d,g=wd(z)
   if which==0:
    x=tx+k*(w+(inner+outer)/2);y=ty+(a+q)*.5*d
    return rect(x,y,z,outer-inner,d*(q-a),min((outer-inner)*.26,.4))
   x=tx+k*(g+(a+q)*.5*(w-g));y=ty+which*(d+.5*(inner+outer))
   return rect(x,y,z,(w-g)*(q-a),outer-inner,min((outer-inner)*.32,.47))
  b.rings(m,[face(z) for z in [z0,*Z[(Z>z0+.04)&(Z<z1-.04)],z1]])
 # The four old ladders of dots become recessed bronze screens above the foot, batched by material.
 for j,c in enumerate([-.156,.114,.384,.654]):
  z0=162+j*9;z1=582-j*4
  strip(0,steel,c-.063,c+.063,-.38,.6,z0,z1)
  strip(0,black,c-.042,c+.042,.56,.75,z0+.6,z1-.55)
  for q in [-1,1]:
   strip(0,pearl,c+.081*q-.021,c+.081*q+.021,-.21,3.75,z0-3,z1+2)
  for i,z in enumerate(np.linspace(z0,z1,35)):
   strip(0,bronze if i%5 else gold,c-.065,c+.065,-.09,1.55 if i%5 else 2.8,z-.11,z+(.74 if i%5 else 1.71))
  strip(0,pearl,c-.102,c+.102,-.12,3.98,z0-3,z0-.15)
  strip(0,pearl,c-.102,c+.102,-.12,3.98,z1,z1+2)
 # Back of the tower, seen in the second half of the turn. Split the faces with long taper-following folds.
 for a,q,dep,m,z0,z1 in [(.125,.27,1.18,green,149,584),(.15,.172,1.48,gold,151,584),(.27,.34,3.34,ivory,149,584),(.60,.645,1.16,bronze,149,583),(.64,.738,4.38,pearl,149,584),(.77,.84,2.48,ivory,149,584)]:
  strip(1,m,a,q,-.14,dep,z0,z1)
 for a,q,dep,m in [(.68,.74,1.87,pearl),(.75,.764,1.05,gold),(.79,.818,1.41,ivory)]:
  strip(-1,m,a,q,-.18,dep,149,578)
 for m,levels in [(ivory,[(143.8,5.58),(147,5),(151,2.2)]),(gold,[(151,2.2),(152,2.2)]),(pearl,[(152,2.2),(154.2,.24)]),(pearl,[(582.8,.2),(585.7,4.5),(587,4.5)]),(gold,[(587,4.5),(588.04,4.5)]),(green,[(588.04,2.87),(592.03,2.87)]),(ivory,[(592.03,3.3),(596.8,4.66)]),(gold,[(596.8,4.66),(597.76,4.53)]),(pearl,[(597.76,4.53),(599.2,2.78)])]:
  b.rings(m,[pier(*p) for p in levels])
 screen((tx+87*k,316.65,89),pi,117,32.48,8,pearl,3.7,True)
 # Foundation edges taper toward the summit.
 for j in range(6):
  y=ty+(-184+75*j)*600/1001.4
  def baseband(z,w,r):
   u=164.17-(z-68.904)*10.586/74.895
   return rect(tx+k*(u+(r-.25)/2),y,z,r+.25,w,1.2)
  b.rings(steel,[baseband(79,13,1.23),baseband(113.35,13,1.23)])
  b.rings(gold,[baseband(77.6,16,3.84),baseband(79,16,3.84)])
  for h in (-1,1):
   y+=h*7.1
   b.rings(pearl,[baseband(79,3.5,4.52),baseband(114,3.5,3.46)])
   y-=h*7.1
 for z,r,h,m in [(69.3,6.11,4.44,ivory),(73.74,4.83,1.25,gold),(138,4.88,3.9,pearl),(141.9,5.3,1.9,gold)]:
  off=164.17-(z-68.904)*10.586/74.895
  plinth(m,tx+k*(off+15)*.5,ty,z,off-15+2*r,264.23+2*r,h,6,.44)
finish(tower,.095)
facesmooth(towerdata,lambda v,l,h:len(v)==856)
# Smooth only the drum and dome. Retain the domed silhouette and the existing colour.
dome=suffix(43,'Ivory')
facesmooth(dome,lambda v,l,h:360<h[0]-l[0]<377 and len(v)>=96 and 395<l[1]<404)
dr=group('Arcades | Sanctuary drum',master);b=Batch(dr,'Sanctuary | dome lantern')
x,y=1136.46,586.578
for ix,v,lo,hi in section(dome):
 if not (369<hi[0]-lo[0]<370 and 116<lo[2]<117):continue
 rings=v.reshape(-1,72,3)
 for i in range(0,72,4):
  a=tau*i/72
  def vault(row):
   r=hypot(row[i][0]-x,row[i][1]-y)
   return [(x+(r+dr)*cos(a)-dt*sin(a),y+(r+dr)*sin(a)+dt*cos(a),row[i,2]+dz) for dr,dt,dz in [(-1,-1.22,-.5),(1.1,-1.22,1.04),(1.1,1.22,1.04),(-1,1.22,-.5)]]
  b.rings(bronze,[vault(row) for row in rings[:-1]])
  top=rings[-2]
  rr=hypot(top[0,0]-x,top[0,1]-y);hh=top[0,2]
 round_shell(bronze,x,y,[(hh-.72,rr+2.35),(hh+1.39,rr+2.35),(hh+2.1,rr+.18)],72)
round_shell(steel,x,y,[(88.23,187.5),(103.62,187.32)],108)
for i in range(96):
 a=tau*i/96
 b.box(pearl,x+188*cos(a),y+188*sin(a),87.98,4.6,3.7,15.86,a)
for z,r,m,h in [(85,190,ivory,3.23),(103.62,190,gold,1.05),(104.67,191.4,pearl,4.91)]:
 round_shell(m,x,y,[(z,r),(z+h,r+.35)],108)
finish(dr,.115)
check_parent()
assert not sum(v['parts'] for v in contact().values())
stamp('Tower ready',tx,ty)

s['1.33.2 | Arcades']='Fitted paired palace wings, clear entrance, refined twin sanctuary and dome'
save(root/'Arrakis_1_33_2_Arcades.blend')
