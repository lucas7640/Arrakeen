# 1.6.11g step 3: landing gear 2.5 under Paul's and Hayt's ships, unfolding on the approach. Own switch, old legs kept hidden.
# blender -b G2.blend -P build3.py -- OUT.blend
from pathlib import Path
HERE=Path(__file__).resolve().parent;exec((HERE/'lib.py').read_text('utf8'));MS=HERE.parent
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
OPEN=(5564,5586);LEGS=(5586,5654);SHUT=(5654,5676)
reg=D.texts['1.6.11g | Old and new parts'];J=json.loads(reg.as_string());s.frame_set(1);ups=bpy.context.view_layer.update;ups();ck=D.objects['Cockpit 2.4 | frame'];pr=D.objects['Ornithopter 2.3'];dr=D.objects['23 | Duncan | Ornithopter 2.3']
lib=MS/'Fleet116/Ornithopter25/Ornithopter_v25.blend'
with D.libraries.load(str(lib)) as (a,b):b.collections=['Landing gear 2.5'];b.objects=['C Ornithopter 2.3 | Body']
gc=b.collections[0];body=b.objects[0];top=newcoll('1.6.11g | Landing gear 2.5');top.children.link(gc);top.objects.link(body);body.name='Ornithopter 2.5 | Body';root=D.objects['Landing gear 2.5'];print('GEAR constraints',[(o.name,[c.type for c in o.constraints]) for o in gc.objects if o.constraints][:4],'drivers',[o.name for o in gc.objects if o.animation_data and o.animation_data.drivers][:3])
for o in (root,body):o.parent=ck;o.matrix_parent_inverse=Matrix()
LATE=.22
bez=lambda t:t*t*(3-2*t)
def pose(o,f):
    q=lambda k:Quaternion(o[k])
    if 'Cover' in o.name:
        if f<=OPEN[1]:return q('flight').slerp(q('moving'),bez(min(1,max(0,(f-OPEN[0])/(OPEN[1]-OPEN[0])))))
        return q('moving').slerp(q('parked'),bez(min(1,max(0,(f-SHUT[0])/(SHUT[1]-SHUT[0])))))
    t=bez(min(1,max(0,(f-LEGS[0])/(LEGS[1]-LEGS[0]))));late=0 if ' hip ' in o.name else LATE;r=q('flight').slerp(q('parked'),max(0,(t-late)/(1-late)))
    if 'fore hip' in o.name:          # 1.5 degrees of detour around the hull's edge, found with hip.py: the straight path brushed it at 5600
        r=Quaternion((0,-1,0),math.radians(1.5)*max(0,math.cos(max(-1,min(1,(f-LEGS[0]-14)/13))*math.pi/2))**2)@r
    return r
hinges=[o for o in gc.objects if 'flight' in o.keys()]
damp=[]                                                                  # each damper half always points at its other end
for o in gc.objects:
    if 'damper top' in o.name:
        e=D.objects[o.name.replace('damper top','damper end')]
        if not any(c.type in('TRACK_TO','DAMPED_TRACK','STRETCH_TO') for q in (o,e,*o.children,*e.children) for c in q.constraints):damp+=[(o,e),(e,o)]
print('GEAR hinges',len(hinges),'damper ends to aim',len(damp))
ups();rest={o.name:(o.matrix_world.to_quaternion().inverted()@(e.matrix_world.translation-o.matrix_world.translation)).normalized() for o,e in damp};base={o.name:o.matrix_basis.to_quaternion() for o,_ in damp}
for o,_ in damp:o.rotation_mode='QUATERNION'
for f in range(OPEN[0],SHUT[1]+1,2):
    for o in hinges:o.rotation_quaternion=pose(o,f)
    for o,_ in damp:o.rotation_quaternion=base[o.name]
    ups();new={}
    for o,e in damp:w=o.matrix_world.to_quaternion();d=(w.inverted()@(e.matrix_world.translation-o.matrix_world.translation)).normalized();new[o.name]=base[o.name]@rest[o.name].rotation_difference(d)
    for o,_ in damp:o.rotation_quaternion=new[o.name]
    for o in hinges+[o for o,_ in damp]:o.keyframe_insert('rotation_quaternion',frame=f)
for o in hinges+[o for o,_ in damp]:
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    v=[k.co[1] for k in fc.keyframe_points]
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
                    if max(v)-min(v)<1e-6:
                        while len(fc.keyframe_points)>1:fc.keyframe_points.remove(fc.keyframe_points[-1],fast=True)
# Hayt's ship: the same parts again, sharing meshes and movement
fD=D.objects.new('Hayt ship | gear frame',None);dc=D.collections.new("Landing gear 2.5, Hayt's ship");top.children.link(dc);dc.objects.link(fD);s.frame_set(1);ups();fD.parent=dr;fD.matrix_parent_inverse=Matrix();fD.matrix_basis=pr.matrix_world.inverted()@ck.matrix_world;mp={}
for o in [root,body]+[o for o in gc.objects if o is not root]:
    q=o.copy();q.name='Hayt ship | '+o.name;dc.objects.link(q);mp[o]=q
for o,q in mp.items():
    q.parent=mp.get(o.parent,fD);q.matrix_parent_inverse=o.matrix_parent_inverse.copy()
    for c in q.constraints:
        if getattr(c,'target',None) in mp:c.target=mp[c.target]
OLD=[]
for pre in ('Ornithopter 2.3 | ','23 | Duncan | '):
    for nm in ('Body','Landing blade port','Landing blade starboard','Gear well port','Gear well starboard'):
        o=D.objects[pre+nm];assert not o.hide_render;o.hide_render=True;OLD.append(o.name)
J['old']['gear']=OLD;J['new']['gear']=[top.name];reg.clear();reg.write(json.dumps(J,indent=0,ensure_ascii=False))
# checks: covers and legs against the hull and each other through the whole move, soles against the deck at rest
W=lambda o:np.array(ck.matrix_world.inverted()@o.matrix_world)
def tr(o):a=coords(o.data);M4=W(o);return BVHTree.FromPolygons((a@M4[:3,:3].T+M4[:3,3]).tolist(),[tuple(p.vertices) for p in o.data.polygons])
hide_=[o for o in s.objects if o.modifiers and o.type in('MESH','CURVES') and o not in gc.objects[:]]
for o in hide_:o.hide_viewport=True
MM=[o for o in gc.objects if o.type=='MESH'];leg=lambda o:any(k in o.name for k in(' arm ',' shin ',' foot ',' damper '))
s.frame_set(5564);bt=tr(body);bad={}
for f in range(OPEN[0],SHUT[1]+1,4):
    s.frame_set(f);T={o:tr(o) for o in MM}
    for o in MM:
        if 'Hip fitting' in o.name or 'Bay lining' in o.name:continue
        h=len(T[o].overlap(bt))
        if h:bad.setdefault((o.name[11:],'hull'),[]).append((f,h))
        if 'Cover' in o.name:
            for q in MM:
                if q is not o and (leg(q) or 'Cover' in q.name and q.name>o.name):
                    h=len(T[o].overlap(T[q]))
                    if h:bad.setdefault((o.name[11:],q.name[11:]),[]).append((f,h))
print('SWING touching:',len(bad))
for k,v in bad.items():print('SWING',k,v[:12])
fr=D.objects['Palace landing decks | frame']
for f in (5700,5760,6500):
    s.frame_set(f);iv=fr.matrix_world.inverted()
    for who,L in (('Paul',MM),('Hayt',[mp[o] for o in MM])):
        z=[min((iv@o.matrix_world@v.co).z for v in o.data.vertices) for o in L if ' foot ' in o.name];print('SOLES',f,who,'above stone mm',[round((q-23.354)*1000) for q in z])
for o in hide_:o.hide_viewport=False
save(Path(args[0]))