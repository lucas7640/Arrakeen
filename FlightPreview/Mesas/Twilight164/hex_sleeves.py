from pathlib import Path
import bpy, json, bmesh, numpy as np, math, hashlib
from mathutils import Vector as V
P=Path(__file__).resolve().parent
D=bpy.data;s=bpy.context.scene
u=D.objects['Ornithopter 2.3 | Panel | Grip sleeves']
root=D.objects['Kestrel | Camera follower']
initial=s.frame_current
s.frame_set(1392);bpy.context.view_layer.update()
xf=root.matrix_world.inverted()@u.matrix_world
def comps(obj):
 bm=bmesh.new();bm.from_mesh(obj.data)
 for v in bm.verts:v.tag=False
 out=[]
 for v in bm.verts:
  if v.tag:continue
  v.tag=True;st=[v];ids=[]
  while st:
   v0=st.pop()
   ids.append(v0.index)
   for ed in v0.link_edges:
    v1=ed.other_vert(v0)
    if not v1.tag:v1.tag=True;st.append(v1)
  out.append((next(iter(v.link_faces)).material_index,sorted(ids)))
 bm.free()
 return out
def xyz(ids):return np.array([xf@u.data.vertices[i].co for i in ids])

def sha(f):
 with open(f,'rb') as t:return hashlib.file_digest(t,'sha256').hexdigest()
source=Path(D.filepath)
assert bpy.app.background and source.name=='Arrakis_1_6_4_Sunset.blend'
checksum=sha(source)
dst=P/'Arrakis_1_6_4b_Hex_Grips.blend'
assert not dst.exists()
exec((Path(__file__).resolve().parent/'snapshot.py').read_text('utf8'))
s.frame_set(initial);bpy.context.view_layer.update()
timeline=snapshot()
assert json.loads(json.dumps(timeline))==json.loads((P.parent/'Sightline160/survey.json').read_text('utf-8'))['animation']
s.frame_set(1392);bpy.context.view_layer.update()
trim=D.objects['164 | Control grips • toggles and stops']
def originals(thing):return sorted(oth.name for oth in D.objects if oth.type=='MESH' and oth.data==thing.data)
def griph():
 return {x.name:hashlib.sha256(np.array([v.co for v in x.data.vertices],dtype=np.float32).tobytes()).hexdigest() for x in D.objects if x.type=='MESH' and x.name.endswith('pilot grip')}
def sig(o,ids):
 return hashlib.sha256(np.array(sorted(tuple(o.data.vertices[i].co) for i in ids),dtype=np.float32).tobytes()).hexdigest()
def part_hashes(o):return set(sig(o,ids) for _,ids in comps(o))
pilot=griph()
owners=originals(u)
orig=comps(u);assert len(orig)==12
replacement=[(m,idx) for m,idx in orig if 'Smoked nickel' in u.data.materials[m].name]
assert len(replacement)==2 and all(len(ids)==192 for m,ids in replacement)
intact={sig(u,x) for m,x in orig if (m,x) not in replacement}
oldtrim=part_hashes(trim)
assert len(owners)==7
rings=[]
for mt,idx in comps(trim):
 pts=np.array([trim.data.vertices[i].co for i in idx])
 if len(idx)==192 and -.64<pts.mean(0)[2]<-.60:
  rings.append((mt,idx))
  oldtrim.discard(sig(trim,idx))
assert len(rings)==6,len(rings)
def strip(bm,ids):
 bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.verts[i] for i in ids],context='VERTS')
def hexagon(bm,ax,levels,mat,trans,trim_mm):
 # The nominal cross-section is a regular hexagon with flats at the top
 # and bottom. Clip the six corners by a small constant travel along the sides.
 cx,cy=ax;stack=[]
 for z,flat in levels:
  radius=flat/math.cos(math.pi/6)
  verts0=[V((cx+radius*math.cos(j*math.pi/3),cy+radius*math.sin(j*math.pi/3),z)) for j in range(6)]
  path=[]
  for j,q in enumerate(verts0):
   for sign in (-1,1):
    p=q+(verts0[(j+sign)%6]-q).normalized()*trim_mm
    path.append(bm.verts.new(trans(p)))
  stack.append(path)
 def new(vs):
  f=bm.faces.new(vs);f.material_index=mat;f.smooth=False
 new(stack[0][::-1]);new(stack[-1])
 for bot,top in zip(stack,stack[1:]):
  for j in range(12):new((bot[j-1],bot[j],top[j],top[j-1]))
def close(bm,obj):
 bm.normal_update()
 bm.to_mesh(obj.data);bm.free()
 obj.data.update()
 assert not obj.data.validate(verbose=True)
b=bmesh.new();b.from_mesh(u.data)
strip(b,[i for m,ids in replacement for i in ids])
r=bmesh.new();r.from_mesh(trim.data)
strip(r,[i for m,ids in rings for i in ids])
geometry=[]
for slot,ids in replacement:
 data=xyz(ids).astype(np.float64);c=data.mean(0)[:2];lo=data[:,2].min();hi=data[:,2].max()
 f=.03912
 hexagon(b,c,[(lo,f-.0031),(lo+.0028,f),(hi-.0032,f),(hi,f-.0029)],slot,lambda v:xf.inverted()@v,.00165)
 for mt,group in rings:
  center=np.mean([trim.data.vertices[i].co for i in group],axis=0)
  if center[0]*c[0]<0:continue
  z=center[2];w=.00192
  hexagon(r,c,[(z-w,f-.00022),(z-w+.00046,f+.00128),(z+w-.00046,f+.00128),(z+w,f-.00022)],mt,lambda v:v,.00170)
 geometry.append(dict(center=c.tolist(),limits=[lo,hi],length_mm=round((hi-lo)*1500,3)))
close(b,u);close(r,trim)
u.data['164b | grip sleeves']='Two six-flat nickel housings. Original actuators and rubber boots retained.'
s['164b | revision']='Shared hexagonal upper sleeves and matching collars. Flight and illumination as in Sunset.'
s.frame_set(initial);bpy.context.view_layer.update()
assert snapshot()==timeline
bpy.context.preferences.filepaths.file_preview_type='NONE'
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True,copy=True)
bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
s=bpy.context.scene;u=D.objects['Ornithopter 2.3 | Panel | Grip sleeves']
trim=D.objects['164 | Control grips • toggles and stops']
assert sha(source)==checksum and snapshot()==timeline
assert griph()==pilot and intact<=part_hashes(u) and oldtrim<=part_hashes(trim)
assert owners==originals(u)
s.frame_set(1392);bpy.context.view_layer.update()
xf=D.objects['Kestrel | Camera follower'].matrix_world.inverted()@u.matrix_world
for ob in (u,trim):
 checks=[]
 for m,ids in comps(ob):
  if len(ids)!=48 or (ob==u and 'Smoked nickel' not in ob.data.materials[m].name):continue
  data=xyz(ids) if ob==u else np.array([ob.data.vertices[i].co for i in ids])
  if ob==trim and not (-.64<data[:,2].mean()<-.60):continue
  rings0=np.sort(data[:,2]);mask=abs(data[:,2]-rings0[17])<.00002
  pts=data[mask,:2];assert len(pts)==12
  pts=(pts-pts.mean(0))*1500
  pts=pts[np.argsort(np.arctan2(pts[:,1],pts[:,0]))]
  sides=np.linalg.norm(np.roll(pts,-1,axis=0)-pts,axis=1)
  large=sides[sides>25.]
  assert len(large)==6 and np.ptp(large)<.02,large
  assert np.linalg.norm(pts+np.roll(pts,6,axis=0),axis=1).max()<.02
  checks.append(dict(section_mm=pts.round(3).tolist(),major_sides=len(large),major_width_mm=round(float(np.mean(large)),3),end_depth_mm=float(np.ptp(rings0)*1500)))
 assert len(checks)==(2 if ob==u else 6),len(checks)
 if ob==u:checked=checks
 else:collars=checks
diagnostic=dict(checked_housings=checked,checked_collars=len(collars),linked_uses=owners,round_grip_meshes_unchanged=len(pilot),untouched_boot_regions=len(intact),original=checksum,animation=timeline[-1],size_data=geometry)
(P/'sleeves-verified.json').write_text(json.dumps(diagnostic,indent=2,ensure_ascii=False),'utf-8')
print('Passed',len(checked),'housings with 6 flats,',len(collars),'hex collars',len(owners),'linked uses. Actuators and boots unchanged.')
