from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
import bmesh
dest=out/'Arrakis_Meridian_Axis.blend'
assert Path(D.filepath).name=='Arrakis_Meridian.blend' and not dest.exists()
total=0
for o in layer(131).objects:
 if not o.name.startswith('Inland roads'):continue
 bm=bmesh.new();bm.from_mesh(o.data)
 drop=[]
 for v in bm.verts:
  x,y,z=unit(v.co)
  if any(min(abs(dist((x,y),p)-r) for r in [28,30,37,36.63])<.01 for p in [(0,-7680),main[31]]) and min(abs(z-z0) for z0 in [-.07,.142,.15])<.001:drop.append(v)
 print(o.name,len(drop));total+=len(drop)
 if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
assert total==192,total
t=D.texts['START HERE.txt']
t.from_string('MERIDIAN AXIS | START HERE\n1 Blender unit = 1.5 m. Active pilot, frames 1 to 7200 at 24 fps. Try 4250 for the city, 6792 for touchdown.\n41 and 103 paired palace wings, 42 animated doors, 165 diagonal entrance. 163/164 provisional Alia study.\n114 and 131 roads without circles. 140 shops and apartments. 170 ventilation studies. 181 regular port, 153 freight, 95 transport.\nSave As before editing. Earlier notes below describe previous versions and may be obsolete.\n\n'+t.as_string())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
