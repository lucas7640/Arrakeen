# Light and visibility changes over the film, slow modifiers, duplicate meshes and render settings. Renders nothing, saves nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'));import collections
c=s.cycles;r=s.render
print('SET',{k:getattr(c,k) for k in ('samples','use_adaptive_sampling','adaptive_threshold','adaptive_min_samples','max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces','volume_bounces','transparent_max_bounces','caustics_reflective','caustics_refractive','use_light_tree','use_denoising','denoiser','denoising_input_passes','denoising_prefilter','denoising_quality','denoising_use_gpu','sample_clamp_indirect','sample_clamp_direct','light_sampling_threshold','blur_glossy','debug_use_spatial_splits','debug_use_hair_bvh','debug_bvh_time_steps','use_auto_tile','tile_size','texture_limit_render','use_camera_cull','use_distance_cull','volume_step_rate','volume_max_steps') if hasattr(c,k)})
print('SET',dict(persistent=r.use_persistent_data,simplify=r.use_simplify,simplify_subdiv=r.simplify_subdivision_render,motion_blur=r.use_motion_blur,shutter=r.motion_blur_shutter,res=(r.resolution_x,r.resolution_y,r.resolution_percentage),engine=r.engine,device=c.device,compositor=getattr(r,'use_compositing',None),passes=[p for p in dir(s.view_layers[0]) if p.startswith('use_pass') and getattr(s.view_layers[0],p)]))
# keyed values that are not transforms
def curves(a):
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:yield from cb.fcurves
use=collections.defaultdict(list)
for coll,kind in ((D.objects,'object'),(D.lights,'light'),(D.materials,'material'),(D.worlds,'world'),(D.scenes,'scene'),(D.cameras,'camera'),(D.node_groups,'group'),(D.shape_keys,'shape'),(D.curves,'curve')):
    for x in coll:
        for y,t in ((x,kind),(getattr(x,'node_tree',None) if kind!='group' else None,kind+' nodes')):
            if y is None or not getattr(y,'animation_data',None):continue
            if y.animation_data.action:use[y.animation_data.action.name].append((t,x.name))
            for d in y.animation_data.drivers:print('DRIVER',t,x.name[:50],d.data_path[:70],d.driver.expression[:60])
F=np.arange(1,6673)
for a in D.actions:
    for fc in curves(a):
        p=fc.data_path
        if p.startswith(('location','rotation','scale','delta','key_blocks')) or 'pose.bones' in p:continue
        v=np.array([fc.evaluate(int(f)) for f in F]);d=np.abs(np.diff(v));rg=np.ptp(v)
        if rg>1e-6:print('KEYED',use.get(a.name,[('?',a.name)])[0],p[:60],'range %.3g..%.3g'%(v.min(),v.max()),'largest step %.2g of range at %d'%(d.max()/rg,F[int(d.argmax())]))
# slow modifiers
s.frame_set(3000);s.frame_set(3001);dg=bpy.context.evaluated_depsgraph_get();T=[]
for o in s.objects:
    if o.visible_get() and len(o.modifiers):
        e=o.evaluated_get(dg);t=sum(m.execution_time for m in e.modifiers)
        if t>.001:T.append((round(t*1000,1),o.name[:50],[m.type+':'+(m.node_group.name if m.type=='NODES' and m.node_group else '') for m in o.modifiers][:2]))
T.sort(reverse=True);print('MOD total ms',round(sum(t[0] for t in T),1),len(T))
for t in T[:25]:print('MOD',t)
# which objects re-evaluate every frame because of the time node
# duplicate meshes
H=collections.defaultdict(list)
for me in D.meshes:
    if not me.users or len(me.vertices)<8 or me.shape_keys:continue
    h=hashlib.blake2b(digest_size=16);h.update(coords(me).astype('f4').tobytes());q=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',q);h.update(q.tobytes());q=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',q);h.update(q.tobytes());h.update('|'.join(m.name if m else '-' for m in me.materials).encode());h.update('|'.join(sorted(a.name+a.data_type for a in me.attributes)).encode());H[h.digest()].append(me)
dup=[v for v in H.values() if len(v)>1];tri=sum((len(v)-1)*(len(v[0].loops)-2*len(v[0].polygons)) for v in dup);print('DUP groups',len(dup),'extra meshes',sum(len(v)-1 for v in dup),'extra triangles',tri)
for v in sorted(dup,key=lambda v:-(len(v)-1)*len(v[0].loops))[:14]:print('DUP',len(v),v[0].name[:60],len(v[0].vertices))
# heaviest unique meshes
L=sorted(((len(me.loops)-2*len(me.polygons),me.name[:60],me.users) for me in D.meshes if me.users),reverse=True);print('TRI total',sum(q[0] for q in L));[print('TRI',q) for q in L[:22]]
for im in D.images:
    if im.users and im.size[0]:print('IMG',im.name[:50],tuple(im.size),im.users,im.depth)
print('AUDIT',round(time.time()-T0,1),'s')