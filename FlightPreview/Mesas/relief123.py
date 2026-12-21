from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
relief=[]
for i in (23,24,201,202,302):
 for o in gid(i).objects:
  if o.type!='MESH' or o.hide_render:continue
  p=pts(o)
  if p[:,0].max()<3180 or p[:,0].min()>5740 or p[:,1].max()<-15000 or p[:,1].min()>-13200:continue
  tree=BVHTree.FromPolygons(p.tolist(),[tuple(q.vertices) for q in o.data.polygons])
  for x in range(max(3180,10*floor(p[:,0].min()/10)),min(5741,10*ceil(p[:,0].max()/10)+1),10):
   for y in range(max(-15000,10*floor(p[:,1].min()/10)),min(-13199,10*ceil(p[:,1].max()/10)+1),10):
    pt=tree.ray_cast((x,y,3000),(0,0,-1),3010)[0]
    if pt is not None and pt.z>-.01:relief.append((x,y))
np.save(W/'factory_relief.npy',np.unique(np.array(relief).reshape(-1,2),axis=0))
print('Factory survey',len(relief))
