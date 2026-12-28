from pathlib import Path
import bpy,bmesh,sys,os,json,math,hashlib,time
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as project
D=bpy.data;S=bpy.context.scene;P=Path(__file__).resolve().parent;R=P.parent
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def xyz(o,ev=False):
 if ev:o=o.evaluated_get(dg)
 m=np.array(o.matrix_basis if o.hide_viewport and not o.parent else o.matrix_world)
 v=np.empty(len(o.data.vertices)*3,dtype='f')
 o.data.vertices.foreach_get('co',v)
 return 1000*(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def get(name):return D.objects['C 167 | '+name]
def ispart(o):return not o.hide_render and ((o.name.startswith('C 167 | ') and not ('Recess' in o.name or 'Hex fastener' in o.name)) or o.name=='Socket collar' or o.name.startswith('32b | '))
def sideframe(g):
 sf='' if g==1 else '.001'
 v=xyz(get('Wrap'+sf+' (2.8)'))
 c=v.mean(0);up=np.linalg.svd(v-c,full_matrices=False)[2][0];up*=np.sign(up[2])
 y=norm(np.array([0,1,0])-up*up[1]);x=np.cross(y,up);x*=np.sign(x[0])*g
 return c,np.stack((x,y,up),axis=1),sf
def info(v):return ' '.join(str(x.round(2)) for x in ((v.min(0)+v.max(0))*.5, v.min(0),v.max(0)))
def tree(o,ev=True):
 v=xyz(o,ev)
 ob=o.evaluated_get(dg) if ev else o
 f=np.empty(len(ob.data.loop_triangles)*3,dtype=np.int32)
 ob.data.loop_triangles.foreach_get('vertices',f)
 return BVHTree.FromPolygons(v.tolist(),f.reshape(-1,3).tolist(),all_triangles=True)
def pixel(p):
 v=project(S,S.camera,Vector(p/1000))
 return np.array([v.x*960,(1-v.y)*540])

data=json.loads((P/'control_detail.json').read_text())
cand=D.filepath.endswith('v32c.blend')
label='c' if cand else 'a'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==(data['sha256'] if cand else '560ec40c2259754e67ecbe77d1146714262d667233fdafbe27c692dfab8642f3')
assert S.frame_current==1 and S.frame_start==1 and S.frame_end==250
assert S.render.threads_mode=='AUTO' and S.eevee.taa_render_samples==64
prior=P.parents[1]/'work'/'audit.py'
scope={'__file__':str(P/'check.py')}
exec(compile(prior.read_text(encoding='utf-8-sig'),str(prior),'exec'),scope)
assert all(o.hide_viewport and o.hide_render for o in [get(f'{n}.{k:03d}') for n in ('Recess','Hex fastener') for k in range(4,8)])
audit=json.loads((P/('Ornithopter_v32'+label+'_audit.json')).read_text(encoding='utf8'))
if cand:
 orig=json.loads((P/'Ornithopter_v32a_audit.json').read_text(encoding='utf8'))
 for k,items in orig.items():
  changed=[j for j in items if items[j]!=audit[k].get(j)]
  added=set(audit[k])-set(items)
  print('AUDIT',k,len(items),'changed',len(changed),changed[:2],'new',len(added),flush=True)
  if k=='slots':
   assert set(changed)==set(data['material_changes'])
   for key in changed:
    assert [items[key][0],audit[k][key][0]]==data['material_changes'][key] and ispart(D.objects[key])
  else:assert not changed
  if k=='materials':assert added==set(data['shaders'])
  else:assert not added
  assert not set(items)-set(audit[k])
 assert all(D.materials[n].node_tree.nodes.get('Material Output').inputs['Displacement'].is_linked==False for n in data['shaders'])
def box(o):
 e=o.evaluated_get(dg)
 vs=np.array([e.matrix_world@Vector(v) for v in e.bound_box])*1000
 return vs.min(0),vs.max(0)
def near(a,b):
 return (a[1]>=b[0]).all() and (b[1]>=a[0]).all()
targets=sorted([o for o in S.objects if ispart(o) and o.type=='MESH'],key=lambda o:o.name)
vol={o:box(o) for o in targets}
others=[ob for ob in S.objects if ob.type=='MESH' and not ob.hide_render and not ob.hide_viewport and not ispart(ob)]
outside={o:box(o) for o in others}
ts={o:tree(o) for o in targets}
def overlap(a,b):return len(ts[a].overlap(ts[b]))
touching={}
for i,ob in enumerate(targets):
 for ob2 in targets[i+1:]:
  if near(vol[ob],vol[ob2]):
   n=overlap(ob,ob2)
   if n:touching[ob.name+' with '+ob2.name]=n
contacts={};scanned=[]
for other,b in outside.items():
 possible=[o for o in targets if near(vol[o],b)]
 if possible and len(other.evaluated_get(dg).data.vertices):
  scanned.append(other.name);t=tree(other)
  for o in possible:
   n=len(ts[o].overlap(t))
   if n:contacts[o.name+' with '+other.name]=n
contacts=dict(sorted(contacts.items()))
print(label,'Internal contact pairs',len(touching),'external',len(contacts),'nearby',len(scanned),flush=True)
for k in contacts:print(k,contacts[k],flush=True)
eligible={k:hashlib.sha256(xyz(D.objects[k],True).tobytes()).hexdigest() for k in list(sorted(o.name for o in targets))+sorted(scanned)}
result={'internal':touching,'external':contacts,'scanned':sorted(scanned),'evaluated':eligible}
(P/(label+'_contacts.json')).write_text(json.dumps(result,indent=2))
if cand:assert result==json.loads((P/'a_contacts.json').read_text())
track=[o for o in S.objects if (ispart(o) and not o.name.startswith('32b | ')) or o==S.camera or o.name=='Paul at the controls' or (not o.hide_render and o.name.startswith('Paul at the controls | ') and any(t in o.name for t in ['| hands','palm wrapping','sleeve hem','forearm wrapping']))]
track=sorted(track,key=lambda o:o.name)
def mat(ob):return np.array(ob.matrix_world,dtype='f')
poses=[];deltas=[]
ch=[o for o in S.objects if o.name.startswith('32b | ')]
for f in range(1,251):
 S.frame_set(f)
 poses.append(np.stack([mat(o) for o in track]))
 if ch:deltas.append(max(np.abs(mat(o)-mat(o.parent)).max() for o in ch))
S.frame_set(1); poses=np.array(poses)
np.save(P/(label+'_transforms.npy'),poses)
if cand:assert np.array_equal(poses,np.load(P/'a_transforms.npy'))
print('POSES',poses.shape,'unique',len(set(m.tobytes() for m in poses)),flush=True)
meta={'tracked':[o.name for o in track],'pose_count':len(set(m.tobytes() for m in poses)),'frames':len(poses),'max_parent_matrix_error':float(max(deltas,default=0)),'materials':len(data['material_changes'])}
(P/(label+'_check.json')).write_text(json.dumps(meta,indent=2))
