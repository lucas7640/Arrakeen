from pathlib import Path
exec((Path(__file__).parent/'identity.py').read_text(encoding='utf-8-sig'))
bpy.ops.file.report_missing_files()
for p in (out/'Color').glob('*.png'):
 im=D.images.load(str(p));assert min(im.size)>0 and im.pixels[30]>=0;D.images.remove(im)
print('Checked PNGs',len(list((out/'Color').glob('*.png'))))
scratch=D.scenes.new("check");st=scratch.sequence_editor_create().strips.new_movie('movie',str(out/'Color/Pilot.mp4'),1,1);print('Movie',st.frame_duration,st.fps,st.elements[0].orig_width,st.elements[0].orig_height)
from bpy_extras.object_utils import world_to_camera_view as uv
dg=bpy.context.evaluated_depsgraph_get()
for f in range(5800,7201,100):
 s.frame_set(f)
 def view(x,y,z):
  return tuple(round(v,3) for v in uv(s,s.camera,Vector(pos(x,y,z)))[:2])
 print(f,tuple(round(z) for z in unit(s.camera.matrix_world.translation)),*[view(x,y,h) for x,y in [(5260,1070),(4250,2240)] for h in [62,370]])

