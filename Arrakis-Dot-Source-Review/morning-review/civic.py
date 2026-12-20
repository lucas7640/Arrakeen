from pathlib import Path
import json
p=Path(__file__).parent
def wrap(s):return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 330" style="font-family:system-ui,sans-serif" role="img">'+s+'</svg>'
def tx(x,y,s,n=12,c='#513b2b'):return f'<text x="{x}" y="{y}" font-size="{n}" fill="{c}">{s}</text>'
def rect(x,y,w,h,c,extra=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>'
def poly(a,c,extra=''):return '<polygon points="'+' '.join(f'{x},{y}' for x,y in a)+f'" fill="{c}" {extra}/>'
def line(a,b,c,d,e,w=1,extra=''):return f'<path d="M{a} {b}L{c} {d}" stroke="{e}" stroke-width="{w}" fill="none" {extra}/>'
def R(x,y,r,c,extra=''):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {extra}/>'
G=267
S=1.55
def y(h):return round(G-h*S,2)
def stair(x1,x2,rise,facing=1):
 if facing<0:x1,x2=x2,x1
 w=(x2-x1)/7
 pts=[(x1,G)]
 for i in range(7):pts.extend(((round(x1+i*w,2),y(rise*i/7)),(round(x1+i*w,2),y(rise*(i+1)/7))))
 pts.extend(((x2,y(rise)),(x2,G)))
 return poly(pts,'#927052','stroke="#72533c" stroke-width="0.8"')
def elevation(i,tower_h,palace_h):
 out=rect(0,0,600,330,'#efdfc6')+rect(0,G,600,63,'#debc92')
 out+=tx(18,25,'CIVIC SKYLINE / COMMON ELEVATION',14)
 for h in (0,40,100,150):
  out+=line(45,y(h),572,y(h),'#9a7a5d',1,'stroke-dasharray="3 5" opacity=".63"')+tx(8,y(h)+4,f'{h} m',10)
 # Three visibly different towers.
 if i==0:
  out+=poly([(166,G),(166,y(124)),(177,y(135)),(202,y(135)),(207,y(101)),(207,G)],'#bd9369','stroke="#7d5b40"')
  out+=poly([(184,G),(184,y(128)),(203,y(133)),(207,y(101)),(207,G)],'#d2ac7c')+rect(197,y(107),9,21,'#70513d')
 elif i==1:
  out+=poly([(145,G),(145,y(119)),(176,y(128)),(179,G)],'#af835f','stroke="#7d5b40"')
  out+=poly([(190,G),(190,y(145)),(217,y(139)),(220,G)],'#c59b6f','stroke="#7d5b40"')
  out+=rect(176,y(85),17,7,'#755640')+rect(175,y(23),20,9,'#9a7253')
 else:
  out+='<path d="M147 267 V98 Q147 74 170 73 H209 Q216 76 217 91 V143 Q212 157 201 165 V267Z" fill="#ba946e" stroke="#76543d"/>'
  out+=poly([(198,y(100)),(218,y(100)),(215,y(69)),(196,y(59))],'#87664c')
 # Platform examples are colored, dashed lines test positions only.
 out+=poly([(207,y(64)),(241,y(64)),(232,y(59)),(204,y(59))],'#714c37')
 for h in (40,100):
  out+=line(207,y(h),246,y(h),'#9a4c25',2,'stroke-dasharray="3 2"')+tx(249,y(h)+3,f'{h} m study',10,'#783613')
 out+=rect(91,y(26),79,26*S,'#b28c69','stroke="#8b6648"')+rect(102,y(17),20,17*S,'#765941')
 out+=tx(77,290,'ADJOINING TEMPLE',11)+tx(152,308,f'ALIA · {tower_h} m concept',13)
 # Paul: strong diagonals, stairs prominent, but no pyramid.
 if i==0:
  out+=poly([(362,G),(369,y(75)),(391,y(90)),(410,y(90)),(407,G)],'#b58d66','stroke="#795940"')
  out+=poly([(439,G),(435,y(90)),(461,y(90)),(485,y(72)),(491,G)],'#c5a175','stroke="#795940"')
  out+=rect(405,y(76),34,76*S,'#967253')+rect(416,y(54),15,54*S,'#72503a')
  out+=stair(380,423,20)+stair(467,423,20,-1)
 elif i==1:
  out+=poly([(356,G),(368,y(68)),(393,y(95)),(414,y(102)),(448,y(84)),(462,y(30)),(473,G)],'#b88d67','stroke="#795940"')
  out+=poly([(399,G),(402,y(44)),(430,y(105)),(455,y(99)),(475,y(62)),(487,G)],'#d0aa7f','stroke="#795940"')
  out+=rect(423,y(55),22,55*S,'#72513c')+stair(361,425,24)+stair(499,441,24,-1)
 else:
  out+=poly([(358,G),(370,y(68)),(409,y(115)),(438,y(104)),(473,y(66)),(488,G)],'#c59d74','stroke="#795940"')
  out+=poly([(391,G),(399,y(68)),(423,y(94)),(461,y(66)),(466,G)],'#a97f5b')
  out+=rect(420,y(66),19,66*S,'#765540')+stair(350,410,14)+stair(377,430,25)+stair(407,455,35)
 out+=tx(370,308,f'PAUL · {palace_h} m concept',13)+tx(350,286,'STAIRS AND FORECOURT',11)
 return wrap(out)
def diagram(i):
 out=rect(0,0,600,330,'#efdfc6')+tx(18,24,'COURT / ACCESS STUDY',14)
 out+=rect(138,95,324,185,'#d9bd94','rx="26" stroke="#806247" stroke-width="2.5"')
 # Circumferential shade outside protected middle.
 out+='<path d="M162 236V132Q162 112 183 112H230 M437 236V132Q437 112 416 112H370" stroke="#ad825a" stroke-width="13" fill="none" stroke-linecap="round"/>'
 out+=rect(154,43,102,52,'#b1875e','stroke="#74543c"')+tx(161,71,'TEMPLE',10)+rect(260,48,81,49,'#a27755','stroke="#74543c"')+tx(274,65,'KEEP CORE',10)
 out+=poly([(280,88),(323,88),(334,115),(276,115)],'#7f5639')+tx(280,111,'LEDGE',10,'#fff2dc')
 ax=[[(208,64),(246,64),(264,74),(299,74),(300,103)],[(209,59),(255,59),(267,72),(300,75),(299,103)],[(211,72),(244,67),(277,80),(299,80),(299,103)]][i]
 for a,b in zip(ax,ax[1:]):out+=line(*a,*b,'#fff1c6',4)
 out+=tx(15,60,'Pale = private route',11)+tx(15,79,['Straight vestibule','Twin-pier gallery','Side bridge and turn'][i],11)
 for x,y0,l in ((213,168,'Front'),(300,222,'Middle'),(393,243,'Corner'),(300,262,'Back')):
  out+=line(x,y0,299,111,'#96532e',1.4,'stroke-dasharray="4 3"')+R(x,y0,4,'#624632')+tx(x+5,y0-3,l,10)
 out+=tx(303,309,'City approach / center aisle',12)+line(299,316,299,269,'#715139',2)
 out+=tx(375,45,'Rounded rectangle',11)+tx(376,64,'~160 × 95 m study',10)
 return wrap(out)
sets=[
 ('needle','Notched Needle',135,'26 × 34 m','A slim shaft with a deep notch and a straight, sheltered walk-out from the lift and stair core.','Strongest isolated silhouette. The small notch may disappear at pilot distance.',
 'Diagonal Gate',90,'75 × 42 m','A narrow tall gateway framed by inward-slanting buttresses. One broad axial stair divided by two landings.','The entry reads head-on. Its court edge is less shaded than the other two.'),
 ('twin','Twin Piers',145,'40 × 28 m','Asymmetric slabs leave a tall vertical slot. A ledge bridges them and then projects toward the court. Two approaches connect to a sheltered gallery.','The slot separates this landmark from the palace, but may visually close from an oblique cockpit angle.',
 'Switchback Palace',105,'68 × 38 m','Offset diagonal volumes with two visible side stairs meeting at a raised gate.','More depth and procession, but the split stair is less obvious head-on.'),
 ('monolith','Sculpted Monolith',125,'42 × 30 m','A rounded rectangular shaft with a scooped corner and a projecting wedge. A side bridge joins the temple to the core before the walk-out.','The solid mass survives distance; check the carved platform does not hide Alia from the near side.',
 'Folded Ridge Palace',115,'65 × 36 m','A narrow folded silhouette with three visible stair flights and a high, deeply recessed entry.','Strongest diagonals and narrowest footprint. Needs the most careful stair and landing blockout.')
]
cards=[]
for i,(k,tn,th,tw,ts,tt,pn,ph,pw,ps,pt) in enumerate(sets):
 e=f'art/civic-{k}-pair.svg';d=f'art/civic-{k}-court.svg'
 (p/e).write_text(elevation(i,th,ph));(p/d).write_text(diagram(i))
 ref1=dict(label='Puggioni illustration, light and layered masses only',url='https://paolopuggioni.artstation.com/projects/blK6Oo')
 ref2=dict(label='1 Kings 6, textual porch-to-sanctuary sequence',url='https://bible.usccb.org/bible/1kings/6')
 ref3=dict(label='St Peter’s Square, colonnade precedent only, not an oval plan',url='https://www.basilicasanpietro.va/en/san-pietro/the-square/')
 cap=dict(file=e,caption='Alia at left and Paul at right, same elevation ruler across all three pairs. Pairings are examples, not bundles.')
 cards+=[dict(id='alia-'+k,title='Alia: '+tn,kicker=f'{th} m tower · {tw} base · exploratory',summary=ts,trade=tt,check='Walk the temple-to-ledge route, including lift/stair, sheltered approach and parapet. Compare a 40 m and a 100 m ledge in the same rounded-rectangle court; neither is chosen. Check sight rays from near, middle, rear and both side pockets and face readability from a separate ground view. Wait for the design drawing.',images=[cap,dict(file=d,caption='Proposed route and sight-ray positions, not a measured visibility result.')],refs=[ref1,ref3]),dict(id='paul-'+k,title='Paul: '+pn,kicker=f'{ph} m high · {pw} base · exploratory',summary=ps,trade=pt,check='View the diagonal silhouette and stair approach from the existing shot and a separate street view. Check walkable landings in the blockout, and leave the temple/castle axis and aircraft corridor unchanged. No larger second pyramid.',images=[cap],refs=[ref2])]
(p/'stages/03-civic.json').write_text(json.dumps(dict(title='Alia’s tower and Paul’s palace',intro='Six independently rateable silhouettes. All height and footprint labels are exploratory. The paired scale studies do not lock a combination. Alia’s projecting ledge faces a rounded-rectangle courtyard. Keep its details open for the design drawing; the 40 m and 100 m markers are only sightline studies.',cards=cards),ensure_ascii=False,indent=2))

