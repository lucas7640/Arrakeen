from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
J=json.loads(D.texts['1.6.11g | Old and new parts'].as_string());old=set(J['old']['people']);s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
P=[o for o in D.collections['1.6.11g | People, light versions'].all_objects if o.type=='MESH'];C={o:np.array(o.matrix_world.translation) for o in P}
print('NEAR old hidden',len(old),list(old)[:12])
R={o:[] for o in P}
for k in dg.object_instances:
    if k.object.type!='MESH':continue
    q=np.array(k.matrix_world.translation)
    for o in P:
        c=np.array(o.matrix_world@(sum((Vector(b) for b in o.bound_box),Vector())/8));oo=k.object.original
        if oo.name==o.name:continue
        d=np.linalg.norm((q-c)[:2])*1.5
        if d<1.3 and abs(q[2]-c[2])<3:R[o].append((round(d,2),k.is_instance,oo.name,k.parent.original.name if k.parent else '',oo.hide_render,k.parent.original.hide_render if k.parent else None))
for o in P:print('NEAR',o.name,[round(float(v),1) for v in C[o]],o.parent and o.parent.name,sorted(set(R[o]))[:7])