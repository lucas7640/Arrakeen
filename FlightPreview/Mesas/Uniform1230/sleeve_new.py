# Paul's right upper sleeve, built properly. Before: one long strip of 30 cm faces from just above the elbow to an open ring, held unevenly by the arm, so it tore open when the arm bends.
# Now: rings every 1.2 cm from the elbow up, the folds run out softly, then round the shoulder. Below z 1.22 m nothing is touched (cuff, forearm, grip). The old mesh stays in the file.
import bpy,bmesh,math
import numpy as np
from mathutils import Vector
S=1.5
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0.,1.))
def order(vs,es):
    adj={v:[] for v in vs}
    for e in es:a,b=e.verts;adj[a].append(b);adj[b].append(a)
    L=[];left=set(vs)
    while left:
        k=next(iter(left));c=[k];left.discard(k);p=k
        while True:
            n=[x for x in adj[p] if x in left]
            if not n:break
            p=n[0];c.append(p);left.discard(p)
        L.append(c)
    return L
def smooth_ring(q,h=3):
    """the ring's shape without its small folds: points (n,2) in the plane across the arm"""
    d=np.linalg.norm(np.roll(q,-1,0)-q,axis=1);u=np.r_[0,np.cumsum(d)[:-1]]/d.sum()*2*np.pi;A=[np.ones_like(u)]
    for k in range(1,h+1):A+=[np.cos(k*u),np.sin(k*u)]
    A=np.array(A).T;return A@np.linalg.lstsq(A,q,rcond=None)[0],u
def build():
    D=bpy.data;o=D.objects['Paul | coat']
    if o.data.name.endswith('upper sleeve'):return
    rig=D.objects['Paul 1.6.2 rig'];iv=o.matrix_world.inverted()@rig.matrix_world;bone=lambda n:np.array(iv@rig.data.bones[n].head_local)*S;sh,el=bone('upperarm_r'),bone('lowerarm_r');ax=(sh-el)/np.linalg.norm(sh-el)
    old=o.data;old.use_fake_user=True;me=old.copy();me.name='Paul | coat | upper sleeve';o.data=me;G={g.name:g.index for g in o.vertex_groups};lo,up,cl=G['lowerarm_r'],G['upperarm_r'],G['clavicle_r']
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z*S>1.5],context='VERTS');bm.verts.ensure_lookup_table();dl=bm.verts.layers.deform.verify();keys=list(bm.verts.layers.shape.values())
    fl={n:bm.verts.layers.float.get(n) for n in('seam','seam2','dust')};vec={n:bm.verts.layers.float_vector.get(n) for n in('rest','rn')};n0=len(bm.verts)
    # even out how the arm holds the cloth above the elbow
    Z=np.array([v.co.z for v in bm.verts])*S;W=np.array([v[dl].get(lo,0.)/max(1e-6,v[dl].get(lo,0.)+v[dl].get(up,0.)) for v in bm.verts]);E=np.array([[e.verts[0].index,e.verts[1].index] for e in bm.edges]);deg=np.bincount(E.ravel(),minlength=n0);w=W.copy()
    for _ in range(80):w=.4*w+.6*(np.bincount(E[:,0],w[E[:,1]],n0)+np.bincount(E[:,1],w[E[:,0]],n0))/np.maximum(deg,1)
    m=sm((Z-1.22)/.06);W2=W*(1-m)+w*m
    for i in np.where(m>0)[0]:
        d=bm.verts[int(i)][dl];d.clear();d[lo]=float(W2[i]);d[up]=float(1-W2[i])
    med={n:float(np.median([v[l] for v in bm.verts if v.co.z*S>1.2])) for n,l in fl.items() if l}
    # the weave hangs on 'rest' (where the cloth lay when it was made, in metres): carry it on from the edge with the same turn and size, or a rough strip shows
    q_=[v for v in bm.verts if 1.27<v.co.z*S<1.5];A_=np.c_[np.array([v.co for v in q_]),np.ones(len(q_))];M_=np.linalg.lstsq(A_,np.array([v[vec['rest']] for v in q_]),rcond=None)[0][:3];U_,s_,V_=np.linalg.svd(M_);RT=U_@V_;M_=RT*S
    es=[e for e in bm.edges if e.is_boundary];vs={v for e in es for v in e.verts};L=[c for c in order(vs,es) if len(c)>50];assert len(L)==2,[len(c) for c in L]
    x=np.array([1.,0,0]);x-=ax*(x@ax);x/=np.linalg.norm(x);y=np.cross(ax,x)               # x: towards the neck
    z0=np.mean([v.co.z for c in L for v in c])*S;base=el+ax*((z0-el[2])/ax[2]);arm=float((sh-base)@ax);h=.012;R=.085;bend=math.radians(115);n=int((arm+R*bend+.10)/h);bk=np.array([0,1.,0]);bk-=ax*(bk@ax);bk/=np.linalg.norm(bk);bk=bk*.995+x*.10;bk/=np.linalg.norm(bk);sd=np.cross(ax,bk)          # bk: to the back and a little inwards
    def frame(s):                                                                         # middle line: up the arm, round the shoulder, on to the back
        a0=arm-.03
        if s<=a0:return base+ax*s,ax,bk
        t=min((s-a0)/R,bend);c=base+ax*a0+ax*R*math.sin(t)+bk*R*(1-math.cos(t));T=ax*math.cos(t)+bk*math.sin(t);N=bk*math.cos(t)-ax*math.sin(t);return c+T*max(0.,s-a0-R*bend),T,N
    ends=0
    for c in L:
        P=np.array([v.co for v in c])*S;d=P-base;q=np.c_[d@bk,d@sd];zz=d@ax;Q,u=smooth_ring(q);th=np.arctan2(Q[:,1],Q[:,0]);nr=Q/np.linalg.norm(Q,axis=1)[:,None];w0=np.array([v[dl].get(lo,0.) for v in c]);f0={k:np.array([v[l] for v in c]) for k,l in fl.items() if l};prev=c;r0=np.array([v[vec['rest']] for v in c]);rn0=np.array([v[vec['rn']] for v in c])
        for k in range(1,n+1):
            s=k*h;C,T,N=frame(s);a=float(sm(s/.15));fold=(.0042*np.sin(3*th+17*s+.6)+.003*np.sin(5*th-26*s+2.1)+.002*np.sin(8*th+31*s))*float(sm(s/.09));wide=1+.05*float(sm((s-arm+.05)/.12));pq=(q*(1-a)+Q*a)*wide+nr*fold[:,None];X=C+N*pq[:,:1]+sd*pq[:,1:]+T*(zz*(1-a))[:,None]
            new=[]
            for j,v in enumerate(prev):
                nv=bm.verts.new(X[j]/S,v);new.append(nv)
                for kk in keys:nv[kk]=Vector(X[j]/S)
                d_=nv[dl];d_.clear();b=float(sm((s-arm+.035)/.085));lw=float(w0[j]*(1-sm(s/.12)));d_[lo]=lw*(1-b);d_[up]=(1-lw)*(1-b);d_[cl]=b
                for nm,l in fl.items():
                    if l:nv[l]=float(f0[nm][j]*(1-a)+med[nm]*a)
                if vec['rest']:nv[vec['rest']]=Vector(r0[j]+((X[j]-P[j])/S)@M_)
                if vec['rn']:g_=(N*nr[j,0]+sd*nr[j,1])@RT;g_=g_*(1 if g_@rn0[j]>=0 else -1);b_=float(sm(s/.06));nv[vec['rn']]=Vector(rn0[j]*(1-b_)+g_*b_).normalized()
            m_=len(c);ref=next(f for f in prev[0].link_faces) if k==1 else None
            for j in range(m_):
                f=bm.faces.new((prev[j],prev[(j+1)%m_],new[(j+1)%m_],new[j]));f.smooth=True
                if ref:f.material_index=ref.material_index
            prev=new
        ends+=1
    bm.normal_update();bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces]);bad=sum(1 for e in bm.edges if len(e.link_faces)>2);bm.to_mesh(me);bm.free();me.update()
    print('SLEEVE rebuilt: rings',n,'layers',ends,'points',len(old.vertices),'->',len(me.vertices),'elbow hold evened by up to',round(float(abs(W2-W).max()),3),'bad edges',bad)
