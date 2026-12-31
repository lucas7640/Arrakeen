# every joint of Hayt for every frame, in his own space, plus where he stands on the deck. Runs on work/light.blend with WEAR set. -- OUT.npz
import bpy,sys,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import walk_apply;walk_apply.apply();D=bpy.data;s=bpy.context.scene;rig=D.objects['Hayt 1.6.2 rig'];deck=D.objects['Palace landing decks | frame'];keep=(rig,deck)
for o in D.objects:
    if o.type in('MESH','CURVES'):o.hide_viewport=True
fr=np.arange(6280,6673);N=[b.name for b in rig.data.bones];inv=np.linalg.inv;B=np.array([np.array(b.matrix_local) for b in rig.data.bones]);R=[];G=[]
for f in fr:
    s.frame_set(int(f));R.append(np.array(deck.matrix_world.inverted()@rig.matrix_world));G.append([np.array(rig.pose.bones[n].matrix)@inv(b) for n,b in zip(N,B)])
R,G=np.array(R),np.array(G);G[:,:,:3,3]*=1.5;print('scale of deck space',np.linalg.norm(R[0][:3,0]));B=B.copy();B[:,:3,3]*=1.5;np.savez(sys.argv[-1],fr=fr,root=R,G=G,names=np.array(N),B0=B);print('POSE saved',G.shape)
