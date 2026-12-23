# A tall boot made over the real foot and calf: shaped last, soft folds at the ankle, stitched panels, sole with heel.
import bpy, math, numpy as np
from mathutils import Vector, noise
from kit import *
def ridge(p,seed):
    s=Vector((seed*7.3,seed*3.1,seed*5.7)); out=np.empty(len(p))
    for i,q in enumerate(p.tolist()): v=Vector(q)+s; out[i]=1-2*abs(noise.noise(v+noise.noise_vector(v*.6)*.6))**.8
    return out
def boot(tag,bv,bf,ok,ankle,knee,g,top,leather,sole_m,trim=None,gap=.006,vox=.0045,fold=.0030,rise=.030,under_=None):
    """bv,bf: posed body; ok: points of this lower leg and foot; top: height of the shaft"""
    V=bv; F=[f for f in bf if all(ok[i] for i in f)]; used=sorted({i for f in F for i in f}); mp={a:i for i,a in enumerate(used)}; o=mesh(f"boot {g}",V[used],[tuple(mp[i] for i in f) for f in F]); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary]); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
    p=co(o); toe=p[p[:,2]<.06]; d=unit(np.array((*(toe[np.argmax(np.linalg.norm(toe[:,:2]-ankle[:2],axis=1))]-ankle)[:2],0.))); s_=np.array((-d[1],d[0],0.)); a=(p-ankle)@d; amax=a.max(); n=normals(o); q=p+n*(gap+.004*sst(a,.10,.17))[:,None]; put(o,q); voxel(o,vox); e=edges(o); p=co(o); a=(p-ankle)@d; w=sst(a,.055,.12)*(p[:,2]<.09); p=relax(p,e,26,.15+.85*w); put(o,p)
    # the toes become one shaped toe cap: gently raised, rounded in plan
    T=of(o); f=sst(a,.02,.10)*(p[:,2]<.10); c=(p-ankle)@s_; p[:,2]=np.maximum(p[:,2],-.002); k=sst(a,amax-.075,amax+.010); mid_=np.median(c[(a>amax-.06)]) if (a>amax-.06).any() else 0; p+=np.outer(-(c-mid_)*.16*k,s_); p[:,2]+=.006*k; p[:,2]=np.where(p[:,2]<.012,.012-(.012-p[:,2])*.12,p[:,2]); p=relax(p,e,8,1.,.5)
    # slim shaft: evened out along the calf, a little room behind the ankle, folds across the instep
    z=p[:,2]; rest=p.copy(); ax=unit(knee-ankle); t=(p-ankle)@ax; w=sst(z,.10,.17); p=relax(p,e,40,w,.6); n=normals(o) if False else None; put(o,p); n=normals(o); r1=ridge(p*np.array((16.,16.,46.))+np.array((0,0,1.))*((p-ankle)@d)[:,None]*30,3+g); r2=ridge(p*np.array((9.,9.,17.)),9+g); amp=np.exp(-((z-.135)/.050)**2)*fold+np.exp(-((z-.36)/.12)**2)*fold*.30; p=p+n*(amp*r1+amp*.6*r2)[:,None]
    put(o,p); drop(o,co(o)[:,2]>top+rise*(((co(o)-ankle)@d)*18).clip(-1,1)); p=co(o); e=edges(o)
    lp=loops(o)[0]; tz=top+rise*(((p[lp]-ankle)@d)*18).clip(-1,1); p[lp,2]=tz; put(o,p); setrest(o,p); attr(o,"dust",np.clip(1.15-p[:,2]/.34,0,1)*.9)
    a=(p-ankle)@d; c=(p-ankle)@s_; z=p[:,2]; attr(o,"seam",c+.4*sst(a,-.01,.03)); attr(o,"seam2",z-(.050+.115*sst(a,-.045,.045)-.075*sst(a,.045,.135))); attr(o,"seam3",a-(amax-.070)-.35*np.abs(c)); attr(o,"seam4",z-(top+rise*(a*18).clip(-1,1)-.020)); o.data.materials.append(leather); lp3=p[lp]; o.name=f"boot {g}"; sub(o,1); thick(o,.0028)
    out=[o]
    if trim: out.append(tube(f"boot trim {g}",resample(lp3,.006,True)+0,.0034,trim,closed=True,seg=8))
    # sole: the outline of the boot near the ground, with a waist and a heel
    P=p[p[:,2]<.040]; u=(P-ankle)@d; v=(P-ankle)@s_; U=np.linspace(u.min()-.002,u.max()+.003,90); lo,hi=[],[]
    for x in U: q=np.abs(u-x)<.006; lo.append(v[q].min() if q.any() else np.nan); hi.append(v[q].max() if q.any() else np.nan)
    lo,hi=[np.interp(U,U[~np.isnan(y)],np.array(y)[~np.isnan(y)]) for y in(np.array(lo),np.array(hi))]; m=(lo+hi)/2; h=(hi-lo)/2; x=(U-U[0])/(U[-1]-U[0]); h=blur(h,9); h=h*np.sqrt(np.clip(1-((x-.15)/.15).clip(-1,0)**2,0,1))*np.clip(1-((x-.70)/.30).clip(0,1)**2.5,0,1)**.5; m=blur(m,9); ring=np.concatenate([np.stack([U,m+h],1),np.stack([U,m-h],1)[::-1][1:-1]]); ring3=resample(blur(np.c_[ring,np.zeros(len(ring))],3,0,True),.0035,True); cen=ring3.mean(0); nrm=unit(ring3-np.array([np.interp(ring3[:,0],U,U),np.interp(ring3[:,0],U,m),ring3[:,0]*0]).T+np.c_[(ring3[:,0]-cen[0])*.25,ring3[:,1]*0,ring3[:,1]*0]); xx=(ring3[:,0]-U[0])/(U[-1]-U[0]); arch=.0115*sst(xx,.27,.31)*(1-sst(xx,.45,.62))+.008*sst(xx,.45,.62)*(1-.0)+.004*sst(xx,.90,1.)
    rows=[]
    for zz,off in((.016,-.004),(.014,.0025),(.010,.0042),(.004,.0042),(.002,.0036),(.0,.0042),(-.006,.0044),(-1,.0036),(-2,.0010)):
        zb=-.022+arch*1.; zv=np.full(len(ring3),zz) if zz>-.5 else (zb+.0015 if zz==-1 else zb); q=ankle*np.array((1,1,0))+np.outer(ring3[:,0]+nrm[:,0]*off,d)+np.outer(ring3[:,1]+nrm[:,1]*off,s_); q[:,2]=np.maximum(zv,zb); rows.append(q)
    so=grid(f"boot sole {g}",np.stack(rows),sole_m,wrap=True); b=bmesh.new(); b.from_mesh(so.data); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary]); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(so.data); b.free(); setrest(so,co(so)); attr(so,"dust",np.full(len(so.data.vertices),.9)); out.append(so); return out
