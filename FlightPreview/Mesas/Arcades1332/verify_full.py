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

from mathutils import Matrix
rot=pi/18;rt=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def loc(p):return p@rt
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)
def pts(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 M=np.array(o.matrix_world)
 return loc((a.reshape(-1,3)@M[:3,:3].T+M[:3,3]-[X,Y,0])*U)
def pieces(o):
 d=o.data;ids=np.arange(len(d.vertices))
 def root(i):
  while i!=ids[i]:i=ids[i]
  return i
 for e in d.edges:
  a,b=e.vertices[:];ids[root(b)]=root(a)
 parts=defaultdict(list)
 for j in range(len(ids)):parts[root(j)].append(j)
 return [np.array(a) for a in parts.values()]
def save(dest):
 assert not dest.exists(),dest
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
 stamp('SAVED',dest,dest.stat().st_size)

from mathutils.bvhtree import BVHTree
import bmesh
from collections import Counter
start=snapshot()
def suffix(i,tail):return next(o for o in cg(i).objects if not o.hide_render and o.name.endswith(tail))
def to_obj(ob,p):return ob.matrix_world.inverted()@Vector(pos(*orient(*p)))
def put(ob,idx,xyz):
 for h,v in zip(idx,xyz):ob.data.vertices[int(h)].co=to_obj(ob,v)
 ob.data.update()
def section(ob):
 p=pts(ob)
 for idx in pieces(ob):
  v=p[idx];yield idx,v,v.min(0),v.max(0)
def fold(c):
 a=Matrix.Translation(Vector(pos(0,0,0)))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0)))
 for ob in c.objects:
  ob.data.transform(a);ob.data.update()
def get(n):return D.materials['Basin | '+n]
cast,steel,black,bronze,ash,trim=[get('Citadel • '+i) for i in ['Cast apron','Tungsten','Milled graphite','Sand bronze','Pewter','Cut travertine']]
green=D.materials['Palette | 03 Atreides racing green']
gold=get('Gold inlay');ivory=get('Chalk coping');lim=get('Dust limestone');red=get('Citadel • Oxide enamel')
shade=get('Door shadow');glow=get('Lantern glass')
def bevel(c,w=0.24,seg=3):
 for ob in c.objects:
  mod=ob.modifiers.new('Milled edges','BEVEL')
  mod.limit_method='ANGLE';mod.angle_limit=.61;mod.harden_normals=True
  mod.width=w/U;mod.segments=seg;mod.use_clamp_overlap=True
def rect(x,y,z,w,d,r):
 a=w/2;b=d/2;r=min(r,a*.92,b*.92)
 return [(x+i,y+j,z) for i,j in [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]]
def plinth(m,x,y,z,w,d,h,cut,inset=0):
 b.rings(m,[rect(x,y,z,w,d,cut),rect(x,y,z+h,w-2*inset,d-2*inset,cut)])
def beam(m,p,q,w,h):
 a=np.array(p);j=np.array(q)
 b.box(m,*((a+j)*.5),np.linalg.norm(j[:2]-a[:2]),w,h,atan2(j[1]-a[1],j[0]-a[0]))
def check_parent():
 assert snapshot()==start

gray=suffix(103,'07 Blue gray');posts=suffix(41,'Ivory');bands=suffix(41,'Bronze')
roofline=suffix(41,'Red plaster');ribs=suffix(41,'Ochre')
def shafts():
 return [(idx,v,float((lo[0]+hi[0])/2),float((lo[1]+hi[1])/2)) for idx,v,lo,hi in section(posts) if -210<lo[1]<-209 and 224<abs(hi[0])<480 and len(idx)==8 and abs(hi[2]-38.35)<.1]
def contact():
 v=pts(gray);gt=BVHTree.FromPolygons(v.tolist(),[list(f.vertices) for f in gray.data.polygons])
 overlaps={}
 for obj in (posts,bands,roofline,ribs):
  v=pts(obj);it=BVHTree.FromPolygons(v.tolist(),[list(f.vertices) for f in obj.data.polygons])
  pairs=gt.overlap(it);vertices={i for _,fi in pairs for i in obj.data.polygons[fi].vertices}
  affected=[int(len(p)) for p in pieces(obj) if vertices.intersection(p)]
  overlaps[obj.name]=dict(parts=len(affected),face_pairs=len(pairs),shafts=sum(1 for ix,_,_,_ in shafts() if obj==posts and vertices.intersection(ix)))
 return overlaps

route=root/'Efficiency132Route'
F=np.load(route/'frames.npy')
A=np.load(route/'moving.npy',mmap_mode='r')
inventory=json.loads((route/'inventory.json').read_text(encoding='utf8'))
names=[inventory['objects'][i]['name'] for i in inventory['dynamic']]
assert A.shape==(5760,len(names),6) and len(F)==5760

bounds=np.concatenate([A[:,0:51],A[:,100:355]],axis=1)
wings=bounds.reshape(5760,6,51,6)
fleet=np.concatenate([wings[:,:,:,:3].min(2),wings[:,:,:,3:].max(2)],axis=2)
fleet=np.concatenate([fleet,np.tile(F[:,None,2:5],(1,1,2))],1)
fl=fleet.reshape(-1,16,7,6)
sweep=np.concatenate([fl[:,:,:,:3].min(1),fl[:,:,:,3:].max(1)],axis=2).reshape(-1,6)

assert Path(D.filepath).name=='Arrakis_1_35_0_Bedrock.blend'
def read(n):return json.loads((W/(n+'.json')).read_text('utf8'))
report={'joinery':read('joinery'),'masonry':read('masonry'),'bedrock':read('bedrock')}
report['joinery']['reopened']=contact()
assert not sum(t['parts'] for t in report['joinery']['reopened'].values())
assert len(pieces(suffix(165,'03 Atreides racing green')))==2
assert len(pieces(suffix(165,'Gold inlay')))==2
assert not any(-66<l[1]<-63 and abs(l[2]-13.1)<.02 and 87<h[2]<119 for i,v,l,h in section(suffix(103,'03 Atreides racing green')))
report['entrance']=dict(removed_wedges=8,kept_diagonals=2,kept_inlays=2)
# Measure all six envelopes and the lens centres in the same metre grid as the shot inventory.
newobs=[o for o in s.objects if o.type=='MESH' and (label(o).startswith('Arcades |') or o.name.startswith(('Wall 0 | bonded','Wall 1 | bonded','Wall 2 | bonded','Wall 3 | bonded','North | archivolts','South | archivolts')))]
newobs+=[posts,gray,roofline,ribs]
stamp('Checking',len(newobs),'new or altered architectural meshes')
assert len(newobs)>20
checks=0;risks=[];geometry=[]
for ob in newobs:
 v=pts(ob)@rt.T
 assert np.isfinite(v).all()
 if not len(v):continue
 if not np.any(((sweep[:,3:]+1>=v.min(0)) & (sweep[:,:3]-1<=v.max(0))).all(1)):continue
 for ix in pieces(ob):
  checks+=1;lo=v[ix].min(0)-.75;hi=v[ix].max(0)+.75
  pairs=np.where(((sweep[:,3:]>=lo)&(sweep[:,:3]<=hi)).all(1))[0]
  for p in pairs:
   frame=int(p//7)*16;craft=int(p%7)
   q=fleet[frame:frame+16,craft]
   mask=((q[:,3:]>=lo)&(q[:,:3]<=hi)).all(1)
   if mask.any():risks.append([ob.name,frame+1,craft,int(mask.sum())])
report['architecture']=dict(meshes=len(newobs),components_in_broad_phase=checks,candidates=risks[:25],total=len(risks))
stamp('Architecture',checks,len(risks),risks[:4])
# Exact nearest point on triangulated mountains for each envelope centre. Deduct the full half diagonal.
p=(fleet[:,:,:3]+fleet[:,:,3:])*.5;radius=np.linalg.norm(fleet[:,:,:3]-p,axis=2)
clear=[]
for ob in [*cg(201).objects,*cg(202).objects]:
 if ob.hide_render or ob.type!='MESH':continue
 v=pts(ob)@rt.T;d=ob.data;d.calc_loop_triangles()
 idx=np.empty(3*len(d.loop_triangles),np.int32);d.loop_triangles.foreach_get('vertices',idx)
 tree=BVHTree.FromPolygons(v.tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
 mm=(99999,0,0)
 for f0,k in np.argwhere(((p>v.min(0)-650)&(p<v.max(0)+650)).all(2)):
  hit,_,_,distance=tree.find_nearest(p[f0,k],float(min(650.,mm[0]+radius[f0,k]+1)))
  if hit is not None:mm=min(mm,(float(distance-radius[f0,k]),int(f0+1),int(k)))
 clear.append([ob.name,*mm])
 del tree
 stamp('Terrain lower bound',clear[-1])
report['mountain_separation']=clear
dump(W/'first-check.json',report)

cuts=json.loads((route/'cuts.json').read_text(encoding='utf8'))
assert len(cuts)==38
actor_ids=np.r_[0:51,100:355]
dyn=[D.objects[names[i]] for i in actor_ids]
stats=[];worst=np.zeros(3)
for ix,shot in enumerate(cuts):
 last=cuts[ix+1]['first']-1 if ix<37 else 5760
 peak=np.zeros(3)
 for f in range(shot['first'],last+1):
  s.frame_set(f);cam=s.camera;assert cam.name==shot['name']
  mat=cam.matrix_world.normalized()
  a=np.array(cam.data.view_frame(scene=s))
  u,v=(a[:,:2]/(-a[:,2:])).T
  obs=np.array([f,ix,*unit(mat.translation),*np.array(mat.to_3x3()).T.ravel(),u.min(),u.max(),v.min(),v.max(),cam.data.clip_start*U,cam.data.clip_end*U,cam.data.lens])
  diff=np.abs(obs-F[f-1,:-1])
  mats=np.array([list(map(tuple,ob.matrix_world)) for ob in dyn])
  corners=np.array([list(map(tuple,ob.bound_box)) for ob in dyn])
  v=corners@mats[:,:3,:3].transpose(0,2,1)+mats[:,:3,3][:,None,:]
  box=(np.c_[v.min(1),v.max(1)]-np.tile([X,Y,0],2))*U
  e=np.max(abs(A[f-1,actor_ids]-box.astype(np.float32)))
  peak=np.maximum(peak,[diff[2:5].max(),diff[5:].max(),e])
 worst=np.maximum(worst,peak)
 stats.append(dict(cut=ix+1,name=shot['name'],first=shot['first'],last=last,max_deltas=peak.tolist()))
 stamp('Cut',ix+1,last,peak)
s.frame_set(1)
check_parent()
report['flight']=dict(digest=snapshot()[-1],frames=5760,markers=len(cuts),camera_position_error_m=worst[0],orientation_frustum_lens_error=worst[1],aircraft_box_error_m=worst[2],shots=stats)
dump(W/'continuity-check.json',report)
assert np.isfinite(worst).all() and worst[0]<.01 and worst[1]<.001 and worst[2]<.02,worst
