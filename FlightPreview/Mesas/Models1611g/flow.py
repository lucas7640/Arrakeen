# Position and heading of every moving city part at every frame of the film. Renders nothing.
# blender -b FILE -P flow.py -- OUT.npz PART PARTS
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'));import re
part,parts=int(args[1]),int(args[2]);fr=np.array_split(np.arange(1,6673),parts)[part]
mv=[o for c in D.collections if c.name.startswith(('171 | Tides','172c','173a','174a','174b')) for o in c.objects if o.type=='MESH'];nm={o.name for o in mv}
ctl=[o for o in s.objects if o.type=='EMPTY' and re.match(r'Dray \d\d •',o.name)]
D.objects['Vesper | hair'].animation_data_clear()                              # its visibility keys would switch it back on here
for o in s.objects:
    if o.name not in nm and o not in ctl:o.hide_viewport=True
skip=re.compile(r'Dray v07.*(Fittings|Grav|Lamps|Roof|brow)|^(Sand barge|Collector).*\| (?!Carbon)')
keys={};A=np.full((len(fr),6000,4),np.nan,'f4')
for i,f in enumerate(fr):
    s.frame_set(int(f));dg=bpy.context.evaluated_depsgraph_get()
    for o in ctl:
        M4=o.evaluated_get(dg).matrix_world;j=keys.setdefault((o.name,'control'),len(keys));A[i,j]=(M4[0][3]*U-O0[0],M4[1][3]*U-O0[1],M4[2][3]*U,math.atan2(M4[1][0],M4[0][0]))
    for k in dg.object_instances:
        if not k.is_instance:continue
        d=k.object.data
        if d is None or skip.search(d.name):continue
        p=k.persistent_id;M4=k.matrix_world;j=keys.setdefault((k.parent.original.name,d.name+'|'+','.join(str(q) for q in p if q!=2147483647)),len(keys))
        A[i,j]=(M4[0][3]*U-O0[0],M4[1][3]*U-O0[1],M4[2][3]*U,math.atan2(M4[1][0],M4[0][0]))
np.savez(args[0],frames=fr,A=A[:,:len(keys)],a=np.array([k[0] for k in keys]),b=np.array([k[1] for k in keys]));print('FLOW',part,len(keys),'tracks',round(time.time()-T0,1),'s')