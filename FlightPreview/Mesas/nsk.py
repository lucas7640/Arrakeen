from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
o=D.objects['Western divide | folded sandstone']
v=np.array([unit(p.co) for p in o.data.vertices]).reshape(684,269,3)
for i in range(0,684,28):print(i,np.round(v[i,0,:2]),np.round(v[i,np.argmax(v[i,:,2])]))
for c in D.collections:
 oo=[o for o in c.objects if o.type=='MESH' and not o.hide_render]
 if not oo:continue
 if c.name[:2] in ('81','82','83','84','85','11','12','13','16','18','15','17','92','93','94'):
  print(c.name,len(oo),oo[0].name)

