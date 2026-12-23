# Arrakeen 1.6.11e | Spaceport and military activity. Built on 1.6.11d3. "-- save NAME" writes the checkpoint.
# Big ships stay parked. Nothing is added near the palace landing pads. Existing Drays, carriers and escorts keep their motion.
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'lib.py').read_text('utf8'));exec((P/'traffic.py').read_text('utf8'))
assert Path(D.filepath).stem=='Arrakis_1_6_11d3_Works'
target=P/(args[args.index('save')+1] if 'save' in args else 'none.blend');assert not target.exists()
s.frame_set(1);base=signature();assert base==json.loads((P.parent/'Tides1611b'/'signature.json').read_text('utf8'))
C=newcoll('174a | Port • freight and loading');F=newcoll('174b | North Fort • movement')
sleds=[D.objects['Works | Sled • '+n] for n in ('sand','red','copper','plaster')];sleds.append(sled('Port | Sled • blue','Supply freighter v03 | container, Fremen blue'))
kinds=[dray()]+[[q] for q in sleds]
def train(p,loads):return [(p,0,0)]+[(p,19+20*i,1+k) for i,k in enumerate(loads)]
FR=1660                                                                    # best view of the port
# --- port: container road around berth I, past the stacks
r,L=route('Port | Route berth I',[(4837,-5440),(4124,-5440),(4124,-4745),(4250,-4592),(4837,-4592)],1.17,26);T,K,d=420.,6,.2
convoy('Port | Container road',C,r,L,sum([train(at(q,L,K,d,T,FR),l) for q,l in ((640,[1,0,4]),(1180,[3,1]),(1720,[0,4,1]),(2560,[2,0]))],[]),kinds,T,K,d)
# --- port: service apron south of the west halls
r,L=route('Port | Route west apron',[(4265,-4190),(4530,-4190),(4530,-4540),(4265,-4540)],.34,24);T,K,d=230.,4,.22
convoy('Port | West apron',C,r,L,sum([train(at(q,L,K,d,T,FR),l) for q,l in ((150,[0,1]),(740,[4]))],[]),kinds,T,K,d)
# --- port: loading traffic on the raised deck around the parked ivory carrier
r,L=route('Port | Route ship deck',[(4345,-5345),(4617,-5345),(4617,-4775),(4345,-4775)],105.8,48);T,K,d=310.,5,.25
convoy('Port | Ship loading',C,r,L,sum([train(at(q,L,K,d,T,FR),l) for q,l in ((420,[1,0]),(930,[4,1]),(1290,[0]))],[]),kinds,T,K,d)
# --- port: stack cranes, legs in the 17 m gaps between container rows
W=41.5;st,am,lp,dk='Carbon steel','Spice copper','Niche lamp','Basalt';fr=[]
for y in (-9,9):
    fr+=[(0,y,38.2,2*W+7,3.2,4.4,am),(0,y,35.7,2*W-6,.5,.6,lp)]
    for x in (-W,W):fr+=[(x,y,18,3.4,3.4,36,st,.8,.8)]
for x in (-W,W):fr+=[(x,0,1.7,4.0,30,3.0,dk),(x,0,30,2.2,18,2.4,st),(x,0,42,6,8,4.5,'Pale dune plaster')]
crane=source('Port | Crane frame',boxes('Port | Crane frame',fr))
def travel(hoist):
    def go():
        q=field('Seq');x=M('MULTIPLY',sine(M('DIVIDE',M('SUBTRACT',seconds(),(FR-1)/24.),104.),M('MULTIPLY',q,1.9)),52.)
        y=M('MULTIPLY',sine(M('DIVIDE',M('SUBTRACT',seconds(),(FR-1)/24.),36.),M('MULTIPLY',q,2.7)),27.) if hoist else 0.
        return XYZ(x,y,0.),None
    return go
rows=[(4010,-5502.5,.33,pi/2,0),(4010,-5253.5,.33,pi/2,0),(4010,-5004.5,.33,pi/2,0)]
place('Port | Stack cranes',C,rows,[[crane]],travel(False));place('Port | Stack hoists',C,rows,[[D.objects['Works | Crane trolley']]],travel(True))
# --- port: three loading arms on the west side of the ivory carrier, slewing slowly over the deck road
arm=source('Port | Loading arm',boxes('Port | Loading arm',[(0,0,47,9,9,7,'Pale dune plaster'),(27,0,48,58,4.6,5.4,'Spice copper',.96,.7),(27,-2.55,46.4,46,.5,.7,'Niche lamp'),(27,2.55,46.4,46,.5,.7,'Niche lamp'),(-13,0,47,20,6,7,'Carbon steel'),(51,0,33,.6,.6,26,'Carbon steel'),(51,0,18.6,17,5.6,5.2,'Supply freighter v03 | container, rust red')]))
base_=source('Port | Loading arm mast',boxes('Port | Loading arm mast',[(0,0,3,15,15,6,'Basalt',.85,.85),(0,0,25,7,7,38,'Carbon steel',.8,.8),(0,-3.6,12,.4,.5,8,'Niche lamp')]))
docks=[(4316,y,105.76,0.,0) for y in (-5205,-5060,-4915)]
place('Port | Loading arm masts',C,docks,[[base_]])
place('Port | Loading arms',C,docks,[[arm]],lambda:(None,M('MULTIPLY',sine(M('DIVIDE',M('SUBTRACT',seconds(),(FR-1)/24.),46.),M('MULTIPLY',field('Seq'),2.2)),.85)))
# --- fort: two Rook columns on the central parade road, north on the east side and south on the west side
FF=2700;rook=[D.objects['Rook 03 • sealed']]
def column(p,k,gap=56):return [(p,gap*i,0) for i in range(k)]
r,L=route('Fort | Route parade road',[(22,7160),(22,8140),(-22,8140),(-22,7160)],.4,21.9);T,K,d=420.,4,.12
rook_src=source('Fort | Rook',rook[0].data)                                  # same mesh, placed at the origin
convoy('Fort | Rook columns',F,r,L,column(at(430,L,K,d,T,FF),4)+column(at(1640,L,K,d,T,FF),3),[[rook_src]],T,K,d,pi/2)
r,L=route('Fort | Route garrison road',[(-1050,7430),(-172,7430),(-172,7472),(-1050,7472)],.4,20.9);T,K,d=400.,3,.12
convoy('Fort | Garrison column',F,r,L,column(at(700,L,K,d,T,2760),3),[[rook_src]],T,K,d,pi/2)
# --- fort: marching squads, four files of eight, outside the vehicle lanes and inside the lamp posts
me=D.meshes.new('Fort | Squad');q=np.array([(-1.9*i,(j-1.5)*1.5,0) for i in range(8) for j in range(4)])/U;me.vertices.add(len(q));me.vertices.foreach_set('co',q.astype('f').ravel())
attr(me,'Kind',[(i*7+i//4)%2 for i in range(len(q))],'INT');me.update();squad=source('Fort | Squad',me)
i,o=group('Fort | Squad',[('Geometry',GEO)],[('Geometry',GEO)],True);ins=N('GeometryNodeInstanceOnPoints',1200,700);wire(i.outputs[0],ins.inputs['Points'])
wire(kit([[D.objects['Pilgrim 04']],[D.objects['Pilgrim 00']]]),ins.inputs['Instance']);ins.inputs['Pick Instance'].default_value=True;wire(field('Kind','INT'),ins.inputs['Instance Index']);ins.inputs['Rotation'].default_value=(0,0,-pi/2);wire(ins.outputs[0],o.inputs[0]);squad.modifiers.new('Squad','NODES').node_group=tree
r,L=route('Fort | Route patrol',[(46,7112),(46,8188),(-46,8188),(-46,7112)],.39,10);T,K,d=1500.,8,.05
convoy('Fort | Patrols',F,r,L,[(at(q,L,K,d,T,FF),0,0) for q in (230,520,900,1650,1930)],[[squad]],T,K,d)
# --- fort: slow scanning defences on the parade ground corners
mast=source('Fort | Scanner mast',boxes('Fort | Scanner mast',[(0,0,1.6,9,9,3.2,'Basalt',.8,.8),(0,0,8,2.4,2.4,10,'Carbon steel',.7,.7),(4.7,0,.9,.3,3,.5,'Niche lamp'),(-4.7,0,.9,.3,3,.5,'Niche lamp')]))
bar=source('Fort | Scanner array',boxes('Fort | Scanner array',[(0,0,15,20,1.6,4.4,'Citadel • Pewter',.92,1),(0,-1.6,14.6,5,2.6,3,'Citadel • Fir enamel'),(0,.95,15,18,.3,.5,'Landing • ice')]))
spots=[(-92,7520,.2,0,0),(92,7520,.2,1.1,0),(-88,7090,.2,2.3,0)]
place('Fort | Scanner masts',F,spots,[[mast]]);place('Fort | Scanner arrays',F,spots,[[bar]],lambda:(None,M('MULTIPLY',seconds(),tau/18.)))
s['Port 1.6.11e']='Port traffic, stack cranes, loading arms, Rook columns, patrols, scanners. Driven by scene time.'
note('Port | Read me','ARRAKEEN / 1.6.11e / SPACEPORT AND MILITARY ACTIVITY\nSource: 1.6.11d3. Port in collection 174a, North Fort in 174b. Hide either to go back.\n')
s.frame_set(1);assert signature()==base
if 'save' in args:save(target)
print('seconds',round(time.time()-T0,1))
