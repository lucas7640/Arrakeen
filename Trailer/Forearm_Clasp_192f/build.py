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

assert sha(src)==digest

def eased(t):
 a=max(0.,min(1.,t));return a*a*a*(10.-15.*a+6.*a*a)
def framing(source,lens,f,option):
 m=Matrix(source.tolist()).normalized()
 if option==0:return m,float(lens)
 k=eased((f-6552)/22.)*(1.-eased((f-6610)/56.))
 # Retreat along the horizontal head axis. Keep the original pan, camera roll and shot timing.
 back,h,tilt,goal=[(48,20,2.,17.9),(84,32,5.8,16.45)][option-1]
 axis=m.to_3x3().col[2].copy();axis.z=0.;axis.normalize()
 m.translation+=(axis*back+Vector((0,0,h)))*(k/1500)
 return m@Matrix.Rotation(math.radians(tilt*k),4,'X'),lens*(1.-(1-goal/19.7)*k)

def optics():
 t=compact()
 rows=[];verify={}
 for f in range(6553,6666):
  t.frame_set(f)
  orig=rig.matrix_world.inverted()@camera.matrix_world
  rel,lens=framing(np.array(orig),cam.lens,f,1)
  wanted=camera.matrix_basis@orig.inverted()@rel
  ang=wanted.to_euler(camera.rotation_mode,camera.rotation_euler)
  rows.append((f,tuple(wanted.translation),tuple(ang),lens))
  verify[f]=np.array(rel)
 bpy.context.window.scene=S;bpy.data.scenes.remove(t)
 for o,prop,j in ((camera,'location',1),(camera,'rotation_euler',2),(cam,'lens',3)):
  for fc in curves(o):
   if fc.data_path!=prop:continue
   for f,x,a,l in rows:
    pt=fc.keyframe_points[f-1];assert pt.co.x==f
    pt.co.y=(x[fc.array_index]if j==1 else a[fc.array_index] if j==2 else l)
   fc.update()
  o.update_tag()
 np.savez(P/'intended.npz',f=np.array(list(verify)),rel=np.array(list(verify.values())),lens=[row[-1]for row in rows])
optics()

def pressure():
 pack=np.load(P/'patch.npz');pads=np.load(P/'pads4.npz');fs=list(pack['frames'])
 kf=[6580]+fs
 def force(f):return {6580:0,6581:.15,6582:.42,6583:.78}.get(int(f),1.)
 for k in ['P3','P4','P7','H0','H1','H2','P5']:
  o=O[obj[k]]
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  v=coords(o);sel=pack[k+'sel']
  def shape(label,xyz,vals):
   arr=v.copy();arr[sel]+=xyz/1500.
   key=o.shape_key_add(name='1.92f | '+label,from_mix=False)
   key.data.foreach_set('co',arr.ravel());key.slider_min=-1;key.slider_max=1
   for f,x in zip(kf,vals):
    key.value=float(x);key.keyframe_insert(data_path='value',frame=int(f))
  if k in ('H2','P5'):
   for j,d in enumerate(pads[k+'data']):
    shape('Finger pressure %02d'%j,d,[0.]+[force(f)*x for f,x in zip(fs,pads[k+'ctrl'][:,j])])
  else:shape('Fabric under fingers',pack[k+'dent'],[force(f)for f in kf])
  for c in curves(o.data.shape_keys):
   if '1.92f |' in c.data_path:
    for key in c.keyframe_points:key.interpolation='LINEAR'
    c.update()
  o.data.update()
pressure()

out=P/'Arrakis_1_92f_F01_Perspective_Clasp.blend';assert not out.exists()
assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,relative_remap=True)
