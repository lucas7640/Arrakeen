# What the time before sampling is spent on. Tiny picture, 1 sample, so only the scene build is timed. Saves nothing to the .blend.
# blender -b --factory-startup FILE --log "cycles" --log-level debug -P prof.py -- OUT.json frame[,frame] test[,test] [py=script.py]
import bpy,sys,time,json,re
a=[x for x in sys.argv[sys.argv.index('--')+1:] if not x.startswith('--')];s=bpy.context.scene;cy=s.cycles;D=bpy.data
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
cy.device='GPU';cy.samples=1;cy.use_adaptive_sampling=False;cy.use_denoising=False;s.render.resolution_percentage=10;s.render.use_compositing=False
for x in a[3:]:
    if x.startswith('py='):exec(compile(open(x[3:],encoding='utf-8-sig').read(),x[3:],'exec'),{'__name__':'bench','__file__':x[3:]})
C={c.name:c for c in D.collections}
def hide(rx):
    L=[c for c in D.collections if re.search(rx,c.name) and not c.hide_render];[setattr(c,'hide_render',True) for c in L];return lambda:[setattr(c,'hide_render',False) for c in L]
def hideo(f):
    L=[o for o in D.objects if not o.hide_render and f(o)];[setattr(o,'hide_render',True) for o in L];return lambda:[setattr(o,'hide_render',False) for o in L]
def blur():s.render.use_motion_blur=False;return lambda:setattr(s.render,'use_motion_blur',True)
def deform():
    L=[o for o in D.objects if o.cycles.use_deform_motion];[setattr(o.cycles,'use_deform_motion',False) for o in L];return lambda:[setattr(o.cycles,'use_deform_motion',True) for o in L]
def viewport():
    L=[o for o in D.objects if o.hide_render and not o.hide_viewport and not(o.animation_data and o.animation_data.action)];[setattr(o,'hide_viewport',True) for o in L];return lambda:[setattr(o,'hide_viewport',False) for o in L]
T={'base':lambda:(lambda:None),'noblur':blur,'nodeform':deform,'nohair':lambda:hideo(lambda o:o.type=='CURVES'),'nogn':lambda:hideo(lambda o:any(m.type=='NODES' for m in o.modifiers)),'nomod':lambda:hideo(lambda o:len(o.modifiers)>0),'viewport':viewport,'noalia':lambda:hide('Alia'),'nocrowd':lambda:hide('Tides|cast|Resident|Habitation')}
R=[];t=time.perf_counter()
for f in map(int,a[1].split(',')):
    for q in ['base']+[x for x in a[2].split(',') if x]:
        back=T[q]();W=[]
        for g in (f,f+1,f+2):
            print('PROF ----',q,g,flush=True);u=time.perf_counter();s.frame_set(g);v=time.perf_counter();bpy.ops.render.render();W.append((round(v-u,2),round(time.perf_counter()-v,2)))
        back();R.append(dict(frame=f,test=q,set_render=W));print('PROF',R[-1],flush=True);json.dump(R,open(a[0],'w'))
