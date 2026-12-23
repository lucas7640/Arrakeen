# Finds the fixed joints of the old rig from its motion, and lists the clasp and yoke hand parts. Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
root=D.objects['167 | Hayt'];N_=['Upper1','Upper-1','Fore1','Fore-1','Leg1','Leg-1','Boot1','Boot-1','Breath','Gaze','Focus','Gust','Hayt • grip'];keep=set()
def up(o):
    while o and o.name not in keep:
        keep.add(o.name);[up(c.target) for c in o.constraints if getattr(c,'target',None)];o=o.parent
E={n:D.objects['167 | '+n] for n in N_};[up(o) for o in E.values()]
for o in s.objects:
    if o.name not in keep:o.hide_viewport=True
fr=list(range(5761,6673,19));X={n:[] for n in N_}
for f in fr:
    s.frame_set(f);R=root.matrix_world.inverted()
    for n,o in E.items():X[n].append(np.array(R@o.matrix_world))
X={n:np.array(v) for n,v in X.items()}
def fix(A):
    a=np.concatenate(np.eye(3)-A[:,:3,:3]);b=np.concatenate(A[:,:3,3]);p,r,k,sv=np.linalg.lstsq(a,b,rcond=1e-4);return np.round(p,4).tolist(),'resid %.4f'%float(np.abs(a@p-b).max()),'sv',np.round(sv,2).tolist()
inv=np.linalg.inv
for n in ('Upper1','Upper-1','Leg1','Leg-1','Gaze'):print('JOINT',n,'vs root',fix(X[n]))
for c,p in (('Fore1','Upper1'),('Fore-1','Upper-1'),('Boot1','Leg1'),('Boot-1','Leg-1'),('Focus','Gaze'),('Gust','Gaze')):print('JOINT',c,'vs',p,fix(inv(X[p])@X[c]))
G=inv(X['Fore-1'])@X['Hayt • grip'];print('GRIP in forearm rest space, first/mid/last',[np.round(G[i],3).tolist() for i in (0,len(fr)//2,-1)],'spread',np.round(np.ptp(G,axis=0),3).tolist())
s.frame_set(6672)
for r in ('167 | Hayt • grip','167 | Paul • grip','167 | Glove','167 | Glove.001','167 | Arm','167 | Sleeve axis','167 | Paul • sleeve'):
    o=D.objects.get(r)
    if o:
        for c in [o]+list(o.children_recursive):print('TREE',r,'|',c.name,c.type,'par',c.parent.name if c.parent else '-',[(q.type,getattr(q,'target',None) and q.target.name) for q in c.constraints],'hid',c.hide_render,'dim m',(np.array(c.dimensions)*U).round(3).tolist(),'loc',np.round(np.array(c.matrix_local.translation),3).tolist())
print('done',round(time.time()-T0))