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

def setkeys(rig,frames,keys):
 ad=rig.animation_data
 bg=next(bg for layer in ad.action.layers for st in layer.strips for bg in st.channelbags if bg.slot==ad.action_slot)
 curves={(fc.data_path,fc.array_index):fc for fc in bg.fcurves}
 for (bone,attr),arr in keys.items():
  path=rig.pose.bones[bone].path_from_id(attr)
  if attr=='rotation_quaternion':
   arr=np.array([np.array(Matrix(mat.tolist()).to_quaternion()) for mat in arr])
   ref=np.array([curves[path,i].evaluate(int(frames[0])) for i in range(4)]) if (path,0)in curves else np.array([1.,0.,0.,0.])
   for i in range(len(arr)):
    if arr[i]@ref<0:arr[i]*=-1.
    ref=arr[i]
  for idx,v in enumerate(arr.T):
   c=curves.get((path,idx)) or bg.fcurves.new(path,index=idx)
   # All original samples outside the edit range are carried through unchanged.
   rows=[(float(p.co.x),float(p.co.y))for p in c.keyframe_points if p.co.x<frames[0] or p.co.x>frames[-1]]
   if not rows and frames[0]>5761:rows=[(5761,float(v[0]))]
   rows.extend(zip(frames,v));rows.sort()
   c.keyframe_points.clear();c.keyframe_points.add(len(rows))
   c.keyframe_points.foreach_set('co',np.array(rows,'f').ravel())
   for k in c.keyframe_points:k.interpolation='LINEAR'
   c.update()
 ad.action.update_tag();rig.update_tag()

assert sha(D.filepath)=='307153f005c136fb5f8c810f1ac096ec207c2518662005e9b0d832776ef1451b'
data=P/'Review_08c'
N=np.load(data/'walk.npz')
fit=np.load(data/'envelope.npz')
V=N['pose'];R=N['rest'];bones=list(N['names']);bi=bones.index
kin=V@np.linalg.inv(R);kin=np.linalg.inv(kin[:,bi('pelvis')])[:,None]@kin;kin[:,:,:3,3]*=1500
cloth=trim=None
def grid(nx,ny,loop=False):
 return [(j*nx+i,j*nx+(i+1)%nx,(j+1)*nx+(i+1)%nx,(j+1)*nx+i)for j in range(ny-1) for i in range(nx if loop else nx-1)]
def drape():
 # Underrobe and split outer coat. Use the donor dimensions at rest. For this shot,
 # invert the three actual joint transforms to store a corrective over the skin.
 centers=fit['centers'];radius=fit['polar'];z=fit['z']
 def sample(lvl,theta,extra):
  ids=(np.arange(len(z))[lvl])[:,None];x=(theta*64/(2*math.pi))%64;left=x.astype(int)%64;t=x-np.floor(x)
  r=radius[:,ids,left]*(1-t)+radius[:,ids,(left+1)%64]*t+extra
  xy=centers[:,ids]+r[...,None]*np.stack([np.sin(theta),-np.cos(theta)],-1)
  return np.concatenate([xy,np.broadcast_to(z[ids][None,:,:,None],(*xy.shape[:-1],1))],axis=3)
 def bake(name,a,faces,mat):
  v=a.reshape(len(a),-1,3);x,y,h=v[0].T
  thigh=np.round(np.clip((1150-h)/540,0,1)*.32,3)
  left=np.round(thigh*np.clip(.5+x/180,0,1),3);right=thigh-left
  ws={'pelvis':1-thigh,'thigh_l':left,'thigh_r':right}
  o=O['Hybrid | '+name]
  ks=o.data.shape_keys
  for j,target in enumerate(v[1:]):
   if not 6480<=j+6480<=6573:continue
   mats=sum(w[:,None,None]*kin[j,bi(g),:3,:] for g,w in ws.items())
   x=np.linalg.solve(mats[:,:,:3],(target-mats[:,:,3])[...,None])[...,0]
   key=ks.key_blocks[j+1]
   key.data.foreach_set('co',np.ascontiguousarray(x/1500,dtype='f').ravel())
 a=np.tile(np.arange(192)*(2*math.pi/192),(len(z),1));t=np.clip((1163-z[:,None])/550,0,1)
 pleat=-1+3.*t*(1+np.cos(a*48))
 bake('Inner pleats',sample(slice(None),a,pleat),grid(a.shape[1],len(z),True),cloth)
 # Two outer leaves widen away from the waist, exposing the center pleats.
 u=np.linspace(0,1,77)[None,:];phase=t[2:];start=.036+.205*phase;end=math.pi-.09-.056*phase
 th=start+(end-start)*u
 panels=[];gold=[];fp=[];fg=[]
 for sd in (1,-1):
  a=th if sd>0 else -th[:,::-1];ny,nx=a.shape
  amt=8.+phase*(8.5+7*np.cos(12*a)**2)
  v=sample(slice(2,None),a,amt)
  edge=np.minimum(abs(a),math.pi-abs(a));v[:,:-1]+=np.clip((.62-edge[:-1])*6,0,1)[None,:,:,None]*np.clip((790-v[:,:-1,:,2:])/150,0,1)*.93*(v[:,1:]-v[:,:-1])
  for face in grid(nx,ny):fp.append(tuple(i+len(panels)*nx*ny for i in face))
  panels.append(v.reshape(len(v),-1,3))
  ag=(start+.024*np.array([[0.,.48,.96]]))*sd
  if sd<0:ag=ag[:,::-1]
  g=sample(slice(2,None),ag,11.1+phase*(8.5+7*np.cos(12*ag)**2))
  g[:,:-1]+=np.clip((790-g[:,:-1,:,2:])/150,0,1)*.93*(g[:,1:]-g[:,:-1])
  for face in grid(3,ny):fg.append(tuple(i+len(gold)*3*ny for i in face))
  gold.append(g.reshape(len(g),-1,3))
 bake('Split overcoat',np.concatenate(panels,axis=1),fp,cloth)
 bake('Gold front welts',np.concatenate(gold,axis=1),fg,trim)

drape()
fields={}
ff=N['fr'];ix=ff-6469
for obj,last in [(root,6570),(rig,6469)]:
 for c in curves(obj):
  if len(c.keyframe_points)<150:continue
  if obj==rig and not c.data_path.startswith('pose.bones'):continue
  changes=[(k,c.evaluate(float(N['shift'][round(k.co.x)-6150]))) for k in c.keyframe_points if 6150<=k.co.x<=last]
  for k,v in changes:k.co.y=v
  c.update()
 obj.animation_data.action.update_tag();obj.update_tag()
fields['Root','location']=N['basis'][ix,0,:3,3]
for j in N['edit']:
 a=N['basis'][ix,bi(j)]
 fields[str(j),'rotation_quaternion']=a[:,:3,:3]
 if j=='pelvis':fields[str(j),'location']=a[:,:3,3]
setkeys(rig,ff,fields)
rig.animation_data.action.name='Hayt 08c | Deck approach'
target=P/'Hayt_08c_Gait.blend';assert not target.exists()
assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(target),copy=True,compress=True,relative_remap=True)
