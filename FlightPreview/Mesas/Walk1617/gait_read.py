import bpy,sys,numpy as np
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
root=D.objects['167 | Hayt'];rig=D.objects['Hayt 1.6.2 rig'];deck=D.objects['Palace landing decks | frame'];hide=[o for o in D.objects if o.type in('MESH','CURVES')]
for o in hide:o.hide_viewport=True
soles={}
for sd,g in(('l','1'),('r','-1')):
    o=next(o for o in D.objects if o.name.startswith('Hayt | boot sole '+g) and o.parent==rig);a=coords(o.data);a=a[a[:,2]<a[:,2].min()+.010];soles[sd]=a[::max(1,len(a)//200)];print('sole',sd,o.name,a.min(0).round(3)*1.5,a.max(0).round(3)*1.5)
B0={b.name:np.array(b.matrix_local) for b in rig.data.bones};J=['pelvis','spine_03','head','thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r','upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r']
out={k:[] for k in J};S={k:[] for k in('l','r')};R=[];C=[];fr=np.arange(6040,6673)
for f in fr:
    s.frame_set(int(f));k=np.array(deck.matrix_world.inverted()@rig.matrix_world);R.append(k);C.append(np.array(deck.matrix_world.inverted()@s.camera.matrix_world))
    for j in J:out[j].append((k@np.array(rig.pose.bones[j].matrix)))
    for sd in S:
        m=k@np.array(rig.pose.bones['foot_'+sd].matrix)@np.linalg.inv(B0['foot_'+sd]);S[sd].append(soles[sd]@m[:3,:3].T+m[:3,3])
np.savez(Path(__file__).parent/'work/gait0.npz',fr=fr,R=np.array(R),C=np.array(C),Sl=np.array(S['l']),Sr=np.array(S['r']),**{j:np.array(v) for j,v in out.items()})
print('SAVED',round(time.time()-T0,1))
