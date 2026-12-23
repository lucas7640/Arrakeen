# Focus: camera-based render optimisation for the Arrakeen flight. Can be run again on any later city file.
# blender -b --factory-startup CITY.blend --python-exit-code 1 -P focus.py -- focus_config.json OUT.blend|test [PRESET] [skip=step,step]
# Never saves over the input. Everything it adds or changes is listed in the text "Focus | report"; "Focus | undo" puts it all back.
# Before this: trace.py (two parts) and score.py on the same city file, so that data/scores.npz fits it.
import bpy,sys,json,time,re,numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene;T0=time.time()
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if globals().get('__name__')=='bench':A=[str(Path(__file__).parent/'focus_config.json'),'test']+[x[6:] for x in A if x.startswith('focus:')]      # loaded by bench.py, prof.py or diag.py
CF=Path(A[0]);cfg=json.loads(CF.read_text('utf8'));SKIP=set(q for x in A if x.startswith('skip=') for q in x[5:].split(','));REP=[];UNDO=[]
def say(*a):
    t=' '.join(str(x) for x in a);REP.append(t);print('FOCUS',t,flush=True)
def put(o,path,v):                                                       # change a value and remember the old one
    t=o;*a,l=path.split('.')
    for q in a:t=getattr(t,q)
    b=getattr(t,l);b=list(b) if hasattr(b,'__len__') and not isinstance(b,str) else b
    if b!=v:UNDO.append([type(o).__name__,o.name,path,b]);setattr(t,l,v);return True
def wants(n,rx):return any(re.search(r,n) for r in rx)

def store_hair():
    """A groom is grown once at full strand count and stored: same strands, same thickness. Strands that drape differently as the head turns become a second, smaller object that glides between stored moments; all others are fixed to the head."""
    c=cfg['hair_store'];cache=CF.parent/'data'/'hair';cache.mkdir(exist_ok=True)
    for o in [o for o in D.objects if o.type=='CURVES' and any(m.type=='NODES' and m.name==c['modifier'] and m.show_render for m in o.modifiers)]:
        if not wants(o.name,c['objects']):say('hair left as it is, not on the list:',o.name);continue
        if o.get('focus_source'):continue
        t=time.time();F=next(v for r,v in c['frames'].items() if re.search(r,o.name));wind=[m for m in o.modifiers if m.type=='NODES' and m.name in c['wind_modifiers']];src=o.data;ad=o.animation_data;keep=(o.hide_viewport,o.hide_render,ad.action if ad else None,ad.action_slot if ad else None)
        if keep[2]:ad.action=None
        o.hide_viewport=False;groom=next(m for m in o.modifiers if m.name==c['modifier']);g=groom.node_group;amt=[i for n in g.nodes for i in n.inputs if i.name=='Viewport Amount' and not i.is_linked];old=[i.default_value for i in amt];wv=[m.show_viewport for m in wind]
        others=[q for q in D.objects if q.type=='CURVES' and q is not o and not q.hide_viewport]
        for q in others:q.hide_viewport=True
        for i in amt:i.default_value=1.
        for m in wind:m.show_viewport=False
        cut=[n for n in g.nodes if n.bl_idname=='GeometryNodeDeleteGeometry' and not n.mute];marks=[]                 # strands the groom removes are only marked, so the order of strands stays the same
        for k,n in enumerate(cut):
            assert n.domain in('CURVE','INSTANCE') or n.domain=='CURVE',('groom removes parts of strands',o.name);w=g.nodes.new('GeometryNodeStoreNamedAttribute');w.data_type='FLOAT';w.domain='CURVE';w.inputs['Name'].default_value='focus_cut%d'%k;l=n.inputs['Geometry'].links[0].from_socket;q=n.inputs['Selection']
            g.links.new(l,w.inputs['Geometry']);g.links.new(w.outputs[0],n.inputs['Geometry'])
            if q.is_linked:g.links.new(q.links[0].from_socket,w.inputs['Value'])
            else:w.inputs['Value'].default_value=float(q.default_value)
            n.mute=True;marks.append((n,w,l))
        def shape():
            bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;p=np.empty(len(e.points)*3,'f');e.points.foreach_get('position',p);r=np.zeros(len(e.curves),bool)
            for k in range(len(cut)):
                v=np.empty(len(e.curves),'f');e.attributes['focus_cut%d'%k].data.foreach_get('value',v);r|=v>.5
            return e,p.reshape(-1,3),r
        s.frame_set(F['base']);bpy.context.view_layer.update()
        rig=o.parent if o.parent_type in('BONE','OBJECT') else None;bone=o.parent_type=='BONE';B=lambda:rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones[o_bone].matrix if bone else __import__('mathutils').Matrix();o_bone=o.parent_bone;scalp=src.surface;fixed=[q for q in (o,scalp) if q and rig and q.parent==rig and q.parent_type==o.parent_type and q.parent_bone==o.parent_bone];home=[(q,q.parent,q.parent_type,q.parent_bone,q.matrix_parent_inverse.copy(),q.matrix_basis.copy()) for q in fixed]
        assert not rig or len(fixed)==2 or not scalp,('scalp and hair hang on different bones',o.name)
        if rig:                                                             # the head stands still and the body moves under it: otherwise rounding reshuffles all strands from frame to frame
            W=[q.matrix_world.copy() for q in fixed];B0=rig.matrix_world@B()
            for q,w in zip(fixed,W):q.parent=None;q.matrix_world=w
        def hold():
            if rig:bpy.context.view_layer.update();rig.matrix_world=B0@B().inverted()
        hold();e,p0,r0=shape();base=e.copy();n=len(base.curves);per=len(p0)//n;assert per*n==len(p0),('strands differ in length',o.name)
        times=list(range(F['first'],F['last']+F['step'],F['step']));import hashlib
        tag=hashlib.md5(json.dumps([D.filepath,Path(D.filepath).stat().st_mtime,o.name,F,c['still_mm'],n,3]).encode()).hexdigest()[:12];z=cache/(re.sub(r'\W+','_',o.name)+'_'+tag+'.npz')
        if z.exists():z=np.load(z);mv,PK,RK=z['mv'],z['P'],z['R']
        else:
            from mathutils.kdtree import KDTree
            P=[];R=[];mv=np.zeros(n,bool);worst=0.;root=p0[::per]
            def same(p,r):                                                  # rounding can add or drop a few strands: pair them by their roots, a missing one keeps its stored shape
                q=p[::per]
                if len(q)==n and np.abs(q-root).max()<2e-6:return p,r,0.
                k=KDTree(len(q));[k.insert(v,i) for i,v in enumerate(q.tolist())];k.balance();N=[k.find(v) for v in root.tolist()];i=np.array([x[1] for x in N]);ok=np.array([x[2] for x in N])<3e-5;w=p.reshape(-1,per,3)[i].copy();w[~ok]=p0.reshape(n,per,3)[~ok];return w.reshape(-1,3),np.where(ok,r[i],r0),float((~ok).mean())
            for f in times:
                s.frame_set(f);hold();_,p,r=shape();p,r,lost=same(p,r);assert lost<.02,('strands do not match',o.name,f,lost);worst=max(worst,lost);d=(np.abs(p-p0).max(1).reshape(n,per).max(1)*1500>c['still_mm'])|(r!=r0);mv|=d&~(r&r0);P.append(p.reshape(n,per,3).astype('f'));R.append(r)
            RK=np.array(R);mv&=~RK.all(0);PK=np.round(np.stack([p[mv] for p in P])*2**15)/2**15;RK=RK[:,mv];PK=PK.astype('f');np.savez(z,mv=mv,P=PK,R=RK);P=None
        for q,a,b,g_,i,m in home:q.parent=a;q.parent_type=b;q.parent_bone=g_;q.matrix_parent_inverse=i;q.matrix_basis=m
        s.frame_set(F['base'])
        for n_,w,l in marks:n_.mute=False;g.links.new(l,n_.inputs['Geometry']);g.nodes.remove(w)
        for i,v in zip(amt,old):i.default_value=v
        for m,v in zip(wind,wv):m.show_viewport=v
        for q in others:q.hide_viewport=False
        def part(mask,name):                                                # keep some strands of the stored shape
            d=base.copy();d.name=name
            for q in [q.name for q in d.attributes if q.name.startswith('focus_cut')]:d.attributes.remove(d.attributes[q])
            d.remove_curves(indices=np.nonzero(~mask)[0].tolist());return d
        still=part(~mv&~r0,'Focus | '+src.name);src.use_fake_user=True;UNDO.append(['data',o.name,src.name]);o['focus_source']=src.name;o.data=still
        for m in o.modifiers:
            if m not in wind:UNDO.append(['modifier',o.name,m.name,[m.show_viewport,m.show_render]]);m.show_viewport=False;m.show_render=False
        o.hide_viewport=keep[0];o.hide_render=keep[1]
        if keep[2]:ad.action=keep[2];ad.action_slot=keep[3]
        if mv.any():
            d=part(mv,'Focus | '+src.name+' draped');rad=np.empty(len(d.points),'f');d.points.foreach_get('radius',rad)
            for k in range(len(times)):
                d.attributes.new('k%d'%k,'FLOAT_VECTOR','POINT').data.foreach_set('vector',PK[k].ravel());d.attributes.new('r%d'%k,'FLOAT','CURVE').data.foreach_set('value',(~RK[k]).astype('f'))
            q=o.copy();q.name='Focus | '+o.name+' draped';q.data=d;q['focus_parts']='[]';del q['focus_source']
            for col in o.users_collection:col.objects.link(q)
            for m in list(q.modifiers):
                if m.name not in c['wind_modifiers']:q.modifiers.remove(m)
            m=q.modifiers.new('Focus | drape','NODES');m.node_group=drape(F['first'],F['step'],len(times));q.modifiers.move(len(q.modifiers)-1,0);q.cycles.use_deform_motion=False
        D.hair_curves.remove(base)
        say('hair stored:',o.name,'%d strands fixed, %d follow the head and clothes at %d stored moments, %d never seen'%(len(still.curves),mv.sum(),len(times),n-len(still.curves)-mv.sum()),round(time.time()-t,1),'s, wind kept' if wind else 's')

def drape(first,step,count):
    """Glide between stored moments k0, k1, ... (strand shape) and r0, r1, ... (strand present or not)."""
    t=D.node_groups.new('Focus | drape %d %d'%(first,step),'GeometryNodeTree');t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=lambda k,**a:[n:=t.nodes.new(k),[setattr(n,x,v) for x,v in a.items()]][0];L=t.links.new
    def M(op,a,b=0.):
        n=N('ShaderNodeMath',operation=op)
        for i,v in((0,a),(1,b)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:L(v,n.inputs[i])
        return n.outputs[0]
    x=M('DIVIDE',M('SUBTRACT',N('GeometryNodeInputSceneTime').outputs['Frame'],first),step);x=M('MINIMUM',M('MAXIMUM',x,0.),count-1.0001);i=M('FLOOR',x);fr=M('SUBTRACT',x,i)
    def read(p,j,kind):
        v=N('FunctionNodeValueToString');L(j,v.inputs['Value']);w=N('GeometryNodeStringJoin');q=N('FunctionNodeInputString',string=p);L(v.outputs[0],w.inputs['Strings']);L(q.outputs[0],w.inputs['Strings']);a=N('GeometryNodeInputNamedAttribute',data_type=kind);L(w.outputs[0],a.inputs['Name']);return a.outputs['Attribute']
    def mix(p,kind,mk):
        n=N('ShaderNodeMix',data_type=mk);A=[q for q in n.inputs if q.enabled];L(fr,A[0]);L(read(p,i,kind),A[1]);L(read(p,M('ADD',i,1.),kind),A[2]);return next(q for q in n.outputs if q.enabled)
    a,b=N('NodeGroupInput'),N('NodeGroupOutput');sp=N('GeometryNodeSetPosition');sr=N('GeometryNodeSetCurveRadius');rm=N('GeometryNodeRemoveAttribute',pattern_mode='WILDCARD') if False else None
    L(a.outputs[0],sp.inputs['Geometry']);L(mix('k','FLOAT_VECTOR','VECTOR'),sp.inputs['Position']);L(sp.outputs[0],sr.inputs['Curve']);L(M('MULTIPLY',N('GeometryNodeInputRadius').outputs[0],mix('r','FLOAT','FLOAT')),sr.inputs['Radius']);L(sr.outputs[0],b.inputs[0]);return t

def wing_blur():
    """Every object with extra motion steps makes the whole scene, hair included, be worked out again for each step. 3 gives 9 moments per frame, enough for the wing arc."""
    n=0
    for o in D.objects:
        if o.cycles.motion_steps>cfg['motion_steps']:put(o,'cycles.motion_steps',cfg['motion_steps']);n+=1
    say('motion steps lowered to',cfg['motion_steps'],'on',n,'objects')

def clear_view():
    """Clothes of the pilot that cover his own eyes during the zoom to Alia: not seen by the camera there, still casting shadow and reflection."""
    for c in cfg['clear_view']:
        for n in c['objects']:
            o=D.objects.get(n)
            if not o:say('clear view: missing',n);continue
            old=o.animation_data.action if o.animation_data else None
            if old:                                                         # work on a copy of its animation, the original stays in the file
                old.use_fake_user=True;sl=o.animation_data.action_slot.identifier;new=old.copy();o.animation_data.action=new;o.animation_data.action_slot=next(q for q in new.slots if q.identifier==sl);UNDO.append(['action',o.name,old.name,sl])
            for f,v in ((1,True),(c['frames'][0],False),(c['frames'][1]+1,True)):o.visible_camera=v;o.keyframe_insert('visible_camera',frame=f)
            for l in o.animation_data.action.layers:
                for st in l.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            if fc.data_path=='visible_camera':
                                for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
            o.animation_data.action.name='Focus | clear view, '+n;UNDO.append(['unkey',o.name,'visible_camera',True]);say('clear view:',n,'not seen by the camera in frames',c['frames'])

def detail():
    """Detail follows the largest size an item ever reaches on screen in the whole flight, so nothing has to switch during the shot. Equal models share one stored shape."""
    c=cfg['detail'];S=json.loads((CF.parent/'data'/'scores.json').read_text('utf8'));lv=cfg['levels_px_at_1080'];k=cfg['resolution'][1]/1080;OKM={'BEVEL','SUBSURF','SOLIDIFY','WEIGHTED_NORMAL','MIRROR','ARRAY','TRIANGULATE','EDGE_SPLIT'};G={};tally={}
    slots=lambda o:tuple((x.link,x.material.name if x.material else '') for x in o.material_slots)
    for o in D.objects:
        r=S.get(o.name)
        if o.type!='MESH' or not r or r['type']!='MESH' or o.hide_render or wants(o.name,cfg['protected']) or any(wants(q.name,cfg['protected_collections']) for q in o.users_collection):continue
        if o.data.shape_keys or o.data.animation_data or any(m.type not in OKM or any(p.type=='POINTER' and getattr(m,p.identifier,None) and p.identifier!='rna_type' for p in m.bl_rna.properties) for m in o.modifiers) or (o.animation_data and o.animation_data.drivers):continue
        mods=tuple((m.type,m.show_render,tuple((p.identifier,repr(getattr(m,p.identifier))) for p in m.bl_rna.properties if p.type in('INT','FLOAT','BOOLEAN','ENUM') and p.identifier not in('show_expanded','is_active','execution_time','show_viewport','use_pin_to_last') and not getattr(p,'is_array',False))) for m in o.modifiers)
        G.setdefault((o.data.name,mods),[]).append((o,r))
    dg=bpy.context.evaluated_depsgraph_get();saved=shared=0
    for (dn,mods),L in G.items():
        px=max(r['px'] for _,r in L)*1.0;tris=L[0][1]['tris'];lev='hero' if px>=lv[0]*k else 'mid' if px>=lv[1]*k else 'far' if px>=lv[2]*k else 'tiny';goal=max(c['floor'],c['triangles_per_square_pixel']*(px/k)**2);cut=lev!='hero' and tris>c['least'] and goal<tris*c['worth_it'];share=len(L)>1 and mods and tris>c['share_least']
        t=tally.setdefault(lev,[0,0,0,0]);t[0]+=len(L);t[1]+=tris*(len(L) if mods else 1)
        if not cut and not share:t[2]+=tris*(len(L) if mods else 1);continue
        o=L[0][0];e=o.evaluated_get(dg);me=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);me.name='Focus | '+dn
        if cut:
            q=D.objects.new('Focus | tmp',me);s.collection.objects.link(q);d=q.modifiers.new('d','DECIMATE');d.ratio=goal/tris;d.use_collapse_triangulate=True;bpy.context.view_layer.update();m2=D.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True);D.objects.remove(q);D.meshes.remove(me);me=m2;me.name='Focus | '+dn;dg=bpy.context.evaluated_depsgraph_get();t[3]+=1
        me.materials.clear()
        for m in o.data.materials:me.materials.append(m)
        o.data.use_fake_user=True
        for o,_ in L:
            UNDO.append(['data',o.name,o.data.name]);M0=[(x.link,x.material) for x in o.material_slots];o.data=me
            for x,(l,m) in zip(o.material_slots,M0):
                if l=='OBJECT':x.link=l;x.material=m
            for m in o.modifiers:UNDO.append(['modifier',o.name,m.name,[m.show_viewport,m.show_render]]);m.show_viewport=False;m.show_render=False
        t[2]+=len(me.loops)-2*len(me.polygons)
    for l,t in tally.items():say('detail',l,':',t[0],'objects, stored triangles %.2f M -> %.2f M,'%(t[1]/1e6,t[2]/1e6),t[3],'models reduced')

def hidden_waste():
    """Things that never reach the picture should not be recalculated either."""
    n=0
    for o in D.objects:
        an=o.animation_data and o.animation_data.action and any('hide' in fc.data_path for l in o.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves)
        if o.hide_render and not o.hide_viewport and not an and o.type=='CURVES':put(o,'hide_viewport',True);n+=1
    say('hidden hair no longer recalculated:',n)

def one_object():
    """Parts that never move against each other (cockpit, hull) become one object. Motion blur then follows one object instead of hundreds. Shape, materials and patterns stay the same."""
    from mathutils import Matrix
    Z=[np.load(p) for p in sorted((CF.parent/'data').glob('trace_*.npz'),key=lambda p:int(p.stem[6:]))];nm=[str(n) for n in Z[0]['names']];ni={n:i for i,n in enumerate(nm)};MM=np.concatenate([z['mats'] for z in Z]).reshape(-1,len(nm),3,4).astype('d');HH=np.concatenate([z['hide'] for z in Z])
    s.frame_set(cfg['one_object']['frame']);dg=bpy.context.evaluated_depsgraph_get();inst=set()
    for c in {o.instance_collection for o in D.objects if o.instance_collection}:inst.update(o.name for o in c.all_objects)
    def nodes(t,d=0):
        for n in t.nodes:
            yield t,n
            if n.type=='GROUP' and n.node_tree and d<4:yield from nodes(n.node_tree,d+1)
    def bare(n):return n.type.startswith('TEX_') and n.type not in('TEX_COORD','TEX_ENVIRONMENT','TEX_WHITE_NOISE') and 'Vector' in n.inputs and n.inputs['Vector'].enabled and not n.inputs['Vector'].is_linked
    def odd(m):                                                             # patterns that would shift if the part were joined
        if not m or not m.node_tree:return False
        for t,n in nodes(m.node_tree):
            if n.type=='TEX_COORD' and (n.object or any(n.outputs[q].is_linked for q in('UV','Normal'))):return True
            if n.type in('UVMAP','OBJECT_INFO','TANGENT','PARTICLE_INFO','NORMAL_MAP','VECT_TRANSFORM'):return True
            if bare(n) and (n.type=='TEX_IMAGE' or t is not m.node_tree):return True
            if t is not m.node_tree and n.type=='TEX_COORD' and (n.outputs['Object'].is_linked or n.outputs['Generated'].is_linked):return True
        return False
    odds={m.name for m in D.materials if odd(m)};made={}
    def keyed(o,stop):                                                      # own movement anywhere between the part and the anchor's root
        while o and o.name not in stop:
            if (o.animation_data and (o.animation_data.action or o.animation_data.drivers or o.animation_data.nla_tracks)) or any(not c.mute for c in o.constraints):return True
            o=o.parent
        return o is None
    todo=list(cfg['one_object']['anchors']);done=set();first=True
    while todo:
        name=todo.pop(0)
        an=D.objects.get(name)
        if not an:say('anchor missing:',name);continue
        if name in done:continue
        t0=time.time();chain=set();q=an.parent
        while q:chain.add(q.name);q=q.parent
        r=ni[name];A_=MM[:,r];Ri=np.linalg.inv(A_[:,:,:3]);R=np.einsum('fij,fnjk->fnik',Ri,MM[:,:,:,:3]);T=np.einsum('fij,fnj->fni',Ri,MM[:,:,:,3]-A_[:,None,:,3]);fix=(np.abs(R-R[:1]).max((0,2,3))<1e-3)&(np.linalg.norm(T-T[:1],axis=2).max(0)<.01)&~HH.any(0)
        L=[D.objects[n] for n,g in zip(nm,fix) if g and n in D.objects];n0=len(L);fl=lambda o:(o.visible_camera,o.visible_diffuse,o.visible_glossy,o.visible_transmission,o.visible_shadow,o.visible_volume_scatter)
        L=[o for o in L if o.type in('MESH','FONT') and o.name not in inst and o.name not in cfg['one_object']['leave'] and not o.hide_render and o.instance_type=='NONE' and not getattr(o.data,'shape_keys',None) and fl(o)==fl(an) and not (o.light_linking.receiver_collection or o.light_linking.blocker_collection) and not keyed(o,chain) and not any(x.material and x.material.name in odds for x in o.material_slots) and not any(m.type in('NODES','ARMATURE') for m in o.modifiers)]
        why=lambda o:'type '+o.type if o.type not in('MESH','FONT') else 'hidden' if o.hide_render else 'flags' if fl(o)!=fl(an) else 'moves '+str(keyed(o,chain)) if keyed(o,chain) else 'material '+next((x.material.name for x in o.material_slots if x.material and x.material.name in odds),'-') if any(x.material and x.material.name in odds for x in o.material_slots) else 'modifier or instance'
        import collections;C=collections.Counter(why(D.objects[n]) for n,g in zip(nm,fix) if g and n in D.objects and D.objects[n] not in L);say('left out at',name,':',C.most_common(12)) if first else None
        near=[n for k,n in enumerate(nm) if not fix[k] and not HH[:,k].all() and n in D.objects and D.objects[n].type=='MESH' and np.linalg.norm(T[267,k]-0)<12];say('near but not fixed:',len(near)) if first else None
        L=[o for o in L if o.name not in done];done.update(o.name for o in L);done.add(name)
        if first:
            first=False;todo+=[n for n in near if n not in done and D.objects[n].type=='MESH' and not D.objects[n].hide_render];keep_=[ni[n] for n in nm if n in todo];MM,HH,nm=MM[:,keep_],HH[:,keep_],[nm[k] for k in keep_];ni={n:i for i,n in enumerate(nm)}
        links={c for q in D.objects if q.light_linking for c in(q.light_linking.receiver_collection,q.light_linking.blocker_collection) if c}   # lights limited to named parts: those parts stay together
        G={}
        for o in L:G.setdefault(tuple(sorted(c.name for c in links if o.name in c.all_objects)),[]).append(o)
        for cols,L in G.items():
            if len(L)<2:continue
            ref=an.evaluated_get(dg).matrix_world.inverted();N=[]
            for o in L:
                e=o.evaluated_get(dg);me=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);at=me.attributes.new('focus_object','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',co)
                if o.type=='MESH':lo,sz=np.array(o.data.texspace_location),np.maximum(np.array(o.data.texspace_size),1e-9)
                else:q=co.reshape(-1,3);lo,sz=(q.max(0)+q.min(0))/2,np.maximum(np.ptp(q,axis=0)/2,1e-9)
                me.attributes.new('focus_generated','FLOAT_VECTOR','POINT').data.foreach_set('vector',((co.reshape(-1,3)-lo)/sz*.5+.5).ravel().astype('f'))
                for i,sl in enumerate(e.material_slots):                        # material copies that read the stored coordinate
                    m=D.materials.get(sl.material.name) if sl.material else None
                    if m is None:continue
                    if m.name not in made:
                        c=m
                        if m.node_tree and any(n.type=='TEX_COORD' and (n.outputs['Object'].is_linked or n.outputs['Generated'].is_linked) or bare(n) for n in m.node_tree.nodes):
                            c=m.copy();c.name='Focus | '+m.name;nt=c.node_tree;a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='focus_object'
                            g=nt.nodes.new('ShaderNodeAttribute');g.attribute_name='focus_generated'
                            for l in [l for l in nt.links if l.from_node.type=='TEX_COORD' and l.from_socket.name in('Object','Generated')]:nt.links.new((a if l.from_socket.name=='Object' else g).outputs['Vector'],l.to_socket)
                            for n in nt.nodes:
                                if bare(n):nt.links.new(g.outputs['Vector'],n.inputs['Vector'])
                        made[m.name]=c
                    me.materials[i]=made[m.name]
                n=D.objects.new('Focus | part',me);s.collection.objects.link(n);n.matrix_world=ref@e.matrix_world;N.append(n)
            bpy.context.view_layer.update()
            with bpy.context.temp_override(active_object=N[0],object=N[0],selected_objects=N,selected_editable_objects=N):bpy.ops.object.join()
            j=N[0];j.name='Focus | '+name.split(' | ')[0]+' fixed parts' if name.count(' | ')<2 else 'Focus | '+' '.join(name.split(' | ')[:2])+' fixed parts';j.data.name=j.name;m=j.matrix_world.copy();j.parent=an.parent;j.matrix_parent_inverse=an.matrix_parent_inverse.copy();j.matrix_basis=an.matrix_basis@m if not an.constraints else m
            for c in list(j.users_collection):c.objects.unlink(j)
            an.users_collection[0].objects.link(j);j['focus_parts']=json.dumps([o.name for o in L])
            for c in cols:D.collections[c].objects.link(j)
            for q in('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'):setattr(j,q,getattr(an,q))
            for o in L:put(o,'hide_render',True);put(o,'hide_viewport',True)
            bpy.context.view_layer.update();e=np.abs(np.array(j.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world)-np.array(ref.inverted()@m)).max();assert e<.02,('joined part is off',e)
            say('joined at',name,':',len(L),'of',n0,'parts,',len(j.data.polygons),'faces, offset',round(float(e),5),'lit by '+', '.join(cols) if cols else '',round(time.time()-t0,1),'s')

def settings(name):
    p=cfg['presets'][name]
    for k,v in p.items():
        if k in('note','time_per_frame'):continue
        t={'c':s.cycles,'r':s.render}[k[0]];b=getattr(t,k[2:]);setattr(t,k[2:],v);UNDO.append(['scene',k[0],k[2:],b])
    say('preset',name,{k:v for k,v in p.items() if k!='note'})

STEPS=dict(clear_view=clear_view,wing_blur=wing_blur,store_hair=store_hair,detail=detail,one_object=one_object,hidden_waste=hidden_waste)
for k,f in STEPS.items():
    if k not in SKIP and cfg['steps'].get(k,True):f()
if len(A)>2 and A[2] in cfg['presets']:settings(A[2])
say('done in',round(time.time()-T0,1),'s')
if A[1]!='test':
    def text(n,b):
        t=D.texts.get(n) or D.texts.new(n);t.clear();t.write(b);t.use_fake_user=True
    text('Focus | report','\n'.join(REP));text('Focus | config',CF.read_text('utf8'))
    text('Focus | undo','import bpy,json\nU=json.loads('+repr(json.dumps(UNDO))+''')
# Run this text to put every change back. The joined parts are removed and the originals shown again.
D=bpy.data;s=bpy.context.scene
for u in reversed(U):
    k,n=u[0],u[1]
    if k=='scene':setattr({'c':s.cycles,'r':s.render}[n],u[2],u[3]);continue
    o=D.objects.get(n)
    if o is None:continue
    if k=='modifier':m=o.modifiers[u[2]];m.show_viewport,m.show_render=u[3]
    elif k=='data':o.data=(D.meshes if o.type=='MESH' else D.hair_curves)[u[2]]
    elif k=='action':a=o.animation_data;a.action=D.actions[u[2]];a.action_slot=next(q for q in a.action.slots if q.identifier==u[3])
    elif k=='unkey':
        o.keyframe_delete('visible_camera',frame=1);o.visible_camera=u[3]
    else:
        t=o;*a,l=u[2].split('.')
        for q in a:t=getattr(t,q)
        setattr(t,l,u[3])
for o in [o for o in D.objects if 'focus_parts' in o]:D.objects.remove(o)
for o in D.objects:
    if 'focus_source' in o:del o['focus_source']
''')
    s.frame_set(1);out=Path(A[1]);assert not out.exists() and out.resolve()!=Path(D.filepath).resolve();bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True,copy=True);print('FOCUS saved',out,out.stat().st_size//2**20,'MB',flush=True)
