# Arrakeen 1.6.11c2 | Bazaar, stronger wind. Marketplace animation built on 1.6.11b Tides.
# Run in background Blender on the Tides file. "-- save" writes the checkpoint, anything else is a dry run.
from pathlib import Path
import bpy,sys,json,math,time,hashlib,numpy as np
from math import pi,tau
from mathutils import Vector
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
D=bpy.data;s=bpy.context.scene;U=1.5
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
STEM='Arrakis_1_6_11c2_Bazaar'
assert Path(D.filepath).stem=='Arrakis_1_6_11b_Tides'
target=P/(STEM+'.blend')
assert not target.exists()
from motion import *          # shared constants, also used by the checks
T0=time.time()
s.frame_set(1)

def signature():
    h=hashlib.sha256()
    for action in sorted(D.actions,key=lambda a:a.name):
        h.update(action.name.encode())
        for l in action.layers:
            for strip in l.strips:
                for channel in strip.channelbags:
                    for f in channel.fcurves:
                        h.update((f.data_path+str(f.array_index)).encode())
                        a=np.empty(len(f.keyframe_points)*2,'f')
                        for k in ['co','handle_left','handle_right']:
                            f.keyframe_points.foreach_get(k,a);h.update(a.tobytes())
    return [h.hexdigest(),len(D.actions),s.camera.name,s.frame_start,s.frame_end,s.render.fps,sorted([[m.name,m.frame] for m in s.timeline_markers])]
base=signature()
assert base==json.loads((P.parent/'Tides1611b'/'signature.json').read_text('utf8'))

# ---------------------------------------------------------------- mesh helpers
def coords(me):
    a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)*U
def attr(me,key,data,kind='FLOAT'):
    assert key not in me.attributes
    a=me.attributes.new(key,kind,'POINT')
    if kind=='FLOAT_VECTOR':a.data.foreach_set('vector',np.asarray(data,'f').ravel())
    else:a.data.foreach_set('value',np.asarray(data,'i' if kind=='INT' else 'f'))
def loose(me):
    n=len(me.vertices);g=np.arange(n)
    e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(g[e[:,0]],g[e[:,1]]);h=g.copy();np.minimum.at(h,e[:,0],m);np.minimum.at(h,e[:,1],m);h=h[h]
        if (h==g).all():return g
        g=h

# ---------------------------------------------------------------- node helpers
tree=None
def N(typ,x=0,y=0,label=''):
    n=tree.nodes.new(typ);n.location=(x,y);n.label=label;return n
def wire(x,sock):
    if hasattr(x,'links'):tree.links.new(x,sock)
    else:sock.default_value=x
col=[0]
def spot():
    col[0]+=1;return (col[0]%14)*190-1500,600-(col[0]//14)*210
def M(op,a,b=0.,c=None,label='',clamp=False):
    n=N('ShaderNodeMath',*spot(),label);n.operation=op;n.use_clamp=clamp;wire(a,n.inputs[0])
    if op not in ('SINE','COSINE'):wire(b,n.inputs[1])
    if c is not None:wire(c,n.inputs[2])
    return n.outputs[0]
def V(op,a,b,label=''):
    n=N('ShaderNodeVectorMath',*spot(),label);n.operation=op;wire(a,n.inputs[0]);wire(b,n.inputs[3 if op=='SCALE' else 1])
    return n.outputs[1 if op=='DOT_PRODUCT' else 0]
def XYZ(a,b,c):
    n=N('ShaderNodeCombineXYZ',*spot())
    for k,v in enumerate((a,b,c)):wire(v,n.inputs[k])
    return n.outputs[0]
def field(name,kind='FLOAT'):
    n=N('GeometryNodeInputNamedAttribute',*spot(),name);n.data_type=kind;n.inputs['Name'].default_value=name;return n.outputs['Attribute']
def group(name,ins,outs,modifier=False):
    global tree
    tree=D.node_groups.new(name,'GeometryNodeTree');tree.is_modifier=modifier;col[0]=0
    for way,lst in (('INPUT',ins),('OUTPUT',outs)):
        for n,t in lst:tree.interface.new_socket(name=n,in_out=way,socket_type=t)
    return N('NodeGroupInput',-1800,700),N('NodeGroupOutput',1500,700)
def use(g,**kw):
    n=N('GeometryNodeGroup',*spot(),g.name);n.node_tree=g
    for k,v in kw.items():wire(v,n.inputs[k])
    return n
def sine(turns,phase=0.):return M('SINE',M('MULTIPLY_ADD',turns,tau,phase))
GEO='NodeSocketGeometry';FL='NodeSocketFloat';VE='NodeSocketVector'

# One gust field, travelling SW to NE like the dust and the tower crosswind.
i,o=group('Bazaar | Gust field',[('Metres',VE),('Shift',FL)],[('Gust',FL),('Seconds',FL),('Along',FL)])
clock=N('GeometryNodeInputSceneTime',*spot())
sec=M('ADD',M('DIVIDE',M('SUBTRACT',clock.outputs['Frame'],1.),24.),i.outputs['Shift'])
along=V('DOT_PRODUCT',i.outputs['Metres'],(WIND[0],WIND[1],0.))
def travelling(period,length):return M('SUBTRACT',M('DIVIDE',sec,period),M('DIVIDE',along,length))
e=M('ADD',M('MULTIPLY',sine(travelling(*GUST_A)),.55),M('MULTIPLY',sine(travelling(*GUST_B),1.1),.45))
r=N('ShaderNodeMapRange',*spot(),'Quiet intervals');r.interpolation_type='SMOOTHSTEP';wire(e,r.inputs[0]);r.inputs[1].default_value=GUST_LO;r.inputs[2].default_value=GUST_HI
wire(M('MULTIPLY_ADD',r.outputs[0],1-CALM,CALM),o.inputs['Gust']);wire(sec,o.inputs['Seconds']);wire(along,o.inputs['Along'])
gustfield=tree

def cloth(position,world_metres,shift,outward):
    """Position offset, in local Blender units, for weighted canopy vertices."""
    g=use(gustfield,Metres=world_metres,Shift=shift);G,t,a=[g.outputs[k] for k in ('Gust','Seconds','Along')]
    ph=field('Bazaar phase')
    ripple=sine(M('SUBTRACT',M('MULTIPLY',t,BILLOW_HZ),M('DIVIDE',a,BILLOW_M)),ph)
    fill=M('SUBTRACT',M('MULTIPLY',G,M('MULTIPLY_ADD',ripple,.28,.72)),CALM*.72)
    up=M('MULTIPLY',fill,field('Bazaar lift'))
    if outward is None:return XYZ(0.,0.,M('DIVIDE',up,U))
    sw=field('Bazaar swing')
    flap=sine(M('SUBTRACT',M('MULTIPLY',t,FLAP_HZ),M('DIVIDE',a,FLAP_M)),M('MULTIPLY',ph,1.7))
    lee=M('MULTIPLY_ADD',M('MULTIPLY',M('SIGN',sw),outward),.35,.65)
    out=M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',sw,G),M('MULTIPLY_ADD',flap,.5,.5)),lee)
    rise=M('MULTIPLY',M('MULTIPLY',out,out),RISE)
    return XYZ(0.,M('DIVIDE',out,U),M('DIVIDE',M('ADD',up,rise),U))

# ---------------------------------------------------------------- 1. palace souk
i,o=group('Bazaar | Canopy wind',[('Geometry',GEO)],[('Geometry',GEO)],True)
me_=N('GeometryNodeSelfObject',*spot());info=N('GeometryNodeObjectInfo',*spot());wire(me_.outputs[0],info.inputs['Object'])
pos=N('GeometryNodeInputPosition',*spot()).outputs[0]
tp=N('FunctionNodeTransformPoint',*spot());wire(pos,tp.inputs[0]);wire(info.outputs['Transform'],tp.inputs[1])
td=N('FunctionNodeTransformDirection',*spot());wire((0.,1.,0.),td.inputs[0]);wire(info.outputs['Transform'],td.inputs[1])
offset=cloth(pos,V('SCALE',tp.outputs[0],U),0.,V('DOT_PRODUCT',td.outputs[0],(WIND[0],WIND[1],0.)))
sp=N('GeometryNodeSetPosition',1200,700);wire(i.outputs[0],sp.inputs['Geometry']);wire(offset,sp.inputs['Offset']);wire(sp.outputs[0],o.inputs[0])
canopy=tree

rows=sorted(D.collections['446 | Palace souk • cross streets'].objects,key=lambda o:o.name)
assert len(rows)==99
report=dict(rows=len(rows),canopies={1:0,2:0,4:0},meshes=0,clothVertices=0,rigidVertices=0)
patterns={}
for ob in rows:
    pat=tuple(ob['tent spans']);assert patterns.setdefault(ob.data.name,pat)==pat and not ob.modifiers
    for c in pat:report['canopies'][c]+=1
peaks={}
for name,pat in patterns.items():
    me=D.meshes[name];v=coords(me);g=loose(me)
    faces=np.zeros(len(v),int);size=np.bincount(g,minlength=len(v))
    for p in me.polygons:faces[g[p.vertices[0]]]+=1
    ix=np.where((size[g]==4)&(faces[g]==1))[0]           # canopy cloth is the only set of separate single quads
    assert len(ix)==4*sum(QUADS[c] for c in pat) and v[ix,2].min()>2.5,(name,len(ix))
    lift,swing,phase=canopy_weights(v[ix],pat)
    full=np.zeros((3,len(v)));full[:,ix]=lift,swing,phase
    for k,a in zip(('Bazaar lift','Bazaar swing','Bazaar phase'),full):attr(me,k,a)
    report['meshes']+=1;report['clothVertices']+=len(ix);report['rigidVertices']+=len(v)-len(ix)
    # Top of the finial rod on each large pavilion, for the streamers.
    used=0;tops=[]
    for c in pat:
        xc=(used+c/2-3)*5.5;used+=c
        if c==4:
            span=set(ix[abs(v[ix,0]-xc)<c*2.75-.1].tolist());tone=np.bincount([p.material_index for p in me.polygons if p.vertices[0] in span]);pale=me.materials[int(tone.argmax())].name in('Wards | Flax screens','163 | Bleached lime')
            for t in (-.5,.5):
                x=xc+t*(c*2.75-.115);near=ix[(abs(v[ix,0]-x)<.02)&(abs(v[ix,1])<.02)];tops.append((x,float(v[near,2].max()),pale))
    peaks[name]=tops
for ob in rows:ob.modifiers.new('Bazaar | wind','NODES').node_group=canopy

# ---------------------------------------------------------------- 2. neighbourhood markets
# The module meshes stay shared. Four time-shifted copies are picked by index so neighbours do not move together.
i,o=group('Bazaar | Ward awning wind',[('Geometry',GEO),('Shift',FL)],[('Geometry',GEO)])
pos=N('GeometryNodeInputPosition',*spot()).outputs[0]
offset=cloth(pos,V('SCALE',pos,U),i.outputs['Shift'],None)
sp=N('GeometryNodeSetPosition',1200,700);wire(i.outputs[0],sp.inputs['Geometry']);wire(offset,sp.inputs['Offset']);wire(sp.outputs[0],o.inputs[0])
ward=tree
for k in ('Bazaar2','Bazaar5'):
    me=D.objects['Module • '+k].data;v=coords(me);g=loose(me);lift=np.zeros(len(v));ph=np.zeros(len(v));n=0
    for l in np.unique(g):
        q=np.where(g==l)[0]
        if len(q)!=18:continue
        x=v[q,0];u=(x-x.min())/np.ptp(x);lift[q]=WARD_LIFT*np.where((u<1e-4)|(u>1-1e-4),0,np.sin(pi*u));ph[q]=n*2.4;n+=1
    assert n==8
    attr(me,'Bazaar lift',lift);attr(me,'Bazaar phase',ph)
    tree=D.node_groups['Wards | '+k];col[0]=30
    src=next(n for n in tree.nodes if n.bl_idname=='GeometryNodeObjectInfo');ins=next(n for n in tree.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints')
    src.inputs['As Instance'].default_value=False
    join=N('GeometryNodeJoinGeometry',*spot(),'Four gust timings')
    for sh in reversed(WARD_SHIFTS):
        a=use(ward,Geometry=src.outputs['Geometry'],Shift=sh)
        w=N('GeometryNodeGeometryToInstance',*spot());wire(a.outputs[0],w.inputs[0]);wire(w.outputs[0],join.inputs[0])
    wire(join.outputs[0],ins.inputs['Instance']);ins.inputs['Pick Instance'].default_value=True
    wire(M('MODULO',N('GeometryNodeInputIndex',*spot()).outputs[0],4.),ins.inputs['Instance Index'])
report['wardModules']=sum(len(x.data.vertices) for x in D.objects if x.name.endswith((' • Bazaar2',' • Bazaar5')) and x.modifiers)

# ---------------------------------------------------------------- 3. one streamer per large pavilion
new=D.collections.new('172c | Bazaar • market life');s.collection.children.link(new)
rng=np.random.default_rng(161113)
cloths=['Wards | Madder','Wards | Cumin','Wards | Indigo linen','Wards | Flax screens']
roots=[];tones=[];masts=[]
for ob in rows:
    W=np.array(ob.matrix_world);t=peaks[ob.data.name]
    for a,b in zip(t[::2],t[1::2]):
        x,z,pale=(a,b)[int(rng.integers(2))];tones.append(0 if pale else 3 if len(tones)%3 else 1);masts.append(W[:3,:3]@np.array([x/U,0,z/U])+W[:3,3])
        roots.append(W[:3,:3]@np.array([x/U,0,(z+ROD)/U])+W[:3,3])
assert len(roots)==45
k=SEG+1;st=np.linspace(0,1,k)
nv=[];att={a:[] for a in ('Along','Side','Phase')};F=[];mi=[]
for j,p in enumerate(roots):
    b=len(nv)
    for sd in (-1,1):
        for q in st:nv.append(p);att['Along'].append(q);att['Side'].append(sd);att['Phase'].append(j*2.399)
    F+=[(b+q,b+q+1,b+k+q+1,b+k+q) for q in range(SEG)];mi+=[tones[j]]*SEG
me=D.meshes.new('Bazaar | Streamers')
start=np.array(nv);al=np.array(att['Along']);sd=np.array(att['Side'])
rest=start.copy();rest[:,:2]+=np.outer(al*STREAM_M/U,WIND);rest[:,2]+=(sd*width(al)/2-al*STREAM_M*.15)/U
me.from_pydata(rest.tolist(),[],F)
for c in cloths:me.materials.append(D.materials[c])
me.polygons.foreach_set('material_index',np.array(mi,'i'))
attr(me,'Root',start,'FLOAT_VECTOR')
for a,d in att.items():attr(me,a,d)
me.update();assert not me.validate()
stream=D.objects.new('Bazaar | Pavilion streamers',me);new.objects.link(stream)
i,o=group('Bazaar | Streamer wind',[('Geometry',GEO)],[('Geometry',GEO)],True)
root=field('Root','FLOAT_VECTOR');g=use(gustfield,Metres=V('SCALE',root,U),Shift=0.);G,t=g.outputs['Gust'],g.outputs['Seconds']
al=field('Along');ph=field('Phase');dist=M('MULTIPLY',al,STREAM_M)
head=M('MULTIPLY_ADD',sine(M('DIVIDE',t,9.1),ph),.16,HEADING)
droop=M('MULTIPLY_ADD',G,DROOP[1]-DROOP[0],DROOP[0])
wave=M('MULTIPLY',M('MULTIPLY',sine(M('SUBTRACT',M('DIVIDE',dist,STREAM_WAVE),M('MULTIPLY',t,STREAM_HZ)),ph),al),M('MULTIPLY_ADD',G,STREAM_A[1],STREAM_A[0]))
run=M('MULTIPLY',dist,M('COSINE',droop));ca,sa=M('COSINE',head),M('SINE',head)
half=M('MULTIPLY',M('MULTIPLY_ADD',M('SINE',M('MULTIPLY',al,2.1)),FLARE,HOIST),M('MULTIPLY',field('Side'),.5))
off=XYZ(M('SUBTRACT',M('MULTIPLY',run,ca),M('MULTIPLY',wave,sa)),M('ADD',M('MULTIPLY',run,sa),M('MULTIPLY',wave,ca)),M('SUBTRACT',M('MULTIPLY_ADD',wave,.35,half),M('MULTIPLY',dist,M('SINE',droop))))
sp=N('GeometryNodeSetPosition',1200,700);wire(i.outputs[0],sp.inputs['Geometry']);wire(root,sp.inputs['Position']);wire(V('SCALE',off,1/U),sp.inputs['Offset']);wire(sp.outputs[0],o.inputs[0])
stream.modifiers.new('Bazaar | wind','NODES').node_group=tree
report['streamers']=len(roots)
mv=[];mf=[]
for p in masts:
    b=len(mv)
    for z,r in ((.5,.065),(MAST,.04)):mv+=[p+np.array([r*math.cos(q*tau/6),r*math.sin(q*tau/6),z])/U for q in range(6)]
    mf+=[(b+q,b+(q+1)%6,b+6+(q+1)%6,b+6+q) for q in range(6)]+[tuple(range(b+6,b+12))]
mm=D.meshes.new('Bazaar | Streamer masts');mm.from_pydata([q.tolist() for q in mv],[],mf);mm.materials.append(D.materials['Basin | Beaten copper']);mm.update();assert not mm.validate()
new.objects.link(D.objects.new('Bazaar | Streamer masts',mm))

# ---------------------------------------------------------------- 4. stallholders, only where the pilot can see them
# The full-city ray test takes about three minutes, so its result is kept in sight.npy for rebuilds.
known=np.load(P/'sight.npy') if (P/'sight.npy').exists() else None
cam=np.load(P/'camera.npz');dg=bpy.context.evaluated_depsgraph_get() if known is None else None
eyes=[cam['W'][list(cam['fr']).index(f)][:3,3] for f in SIGHT]
people=np.array([np.array(x.matrix_world.translation) for x in D.objects if x.name.startswith('Resident | Souk')])
cand=[];seen=[]
for n,ob in enumerate(rows):
    W=np.array(ob.matrix_world);yaw=math.atan2(W[1,0],W[0,0])
    for c in range(6):
        p=W[:3,:3]@(np.array([(c-2.5)*5.5,VENDOR_Y,.14])/U)+W[:3,3]
        if np.linalg.norm(people-p,axis=1).min()*U<4:continue
        hits=0
        for e in ([] if known is not None else eyes):
            a=Vector(p+[0,0,1.35/U]);d=Vector(e)-a;L=d.length
            hits+=not s.ray_cast(dg,a,d.normalized(),distance=L-12/U)[0]
        cand.append((n,c,p,yaw));seen.append(hits)
if known is None:np.save(P/'sight.npy',np.array(seen))
else:assert len(known)==len(cand);seen=known
seen=np.array(seen);pick=np.where(seen>=2)[0]
print('counters tested',len(cand),'seen in >=2 of',len(eyes),'sight frames:',len(pick),'histogram',np.bincount(seen).tolist(),round(time.time()-T0,1),'s',flush=True)
if len(pick)>VENDOR_MAX:pick=np.sort(pick[np.argsort(-seen[pick]-rng.random(len(pick)),kind='stable')[:VENDOR_MAX]])
report['stallholders']=len(pick);report['countersTested']=len(cand)
if len(pick):
    me=D.meshes.new('Bazaar | Stallholder roster');me.vertices.add(len(pick))
    me.vertices.foreach_set('co',np.array([cand[j][2] for j in pick],'f').ravel())
    n=len(pick)
    attr(me,'Yaw',[cand[j][3]+pi for j in pick]);attr(me,'Seed',rng.uniform(0,tau,n));attr(me,'Period',rng.uniform(8.5,16,n))
    attr(me,'Shift',rng.uniform(.18,.42,n));attr(me,'Size',rng.uniform(.94,1.04,n));attr(me,'Robe',rng.integers(0,10,n),'INT');me.update()
    ob=D.objects.new('Bazaar | Stallholders',me);new.objects.link(ob)
    i,o=group('Bazaar | Trading gestures',[('Geometry',GEO)],[('Geometry',GEO)],True)
    clock=N('GeometryNodeInputSceneTime',*spot());t=M('DIVIDE',M('SUBTRACT',clock.outputs['Frame'],1.),24.)
    seed=field('Seed');cyc=M('DIVIDE',t,field('Period'))
    # Pause at one end of the counter, move across, pause again.
    sm=N('ShaderNodeMapRange',*spot(),'Step along the counter');sm.interpolation_type='SMOOTHSTEP';wire(sine(cyc,seed),sm.inputs[0])
    for q,val in enumerate((-.45,.45,-1.,1.)):sm.inputs[q+1].default_value=val
    side=M('MULTIPLY',sm.outputs[0],field('Shift'));yaw=field('Yaw')
    off=XYZ(M('MULTIPLY',side,M('COSINE',yaw)),M('MULTIPLY',side,M('SINE',yaw)),0.)
    turn=M('MULTIPLY',sine(M('MULTIPLY',cyc,1.62),M('MULTIPLY',seed,2.3)),.55)
    bow=M('MULTIPLY',M('POWER',M('MAXIMUM',sine(M('MULTIPLY',cyc,2.),M('MULTIPLY',seed,1.4)),0.),2.),-.15)
    sp=N('GeometryNodeSetPosition',900,700);wire(i.outputs[0],sp.inputs['Geometry']);wire(V('SCALE',off,1/U),sp.inputs['Offset'])
    join=N('GeometryNodeJoinGeometry',900,300,'Existing pilgrim palette')
    for q in reversed(range(10)):
        x=N('GeometryNodeObjectInfo',600,-q*220);x.inputs['Object'].default_value=D.objects['Pilgrim %02d'%q];x.inputs['As Instance'].default_value=True;wire(x.outputs['Geometry'],join.inputs[0])
    ins=N('GeometryNodeInstanceOnPoints',1200,700);wire(sp.outputs[0],ins.inputs['Points']);wire(join.outputs[0],ins.inputs['Instance']);ins.inputs['Pick Instance'].default_value=True
    wire(field('Robe','INT'),ins.inputs['Instance Index']);wire(XYZ(bow,0.,M('ADD',yaw,turn)),ins.inputs['Rotation']);sz=field('Size');wire(XYZ(sz,sz,sz),ins.inputs['Scale']);wire(ins.outputs[0],o.inputs[0])
    ob.modifiers.new('Bazaar | trading','NODES').node_group=tree

# ---------------------------------------------------------------- record and save
note=D.texts.new('Bazaar | Read me');note.use_fake_user=True
note.write('ARRAKEEN / 1.6.11c2 / BAZAAR, STRONGER WIND\nSource: 1.6.11b Tides. 24 fps, frames 1-6672.\n\nCloth, streamers and stallholders are native Geometry Nodes driven by scene time. No keyframes, handlers or caches were added.\nTurn off the cloth: disable the "Bazaar | wind" modifier on a palace row.\nTurn off streamers or stallholders: collection "172c | Bazaar • market life".\nGust strength, speed and direction: node group "Bazaar | Gust field".\nPer-vertex movement in metres: attributes "Bazaar lift" and "Bazaar swing". Zero means fixed.\n')
s['Bazaar 1.6.11c2']=json.dumps(report)
s.frame_set(1);assert signature()==base
(P/'built.json').write_text(json.dumps(report,indent=1))
print('REPORT',json.dumps(report),flush=True)
if 'save' in args:
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True,copy=True)
    print('SAVED',target,target.stat().st_size,flush=True)
print('seconds',round(time.time()-T0,1),flush=True)
