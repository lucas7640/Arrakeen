from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
dest=out/'Arrakis_Windcourt.blend'
assert not dest.exists() and Path(D.filepath).resolve()==(out/'Windcourt/Before.blend').resolve()
root=group('170 | Windcourt • ventilation studies')
tan,cap,wood,pave=[D.materials['Basin | '+n] for n in ['Pale dune plaster','Chalk coping','Palm lattice','Waystone']]
st=Street(segments[1][0])
rows=[]
for j,sign,i,u,v,k in lots:
 if j!=1 or sign!=1 or i>2:continue
 t=u+1.66;levels=3+(i+j+sign)%3;roof=4.77+3.48*(levels-1)
 h=roof+[3.6,5,4.2][i]
 x,y=st.loc(t,7.4);a,b=st.pt(t-23);c,d=st.pt(t+23);ang=atan2(d-b,c-a)
 rows.append((t,x,y,h,ang))
 g=group(['171 | Inn','172 | High market','173 | Arcade'][i],root)
 B=Batch(g,'Barjeel '+str(i+1))
 def block(m,u,v,z,w,d,H):B.box(m,x+cos(ang)*u-sin(ang)*v,y+sin(ang)*u+cos(ang)*v,z,w,d,H,ang)
 low=h-[2.64,3.55,3.1][i]
 block(tan,0,0,4.75,2.5,2.5,.45)
 for r in [-1,1]:
  block(tan,r*1.15,0,5.2,.2,2.5,low-5.2)
  z=6.35 if r<0 else 5.2
  block(tan,0,r*1.15,z,2.1,.2,low-z)
  for u0 in [-1.15,-.36,.36,1.15]:
   w=.2 if abs(u0)>1 else .12
   block(tan,u0,r*.97,low,w,.56,h-low-.24)
   if w<.2:block(tan,r*.97,u0,low,.56,w,h-low-.24)
   else:block(tan,r*.97,u0,low,.56,w,h-low-.24)
  for z in (low-.24,h-.43):
   block(wood,.80*r,0,z,.084,3.25,.095);block(wood,0,.8*r,z-.11,3.25,.084,.095)
  block(cap,1.24*r,0,low-.14,.19,2.68,.16)
  block(cap,0,1.24*r,low-.14,2.28,.19,.16)
 for l in range(levels-1):
  d=.93+1.65*l
  block(tan,0,1.24+d/2,4.79+3.48*l,2.11,d,2.93)
 block(cap,0,0,h-.24,2.83,2.83,.16);block(tan,0,0,h-.08,2.59,2.59,.08)
 B.flush();print('barjeel',i,t,x,y,h,roof)
B=Batch(group('174 | Customs transitions'),'Customs walk')
B.rings(pave,[[(x,y,z+f) for x,y,z in [(3384,1598,.08),(3411,1598,.591),(3411,1622,.591),(3384,1622,.08)]] for f in (-.16,0)])
for y,z in [(1610,.575),(2070,.62)]:B.box(pave,3753,y,.315,24,24,z-.315)
B.flush()
D.texts['START HERE.txt'].write('\n170 Windcourt • three hollow ventilation towers above the west arcade. 174 Customs walk paving. Visual models only.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
