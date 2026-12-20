from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).name=='Arrakis_Port_Touchdown.blend'
dest=out/'Arrakis_Tower_Walkout.blend';assert not dest.exists()
import bmesh
o=D.objects['Oracle sanctuary | Red plaster']
bm=bmesh.new();bm.from_mesh(o.data)
block=[v for v in bm.verts if abs(abs(unit(v.co)[0]-1300)-550)<.01 and abs(abs(unit(v.co)[1]+4330)-451.5)<.01]
assert len(block)==8
bmesh.ops.delete(bm,geom=block,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update()
# Stretch the upper shaft only and set back the crown. Keep the lower storeys untouched.
for o in D.collections['44 | Alia - keep and preaching loggia'].objects:
 if o.type!='MESH':continue
 for v in o.data.vertices:
  x,y,z=unit(v.co)
  if z>240.1:
   f=min(1,(z-240)/151)
   t=1-.195*f
   v.co=pos(1300+(x-1300)*t,-4915+(y+4915)*t,z+201*f)
 o.data.update()
p=D.collections['40 | Imperial precinct']
hall=group('47 | Temple passage and north stair',p);deck=group('48 | Procession and speaking mark',p)
jade=D.materials['Palette | 03 Atreides racing green'];gilt=D.materials['Palette | 05 Sun gold'];pearl=D.materials['Palette | 08 Dove gray']
amber=D.materials['Basin | Amber lamps'];stone=D.materials['Basin | Ivory']
b=Batch(hall,'Sanctuary passage')
for side in [-1,1]:b.box(jade,1300+side*281,-4330,.41,538,903,92)
b.box(jade,1300,-4330,57,24,903,35.41)
b.box(pearl,1300,-4255.5,.41,24,754,31.99)
for k in range(178):
 b.box(stone,1300,-3807.3-.4*(k+.5),.41,19,.409,31.99*(k+1)/178)
b.flush()
b=Batch(deck,'Walk-out')
for side in [-1,1]:
 # inlaid edges and guide lights along the high gallery
 b.box(gilt,1300+side*6,-4590,32.4,.42,1423,.035)
 for i in range(38):
  y=-3896-i*35
  b.box(gilt,1300+side*11.43,y,32.4,.74,1.5,20)
  b.box(amber,1300+side*11.03,y,33,.16,.76,8)
 b.box(gilt,1300+side*11.48,-5250,32.4,.56,91,1.15)
 b.box(gilt,1300+side*7.5,-5341,32.4,.4,80,.03)
 for y in [-5303,-5360]:
  b.drum(gilt,1300+side*52,y,32.4,.9,4.1)
  b.drum(amber,1300+side*52,y,36.5,1.1,.65)
b.tor(gilt,1300,-5382.5,32.42,1.42,.19)
b.flush()
for name,x,y,z in [('Speak here - face south',1300,-5382.5,32.4),('North stair - start',1300,-3806,.41),('Passage - walk south',1300,-3890,32.4)]:
 mark=obj(deck,name);mark.location=pos(x,y,z);mark.empty_display_size=1
t=D.texts['START HERE.txt'];t.write('\nALIA\n44 is the tower. 47 is its temple passage and north stair. 48 has finish pieces and three location markers. The speaking mark is on the lower walk-out deck facing the court, not the high crown. Use the Outliner to select a marker, then Numpad . to frame it.\n')
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=True,compress=True)

