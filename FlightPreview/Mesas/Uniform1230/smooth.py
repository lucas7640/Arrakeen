# Looks for jumps: how fast every joint moves and how suddenly that changes, over the whole visible walk and clasp. Runs on work/light.blend.
import bpy,sys,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));D=bpy.data;s=bpy.context.scene;import walk_apply;walk_apply.apply()
for o in D.objects:
    if o.type in('MESH','CURVES'):o.hide_viewport=True
deck=D.objects['Palace landing decks | frame'];R={'Hayt':D.objects['Hayt 1.6.2 rig'],'Paul':D.objects['Paul 1.6.2 rig']};fr=np.arange(6340,6673);P={(k,b.name):[] for k,r in R.items() for b in r.pose.bones if k=='Hayt' or b.name.endswith('_r')};rel=[]
for f in fr:
    s.frame_set(int(f));di=deck.matrix_world.inverted()
    for k,r in R.items():
        m=di@r.matrix_world
        for b in r.pose.bones:
            if (k,b.name) in P:P[k,b.name].append((m@b.tail)[:])
    h,p=R['Hayt'],R['Paul'];hh=h.matrix_world@h.pose.bones['hand_r'].matrix;pf=p.matrix_world@p.pose.bones['lowerarm_r'].matrix;ph=p.matrix_world@p.pose.bones['hand_r'].matrix;hf=h.matrix_world@h.pose.bones['lowerarm_r'].matrix
    rel.append([(pf.inverted()@hh@h.pose.bones['middle_01_r'].bone.matrix_local.inverted().to_3x3().to_4x4()).translation[:] ,(pf.inverted()@hh).translation[:],(hf.inverted()@ph).translation[:]])
A=[]
for k,x in P.items():
    if k[0]=='Paul':i0=6552-6340
    else:i0=0
    x=np.array(x)[i0:]*1000;j=np.linalg.norm(np.diff(x,3,axis=0),axis=1);i=int(j.argmax());A.append((round(float(j[i]),1),*k,int(fr[i0+i+1])))
A.sort(reverse=True);print('JUMPS mm (third difference, largest)',A[:14])
q=np.array(rel)[:,1:]*1500;h=q[6598-6340:];print('GRIP moves while they shake and hold mm: Hayt hand on Paul forearm',np.ptp(h[:,0],axis=0).round(2),'Paul hand on Hayt forearm',np.ptp(h[:,1],axis=0).round(2))
c=np.array([(np.array(P['Hayt','hand_r'])[i]*1000)[2] for i in range(6590-6340,6640-6340,3)]);print('height of the joined hands mm',(c-c[-1]).round(1))
