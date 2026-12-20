from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
from mathutils.bvhtree import BVHTree
o=D.objects['Western divide | folded sandstone']
b=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
xyz=np.loadtxt(out/'Axis/formation.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3,3)
for i in range(3):
 h,f=min((b.find_nearest(Vector(p))[3]*U,j+1) for j,p in enumerate(xyz[:,i]))
 print(i,h,f,'margin',(h-(6.5+3.623)*U-.01))

