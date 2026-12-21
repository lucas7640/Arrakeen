from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils.bvhtree import BVHTree
folder=out/'Homecoming17'
p=np.load(folder/'tracks.npz')['p']
N=s.frame_end
assert N==5760 and s.render.fps==24
s.frame_set(1)
rigs=[D.objects[n] for n in ['Passage | Airframe','Return | Duncan']+['Return | Escort '+str(i) for i in range(1,5)]]
def values(o,k,start=1,end=N):
 ad=o.animation_data
 fs=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
 return np.array([[f.evaluate(j) for j in range(start,end+1)] for f in fs if f.data_path==k]).T
def read(o,a=1,b=N):return (values(o,'location',a,b)-[X,Y,0])*U
p=np.array([read(o) for o in rigs])
markers=sorted(s.timeline_markers,key=lambda m:m.frame)
cam=[]
for i,m in enumerate(markers):
 o=m.camera;a=m.frame;e=markers[i+1].frame-1 if i+1<len(markers) else N
 s.frame_set(a);assert s.camera==o
 cam.append(read(o,a,e) if o.parent is None else p[0,a-1:e])
assert len(markers)==38
cam=np.vstack(cam)
print('Camera cut count',len(markers))
ad=D.materials['Atlas • position and heading'].node_tree.nodes
assert next(n for n in ad if n.type=='TEX_IMAGE').image.packed_file
for f in range(1,N,113):
 s.frame_set(f);at=rigs[0];uv=ad['Aircraft to chart'].inputs['Location'].default_value
 assert np.linalg.norm(np.array(uv[:2])-.5-p[0,f-1,:2]/49152)<1.e-5
 assert abs(ad['Aircraft to chart'].inputs['Rotation'].default_value[2]-at.rotation_euler.z)<1.e-4
 assert np.linalg.norm(np.array(unit(D.objects['Kestrel | Camera follower'].matrix_world.translation))-p[0,f-1])<.01
print('Atlas tracking and lead craft checked every 113 frames')
gap=min(np.min(np.linalg.norm(i-j,axis=1)) for k,i in enumerate(p) for j in p[:k])
print('Formation minimum',gap)
assert gap>32
cloud=[]
for c in D.collections:
 if not c.name.startswith(('111 |','112 |')):continue
 for o in c.objects:
  arr=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',arr)
  cloud.append((arr.reshape(-1,3)-[X,Y,0])*U)
cloud=np.vstack(cloud);pclose=p[p[:,:,2]<40]
print('Closest apartments with low approach',len(cloud),min(np.min(np.linalg.norm(cloud[:,:2]-pt[:2],axis=1)) for pt in pclose[::3]))
root=D.objects['Meridian | Landing controls']
s.frame_set(1)
vs=np.array([root.matrix_world.inverted()@o.matrix_world@v.co for o in D.collections['95 | Meridian - animated transport'].all_objects if o.type=='MESH' for v in o.data.vertices])*U
ship=np.array([unit(root.matrix_world.translation)]*N);ship[:,2]=values(root,'location')[:,0]*U
local=(p-ship)@np.array(root.matrix_world.to_3x3())
shgap=np.min(np.linalg.norm(np.maximum(np.maximum(vs.min(0)-local,local-vs.max(0)),0),axis=2))
print('Minimum moving civilian ship box separation',shgap)
print('Dome clearance',R-np.linalg.norm(p,axis=-1).max())
print('Lift separation',np.linalg.norm(p-read(D.objects['Tern • control']),axis=-1).min())
print('Harvester separation',np.linalg.norm(p-read(D.objects['Collector • inbound control']),axis=-1).min())
print('landing heights',p[:,-1,2]-1.70802)
print('minimum from deck',p[:,:,2].min(axis=1)-1.70802-[23.35]*2 if False else p[:,:,2].min(axis=1)-1.70802-np.array([23.35]*2+[45]*4))
exclude=['102','111','112','95','260','230','231','212','303','307']
exclude+=list(map(str,range(261,290)))+list(map(str,range(310,322)))
for o in D.objects:
 if o.name in ['L1 | Formation','L2 | Formation','Passage | Airframe','Kestrel | Camera follower']:
  for child in o.children_recursive:child.hide_render=True
s.frame_set(1)
v=[];tri=[];where=[]
track=np.concatenate((p,cam[None,:,:]),axis=0)
for o in s.objects:
 if o.type!='MESH' or o.hide_render or o.name.startswith(('Kit |','Sky shell')) or any(c.name.split(' |')[0] in exclude or c.hide_render for c in o.users_collection):continue
 a=np.array(o.matrix_world);bounds=np.array([unit(o.matrix_world@Vector(x)) for x in o.bound_box]);low=bounds.min(0);high=bounds.max(0)
 if high[2]<16 or not o.users_collection[0].name.startswith('308') and not np.any(np.all((track[:,::6]>low-200)&(track[:,::6]<high+200),axis=-1)):continue
 n=len(v);vs=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',vs)
 v.extend(((vs.reshape(-1,3)@a[:3,:3].T+a[:3,3]-[X,Y,0])*U).tolist())
 m=o.data.loop_triangles;fs=np.empty(len(m)*3,np.int32);m.foreach_get('vertices',fs);tri.extend((fs.reshape(-1,3)+n).tolist());where.extend([o.name]*len(m))
print('BVH',len(v),len(tri),flush=True)
b=BVHTree.FromPolygons(v,tri,all_triangles=True)
for i,a in enumerate(track):
 hits={}
 for j,q in enumerate(a):
  pt,n,idx,d=b.find_nearest(q,110)
  if pt is None:continue
  k=where[idx];hits[k]=min((round(d,3),round(j/24,2)),hits.get(k,(1e5,0)))
 print(i,sorted(hits.items(),key=lambda o:o[1])[:5],flush=True)

print("side view", [(i,where[k],round(d,1)) for i in range(5640,5688,4) for _,_,k,d in [b.find_nearest(cam[i])]])
print('Gate lattice test')
for x in range(-70,71,2):
 for z in range(1,99,3):
  pt,_,idx,d=b.ray_cast((x,8245,z),(0,1,0),145)
  assert pt,(x,z)
print('All 2343 rays across north opening blocked')
print('Flight samples',p.shape)
(folder/'path.json').write_text(json.dumps(np.round(p[:,::12,:],2).tolist(),separators=(',',':')))
