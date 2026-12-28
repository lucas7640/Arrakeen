# How to put the houses into a city: each old model "Module Store0..3" and "Module Artisan0..3" gets the mesh of "Workers house | ..." from the drop-in file, with the city's own materials of the same name.
# As a test it only works in memory (nothing is saved): blender -b --factory-startup CITY.blend --python-exit-code 1 --python swap.py -- HOUSES.blend OUTDIR TAG frames [clear] [ground=GROUND.blend]
# The ground: append the collection "Settlement ground v02", make "Settlement ground | frame" a child of "1.6.12 | World slide" without inverse (its own matrix is already right).
import bpy,sys,time,math,numpy as np
from pathlib import Path
from mathutils import Vector
D=bpy.data
def swap(file):
    have=set(D.materials.keys())
    with D.libraries.load(str(file)) as (a,b):b.objects=[x for x in a.objects if x.startswith('Workers house | ')]
    n=0
    for q in b.objects:
        me=q.data;k=q.name.split(' | ')[1].split('.')[0]
        for i,m in enumerate(me.materials):
            c=m.name[:-4] if m.name[-4:-3]=='.' and m.name[:-4] in have else m.name;assert c in have,c;me.materials[i]=D.materials[c]
        old=next(o for o in D.objects if o.type=='MESH' and o.name.startswith('Module') and o.name.endswith(k));old.data=me;n+=1
    print('SWAP models',n);return n
def ground(file):
    have=set(D.materials.keys())
    with D.libraries.load(str(file)) as (a,b):b.collections=list(a.collections)
    c=b.collections[0];bpy.context.scene.collection.children.link(c)
    for o in c.objects:
        if o.type=='MESH':
            for i,m in enumerate(o.data.materials):q=m.name[:-4] if m.name[-4:-3]=='.' and m.name[:-4] in have else m.name;assert q in have,q;o.data.materials[i]=D.materials[q]
    r=next(o for o in c.objects if o.type=='EMPTY');r.parent=D.objects['1.6.12 | World slide'];bpy.context.view_layer.update();print('SWAP ground',[(o.name,len(o.data.polygons)) for o in c.objects if o.type=='MESH']);return c
def gclear(c,frames):
    """sand walls and steps against everything that stands or moves there"""
    from mathutils import kdtree
    s=bpy.context.scene;W=D.objects['1.6.12 | World slide'];P=[];tag=[]
    for o in c.objects:
        if o.type!='MESH' or 'sand walls' not in o.name:continue
        m=np.array(W.matrix_world.inverted()@o.matrix_world);v=np.array([q.co[:] for q in o.data.vertices]);v=v@m[:3,:3].T+m[:3,3]
        for p in o.data.polygons:P+=[v[list(p.vertices)].mean(0),*v[list(p.vertices)]]
    P=np.array(P)*1.5;kd=kdtree.KDTree(len(P));[kd.insert(p,i) for i,p in enumerate(P)];kd.balance();lo,hi=P.min(0)-12,P.max(0)+12;from collections import Counter;C=Counter();n=near=0
    for f in frames:
        s.frame_set(f);I=np.array(W.matrix_world.inverted());dg=bpy.context.evaluated_depsgraph_get();own={o.name for o in c.objects}
        for i in dg.object_instances:
            o=i.object
            if o.type!='MESH' or o.name in own or o.name.startswith(('Sand plain','Crescents')):continue
            m=I@np.array(i.matrix_world);bb=np.array(o.bound_box)@m[:3,:3].T+m[:3,3];bb*=1.5
            if (bb.max(0)<lo).any() or (bb.min(0)>hi).any():continue
            if bb.min(0)[2]>4.5:continue
            n+=1;ext=(bb.max(0)-bb.min(0)).max()
            if len(o.data.vertices)>200000 and f!=frames[0]:continue
            v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);v=(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])*1.5;v=v[((v>lo)&(v<hi)).all(1)]
            if not len(v):continue
            v=v[::max(1,len(v)//1500)];d=min(kd.find(p)[2] for p in v);near+=d<12
            if d<1.2:C[(o.name,round(d,1))]+=1
    print('SWAP sand walls: things near them',n,'within 12 m',near,'closer than 1.2 m',[(k[0].encode('ascii','replace').decode(),k[1],x) for k,x in C.most_common(12)])
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];out=Path(a[1]);s=bpy.context.scene;fr=[int(x) for x in a[3].split(',')];s.frame_set(684);swap(a[0]);cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
    for d in cp.devices:d.use=d.type=='OPTIX'
    for x in a:
        if x.startswith('ground='):
            c=ground(x[7:])
            if 'clear' in a:gclear(c,[600,680,760,2556,5196]);s.frame_set(684)
    if 'clear' in a:
        # yard walls of every house in the city against roads and against the other houses
        from mathutils.bvhtree import BVHTree
        dg=bpy.context.evaluated_depsgraph_get();W=D.objects['1.6.12 | World slide'].matrix_world.inverted();H=[];R=[]
        for i in dg.object_instances:
            o=i.object
            if o.type!='MESH':continue
            if o.name.startswith('Module'):bb=np.array(o.bound_box);H.append((o.name.split(' ')[-1],np.array(W@i.matrix_world),bb.min(0),bb.max(0)))
            elif 'shared surface' in o.name:R.append((o.name,W@i.matrix_world,o.evaluated_get(dg).to_mesh() if False else o.data))
        T=[]
        for nm,m,me in R:v=np.array([q.co[:] for q in me.vertices])@np.array(m)[:3,:3].T+np.array(m)[:3,3];T.append(BVHTree.FromPolygons(v.tolist(),[tuple(p.vertices) for p in me.polygons]))
        print('SWAP roads',[r[0].encode('ascii','replace').decode() for r in R]);P=[(x,y) for x in(-22.6,-11,0,11,22.6) for y in(-16.9,)]+[(x,y) for x in(-22.6,22.6) for y in(-11,-5,3,10,16.2)]+[(x,16.2) for x in(-11,0,11)];new=0;where=[];F=[]
        for k,(nm,M,l,h) in enumerate(H):
            if not nm.startswith(('Store','Artisan')):continue
            hit=0
            for x,y in P:
                p=M@np.array([x/1.5,y/1.5,0,1]);hit+=any(t.ray_cast(Vector((p[0],p[1],20)),Vector((0,0,-1)),40)[0] is not None for t in T)
            if hit:new+=1;where.append((nm,hit,(M[:2,3]*1.5).round().tolist()))
        print('SWAP houses whose edge stands on a road',new,where[:12])
        for nm,x,y in(('on the road',4337.5,-5500.),('on sand',4337.5,-5700.)):print('SWAP control',nm,[t.ray_cast(Vector((x/1.5,y/1.5,20)),Vector((0,0,-1)),40)[0] is not None for t in T])
        from mathutils import kdtree
        kd=kdtree.KDTree(len(H));[kd.insert(Vector(h[1][:3,3]),i) for i,h in enumerate(H)];kd.balance()
        def rect(M,x0,x1,y0,y1):return np.array([(M@np.array([x/1.5,y/1.5,0,1]))[:2] for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
        def cross(A,B):
            for Q in(A,B):
                for i in range(2):
                    d=Q[i+1]-Q[i];a_,b_=A@d,B@d
                    if a_.max()<=b_.min() or b_.max()<=a_.min():return False
            return True
        n0=n1=0;ex=[]
        for k,(nm,M,l,h) in enumerate(H):
            if not nm.startswith(('Store','Artisan')):continue
            A=rect(M,-22.9,22.9,-17.2,16.6);O=rect(M,-23,23,-6.5,16.5)
            for c,j,d in kd.find_range(Vector(M[:3,3]),60):
                if j==k:continue
                q=H[j];s15=1.5;B=rect(q[1],(q[2][0]+.7)*1.5,(q[3][0]-.7)*1.5,(q[2][1]+.7)*1.5,(q[3][1]-.7)*1.5);x=cross(A,B);y=cross(O,B);n1+=x;n0+=y
                if x and not y:ex.append((nm,q[0],(M[:2,3]*1.5).round().tolist()))
        c0=sum(cross(rect(M,-40,40,-34,34),rect(H[j][1],-24,24,-18,18)) for k,(nm,M,l,h) in list(enumerate(H))[:4000] if nm.startswith(('Store','Artisan')) for c,j,d in kd.find_range(Vector(M[:3,3]),60) if j!=k);print('SWAP control outlines made far too big touch',c0)
        print('SWAP house pairs that touch: old walls',n0,'new outline',n1,'only new',ex[:12])
    s.cycles.device='GPU';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=960,540,100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='JPEG';i.quality=90
    for f in ([] if 'norender' in a else fr):t=time.time();s.frame_set(f);s.render.filepath=str(out/f'overnight_{a[2]}_{f}.jpg');bpy.ops.render.render(write_still=True);print('SWAP frame',f,round(time.time()-t,1),'s',flush=True)
