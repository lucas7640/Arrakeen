from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
for name in ['Anchor | Customs north','Anchor | Freight plaza']:
 o=D.objects.get(name)
 if o:print(name,unit(o.matrix_world.translation))
for o in s.objects:
 if o.name.startswith(('Perimeter services','Inland traders')):print(o.name,len(o.data.vertices))
for i in [4040,4110,4200,4280]:
 s.frame_set(i);print(i,unit(s.camera.matrix_world.translation),s.camera.matrix_world.to_quaternion()@Vector((0,0,-1)))

