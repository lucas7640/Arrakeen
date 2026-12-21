from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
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




def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]
W=out/'Port127'
before=out/'Arrakis_1_27_0_High_Harbour.blend';after=out/'Arrakis_1_28_0_Solstice.blend'
assert Path(D.filepath)==before
bigest=json.loads((W/'verification.json').read_text())
assert hashlib.sha256(before.read_bytes()).hexdigest()==bigest['sha256']
base=snapshot();dd=digest()
def keep353():
 return {o.name:(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),o.parent.name if o.parent else None) for o in gid(353).objects}
was=keep353()
bpy.ops.wm.open_mainfile(filepath=str(after),use_scripts=False)
s=bpy.context.scene
assert base==snapshot() and base[-1]==bigest['inherited_animation_sha256']
now=digest()
changes={k for k in dd if now.get(k)!=dd[k]}
assert changes=={o.name for o in gid(353).objects}
assert keep353()==was
assert all(dd[n][0]==now[n][0] and now[n][2] for n in changes)
assert len(geo(gid(427)))==84
assert len(geo(gid(410)))==241
assert len(geo(gid(430)))==529
assert len({o.data for o in geo(gid(410))})==13
print('New carrier meshes',len(geo(gid(430))),'prior hidden',len(changes),'unchanged',len(dd)-len(changes),flush=True)
root=gid(430);shell=gid(431);vent=gid(432);under=gid(433);cx=5185;cy=-6280

def measures():
 allpts=np.vstack([pts(o) for o in geo(root)])
 print('extent',extent(allpts))
 inside=np.vstack([pts(o) for o in geo(gid(352))])
 mspire=np.linalg.norm(inside[:,:2]-[cx,cy],axis=1).min()
 # nearest point of any spire face is bounded below by projection along its diagonal
 mspire=np.min(np.sum(abs(inside[:,:2]-[cx,cy]),axis=1)/sqrt(2))
 radial=np.linalg.norm(allpts[:,:2]-[cx,cy],axis=1)
 hullrad=np.linalg.norm(np.vstack([pts(o) for o in geo(shell)]+[pts(o) for o in geo(vent)])[:,:2]-[cx,cy],axis=1).max()
 othermax=max(np.linalg.norm(pts(o)[:,:2]-[cx,cy],axis=1).max() for o in geo(under))
 margin=mspire-max(hullrad,othermax)
 print('radius incl trim',hullrad,'shoe reach',othermax,'pier support',mspire,'margin',margin,flush=True)
 assert margin>47 and np.all(radial<644)
 assert abs(allpts[:,2].min()-2.12)<.03 and allpts[:,2].max()<850
 tr=np.load(out/'Wards123/tracks.npy')
 xy=tr[:,:,:2]-[cx,cy];ds=np.linalg.norm(xy,axis=2)
 step=np.linalg.norm(np.diff(xy,axis=1),axis=2).max()
 clear=ds.min()-step-644-22
 print('travel horizontal margin',clear)
 assert clear>20
 return dict(ship_extents=extent(allpts),landing_shoes=4,pier_margin_m=float(margin),ground_radius_m=float(radial.max()),fleet_margin_m=float(clear))
measure=measures()

def limits(obs):
 lo=[];hi=[]
 for o in obs:
  a=pts(o)
  d=o.data;ind=np.empty(len(d.loops),np.int32);d.loops.foreach_get('vertex_index',ind)
  begin=np.empty(len(d.polygons),np.int32);d.polygons.foreach_get('loop_start',begin)
  if len(begin):
   lo.append(np.minimum.reduceat(a[ind],begin,axis=0));hi.append(np.maximum.reduceat(a[ind],begin,axis=0))
 return np.vstack(lo),np.vstack(hi)
lo,hi=limits(geo(gid(420)))
for o in gid(410).all_objects:
 i=o.get('Dray ID')
 if i and i<=3:
  g=np.vstack([pts(k) for k in o.children]);mn=g.min(0);mx=g.max(0)
  over=(lo[:,:2]<mx[:2]).all(axis=1)&(hi[:,:2]>mn[:2]).all(axis=1)
  hit=over&(hi[:,2]>mn[2])&(lo[:,2]<mx[2])
  print('Concourse Dray',i,extent(g),'hits',hit.sum())
  assert hit.sum()==0
  if np.any(over):print('clearance',min(lo[over,2])-mx[2])
a=dict(version='1.28.0',baseline=before.name,baseline_hash=bigest['sha256'],checkpoint=after.name,sha256=hashlib.sha256(after.read_bytes()).hexdigest(),camera=base[0],actions_sha256=base[-1],inherited_flight=bigest['flight'],untouched=len(dd)-len(changes),hidden=sorted(changes),drays=bigest['Drays'],new_shelters=84,concourse_conflicts=0,ship=measure)
(W/'solstice.json').write_text(json.dumps(a,indent=2))
print('All saved-file checks passed')
