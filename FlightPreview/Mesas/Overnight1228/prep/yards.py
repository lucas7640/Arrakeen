# who or what stands in, walks or drives through the outline of the shared house models Store and Artisan, in the whole city at many frames. Read only.
import bpy,numpy as np,json,sys,time
from collections import Counter,defaultdict
s=bpy.context.scene;GROW=0;BIG=Counter();CT=Counter();W=bpy.data.objects['1.6.12 | World slide'];t0=time.time();FR=[int(x) for x in sys.argv[-1].split(',')];R=defaultdict(list);seen=Counter();small=Counter();H=None
for f in FR:
    s.frame_set(f);I=np.array(W.matrix_world.inverted());dg=bpy.context.evaluated_depsgraph_get();h=[];q=[];nm=[];big=[]
    for i in dg.object_instances:
        o=i.object
        if o.type not in('MESH','CURVES'):continue
        n=o.name;p=(i.parent.name if i.is_instance and i.parent else '-')
        if n.startswith('Module'):
            if H is None and n.split(' ')[-1][:-1] in('Store','Artisan'):h.append((n.split(' ')[-1],I@np.array(i.matrix_world)))
            continue
        if n.startswith('164 | ') or n.startswith(('Sand plain','Crescents','NJ |','Paul','Hayt','Focus')):continue
        m=I@np.array(i.matrix_world);B=np.array(o.bound_box);c=m@np.r_[(B.min(0)+B.max(0))/2,1];r=np.linalg.norm((m[:3,:3]*(B.max(0)-B.min(0))).T,axis=1).max()*1.5
        if r>60 or c[2]*1.5>25:
            if r>60 and f in(FR[0],FR[-1]) and o.type=='MESH':big.append((n,p,m,o.data))
            continue
        q.append((*c[:3],r));nm.append((n,p))
    if H is None:
        H=h;P=np.array([m[:3,3] for _,m in H])*1.5;V=np.array([np.linalg.inv(m) for _,m in H]);cell=defaultdict(list)
        for k,p in enumerate(P):cell[tuple((p[:2]//40).astype(int))].append(k)
    q=np.array(q)
    for k,(x,y,z,r) in enumerate(q):
        a,b=int(x*1.5//40),int(y*1.5//40)
        for u in(-1,0,1):
            for w in(-1,0,1):
                for j in cell.get((a+u,b+w),()):
                    l=(V[j]@np.array([x,y,z,1]))[:3]*1.5
                    CT['within 45 m of a house middle']+=abs(l[0])<45 and abs(l[1])<45
                    if abs(l[0])<24 and abs(l[1])<18 and l[2]<17:
                        key=(nm[k][1].split('•')[0][:40]+' > '+nm[k][0][:44]);R[key].append((f,H[j][0],*l.round(2).tolist(),round(float(r),2),*(np.array([x,y])*1.5).round().tolist()));seen[key]+=1
    if big:
        Hx=np.array([m[:2,3] for _,m in H])*1.5;G=set(map(tuple,np.concatenate([(Hx+[a,c_])//20 for a in(-20,0,20) for c_ in(-20,0,20)]).astype(int).tolist()))
        for n,p,m,me in big:
            v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])*1.5;v=v[(v[:,2]>.35)&(v[:,2]<14)]
            if not len(v):continue
            g=(v[:,:2]//20).astype(int);u,iv=np.unique(g,axis=0,return_inverse=True);ok=np.array([tuple(x) in G for x in u.tolist()])[iv.ravel()];v=v[ok]
            if not len(v):continue
            CT['large meshes with points near a house']+=1;ce=(v[:,:2]//40).astype(int);uc,ic=np.unique(ce,axis=0,return_inverse=True);ic=ic.ravel()
            for z,(a,c_) in enumerate(uc):
                w=v[ic==z]
                for j in {k for du in(-1,0,1) for dw in(-1,0,1) for k in cell.get((a+du,c_+dw),())}:
                    l=(np.c_[w/1.5,np.ones(len(w))]@V[j].T)[:,:3]*1.5;k=((np.abs(l[:,0])<23)&(np.abs(l[:,1])<17.3)&(l[:,2]<14)).sum()
                    if k:BIG[(n,p)]+=1;len(R[n])<4 and R[n].append((f,H[j][0],int(k),(H[j][1][:2,3]*1.5).round().tolist()))
        print('YARD large meshes',len(big))
    print('YARD frame',f,'things looked at',len(q),round(time.time()-t0),'s',flush=True)
for k,v in seen.most_common(40):print('YARD',v,k.encode('ascii','replace').decode(),'size',sorted({x[5] for x in R[k]})[:3],R[k][:3])
for k,v in BIG.most_common(30):print('YARD big',v,(k[0]+' < '+k[1]).encode('ascii','replace').decode(),R[k[0]][:3])
print('YARD control',dict(CT))
json.dump(R,open(__file__.replace('.py','.json'),'w'))
