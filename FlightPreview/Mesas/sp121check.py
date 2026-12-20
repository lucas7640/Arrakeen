from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from collections import Counter
C=cos(pi/18);S=sin(pi/18)
def turn(x,y):return C*x-S*y,S*x+C*y
def rev(x,y):return C*x+S*y,-S*x+C*y
a=json.loads((out/'Meridian/layout.json').read_text())
apts=[];crowd=[]
for k in (111,112,102):
 for o in list(layer(k).objects):
  o.hide_viewport=True
  for v in o.data.vertices:
   x,y,z=unit(v.co)
   if k!=102:apts.append((x,y,0))
   else:crowd.append((x,y,z))
print('Half aisle',min(abs(rev(x,y)[0]-1896.75) for x,y,z in crowd))
tree=KDTree(len(apts))
for i,p in enumerate(apts):tree.insert(p,i)
tree.balance()
s.frame_set(4320)
vv=[];ff=[];names=[]
for o in s.objects:
 if o.name in layer(230).objects:continue
 if o.type!='MESH' or o.hide_render or o.hide_viewport or o.name.startswith(('Kit |','Sky shell','R2 |')) or o.name in D.collections['Flight | Kestrel'].all_objects:continue
 if o.name in D.collections['95 | Meridian - animated transport'].all_objects:continue
 if not o.users_collection[0].name.startswith(('2','4','5','8','9','1')):continue
 n=len(vv)
 pts=[unit(o.matrix_world@v.co) for v in o.data.vertices]
 if o.name=='Audience Keep | Ochre':
  xy=[rev(x,y) for x,y,z in pts[:8]];print('Base centre',np.mean(xy,0))
 vv.extend(pts);ff.extend([tuple(n+i for i in t.vertices) for t in o.data.loop_triangles]);names.extend([o.name]*len(o.data.loop_triangles))
vtx=np.array(vv,np.float32);tri=np.array(ff,np.int32)
for i in range(0,len(tri),100000):
 T=vtx[tri[i:i+100000]]
 match=((T.min(1)<[46.1,9339,29])&(T.max(1)>[5.9,7531,.30])).all(axis=1)
 if match.any():print("BOX HITS",Counter(names[i+j] for j in np.where(match)[0]))
print("lot gaps",min(tree.find((x,y,0))[2] for x in [6,46] for y in range(7530,9341,15)))
del vtx,tri
bvh=BVHTree.FromPolygons(vv,ff,all_triangles=True);del vv,ff
def hit(p,t):
 u=Vector(t)-Vector(p);x,_,i,_=bvh.ray_cast(Vector(p),u.normalized(),u.length)
 return (names[i],x.z) if x else ('none',-100)
def check(label,p,interval,zmax=2.7,margin=0):
 issues=Counter();heights=[];gap=9999;posn=None;last=None;dif=0
 for u,v in zip(p,p[1:]):
  steps=ceil(dist(u,v)/interval)
  for l in range(steps):
   x=u[0]+(v[0]-u[0])*l/steps;y=u[1]+(v[1]-u[1])*l/steps
   d=tree.find((x,y,0))[2]
   if d<gap:gap=d;posn=(x,y)
   h,z=hit((x,y,zmax),(x,y,-.4))
   if z<-.2 or z>zmax-.2:issues[h]+=1
   if z>=-.2:
    name,_=hit((x,y,z+.03),(x,y,z+2.3))
    if name!='none':issues[name]+=1
   heights.append(z)
   if last!=None and abs(last-z)>.19:dif+=1;print("STEP",x,y,last,z,h)
   last=z
 print(label,round(sum(dist(u,v) for u,v in zip(p,p[1:])),1),len(heights),'gap',round(gap,2),np.round(posn,1),'z',round(min(heights),3),round(max(heights),3),'jumps',dif,issues.most_common(6),flush=True)
p=[[0,-8089],[0,-7890]]+q['roads'][0][0]+a['roads'][0][0][1:]+[turn(x+596.75,y+4570) for x,y in [[1300,-7000],[1268,-6900],[1273,-6790],[1300,-6720],[1300,-6650],[1300,-5550],[1300,-5549],[1300,-5439],[1300,-5414]]]
check('Gate to porch',p,.34,14)
check('Keep to stair',q['roads'][1][0]+a['roads'][1][0],.7)
check('Customs to forecourt',a['roads'][2][0],.7)
check('Customs lane',[(3410,1610),(3830,1610),(3830,-4520),(4183,-4520),(4183,-4060),(6147,-4060)],.4)
check('Returned avenue',[(3830,1610),(5920,1610)],.4)
check('Freight',[(4183,-4520),(4183,-4570),(5185,-4570),(5185,-5230)],.23)
for j,(pts,lo,hi,n) in enumerate(segments):
 st=Street(pts)
 for off in [-41.5,-10,-6,0,6,10,41.5]:
  check(str(j)+' offset '+str(off),[st.loc(e,off) for e in np.linspace(lo+.55,hi-.55,n*8)],.45)
for h in (32.4,100):
 target=(*turn(1896.75,-812.5 if h<50 else -845.5),h+1.65)
 print('Sight to',h,Counter(hit((*turn(x,y),2.06),target)[0] for x in np.linspace(1547,2247,15) for y in np.linspace(-1930,-1000,25)))
print('ready')

st=Street(segments[1][0])
rows=[]
for j,sign,i,u,v,k in lots:
 if j!=1 or sign!=1 or i>2:continue
 t=u+1.66;levels=3+(i+j+sign)%3;roof=4.77+3.48*(levels-1)
 h=roof+[3.6,5,4.2][i]
 x,y=st.loc(t,7.4);a,b=st.pt(t-23);c,d=st.pt(t+23);ang=atan2(d-b,c-a)
 rows.append((t,x,y,h,ang))

 def P(u,v,z):return x+cos(ang)*u-sin(ang)*v,y+sin(ang)*u+cos(ang)*v,z
 for p1,p2 in [(P(.15,-2,h-1),P(.15,0,h-1)),(P(.15,0,h-1),P(.15,0,5.8)),(P(.15,0,5.8),P(.15,-2,5.8))]:
  print('Duct',i,hit(p1,p2))
for k in [41,103,165]:
 for o in layer(k).objects:
  if o.type!='MESH' or o.hide_render:continue
  pts=[(*rev(*unit(v.co)[:2]),v.co.z*U) for v in o.data.vertices]
  if not pts:continue
  tree=KDTree(len(pts))
  for j,p in enumerate(pts):tree.insert(p,j)
  tree.balance()
  print(o.name,'mirror',max(tree.find((-x,y,z))[2] for x,y,z in pts),np.round(np.min(pts,0),1),np.round(np.max(pts,0),1))
o=D.objects['Concourse | Slate.001']
p=[unit(v.co) for v in o.data.vertices[:8]]
print('edges',[dist(u,v) for u,v in zip(p,p[1:]+p[:1])])

vv=[];ff=[]
for k in [201,202,204,221]:
 for o in layer(k).objects:
  if o.hide_render:continue
  n=len(vv);vv.extend([unit(v.co) for v in o.data.vertices]);ff.extend([tuple(n+i for i in t.vertices) for t in o.data.loop_triangles])
bound=BVHTree.FromPolygons(vv,ff,all_triangles=True)
for z in (3,40,90):
 miss=[];hits=[]
 for i in range(36000):
  t=radians(i*.01)
  a,_,_,d=bound.ray_cast(Vector((0,0,z)),Vector((cos(t),sin(t),0)),24000)
  if a is None:miss.append(i)
  else:hits.append(d)
 print('boundary',z,min(hits),max(hits),len(miss),[(g[0]*.01,g[-1]*.01) for g in np.split(miss,np.where(np.diff(miss)>1)[0]+1) if len(g)][:20])
track=(np.loadtxt(out/'Ridge/formation.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3,3)-[X,Y,0])*U
for j in range(3):
 gap,i=min((bound.find_nearest(Vector(p))[3],i) for i,p in enumerate(track[:,j]))
 print('wall',j,i+1,track[i,j],gap,gap-15.2)
for x,y in [(-5070,9600),(3240,8610),(-3850,-8580),(7490,-8200)]:
 print('anchor',x,y,hit((x,y,3000),(x,y,-1)))

print('external paths',len(bpy.utils.blend_paths(absolute=True,packed=False)),[Path(p).suffix for p in bpy.utils.blend_paths(absolute=True,packed=False)][:30])
print('linked libraries',len(D.libraries),'texts',[o.name for o in D.texts])

for o in layer(212).objects:
 x,y,z=unit(o.location)
 print(o.name,x,y,z,hit((x,y,22.65),(x,y,21.9)))
for x,y in [(4680,-5060),(5690,-5060),(5185,-3910)]:print('Port position',x,y,hit((x,y,3),(x,y,-1)))
for o in layer(99).objects:
 v=np.array([unit(a.co) for a in o.data.vertices])
 print(o.name, v.mean(0));assert np.linalg.norm(v.mean(0)[:2]-[4680,-5060])<1


ctrl=D.objects['Collector • inbound control']
for f in (3740,5076,6080):
 s.frame_set(f);print('collector',f,unit(ctrl.matrix_world.translation))
v=np.array([unit(o.matrix_world@a.co) for o in layer(230).objects if o.type=='MESH' for a in o.data.vertices])
print(v.min(0),v.max(0))
for x in [6,12,22,33,40,46]:
 issues=Counter()
 for y in range(7530,9341,2):
  h=hit((x,y,70),(x,y,-1))
  if not .22<=h[1]<=.3:issues[h[0]]+=1
 print('TRACK',x,issues)
for v0 in [30,50,80]:print('clearance',hit((26,8315,v0),(26,8315,149)))

