import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
import sys
from mathutils import Vector,Matrix
sys.path.insert(0,str(out))
import baseline
baseline.check()
out=out/'Review'
# Diagnostic camera belongs to an unsaved duplicate scene only.
src=s;s=src.copy();cam=bpy.data.objects.new('Inspection',bpy.data.cameras.new('Inspection'));s.collection.objects.link(cam);s.camera=cam
def view(name,p,target,lens):
 cam.matrix_world=Matrix.Translation(Vector(p))@(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 cam.data.lens=lens;cam.data.clip_end=600
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(scene=s.name,write_still=True)
view('Arrival_Court',(0,51,10),(-2,60,8.19),37)
view('City_Overview',(-15,32,30),(5,87,12),40)
s.frame_set(157)
M=s.objects['L1 | Formation'].matrix_world.copy()
view('Rear_Quarter',M@Vector((5,3.2,7.9)),M@Vector((0,0,1.2)),43)
view('Ground_View',M@Vector((1.8,-5.9,-4)),M@Vector((0,0,.82)),31)

