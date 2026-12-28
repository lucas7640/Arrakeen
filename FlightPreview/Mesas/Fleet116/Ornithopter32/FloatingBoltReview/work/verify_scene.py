from pathlib import Path
import bpy, json, numpy as np, os, time
from mathutils import Vector
from collections import Counter
P=Path(__file__).resolve().parent;D=bpy.data;S=bpy.context.scene
stem=Path(D.filepath).stem
candidate=stem=='Ornithopter_v32a'
before=json.loads((P/'source_flags.json').read_text())
targets={f'C 167 | {name}.{k:03d}' for k in range(4,8) for name in ('Recess','Hex fastener')}
bpy.context.view_layer.update()
actual={o.name:[o.hide_viewport,o.hide_render,o.hide_get()] for o in D.objects}
diff={k:v for k,v in actual.items() if v!=before[k]}
assert len(actual)==len(before)==707
if candidate:
 assert set(diff)==targets and all(t[:2]==[True,True] for t in diff.values())
else:assert not diff
assert S.camera.name=="Paul's eye" and S.frame_current==1
cam=S.camera;eye=cam.matrix_world.translation
corners=cam.data.view_frame(scene=S);xs,ys,z=zip(*corners)
M=cam.matrix_world.to_3x3()
u0,v0=312,376
width,height=336,120
xs2=[min(xs)+(max(xs)-min(xs))*(i+.5)/960 for i in range(u0,u0+width)]
ys2=[max(ys)-(max(ys)-min(ys))*(j+.5)/540 for j in range(v0,v0+height)]
dg=bpy.context.evaluated_depsgraph_get()
labels=['empty']+sorted(actual)
index={k:i for i,k in enumerate(labels)}
out=np.zeros((height,width),np.uint16)
t=time.perf_counter()
for r,y in enumerate(ys2):
 for c,x in enumerate(xs2):
  ray=M@Vector((x,y,z[0]))
  p=eye+ray*(.18/-z[0]);ray.normalize()
  b,q,n,j,o,m=S.ray_cast(dg,p,ray,distance=1.)
  if b:out[r,c]=index[o.name]
print('Ray test',len(out.ravel()),'rays',round(time.perf_counter()-t,2),'seconds',flush=True)
np.save(P/(stem+'_ray.npy'),out)
(P/(stem+'_flags.json')).write_text(json.dumps(diff,indent=2),encoding='utf8')
if not candidate:
 (P/'ray_labels.json').write_text(json.dumps(labels),encoding='utf8')
else:
 assert labels==json.loads((P/'ray_labels.json').read_text(encoding='utf8'))
 old=np.load(P/'Ornithopter_v32_ray.npy')
 change=old!=out
 removed=Counter(labels[v] for v in old[change]);revealed=Counter(labels[v] for v in out[change])
 assert set(removed)==targets
 assert not any(index[name] in out for name in targets)
 assert all(index[name] in out for name in ['C 167 | Recess','C 167 | Hex fastener']+[f'C 167 | {n}.{k:03d}' for k in range(1,4) for n in ('Recess','Hex fastener')])
 groups=[]
 active=set(map(tuple,np.column_stack(np.where(change))))
 while active:
  x=active.pop(); stack=[x]; region={x}
  while stack:
   row,col=stack.pop()
   for i,j in ((row+1,col),(row-1,col),(row,col+1),(row,col-1)):
    if (i,j) in active:stack.append((i,j));active.remove((i,j));region.add((i,j))
  v,u=zip(*region)
  names=sorted({labels[old[i,j]] for i,j in region})
  groups.append(dict(bounds=[int(u0+min(u)),int(v0+min(v)),int(u0+max(u)),int(v0+max(v))],pixels=len(region),names=names))
 assert len(groups)==4 and all(len(q['names'])==2 for q in groups)
 report=dict(removed=removed,revealed=revealed,changed=int(change.sum()),rays=out.size,regions=sorted(groups,key=lambda g:g['bounds'][0]))
 print('REMOVAL',report,flush=True)
 (P/'ray_check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 # In this disposable session only, reverse the visibility change and compare the remaining data.
 for k in targets:
  o=D.objects[k];o.hide_viewport=o.hide_render=False
 bpy.context.view_layer.update()
 script=P.parents[1]/'work'/'audit.py'
 scope={'__file__':str(P/'audit_restored.py')}
 exec(compile(script.read_text(encoding='utf-8-sig'),str(script),'exec'),scope)
 prev=json.loads((script.parent/'Ornithopter_v32_audit.json').read_text(encoding='utf8'))
 cur=json.loads((P/'Ornithopter_v32a_audit.json').read_text(encoding='utf8'))
 for rec,folder in ((prev,P.parents[1]),(cur,P.parent)):
  for k,v in rec['images'].items():
   if v[0].startswith('//'):v[0]=str((folder/v[0][2:]).resolve())
 for k,v in prev.items():
  mismatches=[j for j in set(v)|set(cur[k]) if v.get(j)!=cur[k].get(j)]
  print(k,len(v),'differences',mismatches[:12])
 assert prev==cur
 print('VERIFIED all scene checks matched when visibility restored in memory')
