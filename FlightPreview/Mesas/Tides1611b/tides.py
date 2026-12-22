from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

import hashlib,collections
P=Path(__file__).parent
origin=np.array([7.5,8124.72,0])
read=lambda n:json.loads((P/(n+'.json')).read_text('utf8'))
dump=lambda n,a:(P/(n+'.json')).write_text(json.dumps(a,indent=1))
actors=read('walkers')
routes=read('paths')
walks=np.load(P/'walks.npz')
stem='Arrakis_1_6_11b_Tides'
fresh='reopen' not in args
assert Path(D.filepath).stem==('Arrakis_1_6_11a_Caravan' if fresh else stem)
name='Tides | Street and court walkers'
def signature():
 h=hashlib.sha256()
 for action in sorted(D.actions,key=lambda a:a.name):
  h.update(action.name.encode())
  for l in action.layers:
   for strip in l.strips:
    for channel in strip.channelbags:
     for f in channel.fcurves:
      h.update((f.data_path+str(f.array_index)).encode())
      a=np.empty(len(f.keyframe_points)*2,'f')
      for k in ['co','handle_left','handle_right']:
       f.keyframe_points.foreach_get(k,a);h.update(a.tobytes())
 return [h.hexdigest(),len(D.actions),s.camera.name,s.frame_start,s.frame_end,s.render.fps,sorted([[m.name,m.frame]for m in s.timeline_markers])]
def attr(mesh,key,data,kind='FLOAT'):
 a=mesh.attributes.new(key,kind,'POINT')
 a.data.foreach_set('value',np.asarray(data,dtype='i' if kind=='INT' else 'f'))
def N(typ,x,y,label=''):
 n=tree.nodes.new(typ);n.location=(x,y);n.label=label;return n
def wire(x,sock):
 if hasattr(x,'links'):tree.links.new(x,sock)
 else:sock.default_value=x
def mathf(op,a,b,x,y,tag='',k=None):
 n=N('ShaderNodeMath',x,y,tag);n.operation=op;wire(a,n.inputs[0]);wire(b,n.inputs[1])
 if k is not None:wire(k,n.inputs[2])
 return n.outputs[0]
def vector(op,a,b,x,y,tag=''):
 n=N('ShaderNodeVectorMath',x,y,tag);n.operation=op;wire(a,n.inputs[0]);wire(b,n.inputs[3 if op=='SCALE' else 1]);return n.outputs[0]
def field(n,x,y,kind='FLOAT'):
 node=N('GeometryNodeInputNamedAttribute',x,y);node.data_type=kind;node.inputs['Name'].default_value=n
 return node.outputs['Attribute']
def combine(a,b,c,x,y):
 n=N('ShaderNodeCombineXYZ',x,y)
 for k,v in enumerate([a,b,c]):wire(v,n.inputs[k])
 return n.outputs[0]
def interface(n,way,typ='NodeSocketGeometry'):return tree.interface.new_socket(name=n,in_out=way,socket_type=typ)
def clock(x,y):
 t=N('GeometryNodeInputSceneTime',x,y)
 return mathf('MULTIPLY',mathf('SUBTRACT',t.outputs['Frame'],1.,x+190,y),1/24,x+375,y,'Elapsed seconds')
def walking():
 global tree
 group=D.collections.new('171 | Tides • aerial pedestrians');s.collection.children.link(group)
 curve=D.curves.new('Tides | Pedestrian paths','CURVE');curve.dimensions='3D'
 for i in range(len(routes)):
  p=(walks[str(i)]+origin)/U
  sp=curve.splines.new('POLY');sp.points.add(len(p)-1)
  sp.points.foreach_set('co',np.column_stack([p,np.ones(len(p))]).astype('f').ravel())
 paths=D.objects.new('Tides | 42 walking routes',curve);group.objects.link(paths)
 paths.hide_render=True;paths.hide_set(True)
 mesh=D.meshes.new('Tides | Departure roster')
 mesh.vertices.add(len(actors))
 # Author point locations at their actual first-frame positions for useful bounds.
 pts=[]
 for a in actors:
  v=walks[str(a['Lane'])];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
  pts.append([np.interp(a['Start'],d,c) for c in v.T])
 mesh.vertices.foreach_set('co',((np.asarray(pts)+origin)/U).astype('f').ravel())
 for k in ['Lane','Start','Pace','Rest','Wait','Offset','Step','Seed','Robe','Size','Group']:
  attr(mesh,k,[a[k] for a in actors],'INT' if k in ['Lane','Robe','Group'] else 'FLOAT')
 mesh.update()
 o=D.objects.new(name,mesh);group.objects.link(o)
 o['walkers']=len(actors);o['cohorts']=len(set(a['Group']for a in actors))
 tree=D.node_groups.new('Tides | Processions and street traffic','GeometryNodeTree');tree.is_modifier=True
 interface('Geometry','INPUT');interface('Geometry','OUTPUT')
 src=N('NodeGroupInput',-1350,900);dest=N('NodeGroupOutput',2120,780)
 t=clock(-3300,500)
 pause=mathf('SUBTRACT',t,field('Rest',-2930,180),-2700,330,'Time from pause')
 resume=mathf('SUBTRACT',pause,field('Wait',-2730,50),-2490,115)
 dec=mathf('SMOOTH_MAX',pause,0,-2280,380,'Ease to rest',.55)
 acc=mathf('SMOOTH_MAX',resume,0,-2280,130,'Resume',.55)
 elapsed=mathf('SUBTRACT',t,mathf('SUBTRACT',dec,acc,-2070,330),-1870,540)
 metres=mathf('MULTIPLY',elapsed,field('Pace',-1850,285),-1650,390,'Distance walked')
 station=mathf('ADD',metres,field('Start',-1640,650),-1450,500)
 dist=mathf('MULTIPLY',station,1/U,-1250,500)
 on=N('GeometryNodeObjectInfo',-1250,210,'Hidden curve paths');on.inputs['Object'].default_value=paths
 sample=N('GeometryNodeSampleCurve',-998,570,'Position along reserved lane')
 sample.mode='LENGTH';sample.use_all_curves=False
 wire(on.outputs['Geometry'],sample.inputs['Curves']);wire(dist,sample.inputs['Length']);wire(field('Lane',-1220,-110,'INT'),sample.inputs['Curve Index'])
 tangent=sample.outputs['Tangent']
 lateral=vector('CROSS_PRODUCT',tangent,(0.,0.,1.),-745,340)
 phase=mathf('ADD',mathf('MULTIPLY',metres,field('Step',-1650,-445),-1440,-290),field('Seed',-1460,-500),-1230,-335,'Stride angle')
 stride=mathf('SINE',phase,0,-980,-320)
 drift=mathf('MULTIPLY',mathf('SINE',mathf('MULTIPLY',phase,.093,-980,-590),0,-780,-590),.075,-590,-590)
 track=mathf('MULTIPLY',mathf('ADD',field('Offset',-740,-20),drift,-540,55),1/U,-340,55)
 offset=vector('SCALE',lateral,track,-120,235)
 move=N('GeometryNodeSetPosition',165,915,'Foot placement')
 wire(src.outputs[0],move.inputs['Geometry']);wire(sample.outputs['Position'],move.inputs['Position']);wire(offset,move.inputs['Offset'])
 sep=N('ShaderNodeSeparateXYZ',-532,468);wire(tangent,sep.inputs[0])
 az=mathf('ARCTAN2',sep.outputs[1],sep.outputs[0],-320,461)
 look=mathf('ADD',mathf('SUBTRACT',az,pi/2,-115,460),mathf('MULTIPLY',stride,.031,80,10),305,480,'Face the route')
 # Walk motion is scaled by actual travelled distance and eases to neutral at stops.
 ramp1=mathf('MULTIPLY',mathf('SUBTRACT',.55,pause,-2300,-400),1/1.1,-2080,-400)
 ramp2=mathf('MULTIPLY',mathf('ADD',resume,.55,-2300,-635),1/1.1,-2080,-635)
 ramp1.node.use_clamp=True;ramp2.node.use_clamp=True
 gain=mathf('ADD',ramp1,ramp2,-1880,-550);gain.node.use_clamp=True
 sway=mathf('MULTIPLY',stride,gain,-310,-282)
 roll=mathf('MULTIPLY',sway,.025,130,-216)
 lean=mathf('MULTIPLY',gain,-.030,130,-470)
 rot=combine(lean,roll,look,530,610)
 bounce=mathf('MULTIPLY',mathf('MULTIPLY',sway,sway,-85,-300),.011,350,-305)
 ht=mathf('SUBTRACT',1.,bounce,550,-270)
 factor=vector('SCALE',combine(1.,1.,ht,745,-220),field('Size',770,-450),980,-190,'Ankle anchored')
 # Existing robe meshes remain shared using instance references.
 join=N('GeometryNodeJoinGeometry',1210,395,'Existing pilgrim palette')
 for i in reversed(range(10)):
  node=N('GeometryNodeObjectInfo',920+(i%2)*-280,-800-330*(i//2),'Robe %02d'%i)
  node.inputs['Object'].default_value=D.objects['Pilgrim %02d'%i];node.inputs['As Instance'].default_value=True
  wire(node.outputs['Geometry'],join.inputs[0])
 ins=N('GeometryNodeInstanceOnPoints',1570,795)
 wire(move.outputs[0],ins.inputs['Points']);wire(join.outputs[0],ins.inputs['Instance']);ins.inputs['Pick Instance'].default_value=True
 wire(field('Robe',1270,100,'INT'),ins.inputs['Instance Index']);wire(rot,ins.inputs['Rotation']);wire(factor,ins.inputs['Scale']);wire(ins.outputs[0],dest.inputs[0])
 o.modifiers.new('Walk along the streets','NODES').node_group=tree
 return o
