# Arrakeen 1.6.11d | Industrial activity. Built on 1.6.11c3. "-- save" writes the checkpoint.
# The approved harvester delivery (carrier, cables, inbound harvester) is not touched.
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'lib.py').read_text('utf8'));exec((P/'traffic.py').read_text('utf8'))
assert Path(D.filepath).stem=='Arrakis_1_6_11c3_Bazaar'
target=P/'Arrakis_1_6_11d_Works.blend';assert not target.exists()
s.frame_set(1);base=signature();assert base==json.loads((P.parent/'Tides1611b'/'signature.json').read_text('utf8'))
C=newcoll('173a | Works • receiving yard');Z=32.05                         # yard deck is at 32 m
sleds=[sled('Works | Sled • '+n,m) for n,m in (('sand','Supply freighter v03 | container, sand'),('red','Supply freighter v03 | container, rust red'),('copper','Spice copper'),('plaster','Pale dune plaster'))]
kinds=[dray()]+[[q] for q in sleds]
def train(phase,loads):return [(phase,0,0)]+[(phase,19+20*i,1+k) for i,k in enumerate(loads)]
# A | freight circuit around the two receiving lanes, in the middle of the pilot's view
rA,LA=route('Works | Route A',[(4484,-14165+43),(4962,-14165+43),(4962,-14690),(4484,-14690)],Z)
convoy('Works | Freight circuit',C,rA,LA,train(.03,[0,1,3])+train(.29,[2,0])+train(.55,[1,3,0])+train(.80,[3,2]),kinds,340.,5,.2)
# B | north service road
rB,LB=route('Works | Route B',[(5012,-14126),(5012,-14102),(5985,-14102),(5985,-14126)],Z,11.5)
convoy('Works | North road',C,rB,LB,train(.10,[1,0])+train(.45,[3,2,1])+train(.77,[0,3]),kinds,320.,6,.2)
# C | third harvester pulls up behind the one waiting in lane 2 (frames 560 to 1080, once)
hv=[o for o in D.objects['Collector • waiting control'].children if o.type=='MESH'];assert len(hv)>10 and all(np.allclose(np.array(o.matrix_local),np.eye(4),atol=1e-4) for o in hv)
def creep():
    w=M('DIVIDE',M('SUBTRACT',seconds(),(560-1)/24.),520/24.,clamp=True);e=M('MULTIPLY',M('MULTIPLY',w,w),M('SUBTRACT',3.,M('MULTIPLY',w,2.)));return XYZ(0.,M('MULTIPLY',e,-100.),0.),None
place('Works | Harvester pulling up',C,[(4849,-14228,32.18,0.,0)],[hv],creep)
# D | travelling unloading crane over lane 2: frame along the lane, trolley across it
st,am,lp,dk='Carbon steel','Landing • orange','Niche lamp','Basalt';W=46.
frame=[]
for y in (-9,9):
    frame+=[(0,y,38.2,2*W+7,3.2,4.4,am),(0,y,35.7,2*W-6,.5,.6,lp)]
    for x in (-W,W):frame+=[(x,y,18,3.4,3.4,36,st,.8,.8)]
for x in (-W,W):frame+=[(x,0,1.7,5.2,30,3.0,dk),(x,0,30,2.2,18,2.4,st),(x,0,42,6,8,4.5,'Pale dune plaster')]
gantry=source('Works | Crane frame',boxes('Works | Crane frame',frame))
trolley=source('Works | Crane trolley',boxes('Works | Crane trolley',[(0,0,42.4,13,22,3.6,'Pale dune plaster'),(0,0,37,2.6,2.6,9,st),(0,0,32.6,9,9,3.0,am,.6,.6),(5.5,0,40.3,1.2,8,.6,lp),(-5.5,0,40.3,1.2,8,.6,lp)]))
place('Works | Crane',C,[(4849,-14318,32.,0.,0)],[[gantry]],lambda:(XYZ(0.,swing(84.,728,44.),0.),None))
place('Works | Crane hoist',C,[(4849,-14318,32.,0.,0)],[[trolley]],lambda:(XYZ(swing(38.,722,30.),swing(84.,728,44.),0.),None))
# E | a few crew standing clear between the lanes and by the control house, still figures from the existing palette
rng=np.random.default_rng(1611);pil=[[D.objects['Pilgrim %02d'%q]] for q in range(10)]
crew=[(x+rng.uniform(-2.5,2.5),y+rng.uniform(-3,3),32.02,rng.uniform(0,tau),int(rng.integers(0,10))) for x,y in ((4765,-14250),(4767,-14255),(4764,-14338),(4766,-14342),(4763,-14346),(4925,-14290),(4927,-14294),(4766,-14420),(4610,-14290),(4612,-14296))]
place('Works | Yard crew',C,crew,pil)
s['Works 1.6.11d']='Freight circuit, north road, harvester pulling up, travelling crane, still crew. Driven by scene time.'
note('Works | Read me','ARRAKEEN / 1.6.11d / INDUSTRIAL ACTIVITY\nSource: 1.6.11c3. All in collection 173a. Hide that collection to go back. Delivery of the harvester is unchanged.\n')
s.frame_set(1);assert signature()==base
if 'save' in args:save(target)
print('seconds',round(time.time()-T0,1))
