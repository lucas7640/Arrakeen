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

t=init();data,dg=snap(t,6584)
patches={};bind={};selection={};output={};surf={}
for k,ls in receivers.items():
 vv=data[k];trees={j:bvh(data[j],tri[j]) for j in ls}
 patches[k]=[]
 for digit in digs:
  sel=ids(k,digit);ss=sel[::4]
  best=None
  for j,tr in trees.items():
   a=near(vv[ss],tr,7.5)
   close=np.array([p[3] if p[0]!=None else 100 for p in a])
   if close.min()>4.:continue
   if best is None or close.min()<best[0]:best=(close.min(),j,close,a)
  gap,j,dist,raw=best
  ii=np.flatnonzero(dist<gap+2.4)
  u=np.array([raw[i][0] for i in ii]);vec=vv[ss[ii]]-u
  direction=(vec/np.maximum(.1,dist[ii,None])).mean(0);direction/=np.linalg.norm(direction)
  center=np.average(u,axis=0,weights=np.exp(-.7*dist[ii]))
  patches[k].append((center,direction,j))
  print(digit,j,len(ii),center.round(1),direction.round(2),flush=True)
  # Only the softer surfaces take the bulk of the load. Apply neighboring bands together.
  depth=1.8 if j in ['H0','P3'] else (.48 if j=='H1' else .93)
  for key in ls:
   x=data[key]-center;d=x@direction;rad2=np.sum(x*x,1)-d*d
   weight=np.exp(-rad2/(2*7.8**2)-d**2/(2*9**2))*smooth((25-np.linalg.norm(x,axis=1))/6)
   surf.setdefault(key,np.zeros_like(x))
   surf[key]-=weight[:,None]*direction*depth
 centers=np.array([p[0]for p in patches[k]])
 ixs=[];lbl=[]
 for d,dig in enumerate(digs):
  ii=ids(k,dig)
  use=ii[np.linalg.norm(vv[ii]-centers[d],axis=1)<26.]
  ixs.extend(use);lbl.extend([d]*len(use))
 selection[k]=np.array(ixs)
 output[k+'dig']=np.array(lbl);output[k+'centers']=centers;output[k+'direction']=np.array([r[1] for r in patches[k]])
for k,disp in surf.items():
 sel=np.flatnonzero(np.linalg.norm(disp,axis=1)>.001);selection[k]=sel
for k,sel in selection.items():
 bind[k]=weights(O[obj[k]].evaluated_get(dg),sel)
 output[k+'sel']=sel
 if k in surf:
  output[k+'dent']=np.linalg.solve(jac(k,*bind[k]),surf[k][sel,:,None])[:,:,0]
 print(k,len(sel),flush=True)
F=[6581,6582,6583,6584,6585,6587,6589,6591,6593,6595,6597,6600,6604,6611,6618,6625,6633,6640,6648,6656,6664,6672]
output['frames']=F
for f in F:
 data,dg=snap(t,f)
 # Build a local contact patch from the post-skin surface.
 for k,ls in receivers.items():
  sel=selection[k];vk=data[k][sel];key=k+str(f)
  output[key+'v']=vk.astype('f')
  output[key+'jac']=jac(k,*bind[k]).astype('f')
  for j in ls:
   q=selection[j]
   delta=(jac(j,*bind[j])@output[j+'dent'][:,:,None])[:,:,0]
   data[j][q]+=delta
  center=np.array([vk[output[k+'dig']==j].mean(0) for j in range(5)])
  tr=merged(data,ls,center)
  query=near(vk,tr,16)
  vec=np.array([np.array(b[0])-pt if b[0]!=None else [50,50,50] for b,pt in zip(query,vk)])
  output[key+'vec']=vec.astype('f')
 if f in (6584,6595,6611,6672):print('pose',f,flush=True)
np.savez(P/'patch.npz',**output)
bpy.context.window.scene=S
