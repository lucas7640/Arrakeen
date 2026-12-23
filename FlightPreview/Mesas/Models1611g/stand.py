# Do the 14 light people stand on something, and does anything cut through them? Saves nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
P=[o for o in D.collections['1.6.11g | People, light versions'].all_objects if o.type=='MESH'];N={o.name for o in P}
for o in P:o.hide_viewport=True
hid=[o for o in s.objects if o.hide_render and o.type=='MESH'];[setattr(o,'hide_viewport',True) for o in hid]
for f in (1,2701):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    for o in P:
        a=coords(o.data);M=np.array(o.matrix_world);a=a@M[:3,:3].T+M[:3,3];up=2 ;z=a[:,2].min();low=a[a[:,2]<z+.03][::25][:40];gap=[]
        for p in low:
            h=s.ray_cast(dg,Vector(p)+Vector((0,0,.25)),Vector((0,0,-1)),distance=3)
            if h[0]:gap.append((p[2]-h[1].z)*1500)
        c=a.mean(0);r=[]
        for q in range(8):
            d=Vector((math.cos(q*math.pi/4),math.sin(q*math.pi/4),0));h=s.ray_cast(dg,Vector(c),d,distance=1.0)
            if h[0]:r.append((round((h[1]-Vector(c)).length*1.5,2),h[4].name))
        print('STAND',f,o.name,'height m',round(np.ptp(a[:,2])*1.5,2),'gap mm min/median',(round(min(gap)),round(float(np.median(gap)))) if gap else 'NOTHING BELOW','nearest',min(r) if r else 'clear 1.5 m')