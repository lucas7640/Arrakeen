# The people of the city and the desert: build, own face, skin and stance. No actor likeness. Metres; a figure faces -y, its left hand is +x.
import os
MESAS=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); KIT=os.path.join(MESAS,"HumanKit"); SYS=KIT+"/makehuman_system_assets_cc0"; S1=KIT+"/skins01_cc0/skins/"; S2=KIT+"/skins02_cc0/skins/"; WORK=os.environ.get("FOLK_WORK","")
R=lambda a,c,f: dict(asian=a,caucasian=c,african=f)
import importlib.util as iu
_s=iu.spec_from_file_location("people162",os.path.join(MESAS,"Cast162","people.py")); _p=iu.module_from_spec(_s); _s.loader.exec_module(_p); bare_wrists=_p.bare_wrists; HEROES=_p.PEOPLE
HANDS=(("hands",bare_wrists,3),)
def m(g,age,mus,wei,race,h=.55,pr=.95,cup=.5): return dict(gender=g,age=age,muscle=mus,weight=wei,proportions=pr,height=h,cupsize=cup,firmness=.6,race=race)
RELAX=dict(curl=(20,27,33,39),share=(.8,1.,.7),spread=(2,0,-1,-3)); RELAXR=dict(curl=(24,31,37,43),share=(.8,1.,.7),spread=(-2,0,1,3))
def stand(k=1,arm=.25,fore=-.24,wide=(.05,.05),yaw=4,head=(0,0),lean=1.4,arms=True):
    """weight on one leg, the other a little forward; k=1 rests on the left leg"""
    a,b=("l","r") if k>0 else("r","l"); s=k; o=[("turn","pelvis",(0,0,1),yaw*s),("turn","pelvis",(0,1,0),-lean*s),("turn","spine_01",(0,1,0),lean*1.4*s),("turn","spine_02",(0,0,1),-.8*yaw*s),("turn","spine_03",(1,0,0),1.5),
       ("aim","thigh_"+a,(s*.028,.026,-1)),("aim","calf_"+a,(s*.018,.055,-1)),("flat","foot_"+a,s*9),("aim","thigh_"+b,(-s*(wide[1]+.015),-.085,-1)),("aim","calf_"+b,(-s*(wide[1]-.010),.100,-1)),("flat","foot_"+b,-s*14)]
    if arms: o+=[("aim","upperarm_l",(arm,.06,-1)),("aim","lowerarm_l",(.11,fore,-1)),("aim","upperarm_r",(-arm,.05,-1)),("aim","lowerarm_r",(-.11,fore-.06,-1))]
    return tuple(o)+(("turn","neck_01",(0,0,1),head[0]*.4),("turn","head",(0,0,1),head[0]*.6),("turn","head",(1,0,0),head[1]))
def hold(g,p,d=(0,0,1),r=.0150,at=.5,L=.5,fw=(-.18,-1,.0),pole=(.55,.30,-.80),deep=None,along=.078,thumb=(.038,.25,1.),**k):
    """a hand closed round a pole that runs through p along d (index finger towards d)"""
    import numpy as np
    p=np.array(p,float); d=np.array(d,float); d/=np.linalg.norm(d); a,b=p-d*L/2,p+d*L/2; dp=deep if deep is not None else r+.0125; f=np.array((g*fw[0],fw[1],fw[2]),float); f-=d*(f@d); f/=np.linalg.norm(f); pn=np.cross(-d,f)*g; t=p+d*thumb[0]+(f*thumb[1]+pn*thumb[2])*r
    return dict(file=pole_file(r,a,b),offset=(0,0,0),part="pole",axis=(tuple(a),tuple(b)),at=.5,along=along,deep=dp,radius=r,forward=tuple(f),pole=(g*pole[0],pole[1],pole[2]),button=tuple(t),**k)
def pole_file(r,a,b):
    import numpy as np, hashlib, math
    n=20; a,b=np.array(a),np.array(b); d=(b-a)/np.linalg.norm(b-a); x=np.cross(d,(0.,1.,0.)); x/=np.linalg.norm(x); y=np.cross(d,x); m_=14; V=[a+(b-a)*i/(m_-1)+r*(x*math.cos(t)+y*math.sin(t)) for i in range(m_) for t in np.arange(n)/n*2*math.pi]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m_-1) for j in range(n)]
    f=os.path.join(WORK or os.path.dirname(os.path.abspath(__file__)),"pole_"+hashlib.md5(repr((r,a.round(4).tolist(),b.round(4).tolist())).encode()).hexdigest()[:10]+".npz")
    if WORK and not os.path.exists(f): np.savez(f,**{"pole|v":np.array(V),"pole|f":np.array(F)})
    return f
MAN={"head/head-oval":.2,"cheek/*-cheek-bones-incr":.4,"cheek/*-cheek-volume-decr":.35,"chin/chin-prominent-incr":.2,"eyes/*-eye-push1-in":.25,"eyebrows/eyebrows-trans-down":.5,"eyebrows/eyebrows-trans-forward":.4,"mouth/mouth-upperlip-volume-decr":.2}
WOM={"head/head-oval":.4,"cheek/*-cheek-bones-incr":.45,"cheek/*-cheek-volume-decr":.25,"nose/nose-scale-horiz-decr":.2,"eyebrows/eyebrows-trans-down":.2}
def T(b,**k): q=dict(b); q.update({a.replace("__","/").replace("_","-").replace("ALL-","*-"):v for a,v in k.items()}); return q
tan=S2+"toigo_light_skin_male_bronze"; mid=SYS+"/skins/middleage_caucasian_male"; old=SYS+"/skins/old_caucasian_male"; olda=SYS+"/skins/old_african_male"; dark=SYS+"/skins/middleage_african_male"; fem=SYS+"/skins/young_caucasian_female"; femd=SYS+"/skins/young_african_female"; asi=SYS+"/skins/middleage_asian_male"; asif=SYS+"/skins/young_asian_female"
def P(h,mm,t,skin,hsv,eye,pose,l=None,r=None,**k): return dict(height=h,m=mm,t=t,skin=skin,lash="eyelashes01",hsv=hsv,eye=eye,bare=HANDS,handage=k.pop("handage",1.),pose=dict(do=pose,hand_l=l or RELAX,hand_r=r or RELAXR),**k)
PEOPLE={
 "Man":P(1.80,m(1.,.54,.72,.46,R(.15,.6,.25)),MAN,mid,(.5,1.,.8),"spice",stand()),
 "Woman":P(1.69,m(.0,.50,.66,.42,R(.2,.6,.2),cup=.42),WOM,fem,(.5,1.,.8),"spice",stand()),
 # ---------------- the desert
 "Stilgar":P(1.87,m(1.,.76,.80,.52,R(.08,.62,.30)),T(MAN,head__head_rectangular=.45,chin__chin_width_incr=.35,nose__nose_hump_incr=.45,nose__nose_scale_vert_incr=.15,forehead__forehead_trans_backward=.15,head__head_age_incr=.45),mid,(.494,.94,.50),"spice",stand(1,.24,-.20,yaw=-5,head=(7,-2)),handage=1.4),
 "Fremen scout":P(1.79,m(1.,.52,.74,.38,R(.30,.45,.25)),T(MAN,head__head_oval=.35,nose__nose_width1_decr=.2),tan,(.496,.74,.74),"spice",stand(-1,.24,-.30,yaw=5,head=(-14,-1))),
 "Fremen elder":P(1.80,m(1.,.84,.58,.36,R(.10,.55,.35)),T(MAN,head__head_rectangular=.35,nose__nose_hump_incr=.5,cheek__ALL_cheek_volume_decr=.6),old,(.492,1.12,.36),"spice",stand(1,.20,-.26,yaw=-4,head=(5,3)),r=hold(-1,(-.365,-.235,1.175),(-.03,.015,1),.0155),handage=1.9),
 "Salt elder":P(1.74,m(1.,.88,.50,.34,R(.05,.35,.60)),T(MAN,head__head_oval=.35,nose__nose_width2_incr=.3,cheek__ALL_cheek_volume_decr=.65),olda,(.5,.95,.92),"spice",stand(-1,.20,-.24,yaw=6,head=(-6,4)),l=hold(1,(.350,-.225,1.130),(.03,.01,1),.0155),handage=1.9),
 "Dusk elder":P(1.66,m(1.,.86,.48,.50,R(.35,.35,.30)),T(MAN,head__head_round=.35,nose__nose_width2_incr=.2,cheek__ALL_cheek_volume_decr=.35),old,(.496,.88,.58),"spice",stand(1,.27,-.42,yaw=3,head=(4,5)),handage=1.9),
 "Fremen woman":P(1.73,m(.0,.53,.70,.36,R(.20,.52,.28),cup=.38),T(WOM,chin__chin_prominent_incr=.15),fem,(.497,1.05,.62),"spice",stand(-1,.27,-.18,yaw=6,head=(-9,-2)),r=hold(-1,(-.300,-.150,.845),(-.05,-.62,.50),.0125,fw=(-.10,-.55,-1),pole=(.6,.6,-.3),along=.076)),
 "Water keeper":P(1.70,m(1.,.74,.56,.42,R(.15,.45,.40)),MAN,tan,(.497,.95,.56),"spice",stand(1,.22,-.35,yaw=8,head=(16,8)),r=hold(-1,(-.255,-.340,.960),(-.05,.55,1),.0135,fw=(.10,-1,-.35)),handage=1.7),
 # ---------------- the city
 "Sun walker":P(1.78,m(1.,.56,.66,.44,R(.20,.50,.30)),MAN,tan,(.497,.90,.60),(.09,.045,.02),stand(-1,arms=False,yaw=5,head=(-8,-1))+(("aim","upperarm_l",(.17,.05,-1)),("aim","lowerarm_l",(-.02,-.17,-1)),("aim","upperarm_r",(-.17,.04,-1)),("aim","lowerarm_r",(.02,-.21,-1)))),
 "Hoop cloak":P(1.70,m(.0,.54,.60,.40,R(.30,.35,.35),cup=.4),WOM,femd,(.5,1.,.90),(.07,.035,.016),stand(1,.22,-.24,yaw=-4,head=(6,-1))),
 "Sand sweeper":P(1.77,m(1.,.58,.76,.42,R(.25,.40,.35)),MAN,dark,(.5,1.,1.),(.05,.028,.014),stand(-1,.22,-.4,wide=(.08,.10),yaw=10,head=(8,9)),l=hold(1,(.255,-.300,1.010),(-.75,.20,.80),.0150,fw=(-.55,-1,.15)),r=hold(-1,(-.110,-.270,1.330),(-.75,.20,.80),.0150,fw=(-.10,-1,.10),pole=(1.,.3,-.35))),
 "Palace guard":P(1.94,m(1.,.56,.90,.56,R(.15,.55,.30),h=.7),T(MAN,torso__torso_vshape_incr=.4,torso__measure_shoulder_dist_incr=.3),mid,(.5,1.,.7),(.09,.05,.025),stand(1,.24,-.16,wide=(.09,.10),yaw=0,head=(0,-1),lean=.4),r=hold(-1,(-.400,-.200,1.240),(-.01,.0,1),.0165)),
 # ---------------- the pilgrims
 "Silent pilgrim":P(1.86,m(1.,.55,.60,.42,R(.3,.4,.3)),MAN,mid,(.5,1.,.7),(.05,.03,.02),stand(-1,arms=False,yaw=3,head=(0,3))+(("aim","upperarm_l",(.20,.02,-1)),("aim","lowerarm_l",(-.34,-.40,-1)),("aim","upperarm_r",(-.20,.02,-1)),("aim","lowerarm_r",(.34,-.36,-1)))),
 "Water-world pilgrim":P(1.80,m(1.,.62,.55,.42,R(.10,.80,.10)),T(MAN,head__head_oval=.55,forehead__forehead_scale_vert_incr=.2),mid,(.5,.72,1.05),(.10,.17,.20),stand(1,.2,-.4,yaw=-3,head=(0,7)),l=hold(1,(0,-.335,1.115),(0,0,1),.0440,fw=(-.10,-1,.22),deep=.0580,along=.070,pole=(.8,.25,-.55),thumb=(.035,-.9,.35)),r=hold(-1,(0,-.335,1.115),(0,0,1),.0440,fw=(-.10,-1,.22),deep=.0580,along=.070,pole=(.8,.25,-.55),thumb=(.035,-.9,.35))),
 "Canopy pilgrim":P(1.75,m(1.,.68,.55,.42,R(.12,.12,.76)),T(MAN,nose__nose_width2_incr=.25),dark,(.5,.95,.88),(.05,.028,.014),stand(-1,.26,-.30,yaw=5,head=(-5,0)),r=hold(-1,(-.345,-.260,1.130),(-.02,.0,1),.0140),handage=1.5),
}
for k,q in PEOPLE.items(): q.setdefault("name",k); q["cut"]={}
COAT=dict(torso=.012,sleeve=.022,ease=(.025,.15),cuff=.95,stuff="LINEN",voxel=.0085,settle=18,quality=6)
for k in("Canopy pilgrim","Water keeper","Water-world pilgrim"): PEOPLE[k]["cut"]=dict(coat=dict(COAT,bottom=.575*PEOPLE[k]["height"]))
PEOPLE["Water-world pilgrim"]["cut"]["coat"].update(sleeve=.014,ease=(.015,.07)); PEOPLE["Canopy pilgrim"]["cut"]["coat"].update(sleeve=.030)
PEOPLE["Water keeper"]["cut"]["trousers"]=dict(off=.012,ease=.045,top=.60*1.70,hem=.125,stuff="LINEN")
q=PEOPLE["Water keeper"]["pose"]; q["do"]=q["do"]+(("reach","upperarm_l","lowerarm_l","hand_l",(.470,-.270,1.235),(.35,.35,-1)),); q["hand_l"]=dict(curl=(10,12,14,18),share=(.6,1.,.7),spread=(6,2,-3,-8))
PEOPLE["Palace guard"]["bare"]=()
