# City twilight. Uses the active point layers for addresses, not the pre-clearance plan.
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
import random
U=1.5
offset=V((5.,52+1609.344*5/U,0))
def metres(p):return (V(p)-offset)*U
def world(p):return offset+V(p)/U
Z=V((0,0,1))
def newgroup(title,base):
 c=D.collections.new('164 | '+title);base.children.link(c);return c
citylights=newgroup('Nightfall • city lights',s.collection)
fittings=newgroup('Reusable fixtures',citylights)
wards=newgroup('Fremen • glowglobes',citylights)
remnants=newgroup('Harkonnen • cold light',citylights)
kit=D.objects['Residential • Court0'].modifiers[0].node_group
# A dedicated receiver set keeps small, very bright sources from reflecting
# directly as white fireflies across the transmission sheets of the canopy.
rc=D.collections.new('164 | Binnacle and cabin receivers')
for obj in list(D.objects):
 if obj.type!='MESH' or obj.hide_render:continue
 if obj in list(equip.objects) or obj.name.startswith('Ornithopter 2.3 |') and any(q in obj.name for q in ['Body','Canopy frame','Panel','Cabin floor','Side console','Pilot seat']) or obj.name.startswith('NJ |') and obj.parent==root and 'glass' not in obj.name.lower():
  rc.objects.link(obj)
for obj in equip.objects:
 if obj.type=='LIGHT':obj.light_linking.receiver_collection=rc
assert 'Ornithopter 2.3 | Canopy glass' not in rc.objects and 'Ornithopter 2.3 | Body' in rc.objects
log('Interior receivers',len(rc.objects))
def radiate(name,tint,power,lit=True):
 m=D.materials.new('164 | '+name);m.use_nodes=True;m.diffuse_color=(*tint,1)
 start(m.node_tree);out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
 n=node('Emission',name);connect(n,0,(*tint,1));connect(n,1,power);connect(out,0,n.outputs[0])
 m.cycles.emission_sampling='FRONT' if lit else 'NONE'
 arrange()
 return m
ceramic=stock('Sand ceramic',(.20,.113,.049),.16,.56)
antique=stock('Patinated brass',(.275,.125,.038),.61,.34)
honey=radiate('Saffron opal',(1,.464,.074),9.25,False)
pollen=radiate('Warm ivory',(1,.672,.181),7.9,False)
apricot=radiate('Apricot glass',(1,.342,.055),8.55,False)
down=radiate('Globe • downward pool',(1.,.477,.089),47.5)
back=radiate('Globe • plaster bounce',(1,.415,.08),30.5)
neon=radiate('Cold opaline ceramic',(.46,.814,1.),4.6)
low=radiate('Cold opaline ceramic • dim',(.48,.751,1.),2.15)
throw=radiate('Cold strip • wall wash',(.42,.69,1.),7.9)
nascent=radiate('Lamps behind screens',(1,.454,.092),1.82,False)
mellow=radiate('Occupied room',(1,.309,.063),.75,False)
def face(pts,mt):
 if mt not in pal:pal.append(mt)
 k=len(verts);verts.extend([tuple(a) for a in pts]);faces.append(tuple(range(k,k+len(pts))));indices.append(pal.index(mt))
def plane(c,x,y,mt):
 c=V(c);x=V(x)*.5;y=V(y)*.5
 face([c-x-y,c+x-y,c+x+y,c-x+y],mt)
templates={}
def prefab(name,smooth=False):
 mesh=D.meshes.new('164 | '+name)
 mesh.from_pydata([tuple(V(p)/U) for p in verts],[],faces)
 for m in pal:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(indices,dtype=np.int32))
 if smooth:
  for f in mesh.polygons:
   if mesh.materials[f.material_index] in (honey,pollen,apricot):f.use_smooth=True
 mesh.update();assert not mesh.validate(verbose=False)
 o=D.objects.new('164 | '+name,mesh);fittings.objects.link(o);o.hide_render=True;o.hide_set(True)
 ng=kit.copy();ng.name='164 | '+name
 next(n for n in ng.nodes if n.type=='OBJECT_INFO').inputs['Object'].default_value=o
 templates[name]=ng
# One globe model per glass colour. The globe floats inside the two cups of a
# wall cradle. Two small lit planes provide distinct spill on the wall and floor.
warmNames=['Dyers • saffron','Courts • ivory','Souk • amber']
for i,glassMat in enumerate([honey,pollen,apricot]):
 begin()
 C=V((0,-.765,0))
 plate((0,.016,.04),Xv,-Yv,.215,.69,.146,antique,.07)
 plate((0,-.054,.04),Xv,-Yv,.149,.48,.046,black,.035)
 for sign in [-1,1]:
  tube((0,-.019,sign*.181),(0,-.286,sign*.389),.043,antique,8)
  tube((0,-.26,sign*.389),(0,-.766,sign*.389),.045,antique,8)
  profile(C,Zv*sign,[(.270,.179),(.297,.219),(.322,.222),(.358,.136),(.394,.099),(.424,.072)],antique,14)
  tube(C+Zv*sign*.355,C+Zv*sign*.429,.074,black,10)
 profile(C,Zv,[(-.315,.113),(-.27,.203),(-.145,.307),(0,.34),(.145,.307),(.27,.203),(.315,.113)],glassMat,12)
 for sign in [-1,1]:tube((.32*sign,-.77,-.039),(.32*sign,-.77,.039),.03,antique,8)
 plane((0,-.764,-.436),Xv*.39,-Yv*.34,down)
 plane((0,-.383,0),-Xv*.44,Zv*.47,back)
 prefab(warmNames[i],True)
for i,coldmat in enumerate((neon,low)):
 begin()
 plate((0,.022,0),Xv,-Yv,12.7,.93,.21,steel,.157)
 plate((0,-.075,.022),Xv,-Yv,12.43,.772,.144,black,.068)
 for j in range(3):
  x=(j-1)*4.01
  plane((x,-.152,.03),Xv*3.84,Zv*.396,coldmat)
  plane((x,-.253,-.34),Xv*3.84,-Yv*.21,throw)
 for j in [-1,1]:
  plate((j*6.235,-.075,0),Xv,-Yv,.21,.95,.24,alloy,.039)
 plate((0,-.146,.428),Xv,-Yv,12.51,.125,.50,steel,.038)
 plate((0,-.155,-.439),Xv,-Yv,12.54,.089,.217,steel,.018)
 prefab(['Linteau • ice','Linteau • half power'][i])
rows=defaultdict(list);summary=Counter()
def fixture(group,zone,name,c,az,scale,owner):
 rows[(group,zone,name)].append((tuple(c),float(az),[float(t) for t in scale],owner))
def install():
 for (group,zone,name),items in rows.items():
  n='164 | '+zone+' • '+name.split(' • ')[-1]
  m=D.meshes.new(n)
  coords=np.array([r[0] for r in items],np.float32)
  angles=np.array([[0.,0.,r[1]] for r in items],np.float32)
  scal=np.array([r[2] for r in items],np.float32)
  assert np.isfinite(coords).all() and np.isfinite(angles).all() and scal.min()>0
  m.vertices.add(len(coords));m.vertices.foreach_set('co',coords.ravel())
  for key,attr in [('Rotation',angles),('Scale',scal)]:
   b=m.attributes.new(key,'FLOAT_VECTOR','POINT');b.data.foreach_set('vector',attr.ravel())
  m.update()
  obj=D.objects.new(n,m);group.objects.link(obj)
  obj.modifiers.new('Shared fixture','NODES').node_group=templates[name];obj['Sockets']=len(items)
  summary[zone]+=len(items)
def bounds(obj,local=False):
 if local:
  points=[v.co*U for v in obj.data.vertices]
 else:
  points=[metres(obj.matrix_world@v.co) for v in obj.data.vertices]
 return BVHTree.FromPolygons(points,[p.vertices[:] for p in obj.data.polygons])
coldCount=Counter(); coldSites={}
def pads():
 for old,source in [(False,'Surfaces19/Foundry154/districts.json'),(True,'Underworks133/choices.json')]:
  sites=read(M/source)
  for u in sites:
   k=u['id'];h=u['h']
   zone='Underworks' if old else 'Old city'
   nm='Underworks %04d • %dm | '%(k,h) if old else 'Old city | %05d  •  %d m'%(k,h)
   objs=[o for o in D.collections['Underworks | Residential terraces'].objects if o.name.startswith(nm)] if old else [D.objects[nm]]
   assert objs and not any(x.hide_render for x in objs)
   trees=[bounds(obj) for obj in objs]
   def skin(p,n):
    # Raycast onto the built surface to respect the concrete batter and ribs.
    candidates=[]
    for tree in trees:
     pt,no,ix,dist=tree.ray_cast(p+n*6,n*-1,12)
     if pt is not None:candidates.append((dist,pt,no))
    return min(candidates,key=lambda t:t[0]) if candidates else (None,None,None)
   a=np.array(u['shape']);edge=np.roll(a,-1,axis=0)-a
   lens=np.linalg.norm(edge,axis=1);priority=np.argmax(lens)
   inset=.28 if old else u['inset']/h
   for j,v in enumerate(edge):
    le=lens[j]
    if le<32:continue
    tx,ty=v/le
    t=V((tx,ty,0));n=V((ty,-tx,0));az=math.atan2(ty,tx)
    center=V((*(a[j]+v*.5),0))
    def place(x,z,w,depth,level,side='belt'):
     origin=center+t*x+Z*z-n*z*inset
     dist,hit,normal=skin(origin,n)
     if hit is None or abs(n.dot(normal))<.6:return
     # Fit both ends within the continuous facing.
     ends=[skin(origin+t*step*w*.46,n) for step in [-1,1]]
     if any(d is None or abs(d-dist)>.82 for d,p,no in ends):return
     kind='Linteau • ice' if level else 'Linteau • half power'
     fixture(remnants,zone,kind,world(hit+n*.014),az,(w/12.7,depth,depth),nm)
     coldCount[side]+=1;coldSites[nm]=coldSites.get(nm,0)+1
    if old:
     num=max(1,int((le-10)/35))
     for i in range(num):
      x=(i-(num-1)*.5)*(le-15)/num
      if np.linalg.norm(a[j]-u['edge'][0])<.002 and abs(x)<h*1.25+4:continue
      place(x,h*.827,min(13.,(le-16)/num*.83),min(.9,h*.059),(i+k+j)%3!=1)
    else:
     num=max(1,int((le-14)/36))
     for i in range(num):
      x=(i-(num-1)*.5)*(le-11)/num
      place(x,h*.891-.65,13.9,1.07,(i+k+j)%4!=0)
     if j==priority or le>94 and (k+j)%3==0:
      w=min(25,h*.51,le*.26)
      place(0,w*.59+1.1,w*.94,1.3,True,'gates')
    if le>75:
     for sign in [-1,1]:
      x=sign*(le*.5-max(14,h*inset*1.38+7))
      place(x,h-.60,8.32,.77,False,'parapet')
   if nm not in coldSites:raise RuntimeError('No sockets '+nm)
 log('PAD CIRCUITS',len(coldSites),coldCount)
# Window panes are selected by face area, height and orientation. Stay clear of door recesses.
windows={}
def screenlight(label,mod):
 data=mod.data.copy()
 data.name='164 | Lit rooms • '+label
 seen=0
 rng=random.Random(159+sum(ord(i)*7 for i in label))
 for new in (nascent,mellow):data.materials.append(new)
 for f in data.polygons:
  if f.normal.z>.18 or abs(f.normal.z)>.2 or f.center.z*U<3.75 or not .31<=f.area*U*U<=5.6:continue
  if 'Door shadow' not in data.materials[f.material_index].name:continue
  # For each inset box, light only outward faces.
  if f.normal.dot(f.center)<0 or rng.random()>.305:continue
  f.material_index=len(data.materials)-(1 if rng.random()<.56 else 2);seen+=1
 if seen:
  mod.data=data;windows[label]=seen
def address(mod):
 mesh=mod.data
 mn,mx=(V([op(pt[i] for pt in mod.bound_box)*U for i in range(3)]) for op in [min,max])
 tree=bounds(mod,True)
 # Select vertical street walls. Test enough area for all four points of the wall plate.
 sockets=[]
 def attempt(x,z,unit):
  p=V((x,mn.y-2,z))
  co,n,idx,d=tree.ray_cast(p,Yv)
  if co is None or abs(n.y)<.91 or d>max(5,(mx.y-mn.y)*.56):return
  ma=mesh.materials[mesh.polygons[idx].material_index].name.lower()
  if any(q in ma for q in ('linen','cloth','lamp','cumin','screen','door','screens','curtain','indigo','saffron','glass','madder')):return
  for w,h in [(.088,.25),(-.088,.25),(.088,-.25),(-.088,-.25)]:
   b,_,_,dt=tree.ray_cast(p+V((unit*w,0,h*unit)),Yv)
   if b is None or abs(dt-d)>.094*unit:return
  cen=co-Yv*.766*unit
  if tree.find_nearest(cen,.421*unit)[0] is not None:return
  for sig in [-1,1]:
   if tree.ray_cast(co-Yv*.74*unit+Z*(sig*.39*unit),Yv,.646*unit)[0] is not None:return
  if d<2+1.2*unit: # keep each fixture on its own plot as much as possible
   if abs(x)>mx.x*.9:return
  return co
 for desiredX,desiredZ,size in [(-.51,3.72,1.04),(.51,3.72,1.04),(.1,4.2,1.08),(-.63,8.81,1.19),(.63,8.81,1.19)]:
  if desiredZ>mx.z-.36:continue
  tests=[]
  for dx in (0.,.064,-.064,.121,-.121,.849*math.copysign(1,-desiredX),-.2,.2,-.327,.327):
   x=mx.x*(desiredX+dx)
   if abs(x)>mx.x*.91:continue
   for dz in (0.,-.55,.48,-1.,1.1,.74,-.28,1.85):
    z=desiredZ+dz
    if z>mx.z-.31 or z<2.61:continue
    v=attempt(x,z,size)
    if v is None or any((v-v0).length<min(7.5,mx.x*.64) for v0,t in sockets):continue
    tests.append((v.y+abs(dx)*8+abs(dz)*.7,v))
  if tests:sockets.append((min(tests,key=lambda t:t[0])[1],size))
 return sockets
villages=['Palace','Commercial','Residential','Outer villages','Remote settlements']
stops={};totals=Counter();litRooms=Counter();examples=[];workshop=read(M/'Wards123/library.json')
def village():
 rng=random.Random(11641);ratio=(.62,.79,.77,.945,.90)
 for label in workshop:
  mod=D.objects['Module • '+label]
  if label in ('Caravan','Fire','Water','Watch','Headquarters'):continue
  sockets=address(mod)
  screenlight(label,mod)
  if not sockets:
   log('No wall bracket',label);continue
  stops[label]=[list(x) for x,y in sockets]
  for zoneIdx,zone in enumerate(villages):
   o=D.objects.get(zone+' • '+label)
   if o is None or o.hide_render or not len(o.data.vertices):continue
   assert o.modifiers and any(n.type=='OBJECT_INFO' and n.inputs['Object'].default_value==mod for n in o.modifiers[0].node_group.nodes)
   m=o.data;R=m.attributes['Rotation'].data;S=m.attributes['Scale'].data
   litRooms[zone]+=windows.get(label,0)*len(m.vertices)
   for k,v in enumerate(m.vertices):
    a=R[k].vector.z;sx,sy,sz=S[k].vector
    if min(sx,sy,sz)<=0:continue
    base=o.matrix_world@v.co
    mat=Matrix.Rotation(a,3,'Z')
    lampsHere=0
    for j,(site,size) in enumerate(sockets):
     threshold=(ratio[zoneIdx] if j==0 else .52 if j==1 else .27 if j==2 else .319)
     if label.startswith(('Bazaar','Tea','Merchant','Hall','Exchange')):threshold+=.16
     if rng.random()>threshold:continue
     local=V((site.x*sx,site.y*sy,site.z*sz))
     at=base+mat@local/U
     # Retain a round globe even on buildings compressed in plan.
     sc=size*min(1.23,max(.72,min(sx,sy,sz)**.66))
     if at.z*U-(base.z*U)<2.12:continue
     typ=rng.choices(warmNames,[.49,.305,.205])[0]
     fixture(wards,zone,typ,at,a,(sc,sc,sc),o.name+' / '+str(k))
     lampsHere+=1
     if j<2 and label.startswith(('Court','Cottage','Grand','Merchant','Tea','Terrace')) and zone in ('Residential','Outer villages','Commercial'):
      examples.append((label,tuple(metres(at)),a,tuple(metres(base)),k))
    if lampsHere:totals[zone]+=1
 log('Districts',totals,'windows',litRooms,'brackets',len(stops))
# Open-air squares and uncovered bazaar edges take freestanding paired brackets.
begin()
profile((0,0,0),Z,[(-.095,.295),(.16,.282),(.26,.178),(.68,.13),(.73,.083),(3.56,.065),(3.71,.137),(3.79,.07)],antique,10)
for side in [-1,1]:
 c=V((side*.617,0,3.16))
 tube((0,0,3.55),c+Z*.39,.055,antique,10)
 tube((0,0,3.04),c*.53+Z*1.86,.03,antique,8)
 profile(c,Z, [(-.29,.101),(-.24,.174),(-.135,.249),(0,.285),(.135,.249),(.24,.174),(.29,.101)],pollen if side>0 else honey,12)
 profile(c,Z,[(.238,.184),(.286,.192),(.33,.095),(.393,.063)],antique,12)
 profile(c,-Z,[(.238,.174),(.273,.145),(.333,.071)],antique,12)
 plane(c-Z*.336,Xv*.39,-Yv*.34,down)
prefab('Open court • brass',True)
standcount=0
def openAir():
 global standcount
 for zone in villages:
  for label in ('Square0','Square2','Bazaar2','Bazaar5'):
   o=D.objects.get(zone+' • '+label)
   if not o or o.hide_render:continue
   mod=D.objects['Module • '+label];tree=bounds(mod,True)
   bazaar=label.startswith('Baz')
   positions=[]
   for i in [-1,1]:
    for j in [-1,1]:
     x=i*(17.95 if bazaar else 12.8);y=j*(17.8 if bazaar else 14.5)
     hit,_,_,_=tree.ray_cast(V((x,y,8)),-Z)
     if hit is not None and hit.z<.75:positions.append(hit)
   assert len(positions)==4
   m=o.data;R=m.attributes['Rotation'].data;S=m.attributes['Scale'].data
   for k,v in enumerate(m.vertices):
    a=R[k].vector.z;sx,sy,sz=S[k].vector
    base=o.matrix_world@v.co
    for u in positions:
     p=base+(Matrix.Rotation(a,3,'Z')@V((u.x*sx,u.y*sy,u.z*sz)))/U
     fixture(wards,zone,'Open court • brass',p,a,(1.,1.,1.),o.name+' / '+str(k))
     standcount+=1
    totals[zone]+=1
 log('Standing pairs',standcount)
# A review camera is chosen only from unobstructed frontage segments.
# The location is reported in metres. It never becomes part of the flight.
def pickStreet():
 sites=read(M/'Surfaces19/Foundry154/districts.json')
 centers=np.array([u['center'] for u in sites])
 candidates=[]
 for label,at,a,origin,k in examples:
  if at[2]>5.5 or at[2]<2.8:continue
  x,y,z=at;back=(sin(a),-cos(a))
  # Look along the facade and across the street toward an older building.
  vec=centers-[x,y];d2=(vec**2).sum(1)
  i=d2.argmin();dist=math.sqrt(d2[i])
  if dist>390:continue
  v=vec[i]/dist;fwd=-float(np.dot(v,back))
  if not .24<fwd<.83:continue
  if min(x,y)<-7200:continue
  score=(1.5 if label.startswith('Court') else .6)+(1 if x>2400 else 0)+(1 if z<4.1 else 0)+sites[i]['h']/dist-abs(fwd-.56)
  candidates.append((score,[label,at,a,origin,k],sites[i]['id'],list(sites[i]['center'])))
 dump(P/'streets.json',sorted(candidates,reverse=True)[:80])
def report():
 report=dict(fluorescent_buildings=len(coldSites),cold_fixtures=sum(coldCount.values()),types=dict(coldCount),lit_frontages=dict(totals),standing_pairs=standcount,warm_globes=sum(summary[v] for v in villages)+standcount,districts=dict(summary),rooms=dict(litRooms),module_panes=windows,wall_sockets=stops,counts=coldSites)
 log('FINAL CIRCUITS',report['fluorescent_buildings'],report['cold_fixtures'],report['warm_globes'],list(summary.items()))
 assert len(coldSites)==329 and len(stops)>=36 and min(summary[v] for v in villages)>100
 assert all(len(k.vertices) for k in [obj.data for obj in wards.objects])
 for name in ('Ornithopter 2.3 | Canopy glass','Ornithopter 2.3 | Dark roof windows'):assert name not in rc.objects
 dump(P/'circuits.json',report)
 s['164 | City lighting']=json.dumps({k:report[k] for k in ['fluorescent_buildings','cold_fixtures','warm_globes','districts']})
# Keep the diagnostic run entirely in memory.
pads()
village()
openAir()
install()
bpy.context.view_layer.update()
pickStreet()
report()

# Verify the generated instance graph and find a street view without rendering.
def check_instances():
 dg=bpy.context.evaluated_depsgraph_get()
 observed=Counter()
 err=[]
 names={o.name for o in fittings.objects}
 for rec in dg.object_instances:
  if rec.is_instance and rec.object.name in names:
   observed[rec.parent.name]+=1
 for parent in list(wards.objects)+list(remnants.objects):
  if observed[parent.name]!=len(parent.data.vertices):err.append((parent.name,observed[parent.name],len(parent.data.vertices)))
 log('INSTANCES',sum(observed.values()),err[:4])
 assert not err
 dump(P/'instances.json',observed)
check_instances()
