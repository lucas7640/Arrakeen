sky=group('70 | Dusk - one sun and two moons')
def direction(a,e):
 a=radians(a);e=radians(e);return Vector((cos(a)*cos(e),sin(a)*cos(e),sin(e)))
sun=D.objects['Sun | late afternoon']
for c in list(sun.users_collection):c.objects.unlink(sun)
sky.objects.link(sun)
sun.data.energy=6.3;sun.data.angle=.036;sun.data.color=(1,.471,.213)
sun.rotation_euler=(-direction(-23,3)).to_track_quat('-Z','Y').to_euler()
D.objects['Light'].hide_render=True
w=D.worlds.new('Dusk | rose horizon');w.use_nodes=True;s.world=w
nt=w.node_tree;N=nt.nodes.new;L=nt.links.new
def op(kind,A,B=None):
 n=N('ShaderNodeMath');n.operation=kind
 for j,v in enumerate([A,B]):
  if v==None:continue
  if isinstance(v,(float,int)):n.inputs[j].default_value=v
  else:L(v,n.inputs[j])
 return n.outputs[0]
tex=N('ShaderNodeTexCoord');vec=N('ShaderNodeVectorMath');vec.operation='SCALE';vec.inputs['Scale'].default_value=-1;L(tex.outputs['Normal'],vec.inputs[0]);V=vec.outputs[0]
def dot(p):
 n=N('ShaderNodeVectorMath');n.operation='DOT_PRODUCT';n.inputs[1].default_value=p;L(V,n.inputs[0]);return n.outputs[1]
def mix(A,B,t,mode='MIX'):
 m=N('ShaderNodeMixRGB');m.blend_type=mode;L(t,m.inputs[0])
 for j,v in enumerate([A,B]):
  if isinstance(v,tuple):m.inputs[j+1].default_value=(*v,1)
  else:L(v,m.inputs[j+1])
 return m.outputs[0]
ramp=N('ShaderNodeValToRGB');cr=ramp.color_ramp
cr.elements[0].color=(2.25,.686,.24,1);cr.elements[1].color=(.032,.054,.154,1)
for z,c in [(.075,(1.46,.354,.214)),(.22,(.474,.154,.266)),(.48,(.119,.123,.294))]:cr.elements.new(z).color=(*c,1)
L(dot((0,0,1)),ramp.inputs[0]);bg=ramp.outputs[0]
for name,a,e,rad in [('Sun',-23,3,1.95),('Moon I',145,60,4.2),('Moon II',169,60,2.62)]:
 axis=direction(a,e);d=dot(axis);d.node.label=name
 if e==3:
  bg=mix(bg,(5,1.7,.284),op('POWER',op('MAXIMUM',d,0),113),'ADD');color=(21,11,3.4)
 else:
  tex=N('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=54;tex.inputs['Detail'].default_value=5;L(V,tex.inputs[0])
  color=mix((.183,.116,.135),(1.92,1.331,.879) if a==145 else (1.32,1.31,1.65),tex.outputs[0])
  color=mix(color,(.11,.092,.142),op('MULTIPLY',op('GREATER_THAN',dot(direction(a+rad*1.68,e+.48*rad)),cos(radians(rad*1.1))),.59))
 bg=mix(bg,color,op('GREATER_THAN',d,cos(radians(rad))))
 w[name+' azimuth elevation']=[a,e]
bg=mix((.36,.317,.398),bg,N('ShaderNodeLightPath').outputs[0]);L(bg,nt.nodes['Background'].inputs[0])
for m in D.materials:
 if not m.node_tree:continue
 for n in m.node_tree.nodes:
  if n.type=='MAP_RANGE':n.inputs[2].default_value=560;n.inputs[4].default_value=.4
  if n.type=='EMISSION' and m.name.startswith(('City |','Erg |','ARRAKIS','Ridge |')):n.inputs[0].default_value=(.603,.199,.105,1)
s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_x=1152;s.render.resolution_y=648;s.cycles.samples=16

