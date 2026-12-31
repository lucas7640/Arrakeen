# What makes the sky, and does it change over the film? blender -b FILE -P sky_read.py
import bpy
D=bpy.data;s=bpy.context.scene;w=s.world;print('SKY world',w.name,'all worlds',[x.name for x in D.worlds],'action',w.animation_data.action.name if w.animation_data and w.animation_data.action else None,'tree action',w.node_tree.animation_data.action.name if w.node_tree.animation_data and w.node_tree.animation_data.action else None)
def dump(t,ind='  '):
    for n in t.nodes:
        ins=[]
        for i in n.inputs:
            if i.is_linked:ins.append(f'{i.name}<-'+','.join(f'{l.from_node.name}.{l.from_socket.name}' for l in i.links))
            elif hasattr(i,'default_value'):
                v=i.default_value;ins.append(f'{i.name}={[round(x,4) for x in v] if hasattr(v,"__len__") and not isinstance(v,str) else v}')
        ex=''
        if n.type=='VALTORGB':ex=' ramp '+str([(round(e.position,3),[round(c,3) for c in e.color]) for e in n.color_ramp.elements])
        if n.type in('MATH','VECT_MATH'):ex=' '+n.operation
        if n.type=='TEX_IMAGE' or n.type=='TEX_ENVIRONMENT':ex=' image '+str(n.image and n.image.filepath)
        if n.type=='GROUP':ex=' group '+n.node_tree.name
        print('SKY'+ind+n.name,'|',n.label,'|',n.type,'mute' if n.mute else '',ex,'|',*ins)
dump(w.node_tree)
if w.node_tree.animation_data:
    for d in w.node_tree.animation_data.drivers:print('SKY driver',d.data_path,d.driver.expression)
print('SKY objects',[(o.name,o.type,o.hide_render) for o in D.objects if any(k in o.name.lower() for k in('cloud','sky','haze','fog','mist','dome'))][:40]);print('SKY materials',[m.name for m in D.materials if any(k in m.name.lower() for k in('cloud','sky','haze','fog','mist','dome'))][:20]);print('SKY groups',[g.name for g in D.node_groups if any(k in g.name.lower() for k in('cloud','sky','haze'))])
for f in(1,1500,3000,4300,5000,6200,6500,6672):
    s.frame_set(f);print('SKY values',f,s.camera.name,[(n.label,round(n.outputs[0].default_value,4)) for n in w.node_tree.nodes if n.type=='VALUE'])
a=w.node_tree.animation_data
print('SKY animated',bool(a),a and a.action and a.action.name,a and len(a.drivers));print('SKY volumes',[(o.name,o.type) for o in D.objects if o.type=='VOLUME'][:20],[m.name for m in D.materials if m.node_tree and any(n.type in('VOLUME_PRINCIPLED','VOLUME_SCATTER','PRINCIPLED_VOLUME') for n in m.node_tree.nodes)][:20])
