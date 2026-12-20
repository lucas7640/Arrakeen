import bpy,random,math
from math import sin,cos,pi,tau,radians
from mathutils import Vector
from pathlib import Path
D=bpy.data;s=bpy.context.scene;out=Path(__file__).parent
assert Path(D.filepath).name=='Source.blend' and len(s.objects)==431
for lib in D.libraries:
 lib.filepath=str(Path(bpy.app.binary_path).parent/'5.3/datafiles/assets/nodes/geometry_nodes_essentials.blend')
 assert Path(lib.filepath).exists()
def group(name):
 c=D.collections.new(name);s.collection.children.link(c);return c
shot=group('Flight | 12s desert approach');land=group('Approach | Ridge and sand')
def obj(c,name,data=None):
 o=D.objects.new(name,data);c.objects.link(o);return o
path=obj(shot,'Flight | Airframe motion')
rig=D.objects['Kestrel | Camera follower'];rig.constraints[0].target=path
cam=obj(shot,'Flight | Pilot glance',s.camera.data.copy());cam.parent=path;s.camera=cam
cam.data.clip_start=.035;cam.data.clip_end=600
s.frame_start=1;s.frame_end=288;s.render.fps=24
for name,f in [('Far Desert',1),('Look left',124),('Near Desert',169),('Eyes forward',203),('Shield Wall',270)]:s.timeline_markers.new(name,frame=f)
hinges=[o for o in s.objects if 'Hinge' in o.name]
assert len(hinges)==18
def ease(t):
 t=min(max(t,0),1);return t*t*t*(10+t*(-15+6*t))
for f in range(1,289):
 t=(f-1)/287;phase=t*tau;beat=tau*2.35*(f-1)/24
 x=6*cos(phase);y=-136+147*t;z=10.8-5.8*ease(t/.72)+21*ease((t-.70)/.33)+.027*sin(beat)
 path.location=(x,y,z);path.rotation_euler=(radians(84+2*sin(phase)+19*ease((t-.68)/.19)-17*ease((t-.86)/.15)),radians(6*cos(phase)),math.atan2(6*tau*sin(phase),147))
 for key in ['location','rotation_euler']:path.keyframe_insert(key,frame=f)
 g=ease((f-124)/23)-ease((f-180)/23)
 cam.rotation_euler=(radians(1.6*g),radians(65*g),0);cam.rotation_euler.z=radians(-2*g)
 cam.keyframe_insert('rotation_euler',frame=f)
 cam.data.lens=37-9*g;cam.data.keyframe_insert('lens',frame=f)
 for h in hinges:
  a=-1 if 'Port' in h.name else 1;j=int(h.name[-1])-1
  offset=1.1 if h.name.startswith('L1') else 2.7 if h.name.startswith('L2') else 0
  angle=beat+offset-j*.36
  h.rotation_euler=(.105*cos(angle),0,a*(.115-.069*j+.39*sin(angle)))
  h.keyframe_insert('rotation_euler',frame=f)
 for j in [1,2]:
  r=D.objects[f'L{j} | Formation'];r.location.y=[0,-.23,1.46][j]+.12*sin(phase*2+j)+.035*sin(beat+j)
  r.keyframe_insert('location',index=1,frame=f)
s.frame_set(1)
exec((out/'airframe.py').read_text(encoding='utf-8-sig'))
# Warm relief with distance haze
def surface(name,lo,hi,scale):
 m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=(*hi,1)
 nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
 p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.89
 tex=N('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=5
 L(N('ShaderNodeNewGeometry').outputs['Position'],tex.inputs[0])
 ramp=N('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.21;ramp.color_ramp.elements[1].position=.79
 for e,color in zip(ramp.color_ramp.elements,(lo,hi)):e.color=(*color,1)
 L(tex.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],p.inputs[0])
 mix=N('ShaderNodeMixShader');fog=N('ShaderNodeEmission');fog.inputs[0].default_value=(1.47,.98,.57,1)
 depth=N('ShaderNodeMapRange');depth.inputs[2].default_value=195;depth.inputs[4].default_value=.84
 L(N('ShaderNodeCameraData').outputs['View Distance'],depth.inputs[0]);L(depth.outputs[0],mix.inputs[0]);L(p.outputs[0],mix.inputs[1]);L(fog.outputs[0],mix.inputs[2]);L(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
 return m
sand=surface('Erg | windblown gold',(.45,.215,.088),(.92,.65,.34),.38)
stone=surface('Ridge | ironstone',(.073,.027,.018),(.45,.22,.115),.83)
for o in list(s.objects):
 if o.name in ['Near Desert','Far Desert','Shield Wall','Sphere'] or 'Barchan' in o.name or 'Dike |' in o.name:
  o.data.materials.clear();o.data.materials.append(stone if 'Dike' in o.name or o.name in ['Shield Wall','Sphere'] else sand)
D.objects['Far Desert'].modifiers[0].strength=5
D.objects['Dike | Spire 01'].location.x=-10
D.objects['Sphere'].hide_render=True
D.objects['Sphere'].hide_set(True)
for label in ['Near Desert','Far Desert']:
 o=D.objects[label];vg=o.vertex_groups.new(name='Soft margins')
 for vtx in o.data.vertices:
  vg.add([vtx.index],ease((50-max(abs(vtx.co.x),abs(vtx.co.y)))/6),'REPLACE')
 o.modifiers[0].vertex_group=vg.name
# Keep the canopy clear for the animated camera
nt=D.materials['Kestrel | Clear panels'].node_tree
nt.links.new(next(n for n in nt.nodes if n.type=='BSDF_TRANSPARENT').outputs[0],nt.nodes['Material Output'].inputs[0])
for i in (1,2):
 parent=D.objects[f'L{i} | Formation']
 for name,pos,size,mat in [('Helmet',(0,.018,-.004),(.104,.13,.11),'Graphite'),('Visor',(0,.022,-.072),(.112,.065,.079),'Brushed brass'),('Suit',(0,-.205,.023),(.19,.151,.125),'Graphite')]:
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2)
  o=bpy.context.object;o.name=f'L{i} | '+name
  for col in list(o.users_collection):col.objects.unlink(o)
  parent.users_collection[0].objects.link(o);o.parent=parent;o.location=pos;o.scale=size;o.data.materials.append(D.materials['Kestrel | '+mat])

def model(name,v,f,m):
 data=D.meshes.new(name);data.from_pydata(v,[],f);data.update();data.materials.append(m);return obj(land,name,data)
model('Desert | horizon',[(-450,-450,-.04),(450,-450,-.04),(450,450,-.04),(-450,450,-.04)],[(0,1,2,3)],sand)
rng=random.Random(301)
v=[];faces=[]
for j in range(-100,101):
 x=j*1.16;y=29+1.1*sin(x*.19)+rng.uniform(-.7,.7)
 peak=11+8*math.exp(-((x+8)/4)**2)+6*math.exp(-((x-17)/5)**2)+3*sin(x*.34)+1.5*sin(x*.8)
 h=max(20.7,peak+11+rng.uniform(-1.6,1.6)) if abs(x)<42 else 3+peak*.72
 for side in range(2):
  H=h if not side else h*rng.uniform(.19,.72)
  X=x+side*.64;Y=y-side*2.7;R=rng.uniform(1.3,2.3)
  n=9;start=len(v)
  for k,(z,r) in enumerate([(-3,2.8),(.17*H,1.47),(.64*H,.97),(.91*H,.78),(H,.43)]):
   for i in range(n):
    a=tau*i/n;w=R*r*rng.uniform(.81,1.16)
    v.append((X+w*cos(a)+.04*z,Y+w*sin(a)+.06*z,z+rng.uniform(-.68,.68)))
    q=start+k*n+i;b=start+k*n+(i+1)%n
    if k:faces.extend([(q-n,b-n,b),(q-n,b,q)])
  faces.append(tuple(range(start+4*n,start+5*n)))
model('Shield Wall | volcanic buttresses',v,faces,stone)
sun=obj(shot,'Sun | late afternoon',D.lights.new('Raking sun','SUN'));sun.data.energy=6;sun.data.color=(1,.77,.51);sun.data.angle=.075
sun.rotation_euler=Vector((.85,.31,-.46)).to_track_quat('-Z','Y').to_euler()
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.47,.53,.68,1)
nt=s.world.node_tree;N=nt.nodes.new;L=nt.links.new
r=N('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(2.25,1.55,.94,1);r.color_ramp.elements[1].color=(.28,.46,.72,1);r.color_ramp.elements[1].position=.55
sep=N('ShaderNodeSeparateXYZ');L(N('ShaderNodeTexCoord').outputs['Normal'],sep.inputs[0]);mult=N('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=-1
L(sep.outputs[2],mult.inputs[0]);L(mult.outputs[0],r.inputs[0]);L(r.outputs[0],nt.nodes['Background'].inputs[0])
mix=N('ShaderNodeMixRGB');mix.inputs[1].default_value=(.26,.33,.46,1);L(N('ShaderNodeLightPath').outputs[0],mix.inputs[0]);L(r.outputs[0],mix.inputs[2]);L(mix.outputs[0],nt.nodes['Background'].inputs[0])
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.max_bounces=2;s.cycles.use_denoising=True
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.filepath='//frames/'
s.view_settings.look='AgX - Medium High Contrast'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arrakis_Flight.blend'),relative_remap=False)
