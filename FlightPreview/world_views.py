import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
import sys
sys.path.insert(0,str(out))
import layout
from mathutils import Matrix,Vector
out=out/'World'
layout.verify()
def render(n):
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(scene=s.name,write_still=True)
for f in [1,80,159,203,225,240,288]:
 s.frame_set(f);render(f'World_{f:03}')
s.frame_set(1)
# Separate unsaved illustration scene.
s=s.copy();bpy.context.window.scene=s
cam=bpy.data.objects.new('Survey',bpy.data.cameras.new('Survey'));s.collection.objects.link(cam);s.camera=cam
cam.data.clip_end=1300
for m in bpy.data.materials:
 if m.node_tree:
  for n in m.node_tree.nodes:
   if n.type=='MAP_RANGE':n.inputs[4].default_value=0
s.render.film_transparent=True
s.render.resolution_x=1200;s.render.resolution_y=900
def view(p,target,scale):
 cam.matrix_world=Matrix.Translation(Vector(p))@(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 cam.data.type='ORTHO';cam.data.ortho_scale=scale
view((-59,-162,194),(4,68,0),275);render('Basin')
s.render.resolution_x=1300;s.render.resolution_y=1300
line=bpy.data.curves.new('Track','CURVE');line.dimensions='3D';line.bevel_depth=1.12
sp=line.splines.new('POLY');sp.points.add(287)
for j,q in enumerate(sp.points):
 s.frame_set(j+1);p=s.camera if False else s.objects['Flight | Airframe motion'];q.co=(*p.matrix_world.translation[:2],45,1)
m=bpy.data.materials.new('Route');m.use_nodes=True;nt=m.node_tree;em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.015,.56,.94,1);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0]);line.materials.append(m)
o=bpy.data.objects.new('Pilot route',line);s.collection.objects.link(o)
cam.matrix_world=Matrix.Translation(Vector((5,87,450)));cam.data.ortho_scale=553
render('Plan')
