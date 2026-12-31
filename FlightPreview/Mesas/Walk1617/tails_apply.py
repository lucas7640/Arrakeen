# The green tails follow their cloth run (tail_sim.py): one hidden mesh keeps every frame, a small node group reads the points, also between frames.
import bpy,numpy as np
D=bpy.data;NAME='Walk 1617 | Tails follow the cloth'
def nodes(cache,n,f0,nf):
    t=D.node_groups.new(NAME,'GeometryNodeTree');t.is_modifier=True
    for w in('INPUT','OUTPUT'):t.interface.new_socket(name='Geometry',in_out=w,socket_type='NodeSocketGeometry')
    N=t.nodes;ln=t.links.new
    def put(x,sk):
        if hasattr(x,'links'):ln(x,sk)
        else:sk.default_value=x
    def M(op,a,b=0.):q=N.new('ShaderNodeMath');q.operation=op;put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[0]
    gi,go=N.new('NodeGroupInput'),N.new('NodeGroupOutput');oi=N.new('GeometryNodeObjectInfo');oi.inputs['Object'].default_value=cache;oi.transform_space='ORIGINAL';ip=N.new('GeometryNodeInputPosition').outputs[0];na=N.new('GeometryNodeInputNamedAttribute');na.data_type='INT';na.inputs['Name'].default_value='tail_point'
    fr=M('MINIMUM',M('MAXIMUM',M('SUBTRACT',N.new('GeometryNodeInputSceneTime').outputs['Frame'],float(f0)),0.),nf-1.001);k0=M('FLOOR',fr);kf=M('SUBTRACT',fr,k0);P=[]
    for off in(0.,1.):
        q=N.new('GeometryNodeSampleIndex');q.data_type='FLOAT_VECTOR';q.domain='POINT';q.clamp=True;ln(oi.outputs['Geometry'],q.inputs['Geometry']);put(ip,q.inputs['Value']);put(M('ADD',na.outputs['Attribute'],M('MULTIPLY',M('ADD',k0,off),float(n))),q.inputs['Index']);P.append(q.outputs[0])
    mx=N.new('ShaderNodeMix');mx.data_type='VECTOR';put(kf,mx.inputs[0]);ln(P[0],mx.inputs[4]);ln(P[1],mx.inputs[5]);st=N.new('GeometryNodeSetPosition');ln(gi.outputs[0],st.inputs['Geometry']);ln(mx.outputs[1],st.inputs['Position']);ln(st.outputs[0],go.inputs[0]);return t
def apply(path):
    import wardrobe
    from pathlib import Path
    Z=np.load(path);P=Z['P'];f0=int(Z['f0']);nf,n=P.shape[:2];G=np.load(Path(path).parent/'tail_grid.npz');rig=D.objects['Hayt 1.6.2 rig'];C=D.collections[wardrobe.NEW]
    me=D.meshes.new('Hayt | tails cloth run');me.vertices.add(nf*n);me.vertices.foreach_set('co',(P/1.5).astype('f').ravel());co=D.objects.new('Hayt | tails cloth run (data only)',me);C.objects.link(co);co.parent=rig;co.hide_render=True;co.display_type='BOUNDS';t=nodes(co,n,f0,nf)
    for k,s in enumerate((-1,1)):
        o=next(o for o in C.objects if o.name.startswith('Field | Side tail %d'%s));g=G['G%d'%s];ix=np.empty(g.size,'i');ix[g.ravel()]=np.arange(g.size)+k*g.size
        d=o.data;d.attributes.new('tail_point','INT','POINT').data.foreach_set('value',ix)
        for m in o.modifiers:
            if m.type=='ARMATURE':m.show_viewport=m.show_render=False
        m=o.modifiers.new('Tails follow the cloth','NODES');m.node_group=t;o.modifiers.move(len(o.modifiers)-1,0);o.matrix_basis=o.matrix_basis.Identity(4)
    print('TAILS in place, frames',f0,'to',f0+nf-1)
