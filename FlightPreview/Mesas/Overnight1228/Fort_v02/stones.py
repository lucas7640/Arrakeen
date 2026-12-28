# Materials for the North Fort: deck stone recipes from RoyalPads\mats.py as own copies named "Fort | ...", with one painted map for
# wear and blown sand over the whole site (red = grime, green = scuffs, blue = sand), 0.6 m a pixel. Names without "yard" are for the roofs and walls.
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[2]/'RoyalPads'))
import bpy,mats,numpy as np
D=bpy.data
X0,Y0,W,H,PX=-560.,-750.,1120.,1260.,.6
def field(rg,ny,nx,sx,sy):
    """soft random clouds from 0 to 1; sx and sy = their size in metres"""
    fy=np.fft.fftfreq(ny,PX)[:,None];fx=np.fft.rfftfreq(nx,PX)[None];a=np.fft.irfft2(np.fft.rfft2(rg.normal(size=(ny,nx)))*np.exp(-2*np.pi**2*((sx*fx)**2+(sy*fy)**2)),s=(ny,nx));a/=a.std();return np.clip(.5+a*.22,0,1).astype('f')
def paint():
    nx,ny=int(W/PX),int(H/PX);x=X0+(np.arange(nx)+.5)*PX;y=Y0+(np.arange(ny)+.5)*PX;X,Y=np.meshgrid(x.astype('f'),y.astype('f'));A=np.abs(X);rg=np.random.default_rng(5);st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));g=lambda v,w:np.exp(-(v/w)**2)
    big=field(rg,ny,nx,22,22);mid=field(rg,ny,nx,6,6);wind=field(rg,ny,nx,16,5);small=field(rg,ny,nx,1.6,1.6);sy=field(rg,ny,nx,.9,30);sx=field(rg,ny,nx,30,.9);cloud=.5*big+.3*wind+.2*mid
    roof=(A>84)&(A<516)&(np.abs(Y)<154);r=np.minimum(np.hypot(A-155,Y+10),np.hypot(A-305,Y+10));lane=np.maximum(st(35.-np.abs(A-155),0,4),st(35.-np.abs(A-305),0,4))*st(-Y,-31,-20)
    # --- roofs: wing beats sweep the pads and lanes clean and push the sand into a rim round them; it stays along the edges and behind the galleries
    edge=np.minimum.reduce([A-91.,509.-A,Y+147.5,147.5-Y,(A-91+Y+124+147.5-124)*.707-10,(509-A+Y+147.5)*.707-10]);back=(Y>119)
    swept=st(r,44,66)*(1-.75*lane);s=(.05+.42*st(cloud,.42,.72))*swept+.62*g(np.maximum(edge,0),5.5)*st(mid,.30,.62)+.30*g(r-60,8)*st(wind,.40,.66)*(1-.6*lane)+back*(.50*g(Y-119.5,6)*st(wind,.25,.6)+.12)
    k=.62*lane*st(sy,.50,.78)+.55*g(Y-37,3.6)*st(sx,.42,.72)*(Y<43)+.5*np.maximum(g(A-155,6),g(A-305,6))*((Y>26)&(Y<43))*st(sy,.4,.7)+.30*g(A-430,30)*g(Y-37,6)*st(small,.45,.7)
    f=.085*lane*st(sy,.30,.52)[:, ::-1]*st(-Y,20,110)[:, :]*0+.07*lane*st(1-sy,.45,.75)+.05*np.maximum(g(A-230,7),g(A-367,7))*st(mid,.45,.7)*(Y<31)+.035*st(1-cloud,.50,.70)
    R=[f*roof,k*roof,s*roof]
    # --- yard: sand along kerbs, walls and the open edges; the marching path and the standing lanes are kept clean
    yard=~roof;av=(A<70)&(np.abs(Y+265)>12.5);par=(Y<-277)&(Y>-327)&(A<560);cis=(X<-86)&(Y<-329)&(Y>-692);nor=(Y>174)&(Y<200)&(A>69)
    dome=np.minimum.reduce([np.hypot(X+337.5,Y+427.5),np.hypot(X+186.75,Y+427.5),np.hypot(X+337.5,Y+592.5),np.hypot(X+186.75,Y+592.5)])
    s=.06+.34*st(cloud,.44,.74)+av*(.55*g(A-69,4.5)*st(wind,.3,.6)+.38*g(A-55.6,2.6)*st(mid,.35,.65)+.25*g(A-35,3)*st(mid,.4,.7)-.24*g(A-46.4,4.)-.16*g(A-24,7))+(A<79)*(np.abs(Y)<142)*.5*g(A-75,5)*st(wind,.25,.6)
    s=s+par*(.45*g(Y+326.4,4.5)*st(wind,.3,.62)-.15*g(Y+300,8))+cis*(.40*g(dome-73.6,5)*st(mid,.3,.6)+.10)+nor*(.40*g(Y-187,4)*st(wind,.3,.6)+.30*g(Y-175,3)*st(mid,.3,.6))
    k=av*(.52*g(A-46.4,2.9)*st(small*.5+mid*.5,.36,.62)+.42*g(A-24,8)*st(sy,.52,.80))+par*.42*g(Y+300,8)*st(sx,.52,.80)+nor*.45*g(Y-181,4)*st(sx,.48,.76)
    f=.05*st(1-cloud,.48,.70)+av*.075*g(A-23.8,7)*st(1-sy,.45,.75)+par*.075*g(Y+300,7)*st(1-sx,.45,.75)
    a=np.stack([f*yard+R[0],k*yard+R[1],np.maximum(s,0)*yard+R[2],np.ones_like(X)],-1).clip(0,1).astype('f');out=[]
    for n,v in(('Fort | wear and sand map',a),('Fort | no damp',np.tile(np.array([0,0,0,1],'f'),(4,4,1)))):
        i=D.images.new(n,v.shape[1],v.shape[0],alpha=False,float_buffer=False);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(v.ravel());i.update();i.pack();out.append(i)
    return out
def make():
    """names used by fort.py; 'yard x' takes the place of x below the walls"""
    I=paint();B=(X0,Y0,W,H);F=lambda n,d,m,l,z,**k:mats.stone('Fort | '+n,d,m,l,z-9,I,B,**k);S=lambda n,d,m,l,z,**k:mats.stone('Fort | '+n,d,m,l,z,**k)
    keep=mats.SAND;mats.SAND=(.64,.47,.315);heap=mats.sand('Fort | blown sand');mats.SAND=keep     # as pale as the ground here, which is paler than the open desert
    sand=((.30,.205,.135),(.47,.345,.235),(.60,.47,.335));path=((.36,.255,.165),(.52,.385,.262),(.65,.505,.360));up,lo=44.6,.35
    roof=F('flight deck paving',(.205,.160,.118),(.345,.268,.196),(.46,.365,.275),up,layers=.12,vary=1.15);lane=F('landing stone',(.125,.108,.090),(.225,.190,.156),(.325,.280,.230),up,layers=.10)
    return dict(stone=S('pale sandstone',*sand,lo),pale=S('path sandstone, edges',*path,lo,layers=.22,vary=.8),floor=F('pale sandstone, floors',*sand,up,layers=.2),paving=roof,landing=lane,pave_pale=F('path sandstone, floors',*path,up,layers=.22,vary=.8),
        bronze=mats.metal('Fort | aged bronze',(.088,.052,.026),(.30,.195,.100),.46,patina=(.034,.062,.047)),hatch=mats.metal('Fort | hatch steel',(.050,.062,.055),(.24,.25,.23),.48),dark=mats.plain('Fort | deep joint',(.012,.010,.009),.9),joint=mats.plain('Fort | dust in the joints',(.105,.072,.046),.95),sand=heap,
        **{'yard paving':F('yard paving',(.225,.170,.120),(.375,.285,.202),(.49,.385,.285),lo,layers=.15,vary=1.1),'yard floor':F('yard sandstone',(.27,.190,.127),(.435,.322,.222),(.56,.44,.315),lo,layers=.2),'yard pale':S('path sandstone, kerbs',*path,-9.,layers=.22,vary=.8),'yard path':F('path sandstone, floors',*path,lo,layers=.22,vary=.8)})
