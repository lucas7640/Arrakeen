# Scene build per frame inside one continuous animation render, as the film will be rendered. Tiny picture, 1 sample. Saves nothing to the .blend.
# blender -b --factory-startup FILE [--log cycles --log-level debug] -P seq.py -- OUTDIR first last [steps=N] [py=script.py] [c.x=v] [r.x=v] [full]
import bpy,sys,time,os
a=[x for x in sys.argv[sys.argv.index('--')+1:]];s=bpy.context.scene;cy=s.cycles
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
cy.device='GPU'
if 'full' not in a:cy.samples=1;cy.use_adaptive_sampling=False;cy.use_denoising=False;s.render.resolution_percentage=10;s.render.use_compositing=False
for x in a[3:]:
    if '=' not in x:continue
    k,v=x.split('=',1)
    if k=='py':exec(compile(open(v,encoding='utf-8-sig').read(),v,'exec'),{'__name__':'bench','__file__':v})
    elif k=='steps':
        for o in bpy.data.objects:
            if o.cycles.motion_steps>int(v):o.cycles.motion_steps=int(v)
    else:
        t=cy if k[0]=='c' else s.render;old=getattr(t,k[2:]);setattr(t,k[2:],v if isinstance(old,str) else type(old)(eval(v)))
T={}
bpy.app.handlers.render_pre.append(lambda *_:T.__setitem__('a',time.perf_counter()))
bpy.app.handlers.render_write.append(lambda *_:print('SEQ',s.frame_current,round(time.perf_counter()-T.get('b',T['a']),2),flush=True) or T.__setitem__('b',time.perf_counter()))
s.frame_start,s.frame_end=int(a[1]),int(a[2]);s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8' if 'full' not in a else '16';s.render.filepath=os.path.join(a[0],'s_');s.render.use_overwrite=True
t=time.perf_counter();bpy.ops.render.render(animation=True);print('SEQ total',round(time.perf_counter()-t,2),flush=True)
