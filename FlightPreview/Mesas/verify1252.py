from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
W=out/'Cinder125'; W.mkdir(exist_ok=True)
source=out/'Arrakis_1_24_0_Bastion.blend'
DEST=out/'Arrakis_1_25_2_Cinder.blend'
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
def verify():
 assert Path(D.filepath)==source
 assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((out/'Bastion124/verification.json').read_text())['sha256']
import bpy,hashlib,numpy as np
from pathlib import Path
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

from mathutils import Matrix
import json
def digest():
 s=bpy.context.scene
 old={}
 for o in s.objects:
  if o.type!='MESH': continue
  values=np.empty(3*len(o.data.vertices),np.float32)
  o.data.vertices.foreach_get('co',values)
  old[o.name]=[hashlib.sha256(values.tobytes()).hexdigest(),np.array(o.matrix_world).round(5).tolist(),o.hide_render,len(o.data.polygons)]
 return old
def count(i):
 return sum(len(o.data.vertices) for c in bpy.data.collections if c.name.startswith(str(i)+' |') for o in c.objects if o.type=='MESH')


def qa():
 report=json.loads(s['Bastion manifest'])
 assert report['version']=='1.24.0'
 assert len([o for o in geo(gid(394))])==6
 assert len(geo(gid(392)))==26 and len(report['bays'])==30
 assert len({o.data for o in geo(gid(392))})==1
 # Conservative envelope check. Reject faces whose bounding box intrudes into the aircraft volume.
 def limits(objects):
  lo=[];hi=[]
  for o in objects:
   a=pts(o)
   if not len(a):continue
   d=o.data;ind=np.empty(len(d.loops),np.int32);d.loops.foreach_get('vertex_index',ind)
   begin=np.empty(len(d.polygons),np.int32);d.polygons.foreach_get('loop_start',begin)
   if len(begin):
    lo.append(np.minimum.reduceat(a[ind],begin,axis=0));hi.append(np.maximum.reduceat(a[ind],begin,axis=0))
  return np.vstack(lo),np.vstack(hi)
 def intersects(bounds,mn,mx):
  lo,hi=bounds
  return ((lo<mx).all(axis=1)&(hi>mn).all(axis=1)).sum()
 shell=limits(geo(gid(391))+geo(gid(304)))
 dims=report['parked_dimensions']
 for bay in report['bays']:
  x,y,z=bay['center']
  # Includes the door threshold and the space between the frame and the stored hull.
  assert intersects(shell,[x-11.4,7775,z+.14],[x+11.4,7806.5,z+7])==0,bay
  assert intersects(shell,[x-10.55,y-9,z-.004],[x+10.55,y+9,z+4.12])==0,bay
  assert intersects(shell,[x-1,y-1,z+9],[x+1,y+1,z+18])>0
  assert intersects(shell,[x-1,y-1,z-.51],[x+1,y+1,z])>0
  actual=[o for o in geo(gid(392)) if o['slot']==bay['bay']]
  assert len(actual)==int(not bay['vacant'])
  if actual:
   c=pts(actual[0]);assert np.allclose(np.ptp(c,axis=0),dims,atol=.005)
   assert abs(c[:,2].min()-z)<.002
 print('All 30 doorways and aircraft volumes clear',flush=True)
 # Swept clearance of the published harvester axes against the new plant.
 new=json.loads(s['Cinder manifest'])
 assert new['version']=='1.25.2'
 assert len(geo(gid(403)))==34 and len(set(new['lanes']))==8
 assert len(geo(gid(407)))==44 and len(new['garages'])==34
 garages=limits(geo(gid(402)))
 for g in new['garages']:
  x,y,z=g['center']
  d=1 if y>7785 else -1
  assert not intersects(garages,[x-12.5,y-19.1,z+.14],[x+12.5,y+19.1,z+12.5])
  assert intersects(garages,[x-1,y-1,z+19],[x+1,y+1,z+25])
  assert not intersects(garages,[x-12.5,min(y,y-d*102),z+.14],[x+12.5,max(y,y-d*102),z+12.5])
  q=next(o for o in geo(gid(403)) if o['bay']==g['index'])
  assert np.allclose(unit(q.location),g['staged'],atol=.01,rtol=0)
  a=pts(q)
  assert np.all(np.ptp(a,axis=0)<[24,37,12.3])
 print('Rooks',len(geo(gid(403)))+len(geo(gid(394))),'garage fit checked',len(new['garages']))
 addition=limits(geo(gid(404))+geo(gid(405))+geo(gid(406)))
 for x in new['lanes'][2:]:
  assert not intersects(addition,[x-22,-15036,32.33],[x+22,-14664,61]),x
 for q in gid(407).objects:
  if q.type=='EMPTY':
   p=np.vstack([pts(o) for o in q.children])
   assert np.min(p[:,2])>32.28 and np.min(p[:,2])<32.42
   assert np.ptp(p[:,0])<42 and np.ptp(p[:,1])<82
 print('Six west lanes clear, plus two original reception lanes')
 works=limits(geo(gid(395))+geo(gid(396))+geo(gid(404))+geo(gid(405))+geo(gid(406))+geo(gid(407)))
 def trajectory(name):
  ad=D.objects[name].animation_data
  fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
  curves={f.array_index:f for f in fc if f.data_path=='location'}
  return (np.array([[curves[k].evaluate(j) for k in range(3)] for j in range(1,s.frame_end+1)])-[X,Y,0])*U
 def swept(name,off,high):
  path=trajectory(name)
  lo,hi=works
  mask=(lo<path.max(0)+high).all(axis=1)&(hi>path.min(0)+off).all(axis=1)
  bounds=lo[mask],hi[mask]
  for j in range(0,len(path),6):
   cut=path[j:j+7]
   if intersects(bounds,cut.min(axis=0)+off,cut.max(axis=0)+high):
    for k in range(len(cut)):
     mm=cut[k:k+2].min(axis=0)+off
     mx=cut[k:k+2].max(axis=0)+high
     hits=(bounds[0]<mx).all(axis=1)&(bounds[1]>mm).all(axis=1)
     if hits.any():
      raise ValueError((name,j+k+1,mm,mx,bounds[0][hits][:2],bounds[1][hits][:2]))
  print('Swept clear',name,len(path))
 swept('Collector • inbound control',[-21,-41,0],[21,41,28])
 swept('Tern • control',[-52,-55,-6.5],[52,55,21])
 swept('Tern • control',[-10,-19,-43],[10,19,0])
 assert not intersects(works,[4828,-14479,32.18],[4870,-14394,61])
 report['descent_check_frames']=s.frame_end
 print('Recovery lanes and lift clear',flush=True)
 tags=[]
 for i in (204,221):
  cs=[o for o in geo(gid(i)) if 'curtain' in o.name and 'Chalk coping' in o.name]
  assert len(cs)==2
  tags.append(round(max(pts(o)[:,2].max() for o in cs)))
 assert tags==[142,160]
 # Evaluate each recorded flight location over the two gate runs, at the original cadence.
 tracks=np.load(out/'Wards123/tracks.npy')
 clear=[]
 for j,xy in enumerate([(-8059,0),(8315,0)]):
  y,x=xy
  region=tracks[(abs(tracks[:,:,1]-y)<135)&(abs(tracks[:,:,0]-x)<1250)]
  gap=float(region[:,2].min())-report['gate_tops'][j]
  assert gap>40;clear.append(round(gap,2))
 names=['Passage | Airframe','Return | Duncan']+['Return | Escort '+str(i) for i in range(1,5)]
 assert np.allclose(tracks,np.array([trajectory(n) for n in names]),rtol=0,atol=.002)
 # Sample clearance from new architecture at each flight frame, sweeping successive centers.
 buffs=[]
 for i in (227,358,391,392,393,394,395,396,397,398,401,402,403,404,405,406,407):
  targets=geo(gid(i))
  bounds=limits(targets)
  margin=np.array([14.6,14.6,6.5])
  lower=bounds[0].min(axis=0)-margin
  upper=bounds[1].max(axis=0)+margin
  for t,path in enumerate(tracks):
   fids=np.where(((np.minimum(path[:-1],path[1:])<=upper).all(axis=1)&(np.maximum(path[:-1],path[1:])>=lower).all(axis=1)))[0]
   if len(fids)==0:continue
   low,high=bounds
   sample=path[np.r_[fids,fids+1]]
   use=(low<sample.max(0)+margin).all(axis=1)&(high>sample.min(0)-margin).all(axis=1)
   if not use.any():continue
   tt=low[use],high[use]
   for q in fids:
    a,b=path[q:q+2]
    if intersects(tt,np.minimum(a,b)-margin,np.maximum(a,b)+margin)>0:
     buffs.append([i,t,int(q),a.tolist()]);break
 print('Flight compared with added objects',len(buffs),buffs[:8],flush=True)
 assert not buffs
 report.update(new_architecture_clearance={'frames':len(tracks[0]),'paths':len(tracks),'buffer_half_extents_m':margin.tolist(),'flagged':len(buffs)})
 report.update(checked_bays=30,gate_center_height_margin=clear,parked=26)
 report.update(new)
 return report

verify()
before=snapshot();d0=digest()
bpy.ops.wm.open_mainfile(filepath=str(DEST),use_scripts=False)
s=bpy.context.scene
assert before==snapshot()
d1=digest()
print('Identical actions, handles, timing and cameras',len(D.actions),len(s.timeline_markers))
report=qa()
allowed={o.name for i in (227,358) for o in geo(gid(i))}
changes=[name for name in d0 if d0[name]!=d1.get(name)]
issues=[name for name in changes if name not in allowed]
print('Mesh changes',len(changes),'unexpected',len(issues),issues[:10])
assert not issues
assert sum(len(o.data.vertices) for o in s.objects if 'settlement module' in o)==31653
assert hashlib.sha256(source.read_bytes()).hexdigest()==report['source_sha256']
report.update(original_unchanged_meshes=len(d0)-len(changes),markers=len(s.timeline_markers),actions=len(D.actions),animation_sha256=before[-1],checkpoint=DEST.name,bytes=DEST.stat().st_size,sha256=hashlib.sha256(DEST.read_bytes()).hexdigest())
(W/'verification.json').write_text(json.dumps(report,indent=2))
print('Verified',len(d0)-len(changes),'remaining original meshes, file bytes',DEST.stat().st_size)
