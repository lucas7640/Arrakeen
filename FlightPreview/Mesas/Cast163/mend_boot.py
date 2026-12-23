# the left boot of the woman's suit came out broken: use the mirrored right one
import numpy as np, sys
a,b=sys.argv[sys.argv.index("--")+1:]; Z=dict(np.load(a))
for x in("boot","boot sole"):
    s,t=f"{x} -1",f"{x} 1"
    for k in [k for k in Z if k.startswith(t+"|")]: Z.pop(k)
    for k in [k for k in Z if k.startswith(s+"|")]:
        q=Z[k].copy(); r=k[len(s)+1:]
        if r=="v" or(r.startswith("a|") and q.ndim==2 and q.shape[1]==3): q=q*np.array((-1,1,1),q.dtype)
        elif r in("f","t"): q=q[:,::-1].copy()
        Z[t+"|"+r]=q
np.savez(b,**Z); print("MEND",len(Z["boot 1|v"]),Z["boot 1|v"].min(0).round(3),Z["boot 1|v"].max(0).round(3))
