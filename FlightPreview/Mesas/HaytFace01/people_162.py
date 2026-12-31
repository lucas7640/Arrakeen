# Who is who: build, own face, skin and stance of every figure. No actor likeness.
import os
KIT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"HumanKit"); SYS=KIT+"/makehuman_system_assets_cc0"
R=lambda a,c,f: dict(asian=a,caucasian=c,african=f)
def hayt_cape(C,N):
    """white wool with the gold emblem on the back and gold bands above the hem, old gold lining"""
    import math
    def emblem(s,r,col,rough):
        q=s.N("ShaderNodeSeparateXYZ"); s.L(r,q.inputs[0]); x=q.outputs[0]; e=s.N("ShaderNodeVectorMath",operation="LENGTH"); s.L(s.attr("em",True),e.inputs[0]); d=e.outputs["Value"]; ring=s.math("SUBTRACT",1.,s.step(s.math("ABSOLUTE",s.math("SUBTRACT",d,.092)),.0080,.0088)); dot=s.math("SUBTRACT",1.,s.step(d,.0255,.0263)); h=s.attr("hem"); b1=s.math("SUBTRACT",1.,s.step(s.math("ABSOLUTE",s.math("SUBTRACT",h,.078)),.0145,.0153)); b2=s.math("SUBTRACT",1.,s.step(s.math("ABSOLUTE",s.math("SUBTRACT",h,.112)),.0035,.0043)); m=s.math("MAXIMUM",s.math("MAXIMUM",ring,dot),s.math("MAXIMUM",b1,b2)); s.bump(m,.0012,.9)
        return s.mix(m,col,s.worn((.60,.345,.095),.55,1.25,.15,r)),s.math("ADD",rough,s.math("MULTIPLY",m,.46-rough)),s.math("MULTIPLY",m,.80)
    return C.fabric("Hayt | Guild cape, white with gold thread",(.80,.775,.725),thread=.0013,twill=True,depth=.00003,extra=emblem),C.fabric("Hayt | cape lining, old gold",(.42,.235,.055),thread=.0009,rough=.52,sheen=.5,dust=.3)
def bare_hands(dom,bv,BP):
    """hands and the forearm up to where the wrappings cover it"""
    import numpy as np
    k=np.array([d.startswith(("hand","index","middle","ring","pinky","thumb")) for d in dom])
    for s in("_l","_r"): a,c=BP("lowerarm"+s),BP("hand"+s); t=(bv-a)@(c-a)/((c-a)@(c-a)); r=np.linalg.norm(bv-a-np.outer(t,c-a),axis=1); k|=(dom=="lowerarm"+s)&(t>.42)&(r<.09)
    return k
def bare_wrists(dom,bv,BP):
    """bare hands with only as much forearm as shows inside an open cuff"""
    import numpy as np
    k=np.array([d.startswith(("hand","index","middle","ring","pinky","thumb")) for d in dom])
    for s in("_l","_r"): a,c=BP("lowerarm"+s),BP("hand"+s); t=(bv-a)@(c-a)/((c-a)@(c-a)); r=np.linalg.norm(bv-a-np.outer(t,c-a),axis=1); k|=(dom=="lowerarm"+s)&(t>.74)&(r<.07)
    return k
PEOPLE={}
PEOPLE.update({
 "Paul":dict(height=1.78,
  m=dict(gender=1.,age=.52,muscle=.70,weight=.42,proportions=.95,height=.56,cupsize=.5,firmness=.5,race=R(.08,.84,.08)),
  t={"head/head-oval":.35,"head/head-rectangular":.30,"cheek/*-cheek-bones-incr":.55,"cheek/*-cheek-volume-decr":.45,"chin/chin-prominent-incr":.25,"chin/chin-width-incr":.12,"nose/nose-hump-incr":.22,"nose/nose-width1-decr":.25,"nose/nose-point-width-decr":.2,"eyes/*-eye-eyefold-down":.20,"eyes/*-eye-push1-in":.25,"eyebrows/eyebrows-trans-down":.6,"eyebrows/eyebrows-trans-forward":.5,"mouth/mouth-scale-horiz-incr":.15,"mouth/mouth-upperlip-volume-decr":.30,"mouth/mouth-lowerlip-volume-decr":.12,"torso/torso-vshape-incr":.15,"hands/*-hand-fingers-length-incr":.55,"hands/*-hand-scale-decr":.12},
  skin=SYS+"/skins/young_caucasian_male",lash="eyelashes01",hsv=(.5,.98,.92),eye="spice",bare=(("hands",bare_hands,3),),
  pose=dict(do=(("turn","pelvis",(0,0,1),4),("turn","pelvis",(0,1,0),-1.4),("turn","spine_01",(0,1,0),2.0),("turn","spine_02",(0,0,1),-3),("turn","spine_03",(1,0,0),1.5),
     ("aim","thigh_l",(.030,.030,-1)),("aim","calf_l",(.020,.060,-1)),("flat","foot_l",9),("aim","thigh_r",(-.045,-.080,-1)),("aim","calf_r",(-.030,.100,-1)),("flat","foot_r",-13),
     ("aim","upperarm_l",(.260,.060,-1)),("aim","lowerarm_l",(.120,-.620,-1)),("aim","upperarm_r",(-.260,.040,-1)),("aim","lowerarm_r",(-.100,-.760,-1)),
     ("turn","neck_01",(0,0,1),-2),("turn","head",(0,0,1),-4)),
   hand_l=dict(curl=(18,24,30,36),share=(.8,1.,.7),spread=(3,0,-2,-5)),hand_r=dict(curl=(22,28,34,40),share=(.8,1.,.7),spread=(-3,0,2,5))),
  cut=dict(coat=dict(torso=.011,sleeve=.017,ease=(.022,.10),bottom=1.000,cuff=.60,stuff="LINEN"),trousers=dict(off=.0040,ease=.0,top=1.050,hem=.24,smooth=5,stuff="LINEN",fit=True,gap=.0032))),
 "Hayt":dict(height=1.88,
  m=dict(gender=1.,age=.58,muscle=.90,weight=.50,proportions=1.,height=.62,cupsize=.5,firmness=.5,race=R(.22,.55,.23)),
  t={"head/head-square":.40,"head/head-rectangular":.2,"cheek/*-cheek-bones-incr":.55,"cheek/*-cheek-volume-decr":.50,"chin/chin-width-incr":.40,"chin/chin-prominent-incr":.30,"chin/chin-jaw-drop-incr":.15,"eyebrows/eyebrows-angle-down":.30,"nose/nose-width2-incr":.2,"nose/nose-hump-incr":.12,"eyes/*-eye-eyefold-down":.25,"eyes/*-eye-corner2-up":.15,"eyes/*-eye-push1-in":.3,"eyebrows/eyebrows-trans-down":.55,"eyebrows/eyebrows-trans-forward":.4,"forehead/forehead-trans-backward":.15,
     "torso/torso-vshape-incr":.35,"torso/measure-shoulder-dist-incr":.25,"neck/neck-scale-horiz-incr":.25,"neck/neck-scale-depth-incr":.2},
  skin=KIT+"/skins02_cc0/skins/toigo_light_skin_male_bronze",lash="eyelashes01",hsv=(.497,.90,.76),eye="white",bare=(("hands",bare_wrists,3),),handage=1.1,cape=hayt_cape,
  pose=dict(do=(("turn","pelvis",(0,0,1),-5),("turn","pelvis",(0,1,0),1.6),("turn","spine_01",(0,1,0),-2.2),("turn","spine_02",(0,0,1),3),("turn","spine_03",(1,0,0),2.5),
     ("aim","thigh_l",(.045,-.085,-1)),("aim","calf_l",(.030,.105,-1)),("flat","foot_l",13),("aim","thigh_r",(-.012,.030,-1)),("aim","calf_r",(-.022,.060,-1)),("flat","foot_r",-9),
     ("aim","upperarm_l",(.300,.075,-1)),("aim","lowerarm_l",(.130,-.330,-1)),("aim","upperarm_r",(-.290,.100,-1)),("aim","lowerarm_r",(-.150,-.230,-1)),
     ("turn","neck_01",(0,0,1),2),("turn","head",(0,0,1),4)),
   # garments cut on the body: metres of ease, how far the cloth is longer than the body (folds), stuff
   hand_l=dict(curl=(26,34,40,46),share=(.8,1.,.7)),hand_r=dict(curl=(30,38,44,50),share=(.8,1.,.7))),
  cut=dict(coat=dict(torso=.010,sleeve=.015,ease=(.015,.090),bottom=1.060,cuff=.90,stuff="WOOL"),trousers=dict(off=.011,ease=.045,top=1.115,hem=.30,stuff="LINEN"))),
})
# Paul at the controls of the ornithopter. Figure axes, metres, the floor of the cockpit at 0, the pilot's eye point of the ornithopter at (0,0,1.11).
SEAT=dict(file="ornithopter23_pilot_space.npz",offset=(0,0,1.11))
def seated(P):
    q=dict(P); hold=lambda g,part:dict(SEAT,part=part,axis=((g*.2340,-.4260,-.51),(g*.2400,-.4560,-.42)),at=.40,along=.083,deep=.0455,forward=(g*.12,-1,.02),pole=(g*.55,.25,-.85),button=(g*.2370,-.405,-.345))
    q["name"]="Paul at the controls"; q["seat"]=True
    q["pose"]=dict(do=(("turn","pelvis",(1,0,0),-13),("turn","spine_01",(1,0,0),7),("turn","spine_02",(1,0,0),9),("turn","spine_03",(1,0,0),7),("turn","neck_01",(1,0,0),4),("turn","head",(1,0,0),-6),("put","hips",(0,.075,.527)),
       ("turn","clavicle_l",(0,0,1),-9),("turn","clavicle_r",(0,0,1),9),
       ("reach","thigh_l","calf_l","foot_l",(.150,-.500,.135),(.25,-.35,1)),("reach","thigh_r","calf_r","foot_r",(-.150,-.500,.135),(-.25,-.35,1)),
       ("flat","foot_l",5),("flat","foot_r",-5),("turn","foot_l",(1,0,0),-27),("turn","foot_r",(1,0,0),-27)),
       hand_l=hold(1,"Panel | NJ | Left \u2022 pilot grip"),hand_r=hold(-1,"Panel | NJ | Right \u2022 pilot grip"))
    return q
PEOPLE["Paul_seat"]=seated(PEOPLE["Paul"])
# Paul at 35: the same body, clothes and stance, a head of his own age. hand_ref keeps the body exactly the size of the first one.
def aged(P,name):
    q=dict(P); q["name"]=name; q["seat"]=True; q["hand_ref"]=HAND_REF; q["skin"]=SYS+"/skins/middleage_caucasian_male"; q["hsv"]=(.5,.92,.90); t=dict(P["t"])
    t.update({"head/head-oval":.08,"head/head-rectangular":.42,"head/head-square":.22,"head/head-age-incr":.40,"head/head-fat-decr":.22,"chin/chin-width-incr":.42,"chin/chin-prominent-incr":.42,"chin/chin-bones-incr":.40,"chin/chin-jaw-drop-incr":.15,"cheek/*-cheek-volume-decr":.55,"cheek/*-cheek-bones-incr":.55,"mouth/mouth-laugh-lines-in":.22,"mouth/mouth-upperlip-volume-decr":.50,"mouth/mouth-lowerlip-volume-decr":.32,"mouth/mouth-scale-horiz-incr":.22,"eyebrows/eyebrows-angle-down":.16,"eyebrows/eyebrows-trans-down":.78,"eyebrows/eyebrows-trans-forward":.62,"eyes/*-eye-eyefold-down":.34,"eyes/*-eye-scale-decr":.18,"eyes/*-eye-bag-incr":.14,"nose/nose-hump-incr":.32,"nose/nose-scale-vert-incr":.12,"nose/nose-width2-incr":.10})
    q["t"]=t; return q
HAND_REF=1.2386541366577148
PEOPLE["Paul35"]=aged(PEOPLE["Paul"],"Paul"); PEOPLE["Paul35_seat"]=aged(PEOPLE["Paul_seat"],"Paul at the controls")
# Paul with his hands on ChatGPT's round yoke (168 | Steering yoke, centred), same seat, same feet
def yoke(P):
    q=dict(P); q["SEATFILE"]="seat24_pilot_space.npz"; H=dict(file="yoke168_pilot_space.npz",offset=(0,0,1.11)); up=lambda g:0. if g>0 else .003
    hold=lambda g,part:dict(H,part=part,axis=((g*.205,-.562,-.474+up(g)),(g*.205,-.574,-.345+up(g))),at=.385,index_down=21,thumb_r=.74,along=.075,deep=.0285,radius=.0225,forward=(g*.10,-1,-.02),pole=(g*.60,.25,-.80),button=(g*.1997,-.5665,-.3014+up(g)))
    import os; s1,s2,s3,nk,hd,cl,hy,hz=eval(os.environ.get("YOKE_TRY","(6,7,6,3,-1,24,.080,.452)"))
    new={"spine_01":s1,"spine_02":s2,"spine_03":s3,"neck_01":nk,"head":hd,"clavicle_l":-cl,"clavicle_r":cl}          # sits deeper and leans back, so that his eyes are where the film camera is; shoulders rolled forward to the yoke
    q["pose"]=dict(P["pose"],do=tuple(("put","hips",(0,hy,hz)) if a=="put" and b_=="hips" else (a,b_,c_,new.get(b_,r_[0])) if a=="turn" and b_ in new else (a,b_,c_,*r_) for a,b_,c_,*r_ in P["pose"]["do"]),hand_l=hold(1,"grip_l"),hand_r=hold(-1,"grip_r")); return q
PEOPLE["Paul35_yoke"]=yoke(PEOPLE["Paul35_seat"])