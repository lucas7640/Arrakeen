# 1.6.12: cockpit glare, blue cast, landing light, cabin light, clasp. Run on work/g3.blend (1.6.11g with Hayt's new thumb). -- OUT.blend
# Every changed value is written to a text in the file, with a switch back.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
from mathutils import Euler
HERE_=Path(__file__).resolve().parent.parent/'Models1611g'
REC=[]
def setv(o,path,v):
    t=o
    *a,l=path.split('.')
    for q in a:t=getattr(t,q)
    b=getattr(t,l);b=list(b) if hasattr(b,'__len__') else b;REC.append([o.name,path,b,v]);setattr(t,l,v)
# 1 glare: these two panel lights still light the panel, but no longer appear as ovals in the side window
for q in('Panel amber return','Instrument spill'):setv(D.objects[q],'visible_glossy',False)
# 2 blue cast: the roof light and the two washes become a dim warm white; the dials keep their own colours
for q,c,e in(('164 | Roof',(1.,.80,.62),.55),('NJ | Cockpit instrument wash',(1.,.88,.74),.8),('164 | Header',(.80,.86,1.),.55),('164 | Starboard',(.55,.74,.92),.8),('Helm | Diffused instrument reflection',(1.,.93,.86),1.)):
    o=D.objects[q];assert not(o.data.animation_data and o.data.animation_data.action),q
    assert o.data.users==1,q
    setv(o,'data.color',c);setv(o,'data.energy',o.data.energy*e)
# 5 clasp: the fill lamp beside the clasp keeps lighting Hayt but no longer mirrors as white specks on his lips, nose and eyelids
setv(D.objects['Terrace | Return from guide lamps'],'visible_glossy',False)
nc=newcoll('1.6.12 | Landing and cabin light');ck=D.objects['Cockpit 2.4 | frame'];fD=D.objects['Hayt ship | gear frame']
def ramp(o,keys,base):
    for f,v in keys:o.data.energy=base*v;o.data.keyframe_insert('energy',frame=f)
def onoff(o,keys):
    for f,v in keys:o.hide_render=v;o.keyframe_insert('hide_render',frame=f)
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
# 3 landing light under each nose, comes on with the legs, fades after touchdown
for nm,par in(("Paul's ship",ck),("Hayt's ship",fD)):
    d=D.lights.new('1.6.12 | Landing light, '+nm,'SPOT');d.color=(1.,.84,.62);d.spot_size=math.radians(50);d.spot_blend=.9;d.shadow_soft_size=.06;o=D.objects.new(d.name,d);nc.objects.link(o);o.parent=par;o.matrix_parent_inverse=Matrix()
    o.matrix_basis=Matrix.LocRotScale(Vector((-.68,-2.0,-1.33)),Vector((0,-1,-.13)).to_track_quat('-Z','Y'),None);o.visible_glossy=False
    ramp(o,[(5564,0.),(5592,1.),(5790,1.),(5850,0.)],9000);onoff(o,[(1,True),(5564,False),(5851,True)])
# 4 one soft warm light under the cabin's ceiling strips, only while Paul is turned towards the cabin
d=D.lights.new('1.6.12 | Cabin strip light','AREA');d.shape='RECTANGLE';d.size=.5;d.size_y=4.6;d.color=(1.,.87,.72);o=D.objects.new(d.name,d);nc.objects.link(o);o.parent=ck;o.matrix_parent_inverse=Matrix();o.matrix_basis=Matrix.Translation((-.78,3.9,.62));o.visible_glossy=False;o.visible_camera=False
ramp(o,[(5850,0.),(5905,1.),(6040,1.),(6080,0.)],55);onoff(o,[(1,True),(5850,False),(6081,True)])
t=D.texts.new('1.6.12 | How to switch back');t.write('import bpy\nREC='+repr(REC)+'''
def finish(on):
    for n,p,a,b in REC:
        t=bpy.data.objects[n];*q,l=p.split('.')
        for x in q:t=getattr(t,x)
        setattr(t,l,b if on else a)
    bpy.data.collections['1.6.12 | Landing and cabin light'].hide_render=not on
# finish(False) puts the 1.6.11g light back, finish(True) returns to 1.6.12
''')
# 6 the whole world slides in steps so the camera is always near the scene's centre: no more rounding errors in close-ups. Nothing moves relative to anything else.
E=D.objects.new('1.6.12 | World slide',None);s.collection.objects.link(E);E['how']='Mute or delete its movement to put the world back where it was before 1.6.12.'
inst=set()
def deep(c):
    for o in c.objects:inst.add(o.name)
    for q in c.children:deep(q)
for o in D.objects:
    if o.instance_type=='COLLECTION' and o.instance_collection:deep(o.instance_collection)
vis={o.name for o in s.objects if o.visible_get() or not o.hide_render};both=[q for q in inst if q in s.objects];kids=0;skip=[]
for o in [o for o in s.objects if o.parent is None and o is not E]:
    ch=[c for c in o.constraints if c.type=='CHILD_OF' and not c.mute]
    if o.name in inst or ch:
        skip.append(o.name)
        if ch:print('SLIDE child of',o.name,ch[0].target.name,ch[0].influence,bool(o.animation_data and o.animation_data.action and any('influence' in fc.data_path for l in o.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves)))
        continue
    o.parent=E;o.matrix_parent_inverse=Matrix();kids+=1
print('SLIDE roots',kids,'left alone',len(skip),skip[:8],'instanced sources that are in the scene',len(both))
cz=np.load(HERE_/'trace_before.npz')['C'];P=cz[:,[3,7]];F_=1+4*np.arange(len(P));steps=[];i=0;RAD=600
while i<len(P):
    j=i;lo=hi=P[i]
    while j<len(P):
        l2,h2=np.minimum(lo,P[j]),np.maximum(hi,P[j])
        if np.linalg.norm(h2-l2)/2>RAD or (j>i and F_[j]==5561):break          # one extra step so the landing and the clasp sit right at the centre
        lo,hi=l2,h2;j+=1
    steps.append((int(F_[i]),((lo+hi)/2).round()));i=j
print('SLIDE steps',len(steps),[q[0] for q in steps]);print('SLIDE shutter',s.render.motion_blur_shutter,s.render.motion_blur_position)
for f,c in steps:E.location=(-float(c[0]),-float(c[1]),0);E.keyframe_insert('location',frame=f-.5 if f>1 else -100)
for l in E.animation_data.action.layers:
    for st in l.strips:
        for cb in st.channelbags:
            for fc in cb.fcurves:
                for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
# materials patterned by world position read the position before the slide
G=D.node_groups.new('1.6.12 | World position before the slide','ShaderNodeTree');G.interface.new_socket('Position',in_out='OUTPUT',socket_type='NodeSocketVector');a=G.nodes.new('ShaderNodeNewGeometry');b=G.nodes.new('ShaderNodeVectorMath');b.operation='SUBTRACT';c=G.nodes.new('ShaderNodeCombineXYZ');z=G.nodes.new('NodeGroupOutput');G.links.new(a.outputs['Position'],b.inputs[0]);G.links.new(c.outputs[0],b.inputs[1]);G.links.new(b.outputs[0],z.inputs[0])
for i in(0,1):
    d=c.inputs[i].driver_add('default_value').driver;d.type='AVERAGE';v=d.variables.new();v.type='SINGLE_PROP';v.targets[0].id=E;v.targets[0].data_path=f'location[{i}]'
np_=0
for nt in [m.node_tree for m in D.materials if m.node_tree]+[g for g in D.node_groups if g.type=='SHADER' and g is not G]:
    L=[l for l in nt.links if l.from_node.type=='NEW_GEOMETRY' and l.from_socket.name=='Position']
    if L:
        q=nt.nodes.new('ShaderNodeGroup');q.node_tree=G;q.location=L[0].from_node.location;np_+=1
        for to in [l.to_socket for l in L]:nt.links.new(q.outputs[0],to)
print('SLIDE materials adjusted',np_)
s.frame_set(1)
save(Path(args[0]))