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

out=P/'Review_08c';out.mkdir(exist_ok=True)
print('anchor rig',rig.name,root.name,root.parent.name)
for o in [rig,root,root.parent,O['Hayt | hands'],O['1.6.11g | Hayt, distant'],O['Hybrid | Inner pleats']]:
 print(o.name,o.parent.name if o.parent else None,o.type,[(fc.data_path,fc.array_index,len(fc.keyframe_points))for fc in curves(o)[:6]])
 for fc in curves(o):
  if 'hide'in fc.data_path:print('vis',fc.data_path,[(p.co.x,p.co.y)for p in fc.keyframe_points][-10:])
t=compact();cam=S.camera
for obj in [O['Hayt | hands'],O['1.6.11g | Hayt, distant'],O['Hybrid | Inner pleats']]:t.collection.objects.link(obj)
a=[];rr=[];cm=[];lens=[];vis=[]
for f in range(6390,6673):
 t.frame_set(f)
 mat=np.array(deck.matrix_world.inverted()@rig.matrix_world)
 C=np.array(rig.matrix_world.inverted()@cam.matrix_world)
 cp=np.linalg.inv(C)@np.array(rig.pose.bones['head'].matrix)
 if f%10==0 and f<6540:print(f, [o.hide_render for o in [O['Hayt | hands'],O['1.6.11g | Hayt, distant']]],np.round(cp[:3,3],2))
 rr.append(mat);cm.append(C);lens.append(cam.data.lens)
 vis.append([o.hide_render for o in [O['Hayt | hands'],O['1.6.11g | Hayt, distant']]])
 a.append(np.array([np.array(b.matrix_basis)for b in rig.pose.bones]))
np.savez(out/'anchors.npz',fr=np.arange(6390,6673),mx=rr,cam=cm,lens=lens,basis=a,vis=vis)
