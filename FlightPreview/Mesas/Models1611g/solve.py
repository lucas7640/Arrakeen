# Where both wrists go so that the two forearms lie side by side. Writes clasp.json. Pure numbers.
import json,sys,math,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent/'clasp.json';J=json.loads(P.read_text('utf8'));past,d,zc=map(float,sys.argv[1:4])
u=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def bend(sh,L1,L2,p,pole):
    q=p-sh;l=min(np.linalg.norm(q),(L1+L2)*.998);e=u(q);x=(L1*L1-L2*L2+l*l)/(2*l);h=math.sqrt(max(L1*L1-x*x,0));v=np.asarray(pole,float);v=u(v-e*(v@e));return sh+e*x+v*h
hs=np.array([-.155,-.016,1.024]);ps=np.array([.145,-.472,.966]);C=np.array([0,-.22,zc]);a=u([.62,-.78,0])
for _ in range(60):
    nn=u([-a[1],a[0],0]);hw=C+a*past/2-nn*d/2;pw=C-a*past/2+nn*d/2;he=bend(hs,.187,.190,hw,J['hayt_pole']);pe=bend(ps,.173,.178,pw,J['paul_pole']);b=u(u(hw-he)-u(pw-pe));a=u(a*.7+b*.3)
dn=np.array([0,0,-1.]);ac=lambda f:u(dn-f*(dn@f)).tolist()
J.update(hayt_wrist=hw.tolist(),paul_wrist=pw.tolist(),hayt_forward=a.tolist(),paul_forward=(-a).tolist(),hayt_across=ac(a),paul_across=ac(-a));P.write_text(json.dumps(J),'utf8')
print('SOLVE axis',a.round(3),'hayt wrist',hw.round(3),'elbow',he.round(3),'paul wrist',pw.round(3),'elbow',pe.round(3),'angle between forearms',round(math.degrees(math.acos(np.clip(u(hw-he)@-u(pw-pe),-1,1))),1))