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

assert Path(D.filepath)==root/'Arrakis_1_32_1_Efficiency_Fleet.blend'
info=dict(source=Path(D.filepath).name,signature=snapshot(),mb=s.render.use_motion_blur,world=s.world.name)
def moving(o):
 while o:
  if o.animation_data or o.constraints or getattr(o.data,'animation_data',None):return True
  o=o.parent
 return False
dg=bpy.context.evaluated_depsgraph_get()
cache={};bounds=[];refs=[];assets=[];lookup={};masters=[];dyn=[]
for inst in dg.object_instances:
 ob=inst.object
 if ob.type not in {'MESH','CURVE','VOLUME','FONT','SURFACE','POINTCLOUD'} or not inst.show_self:continue
 p=(inst.parent if inst.is_instance else ob).original
 if p.hide_render:continue
 d=ob.data;k=d.as_pointer()
 if k not in cache:
  cache[k]=len(masters)
  masters.append(dict(name=ob.original.name,mesh=d.name,corners=np.array(ob.bound_box).tolist(),tri=len(d.loops)-len(d.polygons)*2 if ob.type=='MESH' else 0))
 if p.name not in lookup:
  ix=lookup[p.name]=len(assets);dynamic=moving(p)
  assets.append(dict(name=p.name,c=label(p),module=p.get("settlement module",""),dynamic=dynamic,instance=inst.is_instance,mods=[m.type for m in p.modifiers]))
  if dynamic:dyn.append(p)
 refs.append((lookup[p.name],cache[k]))
 bounds.append(tuple(v for r in inst.matrix_world for v in r)[:12])
A=np.array(refs);M=np.array(bounds).reshape(-1,3,4)
bb=np.array([m['corners'] for m in masters])[A[:,1]]@M[:,:,:3].transpose(0,2,1)+M[:,:,3][:,None,:]
B=(np.c_[bb.min(1),bb.max(1)]-np.tile([X,Y,0],2))*U
np.savez(W/'inventory.npz',bounds=B,refs=A,transforms=M)
dump(W/'inventory.json',dict(objects=assets,meshes=masters,dynamic=[lookup[q.name] for q in dyn],scene=info))
stamp(len(assets),len(refs),len(dyn),collections.Counter(label(o) for o in dyn).most_common(12))
for id in [102,383,384,385,386,387,442]:
 for o in cg(id).objects:
  if o.type=='MESH' and not o.hide_render:
   stamp(id,o.name,o.instance_type,len(o.data.vertices),[m.type for m in o.modifiers], [a.name for a in o.data.attributes][:10])
   if o.modifiers and o.modifiers[0].type=='NODES':stamp([(a.bl_idname) for a in o.modifiers[0].node_group.nodes][:13])
   break
for o in cg(322).objects:stamp(o.name,np.round(xyz(o),2))
box=np.empty((5760,len(dyn),6),'f')
cuts=sorted([m for m in s.timeline_markers if m.camera],key=lambda m:m.frame)
assert len(cuts)==38 and s.frame_end==5760 and s.frame_start==1
frames=[];start=time.perf_counter();state=None;meta=[];lens={}
for f in range(1,5761):
 t=time.perf_counter()
 s.frame_set(f);cam=s.camera
 if state!=cam.name:
  state=cam.name;mark=cuts[len(meta)]
  assert f==mark.frame and cam.name==mark.camera.name
  meta.append(dict(first=f,name=state,cockpit=bool(cam.parent),parent=cam.parent.name if cam.parent else None))
  stamp('frame',f,state,round(time.perf_counter()-start,2))
 mat=cam.matrix_world.normalized()
 a=np.array(cam.data.view_frame(scene=s))
 u,v=(a[:,:2]/(-a[:,2:])).T
 frames.append([f,len(meta)-1,*unit(mat.translation),*np.array(mat.to_3x3()).T.ravel(),u.min(),u.max(),v.min(),v.max(),cam.data.clip_start*U,cam.data.clip_end*U,cam.data.lens,(time.perf_counter()-t)*1000])
 mats=np.array([list(map(tuple,ob.matrix_world)) for ob in dyn])
 corners=np.array([list(map(tuple,ob.bound_box)) for ob in dyn])
 v=corners@mats[:,:3,:3].transpose(0,2,1)+mats[:,:3,3][:,None,:]
 box[f-1]=(np.c_[v.min(1),v.max(1)]-np.tile([X,Y,0],2))*U
 if f%480==0:np.save(W/'frames.partial.npy',np.array(frames))
assert len(meta)==38
np.save(W/'moving.npy',box)
dump(W/'cuts.json',meta)
np.save(W/'frames.npy',np.array(frames))
stamp('seconds',time.perf_counter()-start)
