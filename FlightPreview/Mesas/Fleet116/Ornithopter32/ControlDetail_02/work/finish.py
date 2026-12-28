from pathlib import Path
import bpy,bmesh,sys,os,json,math,hashlib,time
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as project
D=bpy.data;S=bpy.context.scene;P=Path(__file__).resolve().parent;R=P.parent
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def xyz(o,ev=False):
 if ev:o=o.evaluated_get(dg)
 m=np.array(o.matrix_basis if o.hide_viewport and not o.parent else o.matrix_world)
 v=np.empty(len(o.data.vertices)*3,dtype='f')
 o.data.vertices.foreach_get('co',v)
 return 1000*(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def get(name):return D.objects['C 167 | '+name]
def ispart(o):return not o.hide_render and ((o.name.startswith('C 167 | ') and not ('Recess' in o.name or 'Hex fastener' in o.name)) or o.name=='Socket collar' or o.name.startswith('32b | '))
def sideframe(g):
 sf='' if g==1 else '.001'
 v=xyz(get('Wrap'+sf+' (2.8)'))
 c=v.mean(0);up=np.linalg.svd(v-c,full_matrices=False)[2][0];up*=np.sign(up[2])
 y=norm(np.array([0,1,0])-up*up[1]);x=np.cross(y,up);x*=np.sign(x[0])*g
 return c,np.stack((x,y,up),axis=1),sf
def info(v):return ' '.join(str(x.round(2)) for x in ((v.min(0)+v.max(0))*.5, v.min(0),v.max(0)))
def tree(o,ev=True):
 v=xyz(o,ev)
 ob=o.evaluated_get(dg) if ev else o
 f=np.empty(len(ob.data.loop_triangles)*3,dtype=np.int32)
 ob.data.loop_triangles.foreach_get('vertices',f)
 return BVHTree.FromPolygons(v.tolist(),f.reshape(-1,3).tolist(),all_triangles=True)
def pixel(p):
 v=project(S,S.camera,Vector(p/1000))
 return np.array([v.x*960,(1-v.y)*540])
src=P.parents[1]/'FloatingBoltReview'/'Ornithopter_v32a.blend'
dest=R/'Ornithopter_v32c.blend'
assert Path(D.filepath).samefile(src) and hashlib.sha256(src.read_bytes()).hexdigest()=='560ec40c2259754e67ecbe77d1146714262d667233fdafbe27c692dfab8642f3'
assert not dest.exists() and not dest.is_symlink()
assert S.frame_current==1 and S.camera.name=="Paul's eye" and S.render.threads_mode=='AUTO'
def say(*args):print(*args,flush=True)
def stats():
 return dict(objects=len(D.objects),meshes=len(D.meshes),materials=len(D.materials),verts=sum(len(m.vertices) for m in D.meshes),faces=sum(len(m.polygons) for m in D.meshes),tris=sum(len(m.loop_triangles) for m in D.meshes))
base=stats()
X=np.array([1.,0.,0.]);Y=np.array([0.,1.,0.]);Z=np.array([0.,0.,1.])
V=lambda *v:np.array(v,dtype=float)
pi=np.pi
controls={}
class Mat:
 def __init__(self,name):
  self.m=m=D.materials.new('32c | '+name);self.t=m.node_tree;self.p=self.t.nodes.get('Principled BSDF')
  self.vec=self.node('TexCoord').outputs['Object']
 def node(self,n,**kw):
  q=self.t.nodes.new('ShaderNode'+n)
  for k,v in kw.items():setattr(q,k,v)
  return q
 def feed(self,s,v):
  if isinstance(v,bpy.types.NodeSocket):self.t.links.new(v,s)
  else:s.default_value=v
 def call(self,n,fields,out=0,**kw):
  q=self.node(n,**kw)
  for k,v in fields.items(): self.feed(q.inputs[k],v)
  return q.outputs[out]
 def math(self,op,a,b=0):return self.call('Math',{0:a,1:b},operation=op)
 def mul(self,a,b):return self.math('MULTIPLY',a,b)
 def add(self,a,b):return self.math('ADD',a,b)
 def noise(self,scale,detail=2.5,vec=None):
  return self.call('TexNoise',{'Vector':vec if vec is not None else self.vec,'Scale':scale,'Detail':detail,'Roughness':.57})
 def ramp(self,x,a,b,lo=0,hi=1):return self.call('MapRange',{0:x,1:a,2:b,3:lo,4:hi},interpolation_type='SMOOTHSTEP',clamp=True)
 def mix(self,f,a,b):return self.call('Mix',{0:f,6:a,7:b},2,data_type='RGBA')
 def put(self,k,v):self.feed(self.p.inputs[k],v)
 def dot(self,o,org,ax):
  # Coordinates fixed to the source material, expressed in millimetres.
  m=np.array(o.matrix_world)
  return self.add(self.call('VectorMath',{0:self.vec,1:(ax@m[:3,:3]*1000)},'Value',operation='DOT_PRODUCT'),float((m[:3,3]*1000-org)@ax))
 def finish(self):
  incoming={}
  for l in self.t.links:incoming.setdefault(l.to_node,[]).append(l.from_node)
  depths={}
  def layout(n,d):
   if d<=depths.get(n,-1):return
   depths[n]=d
   for v in incoming.get(n,[]):layout(v,d+1)
  layout(self.t.nodes.get('Material Output'),0)
  for d in range(max(depths.values())+1):
   nodes=[n for n in depths if depths[n]==d]
   for j,n in enumerate(nodes):n.location=(520-250*d,425*((len(nodes)-1)*.5-j));n.select=False
  return self.m
def dress(ob,mat):
 assert ispart(ob) and len(ob.material_slots)==1 and ob.data.users==1
 controls[ob.name]=[ob.material_slots[0].name,mat.name]
 ob.material_slots[0].material=mat


def finish(name,col,metal,rough,style='metal',key=None):
 t=Mat(name);m=t.m;m.diffuse_color=(*col,1);m.metallic=metal;m.roughness=rough
 tint=lambda k:tuple(k*x for x in col)+(1.,)
 tone=t.noise(84,3)
 variation=t.ramp(tone,.31,.69)
 leather=style=='hide'
 contrast=.21 if leather else .135
 color=t.mix(variation,tint(1-contrast),tint(1+contrast))
 r=t.ramp(tone,.32,.67,rough+.037,rough-.037)
 fine=t.noise(2050,1.6)
 bump=fine;depth=.000019
 detail=None
 if style in ('metal','casting'):
  # Fine, interrupted polish. The original radii catch the light.
  axis=t.call('VectorMath',{0:t.vec,1:(.16,1.55,1.95)},operation='MULTIPLY')
  wear=t.ramp(t.noise(705,1.8,axis),.638,.763,0,.21)
  color=t.mix(wear,color,tint(1.85));r=t.add(r,t.mul(wear,-.41))
  bump=t.add(fine,t.mul(wear,-1.38))
  if style=='casting':
   # Both casings use a common parting plane in local space, above the lamp.
   mm=t.call('VectorMath',{0:t.vec,1:(0.,1510.502,43.278)},'Value',operation='DOT_PRODUCT')
   d=t.math('ABSOLUTE',t.add(mm,-119.31))
   seam=t.ramp(d,.13,.405,1,0)
   lip=t.ramp(t.math('ABSOLUTE',t.add(d,-.435)),.046,.195,1,0)
   color=t.mix(t.mul(lip,.23),color,(.165,.158,.138,1))
   color=t.mix(seam,color,(.005,.006,.007,1))
   detail=(t.mul(seam,-1),.000255)
 elif leather:
  edge=t.call('TexVoronoi',{'Vector':t.vec,'Scale':1240},'Distance',feature='DISTANCE_TO_EDGE')
  grain=t.ramp(edge,.014,.217,1,0)
  bump=t.add(t.mul(fine,.62),t.mul(grain,-.26));depth=.000095
  color=t.mix(t.mul(grain,.24),color,tint(.33));r=t.add(r,t.mul(grain,.044))
  t.put('Sheen Weight',.092)
  u=t.call('SeparateXYZ',{0:t.vec.node.outputs['UV']},'X')
  d=t.math('ABSOLUTE',t.add(u,-40.66667/120))
  seam=t.ramp(d,.00087,.00455,1,0)
  color=t.mix(seam,color,tint(.17));detail=(t.mul(seam,-1),.00031)

 elif style in ('journal','ferrule'):
  # Only the existing shoulders. One shallow roll-off in the normal,
  # no displacement, repeat grooves, markings, or extra bands.
  uvw=t.vec.node.outputs['Generated']
  xy=t.call('VectorMath',{0:uvw,1:(1.,1.,0.)},operation='MULTIPLY')
  rad=t.call('VectorMath',{0:xy,1:(.5,.5,0.)},'Value',operation='DISTANCE')
  z=t.call('SeparateXYZ',{0:uvw},'Z')
  outer=rad
  if style=='journal':
   zz=t.call('SeparateXYZ',{0:t.vec},'Z')
   # Compensate for the taper of the two subdivided housings at their front faces.
   outer=t.add(rad,t.add(t.ramp(zz,.01,.02,0,.037),t.ramp(zz,.052,.070,0,.105-.037)))
  bevel=t.ramp(outer,.479,.501)
  top=t.ramp(z,.977,1.)
  edge=t.mul(top,bevel)
  gloss=t.mul(edge,.20)
  color=t.mix(gloss,color,(.62,.365,.166,1) if style=='ferrule' else (.169,.165,.143,1))
  r=t.add(r,t.mul(edge,-.064))
  if style=='ferrule':
   color=t.mix(t.ramp(rad,.418,.442,.66,0),color,tint(.12))

  detail=(t.mul(edge,-1),.00116)

 elif style=='ceramic':
  centers=xyz(key).reshape(-1,48,3).mean(1); up=norm(centers[-1]-centers[0])
  a=norm(X-up*up[0]);b=np.cross(up,a)
  p=t.dot(key,centers[-1],a);q=t.dot(key,centers[-1],b)
  rr=t.add(t.mul(p,p),t.mul(q,q))
  pad=t.ramp(rr,5.97**2,6.62**2,1,0)
  r=t.add(r,t.mul(pad,.088))
  color=t.mix(pad,color,tint(.87))
  bump=t.mul(fine,t.add(.42,pad));depth=.000052
  detail=(t.mul(pad,-1),.00018)
 t.put('Base Color',color);t.put('Roughness',r);t.put('Metallic',metal)
 normal=t.call('Bump',{'Strength':.52,'Distance':depth,'Height':bump})
 if detail:normal=t.call('Bump',{'Strength':.64,'Distance':detail[1],'Height':detail[0],'Normal':normal})
 t.put('Normal',normal)
 return t.finish()

casting=finish('Cast magnesium',(.046,.062,.064),.54,.386,'casting')
hide=finish('Oiled saddle leather',(.084,.039,.019),.015,.505,'hide')
thread=finish('Waxed linen',(.247,.144,.068),.0,.62,'thread')
bronze=finish('Polished bronze',(.366,.19,.071),.825,.338)
iron=finish('Satin gunmetal',(.042,.052,.055),.758,.367)
enamel=finish('Graphite enamel',(.023,.031,.035),.485,.37)
journal=finish("Burnished graphite",(.025,.034,.037),.585,.366,"journal")
ferrule=finish("Hub bronze",(.278,.136,.053),.795,.369,"ferrule")
for g,side in [(1,'Port'),(-1,'Starboard')]:
 c,A,sf=sideframe(g)
 key=get('Thumb button'+sf)
 dress(key,finish(side+' | Red ceramic',(.445,.057,.023),.09,.325,'ceramic',key))
 for name,mat in [('Thumb rest',casting),('Wrap',hide),('Grip stitches',thread),('Ignition well',bronze),('Swivel',enamel),('Joint trim',bronze),('Fork',iron),('Inlay',bronze)]:
  dress(get(name+sf),mat)
for i in range(4):dress(get('Handle ring'+(f'.{i:03d}' if i else '')),bronze)
for name,mat in [('Fixed socket',journal),('Bearing',journal),('Core',journal),('Brass ferrule',ferrule),('Spindle',iron)]:dress(get(name),mat)
for ob in D.objects:
 if ispart(ob) and ob.name.startswith('C 167 | Hawk'):dress(ob,bronze)
say('C',base,stats(),len(controls))

assert len(controls)==35 and all(ispart(D.objects[n]) for n in controls)
assert all(not D.objects[n].active_material.name.startswith('32c |') for n in ['C 167 | Index','C 167 | Setting lamp','C 167 | Setting lamp.001'])
assert all(base[k]==stats()[k] for k in base if k!='materials')
assert stats()['materials']==base['materials']+10
record={'source':base,'candidate':stats(),'material_changes':controls,'parts':[],'shaders':{m.name:len(m.node_tree.nodes) for m in D.materials if m.name.startswith('32c | ')}}
if '--save' in sys.argv:
 assert not dest.exists() and not dest.is_symlink() and src.samefile(D.filepath) and dest.name=='Ornithopter_v32c.blend' and R.name=='ControlDetail_02'
 assert S.frame_current==1 and S.eevee.taa_render_samples==64 and S.render.resolution_percentage==100
 for im in D.images:
  if im.packed_file and im.users==0:im.use_extra_user=True
 assert all(o.hide_viewport and o.hide_render for o in [get(f'{n}.{k:03d}') for n in ('Recess','Hex fastener') for k in range(4,8)])
 for m in D.materials:
  if not m.users:m.use_extra_user=True
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False,copy=True)
 record['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
 (P/'control_detail.json').write_text(json.dumps(record,indent=2),encoding='utf8')
 say('SAVED',dest,record['sha256'])
