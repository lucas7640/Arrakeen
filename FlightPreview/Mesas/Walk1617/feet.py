# Do the soles stay on the stone and do they stay where they are put down? Measured on the finished meshes in the file, every frame. -- START END   (env OLD=1: the walk as it was)
import bpy,sys,os,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));D=bpy.data;s=bpy.context.scene;a=[int(x) for x in sys.argv[sys.argv.index('--')+1:]]
if not os.environ.get('OLD'):
    import walk_apply;walk_apply.apply(only_walk=True)
deck=D.objects['Palace landing decks | frame'];S={k:D.objects['Hayt | boot sole '+n] for k,n in(('l','1'),('r','-1'))};keep=set(S.values())|{D.objects['Hayt 1.6.2 rig'],D.objects['167 | Hayt'],deck}
for o in D.objects:
    if o.type in('MESH','CURVES') and o not in keep:o.hide_viewport=True
P={k:[] for k in S};fr=range(a[0],a[1]+1)
for f in fr:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();di=np.array(deck.matrix_world.inverted())
    for k,o in S.items():
        e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);e.to_mesh_clear();M=di@np.array(o.matrix_world);P[k].append(v.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3])
Z=23.3635;air=0;low=[];on={}
for k in S:
    p=np.array(P[k]);z=(p[:,:,2]-Z)*1000;mn=z.min(1);on[k]=mn<6;low.append(mn)
    touch=(z[:-1]<6)&(z[1:]<6);d=np.linalg.norm(p[1:,:,:2]-p[:-1,:,:2],axis=2)*1000;sl=np.array([np.median(d[i][touch[i]]) if touch[i].sum()>8 else np.nan for i in range(len(d))]);g=~np.isnan(sl)
    # how far the foot drifts while it stands flat, from landing to lifting
    runs=[];i=0
    while i<len(g):
        if g[i]:
            j=i
            while j<len(g) and g[j]:j+=1
            runs.append((a[0]+i,j-i,round(float(np.nansum(sl[i:j])),1)));i=j
        else:i+=1
    print('foot',k,'lowest point of the sole mm: deepest',round(float(mn.min()),1),'at',a[0]+int(mn.argmin()),'| standing slide per frame mm: middle',round(float(np.nanmedian(sl)),2),'worst',round(float(np.nanmax(sl)),1),'at',a[0]+int(np.nanargmax(sl)));print('   each time it stands (from frame, frames, total slide mm)',runs)
both=~(on['l']|on['r']);print('frames with no foot on the ground',int(both.sum()),[a[0]+int(i) for i in np.where(both)[0]][:20])
