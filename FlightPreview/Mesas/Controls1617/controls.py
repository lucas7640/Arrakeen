# Yoke, hands, horizon dial and map follow the harder bank (Lucas, 2026-12-30: "Make sure the controls mimic the movement").
# The yoke and the dial were still reading the old, softer bank. As a module: apply(). As a script on 1.6.17d: -- OUT.blend
import bpy,sys,os
from pathlib import Path
from math import *
from mathutils import Matrix,Quaternion,Vector
sys.path.insert(0,str(Path(__file__).parent.parent/'Bank1617'));import bank
YOKE_MAX=48.0        # most the yoke may turn at the peak of this turn (26 elsewhere, unchanged)
D=bpy.data;OLD='Passage | AirframeAction.001';NEW='Passage | Airframe | harder bank'
def bag(o):return bank.bag(o).fcurves
def put(k,v):k.co[1]=v;k.handle_left[1]=k.handle_right[1]=v
def apply(ymax=YOKE_MAX):
    old,new=D.actions[OLD],D.actions[NEW];n=0
    # 1 the five helpers that tell the yoke how the ship leans now and a moment later
    for o in D.objects:
        if o.name.startswith('167 | Lead'):
            for t in o.animation_data.nla_tracks:
                for st in t.strips:
                    if st.action==old:
                        k=(st.action_frame_start,st.action_frame_end,st.frame_start,st.frame_end,st.scale);st.action=new;st.action_slot=new.slots[0]
                        assert k==(st.action_frame_start,st.action_frame_end,st.frame_start,st.frame_end,st.scale),k;n+=1
    assert n==5,n
    # 2 room for the yoke to turn further, only in this turn
    P=D.objects['168 | Pilot settings'];base=P['Maximum turn deg']
    for f in range(bank.IN0,bank.OUT1+1,2):
        P['Maximum turn deg']=base+(ymax-base)*bank.extra(f)/bank.EXTRA;P.keyframe_insert('["Maximum turn deg"]',frame=f)
    P['Maximum turn deg']=base
    # 3 the horizon dial leans by the same extra angle about its own centre
    H=next(o for o in D.objects['Kestrel | Camera follower'].children if o.name.startswith('NJ | Moving horizon'));a=H.animation_data;ha=a.action;ha.use_fake_user=True;sl=a.action_slot.identifier
    na=ha.copy();na.name='Horizon dial | harder bank';a.action=na;a.action_slot=next(s for s in na.slots if s.identifier==sl)
    q=[next(c for c in bag(H) if c.data_path=='rotation_quaternion' and c.array_index==i) for i in range(4)];l=[next(c for c in bag(H) if c.data_path=='location' and c.array_index==i) for i in range(3)]
    Q0=Quaternion([c.evaluate(720) for c in q]);C=Vector([c.evaluate(5700) for c in l]);cnt=0
    F=range(bank.IN0,bank.OUT1+1);V={}
    for f in F:
        e=-radians(bank.extra(f));Q=Quaternion([c.evaluate(f) for c in q])@Quaternion((0,0,1),e);ax=Q0@Vector((0,0,1));L=C+Matrix.Rotation(e,3,ax)@(Vector([c.evaluate(f) for c in l])-C);V[f]=[*Q],[*L]
    for cs,j in((q,0),(l,1)):
        for i,c in enumerate(cs):
            for f in F:c.keyframe_points.insert(f,V[f][j][i],options={'FAST'}).interpolation='LINEAR';cnt+=1
            c.update()
    # 4 the map keeps turning with the nose, not with the lean
    e=D.objects.new('1.6.17 | Map heading',None);D.objects['1.6.12 | World slide'].users_collection[0].objects.link(e);e.parent=D.objects['1.6.12 | World slide'];e.hide_render=True;ad=e.animation_data_create();ad.action=old;ad.action_slot=old.slots[0];d=0
    for dr in D.materials['Atlas • position and heading'].node_tree.animation_data.drivers:
        for v in dr.driver.variables:
            for t in v.targets:
                if t.data_path=='rotation_euler[2]':t.id=e;d+=1
    assert d==1;print('CTL helpers',n,'dial keys',cnt,'yoke limit',base,'->',ymax,flush=True)
if __name__=='__main__':
    out=sys.argv[sys.argv.index('--')+1];assert not os.path.exists(out);apply()
    t=D.texts.new('1.6.17 | Controls, how to switch back');t.write('City 1.6.17e = 1.6.17d with the yoke, Paul\'s hands, the horizon dial and the map following the harder bank.\nTo go back: use 1.6.17d. Or: give the NLA strips of the five "167 | Lead" helpers the action "'+OLD+'", delete the keys of "Maximum turn deg" on "168 | Pilot settings", and give the horizon dial its old action.\n')
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);print('CTL saved',os.path.getsize(out))