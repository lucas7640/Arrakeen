# Motion check on the saved 1.6.11c file. Reads evaluated geometry from Blender, renders and saves nothing.
import bpy,sys,json,time,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from motion import *
D=bpy.data;s=bpy.context.scene;U=1.5;O0=np.array([7.5,8124.72,0]);T=time.time()
assert Path(D.filepath).stem=='Arrakis_1_6_11c2_Bazaar'
rows=sorted(D.collections['446 | Palace souk • cross streets'].objects,key=lambda o:o.name)
def co(me):
    a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)*U
def at(me,k):
    a=np.empty(len(me.vertices),'f');me.attributes[k].data.foreach_get('value',a);return a.astype(float)
# Work in memory with only the market and camera visible, so frame changes are quick.
wards=[o for o in s.objects if o.name in('Palace • Bazaar2','Palace • Bazaar5')]
extra=[D.objects['Bazaar | Pavilion streamers'],D.objects['Bazaar | Stallholders']]
keep={o.name for o in rows+wards+extra}|{s.camera.name,'Passage | Airframe'}
hidden=0
for o in s.objects:
    if o.name not in keep:o.hide_viewport=True;hidden+=1
rest={o.data.name:co(o.data) for o in rows};W={o.name:np.array(o.matrix_world) for o in rows}
att={n:(at(D.meshes[n],'Bazaar lift'),at(D.meshes[n],'Bazaar swing'),at(D.meshes[n],'Bazaar phase')) for n in rest}
tp=2*np.pi
def predict(o,t):
    n=o.data.name;v=rest[n];l,sw,ph=att[n];M=W[o.name];w=(v/U@M[:3,:3].T+M[:3,3])*U
    g,al=gust(w[:,:2],t);d=np.zeros_like(v)
    up=l*(g*(.72+.28*np.sin(tp*(t*BILLOW_HZ-al/BILLOW_M)+ph))-CALM*.72)
    lee=.65+.35*np.sign(sw)*(M[:2,1]@np.array(WIND))
    out=sw*g*(.5+.5*np.sin(tp*(t*FLAP_HZ-al/FLAP_M)+1.7*ph))*lee
    d[:,1]=out;d[:,2]=up+RISE*out**2;return d
frames=[1,1351,3562,3757,3865,3917,3929,3941,3953,3965,3974,3989,4001,4129,5560,6672]
R=dict(frames=frames);formula=0;fixed=0;peak=np.zeros(99);cover=[];lowest=9;crack=0;down=0;roofs={1:0.,2:0.,4:0.};cam={}
welds={}
for n,v in rest.items():
    c=np.where(att[n][0]!=0)[0];k=np.round(v*500).astype(int);_,first,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);welds[n]=first[inv.ravel()]
sway=[];allv=[];vend=[];strm=[];gazes=[]
for f in frames:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();t=(f-1)/24;mv=[]
    for i,o in enumerate(rows):
        n=o.data.name;v=co(o.evaluated_get(dg).data);d=v-rest[n]
        assert len(v)==len(rest[n]) and np.isfinite(v).all()
        formula=max(formula,abs(d-predict(o,t)).max())
        l,sw,_=att[n];still=(l==0)&(sw==0);fixed=max(fixed,np.linalg.norm(d[still],axis=1).max())
        m=np.linalg.norm(d,axis=1);peak[i]=max(peak[i],m.max());mv.append(m.max());down=min(down,d[:,2].min())
        cloth=(l!=0)|(sw!=0);lowest=min(lowest,v[cloth,2].min())
        quad=cloth;crack=max(crack,np.linalg.norm(d[quad]-d[welds[n][quad]],axis=1).max())
        used=0
        for c in o['tent spans']:
            xc=(used+c/2-3)*5.5;used+=c;j=abs(rest[n][:,0]-xc)<c*2.75-.1;roofs[c]=max(roofs[c],m[j].max())
    cover.append([f,round(float(np.mean(mv)),3),round(float(np.max(mv)),3),int(np.sum(np.array(mv)>.15))])
    e=extra[0].evaluated_get(dg).data;strm.append(co(e)@np.eye(3))
    q=[np.array(k.matrix_world) for k in dg.object_instances if k.is_instance and k.parent and k.parent.original==extra[1]];vend.append(np.array(q))
    if f in(1,3941,3974):
        z=[np.array([c.co for c in k.object.data.vertices])[:,2]*U for k in dg.object_instances if k.is_instance and k.parent and k.parent.original==wards[0]]
        gazes.append((len(z),np.array(z)))
    c=s.camera.evaluated_get(dg);cam[f]=(np.array(c.matrix_world),c.data.lens,c.data.sensor_width,c.data.shift_x,c.data.shift_y)
R.update(formulaErrorM=formula,fixedVertexErrorM=fixed,maxDownwardM=-down,lowestMovingClothM=lowest,seamOpeningM=crack,rowsMoving=int((peak>.05).sum()),peakByCanopyM={k:round(v,3) for k,v in roofs.items()},perFrame_mean_max_rowsOver15cm=cover)
# Neighbourhood modules
R['wardPalaceInstances']=gazes[0][0];zz=np.array([g[1] for g in gazes]);R['wardPeakM']=float(np.ptp(zz,0).max());mod=co(D.objects['Module • Bazaar2'].data)[:,2];lf=at(D.objects['Module • Bazaar2'].data,'Bazaar lift')
R['wardFixedErrorM']=float(abs(zz[...,lf==0]-mod[lf==0]).max());R['wardTimingsDiffer']=int(len({tuple(z.round(3)) for z in gazes[1][1]}))
# Row to row clearance: distance between moving cloth corners of different rows in plan
B=[]
for o in rows:
    n=o.data.name;v=rest[n].copy();v[:,1]+=att[n][1]*1.0;M=W[o.name];q=(v/U@M[:3,:3].T+M[:3,3])*U;x=abs(rest[n][:,1])>2.9;B.append(q[x][:,:2])
near=9e9
for i in range(99):
    for j in range(i+1,99):
        if np.linalg.norm(W[rows[i].name][:2,3]-W[rows[j].name][:2,3])*U>45:continue
        a=B[i][::3];b=B[j][::3];near=min(near,np.sqrt(((a[:,None]-b[None])**2).sum(-1)).min())
R['closestRowsAtFullSwingM']=float(near)
# Streamers: fixed hoist, length, height over the roof directly below
S=np.array(strm);k=SEG+1;S=S.reshape(len(frames),45,2,k,3);hoist=S[:,:,:,0];R['streamerHoistDriftM']=float(np.ptp(hoist,0).max())
mid=S.mean(2);ln=np.linalg.norm(np.diff(mid,axis=2),axis=-1).sum(-1);R['streamerLengthM']=[float(ln.min()),float(ln.max())];R['streamerTipTravelM']=float(np.linalg.norm(np.ptp(mid[:,:,-1],0),axis=-1).max())
from mathutils.bvhtree import BVHTree
from mathutils import Vector
clear=9;hits=0;big=[o for o in rows if 4 in o['tent spans']]
owner=[min(big,key=lambda o:np.linalg.norm(W[o.name][:2,3]*U-mid[0,j,0,:2])) for j in range(45)]
for fi,f in enumerate(frames):
    if f not in(1,3865,3929,3953,3974,4001):continue
    t=(f-1)/24;trees={}
    for j in range(45):
        for o in [o for o in rows if np.linalg.norm(W[o.name][:2,3]*U-mid[0,j,0,:2])<32]:
          M=W[o.name]
          if o.name not in trees:
            v=(rest[o.data.name]+predict(o,t))/U@M[:3,:3].T+M[:3,3];trees[o.name]=BVHTree.FromPolygons((v*U).tolist(),[tuple(p.vertices) for p in o.data.polygons])
          for q in S[fi,j].reshape(-1,3)[[x for x in range(2*k) if x%k>=2]]:
            h=trees[o.name].find_nearest(Vector(q));clear=min(clear,h[3]);
            up=trees[o.name].ray_cast(Vector(q),Vector((0,0,1)));hits+=up[0] is not None
R['streamerClosestToAnyRowM']=float(clear);R['streamerPointsUnderCloth']=hits
# Stallholders: feet, travel, and distance to the stall around them
V=np.array(vend);R['stallholders']=V.shape[1];R['stallholderFootHeightM']=[float(V[:,:,2,3].min()*U),float(V[:,:,2,3].max()*U)];R['stallholderTravelM']=float(np.linalg.norm(np.ptp(V[:,:,:2,3],0),axis=-1).max()*U)
# The stall row is the one whose local axes put the person behind a counter. Person is 0.63 x 0.44 m, measured at the feet.
body=9;inv={n:np.linalg.inv(M) for n,M in W.items()};found=0
for j in range(V.shape[1]):
    loc={n:(I@np.r_[V[0,j,:3,3],1])[:2]*U for n,I in inv.items()};n=[n for n,q in loc.items() if abs(q[0])<16.6 and abs(q[1]-VENDOR_Y)<.05];assert len(n)==1;found+=1
    for fi in range(len(frames)):
        x,y=(inv[n[0]]@np.r_[V[fi,j,:3,3],1])[:2]*U;x=((x+16.5)%5.5)-2.75;R0=.32   # any facing
        body=min(body,y+.62-R0,1.62-y-R0,np.hypot(abs(x)-2.07,y-.65)-.46-R0,np.hypot(abs(x)-2.75,y)-.23-R0)
R['stallholdersPlacedBehindCounters']=found
R['stallholderGapToFittingsM']=float(body)
# Camera frustum, using the saved active camera
vis={}
P0=np.array([W[o.name]@np.array([0,0,4/U,1]) for o in rows])
for f,(M,lens,sw,sx,sy) in cam.items():
    q=P0@np.linalg.inv(M).T;d=-q[:,2];x=q[:,0]/d*lens/sw+.5-sx;y=q[:,1]/d*lens/sw*16/9+.5-sy*16/9
    ok=(d>0)&(x>0)&(x<1)&(y>0)&(y<1);vis[f]=[int(ok.sum()),round(float((lens/sw*1920/(d*U))[ok].max()),2) if ok.any() else 0]
R['rowsInFrame_and_pixelsPerMetre']=vis
R['seconds']=round(time.time()-T,1)
(P/'verified.json').write_text(json.dumps(R,indent=1,default=float));print(json.dumps(R,indent=1,default=float))
