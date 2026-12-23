# Old clasp in Hayt's own space, and what hangs on which joint. Also saves every old joint matrix for the new rig. Renders nothing.
from pathlib import Path
HERE=Path(__file__).resolve().parent;exec((HERE/'lib.py').read_text('utf8'))
root=D.objects['167 | Hayt'];pr=D.objects['167 | Paul'];cam=s.camera
NM=['Upper1','Upper-1','Fore1','Fore-1','Leg1','Leg-1','Boot1','Boot-1','Breath','Gaze','Focus','Gust','Hayt • grip','Paul • grip','Finger 1 • Hayt','Curl 1 • Hayt','Finger 1 • Paul','Curl 1 • Paul','Hayt • thumb','Paul • sleeve']
E={n:D.objects['167 | '+n] for n in NM if '167 | '+n in D.objects};print('HAVE',list(E))
for o in root.children_recursive:
    if o.type!='EMPTY' and o.parent and not o.name.startswith('167'):print('HANG',o.name,'on',o.parent.name,'hid',o.hide_render)
keep=set()
def up(o):
    while o and o.name not in keep:keep.add(o.name);[up(c.target) for c in o.constraints if getattr(c,'target',None)];o=o.parent
[up(o) for o in [*E.values(),root,pr,cam]]
for o in s.objects:
    if o.name not in keep:o.hide_viewport=True
fr=np.arange(5761,6673);X={n:np.zeros((len(fr),4,4)) for n in list(E)+['cam','paulroot','rootw']}
for i,f in enumerate(fr):
    s.frame_set(int(f));R=root.matrix_world.inverted()
    for n,o in E.items():X[n][i]=np.array(R@o.matrix_world)
    X['cam'][i]=np.array(R@cam.matrix_world);X['paulroot'][i]=np.array(R@pr.matrix_world);X['rootw'][i]=np.array(root.matrix_world)
np.savez(HERE/'work/oldrig.npz',fr=fr,**{k.replace(' ','_').replace('•','o'):v for k,v in X.items()})
for f in (6400,6520,6540,6550,6560,6570,6580,6590,6600,6620,6672):
    i=f-5761;r=lambda n:np.round(X[n][i][:3,3],3).tolist()
    e=Matrix(X['cam'][i].tolist()).to_euler();print('CLASP',f,'hayt',r('Hayt • grip'),'paul',r('Paul • grip'),'paul sleeve',r('Paul • sleeve') if 'Paul • sleeve' in E else '','cam',r('cam'),[round(math.degrees(q)) for q in e],'paulroot',r('paulroot'),[round(math.degrees(q)) for q in Matrix(X['paulroot'][i].tolist()).to_euler()])
for n in ('Hayt • grip','Paul • grip','Finger 1 • Hayt','Finger 1 • Paul'):print('AXES',n,np.round(X[n][-1][:3,:3],2).tolist())
for n in ('Gaze','Focus','Breath'):print('TURN',n,[round(math.degrees(max(abs(Matrix(m4.tolist()).to_euler()[k]) for m4 in X[n])),1) for k in range(3)])
print('done',round(time.time()-T0))