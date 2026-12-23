# Hayt, Paul, Duncan, Alia: parts, visibility over time, action ranges, real on-screen size from the head. Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
def keys(o):
    a=o.animation_data;r=[]
    if a and a.action:
        for l in a.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for f in cb.fcurves:k=[p.co[0] for p in f.keyframe_points];r.append('%s[%d] %d keys %d-%d'%(f.data_path,f.array_index,len(k),k[0],k[-1]))
    if a:r+=['DRV '+d.data_path+' '+d.driver.expression[:50] for d in a.drivers]
    return r
for cn in ('167 | Hayt','167 | Paul','167 | Alia, ceremony','168 | Helm','Duncan'):
    c=D.collections[cn];print('HERO COLL',cn,'hide',c.hide_render)
    for o in c.objects:
        k=keys(o);w=np.array([list(o.matrix_world@Vector(b)) for b in o.bound_box])
        if cn!='168 | Helm' or k or o.type=='EMPTY':print('HERO',o.name,o.type,'par',o.parent.name if o.parent else '-','hid',o.hide_render,'dim',np.round(o.dimensions,2).tolist(),[x.type for x in o.modifiers][:5],k[:5],[x.type for x in o.constraints])
for n in ('167 | Hayt • aircraft to ground','167 | Royal deck space','Kestrel | Camera follower','167 | Paul • Home at dusk'):
    o=D.objects[n];print('ROOT',n,o.type,'par',o.parent.name if o.parent else '-',[(q.type,q.target.name if getattr(q,'target',None) else '') for q in o.constraints],keys(o)[:7])
print('MARK',[(q.name,q.frame) for q in s.timeline_markers])
T=[('Hayt | head','hayt'),('Alia, ceremony | head','alia'),('Vesper | head','alia2')]
T=[t for t in T if t[0] in D.objects]
for f in list(range(5700,6673,60))+[6672]:
    s.frame_set(f);c=s.camera;I=c.matrix_world.normalized().inverted();fl=c.data.lens;r=[]
    for n,k in T:
        o=D.objects[n];p=o.matrix_world@(sum((Vector(b) for b in o.bound_box),Vector())/8);q=I@p;z=-q.z;r.append((k,'%.1f m'%(q.length*U),'vis',not o.hide_render,'px/m %.0f'%(1920*fl/c.data.sensor_width/U/max(z,.01)) if z>0 else 'behind','x %.2f y %.2f'%(fl/36*q.x/max(z,.01),fl/36*q.y/max(z,.01))))
    pw=D.objects['167 | Paul'];print('END',f,'cam',np.round(city(c.matrix_world.translation),2).tolist(),'lens %.0f'%fl,r,'paul',np.round(city(pw.matrix_world.translation),2).tolist())