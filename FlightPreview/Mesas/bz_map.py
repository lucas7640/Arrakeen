import json,math
from pathlib import Path
from math import *
from collections import Counter
out=Path(__file__).parent
q=json.loads((out/'Inland/layout.json').read_text())
main=q['roads'][0][0];keep=q['roads'][1][0]
class Street:
 def __init__(self,p):
  self.p=p;self.l=[0]
  for a,b in zip(p,p[1:]):self.l.append(self.l[-1]+dist(a,b))
 def pt(self,s):
  from bisect import bisect_right
  i=max(0,min(len(self.p)-2,bisect_right(self.l,s)-1));t=(s-self.l[i])/(self.l[i+1]-self.l[i])
  return tuple(x+(y-x)*t for x,y in zip(self.p[i],self.p[i+1]))
 def loc(self,s,d):
  x,y=self.pt(s);a,b=self.pt(s-23);u,v=self.pt(s+23);l=hypot(u-a,v-b)
  return x-d*(v-b)/l,y+d*(u-a)/l
def overlap(a,b):
 for p in [a,b]:
  for (x,y),(u,v) in zip(p,p[1:]+p[:1]):
   l=hypot(u-x,v-y)
   def spans(poly):
    s=[((i-x)*(v-y)-(j-y)*(u-x))/l for i,j in poly];return min(s),max(s)
   c,d=spans(a);e,f=spans(b)
   if min(d,f)-max(c,e)<.002:return False
 return True
segments=[];lots=[];polys=[]
for j,(pts,a,h) in enumerate([(main[24:32],52,73),(main[31:39],154,74),(keep[:13],154,108)]):
 way=Street(pts);end=way.l[-1]-h;n=round((end-a)/28);w=(end-a)/n
 segments.append((pts,a,end,n))
 for sign in [-1,1]:
  for i in range(n):
   u=a+i*w+(5 if i and i%6==0 else 0);v=a+(i+1)*w
   kind={2:'inn',5:'watch',7:'guild',8:'workshop'}.get((i+(2 if sign>0 else 0))%9,'market')
   lots.append((j,sign,i,u,v,kind))
   for c,d in [(8,13),(13,37),(38.5,44.5)]:
    poly=[way.loc(s,sign*y) for s,y in [(u,c),(v,c),(v,d),(u,d)]]
    turns=[(y[0]-x[0])*(z[1]-x[1])-(y[1]-x[1])*(z[0]-x[0]) for x,y,z in zip(poly,poly[1:]+poly[:1],poly[2:]+poly[:2])]
    assert min(turns)>0 or max(turns)<0
    assert not any(overlap(poly,other) for other in polys),(j,sign,i)
    polys.append(poly)
print('Plan',len(polys),len(lots),Counter(x[-1] for x in lots))
print('Developed length',sum(b-a for _,a,b,_ in segments),'frontage',sum(v-u for _,_,_,u,v,z in lots),'market',sum(v-u for _,_,_,u,v,z in lots if z=='market'))
print([(a,b,n) for _,a,b,n in segments])

