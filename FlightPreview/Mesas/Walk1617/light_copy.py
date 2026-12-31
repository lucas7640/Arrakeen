# Light working copy: strand hair off (the light ribbon hair stands in), decks thinned, high-res meshes kept. Also writes rest data for the motion maths.
import bpy,sys,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;exec((HERE/'lib.py').read_text('utf8'))
rig=D.objects['Hayt 1.6.2 rig'];pr=D.objects['Paul 1.6.2 rig']
kill=[o for o in D.objects if o.type=='CURVES' or o.name.startswith('Hayt | scalp') or o.name=='1.6.11g | Hayt, distant' or (o.type=='LIGHT' and o.data.type!='SUN' and 'Terrace' not in o.name)]
D.batch_remove(kill);h=D.objects['1.6.11g | Hayt, distant hair'];h.animation_data_clear();h.hide_render=False
for o in D.objects:
    if o.parent in(rig,pr) and o.type=='MESH' and o!=h:
        if o.animation_data:o.animation_data_clear()
        o.hide_render=False
        print('PART',o.name,len(o.data.vertices),len(o.data.polygons),[m.type+':'+m.name for m in o.modifiers],[g.name for g in o.vertex_groups][:14],'shape',o.data.shape_keys and [k.name for k in o.data.shape_keys.key_blocks],'mats',[m.name for m in o.data.materials][:3])
for n in('167 | Hayt','167 | Paul','Hayt 1.6.2 rig','Paul 1.6.2 rig','167 | Hayt • aircraft to ground','167 | Royal deck space','1.6.12 | World slide','Return | Duncan','Passage | Airframe','Kestrel | Camera follower'):
    o=D.objects.get(n)
    if not o:continue
    ac=o.animation_data.action if o.animation_data else None;fc=[(f.data_path,f.array_index,len(f.keyframe_points)) for l in ac.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves] if ac else []
    print('ANIM',n,ac and ac.name,o.rotation_mode,[c.type for c in o.constraints],[x for x in fc if not x[0].startswith('pose')][:12],'bones',len({x[0] for x in fc if x[0].startswith('pose')}),'parent',o.parent and o.parent.name)
print('CAM constraints',[(c.type,getattr(c,'target',None) and c.target.name) for c in s.camera.constraints],s.camera.animation_data and s.camera.animation_data.action.name)
np.savez(HERE/'work/rest.npz',names=np.array([b.name for b in rig.data.bones]),par=np.array([b.parent.name if b.parent else '' for b in rig.data.bones]),B0=np.array([np.array(b.matrix_local) for b in rig.data.bones]),L=np.array([b.length for b in rig.data.bones]),pn=np.array([b.name for b in pr.data.bones]),pB0=np.array([np.array(b.matrix_local) for b in pr.data.bones]))
for b in rig.data.bones:
    if not any(k in b.name for k in('index','middle','ring','pinky','thumb')):print('BONE',b.name,'<',b.parent and b.parent.name,(np.array(b.head_local)*1500).round())
def dump(o,n):
    me=o.data;a=coords(me);np.save(HERE/f'work/{n}_v.npy',a);f=[tuple(p.vertices) for p in me.polygons];q=np.array([x if len(x)==4 else (*x,-1) for x in f if len(x)<5]);np.save(HERE/f'work/{n}_f.npy',q);W=np.zeros((len(a),len(o.vertex_groups)),'f')
    for v in me.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    np.savez(HERE/f'work/{n}_w.npz',W=W,g=np.array([g.name for g in o.vertex_groups]));print('DUMP',n,a.shape,q.shape,(a.min(0)*1.5).round(3),(a.max(0)*1.5).round(3),'components',len(np.unique(loose(me))))
P=lambda t:next(o for o in D.objects if o.name.startswith(t) and o.parent==rig)
dump(P('Hayt | coat skirt'),'skirt');dump(P('Hayt | coat hem edge'),'hem');dump(P('Hayt | trousers'),'trousers');dump(P('Hayt | boot sole 1'),'soleL');dump(P('Hayt | boot sole -1'),'soleR');dump(P('Hayt | boot 1'),'bootL');dump(P('Hayt | boot -1'),'bootR')
for _ in range(3):D.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'work/light.blend'),compress=False,copy=True);print('DONE',round(time.time()-T0,1))
