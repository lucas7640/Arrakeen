# What the city file contains and how it is set to render. Renders nothing, saves nothing to the .blend.
# blender -b --factory-startup FILE -P inventory.py -- OUT.json frame [frame ...]
import bpy,sys,json,time,collections,numpy as np
a=sys.argv[sys.argv.index('--')+1:];s=bpy.context.scene;R={};T0=time.time()
def props(x):
    d={}
    for p in x.bl_rna.properties:
        if p.type in {'BOOLEAN','INT','FLOAT','ENUM','STRING'}:
            try:
                v=getattr(x,p.identifier);d[p.identifier]=v if isinstance(v,(bool,int,float,str)) else (sorted(v) if isinstance(v,set) else list(v))
            except Exception as e:d[p.identifier]='? '+str(e)
    return d
R['blender']=bpy.app.version_string;R['render']=props(s.render);R['image']=props(s.render.image_settings);R['cycles']=props(s.cycles);R['view']=props(s.view_settings)
R['frames']=[s.frame_start,s.frame_end];R['camera']=s.camera.name;R['cam']=props(s.camera.data);R['dof']=props(s.camera.data.dof)
R['layers']=[(l.name,l.use,props(l.cycles)) for l in s.view_layers];R['markers']=sorted((m.frame,m.name,m.camera.name if m.camera else '') for m in s.timeline_markers)
R['world']=s.world.name if s.world else None
R['images']=sorted([(int(i.size[0]*i.size[1]*(16 if i.is_float else 4)/1e6),i.name,list(i.size),i.users,i.is_float) for i in bpy.data.images],reverse=True)
OC={}
for c in bpy.data.collections:
    for o in c.objects:OC.setdefault(o.name,c.name)
USE=collections.defaultdict(list)
for q in bpy.data.objects:
    for x in q.material_slots:
        if x.material:USE[x.material.name].append(q.name)
R['volumes']=[]
for m in bpy.data.materials:
    if m.node_tree:
        o=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
        if o and o.inputs['Volume'].is_linked:R['volumes'].append((m.name,m.users,USE[m.name][:6]))
wt=s.world.node_tree if s.world else None
if wt:R['world_volume']=any(n.type=='OUTPUT_WORLD' and n.inputs['Volume'].is_linked for n in wt.nodes)
R['frames_data']={}
for f in map(int,a[1:]):
    t=time.time();s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();t=time.time()-t;tri={};inst=collections.Counter();own=collections.defaultdict(set);typ=collections.Counter();own_i=collections.Counter()
    for k in dg.object_instances:
        o=k.object
        if not (k.show_self):continue
        typ[o.type]+=1
        if o.type not in('MESH','CURVES','CURVE','POINTCLOUD','VOLUME'):continue
        d=o.data;p=d.as_pointer()
        if p not in tri:
            tri[p]=(d.name,o.type,(len(d.loops)-2*len(d.polygons)) if o.type=='MESH' else len(getattr(d,'points',[])),[m.name if m else '' for m in d.materials][:4],o.name)
        inst[p]+=1;c=OC.get((k.parent or o).name,'?');own_i[c]+=1;own[c].add(p)
    q=sorted(((tri[p][2],inst[p])+tri[p] for p in tri),reverse=True)
    print('INVENTORY frame',f,round(time.time()-T0,1),'s',flush=True)
    col=sorted(((sum(tri[p][2] for p in v),len(v),own_i[c],c) for c,v in own.items()),reverse=True)
    R['frames_data'][f]=dict(eval_s=t,types=dict(typ),unique=len(tri),unique_tris=sum(v[2] for v in tri.values()),drawn_tris=sum(tri[p][2]*inst[p] for p in tri),top=q[:60],collections=col[:80])
L=[o for o in bpy.data.objects if o.type=='LIGHT' and not o.hide_render];R['lights']=collections.Counter(o.data.type for o in L)
json.dump(R,open(a[0],'w'),indent=1,default=str);print('INVENTORY done',flush=True)
