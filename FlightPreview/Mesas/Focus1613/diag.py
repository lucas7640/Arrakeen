# Where the render time goes: the same frame with one thing changed at a time. Fixed sample count, so times compare directly. Saves nothing to the .blend.
# blender -b --factory-startup FILE -P diag.py -- OUT.json SAMPLES frame[,frame] test[,test]
import bpy,sys,time,json,re,collections
a=[x for x in sys.argv[sys.argv.index('--')+1:] if not x.startswith('--')];s=bpy.context.scene;cy=s.cycles;D=bpy.data
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
cy.device='GPU';cy.samples=int(a[1]);cy.use_adaptive_sampling=False;ev=[]
bpy.app.handlers.render_stats.append(lambda *k:ev.append((time.perf_counter(),str(k[0]))))
def vis(obs):
    old=[(o,o.hide_render) for o in obs if not o.hide_render]
    for o in obs:o.hide_render=True
    return lambda:[setattr(o,'hide_render',v) for o,v in old]
def put(t,**k):
    old={q:getattr(t,q) for q in k};[setattr(t,q,v) for q,v in k.items()];return lambda:[setattr(t,q,v) for q,v in old.items()]
def mat(rx):return [o for o in D.objects if any(x.material and re.search(rx,x.material.name,re.I) for x in o.material_slots)]
vol=[o for o in D.objects if any(x.material and x.material.node_tree and any(n.type=='OUTPUT_MATERIAL' and n.inputs['Volume'].is_linked for n in x.material.node_tree.nodes) for x in o.material_slots)]
def BV():
    C=[]
    for m in D.materials:
        if m.node_tree:
            for l in [l for l in m.node_tree.links if l.from_node.type=='BEVEL']:C.append((m.node_tree,l.from_socket,l.to_socket));m.node_tree.links.remove(l)
    return C
TESTS={'base':lambda:(lambda:None),'noblur':lambda:put(s.render,use_motion_blur=False),'novolume':lambda:vis(vol),'nohair':lambda:vis([o for o in D.objects if o.type=='CURVES']),
'noglass':lambda:vis(mat('glass|windscreen|canopy glaz')),'novolbounce':lambda:put(cy,volume_bounces=0),'bounce4':lambda:put(cy,max_bounces=4,transmission_bounces=4,glossy_bounces=2),'diffuse1':lambda:put(cy,diffuse_bounces=1),
'nodenoise':lambda:put(cy,use_denoising=False),'nolighttree':lambda:put(cy,use_light_tree=False),'nolights':lambda:vis([o for o in D.objects if o.type=='LIGHT' and o.data.type!='SUN']),'nocaustics':lambda:put(cy,caustics_reflective=False,caustics_refractive=False),
'nodust':lambda:vis([o for o in vol if 'Suspended' in o.name]),'nolocal':lambda:vis([o for o in vol if 'Suspended' not in o.name]),'biased':lambda:put(cy,volume_biased=True),
'dustdist':lambda:put(D.materials['163 | Windborne mineral dust'].cycles,volume_sampling='DISTANCE'),'dustequi':lambda:put(D.materials['163 | Windborne mineral dust'].cycles,volume_sampling='EQUIANGULAR'),
'dustcam':lambda:put(D.objects['163 | Suspended dust'],visible_diffuse=False,visible_glossy=False,visible_shadow=False),
'nobevel':lambda:(lambda C:(lambda:[t.links.new(a,b) for t,a,b in C]))([(m.node_tree,l.from_socket,l.to_socket) for m in D.materials if m.node_tree for l in list(m.node_tree.links) if l.from_node.type=='BEVEL' and not [m.node_tree.links.remove(l)] ] if False else BV()),
'camonly':lambda:(lambda old:(lambda:[setattr(o.cycles,'use_motion_blur',True) for o in old]))([o for o in D.objects if o.cycles.use_motion_blur and (setattr(o.cycles,'use_motion_blur',False) or True)]),
'flat':lambda:put(bpy.context.view_layer,material_override=D.materials.new('flat'))}
for o in D.objects:
    if o.cycles.motion_steps>1:o.cycles.motion_steps=1
for x in a[4:]:
    if x.startswith('py='):exec(compile(open(x[3:],encoding='utf-8-sig').read(),x[3:],'exec'),{'__name__':'bench','__file__':x[3:]})
R=[]
for f in map(int,a[2].split(',')):
    s.frame_set(f)
    for t in ['base']+a[3].split(','):
        back=TESTS[t]();ev.clear();t0=time.perf_counter();bpy.ops.render.render();t1=time.perf_counter();back()
        sm=[x for x,m in ev if re.search(r'Sample [1-9]',m)];mem=[re.search(r'Peak:? ?([\d.,]+ ?[MG])',m) for _,m in ev];mem=[m.group(1) for m in mem if m]
        r=dict(frame=f,test=t,total=round(t1-t0,2),before_sampling=round(sm[0]-t0,2) if sm else None,sampling=round(sm[-1]-sm[0],2) if sm else None,after=round(t1-sm[-1],2) if sm else None,peak=mem[-1] if mem else None);R.append(r);print('DIAG',r,flush=True)
        if f==int(a[2].split(',')[0]) and t=='base' and len(R)==1:
            json.dump([(round(x-t0,3),m) for x,m in ev],open(a[0]+'.events.json','w'),indent=0)
            ev.clear();t0=time.perf_counter();bpy.ops.render.render();print('DIAG warm repeat',round(time.perf_counter()-t0,2),flush=True)
        json.dump(R,open(a[0],'w'),indent=0)
