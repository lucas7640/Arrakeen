# Reads one city file and writes down everything the walk must not have touched, plus what is new. blender -b CITY.blend -P verify.py -- OUT.json
import bpy,sys,json,hashlib,time
import numpy as np
D=bpy.data;s=bpy.context.scene;out=sys.argv[sys.argv.index('--')+1];t0=time.time();h=lambda b:hashlib.sha1(b).hexdigest()[:12];R={}
def act(a):
    q=[]
    for l in getattr(a,'layers',[]):
        for st in l.strips:
            for cb in st.channelbags:
                for c in cb.fcurves:
                    v=np.empty(len(c.keyframe_points)*2,'f');c.keyframe_points.foreach_get('co',v);q.append((c.data_path,c.array_index,h(v.tobytes())))
    return h(repr(sorted(q)).encode()),len(q)
def of(x):return [x.animation_data.action.name if x.animation_data and x.animation_data.action else None]
R['frames']=[s.frame_start,s.frame_end,s.render.fps];R['camera']=s.camera.name;R['actions']={a.name:act(a) for a in D.actions}
R['mesh']={m.name:[len(m.vertices),len(m.polygons)] for m in D.meshes};R['objects']={o.name:[o.type,o.hide_render,(o.parent.name if o.parent else None)]+of(o) for o in D.objects};R['mods']={o.name:[(m.name,m.type,m.show_render) for m in o.modifiers] for o in D.objects if o.modifiers and('Hayt' in o.name or 'Paul' in o.name)}
R['missing']=[i.name for i in D.images if i.source=='FILE' and not i.packed_file and i.filepath and not __import__('os').path.exists(bpy.path.abspath(i.filepath))][:20];R['markers']=[(m.name,m.frame,m.camera.name if m.camera else None) for m in s.timeline_markers]
json.dump(R,open(out,'w'));print('VERIFY',len(R['objects']),'objects',len(R['actions']),'actions',round(time.time()-t0,1))
