# Materials for the temple beside the palace: deck stone recipes from RoyalPads\mats.py as own copies named "Temple | ...", with one painted map for
# wear and blown sand over the whole site (red = grime, green = scuffs, blue = sand), 0.8 m a pixel, own frame of roof.py.
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[2]/'RoyalPads'))
import bpy,mats,numpy as np
D=bpy.data
X0,Y0,W,H,PX=-600.,-1100.,1200.,1201.6,.8
def field(rg,ny,nx,sx,sy):
    """soft random clouds from 0 to 1; sx and sy = their size in metres"""
    fy=np.fft.fftfreq(ny,PX)[:,None];fx=np.fft.rfftfreq(nx,PX)[None];a=np.fft.irfft2(np.fft.rfft2(rg.normal(size=(ny,nx)))*np.exp(-2*np.pi**2*((sx*fx)**2+(sy*fy)**2)),s=(ny,nx));a/=a.std();return np.clip(.5+a*.22,0,1).astype('f')
def paint():
    nx,ny=round(W/PX),round(H/PX);x=X0+(np.arange(nx)+.5)*PX;y=Y0+(np.arange(ny)+.5)*PX;X,Y=np.meshgrid(x.astype('f'),y.astype('f'));A=np.abs(X);rg=np.random.default_rng(9);st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));g=lambda v,w:np.exp(-(v/w)**2)
    big=field(rg,ny,nx,24,24);mid=field(rg,ny,nx,7,7);wind=field(rg,ny,nx,17,6);small=field(rg,ny,nx,1.8,1.8);sy=field(rg,ny,nx,1.1,32);sx=field(rg,ny,nx,32,1.1);cloud=.5*big+.3*wind+.2*mid;grime=st(1-cloud,.48,.72)
    hall=(A<554.3)&(Y>-19.9);temple=(A<329.6)&(Y<-84.7)&(Y>-626);wing=(A>539.3)&~hall;court=~(hall|temple|wing);R=[0,0,0]
    # --- hall roof: sand behind the parapet, at the foot of the platforms and between them; the walks are swept by feet
    k=np.round(X/153.7);dx=np.abs(X-153.7*k);dy=np.abs(Y-40.1);out=np.maximum(dx-63,dy-42);on=out<-6;e=np.minimum.reduce([554.2-7-A,Y+12.7,92.9-Y]);gap=(dx>63)
    s=.05+.36*st(cloud,.44,.74)+(~on)*(.50*g(np.maximum(out,0),3.2)*st(wind,.30,.62)+.52*g(np.maximum(e,0),4.)*st(mid,.32,.64)+.16*gap*st(big,.4,.7))+on*(.34*g(out+6,3.)*st(mid,.40,.70)+.30*g(np.hypot(dx/47,(Y-25.1)/44)-1.02,.10)*(k!=0)*st(wind,.3,.65))
    c=np.hypot(X,Y-40.1);s=s-.22*g(c-17,5)*(k==0);walk=(~on)*g(dy-51.,5.);q=.40*walk*st(sx,.50,.80)+.42*(k==0)*on*(g(c-17,4)*st(small*.5+mid*.5,.38,.62)+(c>31)*(np.minimum(dx,dy)<4.5)*st(mid,.35,.6))
    f=.060*grime+.05*walk*st(1-sx,.45,.75);R=[r+v*hall for r,v in zip(R,(f,q,s-.12*walk))]
    # --- temple roof: a clean ring round the dome where people walk, sand behind the towers, in the corners and along the parapet
    r=np.hypot(X,Y+313.45);t=np.minimum(np.hypot(A-275,Y+127.7),np.hypot(A-275,Y+535));e=np.minimum(329.5-7-A,-84.8-7-Y);lee=np.maximum(g(A-275,24)*g(Y+127.7+44,22),g(A-275,24)*g(Y+535+44,22))
    s=.05+.38*st(cloud,.43,.73)+.55*g(np.maximum(e,0),4.5)*st(mid,.30,.62)+.40*g(np.maximum(t-33,0),4.)*st(wind,.30,.62)+.34*lee*st(wind,.3,.6)-.30*g(r-209,5.)+.22*g(r-223,7)*st(wind,.35,.65)
    q=.44*g(r-209,4.6)*st(small*.4+mid*.6,.36,.62);f=.055*grime+.05*g(r-209,6)*st(small,.5,.7);R=[a+v*temple for a,v in zip(R,(f,q,s))]
    # --- wings: sand along both parapets and round the towers, one worn path on the outer side past the doors
    n=np.round((53.85-Y)/65.27);t=np.hypot(A-569.35,Y-(53.85-65.27*n));e=np.minimum(597.-A,np.where(Y>-19.9,A-554.4,A-541.5));p=g(A-589.,2.6)
    s=.05+.32*st(cloud,.42,.72)+.52*g(np.maximum(e,0),3.2)*st(wind,.30,.62)+.34*g(np.maximum(t-19,0),3.)*st(mid,.32,.64)-.26*p;q=.50*p*st(sy,.42,.72);f=.055*grime+.055*p*st(1-sy,.45,.75);R=[a+v*wing for a,v in zip(R,(f,q,s))]
    # --- court walks: sand spills over the kerbs and lies along the walls; the middle stays clean
    d=np.minimum.reduce([np.abs(Y+35),np.abs(Y+72),np.where(Y<-82,np.abs(A-343),99),np.where(Y<-35,np.abs(A-526.2),99)]);w=np.minimum.reduce([np.abs(Y+23.3),np.abs(Y+82.3),np.where(Y<-82,np.abs(A-331.9),99),np.abs(A-537.2)]);mid_=g(np.minimum(np.abs(Y+29),np.abs(Y+77.5)),2.2)+g(A-532,2.2)+g(A-337.5,2.2)+(A<48)
    s=.08+.28*st(cloud,.44,.74)+.62*g(d,2.4)*st(wind,.25,.58)+.42*g(w,2.2)*st(mid,.35,.65)-.20*np.clip(mid_,0,1);q=.40*np.clip(mid_,0,1)*st(small*.4+mid*.6,.40,.64);f=.05*grime;R=[a+v*court for a,v in zip(R,(f,q,s))]
    a=np.stack([*[np.maximum(v,0) for v in R],np.ones_like(X)],-1).clip(0,1).astype('f');out=[]
    for m,v in(('Temple | wear and sand map',a),('Temple | no damp',np.tile(np.array([0,0,0,1],'f'),(4,4,1)))):
        i=D.images.new(m,v.shape[1],v.shape[0],alpha=False,float_buffer=False);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(v.ravel());i.update();i.pack();out.append(i)
    return out
def make():
    """names used by roof.py and detail.py"""
    I=paint();B=(X0,Y0,W,H);F=lambda n,d,m,l,**k:mats.stone('Temple | '+n,d,m,l,-9.,I,B,**k);S=lambda n,d,m,l,z=.35,**k:mats.stone('Temple | '+n,d,m,l,z,**k)
    keep=mats.SAND;mats.SAND=(.68,.46,.285);heap=mats.sand('Temple | blown sand');mats.SAND=keep     # as pale as the ground of the city
    n=mats.N('Temple | raked sand');k=n.ramp(n.add(n.attr('tone'),n.mul(n.add(n.noise(.9,5.,.6),-.5),.5)),.05,.85);c=n.mix(k,(.36,.215,.125),(.76,.53,.335));c=n.mix(n.ramp(n.noise(.035,4.),.35,.70,0.,.30),c,(.60,.40,.25));raked=n.finish(c,.95,normal=n.bump(n.noise(3.2,5.,.6),.03,.5),spec=.15,view=(.68,.46,.285))
    sand=((.30,.205,.135),(.47,.345,.235),(.60,.47,.335));path=((.40,.29,.195),(.57,.435,.305),(.69,.55,.405))
    return dict(stone=S('pale sandstone',*sand),pale=S('path sandstone, edges',*path,layers=.22,vary=.8),floor=F('pale sandstone, floors',(.31,.218,.146),(.485,.362,.252),(.61,.485,.350),layers=.2),paving=F('roof paving',(.225,.170,.120),(.375,.285,.202),(.49,.385,.285),layers=.15,vary=1.15),
        green=mats.stone('Temple | Atreides green granite',(.008,.026,.018),(.016,.052,.034),(.040,.100,.068),-9.,layers=.0,wet=.5,polish=.62,vary=.6,sandy=.7),bronze=mats.metal('Temple | aged bronze',(.088,.052,.026),(.30,.195,.100),.46,patina=(.034,.062,.047)),
        dark=mats.plain('Temple | deep joint',(.012,.010,.009),.9),joint=mats.plain('Temple | dust in the joints',(.105,.072,.046),.95),sand=heap,raked=raked,lamp=mats.lamp('Temple | shielded lamp',65.,(1.,.50,.19)),slot=mats.lamp('Temple | light slot',45.,(1.,.50,.19)),lit=mats.lamp('Temple | light in the hall',.38,(1.,.46,.17)))
