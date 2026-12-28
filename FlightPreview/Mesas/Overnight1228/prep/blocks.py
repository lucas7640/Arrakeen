# the 286 big flat city blocks "Old city | number . height": roof outlines, parts, lamps on them, nearest view of the flight. Writes blocks.json (metres on the World slide). Read only.
import bpy,json,time,numpy as np
from collections import defaultdict,Counter
from pathlib import Path
D=bpy.data;A=lambda t:t.encode('ascii','replace').decode();s=bpy.context.scene;s.frame_set(3300);W=D.objects['1.6.12 | World slide'];I=np.array(W.matrix_world.inverted());B=[o for o in D.objects if o.name.startswith('Old city |')];print('BK',len(B),'blocks, shared meshes',len({o.data.name for o in B}),'faces',sum(len(o.data.polygons) for o in B),'hidden',sum(o.hide_render for o in B));R=[]
for n,o in enumerate(B):
    me=o.data;m=I@np.array(o.matrix_world);v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])*1.5;top=v[:,2].max();up=[]
    for p in me.polygons:
        q=v[list(p.vertices)];N=np.zeros(3)
        for i in range(1,len(q)-1):N+=np.cross(q[i]-q[0],q[i+1]-q[0])
        a=np.linalg.norm(N)/2
        if a>30 and N[2]/2/a>.98:up.append((round(a),round(float(q[:,2].mean()),2),p.material_index,len(q),p.index))
    up.sort(reverse=True);k=max((u for u in up if u[1]>top-.2),key=lambda u:u[0]);f=me.polygons[k[4]];R.append(dict(n=o.name,top=float(top),roof=v[list(f.vertices)].round(3).tolist(),area=k[0],up=[u[:4] for u in up[:8]],mats=[x.name for x in me.materials]))
    if n in(0,1,40):
        p=list(range(len(v)))
        def r(i):
            while p[i]!=i:p[i]=p[p[i]];i=p[i]
            return i
        for e in me.edges:a,b=map(r,e.vertices);p[a]=b
        G=defaultdict(list)
        for q in me.polygons:G[r(q.vertices[0])].append(q)
        T=Counter()
        for g in G.values():
            i=np.unique([x for q in g for x in q.vertices]);a,b=v[i].min(0),v[i].max(0);T[(A(me.materials[g[0].material_index].name),len(g),*np.sort((b-a)[:2]).round(1).tolist(),round(float(a[2]),1),round(float(b[2]),1))]+=1
        print('BK ====',A(o.name),'outline points',len(R[-1]['roof']),'up faces',R[-1]['up']);[print('BK   ',c,k) for k,c in sorted(T.items(),key=lambda q:(-q[0][5],-q[1]))[:46]]
print('BK outline points',Counter(len(r['roof']) for r in R).most_common(12),'area',np.percentile([r['area'] for r in R],[0,10,50,90,100]),'height',np.percentile([r['top'] for r in R],[0,10,50,90,100]).round(1),'roof z minus top',Counter(round(r['roof'][0][2]-r['top'],1) for r in R).most_common(6))
# closest view, camera every 12 frames
C=[]
for f in range(1,6673,12):s.frame_set(f);C.append((f,np.linalg.inv(np.array(W.matrix_world.inverted()@s.camera.matrix_world))))
t=.5*36/19.7
for r in R:
    P=np.array(r['roof'])/1.5;P=np.r_[P,[P.mean(0)]];b=(1e9,0);seen=0
    for f,M in C:
        l=P@M[:3,:3].T+M[:3,3];z=-l[:,2];ok=(z>3)&(np.abs(l[:,0])<z*t)&(np.abs(l[:,1])<z*t*.5625)
        if ok.any():
            d=float(np.linalg.norm(l[ok],axis=1).min()*1.5);seen+=d<1500
            if d<b[0]:b=(d,f)
    r['near'],r['frame'],r['seen']=round(b[0]),b[1],seen
for r in sorted(R,key=lambda r:r['near'])[:30]:c=np.mean(r['roof'],0);print('BK near',r['near'],'m frame',r['frame'],A(r['n']),'at',c.round().tolist(),'area',r['area'],'points',len(r['roof']),'seen',r['seen'])
# the lamps fixed to the blocks
s.frame_set(3300);I=np.array(W.matrix_world.inverted())
for k in('164 | Old city • ice','164 | Old city • half power'):
    o=D.objects[k];m=I@np.array(o.matrix_world);v=np.array([q.co[:] for q in o.data.vertices])@m[:3,:3].T*1.5+m[:3,3]*1.5;np.save(Path(__file__).parent/('blocks_lamps_%s.npy'%k.split(' ')[-1]),v);ro=np.array([q.vector[:] for q in o.data.attributes['Rotation'].data]) if hasattr(o.data.attributes['Rotation'].data[0],'vector') else None;sc=o.data.attributes['Scale'].data;print('BK lamps',A(k),len(v),v[:4].round(2).tolist(),'rot',ro[:4].round(2).tolist() if ro is not None else None,'scale',[tuple(np.round(x.vector[:],2)) if hasattr(x,'vector') else x.value for x in sc[:3]],[ (n_.type,A(n_.inputs[0].default_value.name) if n_.type=='OBJECT_INFO' and n_.inputs[0].default_value else '') for n_ in o.modifiers[0].node_group.nodes])
json.dump(R,open(__file__.replace('.py','.json'),'w'))
