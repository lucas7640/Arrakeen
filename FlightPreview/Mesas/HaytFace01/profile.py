# Changes the side view only: points move forward and back (depth), so the face from the front keeps its outline. Never saves over the input.
# General traits asked for by Lucas on 2026-12-30: sloping forehead, stronger brow, a step in at the top of the nose, straight nose with a soft tip, firm chin, long jaw. Not traced from anybody.
# blender -b --factory-startup BARE.blend --python-exit-code 1 --python profile.py -- OUT.blend
import bpy, sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import sst, blur
OUT=sys.argv[sys.argv.index("--")+1]; D=bpy.data; U=1.5
if os.path.exists(OUT): raise SystemExit("exists already: "+OUT)
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
hd=D.objects["Hayt | head"]; q=co(hd); e=co(D.objects["Hayt | eyes"]); x0=(e[:,0].min()+e[:,0].max())/2; ce=[(p.min(0)+p.max(0))/2 for p in(e[e[:,0]>x0],e[e[:,0]<=x0])]; mid=(ce[0]+ce[1])/2; ln=ce[0]-ce[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
l=((q-mid)*U)@RZ*1000; X,Y,Z=l.T; ax=np.abs(X); G=lambda v,c,s:np.exp(-((v-c)/s)**2); zz=np.arange(80,-126,-2.)
def outline(l_): k=np.abs(l_[:,0])<2.2; a,b=l_[k,2],l_[k,1]; return np.array([b[np.abs(a-z)<1.1].min() if (np.abs(a-z)<1.1).any() else np.nan for z in zz])
p0=outline(l); front=1-sst(Y,25,75)
dy=np.zeros(len(l)); dz=np.zeros(len(l))
dy+=8.5*np.clip((Z-30)/46,0,1)**1.35*(1-sst(Y,30,95))                                          # forehead leans back
dy-=1.9*G(Z,27,9.5)*np.exp(-(ax/42)**4)*front; dy+=1.3*G(Z,14.5,4.)*np.exp(-(ax/20)**4)*front                          # brow ridge
dy+=2.2*G(Z,3.5,6.5)*np.exp(-(X/9)**2)*front                                         # step in at the top of the nose
zl=np.array((-4.,-30.)); yl=np.interp(-zl,-zz,p0); want=lambda z:np.interp(-z,-zl,(yl[0]+.6,yl[1]-.4)); have=np.interp(-Z,-zz,blur(p0,2)); on=sst(Z,-32,-27)*(1-sst(Z,-7,0)); dy+=(want(Z)-have)*on*np.exp(-(X/8)**2)*(Y<5)      # the bridge is one straight line
dy-=1.0*G(Z,-38,6)*np.exp(-(X/9)**2)*(Y<0); dy+=1.6*G(Z,-51,4.5)*np.exp(-(X/9)**2)*(1-sst(Y,-34,-30)); dz+=2.4*G(Z,-50,9)*np.exp(-(X/13)**2)*(1-sst(Y,-24,-10))      # soft tip, underside a little higher
dy-=1.0*G(Z,-87,5)*np.exp(-(ax/22)**4)*front                                       # lower lip under the upper one
dy-=4.2*G(Z,-113,12)*np.exp(-(ax/27)**2)*(1-sst(Y,5,45))                           # chin in line with the lips
dy+=.5*G(Z,-98,4)*np.exp(-(ax/16)**2)*front
dy+=3.5*G(Z,-88,16)*G(Y,34,20)*(ax>35)                                             # the corner of the jaw sits further back
keep=1-np.maximum.reduce([np.exp(-(((ax-31)/17)**2+((Z-0)/8.5)**2)**2)])*(Y<25); dy*=keep; dz*=keep          # lids and lashes stay
n=l.copy(); n[:,1]+=dy; n[:,2]+=dz; p1=outline(n); print("PROFILE z, before, after",[(int(z),round(float(a),1),round(float(b),1)) for z,a,b in zip(zz,p0,p1)][::2])
v=(n/1000)@RZ.T/U+mid; hd.data.vertices.foreach_set("co",v.astype("f").ravel()); hd.data.update(); low=Z<-135; print("PROFILE depth mm",dy.min().round(1),dy.max().round(1),"up",dz.max().round(1),"| near the lids",np.abs(dy[(np.hypot((ax-31)/15,Z/7)<1)&(Y<20)]).max().round(2),"| neck",np.abs(dy[low]).max().round(2))
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("PROFILE saved",flush=True)

