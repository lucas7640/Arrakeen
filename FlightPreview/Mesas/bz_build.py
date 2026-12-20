from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
assert Path(D.filepath).resolve()==(out/'Bazaar/Before.blend').resolve()
import bmesh
root=group('140 | ROAD_PREVIEW - Three Ways')
arc=group('141 | Shaded public walks',root);apt=group('142 | Upper houses',root);svc=group('143 | Rear access',root);trim=group('144 | Lattice and light',root)
use={k:group(str(145+i)+' | '+k.title(),root) for i,k in enumerate(['market','inn','workshop','guild','watch'])}
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving']]
# Check previous apartment and market envelope distances before siting the new frontage
deltas=[]
points=np.array([Street(p).pt(s) for p,a,b,n in segments for s in np.arange(a-9,b+10,2)])
for k in (111,112):
 for o in list(layer(k).objects):
  v=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',v);rot=np.empty_like(v);o.data.attributes['Rotation'].data.foreach_get('vector',rot);xy=(v.reshape(-1,3)-[X,Y,0])*U
  keeppts=[]
  for index,(x,y,z) in enumerate(xy):
   if 380<x<1300 and -7400<y<-5900:
    gap=np.hypot(points[:,0]-x,points[:,1]-y).min()
    if gap<77:continue
    deltas.append(gap)
   keeppts.append(index)
  if len(keeppts)<len(xy):
   print('Set aside',len(xy)-len(keeppts))
   d=D.meshes.new('Frontage '+o.name);d.from_pydata(v.reshape(-1,3)[keeppts].tolist(),[],[])
   for key,vals in [('Rotation',rot.reshape(-1,3)[keeppts]),('Scale',np.ones((len(keeppts),3),np.float32))]:
    attr=d.attributes.new(key,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',vals.ravel())
   d.update();o.data=d
print('Housing gap to sampled axis',min(deltas))
assert min(deltas)>73
cut=[j for j,(x,y,t) in enumerate(q['markets']) if np.hypot(points[:,0]-x,points[:,1]-y).min()<78]
print('Old roadside groups replaced',len(cut))
for o in list(layer(133).objects):
 bm=bmesh.new();bm.from_mesh(o.data);m=len(bm.verts)//len(q['markets']);assert len(bm.verts)==m*len(q['markets'])
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index//m in cut],context='VERTS')
 bm.to_mesh(o.data);o.data.update();bm.free()
for j,(pts,a,end,n) in enumerate(segments):
 way=Street(pts);name=['Gate','Fane','Keep'][j]
 front=Batch(arc,name+' galleries');back=Batch(svc,name+' service');upper=Batch(apt,name+' terraces');features=Batch(trim,name+' detailing')
 base={k:Batch(c,name+' '+k) for k,c in use.items()}
 def mass(b,m,u,v,d,e,z,h,bevel=0,inset=0):
  def ring(z0,t):
   A=u+t;B=v-t;P=d+t;Q=e-t;f=bevel
   pairs=[(A+f,P),(B-f,P),(B,P+f),(B,Q-f),(B-f,Q),(A+f,Q),(A,Q-f),(A,P+f)] if f else [(A,P),(B,P),(B,Q),(A,Q)]
   if sign<0:pairs.reverse()
   return [(*way.loc(s0,sign*y),z0) for s0,y in pairs]
  b.rings(m,[ring(z,0),ring(z+h,inset)])
 for sign in [-1,1]:
  # reserve generous corners at service lane ends and taper into the existing boulevard
  for s0,s1 in zip(np.linspace(a,end,n+1),np.linspace(a,end,n+1)[1:]):
   mass(front,road,s0,s1,0.005,13.2,-.065,.24)
   mass(front,guide,s0,s1,6.8,7.07,.175,.018)
   mass(back,brown,s0,s1,36.98,44.5,-.075,.235)
   mass(back,lime,s0,s1,38.5,44.48,.16,.016)
  for u,v in [(a-7,a),(end,end+7)]:mass(back,lime,u,v,13,44.5,-.065,.24)
  for kk,side,i,u,v,k in lots:
   if kk!=j or side!=sign:continue
   b=base[k];mid=(u+v)*.5;w=v-u;levels=3+(i+j+sign)%3
   col={'watch':red,'inn':lime,'market':sand,'guild':cream,'workshop':earth}[k]
   # Lobby recesses face both streets
   mass(b,col,u,v,14.65,35.83,-.06,4.8)
   for L,H in [(u,mid-1.28),(mid+1.28,v)]:
    mass(b,col,L,H,13,14.65,-.06,4.8)
    mass(b,earth,L,H,35.83,37,-.06,4.8)
   for dep in (14.55,35.81):
    mass(features,dark,mid-1.24,mid+1.24,dep,dep+.13,.12,3.79)
    mass(features,wood,mid-.91,mid+.91,dep-.03,dep+.16,.13,3.21)
   mass(front,road,mid-1.28,mid+1.28,13,14.65,-.07,.245)
   mass(back,road,mid-1.28,mid+1.28,35.8,37,-.07,.23)
   mass(front,sand,u,v,8,14.95,4.19,.56)
   mass(front,wood,u,v,8,8.43,3.87,.38)
   for l in range(5):
    t=u+.55+l*(w-1.1)/4
    mass(front,earth,t-.32,t+.32,8.25,8.98,.175,3.96)
    mass(front,cream,t-.47,t+.47,8.13,9.1,3.48,.46)
   for side2 in [-1,1]:
    m=mid+side2*w*.256
    if k in ['market','workshop']:
     mass(b,wood,m-4,m+4,12.86,13.01,.18,3.22)
     mass(b,col,m-3.68,m+3.68,11.64,12.87,.17,.99)
     mass(b,wood,m-3.79,m+3.79,11.56,12.95,1.16,.12)
     for j0 in range(5):
      t=m+(j0-2)*1.32
      mass(b,[red,amber,earth,cream][(j0+i)%4],t-.52,t+.52,11.81,12.56,1.28,.2+.14*(j0%3))
    else:
     for v0 in [-2,0,2]:mass(b,wood,m+v0-.46,m+v0+.46,12.86,13.04,1.1,2.24)
    mass(features,lamp,m-2.7,m+2.7,12.31,12.68,3.37,.13)
   # Different heights, setbacks and material changes identify households
   for l in range(levels-1):
    z=4.74+3.48*l;start=9.13+1.65*l
    mass(upper,[lime,sand,sand,cream][(l+i+j)%4],u,v,start,36-l*1.63,z,3.49,.5)
    mass(upper,cream,u,v,start-.37,36.15-l*1.63,z+3.22,.3,.38)
    for h in range(5):
     c=u+(h+.5)*w/5
     for delta in [-.54,.54]:mass(features,dark,c+delta-.25,c+delta+.25,start-.073,start+.01,z+.95,1.49)
     mass(features,wood,c-1.38,c+1.38,start-.65,start,z+2.47,.16)
    mass(upper,sand,u+.24,v-.24,start-1.1,start-.76,z,.68)
   z=4.74+3.48*(levels-1)
   if k=='inn':
    x,y=way.loc(mid,sign*23);upper.drum(cream,x,y,z,5.6,3.7,18,True)
   elif k=='guild':
    mass(upper,lime,u+4,v-4,18,28,z,3.71,1,1.46)
   elif k=='watch':
    for s0 in (u+4,v-4):mass(upper,red,s0-2.75,s0+2.75,17,23,z,3.47,.77,.21)
   else:
    mass(upper,lime,u+2,v-6,18,25,z,1.97,.64,.31)
   if i and i%6==0:mass(back,road,u-5,u,13,38.5,-.066,.24)
  # connector stubs joining the open junctions, on their own side
  for start,direction in [(a,-1),(end,1)]:
   p=[way.loc(start,sign*41.5),way.loc(start+direction*11,sign*41.5),way.loc(start+direction*28,sign*24)]
   back.line(lime,p,5,.177)
 for b in [front,back,upper,features,*base.values()]:b.flush()
s.frame_set(1)
D.texts['START HERE.txt'].write('\nThree Ways pilot. 140 ROAD_PREVIEW contains 141 covered walks, 142 apartments, 143 service, 144 trim, 145–149 mixed uses. Restore the old stands using the Inland Gate copy. No camera changes.\n')
dest=out/'Arrakis_Three_Ways.blend'
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
