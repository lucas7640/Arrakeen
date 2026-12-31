# Works the bones, muscles and fine lines of a man of about 40 into the new head, and gives the skin some life. Never saves over the input.
# blender -b --factory-startup BALD.blend --python-exit-code 1 --python sculpt.py -- OUT.blend
import bpy, sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import sub, sst, normals, attr, blur, edges, field
OUT=sys.argv[sys.argv.index("--")+1]; D=bpy.data; U=1.5
if os.path.exists(OUT): raise SystemExit("exists already: "+OUT)
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
hd=D.objects["Hayt | head"]; sub(hd,1); q=co(hd); e=co(D.objects["Hayt | eyes"]); x0=(e[:,0].min()+e[:,0].max())/2; ce=[(p.min(0)+p.max(0))/2 for p in(e[e[:,0]>x0],e[e[:,0]<=x0])]; mid=(ce[0]+ce[1])/2; ln=ce[0]-ce[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
l=((q-mid)*U)@RZ; X,Y,Z=l.T; ax=np.abs(X); s_=np.sign(X); front=1-sst(Y,.045,.075); G=lambda v,s:np.exp(-(v/s)**2); n0=normals(hd)
# ---------------------------------------------------------------- bones and muscles, millimetres along the skin's normal; left and right differ a little, as on anybody
side=np.where(X>0,1.,.86); H=np.zeros(len(q))
def bump(mm,x,z,sx,sz,tilt=0.,y1=.06):
    global H
    dx,dz=ax-x,Z-z; c,s=math.cos(tilt),math.sin(tilt); u,v=dx*c+dz*s,-dx*s+dz*c; H+=mm*np.exp(-(u/sx)**2-(v/sz)**2)*(1-sst(Y,y1,y1+.03))*side
bump(1.5,.052,-.0220,.0150,.0075,-.35)                      # cheekbone, falling towards the nose
bump(-1.7,.049,-.0540,.0095,.0170,-.30)                     # hollow under it
bump(1.3,.0580,-.0900,.0110,.0110,0.,.075)                  # chewing muscle at the corner of the jaw
bump(.9,.0150,-.1120,.0080,.0080)                           # chin, two soft pads
bump(-.6,.0000,-.1140,.0030,.0070)
bump(.8,.0130,.0140,.0060,.0045,.5)                         # frowning muscle at the inner end of the brow
bump(-.6,.0000,.0150,.0034,.0080)
bump(.7,.0420,.0190,.0100,.0040,.12)                        # outer rim of the eye socket
bump(-.9,.0660,.0220,.0120,.0170,0.,.07)                    # temple
bump(-.5,.0180,-.0150,.0060,.0060,.6)                       # tear trough
bump(.5,.0055,-.0630,.0022,.0060); bump(-.5,.0000,-.0630,.0024,.0065)      # groove above the lip
ed=edges(hd); H=field(H,ed,6)
q=q+n0*(H/1000/U)[:,None]; hd.data.vertices.foreach_set("co",q.astype("f").ravel()); hd.data.update()
# ---------------------------------------------------------------- lines as real relief
l=((q-mid)*U)@RZ; P2=l[:,[0,2]]; h=np.zeros(len(q)); rng=np.random.default_rng(41)
def line(pts,wd,dep,wob=.0004):
    global h
    p=np.array(pts,float)+rng.normal(0,.0006,(len(pts),2)); u=np.linspace(0,len(p)-1,40); c=np.stack([np.interp(u,np.arange(len(p)),p[:,k]) for k in(0,1)],1); c=blur(c,24); c[:,1]+=wob*np.sin(np.linspace(0,9,40)+rng.uniform(0,6)); near=(np.abs(P2-c.mean(0)).max(1)<.055)&(l[:,1]<.055); ix=np.nonzero(near)[0]; d=np.linalg.norm(P2[ix][:,None]-c[None],axis=2); k=d.argmin(1); a=k/39; f=sst(a,0,.22)*(1-sst(a,.74,1.))*(.75+.25*np.sin(a*17+rng.uniform(0,6))); d=d[np.arange(len(ix)),k]; h[ix]+=f*dep*(-G(d,wd)+.35*G(d-wd*2.1,wd*1.2))
for z,x,d in((.0350,.036,.00026),(.0440,.040,.00034),(.0525,.034,.00024)): line([(-x,z-.0025),(-x*.5,z+.0012),(0,z-.0008),(x*.5,z+.0014),(x,z-.0020)],.0011,d)
for g in(1,-1):
    for a_ in(((.0505,.0040),(.0560,.0085),(.0610,.0130)),((.0515,-.0010),(.0580,-.0008),(.0645,.0013)),((.0505,-.0060),(.0560,-.0098),(.0610,-.0145))): line([(g*x,z) for x,z in a_],.00085,.00030*(1 if g>0 else .8),.0002)
    line([(g*.0060,.0100),(g*.0072,.0180),(g*.0064,.0270)],.0012,.00034*(1 if g>0 else .7),.0002); line([(g*.0185,-.0140),(g*.0290,-.0185),(g*.0410,-.0135)],.0014,.00028); line([(g*.0195,-.0480),(g*.0260,-.0575),(g*.0310,-.0680),(g*.0330,-.0780)],.0022,.00055)
v=q+normals(hd)*(h/U)[:,None]; hd.data.vertices.foreach_set("co",v.astype("f").ravel()); hd.data.update(); attr(hd,"line",np.clip(-h/.00040,0,1)); print("SCULPT bones mm",H.min().round(2),H.max().round(2),"lines mm",(h.min()*1000).round(2),"points",len(q))
# lashes and lids stay as they are: nothing above moves the skin close to the eyes by more than this
k=(np.hypot(ax-.031,(Z)/.7)<.018)&(Y<.02); print("SCULPT near the eyes mm",np.abs(H[k]).max().round(2))
# ---------------------------------------------------------------- skin: redder where blood is near, uneven tan, faint freckles, darker in the lines
m=hd.data.materials[0]; nt=m.node_tree; N=nt.nodes; L=nt.links.new; p=next(x for x in N if x.type=="BSDF_PRINCIPLED"); src=p.inputs["Base Color"].links[0].from_socket
def mixc(fac,a,c): x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; L(fac,x.inputs[0]); L(a,x.inputs[6]); x.inputs[7].default_value=(*c,1); return x.outputs[2]
def at_(nme,k): a=N.new("ShaderNodeAttribute"); a.attribute_name=nme; x=N.new("ShaderNodeMath"); x.operation="MULTIPLY"; L(a.outputs["Fac"],x.inputs[0]); x.inputs[1].default_value=k; return x.outputs[0]
def spots(sc_,lo,hi,k): t=N.new("ShaderNodeTexCoord"); x=N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=sc_; x.inputs["Detail"].default_value=5; L(t.outputs["Object"],x.inputs["Vector"]); r=N.new("ShaderNodeMapRange"); r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[4].default_value=lo,hi,k; L(x.outputs[0],r.inputs[0]); return r.outputs[0]
c=mixc(at_("warm",.26),src,(1.02,.76,.66)); c=mixc(spots(34.,.45,.72,.42),c,(.87,.77,.71)); c=mixc(spots(330.,.60,.74,.45),c,(.80,.64,.54)); lip=np.exp(-((ax/.0290)**4+((Z+.0790)/.0105)**4))*(Y<.0); attr(hd,"lip",lip); c=mixc(at_("lip",.85),c,(.80,.80,.80)); c=mixc(at_("line",.32),c,(.80,.62,.54)); L(c,p.inputs["Base Color"])
m.name="Hayt skin, face 2"
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SCULPT saved",flush=True)

