from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils.bvhtree import BVHTree
folder=out/'Terrace110'
scale19=600/1001.39996338
def fingerprint():
 h=hashlib.sha256()
 for m in sorted(s.timeline_markers,key=lambda m:m.frame):h.update(str((m.name,m.frame,m.camera.name if m.camera else None)).encode())
 for act in sorted(D.actions,key=lambda o:o.name):
  if act.users==0: continue
  for layer in act.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for c in bag.fcurves:
      h.update(str((act.name,c.data_path,c.array_index)).encode())
      a=np.empty(2*len(c.keyframe_points),np.float32)
      for key in ('co','handle_left','handle_right'):
       c.keyframe_points.foreach_get(key,a);h.update(a.tobytes())
 return h.hexdigest()
print('keyframe digest',fingerprint())
assert fingerprint()=='259c85993359975d827377de70cf773c5ccf2241c508de087aa1fff72216c332'

N=s.frame_end
assert N==5760 and s.render.fps==24
s.frame_set(1)
def groupid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def world(o):return np.array([unit(o.matrix_world@v.co) for v in o.data.vertices])
def local(p):
 t=pi/18;return p@np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]])
def envelope(c):return np.concatenate([world(o) for o in groupid(c).objects if o.type=='MESH' and not o.hide_render])
def byMat(c,s):return next(o for o in groupid(c).objects if not o.hide_render and o.type=='MESH' and o.data.materials[0].name.endswith(s))
p0=world(byMat(324,'| Slate'))[:8,:2];edges=np.linalg.norm(p0-np.roll(p0,1,axis=0),axis=1)
mid=world(byMat(325,'| Umber paving'))[:8,:2].mean(0)
print('Octagon sides',edges,'midpoint',p0.mean(0),'concourse',mid,'offset m',np.linalg.norm(p0.mean(0)-mid))
assert np.ptp(edges)<.003 and np.linalg.norm(p0.mean(0)-mid)<.003
for c,n in [(324,6),(326,3)]:
 o=byMat(c,'| Basalt')
 a=world(o)[:n*192,:].reshape(n,192,3)[:,:96,:2]
 r=a.mean(axis=1);rr=np.linalg.norm(a-r[:,None,:],axis=2).mean(axis=1)
 print(c,'centres',r.round(2).tolist(),'radii',rr.round(2))
 assert min(np.linalg.norm(i-j) for k,i in enumerate(r) for j in r[:k])>rr.max()*2
 if c==324:
  assert np.ptp(np.linalg.norm(r-p0.mean(0),axis=1))<.005
  assert min(abs(r[:,1]+3910)-rr)>55
print('Door aperture')
for f in (1,4165,4625,5760):
 s.frame_set(f)
 left,right=sorted([local(world(o)) for o in groupid(42).objects if not o.hide_render and o.type=='MESH'],key=lambda a:a[:,0].mean())
 w=right[:,0].min()-left[:,0].max()
 print(f,'opening',w,'total',right[:,0].max()-left[:,0].min(),'height',np.ptp(left[:,2]))
 if f==1:assert abs(w)<.002 and abs(np.ptp(left[:,2])-80*scale19)<.003
 if f==4625:assert abs(w-40*scale19)<.004
assert not any(not o.hide_render for i in [163,164,181] for o in groupid(i).objects)
print('tower',envelope(321)[:,2].max(),'height and setback',local(envelope(322)).min(0))
a=D.objects['Meridian | Landing controls'];print('Guild touchdown',unit(a.matrix_world.translation))
assert abs(unit(a.matrix_world.translation)[2]-1.74)<.01
for i,x in enumerate([4481,5185,5889]):
 obs=groupid(95).all_objects if i==1 else [o for o in groupid(53).objects if (' | 3 |' in o.name)==(i==0)]
 pts=np.concatenate([world(o) for o in obs if o.type=='MESH' and not o.hide_render])
 r=np.linalg.norm(pts[:,:2]-[x,-5060],axis=1).max()
 print(x,'occupied radius',r,'zmin',pts[:,2].min())
 assert r<338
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
 if not c.name.startswith(('111 |','112 |','333 |')):continue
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
exclude=['333','327','102','111','112','95','260','230','231','212','303','307']
exclude+=list(map(str,range(261,290)))+list(map(str,range(310,321)))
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
 print(i,sorted(hits.items(),key=lambda o:o[1])[:2],flush=True)

print("side view", [(i,where[k],round(d,1)) for i in range(5640,5688,4) for _,_,k,d in [b.find_nearest(cam[i])]])
print('Gate lattice test')
for x in range(-70,71,2):
 for z in range(1,99,3):
  pt,_,idx,d=b.ray_cast((x,8245,z),(0,1,0),145)
  assert pt,(x,z)
print('All 2343 rays across north opening blocked')
print('Flight samples',p.shape)


# A dedicated clearance audit for the new palace only, in local metres.
rot=pi/18
rt=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def loc(a):return a@rt
def gid(i):return groupid(i)
def pts(o):return world(o)
def tree_for(*args,omit=()):
 v=[];tri=[];names=[]
 for j in args:
  for o in gid(j).objects:
   if o.type!='MESH' or o.hide_render or o.name.endswith(omit):continue
   start=len(v);v.extend(loc(pts(o)).tolist());tri.extend([tuple(start+i for i in t.vertices) for t in o.data.loop_triangles]);names.extend([o.name]*len(o.data.loop_triangles))
 return BVHTree.FromPolygons(v,tri,all_triangles=True),names
k=600/1001.4;dy=1000*(1-k)
def ys(y):return dy+k*y
z=443*k

h,ids=tree_for(341,342,343,344,345)
for i,a in enumerate(track):
 best=(1e5,)
 for j,u in enumerate(loc(a)):
  hit,nn,idx,d=h.find_nearest(u,best[0])
  if hit is not None:best=min(best,(round(d,3),j+1,ids[idx]))
 print('New geometry • nearest root',i,best)
 assert best[0]>25 if i!=6 else best[0]>4
for a in (321,331,305,165,103,323,42,336):
 print('unchanged',a,hashlib.sha256(np.round(envelope(a),3).astype('f').tobytes()).hexdigest()[:20])
o=byMat(341,'• Body')
q=loc(world(o))[:16].reshape(2,8,3)
angles=[]
for i in range(8):
 a,b=q[0,i],q[0,(i+1)%8];r=q[1,i];v=b-a
 run=abs((r-a)[0]*v[1]-(r-a)[1]*v[0])/np.linalg.norm(v[:2])
 angles.append(degrees(atan2(r[2]-a[2],run)))
print('Slope angles',np.round(angles,4));assert max(abs(np.array(angles)-45))<.003
assert abs(envelope(321)[:,2].max()-600)<.002
s.frame_set(5760)
for i in range(2):
 deck,names=tree_for(305)
 u=loc(p[i,-1]);hit,_,idx,d=deck.ray_cast(u,(0,0,-1));print('Lower pad',i,u,hit,names[idx])
 assert abs(hit.z-23.35)<.04 and abs(d-1.70802)<.05
for x in [-55,0,55]:
 for angle in np.arange(36)*pi/18:
  point=(x+18.7*cos(angle),834+18.7*sin(angle),197.13)
  assert h.ray_cast(point,(0,0,1),200)[0] is None
for x in np.linspace(-81,81,10):
 for altitude,vector,expect in [(171,(0,0,-1),157),(171,(0,0,1),183)]:
  deck,names=tree_for(342)
  hit=deck.ray_cast((x,846,altitude),vector,40)[0]
  assert hit and abs(hit.z-expect)<.004
print('PASS • three open disks, ten seated shafts, paired arrivals, original 600 m tower')
