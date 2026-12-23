# Arrakeen 1.6.11c3 | Bazaar without wind. Built on 1.6.11b Tides, so all cloth keeps its original still shape.
# Only the stallholders from 1.6.11c remain. "-- save" writes the checkpoint.
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'lib.py').read_text('utf8'))
assert Path(D.filepath).stem=='Arrakis_1_6_11b_Tides'
target=P/'Arrakis_1_6_11c3_Bazaar.blend';assert not target.exists()
s.frame_set(1);base=signature()
assert base==json.loads((P.parent/'Tides1611b'/'signature.json').read_text('utf8'))
rows=sorted(D.collections['446 | Palace souk • cross streets'].objects,key=lambda o:o.name);assert len(rows)==99
rng=np.random.default_rng(1611133)
people=np.array([np.array(x.matrix_world.translation) for x in D.objects if x.name.startswith('Resident | Souk')])
cand=[]
for ob in rows:
    W=np.array(ob.matrix_world);yaw=math.atan2(W[1,0],W[0,0])
    for c in range(6):
        p=W[:3,:3]@(np.array([(c-2.5)*5.5,.05,.14])/U)+W[:3,3]
        if np.linalg.norm(people-p,axis=1).min()*U<4:continue
        cand.append((p,yaw))
seen=np.load(P/'sight.npy');assert len(seen)==len(cand)          # sight lines measured in 1.6.11c
pick=np.where(seen>=2)[0];pick=np.sort(pick[np.argsort(-seen[pick]-rng.random(len(pick)),kind='stable')[:160]]);n=len(pick)
new=newcoll('172c | Bazaar • stallholders')
me=D.meshes.new('Bazaar | Stallholder roster');me.vertices.add(n)
me.vertices.foreach_set('co',np.array([cand[j][0] for j in pick],'f').ravel())
attr(me,'Yaw',[cand[j][1]+pi for j in pick]);attr(me,'Seed',rng.uniform(0,tau,n));attr(me,'Period',rng.uniform(8.5,16,n))
attr(me,'Shift',rng.uniform(.34,.58,n));attr(me,'Size',rng.uniform(.94,1.04,n));attr(me,'Robe',rng.integers(0,10,n),'INT');me.update()
ob=D.objects.new('Bazaar | Stallholders',me);new.objects.link(ob)
i,o=group('Bazaar | Trading gestures',[('Geometry',GEO)],[('Geometry',GEO)],True)
seed=field('Seed');cyc=M('DIVIDE',seconds(),field('Period'))
sm=N('ShaderNodeMapRange',*spot(),'Step along the counter');sm.interpolation_type='SMOOTHSTEP';wire(sine(cyc,seed),sm.inputs[0])
for q,val in enumerate((-.45,.45,-1.,1.)):sm.inputs[q+1].default_value=val
side=M('MULTIPLY',sm.outputs[0],field('Shift'));yaw=field('Yaw')
off=XYZ(M('MULTIPLY',side,M('COSINE',yaw)),M('MULTIPLY',side,M('SINE',yaw)),0.)
turn=M('MULTIPLY',sine(M('MULTIPLY',cyc,1.62),M('MULTIPLY',seed,2.3)),.55)
sp=N('GeometryNodeSetPosition',900,700);wire(i.outputs[0],sp.inputs['Geometry']);wire(V('SCALE',off,1/U),sp.inputs['Offset'])
join=N('GeometryNodeJoinGeometry',900,300,'Existing pilgrim palette')
for q in reversed(range(10)):
    x=N('GeometryNodeObjectInfo',600,-q*220);x.inputs['Object'].default_value=D.objects['Pilgrim %02d'%q];x.inputs['As Instance'].default_value=True;wire(x.outputs['Geometry'],join.inputs[0])
ins=N('GeometryNodeInstanceOnPoints',1200,700);wire(sp.outputs[0],ins.inputs['Points']);wire(join.outputs[0],ins.inputs['Instance']);ins.inputs['Pick Instance'].default_value=True
wire(field('Robe','INT'),ins.inputs['Instance Index']);wire(XYZ(0.,0.,M('ADD',yaw,turn)),ins.inputs['Rotation']);sz=field('Size');wire(XYZ(sz,sz,sz),ins.inputs['Scale']);wire(ins.outputs[0],o.inputs[0])
ob.modifiers.new('Bazaar | trading','NODES').node_group=tree
s['Bazaar 1.6.11c3']='160 stallholders. No wind on cloth, awnings or anything at ground level.'
note('Bazaar | Read me','ARRAKEEN / 1.6.11c3 / BAZAAR WITHOUT WIND\nSource: 1.6.11b Tides. Market cloth is exactly as in 1.6.11b. 160 stallholders share the ten existing Pilgrim meshes.\n1.6.11c and 1.6.11c2 keep the earlier wind studies.\n')
s.frame_set(1);assert signature()==base
if 'save' in args:save(target)
print('seconds',round(time.time()-T0,1))
