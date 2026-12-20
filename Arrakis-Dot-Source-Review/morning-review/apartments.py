from pathlib import Path
import json
p=Path(__file__).parent
# Local dimensions in meters. Each row: x, y, width, depth, height.
sets=[
 ("mesa","Courtyard Mesa","36 × 42 m · 3–4 floors",[(0,0,36,12,10),(0,12,12,18,13),(24,12,12,18,13),(0,30,14,12,10),(22,30,14,12,10)],
 "A near-closed block around a 12 × 18 m court. One recessed entry joins the shaded side lane; the other joins the market street.","Most continuous shade and easiest kit to repeat. The aerial silhouette needs two terrace setbacks so it does not look like a solid slab.","Trace both entries and entrances around the court at eye height; check midday shade and an unchanged flight frame."),
 ("fingers","Terraced Fingers","42 × 48 m · 3–5 floors",[(0,0,42,12,16),(0,12,10,36,13),(16,14,10,28,10),(32,12,10,36,13),(10,34,6,8,7),(26,24,6,8,7)],
 "Three roof ridges join a solid uphill spine. Two pocket courts step down toward the market with a covered cross-gallery.","Most distinctive roofline and easiest to fit a sloping district. More level changes; a step-free entry from the street needs its own test.","Use the same street angle as A and C. Trace a continuous route to both pockets and confirm upper terraces don't become public shortcuts."),
 ("arcade","Split-Court Arcade","48 × 54 m · 4–5 floors",[(0,0,48,10,16),(0,10,12,34,13),(36,10,12,34,13),(12,23,10,9,10),(26,23,10,9,10),(0,44,21,10,13),(27,44,21,10,13)],
 "A through-arcade joins two courts and feeds a shopfront edge. Put public circulation in the middle and private entrances behind deep reveals.","Most adaptable at market junctions, but avoid overbuilding frontage on the quiet side. Keep a clear spine through both courts.","Look down the through-arcade at pedestrian eye height and confirm the next street remains visible at dusk; compare roof mass with the other two.")
]
def wrap(inner):return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 330" role="img" style="font-family:system-ui,sans-serif">'+inner+'</svg>'
def txt(x,y,s,f=14,c='#574132'):return f'<text x="{x}" y="{y}" fill="{c}" font-size="{f}">{s}</text>'
def rect(x,y,w,h,c,extra=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>'
def poly(points,c,extra=''):return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in points)}" fill="{c}" {extra}/>'
def bar(x,y,px,label):return rect(x,y,px,3,'#58422e')+rect(x,y-2,2,7,'#58422e')+rect(x+px-2,y-2,2,7,'#58422e')+txt(x,y+19,label,12)
def plan(row):
 k,_,_,bs,*_=row;x0,y0,sc=166,36,4.15
 out=rect(0,0,600,330,'#eadcc5')+rect(x0,y0,sc*60,sc*60,'#dfc7a7','stroke="#a68d73" stroke-dasharray="3 4"')
 for i in range(0,61,10):out+=rect(x0+i*sc,y0,1,60*sc,'#cdb08f')+rect(x0,y0+i*sc,60*sc,1,'#cdb08f')
 colors=['#af865f','#c49d72','#96704f']
 for i,(x,y,w,d,h) in enumerate(bs):out+=rect(x0+x*sc,y0+y*sc,w*sc,d*sc,colors[i%3],'stroke="#735840" stroke-width="1.8"')
 # Same world/map frame. Ochre lines indicate covered circulation.
 coords={'mesa':[(18,60),(18,50),(18,26),(18,17),(8,17)],
 'fingers':[(13,60),(13,47),(13,27),(30,27),(30,17)],
 'arcade':[(24,60),(24,43),(24,29),(24,14)]}[k]
 out+='<polyline points="'+' '.join(f'{x0+x*sc},{y0+y*sc}' for x,y in coords)+'" fill="none" stroke="#f8e6b3" stroke-width="5" stroke-linejoin="round" stroke-dasharray="5 3"/>'
 out+=txt(20,26,'DISTRICT / PLAN',15)+txt(20,57,'Shared 60 × 60 m frame',12)+txt(20,78,'Pale dash = shaded route',12)+txt(20,98,'Open tan = court / lane',12)+bar(442,265,41.5,'10 m')
 return wrap(out)
def street(row):
 k,_,_,bs,*_=row
 front={'mesa':[(0,14,10),(22,14,10)],'fingers':[(0,10,13),(16,10,10),(32,10,13)],'arcade':[(0,21,13),(27,21,13)]}[k]
 out=rect(0,0,600,330,'#f0ddba')+poly([(0,202),(600,202),(600,330),(0,330)],'#d2b28b')+txt(20,25,'STREET / SAME HEIGHT GUIDE',15)
 scale=8; X=85; ground=250
 for h in (5,10,15):
    y=ground-scale*h
    out+=f'<path d="M45 {y} h532" stroke="#967455" stroke-dasharray="3 5" opacity=".55"/>'+txt(12,y+3,f'{h} m',11)
 for i,(x,y,w,d,h) in enumerate(sorted(bs,key=lambda b:b[1])):
    if y>33:continue
    a=X+x*scale+16;b=ground-y*.8
    out+=rect(a,b-h*8,w*scale,h*8,['#be9b73','#c8aa84','#d2b890'][i%3],'stroke="#8c6a4a"')
 for i,(x,w,h) in enumerate(front):
    a,b=X+x*scale,ground
    out+=poly([(a,b-h*8),(a+16,b-h*8-13),(a+w*8+16,b-h*8-13),(a+w*8,b-h*8)],'#e0c6a0')
    out+=poly([(a+w*8,b-h*8),(a+w*8+16,b-h*8-13),(a+w*8+16,b-13),(a+w*8,b)],'#93734f')
    out+=rect(a,b-h*8,w*8,h*8,['#c39e74','#b99067','#d2af86'][i%3])
    for j in range(max(1,int(w//4))):
      z=a+19+j*28
      for hh in (5,8):
        if z+5<a+w*8:out+=rect(z,b-hh*8,5,11,'#78593d')
    out+=rect(a+20,b-24,13,24,'#604631')
 for x,y in ((245,258),(276,251),(304,254)):
    out+=f'<circle cx="{x}" cy="{y-13}" r="2.8" fill="#4c392d"/>'+rect(x-2,y-11,4,11,'#4c392d')
 out+=bar(467,292,40,'5 m')+txt(19,301,'CLAY MASSES  ·  DARK RECESSES  ·  HUMAN SCALE',11)
 return wrap(out)
cards=[]
for row in sets:
 k,name,size,_,summary,trade,check=row
 a=f'art/apt-{k}-plan.svg'; b=f'art/apt-{k}-street.svg'
 (p/a).write_text(plan(row));(p/b).write_text(street(row))
 cards.append(dict(id='apt-'+k,title=name,kicker=size,summary=summary,trade=trade,check=check,images=[dict(file=a,caption='District plot at common scale; nominal concept dimensions.'),dict(file=b,caption='Street elevation at common height guide; shaded openings are diagrammatic.')],refs=[dict(label='Private concept reference (omitted)',url='[private reference omitted]'),dict(label='Puggioni’s original illustration',url='https://paolopuggioni.artstation.com/projects/blK6Oo')]))
(p/'stages/01-apartments.json').write_text(json.dumps(dict(title='Apartments first',intro='Three connected complexes, not scattered small houses. Thick-looking walls, tan/sand/brown only, recessed entries and roofs stepped around shade. Compare the plans and elevations at matching scales.',cards=cards),ensure_ascii=False,indent=2))
