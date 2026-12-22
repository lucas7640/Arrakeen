from pathlib import Path
import bpy,sys,json,numpy as np,math,time
from math import *
from mathutils import Vector,Matrix,Euler,Quaternion
P=Path(__file__).parent
exec((P.parent/'Sirocco167c'/'common.py').read_text(encoding='utf-8-sig'))

import hashlib
name='source' if 'Vesper' in Path(D.filepath).stem else 'dest'
mats={m.name:m.users for m in D.materials}
assigned={o.name:[o.data.name if o.data else None,*[m.material.name if m.material else None for m in o.material_slots]]for o in s.objects}
roads={}
for o in s.objects:
 if not o.get('road type') or o.type!='MESH':continue
 v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v)
 roads[o.name]=hashlib.sha256(v.tobytes()).hexdigest()
report={'mats':mats,'assigned':assigned,'roads':roads}
(P/(name+'-inventory.json')).write_text(json.dumps(report))
if name=='source':print('Unused materials',[k for k,v in mats.items()if v==0],flush=True)
else:
 a=json.loads((P/'source-inventory.json').read_text())
 print('Changed slots',len([k for k in assigned if assigned[k]!=a['assigned'][k]]))
 print('Roads match',a['roads']==roads)
 print('not retained',[(m,v)for m,v in a['mats'].items()if m not in mats])
 assert a['assigned']==assigned and a['roads']==roads
 assert all(v==0 for m,v in a['mats'].items() if m not in mats)
