# what stands on, hangs over or moves above the roofs of the 286 blocks, at several frames; are the outlines convex. Read only.
import bpy,json,sys,time,numpy as np
from collections import Counter
from pathlib import Path
D=bpy.data;A=lambda t:t.encode('ascii','replace').decode();s=bpy.context.scene;W=D.objects['1.6.12 | World slide'];R=json.load(open(Path(__file__).parent/'blocks.json'));t0=time.time();conc=0;sh=[]
for r in R:
    P=np.array(r['roof'])[:,:2];a=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])/2;P=P if a>0 else P[::-1];e=np.roll(P,-1,0)-P;c=e[:,0]*np.roll(e[:,1],-1)-e[:,1]*np.roll(e[:,0],-1);bad=c<-.5;conc+=bad.any();l=np.linalg.norm(e,axis=1);sh.append(l.min());r['P']=P;r['lo'],r['hi']=P.min(0),P.max(0)
print('BO blocks',len(R),'not convex',conc,'shortest side',np.percentile(sh,[0,10,50,90]).round(1),'top minus roof z',max(abs(r['top']-r['roof'][0][2]) for r in R))
w=[np.linalg.norm(r['P'][:,None]-r['P'][None],axis=2).max() for r in R];print('BO longest diagonal',np.percentile(w,[0,10,50,90,100]).round())
cell={}
for i,r in enumerate(R):
    for a in range(int(r['lo'][0]//100),int(r['hi'][0]//100)+1):
        for b in range(int(r['lo'][1]//100),int(r['hi'][1]//100)+1):cell.setdefault((a,b),[]).append(i)
def inside(P,x,y):
    e=np.roll(P,-1,0);k=(P[:,1]>y)!=(e[:,1]>y);return bool((k&(x<(e[:,0]-P[:,0])*(y-P[:,1])/np.where(e[:,1]==P[:,1],1e-9,e[:,1]-P[:,1])+P[:,0])).sum()%2)
T=Counter();lowest={};big=Counter()
for f in [int(x) for x in sys.argv[-1].split(',')]:
    s.frame_set(f);I=np.array(W.matrix_world.inverted());dg=bpy.context.evaluated_depsgraph_get()
    for i in dg.object_instances:
        o=i.object
        if o.type not in('MESH','CURVES') or o.name.startswith('Old city |'):continue
        if o.type=='MESH' and not len(o.data.vertices):continue
        m=I@np.array(i.matrix_world);b=np.array(o.bound_box)@m[:3,:3].T+m[:3,3];b*=1.5;lo,hi=b.min(0),b.max(0);c=(lo+hi)/2
        if (hi-lo)[:2].max()>250:
            if f==600:big[A(o.name)]+=0
            continue
        for k in cell.get((int(c[0]//100),int(c[1]//100)),()):
            r=R[k]
            if hi[2]>r['top']-.3 and lo[2]<r['top']+60 and inside(r['P'],c[0],c[1]):key=(A(o.name)[:50]);T[key]+=1;g=lo[2]-r['top'];lowest[key]=min(lowest.get(key,(1e9,)),(round(float(g),1),f,r['n'][11:16]))
    print('BO frame',f,round(time.time()-t0),'s',flush=True)
print('BO things lower than 60 m over a roof',len(T))
for k,c in T.most_common(40):print('BO on',c,k,'lowest point over the roof, frame, block',lowest[k])
