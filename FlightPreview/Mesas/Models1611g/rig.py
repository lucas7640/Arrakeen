# The motion rig of the old Hayt and everything used in the final clasp. Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
def info(o):
    a=o.animation_data;k=''
    if a and a.action:
        F=[f for l in a.action.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves];k=' '.join('%s%d:%d'%(f.data_path[:8],f.array_index,len(f.keyframe_points)) for f in F[:7])+' | %d-%d'%(min(f.keyframe_points[0].co[0] for f in F),max(f.keyframe_points[-1].co[0] for f in F))
    return k
s.frame_set(5761);root=D.objects['167 | Hayt']
def walk(o,d=0):
    if o.type in('EMPTY','ARMATURE') or info(o):
        M4=root.matrix_world.inverted()@o.matrix_world;print('RIG','  '*d+o.name,o.type,'at',np.round(np.array(M4.translation),3).tolist(),'rot',[round(math.degrees(q)) for q in M4.to_euler()],'scale %.3f'%M4.to_scale()[0],info(o),[(c.type,getattr(c,'target',None) and c.target.name) for c in o.constraints])
    for c in sorted(o.children,key=lambda c:c.name):walk(c,d+1)
walk(root)
for o in D.objects:
    if o.name.startswith('Hayt |'):
        for m in o.modifiers:
            if m.type=='HOOK':
                g=o.vertex_groups.get(m.vertex_group);print('HOOK',o.name,'->',m.object.name if m.object else None,'group',m.vertex_group,'falloff',m.falloff_type,round(m.falloff_radius,3),'strength',m.strength,'center',np.round(m.center,3).tolist())
for f in (6300,6600,6672):
    s.frame_set(f);cam=np.array(s.camera.matrix_world.translation)
    print('NEAR',f,[(o.name,o.users_collection[0].name if o.users_collection else '',round(d,2),o.parent.name if o.parent else '') for d,o in sorted(((float(np.linalg.norm(np.mean([o.matrix_world@Vector(b) for b in o.bound_box],0)-cam)*U),o) for o in s.objects if o.type in('MESH','CURVES') and not o.hide_render and max(o.dimensions)<4),key=lambda t:t[0])[:26] if not o.name.startswith('Hayt')])
for f in range(6360,6673,24):
    s.frame_set(f);print('POSE',f,{o.name[6:]:np.round(np.array((root.matrix_world.inverted()@o.matrix_world).translation),2).tolist() for o in root.children_recursive if o.type=='EMPTY'})