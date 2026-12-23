# 1.6.11g step 1: landing decks, cockpit 2.4 with Paul's hands, and the 14 people as light versions. Old parts stay in the file, hidden.
# blender -b F2.blend -P build1.py -- OUT.blend
from pathlib import Path
HERE=Path(__file__).resolve().parent;exec((HERE/'lib.py').read_text('utf8'))
MS=HERE.parent;OLD={k:[] for k in('decks','cockpit','people')};NEW={k:[] for k in OLD};LIB=MS/'Fleet116/Ornithopter25/Ornithopter_v25.blend'
s.frame_set(1);ups=bpy.context.view_layer.update;ups()
def bring(path,names):
    with D.libraries.load(str(path)) as (a,b):b.collections=[n for n in names if n in a.collections]
    return {c.name if c else '?':c for c in b.collections}
def hide(k,o):
    if not o.hide_render:o.hide_render=True;OLD[k].append(o.name)
# ---------------------------------------------------------------- decks
top=newcoll('1.6.11g | Palace landing decks 2.0');c=list(bring(MS/'RoyalPads/Palace_landing_decks_v01.blend',['Palace landing decks 2.0']).values())[0];top.children.link(c);NEW['decks']=[c.name]
src=(MS/'RoyalPads/strip.py').read_text('utf8');ns={};exec(src,ns);visible={o.name for o in D.objects if o.type=='MESH' and not o.hide_render};deck={o for o in c.all_objects}
real=ns['cut'];cutcol=D.collections.new('1.6.11g | Old palace parts, trimmed for the new decks');top.children.link(cutcol);NEW['decks'].append(cutcol.name)
def cut(o,test):
    q=o.copy();cutcol.objects.link(q);k=real(q,test)
    if not k:D.objects.remove(q);return 0
    q.name='1.6.11g trimmed | '+o.name;o.hide_render=True;return k
ns['cut']=cut;print('DECK lower',ns['old']('lower'),flush=True);print('DECK upper',ns['old']('upper'));OLD['decks']=[n for n in visible if D.objects[n].hide_render];print('DECK hidden',len(OLD['decks']),'trimmed copies',len(cutcol.objects),[o.name for o in deck if o.hide_render][:4],round(time.time()-T0),flush=True)
# ---------------------------------------------------------------- cockpit
F=np.load(HERE/'cockpit_fit.npy');air=D.objects['Passage | Airframe'];fol=D.objects['Kestrel | Camera follower'];sw=D.objects['166 | Swivel'];yk=D.objects['168 | Steering yoke'];ups()
W=air.matrix_world@Matrix(F.tolist());got=bring(LIB,['Cockpit 2.4','Paul at the controls','Replaced by 2.4 (hidden)','ChatGPT gloves and sleeves (film, unchanged)','ChatGPT cockpit']);g=lambda t:next(v for k,v in got.items() if k.startswith(t))
ck=newcoll('1.6.11g | Cockpit 2.4');cp=g('Cockpit 2.4');ck.children.link(cp);NEW['cockpit']=[ck.name]
def frame(name,par):
    e=D.objects.new(name,None);ck.objects.link(e);e.parent=par;ups();e.matrix_parent_inverse=par.matrix_world.inverted();e.matrix_basis=W;ups();return e
still=frame('Cockpit 2.4 | frame',fol);turn=frame('Cockpit 2.4 | seat that swivels',sw);hold=frame('Cockpit 2.4 | hands on the yoke',yk)
swivel={o for cc in cp.children if cc.name.startswith(('2.4 seat','2.4 harness')) for o in cc.objects}
for o in cp.all_objects:
    if o.parent is None:o.parent=turn if o in swivel else still;o.matrix_parent_inverse=Matrix()
for o in g('Replaced').objects:hide('cockpit',D.objects[o.name[2:]])
for o in g('ChatGPT gloves').objects:hide('cockpit',D.objects[o.name[2:]])
P=g('Paul at the controls');ck.children.link(P);root=next(o for o in P.objects if o.type=='EMPTY');root.parent=still;root.matrix_parent_inverse=Matrix();ups()
for o in P.objects:
    n=o.name.lower()
    if any(k in n for k in('hooded mantle','hood edge','| head','hair','| eyes','teeth','scalp','lash')):o.hide_render=True
    if o.name.startswith('Paul cut cloak'):
        o.hide_render=False
        if o.parent is None:o.parent=still;o.matrix_parent_inverse=Matrix()
# loose belts for the pilot's own seat once Paul has left it
lb=next(cc for cc in cp.children if cc.name.startswith('2.4 loose'));own=D.collections.new('2.4 loose belts on the pilot seat');ck.children.link(own);first=[o for o in lb.objects if (o.matrix_basis.translation-Vector((-1.56,0,0))).length<1e-4]
for o in first:q=o.copy();q.location=(0,0,0);q.parent=turn;own.objects.link(q)
print('COCKPIT parts',len(cp.all_objects),'swivel',len(swivel),'own belts',len(own.objects),'old hidden',len(OLD['cockpit']),'tris Paul shown',sum(len(o.data.loops)-2*len(o.data.polygons) for o in P.objects if o.type=='MESH' and not o.hide_render),flush=True)
bpy.data.batch_remove([o for k in got if k.startswith(('Replaced','ChatGPT')) for o in got[k].objects]);[D.collections.remove(got[k]) for k in list(got) if k.startswith(('Replaced','ChatGPT'))]
ups()
# hands and sleeves follow the yoke: weight 1 at the hand, 0 at the shoulder
s.frame_set(1);ups();Wi=W.inverted();n=0
for o in P.objects:
    if o.type!='MESH' or o.hide_render:continue
    a=coords(o.data);Mx=np.array(Wi@o.matrix_world);p=a@Mx[:3,:3].T+Mx[:3,3];x=np.abs(p[:,0]);
    ha=np.array([.205,-.565,-.42]);sh=np.array([.185,.0,-.235]);el=np.array([.27,-.14,-.50]);q=np.c_[x,p[:,1:]]
    def along(A,B):t=np.clip((q-A)@(B-A)/((B-A)@(B-A)),0,1);return t,np.linalg.norm(q-A-t[:,None]*(B-A),axis=1)
    t1,d1=along(sh,el);t2,d2=along(el,ha);w=np.where(d2<d1,.25+.75*np.clip(t2/.72,0,1),.25*t1);w=w*np.clip((.17-np.minimum(d1,d2))/.06,0,1);nm=o.name.split('| ')[-1]
    if any(k in nm for k in('thigh','trouser','boot','robe skirt','sash','belt','cut cloak','shin','knee')):continue
    if w.max()<.02:continue
    vg=o.vertex_groups.new(name='yoke');idx=np.where(w>.002)[0]
    for lv in range(1,101):
        k=idx[np.round(w[idx]*100).astype(int)==lv]
        if len(k):vg.add(k.tolist(),lv/100,'REPLACE')
    md=o.modifiers.new('follows the yoke','HOOK');md.object=hold;md.vertex_group='yoke';md.falloff_type='NONE';md.matrix_inverse=hold.matrix_world.inverted()@o.matrix_world;n+=1;print('PAUL',nm,len(a),'weight 1 on',int((w>.99).sum()),'max',round(float(w.max()),2))
# Paul and his belts go when the film leaves his eyes: hidden while the shot looks sideways, exactly where the old gloves let go
def onoff(o,f,after):
    o.hide_render=not after;o.keyframe_insert('hide_render',frame=1);o.hide_render=after;o.keyframe_insert('hide_render',frame=f)
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
harness=[o for cc in cp.children if cc.name.startswith('2.4 harness') for o in cc.objects]
for o in [o for o in P.objects if not o.hide_render and o.type!='EMPTY']+harness:onoff(o,5800,True)
for o in own.objects:onoff(o,5800,False)
# ---------------------------------------------------------------- 14 people
pc=newcoll('1.6.11g | People, light versions');models=D.collections.new('1.6.11g | People models');NEW['people']=[pc.name];figs={}
for f in sorted((HERE/'light').glob('*.blend')):
    with D.libraries.load(str(f)) as (a,b):b.objects=list(a.objects)
    o=b.objects[0];figs[o.name.split(' | ')[1]]=o
mat=D.materials.new('1.6.11g | People, baked colours');mat.use_nodes=True;nt=mat.node_tree;bs=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Baked';nt.links.new(at.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.8
for o in figs.values():o.data.materials.clear();o.data.materials.append(mat)
for n in('Water keeper','Fremen scout','Fremen elder','Fremen woman'):
    r=D.objects[n];o=figs[n];pc.objects.link(o);o.parent=r;o.matrix_parent_inverse=Matrix();o.matrix_basis=Matrix();k=[q for q in r.children_recursive if q.type!='EMPTY' and not q.hide_render and q is not o]
    if r.type=='MESH':k.append(r)
    [hide('people',q) for q in k];ups();print('PERSON',n,'root scale',[round(v,3) for v in r.matrix_world.to_scale()],'root height',round(r.matrix_world.translation.z*U,2),'old parts',len(k),'height m',round(o.dimensions.z*U,2))
seat={'Souk 01':'Hoop cloak','Souk 02':'Sand sweeper','Souk 04':'Sun walker','Souk 05':'Dusk elder','Walk 01':'Stilgar','Walk 03':'Palace guard','Shrine 01':'Salt elder','Shrine 02':'Silent pilgrim','Shrine 03':'Water-world pilgrim','Shrine 04':'Canopy pilgrim'}
for r in [o for o in D.objects if o.name.startswith('Resident | ')]:
    k=r.name.split(' | ')[1]
    if k in seat:
        o=figs[seat[k]];pc.objects.link(o);o.matrix_world=r.matrix_world.copy()
        if r.parent:o.parent=r.parent;o.matrix_parent_inverse=r.matrix_parent_inverse.copy();o.matrix_basis=r.matrix_basis.copy()
        hide('people',r);print('PERSON',k,r.name,'->',seat[k],'scale',[round(v,3) for v in r.matrix_world.to_scale()],'anim',bool(r.animation_data),'at',np.round(city(r.matrix_world.translation),1).tolist())
note('1.6.11g | Old and new parts',json.dumps(dict(old=OLD,new=NEW),indent=0,ensure_ascii=False))
note('1.6.11g | How to switch back',"# Run in Blender: exec(bpy.data.texts['1.6.11g | How to switch back'].as_string()); switch('cockpit',False)\nimport bpy,json\ndef switch(part,new):\n    d=json.loads(bpy.data.texts['1.6.11g | Old and new parts'].as_string())\n    for n in d['old'][part]:\n        o=bpy.data.objects.get(n)\n        if o:o.hide_render=bool(new)\n    for n in d['new'][part]:\n        c=bpy.data.collections.get(n)\n        if c:c.hide_render=not new\n")
print('SIGN',signature()[0][:12],len(D.actions));save(Path(args[0]))