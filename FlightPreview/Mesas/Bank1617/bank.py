# Harder bank in the left turn over the refinery (Lucas, 2026-12-29). Only roll about each ship's own nose line is added: path, speed, nose direction and head movement stay.
# As a module: apply(). As a script on 1.6.17c: -- OUT.blend saves a new city file.
import bpy,sys,os
from math import *
from mathutils import Matrix,Euler
EXTRA=20.0                       # degrees added at the peak (hull 25 -> about 45)
IN0,IN1,OUT0,OUT1=724,784,846,940
SHIPS={'Passage | Airframe':0,'Return | Duncan':-20,'Return | Escort 1':0,'Return | Escort 2':-10,'Return | Escort 3':-10,'Return | Escort 4':0}   # frames earlier: ships ahead reach the turn first
def ease(x):x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
def extra(f):return EXTRA*(ease((f-IN0)/(IN1-IN0))-ease((f-OUT0)/(OUT1-OUT0)))
def bag(o):
    a=o.animation_data
    return next(cb for l in a.action.layers for st in l.strips for cb in st.channelbags if cb.slot==a.action_slot)
def apply():
    for n,lead in SHIPS.items():
        o=bpy.data.objects[n];a=o.animation_data;old=a.action;ident=a.action_slot.identifier;old.use_fake_user=True
        new=old.copy();new.name=n+' | harder bank';a.action=new;a.action_slot=next(s for s in new.slots if s.identifier==ident)
        assert o.rotation_mode=='XYZ'
        c=[next(f for f in bag(o).fcurves if f.data_path=='rotation_euler' and f.array_index==i) for i in range(3)]
        K=[{round(k.co[0]):k for k in q.keyframe_points} for q in c];prev=None;cnt=0
        for f in range(IN0+lead,OUT1+lead+1):
            e=Euler([q.evaluate(f) for q in c]) if prev is None else Euler([K[i][f].co[1] for i in range(3)])
            r=(e.to_matrix()@Matrix.Rotation(radians(extra(f-lead)),3,'Z')).to_euler('XYZ',e)
            for i in range(3):k=K[i][f];k.co[1]=r[i];k.handle_left[1]=k.handle_right[1]=r[i]
            prev=r;cnt+=1
        for q in c:q.update()
        print('BANK',n,cnt,'frames changed',c[0].keyframe_points[0].interpolation,flush=True)
if __name__=='__main__':
    out=sys.argv[sys.argv.index('--')+1];assert not os.path.exists(out);apply()
    t=bpy.data.texts.new('1.6.17 | Harder bank, how to switch back')
    t.write('City 1.6.17d = 1.6.17c with a harder bank in the left turn over the refinery (frames 704 to 940).\nOnly the roll of the ship and its five escorts changed. Path, speed, head movement and everything else are the same.\nTo go back: give each of these objects its old action again (Action Editor): '+', '.join(SHIPS)+'.\nThe old actions are kept; the new ones end with "harder bank".\n')
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=out,compress=bpy.data.use_autopack if False else True);print('BANK saved',os.path.getsize(out))