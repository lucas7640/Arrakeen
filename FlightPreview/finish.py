from pathlib import Path
import bpy,sys,random,math,bmesh
from math import sin,cos,tau
sys.path.insert(0,str(Path(__file__).parent))
from integration import D,s,out,Stage,audit,bounds,baseline
assert Path(D.filepath).resolve()==(out/'Longbody.blend').resolve()
t=Stage();rng=random.Random(435)
col=D.collections['Cliffs']
for o in list(col.objects):
 if not o.name.startswith(('Cliff','Fin','Backing')):continue
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
 top=max(v.co.z for v in bm.verts)
 for v in bm.verts:
  x,y,z=v.co
  if z<.5:continue
  k=z/top
  v.co.x+=.37*sin(y*2.4+x)*k+.24*k*sin(3*x)
  v.co.y+=.25*sin(4*x+y*.6)*k
  v.co.z+=k**3*(1.5*sin(x*2+y*.24)+1.2*cos(x*1.18+y)+rng.uniform(-.64,.64))
 bm.to_mesh(o.data);bm.free();o.data.update()
# Broken ridges on the far horizon, well outside the flight volume.
c=t.group('Distant basin | rim')
for j in range(2):
 v=[];f=[]
 for a in range(321):
  u=tau*a/320
  h=11+7*sin(9*u+j)+4*sin(29*u)+2*sin(74*u)+rng.uniform(-2,2)+j*8
  for k in range(4):
   r=178+35*j+12*k+6*sin(7*u)
   v.append((r*cos(u),-36+r*sin(u),-4 if k==0 else h*[0,.36,1,.67][k]))
   if k and a:
    q=a*4+k;f.append((q-5,q-1,q,q-4))
 t.mesh(c,'Basin rim',v,f,D.materials['ARRAKIS_LOOK_PREVIEW_v1_WallRock'])
# Round the underside forward of the dash only. Keep the pilot eye outside this volume.
for i,g in enumerate(['Longbody | Hero','Longbody | Port 1','Longbody | Port 2']):
 root=D.objects[['Kestrel | Camera follower','L1 | Formation','L2 | Formation'][i]]
 v=[];f=[]
 for j,(z,y,w,h) in enumerate([(-2.158,-.43,.057,.047),(-2.09,-.422,.193,.109),(-1.86,-.391,.31,.138),(-1.27,-.385,.418,.171),(-.88,-.39,.463,.193),(-.53,-.434,.457,.151)]):
  for k in range(24):
   v.append((w*cos(tau*k/24),y+h*sin(tau*k/24),z))
   q=j*24+k;r=j*24+(k+1)%24
   if j:f.append((q-24,r-24,r,q))
 f.extend([tuple(reversed(range(24))),tuple(range(120,144))])
 o=t.mesh(D.collections[g],'R2 | Lower forebody',v,f,D.materials['R2 | Warm gray']);o.parent=root
 for p in o.data.polygons:p.use_smooth=True
 mod=o.modifiers.new('Round nose','SUBSURF');mod.levels=mod.render_levels=2
# Match dune toe color and frequency to the unchanged receiving surfaces in world coordinates.
for role in ('SandNear','SandFar'):
 nt=D.materials['ARRAKIS_LOOK_PREVIEW_v1_'+role].node_tree
 b=next(n for n in nt.nodes if n.type=='TEX_NOISE' and n.inputs['Scale'].default_value<1)
 b.inputs['Scale'].default_value=.38
 off=nt.nodes.new('ShaderNodeVectorMath');off.operation='ADD';off.inputs[1].default_value=(0,-50,0)
 nt.links.new(b.inputs[0].links[0].from_socket,off.inputs[0]);nt.links.new(off.outputs[0],b.inputs[0])
for m in D.materials:
 if not m.name.startswith('City | '):continue
 nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
 depth=N('ShaderNodeMapRange');depth.name='Aerial perspective';depth.inputs[1].default_value=40;depth.inputs[2].default_value=205;depth.inputs[4].default_value=.86
 mix=N('ShaderNodeMixShader');fog=N('ShaderNodeEmission');fog.inputs[0].default_value=(1.47,.98,.57,1)
 L(N('ShaderNodeCameraData').outputs['View Distance'],depth.inputs[0]);L(depth.outputs[0],mix.inputs[0]);L(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1]);L(fog.outputs[0],mix.inputs[2]);L(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
t.link()
tracks=audit.audit();bounds(D.collections['ARRAKIS_WALL_PREVIEW_v1'],tracks)
s.frame_set(1)
s.render.filepath='//Frames/'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arrakis_R2_Flight.blend'),copy=True,relative_remap=True)
