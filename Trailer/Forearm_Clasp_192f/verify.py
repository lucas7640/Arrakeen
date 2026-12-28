from pathlib import Path
import bpy,sys,json,hashlib,math,numpy as np
from mathutils import Matrix, Quaternion, Vector
P=Path(__file__).resolve().parent
A=P.parent/'Hayt_Gait_192a'
D=bpy.data;O=D.objects;S=bpy.context.scene
rig=O['Hayt 1.6.2 rig'];root=rig.parent;deck=O['Palace landing decks | frame']
n=[b.name for b in rig.pose.bones];pi=math.pi
sha=lambda p:hashfile(p)
def hashfile(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def coords(o):
 a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def parts(rig):return [o for o in rig.children if o.type=='MESH' and any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)]
def snapshot():
 t=D.scenes.new('Pose diagnostic')
 for o in [root.parent,root,rig]:t.collection.objects.link(o)
 bpy.context.window.scene=t
 return t
paul=O['Paul 1.6.2 rig']
B=P.parent/'Hayt_UpperBody_192b'
C=P.parent/'Forearm_Clasp_192c'
fr=list(range(6558,6673))
def compact():
 t=D.scenes.new('Temporary | contact diagnostics')
 for o in [rig,paul,S.camera,deck]:
  while o:
   if o.name not in t.objects:t.collection.objects.link(o)
   o=o.parent
 bpy.context.window.scene=t
 return t
def curves(o):
 ad=o.animation_data
 if not ad or not ad.action:return []
 return [c for l in ad.action.layers for st in l.strips for cb in st.channelbags if cb.slot==ad.action_slot for c in cb.fcurves]

E=P.parent/'Forearm_Clasp_192e'
src=E/'Arrakis_1_92e_E02_Straight_On_Clasp.blend'
digest='fb311601b26bb919b4a3c025484c8eacbf8eda0a8aa96f4ec983f9b671a6969e'
camera=S.camera;cam=camera.data
objects=json.loads((C/'parts.json').read_text())
from pathlib import Path
import sys,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;C=P.parent/'Forearm_Clasp_192c';E=P.parent/'Forearm_Clasp_192e'
rest=np.load(C/'clasp_in.npz')
faces=np.load(C/'contact_shells.npz')
obj=json.loads((C/'parts.json').read_text())
v=np.load(P/'seat.npz')
tri={k:faces[ob+'_f'] for k,ob in obj.items()}
digs=['thumb','index','middle','ring','pinky']
def ids(k,d):
 w=rest[k+'w'];g=list(rest[k+'g'])
 return np.flatnonzero(w[:,[g.index(d+'_0'+str(j)+'_r') for j in range(1,4)]].sum(1)>.55)
def bvh(v,f):
 i,j=np.unique(f,return_inverse=True)
 return BVHTree.FromPolygons(v[i].tolist(),j.reshape(-1,3).tolist(),all_triangles=True)

receivers={'H2':['P3','P4','P7'],'P5':['H0','H1']}
def near(x,tree,limit=10.):
 return [tree.find_nearest(Vector(p),limit)for p in x]
def snap(t,f):
 t.frame_set(int(f),subframe=f-int(f));dg=bpy.context.evaluated_depsgraph_get()
 data={}
 for k,nm in obj.items():
  if k=='P6':continue
  o=O[nm];eo=o.evaluated_get(dg);m=np.array(rig.matrix_world.inverted()@o.matrix_world)
  data[k]=(coords(eo)@m[:3,:3].T+m[:3,3])*1500
 return data,dg
def init():
 t=compact()
 for k,nm in obj.items():t.collection.objects.link(O[nm])
 return t
def weights(eo,sel):
 g=[a.name for a in eo.vertex_groups]
 names=[n for n in g if n in rig.pose.bones]
 lut={i:names.index(n) for i,n in enumerate(g) if n in names}
 w=np.zeros((len(sel),len(names)))
 for j,ii in enumerate(sel):
  for vg in eo.data.vertices[int(ii)].groups:
   if vg.group in lut:w[j,lut[vg.group]]=vg.weight
 w/=np.maximum(1e-9,w.sum(1)[:,None])
 return w,names
def jac(k,w,names):
 arm=rig if k[0]=='H' else paul
 m=rig.matrix_world.inverted()@arm.matrix_world
 a=np.array([(m@arm.pose.bones[n].matrix@arm.data.bones[n].matrix_local.inverted()).to_3x3() for n in names])
 return (w@a.reshape(len(a),9)).reshape(-1,3,3)
def smooth(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def merged(data,ls,centers):
 pts=[];fs=[];off=0
 for k in ls:
  r=data[k]
  inside=((r>centers.min(0)-32.)&(r<centers.max(0)+32.)).all(1)
  f=tri[k];f=f[inside[f].any(1)]
  if len(f):
   j,b=np.unique(f,return_inverse=True)
   pts.append(r[j]);fs.append(b.reshape(-1,3)+off);off+=len(j)
 return BVHTree.FromPolygons(np.vstack(pts).tolist(),np.vstack(fs).tolist(),all_triangles=True)
def motion():
 t=compact()
 q={'fr':fr}
 for f in fr:
  t.frame_set(f)
  for tag,arm in [('H',rig),('P',paul)]:
   q.setdefault(tag+'pose',[]).append([np.array(b.matrix) for b in arm.pose.bones])
   q.setdefault(tag+'basis',[]).append([np.array(b.matrix_basis) for b in arm.pose.bones])
  q.setdefault('rel',[]).append([np.array(rig.matrix_world.inverted()@o.matrix_world)for o in [paul,S.camera]])
  q.setdefault('lens',[]).append(S.camera.data.lens)
  q.setdefault('root',[]).append(np.array(rig.matrix_world))
 bpy.context.window.scene=S
 return {k:np.array(v) for k,v in q.items()}

m=motion();original=np.load(E/'E02.npz')
target=np.load(P/'intended.npz')
np.savez(P/'actual.npz',**m)
hold={k:float(np.max(np.abs(m[k]-original[k])))for k in ('Ppose','Hpose','Pbasis','Hbasis','root')}
hold['Paul']=float(np.max(abs(m['rel'][:,0]-original['rel'][:,0])))
assert max(hold.values())<1e-6
compare={};mx=[]
for i,f in enumerate(fr):
 if f in target['f']:
  j=list(target['f']).index(f);a,b=target['rel'][j],target['lens'][j]
 else:a,b=original['rel'][i,1],original['lens'][i]
 mx.append([np.max(abs(a-m['rel'][i,1])),abs(b-m['lens'][i])])
print('unchanged',hold,'optical error',np.max(mx,axis=0),flush=True)
(P/'pose_check.json').write_text(json.dumps(dict(max_motion_delta=hold,projection_error=np.max(mx,axis=0).tolist())))
full=True
from mathutils.bvhtree import BVHTree
Q=np.load(C/'clasp_in.npz')
t=compact();objects=json.loads((C/'parts.json').read_text())
shells=np.load(C/'contact_shells.npz')
pieces={tag:[o for o in parts(arm) if o.name+'_f' in shells] for tag,arm in [('H',rig),('P',paul)]}
for pp in pieces.values():
 for o in pp:t.collection.objects.link(o)
tri_cache={o.name:shells[o.name+'_f'] for pp in pieces.values()for o in pp}
def tree(v,tr):
 a,b=np.unique(tr,return_inverse=True)
 return BVHTree.FromPolygons(v[a].tolist(),b.reshape(-1,3).tolist(),all_triangles=True)
def setup_masks(tag,k):
 w=Q[k+'w'];g=list(Q[k+'g']);tri=tri_cache[objects[k]]
 out={}
 for d in ('thumb','index','middle','ring','pinky'):
  weights=w[:,[g.index(d+f'_0{j}_r') for j in (1,2,3)]].sum(1)
  mask=weights>.55
  sub=tri[mask[tri].all(1)]
  edges=Q[k+'e'];ee=edges[(weights[edges]>.18).all(1)]
  x=Q[k+'v']
  lengths=np.linalg.norm(x[ee[:,0]]-x[ee[:,1]],axis=1)
  sel=lengths>.00019
  out[d]=(np.flatnonzero(mask),sub,ee[sel],lengths[sel])
 return out
masks={tag:setup_masks(tag,k) for tag,k in [('H','H2'),('P','P5')]}
def surface_mesh(tg,k,mats,dg):
 o=O[objects[k]];xyz=coords(o.evaluated_get(dg))
 mi=masks[tg]
 center=xyz[np.concatenate([mi[d][0][::50] for d in mi])].mean(0)
 pts=[];faces=[];offset=0;nm=[]
 for ob in pieces['P'if tg=='H'else'H']:
  mat=np.array(o.matrix_world.inverted()@ob.matrix_world)
  v=coords(ob.evaluated_get(dg))@mat[:3,:3].T+mat[:3,3]
  sel=np.sum((v-center)**2,axis=1)<.178**2
  if not sel.any():continue
  face=tri_cache[ob.name];fs=face[sel[face].any(1)]
  if len(fs)==0:continue
  ix,remap=np.unique(fs,return_inverse=True)
  pts.append(v[ix]);faces.append(remap.reshape(-1,3)+offset);offset+=len(ix)
  nm.extend([ob.name]*len(fs))
 if not pts:return {}
 ov=BVHTree.FromPolygons(np.vstack(pts).tolist(),np.vstack(faces).tolist(),all_triangles=True)
 result={};bvs={}
 for digit,(ind,tri,ee,ll) in mi.items():
  bv=tree(xyz,tri);bvs[digit]=bv
  calc=bv.overlap(ov)
  mn=min(ov.find_nearest(Vector(p))[3] for p in xyz[ind[::13]])*1500
  deform=np.linalg.norm(xyz[ee[:,0]]-xyz[ee[:,1]],axis=1)/ll
  result[digit]=[len(calc),round(mn,3),[round(float(x),3)for x in np.quantile(deform,[.5,.95,.99,1])]]
 result['pink_ring']=len(bvs['pinky'].overlap(bvs['ring']))
 result['ring_middle']=len(bvs['ring'].overlap(bvs['middle']))
 result['middle_index']=len(bvs['middle'].overlap(bvs['index']))
 if full:
  selected=np.sum((xyz-center)**2,axis=1)<.127**2
  idx=tri_cache[o.name];fs=idx[selected[idx].all(1)]
  over=tree(xyz,fs).overlap(ov)
  result['full_hand']=[len(over),list({nm[j]for i,j in over})]
 return result

pks=np.load(P/'patch.npz');tf={}
for k in ('H2','P5'):
 m=np.zeros(len(v[k]),bool);m[pks[k+'sel']]=True
 tf[k]=tri[k][m[tri[k]].any(1)]

def assess(f):
 t.frame_set(int(f),subframe=f-int(f));dg=bpy.context.evaluated_depsgraph_get()
 row={};areas={}
 for tag,k in [('H','H2'),('P','P5')]:
  row[tag]=surface_mesh(tag,k,None,dg)
  # Surface integration on the full finger regions and nearest opposing triangles.
  o=O[objects[k]];vv=coords(o.evaluated_get(dg)).astype(float)*1500
  sel=pks[k+'sel'];lab=pks[k+'dig'];u=vv[sel]
  other={}
  for key in receivers[k]:
   ob=O[obj[key]];m=np.array(o.matrix_world.inverted()@ob.matrix_world)
   other[key]=(coords(ob.evaluated_get(dg))@m[:3,:3].T+m[:3,3])*1500
  ov=merged(other,receivers[k],u)
  use=np.where(np.linalg.norm(pks[k+'6584v']-pks[k+'centers'][lab],axis=1)<16)[0]
  ds=near(u[use],ov,1.5)
  d=np.full(len(vv),50.)
  d[sel[use]]=[r[3] if r[0]!=None else 50. for r in ds]
  a,b,c=vv[tf[k]].transpose(1,0,2)
  ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
  wt=np.bincount(tf[k].ravel(),weights=np.repeat(ar/3.,3),minlength=len(vv))
  areas[tag]={digo:[round(wt[sel[(lab==j)&(d[sel]<=lim)]].sum(),2)for lim in (.30,.5,1.)]for j,digo in enumerate(digs)}
 err=[(tag,k,v if isinstance(v,int)else v[0]) for tag,d in row.items()for k,v in d.items()if (v if isinstance(v,int)else v[0])]
 return row,areas,err

fs=[6584,6589,6595,6611,6672,6582,6583,6583.5,6584.5,6591,6597,6604,6640,6578]
fs+=[x/2 for x in range(13160,13223) if x/2 not in fs]+[6615,6618,6621,6625,6628,6631,6633,6636,6639,6644,6648,6652,6656,6660,6664,6668]
res={}
for f in fs:
 row,areas,err=assess(f)
 if err or len(res)%12==0:print(f,err,[[round(float(b[1]),1)for b in a.values()]for a in areas.values()],flush=True)
 res[str(f)]={'areas':areas,'err':err,'gaps':row}
 if len(res)%6==0:(P/'pressure.json').write_text(json.dumps(res))
(P/'pressure.json').write_text(json.dumps(res,indent=1))
print('count',len(res),flush=True)
