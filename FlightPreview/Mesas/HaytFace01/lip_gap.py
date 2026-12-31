# Where the nose ends and the mustache begins, in eye coordinates (mm). Saves nothing. blender -b FIG.blend --python lip_gap.py
import bpy, math, numpy as np
D=bpy.data; U=1.5
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
e=co(D.objects["Hayt | eyes"]); x0=(e[:,0].min()+e[:,0].max())/2; ce=[(p.min(0)+p.max(0))/2 for p in(e[e[:,0]>x0],e[e[:,0]<=x0])]; mid=(ce[0]+ce[1])/2; ln=ce[0]-ce[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
l=((co(D.objects["Hayt | head"])-mid)*U)@RZ*1000
b=D.objects["Hayt | beard hairs"].data; n=len(b.points); q=np.empty(n*3,"f"); b.attributes["position"].data.foreach_get("vector",q); q=((q.reshape(-1,3)-mid)*U)@RZ*1000; r=q.reshape(len(b.curves),-1,3)[:,0]
for x in (0,5,10,15,20,25,30):
    k=(np.abs(np.abs(l[:,0])-x)<.8)&(l[:,1]<10)&(l[:,2]<-44)&(l[:,2]>-72); z=l[k,2]; y=l[k,1]; prof=[(a,round(float(y[np.abs(z-a)<.7].min()),1)) for a in range(-46,-72,-2) if (np.abs(z-a)<.7).any()]
    m=(np.abs(np.abs(r[:,0])-x)<1.5)&(r[:,2]>-72)&(r[:,1]<20); print("GAP x",x,"roots",int(m.sum()),"top of the mustache z",np.percentile(r[m,2],(99,90,50)).round(1).tolist() if m.any() else None,"| skin z,y",prof)
