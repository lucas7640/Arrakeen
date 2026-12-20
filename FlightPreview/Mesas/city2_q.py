from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).resolve()==(out/'Sunward/Before.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().startswith('670e8c4cd036e4f957f0dd20ba1dc1d7')
assert s.unit_settings.scale_length==1.5 and s.frame_end==7200
def use(n):exec((out/(n+'.py')).read_text(encoding='utf-8-sig'),globals())
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
plan=json.loads((out/'Sunward/plan2.json').read_text())
root=group('110 | Sunward quarters')
near=group('111 | Courtyard apartments',root);far=group('112 | Village roofs',root)
src=group('113 | Edit these apartment models',root)
artery=group('114 | Main roads and open junctions',root);twigs=group('115 | Neighbourhood forks',root)
avenue=group('116 | Wall to temple procession',root);souk=group('117 | Roadside souks',root);portc=group('118 | Octagon and satellite pads',root)
portm=group('119 | Customs markets',root);older=group('120 | Earlier detailed terraces',root)
use('quarter_kit_final')
def retire(c):
 for o in list(c.all_objects):hide(o)
for n in (31,32,33,34,35,86):retire(layer(n))
retire(D.collections['Southern arrival district | preserved pilot set'])
for o in list(layer(104).objects):
 if o.name.startswith('Joined homes'):hide(o)
 elif o.data.materials and any(k in o.data.materials[0].name for k in ['blue','Blue']):o.material_slots[0].link='OBJECT';o.material_slots[0].material=sandpl if 'Pale' in o.data.materials[0].name else wheat
for o in list(layer(105).objects):
 if o.name.startswith(('Blue','Gold')):hide(o)
# Keep the detailed terrace samples from the earlier city, retiring scattered secondary rows.
import bmesh
sites=np.array(plan['detail'])
from mathutils.kdtree import KDTree
tree=KDTree(len(sites))
for j,(x,y) in enumerate(sites):tree.insert((x,y,0),j)
tree.balance()
for o in list(layer(86).objects):
 bm=bmesh.new();bm.from_mesh(o.data)
 # Whole components near the earlier detailed centres.
 drop=[]
 for v in bm.verts:
  x,y,z=unit(v.co)
  if tree.find((x,y,0))[2]>57:drop.append(v)
 bmesh.ops.delete(bm,geom=drop,context='VERTS')
 if len(bm.verts):
  d=D.meshes.new('Preserved '+o.name);bm.to_mesh(d);d.update();ma=o.data.materials[0]
  d.materials.append(wheat if 'blue' in ma.name.lower() else ma)
  obj(older,'Earlier '+o.name,d)
 bm.free()
populate(plan['lots'])
use('streets_q')
use('octagon_q')
for name in ['Piedmont | eroded fan','Arrival | processional way','Waymarkers']:hide(D.objects[name])
b=Batch(avenue,'Saddle causeway')
# A shallow 1 m berm over the transition between the sand and the survey disk.
p=[(-8100,.02,8),(-8089,1.02,11),(-8061,1.02,13.47),(-8030,.116,13.47)]
for j,((y,z,w),(Y1,Z1,W)) in enumerate(zip(p,p[1:])):
 b.rings(wheat,[[(-w,y,-.9),(w,y,-.9),(W,Y1,-.9),(-W,Y1,-.9)],[(-w,y,z),(w,y,z),(W,Y1,Z1),(-W,Y1,Z1)]])
 for off,ma,wd in [(0,guide,1.95),(-.84,linen,.68),(.84,linen,.68)]:
  v,f=b.b[ma];k=len(v);v.extend([(off*w-wd/2,y,z+.009),(off*w+wd/2,y,z+.009),(off*W+wd/2,Y1,Z1+.009),(off*W-wd/2,Y1,Z1+.009)])
  f.append((k,k+1,k+2,k+3))
b.flush()
# Paved walkways linking adjacent courts across the row.
b=Batch(twigs,'Neighbourhood walkways')
for i,x,y,t,k,u,v in plan['lots']:
 if v%2 or (i,u,v-1) not in table:continue
 x2,y2,_,_=table[i,u,v-1]
 a=(x2+x)*.5;d=(y2+y)*.5
 b.box(way,a,d,-.09,46.01,5.94,.11,t)
b.flush()
for o in list(sails.objects):
 if o.name.startswith('Resident') and int(o.name[-2:])>=3:o.location.z=.02/U

D.texts['START HERE.txt'].write("""
SUNWARD QUARTERS
110 is the new city study. 111 and 112 hold the detailed and distant housing points. Move a point in Edit Mode to move that complex. 113 holds eight source models for each level of detail. Unhide a source to edit it and hide it again before rendering. 114 is the wider route network, 115 the small branches and 116 the continuous approach from the southern pass. 117 holds road markets. 118 and 119 are the octagon study and its souks. 120 retains detailed terraces, 121 includes shade screens. For easier editing temporarily hide 102, 111 and 112.
Old houses, junctions, gate miniatures and superseded deck meshes are hidden. Use Arrakis_Procession_Courts.blend for the original arrangement. The current platform and tower remain unchanged pending the sketch.
""")
s.frame_set(1)
dest=out/'Arrakis_Sunward_Gate.blend'
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)

