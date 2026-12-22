def start(tree):
 global nt
 nt=tree
def node(kind,name=''):
 n=nt.nodes.new('ShaderNode'+kind)
 if name:n.label=name
 return n
def connect(n,i,v):
 if hasattr(v,'node'):nt.links.new(v,n.inputs[i])
 elif v is not None:n.inputs[i].default_value=v[:3] if isinstance(v,tuple) and len(v)==4 and n.inputs[i].type=='VECTOR' else v
 return n
def wire(n,*args):
 for i,v in enumerate(args):connect(n,i,v)
 return n.outputs[0]
def op(o,*args):
 n=node('Math');n.operation=o
 return wire(n,*args)
def mul(a,b):return op('MULTIPLY',a,b)
def add(a,b):return op('ADD',a,b)
def inv(a):return op('SUBTRACT',1,a)
def vec(o,a,b):
 n=node('VectorMath');n.operation=o
 return wire(n,a,b)
def dot(a,b):
 n=node('VectorMath');n.operation='DOT_PRODUCT';wire(n,a,b)
 return n.outputs['Value']
def mix(f,a,b,kind='MIX',label=''):
 n=node('MixRGB',label);n.blend_type=kind
 return wire(n,f,a,b)
def rem(a,x,y,l=0,h=1,label=''):
 n=node('MapRange',label);n.clamp=True
 return wire(n,a,x,y,l,h)
def noise(v,sc,d=4,r=.56,dist=0,label='',ridged=False):
 n=node('TexNoise',label)
 if ridged:n.noise_type='RIDGED_MULTIFRACTAL'
 for k,val in [('Vector',v),('Scale',sc),('Detail',d),('Roughness',r),('Distortion',dist)]:
  if k in n.inputs:connect(n,k,val)
 return n.outputs['Fac']
def ramp(v,knots,label=''):
 n=node('ValToRGB',label);t=n.color_ramp; t.interpolation='LINEAR'
 t.elements.remove(t.elements[1])
 for i,(p,c) in enumerate(knots):
  a=t.elements.new(p) if i else t.elements[0];a.position=p;a.color=(*c,1)
 connect(n,0,v)
 return n.outputs[0]
def bump(h,amt,d,norm=None,name=''):
 n=node('Bump',name)
 for k,v in [('Height',h),('Strength',amt),('Distance',d),('Normal',norm)]:connect(n,k,v)
 return n.outputs[0]
def color(v):return (*v,1)
def arrange():
 # Place edited trees in dependency order, one column per layer.
 slots={};visited={}
 def place(n,depth):
  if depth>65 or visited.get(n,-1)>=depth:return
  visited[n]=depth
  for a in n.inputs:
   for link in a.links:place(link.from_node,depth+1)
 for n in nt.nodes:
  if n.type.startswith('OUTPUT_'):place(n,0)
 for n in nt.nodes:
  d=visited.get(n,0);x=-d*274;y=slots.get(d,0)
  n.location=(x,y);n.width=235 if n.type in ('VALTORGB','GROUP','BSDF_PRINCIPLED') else 194
  slots[d]=y-(870 if n.type=='BSDF_PRINCIPLED' else max(240,145+len(n.inputs)*26))
