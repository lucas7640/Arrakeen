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


W=Path(__file__).parent
root=W.parent
def op(path):
 global s
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=bpy.context.scene
def bounds(ob):
 v=np.array([unit(ob.matrix_world@Vector(p)) for p in ob.bound_box]);return np.r_[v.min(0),v.max(0)]
def tri(o):return len(o.data.loops)-2*len(o.data.polygons) if o.type=='MESH' else 0
def block(o):
 m=o.data;v=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get("co",v)
 return hashlib.sha256(v.tobytes()+np.array(o.matrix_world).round(5).tobytes()).hexdigest()
foundation=root/'Arrakis_1_37_0_Foundation.blend'
def info(f):
 with f.open('rb') as h:sha=hashlib.file_digest(h,'sha256').hexdigest()
 return dict(file=str(f.relative_to(root)),bytes=f.stat().st_size,mtime_ns=f.stat().st_mtime_ns,sha256=sha)

import bmesh
from mathutils.bvhtree import BVHTree
target=root/'Arrakis_1_37_1_Foundation_Market.blend'
assert not target.exists()
op(foundation);s.frame_set(1)
f0=info(foundation);sig=snapshot()
o=s.objects['Palace shops • 01']
initial=o.data; o.data=o.data.copy();o.data.name='Souk | Working counter 01'
bm=bmesh.new();bm.from_mesh(o.data)
vis=set();seen=[];piles=0
for v in bm.verts:
 if v in vis:continue
 q=[v];part=[]
 while q:
  j=q.pop()
  if j in vis:continue
  vis.add(j);part.append(j)
  q.extend(e.other_vert(j) for e in j.link_edges)
 P=np.array([list(x.co) for x in part])*U
 lo,hi=P.min(0),P.max(0)
 if lo[0]<.1 or hi[0]>5.4 or lo[1]<-2.2 or hi[1]>-.52 or lo[2]<.12 or hi[2]>2.5:continue
 seen.append([np.round(lo,3).tolist(),np.round(hi,3).tolist()])
 if lo[2]>1.29:
  center=(lo+hi)*.5
  P[:,:2]=center[:2]+(P[:,:2]-center[:2])*.72
  P[:,2]=1.01+(P[:,2]-1.30)*.48
  piles+=1
 else:P[:,2]=.14+(P[:,2]-.14)*.87/1.16
 for vert,p in zip(part,P):vert.co=p/U
stamp(len(seen),piles,seen[:4])
assert len(seen)==15 and piles==12
bm.to_mesh(o.data);bm.free();o.data.update()
assert not o.data.validate()
bpy.context.view_layer.update()
def test_row(o):
 m=o.data
 bv=BVHTree.FromPolygons([v.co*U for v in m.vertices],[list(p.vertices) for p in m.polygons])
 # Clerk to customer eye line, in the row's coordinates
 c=Vector((2.65,.18,1.79));t=Vector((2.22,-2.66,1.77))
 hit=bv.ray_cast(c,(t-c).normalized(),(t-c).length)
 top=[bv.ray_cast(Vector((2.75+1.11*(i-1.5),-1.36,2.6)),Vector((0,0,-1)))[0].z for i in range(4)]
 return dict(top_m=top,clear=hit[0]==None)
report={'change':seen,'active':test_row(o),'old_users':initial.users,'reference':f0,'active_digest':block(o)}
o.data,alt=initial,o.data;report['baseline']=test_row(o);o.data=alt
stamp(report['active'],report['baseline'])
assert report['active']['clear'] and max(report['active']['top_m'])<1.53
assert snapshot()==sig
note=D.texts.new('Foundation | 06 Counter fit');note.write('Only row 01, second half, first booth has been adjusted. Counter height 0.87 m above deck. Four piles lowered for a clear adult eye line. 593 counters remain unchanged. The original 1.37.0 file retains the prior stall.')
s['1.37.1 | Market fit']='One occupied stall. Human-scale test at the palace market. Original template retained.'
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(target),copy=True,compress=True,relative_remap=True)
op(target);s.frame_set(1)
assert snapshot()==sig and info(foundation)==f0 and block(s.objects['Palace shops • 01'])==report['active_digest']
assert sum(o.get('counter count',0) for o in s.objects if not o.hide_render)==594
report['file']=info(target);dump(W/'counter.json',report)
stamp('Confirmed')
