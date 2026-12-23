from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
root=D.objects['167 | Hayt']
for f in (6400,6672):
    s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();R=root.matrix_world.inverted()
    for a in ('Hayt 1.6.2 rig','Paul 1.6.2 rig'):
        o=D.objects[a];e=o.evaluated_get(dg);print('DBG',f,a,{b:np.round(np.array((R@o.matrix_world@e.pose.bones[b].matrix).translation),3).tolist() for b in('Root','upperarm_r','lowerarm_r','hand_r','index_01_r','thigh_r','foot_r','head')})
    for o in s.objects:
        if o.name.split(' | ')[-1].startswith(('hands','sleeve hem -1')) and not o.hide_render and o.modifiers:
            e=o.evaluated_get(dg).to_mesh();q=coords(e);M4=np.array(R@o.matrix_world);q=q@M4[:3,:3].T+M4[:3,3];print('DBG',f,o.name,q.min(0).round(3),q.max(0).round(3))