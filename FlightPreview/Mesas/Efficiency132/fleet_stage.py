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
def fingerprint(e):
 d=e.data
 buf=hashlib.sha256()
 def add(seq,n,k,t):
  v=np.empty(len(seq)*k,t);seq.foreach_get(n,v);buf.update(v.tobytes())
 add(d.vertices,'co',3,'f');add(d.polygons,'loop_total',1,'i')
 add(d.loops,'vertex_index',1,'i');add(d.polygons,'material_index',1,'i')
 add(d.polygons,'use_smooth',1,'?')
 for uv in d.uv_layers:
  buf.update(uv.name.encode());add(uv.data,'uv',2,'f')
 for a in d.color_attributes:
  buf.update((a.name+a.domain+a.data_type).encode());add(a.data,'color',4,'f')
 materials=[sl.material.name if sl.material else '' for sl in e.material_slots]
 buf.update(str(materials).encode())
 normal=np.empty(len(d.corner_normals)*3,'f');d.corner_normals.foreach_get('vector',normal)
 return dict(geometry=buf.hexdigest(),normals=hashlib.sha256(normal.tobytes()).hexdigest(),triangles=len(d.loops)-2*len(d.polygons),transform=np.array(e.matrix_world).tolist(),vertices=len(d.vertices),corners=len(d.loops))
def save(dest):
 assert not dest.exists(),dest
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
 stamp('SAVED',dest,dest.stat().st_size)
def verify():
 bpy.context.view_layer.update()
 report=json.loads((W/'sharing.json').read_text('utf8'))
 assert json.loads(json.dumps(snapshot()))==report['animation']
 dg=bpy.context.evaluated_depsgraph_get()
 cache={}
 for name,row in report['originals'].items():
  o=D.objects[name];e=o.evaluated_get(dg)
  if e.data not in cache:cache[e.data]=fingerprint(e)
  f=dict(cache[e.data],transform=np.array(e.matrix_world).tolist())
  assert all(row[k]==v for k,v in f.items()),(name,[k for k,v in f.items() if v!=row[k]])
 assert len(cache)==len(report['groups'])
 assert all(os.path.exists(bpy.path.abspath(l.filepath)) for l in D.libraries)
 stamp('Verified',len(report['originals']),len(cache),s.statistics(bpy.context.view_layer))
verify()

from mathutils.bvhtree import BVHTree
from mathutils import Matrix
dest=root/'Arrakis_1_32_1_Efficiency_Fleet.blend'
assert Path(D.filepath)==root/'Arrakis_1_32_0_Efficiency.blend' and not dest.exists()
def cg(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def points(o):
 a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a)
 t=np.array(o.matrix_world);return (a.reshape(-1,3)@t[:3,:3].T+t[:3,3]-[X,Y,0])*U
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
old=geo(cg(53))+geo(cg(96))+geo(cg(97))+geo(cg(98))
assert len(old)==44
ctl=D.objects['Meridian | Landing controls']
assert all(o.parent==ctl or o.name.startswith(('Guild | 0 |','Guild | 3 |')) for o in old)
data=dict(assets=[],retired=[o.name for o in old],source=Path(D.filepath).name,checks={},ships={})
anim=snapshot();orig=s.frame_current
for o in old:o.hide_render=True;o.hide_viewport=True;o.hide_set(True)
hub=group('452 | Efficiency • spaceport arrivals')
def asset(key,file,tag,variant=''):
 src=root/'Fleet116'/(file+'.blend')
 col=group(key+' • '+tag,hub)
 with D.libraries.load(str(src),link=False) as (a,b):
  b.objects=[o for o in a.objects if o.startswith(tag+' | ') and ((' | '+variant+' | ') in o if variant else ' | second | ' not in o and all((' | '+t+' | ') not in o for t in ['Caravan sandstone','Old ivory','Emerald house']))]
 srcobjs=[o for o in b.objects if o]
 m=next(o for o in srcobjs if o.type=='EMPTY' and o.name.endswith('Root'))
 assert not m.parent and len(srcobjs)=={'West':7,'East':7,'Lower':15,'Arrival 04':13}[key],(key,[o.name for o in srcobjs])
 for o in srcobjs:
  assert not o.animation_data and (o==m or (o.type=='MESH' and o.parent==m))
  col.objects.link(o);o.hide_render=False;o.hide_viewport=False
  if o.type=='MESH':
   assert not o.modifiers and all(sl.material for sl in o.material_slots)
 m.name='132 | '+key+' • '+tag
 m.location=(0,0,0);m.rotation_euler=(0,0,0);m.scale=(1,1,1)
 m['Source asset']=str(src.relative_to(root))
 data['assets'].append(dict(key=key,file=str(src.relative_to(root)),sha256=hashlib.sha256(src.read_bytes()).hexdigest(),parts=len(srcobjs)-1,controller=m.name))
 return m,col
east=asset('East','Guild/Guild_v04','Guild carrier v04')
west=asset('West','Guild/Guild_v04','Guild carrier v04','Old ivory')
freight=asset('Lower','Freighter/Freighter_v03','Supply freighter v03')
lux=asset('Arrival 04','Luxury/Lux_v04','Luxury ornithopter v04')
for (m,c),x in [(east,5889),(west,4481)]:
 m.location=pos(x,-5060,105.74505);m.rotation_euler.z=pi/2
m=freight[0];m.parent=ctl;m.matrix_parent_inverse=Matrix.Identity(4);m.rotation_euler.z=-pi/2;m.location.z=.00505/U
ang=7*pi/6
lux[0].location=pos(5185+422*cos(ang),-3910+422*sin(ang),73.64505);lux[0].rotation_euler.z=ang
s.frame_set(5760);bpy.context.view_layer.update()
def tree(o):
 verts=points(o)
 return BVHTree.FromPolygons(verts.tolist(),[p.vertices[:] for p in o.data.polygons])
pads={i:[(o,tree(o)) for o in geo(cg(i))] for i in (326,324)}
def ground(x,y,height,i):
 hits=[(hit[0].z,o.name) for o,t in pads[i] if (hit:=t.ray_cast((x,y,height+.5),(0,0,-1),2))[0] is not None]
 return max(hits) if hits else (-999,'VOID')
for key,(m,c),i,r in [('East',east,326,338),('West',west,326,338),('Lower',freight,326,338),('Arrival 04',lux,324,147)]:
 q=np.vstack([points(o) for o in geo(c)])
 x,y,h=unit(m.matrix_world.translation)
 assert abs(q[:,2].min()-h)<.01,(key,h,q.min(0))
 v=q[q[:,2]<h+.002]
 floor=np.array([ground(a,b,h,i)[0] for a,b in v[:,:2]])
 radial=np.linalg.norm(q[:,:2]-[x,y],axis=1)
 result=dict(center=[x,y,h],dimensions=np.ptp(q,axis=0).tolist(),edge_margin_m=float(r-radial.max()),lowest_samples=len(v),contact=[float(floor.min()),float(floor.max())],materials=sorted(set(sl.material.name for o in geo(c) for sl in o.material_slots)))
 stamp(key,{k:v for k,v in result.items() if k!='materials'})
 assert floor.min()>h-.00015 and floor.max()<h+.00015 and radial.max()<r,(key,h,radial.max())
 data['ships'][key]=result
# Check for surrounding set pieces crossing the vehicles above the landing surfaces at touchdown.
ships=[east,west,freight,lux]
for m,c in ships:
 q=np.vstack([points(o) for o in geo(c)])
 low=q.min(0);low[2]+=.22;high=q.max(0)
 shiptrees=[tree(o) for o in geo(c)]
 collisions=[];own=set(geo(c))
 for o in s.objects:
  if o.type!='MESH' or o.hide_render or o in own or o.hide_viewport:continue
  t=np.array(o.matrix_world);b=(np.array(o.bound_box)@t[:3,:3].T+t[:3,3]-[X,Y,0])*U
  if np.any(b.max(0)<low) or np.any(b.min(0)>high):continue
  if not o.data.polygons:continue
  t=tree(o)
  if any(a.overlap(t) for a in shiptrees):collisions.append(o.name)
 data['checks'][m.name]=collisions
 stamp('overlap',m.name,collisions[:12])
 assert not collisions
data['descent']=[]
for f in (1,1320,1824,2660,5070,5640,5760):
 s.frame_set(f)
 assert (freight[0].matrix_world.translation-ctl.matrix_world.translation-Vector((0,0,.00505/U))).length<.001
 data['descent'].append([f,*unit(freight[0].matrix_world.translation)])
s.frame_set(orig)
assert snapshot()==anim
s['Arrivals 1.32']=json.dumps(dict(placements=data['assets'],report='Efficiency132/vehicles.json'))
dump(W/'vehicles.json',data)
save(dest)
