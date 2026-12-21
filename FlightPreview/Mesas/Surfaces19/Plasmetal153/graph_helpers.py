# Blender 5.3.1   |   Static surface library   |   world metres
import bpy,math
from math import *
D=bpy.data
def graph(t):
 global tree,depth
 tree=t;depth={}
def feed(n,key,s):
 if isinstance(s,bpy.types.NodeSocket):tree.links.new(s,n.inputs[key])
 else:n.inputs[key].default_value=s
def nd(typ,label='',**props):
 n=tree.nodes.new(typ)
 n.label=label
 for k,v in props.items():setattr(n,k,v)
 return n
def group(name,inputs,outputs):
 g=D.node_groups.new(name,'ShaderNodeTree')
 for io,items in [('INPUT',inputs),('OUTPUT',outputs)]:
  for k,v in items.items():
   sock=g.interface.new_socket(name=k,in_out=io,socket_type='NodeSocket'+('Vector' if v=='v' else 'Color' if v=='c' else 'Float'))
   if not isinstance(v,str):
    sock.default_value=v
    if k!='Ground height (m)':sock.min_value=0;sock.max_value=1 if k not in ['Pattern size (m)'] else 10
 graph(g)
 src=nd('NodeGroupInput');dest=nd('NodeGroupOutput')
 return g,src.outputs,dest
def arrange():
 levels={}
 def step(n):
  if n not in levels:levels[n]=1+max([step(l.from_node) for i in n.inputs for l in i.links] or [-1])
  return levels[n]
 y={}
 for n in tree.nodes:
  x=step(n);n.location=(x*252,y.get(x,0))
  n.width=198
  y[x]=n.location.y-(640 if n.type in ('BSDF_PRINCIPLED','GROUP','TEX_NOISE','TEX_VORONOI') else 355)
def fun(op,*args,name=''):
 n=nd('ShaderNodeMath',name,operation=op)
 for i,v in enumerate(args):feed(n,i,v)
 return n.outputs[0]
def mul(a,b,*ys):
 k=fun('MULTIPLY',a,b)
 for y in ys:k=fun('MULTIPLY',k,y)
 return k
def add(a,b,*ys):
 k=fun('ADD',a,b)
 for y in ys:k=fun('ADD',k,y)
 return k
def one(v):return fun('SUBTRACT',1.,v)
def lerp(k,l,h):return add(l,mul(k,fun('SUBTRACT',h,l)))
def vop(op,p,t):
 n=nd('ShaderNodeVectorMath',operation=op)
 feed(n,0,p);feed(n,'Scale' if op=='SCALE' else 1,t)
 return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
def mix(k,a,b,name=''):
 n=nd('ShaderNodeMixRGB',name)
 for i,v in enumerate([k,a,b]):
  if isinstance(v,tuple) and len(v)==3:v=(*v,1)
  feed(n,i,v)
 return n.outputs[0]
def ramp(x,l,h,a=0,b=1,name=''):
 n=nd('ShaderNodeMapRange',name,clamp=True,interpolation_type='SMOOTHSTEP')
 for i,v in enumerate([x,l,h,a,b]):feed(n,i,v)
 return n.outputs[0]
def noise(p,scale,d=4,r=.57,warp=.0,name=''):
 n=nd('ShaderNodeTexNoise',name)
 for i,v in [('Vector',p),('Scale',scale),('Detail',d),('Roughness',r),('Distortion',warp)]:feed(n,i,v)
 return n.outputs[0]
def call(g):
 n=nd('ShaderNodeGroup',g.name,node_tree=g)
 return n
def close(node,**kw):
 for k,v in kw.items():feed(node,k,v)
 arrange()
