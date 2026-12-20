from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
print('units',s.unit_settings.scale_length,'camera',s.camera.name)
for code in ('41','42','43','44','45','46'):
 c=next(c for c in D.collections if c.name.startswith(code+' |'))
 vv=[]
 for o in c.objects:
  if o.type!='MESH':continue
  v=np.array([unit(o.matrix_world@p.co) for p in o.data.vertices]);vv.append(v)
  if code in ('41','46'):print(o.name, len(v),v.min(0).round(2),v.max(0).round(2),[m.name for m in o.data.materials])
 v=np.vstack(vv);print('total',code,v.min(0),v.max(0))
track=np.loadtxt(out/'formation.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3,3)
track=(track-np.array([X,Y,0]))*U
for f in range(4230,4810,40):print(f,track[f].round().astype(int).tolist())
print('geometry nodes groups',len(D.node_groups))

