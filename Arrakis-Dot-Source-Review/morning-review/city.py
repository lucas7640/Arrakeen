from pathlib import Path
from math import sin,cos,pi,atan2,degrees,hypot
from random import Random
import json
p=Path(__file__).parent
C=(285,163)
S=22
def pt(x,y):return C[0]+x*S,C[1]-y*S
def fmt(a):return f'{a[0]:.1f},{a[1]:.1f}'
def line(arr,col,w,dash=''):
 return '<polyline points="'+' '.join(fmt(pt(*a)) for a in arr)+f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" '+(f'stroke-dasharray="{dash}"' if dash else '')+'/>'
def text(x,y,t,sz=13,c='#4a3423'):
 return f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}">{t}</text>'
def circ(x,y,r,fill,extra=''):
 return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" {extra}/>'
def box(x,y,w,h,col,extra=''):
 return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="1.4" fill="{col}" {extra}/>'
def pathpoly(pts,col,extra=''):
 return '<polygon points="'+' '.join(fmt(q) for q in pts)+f'" fill="{col}" {extra}/>'
def radial(r,a):return r*cos(a),r*sin(a)
def graph(n):
 if n==0:
  arms=[[(0,0),(-1,.8),(-2.2,1.05),(-3,2)],[(0,0),(.55,1.1),(.6,2.3),(1.15,3.55)],[(0,0),(.85,-.45),(1.9,-1.25),(3.25,-1.6)]]
  loops=[[(-2.2,1.05),(-1.55,2.5),(.6,2.3)],[(.55,1.1),(1.75,.6),(1.9,-1.25)]]
 elif n==1:
  arms=[[(0,0),(-1,1.25),(-2.1,2.1),(-4,2.2)],[(0,0),(.0,1.5),(.5,2.7),(-.25,4.7)],[(0,0),(1.2,1.1),(2.2,1.55),(3.6,2.65)],[(0,0),(1.2,-.6),(2.45,-1.45),(4.5,-1.1)],[(0,0),(-.45,-1.5),(-.1,-3),(-.65,-4.65)]]
  loops=[[(-2.1,2.1),(-1.65,3.15),(.5,2.7)],[(1.2,1.1),(2.55,.15),(2.45,-1.45)],[(2.45,-1.45),(1.5,-2.5),(-.1,-3)]]
 else:
  arms=[[(-.2,.15),(-1.7,1.4),(-3,2.15),(-4.8,2.65)],[(0,0),(.3,1.65),(.55,3),(1,5.35)],[(0,0),(1.9,1),(3.2,1.7),(4.9,2.4)],[(0,0),(1.55,-.9),(3.4,-1.8),(5,-2.45)],[(0,0),(.45,-1.85),(.75,-3.6),(1.5,-5.55)],[(0,0),(-1.6,-.75),(-3.05,-1.7),(-5.25,-1.75)]]
  loops=[[(-3,2.15),(-1.7,3.25),(.55,3)],[(3.2,1.7),(4.15,.0),(3.4,-1.8)],[(.75,-3.6),(-1.5,-3.35),(-3.05,-1.7)]]
 return arms,loops
def ribbon(arr,n,rng):
 ret=''
 for j,(a,b) in enumerate(zip(arr,arr[1:])):
  d=hypot(b[0]-a[0],b[1]-a[1]); ang=atan2(b[1]-a[1],b[0]-a[0]); deg=-degrees(ang)
  for i in range(1,max(3,round(d*6))):
   t=i/max(3,round(d*6)); ax=a[0]+(b[0]-a[0])*t;ay=a[1]+(b[1]-a[1])*t
   if n==2 and (j==0 or (j>0 and not .25<t<.78)):continue
   if hypot(ax,ay)<.37:continue
   for sign in (-1,1):
    if rng.random()<.17:continue
    q=sign*rng.uniform(.12,.24);x,y=pt(ax-q*sin(ang), ay+q*cos(ang));w=rng.uniform(3,7);h=rng.uniform(2,5)
    ret+=box(x-w*.5,y-h*.5,w,h,rng.choice(('#b2916d','#986e4b','#d1ae83')),f'transform="rotate({deg:.1f} {x:.1f} {y:.1f})"')
 return ret
def plot(idx,r,tag):
 rng=Random(820+idx); arms,loops=graph(idx)
 gate=radial(r,-2.45); port=radial(r-.3,.54)
 route=[gate,(gate[0]*.79,gate[1]*.8),(-1.88,-1.22),(-1.16,-.59),(-.48,-.32),(0,0)]
 out='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 330" role="img" style="font-family:system-ui,sans-serif">'
 out+=box(0,0,600,330,'#efdfc4')
 for rad in (2,4,6):
  out+=circ(*C,rad*S,'none','stroke="#bd9c78" stroke-dasharray="4 4" opacity=".65"')
 out+=circ(*C,r*S,'none','stroke="#79674d" stroke-width="2" stroke-dasharray="2 2"')
 out+=text(16,29,'CITY / COMMON FRAME',15)+text(16,49,tag,13)
 for ar in arms:out+=ribbon(ar,idx,rng)+line(ar,'#7d6246',2.5)
 for a in loops:out+=line(a,'#876b4b',1.7,'4 2')
 for ar in arms:
  for k in (1,2):
   x,y=ar[k];tail=[(x,y),(x-.43,y+.42),(x-.61,y+.90)]
   if all(hypot(*q)<r-.12 for q in tail):out+=ribbon(tail,idx==2,rng)+line(tail,'#987d5f',1.35)
 out+=ribbon(route,0,rng)+line(route,'#fff2d4',8)+line(route,'#9f481b',4.5)
 for xy in route[1:5]:
  out+=circ(*pt(*xy),3.3,'#f9d18b','stroke="#7f441e" stroke-width="1.2"')
 gx,gy=pt(*gate);out+=box(gx-4,gy-4,8,8,'#5a3522')+text(gx-16,gy+22,'GATE',10)
 out+=box(C[0]-7,C[1]-8,8,10,'#463429')+box(C[0]+3,C[1]-10,7,12,'#70513a')
 out+=text(C[0]-22,C[1]-15,'TEMPLE + CASTLE',9)
 ox,oy=pt(*port); rport=16
 out+=pathpoly([(ox+rport*cos(a*pi/4+pi/8),oy+rport*sin(a*pi/4+pi/8)) for a in range(8)],'#d4b28a','stroke="#584433" stroke-width="2"')
 for a in range(8):out+=circ(ox+10*cos(a*pi/4),oy+10*sin(a*pi/4),1.75,'#79543b')
 out+=circ(ox-13,oy+10,3,'#f8ce88','stroke="#794522"')+text(ox+20,oy-4,'PORT',10)+text(ox+20,oy+10,'MINI-MARKET',8)
 out+=line([(port[0]-.5,port[1]-.25),(.8,.4),(0,0)],'#795d41',1.4,'3 3')
 out+=box(22,286,44,3,'#574234')+text(22,306,'2 miles',12)+text(471,250,'LEGEND',11)
 for j,(label,col) in enumerate([('Gate-to-temple','#9f481b'),('Branch streets','#7d6246'),('Market stop','#f9d18b')]):
  out+=box(472,258+18*j,15,4,col)+text(493,264+18*j,label,10)
 out+=text(535,38,'N ↑',14)
 return out+'</svg>'
data=[
 ('petri','Compact Petri','4 mile radius audition',4,'mesa','Three main forks curl around close court neighborhoods. Keep two lateral loops open and leave one broad sand wedge so the center reads.','Strong gate-to-temple focus, but easier to lose a sense of a million-person city. Test capacity through apartment floor area, not by adding tiny homes.'),
 ('fan','Branching Fan','5 mile radius working baseline',5,'fingers','Five unequal arms branch from the temple and castle. The market road stays continuous and visibly strongest. Cross-links stitch the outer districts together.','Best balance of legibility and organic scale. Avoid letting equally wide branches compete with the main processional route.'),
 ('beaded','Wide Beaded Network','6 mile radius stress test',6,'arcade','Six outer districts group around major routes, with open desert between them. Use denser apartment hubs near stops, not an even blanket of houses.','Most expansive aerial rhythm, but longer travel gaps. Re-check population capacity, transport links, wall placement and flight visibility without moving the flight.')
]
cards=[]
for i,(k,label,size,r,apt,su,tr) in enumerate(data):
 f=f'art/city-{k}.svg';(p/f).write_text(plot(i,r,size))
 cards.append(dict(id='city-'+k,title=label,kicker=size,summary=su,trade=tr,check='On a separate blockout, show the wall gate, three or more market stops and the temple on one traceable route. Check port access, airside separation and flight corridor against measured local geometry. Keep the camera and shot intact. Save matched aerial and street views, including rejected versions, for the build-history chapter.',images=[dict(file=f,caption='Fixed plan scale at all three city sizes. Block footprints and wall-gate positions are schematic.'),dict(file=f'art/apt-{apt}-plan.svg',caption='One plausible district pairing at the common 60 × 60 m scale; mixes are allowed.'),dict(file=f'art/apt-{apt}-street.svg',caption='Street scale. Preserve thick shade and linked tan apartment masses across any city option.')],refs=[dict(label='Tero et al.: branching network precedent, not the city plan',url='https://pubmed.ncbi.nlm.nih.gov/20093467/'),dict(label='Private concept reference (omitted)',url='[private reference omitted]')]))
(p/'stages/02-city.json').write_text(json.dumps(dict(title='City at three scales',intro='The city map frame and 2-mile bar stay fixed across 4, 5 and 6 mile radius studies. The 15-mile dome is outside this crop. Pair any city with any apartment option; the examples simply show how city, district and street scale stack. Keep the civic core and wall-to-temple route, not silo nodes.',cards=cards),ensure_ascii=False,indent=2))

