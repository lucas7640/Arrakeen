from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
H=[o for o in D.objects if o.name.startswith('Gear 2.5') and 'flight' in o.keys()];ck=D.objects['Cockpit 2.4 | frame'];A=[o for o in D.objects if o.name.startswith('Gear 2.5 | fore') and o.type=='MESH' and 'port' in o.name]
for o in s.objects:
    if o.type!='EMPTY' and o not in A:o.hide_viewport=True
last=None
for f in range(5590,5612):
    s.frame_set(f);q={o.name[11:]:o.matrix_basis.to_quaternion() for o in H};I=ck.matrix_world.inverted()
    if last:st=max(((math.degrees(2*math.acos(min(1,abs(q[k].dot(last[k]))))),k) for k in q));print('GQ',f,round(st[0],2),st[1],[(o.name[16:],np.round(np.array((I@o.matrix_world).translation),3).tolist()) for o in A[:3]])
    last=q
h=next(o for o in H if 'fore hip hinge port' in o.name)
for l in h.animation_data.action.layers:
    for st in l.strips:
        for cb in st.channelbags:
            for fc in cb.fcurves:print('KEYS',fc.data_path,fc.array_index,[(int(k.co[0]),round(k.co[1],3)) for k in fc.keyframe_points if 5592<=k.co[0]<=5608])