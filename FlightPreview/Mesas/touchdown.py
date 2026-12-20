from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).name=='Arrakis_Near_Berth.blend'
dest=out/'Arrakis_Port_Touchdown.blend';assert not dest.exists()
root=D.objects['Meridian | Landing controls']
ad=root.animation_data;fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves[0]
for k in fc.keyframe_points:
 if 1<k.co.x<7200:k.co.x-=24
fc.update()
for m in s.timeline_markers:
 if m.name in ['Transport descent','Berth in view','Touchdown']:m.frame-=24
c=group('99 | Optional pad lights',D.collections['91 | Port quarter and landing'])
m=mat('Pad confirmation',(.96,.32,.06),3.5)
bs=m.node_tree.nodes['Principled BSDF']
for f,col in [(6791,(.96,.32,.06,1)),(6792,(.04,.93,1,1))]:
 for key in ['Emission Color','Base Color']:
  p=bs.inputs[key];p.default_value=col;p.keyframe_insert('default_value',frame=f)
b=Batch(c,'Foot outlines')
for x in [-76,76]:
 for y in [-147,147]:
  a=root.rotation_euler.z
  b.tor(m,4250+x*cos(a)-y*sin(a),1070+x*sin(a)+y*cos(a),1.767,35,3.5,48)
b.flush()
s.frame_set(1)
t=D.texts['START HERE.txt'];t.from_string(t.as_string().replace('6642','6618').replace('6816','6792')+'99 controls the optional four pad lights. Color changes on frame 6792 are manually timed. Retiming the landing also requires retiming this material.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=True,compress=True)
