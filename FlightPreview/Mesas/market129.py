from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
from collections import Counter
W=out/'Roads129';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_28_0_Solstice.blend'
DEST=out/'Arrakis_1_29_0_Crossroads.blend'
def geo(c):return [o for o in c.objects if o.type=='MESH' and not o.hide_render]
def verify():
 assert Path(D.filepath)==source and hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((out/'Port127/solstice.json').read_text())['sha256']

verify()
DEST=out/'Arrakis_1_28_1_West_Market.blend'
assert not DEST.exists()
f=out/'Fleet116/Market/Market_v02.blend'
market=group('440 | Souk • v02')
library=group('441 | Market masters',market)
lots=group('442 | Bazaar traders',market)
with bpy.data.libraries.load(str(f),link=False) as (a,b):
 b.meshes=[n for n in a.meshes if n.startswith('Market v02 |')]
print([m.name for m in b.meshes][:6])
asset={}
for name,cnt in (('Souk barrow',15),('Stall wagon',20)):
 pieces=[m for m in b.meshes if name in m.name];assert len(pieces)==cnt,(name,len(pieces))
 v=[];faces=[];inds=[];mats=[];smooth=[]
 for m in pieces:
  k=len(v);base=len(mats);mats.extend(list(m.materials))
  v.extend([tuple(a.co) for a in m.vertices])
  for p in m.polygons:
   faces.append(tuple(i+k for i in p.vertices));inds.append(base+p.material_index);smooth.append(p.use_smooth)
 print(name,len(faces),extent(np.asarray(v)*U))
 assert len(faces) in (4980,4176)
 mesh=D.meshes.new('Market v02 • '+name);mesh.from_pydata(v,[],faces)
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(inds,np.int32));mesh.polygons.foreach_set('use_smooth',np.array(smooth,np.bool_));mesh.update()
 master=obj(library,'Market v02 • '+name,mesh);hide(master)
 ng=D.node_groups['Wards | Bazaar2'].copy();ng.name='Souk • '+name
 next(n for n in ng.nodes if n.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value=master
 asset[name]=ng
for m in b.meshes:
 if m.users==0:D.meshes.remove(m)
rows=defaultdict(list);manifest=[];rnd=random.Random(129)
for z in range(5):
 for ob in sorted(gid(383+z).objects,key=lambda o:o.name):
  n=ob.get('settlement module','')
  if not n.startswith('Bazaar'):continue
  d=ob.data
  md=D.objects['Module • '+n].data
  height=max(v.co.z*U for v in md.vertices if abs(v.co.x)*U>26.95 and v.co.z*U<.5)
  print('bazaar',z,n,len(d.vertices),height,flush=True)
  for i,(x,y,base) in enumerate(pts(ob)):
   a=float(d.attributes['Rotation'].data[i].vector[2])
   sx,sy,sz=d.attributes['Scale'].data[i].vector
   if sy*4.4<2.8:continue
   sign=rnd.choice([-1,1])
   for j in range(1+int(rnd.random()<[.59,.33,.18,.09,.05][z])):
    lv=(i+j+z)%2;name=list(asset)[lv]
    h=a+(pi if sign>0 else 0)
    dx=rnd.uniform(-.72,.72)+(-10 if j==0 else 10)*sx
    dy=sign*(1.34 if lv else 1.79)
    xx=x+dx*cos(a)-dy*sin(a);yy=y+dx*sin(a)+dy*cos(a)
    zz=base+height*sz+.0012
    rows[(z,name)].append((pos(xx,yy,zz),h))
    manifest.append([name,z,float(xx),float(yy),float(zz),h,float(x),float(y),sx,sy])
for (z,name),data in rows.items():
 d=D.meshes.new('Trading row • '+name)
 d.vertices.add(len(data));d.vertices.foreach_set('co',np.array([r[0] for r in data],np.float32).ravel())
 for key,arr in [('Rotation',[(0,0,r[1]) for r in data]),('Scale',[(1,1,1)]*len(data))]:
  att=d.attributes.new(key,'FLOAT_VECTOR','POINT');att.data.foreach_set('vector',np.asarray(arr,np.float32).ravel())
 d.update()
 o=obj(lots,gid(383+z).name.split(' | ')[1]+' • '+name,d)
 o.modifiers.new('Shared v02 • market','NODES').node_group=asset[name];o['traders']=len(data)
print('Market',len(manifest),Counter(m[1] for m in manifest),Counter(m[0] for m in manifest))
(W/'market.json').write_text(json.dumps(manifest))
ship=D.objects['Solstice | Ship and lowered ramp']
assert abs(ship.rotation_euler.z)<.0001
ship.rotation_euler.z=-pi/2
bpy.context.view_layer.update()
print('Ramp',extent(np.vstack([pts(o) for o in geo(gid(434))])))
assert abs(min(pts(o)[:,0].min() for o in geo(gid(434)))-4565)<.02
s['West market']=json.dumps(dict(trailers=len(manifest),source=hashlib.sha256(f.read_bytes()).hexdigest(),face='west'))
assert not DEST.exists(),DEST
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True)
print(DEST,hashlib.sha256(DEST.read_bytes()).hexdigest())

data={}
for k in [101,103,105,114,116,118,131,132,155,161,204,205,221,222,227,228,301,304,325,334,351,358,382,391,393,395,396,398,401,402,404,405,406,153,52,92]:
 for o in geo(gid(k)):
  pts0=pts(o);fs=[]
  for p in o.data.polygons:
   if len(p.vertices)>16:continue
   v=pts0[list(p.vertices)]
   if max(v[:,2])> (37 if k in [222,301,395,396,404,405,406] else 5):continue
   if min(v[:,2])<-.13:continue
   if k!=382 and max(np.ptp(v,axis=0)[:2])<18:continue
   if np.ptp(v[:,2])>.25 and k!=396:continue
   if abs(p.normal.z)<.90:continue
   fs.append([p.index,v.round(3).tolist()])
  if fs:data[str(k)+'/'+o.name]=fs
(W/'faces.json').write_text(json.dumps(data,separators=(',',':')))
print('extracted',len(data))
