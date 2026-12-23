# Exact fit of cockpit 2.4 to the film's airframe, what moves in the film's cockpit, and Paul's leaving the seat. Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
P=r'C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\Fleet116\Ornithopter24\Ornithopter_v24_cockpit_a.blend'
with D.libraries.load(P) as (a,b):b.collections=list(a.collections)
allc={o for c in b.collections if c for o in c.objects if o.name.startswith('C ')}
air=D.objects['Passage | Airframe'];cam=s.camera
s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def ctr(o,W):return np.mean([np.array(W@Vector(q)) for q in o.bound_box],0)
AI=air.matrix_world.inverted();X=[];Y=[];nm=[]
for o in sorted(allc,key=lambda o:o.name):
    q=D.objects.get(o.name[2:])
    if q and o.type=='MESH':X.append(ctr(o,o.matrix_basis));Y.append(ctr(q,AI@q.matrix_world));nm.append(o.name)
X=np.array(X);Y=np.array(Y);use=np.ones(len(X),bool)
for _ in range(4):
    x0=X[use].mean(0);y0=Y[use].mean(0);A=X[use]-x0;Bb=Y[use]-y0;u,sv,vt=np.linalg.svd(A.T@Bb);d=np.sign(np.linalg.det(vt.T@u.T));R=vt.T@np.diag([1,1,d])@u.T;k=(sv*[1,1,d]).sum()/(A**2).sum();r=np.linalg.norm((X-x0)@R.T*k+y0-Y,axis=1)*U;use=r<max(.003,np.median(r)*3)
t=y0-k*R@x0;print('FIT scale',round(k,5),'R',np.round(R,5).tolist(),'t',np.round(t,5).tolist(),'median mm',round(float(np.median(r))*1000,2),'used',int(use.sum()),'of',len(use));print('FIT far',[(nm[i],round(float(r[i]),3)) for i in np.argsort(-r)[:26] if r[i]>.004])
F=np.eye(4);F[:3,:3]=k*R;F[:3,3]=t;np.save(Path(__file__).resolve().parent/'cockpit_fit.npy',F)
film=[D.objects[o.name[2:]] for o in allc if o.name[2:] in D.objects]
def chain(o):
    r=[]
    while o:
        a=o.animation_data
        if a and (a.action or a.drivers):r.append(o.name+(' action' if a.action else '')+(' drivers %d'%len(a.drivers) if a.drivers else ''))
        if o.constraints:r.append(o.name+' con '+','.join(c.type for c in o.constraints))
        o=o.parent
    return tuple(r)
g={}
for o in film:g.setdefault(chain(o),[]).append(o.name)
for k_,v in g.items():print('MOVE',k_,len(v),v[:9])
hid={}
for o in film:
    a=o.animation_data
    if a and a.action:
        for l in a.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for f in cb.fcurves:
                        if 'hide' in f.data_path or 'scale' in f.data_path:hid.setdefault((f.data_path,tuple((int(p.co[0]),round(p.co[1],2)) for p in f.keyframe_points)[:6]),[]).append(o.name)
for k_,v in hid.items():print('HIDE',k_,len(v),v[:5])
yk=D.objects['168 | Steering yoke'];gl=D.objects['167 | Glove'];sw=[D.objects['Ornithopter 2.3 | Pilot seat']]
base=None;mx=0
for f in range(1,6200,40):
    s.frame_set(f);L=np.array(air.matrix_world.inverted()@yk.matrix_world);base=L if base is None else base;mx=max(mx,np.abs(L-base).max());E=Matrix((np.linalg.inv(base)@L).tolist())
    if f%400==1 or 5700<f:
        c=air.matrix_world.inverted()@cam.matrix_world;print('YOKE',f,'move mm',np.round((L-base)[:3,3]*1500,1).tolist(),'turn',[round(math.degrees(q),1) for q in E.to_euler()],'glove hid',gl.children[0].hide_render,'cam m',np.round(np.array(c.translation)*U,3).tolist(),'yaw %d pitch %d'%(math.degrees(c.to_euler()[1]),math.degrees(c.to_euler()[0])),'seat',np.round(np.array((air.matrix_world.inverted()@sw[0].matrix_world).to_euler())*57.3,1).tolist())
print('done',round(time.time()-T0))