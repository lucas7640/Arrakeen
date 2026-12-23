# Timed renders. Settings as saved in the file unless a setting is given. Saves nothing to the .blend.
# blender -b --factory-startup FILE -P bench.py -- OUTDIR TAG item [item ...]
#   item = frame number, or c.name=value (cycles), r.name=value (render), py=path (script run once, e.g. the optimiser)
# Writes TAG_frame.png (what the film would show), TAG_frame.exr (noisy and sample passes), TAG.json (times).
import bpy,sys,time,json,os
a=sys.argv[sys.argv.index('--')+1:];a=[x for x in a if not x.startswith('--')];out,tag=a[0],a[1];s=bpy.context.scene;cy=s.cycles
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
cy.device='GPU';vl=bpy.context.view_layer;vl.cycles.denoising_store_passes=True;vl.cycles.pass_debug_sample_count=True
R=[]
def save(path,fmt,media):
    i=s.render.image_settings;i.media_type=media;i.file_format=fmt
    if fmt=='PNG':i.color_mode='RGB';i.color_depth='16'
    else:i.color_depth='16'
    bpy.data.images['Render Result'].save_render(path,scene=s)
for x in a[2:]:
    if x.startswith('focus:'):continue
    if '=' in x:
        k,v=x.split('=',1)
        if k=='tag':tag=v;continue
        if k=='dust':bpy.data.materials['163 | Windborne mineral dust'].cycles.volume_sampling=v;continue
        if k=='py':exec(compile(open(v,encoding='utf-8-sig').read(),v,'exec'),{'__name__':'bench','__file__':v})
        else:
            t=cy if k[:2]=='c.' else s.render;old=getattr(t,k[2:]);v=v if isinstance(old,str) else type(old)(eval(v));setattr(t,k[2:],v);print('SETTING',k,old,'->',getattr(t,k[2:]))
        continue
    f=int(x);t=time.perf_counter();s.frame_set(f);u=time.perf_counter();bpy.ops.render.render();w=time.perf_counter()
    base=os.path.join(out,f'{tag}_{f}');assert not os.path.exists(base+'.png'),base
    save(base+'.png','PNG','IMAGE');save(base+'.exr','OPEN_EXR_MULTILAYER','MULTI_LAYER_IMAGE')
    R.append(dict(tag=tag,frame=f,scene=round(u-t,2),render=round(w-u,2),nth=len(R)));print('BENCH',tag,R[-1],flush=True);json.dump(R,open(os.path.join(out,a[1]+'.json'),'w'))
