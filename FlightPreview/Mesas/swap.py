from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).name=='Arrakis_Port_Landing_v2.blend'
dest=out/'Arrakis_Near_Berth.blend'
assert not dest.exists()
root=D.objects['Meridian | Landing controls']
parked=[o for o in D.collections['53 | Guild carriers'].objects if o.name.startswith('Guild | 0 |')]
assert len(parked)>3
for o in parked:o.location.x+=1010/U
root.location.x-=1010/U
ad=root.animation_data;fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves[0]
for k in fc.keyframe_points:
 if 1<k.co.x<7200:k.co.x+=132
fc.update()
for m in s.timeline_markers:
 if m.name in ['Transport descent','Berth in view','Touchdown']:m.frame+=132
for o in D.collections['98 | Landing feet'].objects:
 if o.name.endswith('Graphite'):o.data.materials[0]=D.materials['Palette | 05 Sun gold']
 if o.name.endswith('gray'):o.data.materials[0]=D.materials['Basin | Ivory']
s.frame_set(1)
t=D.texts['START HERE.txt'];t.from_string(t.as_string().replace('6510','6642').replace('6684','6816'))
print('Parked ship parts',len(parked))
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=True,compress=True)
