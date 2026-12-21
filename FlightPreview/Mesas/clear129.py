from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
from collections import Counter
W=out/'Roads129';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_28_0_Solstice.blend'
DEST=out/'Arrakis_1_29_0_Crossroads.blend'
def geo(c):return [o for o in c.objects if o.type=='MESH' and not o.hide_render]

sys.path.insert(0,str(W/'deps'))
import shapely as g
paths=json.loads((W/'network.json').read_text())['paths']
lv=[g.LineString(r['points']) for r in paths if r['type']=='industrial' or max(pp[1] for pp in r['points'])<-7900]
a=g.get_coordinates(g.segmentize(lv,4))

def level(xy):
 x,y=xy.T;ax=abs(x);z=np.full(len(x),.051)
 def grade(q):return np.clip(q,0,1)
 def rise(a):np.maximum(z,a,out=z)
 rise(.22*grade((y-6810)/110)*grade((2140-ax)/40))
 rise(.38*grade((y-6910)/42)*grade((2140-ax)/40))
 # The two sloped flight terrace accessways start clear of the transverse lanes.
 rise(grade((y-7479)/12)*grade((7614-y)/4)*grade((527-ax)/10)*(.38+44.23*grade((ax-80)/378)))
 rise(.57*grade((y-7290)/15)*grade((7386-y)/8)*grade((60-abs(x-326))/13))
 rise(.57*grade((34-abs(y-7111))/12)*grade((570-x)/18)*grade((x-510)/14))
 rise(.226*grade((x-3980)/75)*grade((y+3120)/48)*grade((-2920-y)/51))
 rise(.55*grade((x-3790)/30)*grade((4200-x)/37)*grade((y+4770)/50)*grade((-4250-y)/50))
 rise(.34*grade((x-3780)/50)*grade((y+5800)/65)*grade((-3140-y)/40))
 rise(1.1541*grade((x-3915)/80)*grade((6400-x)/46)*grade((y+5685)/96)*grade((-3800-y)/44))
 rise(2.112*grade((x-4410)/126)*grade((y+6370)/38)*grade((-6185-y)/35))
 rise(.051+32.18*grade((-13779-y)/151)*grade((x-4410)/30))
 rise(32.38*grade((-14075-y)/27)*grade((y+14136)/16)*grade((48-abs(x-4617))/16))
 rise(32.23*grade((-14940-y)/100)*grade((x-4240)/85))
 return z
z=level(a)
for c in D.collections:
 if c.hide_render or c.name.startswith(('443 ','410 ')):continue
 for o in geo(c):
  if len(o.data.vertices)<3 or o.get('settlement module') or o.parent and 'Dray' in o.parent.name:continue
  lo,hi=np.array([unit(o.matrix_world@Vector(p)) for p in o.bound_box]).T[:,:].min(1),np.array([unit(o.matrix_world@Vector(p)) for p in o.bound_box]).max(0)
  x,y=a.T;mask=(x>lo[0])&(x<hi[0])&(y>lo[1])&(y<hi[1])&(z+.08<hi[2])&(z+9>lo[2])
  if not mask.any():continue
  v=pts(o)
  d=o.data;d.calc_loop_triangles();t=np.empty((len(d.loop_triangles),3),'i');d.loop_triangles.foreach_get('vertices',t.ravel())
  tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
  hit=[]
  for j in np.flatnonzero(mask):
   r=tree.ray_cast((x[j],y[j],z[j]+9),(0,0,-1),8.92)
   if r[0] is not None:hit.append(list(r[0]))
  if hit: print(c.name.split(' ')[0],o.name,len(hit),extent(np.array(hit)),flush=True)
