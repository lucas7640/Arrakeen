# verify.py plus where things really are at some frames. blender -b FILE -P verify2.py -- OUT.json   (env APPLY=1 puts the walk in first, for the small working file)
import bpy,sys,os,json,time
import numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));out=sys.argv[sys.argv.index('--')+1]
if os.environ.get('APPLY'):
    import walk_apply;walk_apply.apply()
else:exec(open(H/'verify.py').read())
D=bpy.data;s=bpy.context.scene;P={}
for f in(5000,6200,6361,6450,6552,6588,6600,6672):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();P[f]={'camera':[list(r) for r in s.camera.matrix_world]}
    for rg in('Hayt 1.6.2 rig','Paul 1.6.2 rig'):
        o=D.objects[rg];P[f][rg]={b:list(o.matrix_world@o.pose.bones[b].head) for b in('pelvis','head','hand_l','hand_r','foot_l','foot_r')}
    if f>6340:
        o=next(o for o in D.objects['Hayt 1.6.2 rig'].children if o.name.startswith('Hayt | coat skirt'));e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);P[f]['skirt']=v[::9973].tolist();e.to_mesh_clear()
json.dump(P,open(out.replace('.json','_pos.json'),'w'));print('POS done')
