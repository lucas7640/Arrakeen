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

S=np.load(W/'schedule.npz');state=S['state'];E=S['eligible'];idx=S['idx'];G=np.load(W/'inventory.npz')
refs=G['refs'][idx];tr=G['transforms'][idx]
O=json.loads((W/'inventory.json').read_text('utf8'))
cuts=json.loads((W/'cuts_report.json').read_text('utf8'))
assert json.loads(json.dumps(snapshot()))==O['scene']['signature']
assert s['Route detail']
mat=np.load(W/'frames.npy')
assert not ((state==0)&(S['visible_frames']>0)).any()
assert all(os.path.isfile(bpy.path.abspath(l.filepath)) for l in D.libraries)
lookup={D.objects[O['objects'][u]['name']]:int(u) for u in np.unique(refs[E,0])}
items={u:np.flatnonzero((refs[:,0]==u)&E) for u in lookup.values()}
# Confirm every point mask survived the save and is bound to the correct source object.
for ob,u in lookup.items():
 ids=items[u];buf=np.empty(len(ids),'i')
 assert len(ob.data.vertices)==len(ids)
 for g in range(38):
  ob.data.attributes['route.cut_%02d'%(g+1)].data.foreach_get('value',buf)
  assert np.array_equal(buf,state[g,ids])
def check(g,frame,full=False):
 s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 assert s.camera.name==cuts[g]['name']
 assert np.max(np.abs(unit(s.camera.matrix_world.translation)-mat[frame-1,2:5]))<.005
 expected=state[g].copy()
 if full:expected[E]=2
 # Match the complete source/local variant multiset per instancer, independent of evaluation order.
 counts=collections.Counter()
 for inst in dg.object_instances:
  if inst.is_instance and (u:=lookup.get(inst.parent.original)) is not None:
   counts[u,inst.object.original.name]+=1
 target=collections.Counter()
 for u,indices in items.items():
  name=O['meshes'][refs[indices[0],1]]['name']
  a=expected[indices]
  for n,cat in [(2,name),(1,'Route • '+name)]:
   tot=np.count_nonzero(a==n)
   if tot:target[u,cat]+=int(tot)
 assert counts==target,(g,frame,(counts-target).most_common(2),(target-counts).most_common(2))
 stamp('pass',frame,sum(counts.values()))
 return dict(frame=frame,cut=g+1,active=sum(counts.values()))
verified=[]
for i,cut in enumerate(cuts):
 verified.append(check(i,cut['start']))
for g in [1,7,14,27,28,31,35,37]:verified.append(check(g,cuts[g]['end']))
s['Route detail']=False;s.update_tag();restored=check(0,1,True)
s['Route detail']=True;s.update_tag();check(0,1)
dump(W/'validation.json',dict(file=Path(D.filepath).name,sha256=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),original=O['scene']['source'],animation=snapshot()[-1],all_masks=int(E.sum())*38,cuts_checked=len(cuts),restored=restored,tests=verified))
