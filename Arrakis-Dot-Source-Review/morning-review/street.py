from pathlib import Path
from math import sin,cos,pi,atan2,hypot
from random import Random
import json
p=Path(__file__).parent
BG='#efdfc5'; INK='#4a3424'; SUN='#a55224'; SHADE='#8b694a'; SAND='#d8b68c'; DUST='#ad8762'; PALE='#f8e7bd'; FR='#695747'
def svg(a):return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 330" role="img" style="font-family:system-ui,sans-serif">'+a+'</svg>'
def rec(x,y,w,h,c,e=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {e}/>'
def txt(x,y,s,n=12,c=INK):return f'<text x="{x}" y="{y}" font-size="{n}" fill="{c}">{s}</text>'
def dot(x,y,r,c,e=''):return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" {e}/>'
def ln(points,c,w=2,dash=''):
 return '<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in points)+f'" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" fill="none" '+(f'stroke-dasharray="{dash}"' if dash else '')+'/>'
def shape(points,c,e=''):
 return '<polygon points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in points)+f'" fill="{c}" {e}/>'
def title(a,b):return rec(0,0,600,330,BG)+txt(18,24,a,14)+txt(18,45,b,11)
def note(a,b):return txt(18,292,a,11)+txt(18,311,b,11)
def figure(x,y,c=INK,h=18):
 return dot(x,y-h,2.8,c)+rec(x-2.2,y-h+3,4.4,h-3,c)
def roads(i):
 a=title('GATE TO TEMPLE / ARRIVAL CONCEPT',['A. SHADED PROCESSION','B. LINKED COURTYARDS','C. TERRACE MARKET'][i])
 a+=rec(36,109,28,113,FR)+rec(535,108,30,113,INK)+txt(27,92,'WALL GATE')+txt(503,93,'TEMPLE')
 if i==0:
  axis=[(63,167),(198,167),(265,148),(379,148),(437,165),(536,165)]
  a+=ln(axis,PALE,28)+ln(axis,SUN,4)
  for x,y in ((101,141),(144,141),(185,141),(287,119),(330,119),(369,119),(438,140),(478,140)):
   a+=rec(x,y,31,14,SHADE)
  a+=ln([(75,218),(194,218),(263,199),(437,199),(515,214)],FR,3,'7 5')
  a+=txt(201,253,'Rear service lane keeps loading out of the procession.')
 elif i==1:
  axis=[(63,166),(165,166),(250,155),(340,171),(431,150),(536,164)]
  a+=ln(axis,PALE,24)+ln(axis,SUN,4)
  for j,(x,z) in enumerate(((119,85),(263,179),(391,65))):
   a+=rec(x,z,82,65,SHADE)+rec(x+11,z+11,60,43,PALE)
   a+=ln([(x+41,z+(65 if not j%2 else 0)),(x+41,z+(79 if not j%2 else -12))],SUN,3)
  a+=ln([(77,245),(263,258),(425,245),(507,225)],FR,3,'7 5')
  a+=txt(183,272,'A legible through route passes shaded side courts.')
 else:
  axis=[(64,181),(147,177),(225,164),(323,170),(436,156),(535,165)]
  a+=ln(axis,PALE,25)+ln(axis,SUN,4)
  a+=ln([(102,163),(152,109),(333,104),(426,107),(476,158)],SHADE,17)
  for j,x in enumerate((173,223,273,323,374)):a+=rec(x,80+(j%2)*4,38,12,FR)
  a+=ln([(82,243),(201,226),(364,226),(491,223)],FR,3,'7 5')
  a+=txt(173,267,'Level route below, shaded overlooks above.')
 return svg(a+note('Ochre: public through route. Dashed brown: freight or service.','Add one mini-market outside each spaceport customs exit.'))
def port(i):
 a=title('OCTAGONAL SPACEPORT / CONFIGURATION',['A. FULL RING','B. SPLIT RING','C. TANGENT TERMINAL'][i])
 x,y=292,149
 a+=shape([(x+105*cos(pi/8+j*pi/4),y+97*sin(pi/8+j*pi/4)) for j in range(8)],'#e3cca9','stroke="#67513c" stroke-width="3"')
 angles=list(range(8)) if i!=1 else [0,1,3,4,5,7]
 for j in angles:
  t=j*pi/4;xx=x+68*cos(t);yy=y+61*sin(t)
  a+=dot(xx,yy,16,'#bb9670','stroke="#69513c" stroke-width="1.2"')+ln([(xx,yy),(xx-9*cos(t),yy-9*sin(t))],PALE,2)
 if i==0:
  a+=rec(56,108,83,50,'#b0835e','stroke="#71543a"')+txt(42,99,'TRANSPORT BERTH',10)+ln([(140,133),(188,129),(396,129),(469,107)],FR,2,'6 4')
  a+=ln([(292,150),(292,239),(292,279)],SUN,4)+rec(313,252,48,17,SHADE)+txt(314,265,'MARKET',8)
 elif i==1:
  a+=rec(406,76,106,47,'#b0835e','stroke="#71543a"')+txt(404,68,'TRANSPORT BERTH',10)+ln([(460,77),(437,46),(294,45),(291,70)],FR,2,'6 4')
  a+=ln([(292,90),(292,241),(292,276)],PALE,15)+ln([(292,90),(292,241),(292,276)],SUN,3)+rec(222,248,50,17,SHADE)+txt(226,260,'MARKET',8)
 else:
  a+=rec(452,106,103,58,'#b0835e','stroke="#71543a"')+txt(452,97,'TRANSPORT BERTH',10)+ln([(452,135),(408,122),(404,69),(301,53)],FR,2,'6 4')
  a+=ln([(226,198),(174,245),(118,251)],SUN,4)+rec(161,250,53,17,SHADE)+txt(165,263,'MARKET',8)
 a+=txt(13,215,'OUTER BERTH')+txt(13,234,'Separate from public flow',10)
 return svg(a+note('Ochre: passenger access. Dashed brown: freight. Circles face inward.','Schematic only. Compare 350 m and 500 m transport lengths in the measured scene.'))
def groups(i):
 a=title('GROUND PROGRESSION / CROWD STAGING',['A. QUIET ARRIVALS','B. PILGRIM GATHERING','C. NEIGHBORHOOD TRADING'][i])
 a+=rec(45,79,510,170,'#ddc29b','rx="12" stroke="#957451"')
 if i==0:
  a+=rec(57,94,112,48,SHADE)+txt(62,111,'CUSTOMS',12,PALE)+rec(438,107,95,41,SHADE)+txt(443,132,'MINI-MARKET',11,PALE)
  a+=ln([(159,156),(295,157),(461,172),(541,170)],SUN,3)+ln([(63,226),(361,226),(525,213)],FR,2,'7 5')
  spots=[(190,161),(205,173),(271,164),(283,176),(350,166),(374,177),(479,171)]
 elif i==1:
  a+=rec(231,80,141,38,SHADE)+txt(254,105,'ALIA’S TERRACE',12,PALE)
  a+=ln([(303,244),(303,134)],SUN,3,'6 4')
  spots=[(a,b) for x in (163,369) for a,b in [(x+d,144+(d%31)) for d in range(0,77,11)]]+[(180,199),(192,204),(203,199),(403,200),(411,207)]
  a+=txt(274,231,'CLEAR AISLE',10)
 else:
  for k in range(4):
   x=96+k*104;a+=rec(x,85,68,32,SHADE)+rec(x+5,121,58,5,FR)
  a+=ln([(72,217),(504,217)],SUN,3)
  spots=[(112,157),(132,151),(158,183),(225,158),(272,182),(295,168),(337,155),(400,181),(456,151),(472,152),(500,187),(513,197)]
 for j,(x,y) in enumerate(spots):a+=figure(x,y,[INK,'#9f5534','#6d5947'][j%3],14 if j%5==0 else 18)
 msg=['Stagger groups between shade pockets. Keep freight separate.','Compress the event crowd into the side banks, not every street.','Hands and bundles at a few near stalls; static detail farther away.'][i]
 return svg(a+note(msg,'Human-scale concept and placement study, not a local crowd simulation.'))
def timeline(i,beats):
 a=title('FIVE MINUTES / EDITING BEATS',['A. APPROACH TO ARRIVAL','B. CITY-FIRST REVEAL'][i])
 left=110;w=466
 for t in range(0,301,60):
  x=left+t/300*w;a+=ln([(x,70),(x,251)],'#ac8d68',1,'3 4')+txt(x-12,68,f'{t//60}:00',10)
 start=0
 for j,(end,label,_) in enumerate(beats):
  row=81+j*24;x=left+start*w/300;ww=(end-start)*w/300
  a+=txt(18,row+11,label,11)+rec(x,row,ww,12,[SUN,SHADE,FR,'#a6794e'][j%4],'rx="2"')
  start=end
 return svg(a+note('Each bar is an editorial allotment, not a keyed camera move.','If geography disagrees, rearrange the edit or use a separate cutaway.'))
def access(i):
 a=title('ALIA’S LEDGE / SIGHTLINE SECTION',['A. LOWER STUDY','B. HIGH STUDY','C. SHELTERED PROJECTING STUDY'][i])
 ground=245;x=144;h=[64,148,110][i]
 a+=rec(0,ground,600,85,'#dcc09a')+rec(83,61,62,184,SHADE)
 a+=rec(x,ground-h,65 if i==2 else 42,9,'#6f4e3b')
 speaker=(x+33,ground-h-12)
 a+=figure(speaker[0],speaker[1]+10,INK,17)
 for j,k in enumerate((236,351,479)):
  a+=figure(k,ground,INK)+ln([(k,ground-15),speaker],SUN,1.5,'5 3')
 a+=ln([(98,225),(98,ground-h+4),(141,ground-h+4)],PALE,3)
 if i==2:a+=rec(x-4,ground-h-36,75,5,SAND)+txt(209,ground-h-32,'shade lip',10)
 a+=txt(154,ground-h-23,['40 m study','100 m study','Between studies; height open'][i],11)
 return svg(a+note('Dashed traces are checks to measure, not demonstrated clear rays.','Test front / rear / corners; verify access plus face scale from eye height.'))
refs={
 'market':[{'label':'UNESCO: Tabriz interconnected covered market complex','url':'https://whc.unesco.org/en/list/1346/'}],
 'port':[{'label':'Spaceport America operator: hangar, astronaut and crew zones','url':'https://brochure.virgingalactic.com/preflight/'}],
 'crowd':[{'label':'Blender manual: reusable instances','url':'https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/instances.html'}],
 'flight':[{'label':'Patrice Vermette on Dune’s practical ornithopter','url':'https://www.pushing-pixels.org/2024/04/10/production-design-of-dune-interview-with-patrice-vermette.html'}],
 'access':[{'label':'St Peter’s Square: enclosing colonnades only','url':'https://www.basilicasanpietro.va/en/san-pietro/the-square/'},{'label':'Blender camera and viewport framing','url':'https://docs.blender.org/manual/en/4.5/render/cameras.html'}]
}
def card(k,n,title_,kicker,summary,trade,check,im,cap):
 id=f'{k}-{n+1}'
 f=f'art/{id}.svg';(p/f).write_text(im)
 return dict(id=id,title=title_,kicker=kicker,summary=summary,trade=trade,check=check,images=[dict(file=f,caption=cap)],refs=refs[k])
def write(f,t,i,c):
 (p/'stages'/f).write_text(json.dumps(dict(title=t,intro=i,cards=c),ensure_ascii=False,indent=2))
market=[
 ("Shaded Procession","10–12 m public spine, concept","One bent but legible route from the wall gate through three recessed bazaars to the temple. Repeat shaded arcades with short light breaks.","Easiest to navigate and film, but repetition needs changes in canopy length and court rhythm."),
 ("Linked Courtyard Bazaar","22–32 m side courts, concept","Alternate three deep-shade courts off a direct walking lane. Let the open center of each court frame a distinct stall cluster.","More episodic and varied; side courts can confuse navigation if the next route marker is hidden."),
 ("Terrace Market","Two public levels with a level bypass","A level pedestrian spine continues to the temple, with a shaded upper gallery for overlooks and lower freight access behind shops.","Best vertical texture from the aircraft, most stair and ramp checks on foot.")
]
write('04-markets.json','Gate-to-temple markets','Pick a market rhythm without changing the protected wall-to-temple axis. Put mini-markets on the city side of spaceport customs; show a public route and a separate freight/service route.',[card('market',i,*a,'Trace the continuous main route at eye height. Check high-sun shade and sunset readability. Exclude crowds and loading from the reserved pedestrian strip.',roads(i),'Plan schematic with public path and service positions.') for i,a in enumerate(market)])
ports=[
 ("Full Octagon","Eight inward-facing pads, concept","Strong circular order from the ornithopter. Customs at the city edge, cargo on the outer edge, and a distinct transport berth beyond the polygon.","Clearest aerial geometry. Can bottleneck if people, tugs and carts enter the same inner ring."),
 ("Split Octagon","Two pad arcs and a protected central axis","Keep the enclosing outline but break the pads into opposing arcs around a protected customs approach. Move the oversized berth beyond the freight-side arc.","Best visible separation. Slightly weaker ring silhouette and fewer pad positions."),
 ("Tangent Terminal","Pad ring with offset customs","Use one uninterrupted landing ring and set customs, arrival court and mini-market along a passenger tangent. A rear service road reaches the detached transport berth.","Most expansion room for a large ship. Longer walk from the far side of the pad ring.")
]
write('05-spaceport.json','Octagonal spaceport','Compare the same functional pieces, not different planets: inward-facing pads, clear public crossing, rear freight, and a berth for the hero transport. Operator precedent supports separate human and hangar scale, not our shape or dimensions.',[card('port',i,*a,'In the test copy overlay hero and escort swept wing envelopes, ship path and extended feet. Fit both 350 m and 500 m lengths, check approach and dust occlusion from cockpit, and verify passenger/freight routes separately.',port(i),'Top-down option with passenger, cargo and transport separation.') for i,a in enumerate(ports)])
crowds=[
 ("Quiet Arrivals","Low motion / a few near actors","Put family-size groups between customs and the outside mini-market. Use hand-carried cases and bundles rather than long lines of identical silhouettes.","Reads as a journey through the district; needs a ground insert if small in the aerial view."),
 ("Pilgrim Gathering","Tightly grouped event crowd","Cluster people shoulder-to-shoulder in several facing banks near Alia’s ledge, with protected gaps on the central and side routes. Outside the court, return to human-scale quiet pockets.","Clearest major event impression, but the densest near figures need careful spacing and more distinct poses."),
 ("Dusk Street Routine","Micro-actions under shade","Animate a few vendors folding cloth, travelers pausing in shade and residents returning through recessed doors. Use distant shared static silhouettes elsewhere.","Feels lived in without crowding the flight view. Too many animated objects compete with the people you want the audience to notice.")
]
write('06-daily-life.json','People and daily life','Quiet arrivals, routine activity and dense occasions have different rhythms. Reuse silhouettes at distance; animate a handful of near figures, then add crowd density only where the story needs it.',[card('crowd',i,*a,'Check two seconds at playback speed from the pilot shot and a separate ground viewpoint. Confirm crowds read at the intended distance, avoid visible loops, preserve aisles, and never cross freight paths.',groups(i),'Placement and pose clusters, drawn as concept markers.') for i,a in enumerate(crowds)])
beat_sets=[
 [(35,'Dunes','0:00–0:35 dunes and escort'),(75,'Shield Wall','0:35–1:15 plateau wall and gate'),(123,'Markets','1:15–2:03 gate road and markets'),(172,'Civic center','2:03–2:52 temple, Keep and palace'),(240,'Spaceport','2:52–4:00 port and touchdown'),(300,'City exit','4:00–5:00 apartments, escort and pull-away')],
 [(30,'Dunes','0:00–0:30 sunset, low desert'),(67,'Wall','0:30–1:07 cross the wall'),(112,'Palace','1:07–1:52 civic skyline first'),(166,'City and trade','1:52–2:46 branching streets and markets'),(236,'Spaceport','2:46–3:56 octagon and transport'),(300,'Return view','3:56–5:00 wall and city receding')]
]
def flight(i,t,k,tr):
 beats=beat_sets[i]
 return card('flight',i,t,'5:00 editorial plan, not a built path','; '.join(q[2] for q in beats)+'.',tr,'Mark what the saved route actually reveals and when. If order differs, recut footage or use a separately labeled view rather than moving the current camera. Check screen scale, readable canopy gaps and all aircraft clearance. Export dated matching frames for the later build-history chapter.',timeline(i,beats),'Timeline bars total 300 seconds; no Blender render timings asserted.')
write('07-flight.json','Five-minute ornithopter edit','Two alternate editorial orders. The original camera and route remain read-only. Follow the fly-through with ground-level pilgrim scenes and a build-history chapter using same-angle iterations, including rejected layouts.',[flight(0,'Approach → Arrive','A','The gate-to-temple route becomes the story. If the port is visible earlier, don’t manufacture a continuous route just to fit the edit.'),flight(1,'Skyline → Street Network','B','The skyline gives orientation before small details. Viewers may need a separate establishing inset to understand how the markets connect back to the gate.')])
acs=[
 ("40 m ledge study","Lower height trial · not approved","Try a straight walk from a protected stair/lift core through a short vestibule onto a projecting stage. Check back rows and nearby steep upward angles.","Likely easier to read human scale than the higher study, but might blend into the temple from the air."),
 ("100 m ledge study","Higher height trial · not approved","Try dual protected approaches into a larger ledge. Mark a potential separate ground insert or closer speaker view as editorial, not part of the fixed flight.","Stronger tower scale; faces and gestures can become unreadable at courtyard distance. Parapet or platform underside may hide the speaker."),
 ("Sheltered projecting gallery","Height and form open for the design drawing","Try an offset side bridge into a turning vestibule and a wider projecting gallery. Use a thin shade lip and minimal side walls so the speaker can stand near the front.","Best covered access, but the shade lip, side projection or near wall may block diagonal views. Don’t commit to a height or a form before the drawing.")
]
write('08-access.json','Alia ledge: access and sightlines','The rounded-rectangle court is fixed design direction. Ledge height and form are not. Preserve one front public corridor and separate the private temple-to-ledge route from crowd circulation. None of this is an accessibility or code determination.',[card('access',i,*a,'Use eye-height markers in the near row, rear center and both corners; trace rays to the standing speaker, not the slab. Check parapet occlusion, shadows, full walk-out and staging clearance. For a wider geometry comparison, keep the same court and view positions.',access(i),'Concept section only, with approximate relative elevations; not a calculated sightline proof.') for i,a in enumerate(acs)])

