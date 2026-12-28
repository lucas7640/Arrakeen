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
from mathutils.bvhtree import BVHTree
num='08c';Q=np.load(P/'audit.npz')
old=dict(Q);old.update(np.load(P/'Review_08'/'verifiedb.npz'));Q=np.load(P/'Review_08c'/'walk.npz');cam=S.camera
cfg=np.load(A/'baseline.npz');R=cfg['rest'];names=list(cfg['names'])
F=np.diag([-1.,-1.,1.,1.]);F[:3,3]=[0,67.72,-23.3635]
parents=[];world=[];camera=[];lenses=[];basis=[];poses=[];sub=[];marker=0
orig=set(o.name for o in S.objects);new=[o for o in rig.children if o.name in orig]
assert len(rig.pose.bones)==55
print('active hair',[(o.name,o.hide_render)for o in new if 'hair' in o.name],flush=True)
t=compact()
for ob in new:
 if ob.type=='MESH' and any(a in ob.name for a in ['Hybrid |','trousers','shoulder board','eyes','head.001','cuff ','sash.','hands','coat','boot ','collar']):
  t.collection.objects.link(ob)
def item(n):return O['Hayt | '+n] if not n.startswith('Hybrid')else O[n]
a=item('Hybrid | Inner pleats')
print('keys',len(a.data.shape_keys.key_blocks),'coat vis',[(c.data_path,c.evaluate(6560)) for c in curves(a)])
meshes=['Hybrid | Inner pleats','Hybrid | Split overcoat','Hybrid | Gold front welts','trousers.001','coat','hands','head.001','eyes.001','sash.001','cuff -1.001','cuff 1.001','shoulder board -1','shoulder board 1','boot -1.001','boot 1.001']
out={}
def weighted(o):
 sums=np.array([sum(g.weight for g in v.groups) for v in o.data.vertices]);return [len(sums),float(sums.min()),float(sums.max())]
print('weights',[(o.name,weighted(o)) for o in new if o.name.startswith('Hybrid')],flush=True)
print('source vertices',[(k,float(abs(coords(item(k))*1500-old['Hayt | '+k]*1500).max()))for k in ['head.001','eyes.001','hands','cuff -1.001','cuff 1.001']])
for f in range(6480,6673):
 t.frame_set(f);diff=float(abs(np.array([np.array(b.matrix)for b in rig.pose.bones])-Q['pose'][f-6480]).max())
 if not 6480<=f<=6573:marker=max(marker,float(abs(np.array([np.array(b.matrix)for b in rig.pose.bones])-old['pose'][f-6480]).max()))
 if diff>.0001:print('delta',f,diff,flush=True)
 parents.append(F@np.array(deck.matrix_world.inverted()@rig.matrix_world));world.append(np.array(cam.matrix_world));basis.append(np.array([np.array(b.matrix_basis)for b in rig.pose.bones]));poses.append(np.array([np.array(b.matrix)for b in rig.pose.bones]));camera.append(np.array(rig.matrix_world.inverted()@cam.matrix_world));lenses.append(cam.data.lens)
 if not 6480<=f<=6575 and f not in [6480,6496,6505,6508,6510,6512,6515,6518,6520,6523,6525,6528,6531,6535,6538,6540,6543,6545,6548,6550,6552,6555,6558,6560,6563,6565,6568,6570,6572,6575,6579,6585,6591,6597,6604,6611,6630,6672]:continue
 dg=bpy.context.evaluated_depsgraph_get()
 bv=[BVHTree.FromObject(item(k),dg) for k in meshes]
 v=coords(a.evaluated_get(dg))
 def count(i,j):return len(bv[i].overlap(bv[j]))
 def union(ids,js):return sum(count(i,j)for i in ids for j in js)
 data=dict(t=float(a.data.shape_keys.eval_time),hidden=a.hide_render,pose=diff,thigh=count(0,3),thigh_outer=count(1,3),coat=count(0,4),boots=union([0,1],[13,14]),welts=count(1,2),skirt_layers=count(0,1),hands_skirt=union([5],[0,1]),wrists_skirt=union([9,10],[0,1]),hands_belt=count(5,8),hands_coat=count(5,4),wrist_belt=union([9,10],[8]),eyes=count(6,7),boards=union([11,12],[4]))
 out[f]=data
 if f==6560 or any(data[k] for k in ['thigh','boots','hands_skirt','wrists_skirt']):print(f,data,flush=True)
(P/('validation_'+num+'.json')).write_text(json.dumps(out,indent=1))

legs=[]
for i in range(6470*2,6574*2+1):
 t.frame_set(i//2,subframe=(i%2)/2);m=F@np.array(deck.matrix_world.inverted()@rig.matrix_world)
 legs.append([np.array(m@np.array(rig.pose.bones[j+'_'+sd].matrix))[:3,3] for sd in 'rl' for j in ['thigh','calf','foot']]);sample=[]
 for name in ('r','l'):
  j='foot_'+name;T=m@np.array(rig.pose.bones[j].matrix)@np.linalg.inv(R[names.index(j)])
  sole=cfg['sole_'+name]@T[:3,:3].T+T[:3,3];sample.append([*sole.mean(0)[:2],sole[:,2].min()])
 sub.append(sample)
np.savez(P/'Review_08c'/'verifiedc.npz',legs=legs,mx=parents,world=world,cam=camera,lens=lenses,basis=basis,pose=poses,feet=sub,marker=marker)
print('end anchor diff',marker,'peak',np.max(np.abs(poses-Q['pose'])),flush=True)
bpy.context.window.scene=S
