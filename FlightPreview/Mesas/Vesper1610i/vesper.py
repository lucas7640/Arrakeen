from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

s.frame_set(4318)
root=D.objects['167 | Alia, ceremony']
hero=D.objects['167 | Cityward']
asset=P.parent/'Cast161'/'Alia_stillsuit_161_groom05.blend'
assert asset.is_file()
def old(n):return D.objects['Alia, ceremony | '+n]
def eyes(o):
 p=np.array([list(v.co) for v in o.data.vertices])
 x=(p[:,0].max()+p[:,0].min())/2
 a,b=[(q.max(0)+q.min(0))/2 for q in [p[p[:,0]>x],p[p[:,0]<=x]]]
 return Vector((a+b)/2),atan2((a-b)[1],(a-b)[0])
with D.libraries.load(str(asset),link=False) as (a,b):
 b.collections=['Alia, desert suit']
outfit=b.collections[0]
assert outfit
outfit.name='Vesper | 161 stillsuit • alternate wardrobe'
# Preserve the complete new model as an unlinked collection. Its sources have no render cost.
outfit.use_fake_user=True
parts={o.name.split(' | ')[-1]:o for o in outfit.objects}
a,ya=eyes(old('eyes'));b,yb=eyes(parts['eyes'])
fit=Matrix.Translation(a)@Matrix.Rotation(ya-yb,4,'Z')@Matrix.Translation(-b)
print('Fit metres',list(fit.translation*U),degrees(ya-yb),flush=True)
names=['head','eyes','teeth','scalp','brow hairs','lash hairs','guides']+[k for k in parts if k.startswith('hair')]
assert len(names)==12,names
active={}
for k in names:
 o=parts[k].copy()
 o.name='Vesper | '+k
 o.parent=D.objects['167 | Crowd'] if k=='eyes' else hero
 o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=fit@parts[k].matrix_basis
 root.users_collection[0].objects.link(o)
 active[k]=o
 if k in ('guides','scalp'):o.hide_render=True;o.hide_set(True)
 print('Hero',k,o.type,o.hide_render,flush=True)
for k in names:
 o=active[k]
 if o.type=='CURVES' and o.data.surface:
  o.data=o.data.copy();o.data.surface=active['scalp']
md=active['hair'].modifiers['Groom'];ng=md.node_group=md.node_group.copy()
ng.name='Vesper | ceremony strand groom'
garments=iter([old('high neck'),old('ceremony gown')])
for node in list(ng.nodes):
 if node.bl_idname=='GeometryNodeObjectInfo':
  ref=node.inputs['Object']
  if ref.default_value==parts['head']:ref.default_value=active['head']
  else:
   g=next(garments,None)
   if g:ref.default_value=g
   else:ng.nodes.remove(node)
# Animate the free sections only. A single displacement field drives fine hairs and the guide curves.
wind=D.node_groups.new('Vesper | anchored ends','GeometryNodeTree')
for d in ('INPUT','OUTPUT'):wind.interface.new_socket(name='Geometry',in_out=d,socket_type='NodeSocketGeometry')
def N(kind,x,y):
 v=wind.nodes.new(kind);v.location=x,y;return v
L=wind.links.new
ip=N('NodeGroupInput',-100,480);op=N('NodeGroupOutput',540,480)
st=N('GeometryNodeSetPosition',300,480);L(ip.outputs[0],st.inputs[0]);L(st.outputs[0],op.inputs[0])
xyz=N('ShaderNodeSeparateXYZ',-1040,-120);L(N('GeometryNodeInputPosition',-1250,-120).outputs[0],xyz.inputs[0])
w=N('ShaderNodeMapRange',-820,-125);w.interpolation_type='SMOOTHSTEP'
L(xyz.outputs[2],w.inputs[0]);w.inputs[1].default_value=1.594/U;w.inputs[2].default_value=1.305/U
axis=N('ShaderNodeCombineXYZ',-220,80)
tm=N('GeometryNodeInputSceneTime',-1350,210)
def mathnode(t,a,b,x,y):
 n=N('ShaderNodeMath',x,y);n.operation=t
 for i,z in enumerate((a,b)):
  if hasattr(z,'links'):L(z,n.inputs[i])
  else:n.inputs[i].default_value=z
 return n.outputs[0]
for i,(f,scale) in enumerate(((3.15,.011),(4.51,.004))):
 y=470-200*i
 z=mathnode('MULTIPLY',tm.outputs[0],f,-1120,y)
 z=mathnode('ADD',z,mathnode('MULTIPLY',xyz.outputs[2],9.,-850,y-40),-640,y)
 z=mathnode('SINE',z,0.,-455,y)
 L(mathnode('MULTIPLY',z,scale/U,-250,y+150),axis.inputs[i])
vm=N('ShaderNodeVectorMath',55,115);vm.operation='SCALE';L(axis.outputs[0],vm.inputs[0]);L(w.outputs[0],vm.inputs['Scale']);L(vm.outputs[0],st.inputs['Offset'])
for k,o in active.items():
 if k.startswith('hair') and k!='hair baby hairs':
  m=o.modifiers.new('Free ends','NODES');m.node_group=wind
  if k=='hair':o.modifiers.move(len(o.modifiers)-1,0)
for k in ('head','eyes','teeth','hair molded','brows','lashes'):
 bpy.data.objects.remove(old(k),do_unlink=True)
root['head and groom']=str(asset.name)
root['wardrobe']='Ceremony 160 body9, with the original 161 stillsuit retained in the alternate collection'
s.frame_set(4318)
print('hero imported',len(active),flush=True)
if 'save' in args:save('Arrakis_1_6_10i_Vesper')
