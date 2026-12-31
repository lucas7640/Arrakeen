# Hayt's long hair: the ends lie on his chest and shoulders instead of turning stiffly with the head, and swing a little with the steps and the stop.
# One small node group added after the hair's own modifiers; the hair itself is not changed.
import bpy,numpy as np
from pathlib import Path
from mathutils import Matrix
HERE=Path(__file__).resolve().parent;D=bpy.data;s=bpy.context.scene;NAME='Walk 1617 | Hair rests on the chest'
TOP,LOW,END=1.665/1.5,1.47/1.5,1.36/1.5                     # figure heights (rig units): above TOP it belongs to the head, below LOW to the chest; END: the tips
def group():
    g=D.node_groups.new(NAME,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    for n in('Chest','Sway'):g.interface.new_socket(n,in_out='INPUT',socket_type='NodeSocketObject')
    g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes;L=g.links.new;a=N.new('NodeGroupInput');z=N.new('NodeGroupOutput')
    pos=N.new('GeometryNodeInputPosition');ch=N.new('GeometryNodeObjectInfo');ch.transform_space='RELATIVE';L(a.outputs['Chest'],ch.inputs['Object']);sw=N.new('GeometryNodeObjectInfo');sw.transform_space='ORIGINAL';L(a.outputs['Sway'],sw.inputs['Object'])
    tp=N.new('FunctionNodeTransformPoint');L(pos.outputs[0],tp.inputs[0]);L(ch.outputs['Transform'],tp.inputs[1])
    sp=N.new('ShaderNodeSeparateXYZ');L(pos.outputs[0],sp.inputs[0]);ss=N.new('ShaderNodeSeparateXYZ');L(sw.outputs['Location'],ss.inputs[0])
    def ramp(sock,lo,hi,a0,a1):
        m=N.new('ShaderNodeMapRange');m.interpolation_type='SMOOTHSTEP';L(sock,m.inputs['Value']);m.inputs['From Min'].default_value=lo;m.inputs['From Max'].default_value=hi;m.inputs['To Min'].default_value=a0;m.inputs['To Max'].default_value=a1;return m.outputs[0]
    w=ramp(sp.outputs['Z'],LOW,TOP,1,0);e=ramp(sp.outputs['Z'],END,LOW+.03,1,0);back=ramp(sp.outputs['Y'],-.01,.05,0,1)
    mx=N.new('ShaderNodeMix');mx.data_type='FLOAT';L(back,mx.inputs[0]);L(ss.outputs['Y'],mx.inputs[2]);L(ss.outputs['Z'],mx.inputs[3]);cb=N.new('ShaderNodeCombineXYZ');L(ss.outputs['X'],cb.inputs[0]);L(mx.outputs[0],cb.inputs[1])
    sc=N.new('ShaderNodeVectorMath');sc.operation='SCALE';L(cb.outputs[0],sc.inputs[0]);L(e,sc.inputs['Scale'])
    df=N.new('ShaderNodeVectorMath');df.operation='SUBTRACT';L(tp.outputs[0],df.inputs[0]);L(pos.outputs[0],df.inputs[1]);d2=N.new('ShaderNodeVectorMath');d2.operation='SCALE';L(df.outputs[0],d2.inputs[0]);L(w,d2.inputs['Scale'])
    ad=N.new('ShaderNodeVectorMath');ad.operation='ADD';L(d2.outputs[0],ad.inputs[0]);L(sc.outputs[0],ad.inputs[1]);st=N.new('GeometryNodeSetPosition');L(a.outputs['Geometry'],st.inputs['Geometry']);L(ad.outputs[0],st.inputs['Offset']);L(st.outputs[0],z.inputs[0]);return g
def store():
    # the long hair as it was grown once in the rest pose (hair_store.py); the groom and older stored copies are switched off, not thrown away in the city file
    p=HERE/'work/hair_store.blend';o=D.objects.get('Hayt | hair')
    if not o or not p.exists():print('HAIR grown as before');return
    with D.libraries.load(str(p)) as (a,b):b.hair_curves=a.hair_curves[:1]
    o.data.use_fake_user=True;o.data=b.hair_curves[0]
    for m in o.modifiers:m.show_viewport=m.show_render=False
    q=D.objects.get('Focus | Hayt | hair draped')
    if q:D.objects.remove(q)
    print('HAIR stored strands',len(o.data.curves))
def apply():
    store()
    rig=D.objects['Hayt 1.6.2 rig'];Q=np.load(HERE/'work/walk.npz');B0=lambda b:np.array(rig.data.bones[b].matrix_local);g=group();done=[];coll=rig.users_collection[0]
    sw=D.objects.new('Hayt | hair sway (data only)',None);coll.objects.link(sw);sw.hide_render=True;fr=Q['fr'];v=Q['sway']/1.5
    for i in range(3):sw.location[i]=0;sw.keyframe_insert('location',index=i,frame=int(fr[0]))
    a=sw.animation_data;cb=next(c for l in a.action.layers for t in l.strips for c in t.channelbags)
    for i in range(3):
        fc=cb.fcurves.find('location',index=i);fc.keyframe_points.clear();fc.keyframe_points.add(len(fr));fc.keyframe_points.foreach_set('co',np.c_[fr,v[:,i]].astype('f').ravel());fc.keyframe_points.foreach_set('interpolation',np.full(len(fr),1,'i'));fc.update()
    for o in list(D.objects):
        if not((o.type=='CURVES' and o.name.startswith('Hayt | hair')) or 'distant hair' in o.name) or o.parent!=rig or o.parent_bone!='head':continue
        # an empty that rides on the chest and coincides with the hair object while he stands in his rest pose
        L_=rig.data.bones['spine_03'].length;Lh=rig.data.bones['head'].length;tail=lambda b,l:B0(b)@np.array(Matrix.Translation((0,l,0)));O=tail('head',Lh)@np.array(o.matrix_parent_inverse)@np.array(o.matrix_basis)
        e=D.objects.new(o.name+' | chest anchor',None);coll.objects.link(e);e.hide_render=True;e.empty_display_size=.02;e.parent=rig;e.parent_type='BONE';e.parent_bone='spine_03';e.matrix_parent_inverse=Matrix(np.linalg.inv(tail('spine_03',L_)).tolist());e.matrix_basis=Matrix(O.tolist())
        d=np.abs(O-np.eye(4)).max();m=o.modifiers.new('Rests on the chest','NODES');m.node_group=g
        for it in g.interface.items_tree:
            if it.item_type=='SOCKET' and it.in_out=='INPUT' and it.name in('Chest','Sway'):setattr(getattr(m.properties.inputs,it.identifier),'value',e if it.name=='Chest' else sw)
        done.append((o.name,round(float(d),4)))
    print('HAIR',done)
