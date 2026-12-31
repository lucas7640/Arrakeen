# The cast of 1.6.2 plus Hayt's second face. The new face is an original person: only general traits were taken from Lucas's three photos
# (long square face, wide cheekbones, heavy straight brow, deep hooded eyes, straight nose, fuller beard). No likeness, no photo used as texture.
import os, copy
from people_162 import *
from people_162 import PEOPLE
def head_only(P,**k): q=dict(P); q["seat"]=True; q["bare"]=(); q.update(k); return q
PEOPLE["Hayt_old"]=head_only(PEOPLE["Hayt"],name="Hayt")          # control: must land exactly on the approved head
HREF=float(os.environ.get("HAYT_REF","0") or 0)                     # keeps the body and the neck the size they are, whatever the skull does
t={k:v for k,v in PEOPLE["Hayt"]["t"].items() if k.split("/")[0] in("torso","neck")}
t.update({
 # skull and jaw: long and square, softened towards the chin, wide at the cheekbones
 "head/head-rectangular":.50,"head/head-square":.16,"head/head-oval":.30,"head/head-age-incr":.22,"head/head-fat-decr":.30,"head/head-scale-vert-incr":.10,
 "cheek/*-cheek-bones-incr":.75,"cheek/*-cheek-volume-decr":.55,"cheek/*-cheek-trans-up":.15,"cheek/*-cheek-inner-decr":.25,
 "chin/chin-width-incr":.38,"chin/chin-prominent-incr":.42,"chin/chin-bones-incr":.35,"chin/chin-height-incr":.15,"chin/chin-jaw-drop-incr":.12,
 # brow: heavy, low, nearly straight
 "eyebrows/eyebrows-trans-down":.62,"eyebrows/eyebrows-trans-forward":.50,"eyebrows/eyebrows-angle-down":.22,"forehead/forehead-trans-backward":.22,"forehead/forehead-temple-decr":.20,"forehead/forehead-scale-vert-incr":.10,
 # eyes: deep, a little hooded, slightly narrower
 "eyes/*-eye-push1-in":.35,"eyes/*-eye-push2-in":.15,"eyes/*-eye-eyefold-down":.34,"eyes/*-eye-corner2-up":.12,"eyes/*-eye-height2-decr":.05,"eyes/*-eye-bag-incr":.10,
 # nose: straight, strong bridge, firm tip
 "nose/nose-scale-vert-incr":.10,"nose/nose-greek-incr":.20,"nose/nose-width1-incr":.22,"nose/nose-width2-incr":.28,"nose/nose-width3-decr":.30,"nose/nose-point-width-decr":.18,"nose/nose-scale-depth-incr":.02,"nose/nose-point-down":.06,"nose/nose-hump-incr":.10,
 # mouth: medium, upper lip thinner
 "mouth/mouth-upperlip-volume-decr":.48,"mouth/mouth-lowerlip-volume-decr":.30,"mouth/mouth-trans-backward":.12,"mouth/mouth-scale-horiz-incr":.20,"mouth/mouth-laugh-lines-in":.22,"mouth/mouth-angles-down":.02,
 "ears/*-ear-scale-decr":.10,
 # nobody is the same on both sides
 "asym/asym-brown-1-l":.18,"asym/asym-nose-1-r":.12,"asym/asym-mouth-1-l":.14,"asym/asym-jaw-1-r":.15,"asym/asym-cheek-1-l":.15})
PEOPLE["Hayt_mix"]=head_only(PEOPLE["Hayt"],name="Hayt",t=t,**({"hand_ref":HREF} if HREF else {}))




