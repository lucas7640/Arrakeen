from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
a=D.objects['Western divide | folded sandstone'];b=D.objects['Sand side | original terraces'];c=D.objects['Shield Wall | terraced rim']
def pts(o):
 v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
 return (v.reshape(-1,3)-[X,Y,0])*U
v=pts(a).reshape(684,269,3);prior=pts(c).reshape(2048,15,3)
print('unchanged low sector',np.max(np.abs(pts(b)-np.vstack([prior[:826],prior[1508:]]).reshape(-1,3))))
print('ridge seam',np.max(abs(v[[0,-1],:15]-prior[[825,1508]])),'base',v[:,0,2].max(),v[:,-1,2].max())
print('peak m',v[:,:,2].max(),'max radial extent',np.linalg.norm(v,axis=2).max(),'max visible radius',np.linalg.norm(v[v[:,:,2]>0],axis=1).max())
print('visible ridge rows',np.sum(v[:,:,2].max(1)>0),'max original',prior[:,:,2].max())
print('New arc above 500 m',np.sum(v[:,:,2].max(1)>500)*360/2048)
assert c.hide_render and not a.hide_render and not b.hide_render
print('saved location',D.filepath)

