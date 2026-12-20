import bpy, math
from mathutils import Matrix,Vector
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene;D=bpy.data
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=True
s.render.resolution_x=800;s.render.resolution_y=450;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
cam=s.camera;M=cam.matrix_world.copy()
def obj(data):
 o=D.objects.new('Review only',data);s.collection.objects.link(o);return o
preview=obj(D.cameras.new('Review'));preview.data.clip_end=500
sun=obj(D.lights.new('Review','SUN'));sun.rotation_euler=(.84,-.35,-.65);sun.data.energy=4;sun.data.angle=.09;sun.data.color=(1,.8,.58)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.58,.67,.82,1)
def render(name):
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
render('Pilot')
s.camera=preview;preview.data.lens=28
preview.matrix_world=M@Matrix.Rotation(math.radians(65),4,'Y');render('Glance')
def look(p,t,lens):
 preview.data.lens=lens;preview.matrix_world=Matrix.Translation(Vector(p))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
look(M@Vector((4,3.8,-5)),M@Vector((0,0,.55)),42);render('Exterior')
look((-77,-163,85),(0,-68,0),31);render('Relief')
