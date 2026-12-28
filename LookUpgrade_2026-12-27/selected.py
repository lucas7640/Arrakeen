"""Selected Clasp shader passes for a disposable, unmodified 1.6.16b scene.
Run from Blender in memory. No camera, water, render or save operations.
"""
from pathlib import Path
import json
import bpy

D=bpy.data
M=D.materials
groups={}
def connect(t,x,i):
 if isinstance(x,bpy.types.NodeSocket):t.links.new(x,i)
 else:i.default_value=x
def node(t,kind,name,x,y):
 n=t.nodes.new('ShaderNode'+kind);n.name=n.label=name;n.location=(x,y);return n
def build(key,kind,sliders):
 t=D.node_groups.new(tag+' | '+key,'ShaderNodeTree')
 groups[key]=t
 for name,ty,side in [('Original',kind,'INPUT'),('Result',kind,'OUTPUT')]:
  t.interface.new_socket(name=name,in_out=side,socket_type='NodeSocket'+ty)
 for name,val,low,hi in sliders:
  i=t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat')
  i.min_value=low;i.max_value=hi;i.default_value=val
 u=t.nodes.new('NodeGroupInput');u.location=(-1200,440)
 v=t.nodes.new('NodeGroupOutput');v.location=(1250,400)
 return t,u.outputs,v.inputs[0]
def wrap(t,where,settings={},default=None):
 T=where.node.id_data
 g=node(T,'Group',t.name,where.node.location[0]-310,where.node.location[1]+320)
 g.node_tree=t;g.width=235;g.use_custom_color=True;g.color=(.18,.33,.29)
 if where.is_linked:
  source=where.links[0].from_socket
  T.links.new(source,g.inputs['Original'])
 elif default=='normal':
  helper=node(T,'NewGeometry','Smooth surface normal',g.location[0]-180,g.location[1])
  T.links.new(helper.outputs['Normal'],g.inputs[0])
 else:g.inputs[0].default_value=where.default_value
 for k,v in settings.items():g.inputs[k].default_value=v
 T.links.new(g.outputs[0],where)
 meta.setdefault('sockets',[]).append([T.name,where.node.name,where.name,t.name,settings])
 return g
def bs(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mathop(t,op,a,b,x,y,label=''):
 n=node(t,'Math',label or op,x,y);n.operation=op
 connect(t,a,n.inputs[0]);connect(t,b,n.inputs[1]);return n.outputs[0]
def mix(t,op,a,b,f,x,y,label):
 n=node(t,'MixRGB',label,x,y);n.blend_type=op
 for i,val in enumerate([f,a,b]):connect(t,val,n.inputs[i])
 return n.outputs[0]
def ramp(t,a,low,high,x,y,name,black=.27,white=.73):
 n=node(t,'ValToRGB',name,x,y)
 for e,col,pos in zip(n.color_ramp.elements,[low,high],[black,white]):
  e.position=pos;e.color=(*col,1)
 n.color_ramp.interpolation='EASE';connect(t,a,n.inputs[0]);return n.outputs[0]
def noise(t,loc,freq,depth,x,y,name):
 n=node(t,'TexNoise',name,x,y)
 for k,v in [('Scale',freq),('Detail',depth),('Roughness',.61),('Vector',loc)]:
  connect(t,v,n.inputs[k])
 return n.outputs['Fac']
def mats():
 for m in M:
  k=m.name;family=None
  if k in ('ARR19 • Dune sand','ARR19 • Sand | Date court','Pads | blown sand','Pads upper | blown sand','Basin | Packed silt'):family='sand'
  elif k.startswith('ARR19 • Plasmetal') or k in ('Basin | House • Iron','Basin | House • Aged bronze'):family='metal'
  elif k in ('ARR19 • Lime plaster','ARR19 • Bedded sandstone','163 | Worn limestone','Basin | House • Warm limestone','Basin | House • Sandstone','Basin | House • Pearl grey','Alia20 | Warm limestone','Alia20 | Sandstone'):family='stone'
  elif k.startswith(('Pads | ','Pads upper | ')):
   typ=k.split(' | ')[1]
   if typ in ['landing stone','pale sandstone','path sandstone','deck paving','weathered gray stone']:family='stone'
   elif typ in ['aged bronze','worn landing steel']:family='metal'
   elif typ=='green banner':family='cloth'
  elif k in ['Hayt | tan Guild cloth','Hayt | white Guild wool','Hayt | white Guild wool with gold hem bands']:family='cloth'
  if family and m.node_tree and any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes):yield m,family
def surface(v):
 # Object-space fields follow the animated world slide. No screen or absolute world projection.
 if v=='1.7':
  t,u,z=build('Mineral wash','Color',[('Amount',.53,0,1),('Frequency',.32,.002,12)])
  c=node(t,'TexCoord','Local stone',-1200,-90).outputs['Object']
  freq=u['Frequency']
  a=noise(t,c,freq,4,-775,150,'Deposits')
  b=noise(t,c,mathop(t,'MULTIPLY',freq,7.23,-965,-220),3,-775,-220,'Powder')
  d=noise(t,c,mathop(t,'MULTIPLY',freq,43.4,-965,-585),2,-775,-585,'Pits')
  q=mix(t,'MIX',mix(t,'MIX',a,b,.34,-505,90,'Layered dust'),d,.18,-305,55,'Speckle')
  wash=ramp(t,q,(.51,.46,.41),(1.34,1.30,1.23),-55,45,'Oxide to chalk',.315,.685)
  connect(t,mix(t,'MULTIPLY',u[0],wash,u['Amount'],635,350,'Keep substrate hue'),z)
  for m,fam in mats():
   if fam=='cloth':continue
   a,b={'sand':(.41,.021),'stone':(.56,.245),'metal':(.35,.62)}[fam]
   wrap(t,bs(m).inputs['Base Color'],{'Amount':a,'Frequency':b});meta.setdefault('materials',{})[m.name]=fam
  return
 if v=='1.9b':
  t,u,z=build('Dust and polished edges','Float',[('Dust spread',.32,0,.9),('Polish',.16,0,.7)])
  c=node(t,'TexCoord','Surface',-1160,-85).outputs['Object']
  a=noise(t,c,.87,5,-915,50,'Scoured patches')
  b=noise(t,c,9.6,2,-915,-320,'Powder grain')
  r=mathop(t,'SUBTRACT',mix(t,'MIX',a,b,.20,-650,15,'Dust'),.445,-430,65)
  n=node(t,'NewGeometry','Edge wear',-600,-300)
  edge=mathop(t,'MAXIMUM',mathop(t,'SUBTRACT',n.outputs['Pointiness'],.495,-395,-295),0,-205,-295)
  edge=mathop(t,'MINIMUM',mathop(t,'MULTIPLY',edge,8,-25,-290),1,160,-290)
  d=mathop(t,'MULTIPLY',r,u[1],5,95)
  p=mathop(t,'SUBTRACT',mathop(t,'ADD',u[0],d,275,180),mathop(t,'MULTIPLY',edge,u[2],385,-175),560,145,'Exposed edge')
  connect(t,mathop(t,'MINIMUM',mathop(t,'MAXIMUM',p,.085,760,145),.98,945,145),z)
  for m,fam in mats():
   if fam=='cloth':continue
   d,p={'metal':(.205,.043),'stone':(.38,.082),'sand':(.31,0)}[fam]
   wrap(t,bs(m).inputs['Roughness'],{'Dust spread':d,'Polish':p});meta.setdefault('materials',{})[m.name]=fam
  return
 if v=='1.917':
  m=M['163 | Windborne mineral dust'];T=m.node_tree
  target=T.nodes['Volume Scatter']
  t,u,z=build('Horizon dust','Float',[('Density gain',1.26,0,2.3),('Variation',.43,0,1)])
  t.interface.new_socket(name='Anchored position',in_out='INPUT',socket_type='NodeSocketVector')
  p=node(t,'VectorMath','Shallow layers',-900,-80);p.operation='MULTIPLY'
  connect(t,u['Anchored position'],p.inputs[0]);p.inputs[1].default_value=(1,1,3.5)
  field=noise(t,p.outputs[0],.0018,2.4,-630,-70,'Long drifts')
  r=mathop(t,'MULTIPLY',mathop(t,'SUBTRACT',field,.5,-405,-40),2,-209,-40)
  s=mathop(t,'ADD',mathop(t,'MULTIPLY',r,u[2],-10,-30),1,165,-30)
  connect(t,mathop(t,'MULTIPLY',s,mathop(t,'MULTIPLY',u[0],u[1],175,365),595,345),z)
  g=wrap(t,target.inputs['Density'])
  T.links.new(T.nodes['Separate XYZ'].inputs[0].links[0].from_socket,g.inputs['Anchored position'])
  meta['controls']=[m.name+' > '+t.name]
  return
 raise ValueError(v)


def apply_passes():
    global tag, meta
    selected = json.loads(Path(__file__).with_name("materials.json").read_text("utf8"))
    if {m.name: family for m, family in mats() if family != "cloth"} != selected:
        raise ValueError("Expected the Clasp stone, metal and sand materials")
    if any(g.name.startswith(("1.7 | ", "1.9b | ", "1.917 | ")) for g in D.node_groups):
        raise ValueError("Start from a fresh Clasp copy")
    dust = M["163 | Windborne mineral dust"].node_tree
    assert dust.nodes["Separate XYZ"].inputs[0].is_linked
    assert dust.nodes["Volume Scatter"].inputs["Density"].is_linked
    for tag in ("1.7", "1.9b", "1.917"):
        meta = {}
        surface(tag)
        if tag != "1.917":
            assert meta["materials"] == selected
        print(tag, len(meta["sockets"]), "material connections")


if __name__ == "__main__":
    apply_passes()
