# Which objects are recalculated every frame, and how much each costs. Renders nothing, saves nothing.
# blender -b FILE -P perf.py -- START [list]
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'));import collections
start=int(args[0]);up=collections.Counter();tr=collections.Counter()
def tick(n=8,first=start):
    s.frame_set(first);t=[]
    for f in range(first+1,first+n+1):
        a=time.perf_counter();s.frame_set(f);bpy.context.evaluated_depsgraph_get();t.append(time.perf_counter()-a)
    return float(np.median(t)),min(t)
base=tick(12);print('PERF base median %.3f min %.3f'%base,'at',start)
if 'list' in args:
    def h(sc,dg):
        for u in dg.updates:
            if isinstance(u.id,bpy.types.Object):
                if u.is_updated_geometry:up[u.id.name]+=1
                elif u.is_updated_transform:tr[u.id.name]+=1
    bpy.app.handlers.frame_change_post.append(h);tick(4);bpy.app.handlers.frame_change_post.clear()
    dg=bpy.context.evaluated_depsgraph_get();L=[]
    for n,c in up.items():
        o=D.objects.get(n)
        if o is None:continue
        L.append((round(sum(m.execution_time for m in o.evaluated_get(dg).modifiers)*1000,1),n,c,o.type,len(o.data.vertices) if o.type=='MESH' else 0,[m.type+(':'+m.node_group.name if m.type=='NODES' and m.node_group else '') for m in o.modifiers][:3],o.users_collection[0].name if o.users_collection else ''))
    L.sort(reverse=True);print('PERF geometry recalculated',len(L),'transform only',len(tr),'sum of modifier ms',round(sum(q[0] for q in L)))
    for q in L[:28]:print('PERF GEO',q)
    by=collections.Counter()
    for q in L:by[q[6]]+=q[0]
    print('PERF by collection',by.most_common(14))
    print('PERF transform-only collections',collections.Counter((D.objects[n].users_collection[0].name if n in D.objects and D.objects[n].users_collection else '?') for n in tr).most_common(12))
    # switch groups of objects off in memory and time again
    def trial(label,obs):
        old=[(o,o.hide_viewport) for o in obs]
        for o in obs:o.hide_viewport=True
        r=tick();[setattr(o,'hide_viewport',v) for o,v in old];print('PERF without %-34s median %.3f saves %.3f (%d objects)'%(label,r[0],base[0]-r[0],len(old)))
    for k in ('171 | Tides','172c','173a','174a','174b'):
        trial(k,[o for c in D.collections if c.name.startswith(k) for o in c.objects])
    for q in L[:3]:trial(q[1],[D.objects[q[1]]])
print('PERF done',round(time.time()-T0,1),'s')