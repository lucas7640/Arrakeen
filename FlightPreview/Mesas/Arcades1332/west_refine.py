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

assert Path(D.filepath).name=='Arrakis_1_36_0_Continuity.blend'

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

west=next(o for o in cg(201).objects if 'retained massif' in o.name)
m=west.data
assert len(m.vertices)==684*269 and len(m.polygons)==683*268 and m.users==1 and not west.modifiers
assert len(m.materials)==1 and len(m.uv_layers)==0 and not m.shape_keys
assert len(m.loops)==4*len(m.polygons)
stamp('Source',m.name,[(a.name,a.domain) for a in m.attributes])
v=pts(west)@rt.T
nv=len(v)
faces=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',faces);faces=faces.reshape(-1,4)
assert (np.diff(faces[0])==[1,269,-1]).all()
g=np.arange(nv).reshape(684,269)
def fade(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
def xyzfade(v):
 u=fade((v[:,2]-110)/155)
 return u
# The union of two west lookout shots, with overscan and a falloff. No switches on a cut.
mid=v[faces].mean(1)
focus=(mid[:,0]<-6900)&(mid[:,0]>-15100)&(mid[:,1]>-6750)&(mid[:,1]<2450)&(mid[:,2]>96)
idx0=np.flatnonzero(focus);r=mid[idx0]
blend=np.zeros(len(idx0))
for frame in range(3625,3961,5):
 q=F[frame-1];u,w,d=((r-q[2:5])@q[5:14].reshape(3,3).T).T;d=-d
 a=fade((d*q[15]+510-abs(u))/360)*fade((d*q[17]+510-abs(w))/360)*fade((d+90)/230)*fade((5400-d)/1300)
 blend=np.maximum(blend,a)
weights=np.zeros(len(faces));weights[idx0]=blend
mask=weights>0
assert mask.sum()>500 and mask.sum()<35000,mask.sum()
stamp('Selected faces',int(mask.sum()))
# Pinned lookout foundation. Lock a buffer beyond all structures.
anchors=[]
for ob in cg(357).objects:
 if ob.type!='MESH' or ob.hide_render:continue
 for _,q,_,_ in section(ob):
  q=q@rt.T
  if q[:,1].mean()<3000:anchors.append(q[:,:2].mean(0))
assert anchors
def pin(x):
 a=xyzfade(x)
 for p in np.unique(np.round(np.array(anchors)/25)*25,axis=0):
  a=np.minimum(a,fade((np.hypot(*(x[:,:2]-p).T)-102)/96))
 return a
# One local Catmull-Clark step on the regular quad grid. Shared edge indices keep the boundary closed.
ix=np.flatnonzero(mask);inside=faces[ix]
original=v.reshape(684,269,3)
cross=(np.roll(original,1,0)+np.roll(original,-1,0)+np.roll(original,1,1)+np.roll(original,-1,1))
diag=(np.roll(np.roll(original,1,0),1,1)+np.roll(np.roll(original,1,0),-1,1)+np.roll(np.roll(original,-1,0),1,1)+np.roll(np.roll(original,-1,0),-1,1))
goal=(36*original+6*cross+diag).reshape(-1,3)/64
vw=np.ones(nv);np.minimum.at(vw,faces.ravel(),np.repeat(weights,4));vw[g[[0,-1]].ravel()]=0;vw[g[:,[0,-1]].ravel()]=0
def relax(orig,target,amount):
 delta=(target-orig)*(pin(orig)*amount)[:,None]
 delta*=np.minimum(1,15./(np.linalg.norm(delta,axis=1,keepdims=True)+1.e-8))
 return orig+delta
vs=relax(v,goal,vw)
e0=faces;e1=np.roll(faces,-1,axis=1)
codes=np.minimum(e0,e1).astype(np.int64)*nv+np.maximum(e0,e1)
edgecodes=np.unique(codes[ix]);ne=len(edgecodes)
count=np.searchsorted(edgecodes,codes)
valid=(count<ne)&(edgecodes[np.minimum(count,ne-1)]==codes)
edgeidx=np.where(valid,count+nv,-1)
a,b=np.divmod(edgecodes,nv)
ep=(v[a]+v[b])*.5
adj=np.nonzero(valid)[0];which=count[valid]
num=np.bincount(which,minlength=ne);assert np.all(num<=2)
dis=np.zeros_like(ep);np.add.at(dis,which,mid[adj]-ep[which])
ew=np.ones(ne);np.minimum.at(ew,which,weights[adj]);ew[num!=2]=0
es=relax(ep,ep+dis*.25,ew)
vf=np.vstack([vs,es,mid[ix]])
inserted=np.arange(len(ix))+nv+ne
quads=np.stack([inside,edgeidx[ix],np.repeat(inserted[:,None],4,axis=1),np.roll(edgeidx[ix],1,axis=1)],axis=2).reshape(-1,4)
# Confirm the new quads maintain the original windings.
def normals(p):
 n=np.cross(p[:,1]-p[:,3],p[:,2]-p[:,0])
 return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
dots=(normals(vf[quads])*np.repeat(normals(v[inside]),4,axis=0)).sum(1)
assert dots.min()>.0,dots.min()
split=valid.any(1)
assembled=faces[~split].tolist()+quads.tolist()
for i in np.flatnonzero(split&~mask):
 assembled.append([int(a) for pair in zip(faces[i],edgeidx[i]) for a in pair if a!=-1])
M=np.asarray(west.matrix_world);coord=((vf/U+[X,Y,0])-M[:3,3])@np.linalg.inv(M[:3,:3]).T
raw=np.empty(3*nv,'f');m.vertices.foreach_get('co',raw);locked=(vs==v).all(1)
coord[:nv][locked]=raw.reshape(-1,3)[locked]
new=D.meshes.new('West | camera-facing cliff refinement')
new.from_pydata(coord.tolist(),[],assembled)
new.materials.append(m.materials[0]);new.polygons.foreach_set('use_smooth',np.ones(len(assembled),bool));new.update()
assert not new.validate(verbose=False)
new.calc_loop_triangles()
bm=bmesh.new();bm.from_mesh(new)
boundary=sum(e.is_boundary for e in bm.edges)
assert all(e.is_manifold or e.is_boundary for e in bm.edges)
assert boundary==2*(683+268),boundary
bm.free()
west.data=new
calc=pts(west)@rt.T
assert np.max(np.abs(calc[:nv][locked]-v[locked]))<1e-4
tt=np.empty(3*len(new.loop_triangles),np.int32);new.loop_triangles.foreach_get('vertices',tt)
tree=BVHTree.FromPolygons(calc.tolist(),tt.reshape(-1,3).tolist(),all_triangles=True)
p=(fleet[:,:,:3]+fleet[:,:,3:])*.5
rad=np.linalg.norm(fleet[:,:,:3]-p,axis=2)
smallest=650.
for f0,k in np.argwhere(((p>vf.min(0)-740)&(p<vf.max(0)+740)).all(2)):
 hit,_,_,dist=tree.find_nearest(p[f0,k],float(smallest+rad[f0,k]+1))
 if hit is not None:smallest=min(smallest,dist-rad[f0,k])
assert smallest>70
check_parent()
qa=dict(selected_faces=len(ix),added_triangles=len(new.loop_triangles)-2*len(faces),original_triangles=len(faces)*2,final_triangles=len(new.loop_triangles),open_perimeter_edges=boundary,extra_open_edges=0,min_face_dot=float(dots.min()),max_shift=float(np.linalg.norm(vs-v,axis=1).max()),protected_vertices=int(locked.sum()),west_clearance_bound_m=float(smallest),camera_digest=snapshot()[-1])
stamp('West patch',qa)
dump(W/'west.json',qa)
s['1.36.1 | West']='Fixed high-detail patch along the close flight views. Original structure coordinates and cameras retained.'
save(root/'Arrakis_1_36_1_Continuity_West.blend')

bpy.ops.wm.open_mainfile(filepath=str(root/'Arrakis_1_36_1_Continuity_West.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);assert snapshot()==start
assert len(D.objects['West | retained massif'].data.vertices)==len(calc)
stamp('Reopened west refinement',len(calc))
