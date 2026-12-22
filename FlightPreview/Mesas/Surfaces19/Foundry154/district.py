import bpy, json, numpy as np, math, time, hashlib, re, collections
from pathlib import Path
from mathutils import Vector
from math import *
P=Path(__file__).resolve().parent
R=P.parent.parent
U=1.5
D=bpy.data
assert bpy.app.background
dest=R/'Arrakis_1_5_4_Foundry.blend'
study=P.parent/'Arrakis_1_5_2_Surface_Studies.blend'
final=R/'Arrakis_1_5_3_Foundation_Plasmetal_and_Palms_B.blend'
sample=P.parent/'Arrakis_1_5_3_Plasmetal_Study.blend'
def say(*v):print(*v,flush=True)
def op(f):
 global s
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.scene
def save(f):
 assert not f.exists(),f
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(f),copy=True,compress=True,relative_remap=True)
def sha(f):
 with open(f,'rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
def dump(f,v):(P/f).write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
def rd(f):return json.loads((P/f).read_text('utf-8-sig'))
def hue(m):return m.name if m else None
targets=['Basin | Cedar','Wards | Palm lattice','Basin | Palm lattice','Study • Date wood']
rot=0
X=5.;Y=52+1609.344*5/U
def pos(x,y,z):return Vector((X+(x*cos(rot)-y*sin(rot))/U,Y+(y*cos(rot)+x*sin(rot))/U,z/U))
def local(p):
 x=(p[0]-X)*U;y=(p[1]-Y)*U;return (x*cos(rot)+y*sin(rot),-x*sin(rot)+y*cos(rot),p[2]*U)
def snapshot():
 s=bpy.context.scene
 signature=hashlib.sha256()
 views=[(t.frame,t.name,t.camera.name if t.camera else '') for t in s.timeline_markers]
 for a in sorted(bpy.data.actions,key=lambda a:a.name):
  signature.update(a.name.encode())
  for layer in a.layers:
   for strip in layer.strips:
    for ch in strip.channelbags:
     for f in ch.fcurves:
      signature.update((f.data_path+str(f.array_index)).encode())
      v=np.empty(2*len(f.keyframe_points),np.float32)
      for key in ('co','handle_left','handle_right'):
       f.keyframe_points.foreach_get(key,v);signature.update(v.tobytes())
 return (s.camera.name,s.frame_start,s.frame_end,sorted(views),signature.hexdigest())




city=final
from mathutils import Matrix
from collections import defaultdict,Counter
def coll(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def verts(ob):
 a=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',a)
 w=np.array(ob.matrix_world)
 return (a.reshape(-1,3)@w[:3,:3].T+w[:3,3]-np.array((X,Y,0)))*U


district=R/'Arrakis_1_5_5_Deep_City.blend'
fleet=R/'Arrakis_1_5_6_Homecoming.blend'
repo=R/'Fleet116'
assets=['People/Heroes_v01.blend','People/Fremen_v01.blend','HarvesterCarrier/Carrier_v01.blend','Ornithopter23/Ornithopter_v23.blend']

def include(n):exec((P/(n+'.py')).read_text('utf-8-sig'),globals())
op(dest);proof=snapshot()
include('geometry')
def part(name,A,B):
 t=(R/(name+'.py')).read_text('utf-8-sig');return t[t.index(A):t.index(B,t.index(A)+len(A))]
exec(part('base','class Batch:',' def line('))
exec(part('cinder1252','bone=D.materials','def section_mesh'))
foundry()
include('terrace_model')
bpy.context.view_layer.update()
assert snapshot()==proof

s['Deep City 155']='Residential decks on former Harkonnen infrastructure'
save(district)
