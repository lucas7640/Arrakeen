from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
A={'Paul':D.objects['Kestrel | Camera follower'],'Duncan':D.objects['Return | Duncan']};keep=set()
def up(o):
    while o and o.name not in keep:keep.add(o.name);[up(c.target) for c in o.constraints if getattr(c,'target',None)];o=o.parent
[up(o) for o in A.values()]
for o in s.objects:
    if o.name not in keep:o.hide_viewport=True
Z={k:[] for k in A}
for f in range(1,6673,3):
    s.frame_set(f)
    for k,o in A.items():Z[k].append((f,o.matrix_world.translation.z*U))
for k,v in Z.items():
    low=[f for f,z in v if z<30];r=[];
    for f in low:
        if r and f-r[-1][1]<=3:r[-1][1]=f
        else:r.append([f,f])
    print('LAND',k,'below 30 m in frames',r,'min',min(v,key=lambda q:q[1]),[(f,round(z,1)) for f,z in v if 5300<f<5780][::12])
for a in ('Ornithopter 2.3','23 | Duncan | Ornithopter 2.3'):o=D.objects[a];print('LAND',a,o.parent and o.parent.name,np.round(np.array(o.matrix_local),3).tolist())