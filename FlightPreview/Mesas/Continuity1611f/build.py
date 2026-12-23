# Arrakeen 1.6.11f | Continuity and render savings. Built on 1.6.11e2. "-- save NAME" writes the checkpoint.
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'lib.py').read_text('utf8'))
assert Path(D.filepath).stem=='Arrakis_1_6_11e2_Port'
target=P/(args[args.index('save')+1] if 'save' in args else 'none.blend');assert not target.exists()
s.frame_set(1);base=signature();assert base==json.loads((P.parent/'Tides1611b'/'signature.json').read_text('utf8'))
# 1. Columns: carriers closed up to touching in the corners. Open the spacing (metres between carriers).
for n,new in (('Fort | Garrison column',64.),('Fort | Rook columns',60.)):
    a=D.objects[n].data.attributes['Back'];v=np.empty(len(a.data),'f');a.data.foreach_get('value',v);a.data.foreach_set('value',v*(new/56.));D.objects[n].data.update();print('GAP',n,np.round(v,4),'->',np.round(v*(new/56.),4))
# 2. Ceremony Alia's hair is regroomed every frame. Switch it off only where it is under 1 px wide (subpixel.py: no visible difference) or well outside the frame (vis.py), with 12 frames to spare.
R=np.load(P/'vis.npy');m=.75+R[:,2]/1920;on=(R[:,3]>0)&(abs(R[:,4])<m)&(abs(R[:,5])<m*.5625+.1)&(R[:,2]>1.)
full=np.zeros(6673+40,bool)
for f in R[on,0].astype(int):full[max(1,f-12):f+14]=True
full=full[:6673];h=D.objects['Vesper | hair'];assert h.animation_data is None or h.animation_data.action is None
prev=None;K=[]
for f in range(1,6673):
    if full[f]!=prev:K.append((f,not full[f]));prev=full[f]
for f,off in K:
    h.hide_render=off;h.hide_viewport=off;h.keyframe_insert('hide_render',frame=f);h.keyframe_insert('hide_viewport',frame=f)
act=h.animation_data.action;act.name='Continuity 1.6.11f | hair off while out of sight'
for l in act.layers:
    for st in l.strips:
        for cb in st.channelbags:
            for fc in cb.fcurves:
                for k in fc.keyframe_points:k.interpolation='CONSTANT'
print('HAIR switches (frame, off):',K,'| frames on',int(full[1:].sum()),'of 6672')
s['Continuity 1.6.11f']='Column spacing and one visibility switch. Nothing else changed.'
note('Continuity | Read me','ARRAKEEN / 1.6.11f / CONTINUITY AND RENDER SAVINGS\nSource: 1.6.11e2. The hair of ceremony Alia (Vesper | hair) is switched off by keyframes while it is out of sight.\nTo undo, delete the action "Continuity 1.6.11f | hair off while out of sight".\n')
s.frame_set(1)
old=D.actions;now=signature();names=[a for a in D.actions if a is not act]
# every other action must be untouched
class Only:pass
h2=hashlib.sha256()
for action in sorted(names,key=lambda a:a.name):
    h2.update(action.name.encode())
    for l in action.layers:
        for strip in l.strips:
            for channel in strip.channelbags:
                for f in channel.fcurves:
                    h2.update((f.data_path+str(f.array_index)).encode());a=np.empty(len(f.keyframe_points)*2,'f')
                    for k in ['co','handle_left','handle_right']:f.keyframe_points.foreach_get(k,a);h2.update(a.tobytes())
assert h2.hexdigest()==base[0] and now[1]==base[1]+1 and now[2:]==base[2:];print('ACTIONS all',base[1],'existing actions identical, one added')
if 'save' in args:save(target)
print('seconds',round(time.time()-T0,1))