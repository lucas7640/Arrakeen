# Read-only fingerprint of a city file. Run on 1.6.11b and 1.6.11c, then compare with compare.py.
# blender -b FILE -P state.py -- OUT.json
import bpy,sys,json,hashlib,re,time,numpy as np
D=bpy.data;s=bpy.context.scene;out=sys.argv[sys.argv.index('--')+1];T=time.time()
H=lambda b:hashlib.sha1(b).hexdigest()[:16]
def arr(c,k,n,t='f'):
    a=np.empty(n,t);c.foreach_get(k,a);return a.tobytes()
def rna(x,depth=0,skip=('rna_type',)):
    r=[]
    for p in x.bl_rna.properties:
        if p.identifier in skip or p.type=='COLLECTION':continue
        try:v=getattr(x,p.identifier)
        except Exception:continue
        if p.type=='POINTER':r.append((p.identifier,getattr(v,'name',None) if v is not None else None))
        elif getattr(p,'is_array',False):r.append((p.identifier,[round(float(q),6) for q in np.array(v).ravel()]))
        elif p.type=='FLOAT':r.append((p.identifier,round(v,6)))
        else:r.append((p.identifier,str(v)))
    return r
VOL=('rna_type','select','is_evaluated','session_uid','users','tag','is_library_indirect','is_runtime_data','original','id_data','active','show_options','location_absolute','dimensions','width_hidden','bound_box','is_active_output','parent','warning_propagation')
def nodes(t):
    r=[]
    for n in t.nodes:
        r.append((n.bl_idname,n.name,rna(n,skip=VOL+('location','width','height')),[(i.identifier,str([round(float(q),6) for q in i.default_value]) if hasattr(i,'default_value') and hasattr(i.default_value,'__len__') and not isinstance(i.default_value,str) else str(getattr(i.default_value,'name',i.default_value)) if hasattr(i,'default_value') else '') for i in n.inputs]))
        if n.bl_idname=='ShaderNodeValToRGB':r.append([(round(e.position,6),[round(q,6) for q in e.color]) for e in n.color_ramp.elements])
    r.append(sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links))
    return H(repr(r).encode())
S={}
s.frame_set(1)
S['meshes']={}
for m in D.meshes:
    nl=len(m.loops);np_=len(m.polygons)
    S['meshes'][m.name]=H(arr(m.vertices,'co',len(m.vertices)*3)+arr(m.loops,'vertex_index',nl,'i')+arr(m.polygons,'loop_start',np_,'i')+arr(m.polygons,'material_index',np_,'i')+repr([x.name if x else None for x in m.materials]).encode())
S['shape']={k.name:H(b''.join(arr(b.data,'co',len(b.data)*3) for b in k.key_blocks)) for k in D.shape_keys}
S['objects']={}
for o in D.objects:
    S['objects'][o.name]=dict(data=(o.type,o.data.name if o.data else None),matrix=[round(float(q),5) for q in np.array(o.matrix_world).ravel()],parent=o.parent.name if o.parent else None,
        vis=(o.hide_render,o.hide_viewport,o.visible_camera,o.visible_shadow),slots=[(x.link,x.material.name if x.material else None) for x in o.material_slots],
        mods=[(m.name,m.type,m.show_render,m.show_viewport,m.node_group.name if m.type=='NODES' and m.node_group else '') for m in o.modifiers],
        cons=[(c.name,c.type,round(c.influence,5)) for c in o.constraints],coll=sorted(c.name for c in o.users_collection),
        act=o.animation_data.action.name if o.animation_data and o.animation_data.action else None,
        drv=[(d.data_path,d.array_index,d.driver.expression) for d in o.animation_data.drivers] if o.animation_data else [])
S['materials']={m.name:nodes(m.node_tree)+H(repr(rna(m,skip=VOL)).encode()) if m.node_tree else '' for m in D.materials}
S['groups']={g.name:nodes(g) for g in D.node_groups}
S['lights']={l.name:H(repr(rna(l,skip=VOL)).encode()) for l in D.lights}
S['cameras']={c.name:H(repr(rna(c,skip=VOL)).encode()) for c in D.cameras}
S['worlds']={w.name:nodes(w.node_tree) if w.node_tree else '' for w in D.worlds}
S['collections']={c.name:(c.hide_render,c.hide_viewport,len(c.objects)) for c in D.collections}
S['render']=rna(s.render)+rna(s.cycles)+rna(s.view_settings)
S['images']={i.name:bpy.path.abspath(i.filepath) for i in D.images}
h=hashlib.sha256()
S['actions']={}
for a in D.actions:
    b=b''
    for l in a.layers:
        for st in l.strips:
            for ch in st.channelbags:
                for f in ch.fcurves:
                    n=len(f.keyframe_points)*2;b+=(f.data_path+str(f.array_index)).encode()+b''.join(arr(f.keyframe_points,k,n) for k in ('co','handle_left','handle_right'))
    S['actions'][a.name]=H(b)
S['time']=[s.camera.name,s.frame_start,s.frame_end,s.render.fps,sorted([m.name,m.frame] for m in s.timeline_markers)]
json.dump(S,open(out,'w',encoding='utf8'))
print('STATE',len(S['objects']),len(S['meshes']),len(S['materials']),round(time.time()-T,1),'s')
