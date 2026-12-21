# Shared controls for static, world-space surfaces. U is metres per BU.
exec((P/'graph_helpers.py').read_text('utf-8-sig'))
names=['ARR19 • Plasmetal | Pressed silver','ARR19 • Plasmetal | Screen graphite','ARR19 • Plasmetal | Door satin','ARR19 • Plascement | Old foundations','ARR19 • Plascement | Close court','ARR19 • Sand | Date court']
def surface(k,g,c,rough,metal,**props):
 m=D.materials.new(names[k]);m.use_nodes=True;m.use_fake_user=True
 m.diffuse_color=(*c,1);m.metallic=metal;m.roughness=rough
 graph(m.node_tree);tree.nodes.clear()
 n=call(g)
 for key,v in props.items():feed(n,key,v)
 bs=nd('ShaderNodeBsdfPrincipled','Composite skin' if metal else 'Sand aggregate')
 for i,j in [('Base Color','Color'),('Roughness','Roughness'),('Metallic','Metallic'),('Normal','Normal')]:
  if j in n.outputs:feed(bs,i,n.outputs[j])
 feed(nd('ShaderNodeOutputMaterial'),'Surface',bs.outputs['BSDF'])
 arrange();m.asset_mark()
 m.asset_data.description='Static Arrakeen surfaces • 1.5 m per unit • '+g.name
 return m
def common():
 geo=nd('ShaderNodeNewGeometry')
 p=vop('SCALE',geo.outputs['Position'],U)
 up=vop('DOT_PRODUCT',geo.outputs['Normal'],(0,0,1))
 wind=vop('DOT_PRODUCT',geo.outputs['Normal'],(.179,-.984,0))
 z=vop('DOT_PRODUCT',p,(0,0,1))
 d=mul(nd('ShaderNodeCameraData').outputs['View Distance'],U)
 seed=nd('ShaderNodeAttribute','Stable finish variation',attribute_type='OBJECT',attribute_name='arr_seed_153').outputs['Fac']
 return p,up,wind,z,d,seed
def metal_group(hero):
 g,I,O=group('SURF_04 • '+('Folded sheet' if hero else 'Plasmetal trim'),{'Satin':.62,'Dust':.59,'Variation':.42,'Brushing':.6,'Edge polish':.6} if hero else {'Satin':.62,'Dust':.59,'Variation':.42},
    dict(Color='c',Roughness=0.,Metallic=0.,Normal='v') if hero else dict(Color='c',Roughness=0.,Metallic=0.))
 p,up,wind,z,d,seed=common()
 n=noise(p,2.8,2,.54,name='Fine deposits on ledges')
 base=add(I['Satin'],mul(add(seed,-.5),I['Variation'],.14))
 rough=add(.46,mul(base,-.098),mul(.045,n))
 dust=mul(I['Dust'],ramp(up,.25,.9),add(.43,n))
 outputs={}
 if hero:
  fine=ramp(d,1.8,12,1,0,'Fade below a pixel')
  q=vop('MULTIPLY',p,(172.,172.,3.3))
  brush=noise(q,1,1.5,.53,name='6 mm brushed flutes')
  rough=add(rough,mul(fine,I['Brushing'],.32,add(brush,-.5)))
  gx=vop('DOT_PRODUCT',nd('ShaderNodeTexCoord').outputs['Generated'],(1,0,0))
  lip=mul(ramp(fun('ABSOLUTE',add(gx,-.5)),.418,.482),I['Edge polish'],fine)
  foot=ramp(add(z,mul(n,.095)),.155,.38,1,0,'Door foot')
  dust=add(dust,mul(add(mul(.65,foot),mul(.3,lip)),I['Dust'],n,2.1))
  rough=add(rough,mul(-.12,lip))
  base=add(base,mul(.18,lip),mul(.15,fine,I['Brushing'],add(brush,-.5)))
  b=nd('ShaderNodeBump','Rolled surface • 0.08 mm')
  feed(b,'Strength',mul(fine,I['Brushing']));feed(b,'Distance',.00008/U);feed(b,'Height',brush)
  outputs['Normal']=b.outputs['Normal']
 patina=ramp(dust,.37,.66)
 silver=mix(base,(.113,.126,.142),(.60,.632,.65),'Graphite to satin')
 close(O,Color=mix(patina,silver,(.56,.372,.222)),Metallic=one(patina),Roughness=lerp(patina,rough,.81),**outputs)
 return g
def basegroup(closeup):
 g,I,O=group('SURF_04 • '+('Court plascement' if closeup else 'Old plascement'),{'Bleach':.86,'Dust':.49,'Wear':.63,'Variation':.67,'Pattern size (m)':5.8},dict(Color='c',Roughness=0.,Normal='v') if closeup else dict(Color='c',Roughness=0.))
 p,up,wind,z,d,seed=common()
 # Sheltered faces remain denser. Hot upper bevels and horizontal planes lose pigment.
 grain=noise(p,fun('DIVIDE',1,fun('MAXIMUM',.15,I['Pattern size (m)'])),3.4,.61,.14,'Sand batch and exposed aggregate')
 exposure=ramp(add(mul(up,.84),mul(wind,.26),.19),-.35,.81)
 bleach=mul(I['Bleach'],add(.29,mul(exposure,.58),mul(.21,grain)))
 sun=mix(bleach,(.332,.238,.162),(.767,.636,.49),'Mineral cream')
 wash=noise(vop('MULTIPLY',p,(1.,1.,.17)),.91,2.4,.58,.19,'Vertical scouring')
 foot=ramp(add(z,mul(.82,grain)),.32,2.54,1,0)
 wear=mul(I['Wear'],ramp(wash,.33,.74),ramp(wind,-.88,.93,.28,1),ramp(d,80,350,1,0))
 sun=mix(mul(wear,.24),sun,(.305,.212,.146))
 sun=mix(mul(add(mul(.77,foot),mul(.36,ramp(up,.27,1))),I['Dust'],add(.35,grain)),sun,(.497,.30,.155))
 sun=mix(mul(I['Variation'],add(mul(.31,ramp(grain,.17,.78)),mul(.065,seed))),sun,(.83,.746,.617))
 out={}
 if closeup:
  near=ramp(d,6,34,1,0)
  aggregate=noise(p,49,2.5,.61,name='Grain clusters • 20 mm')
  sand=noise(p,370,1.5,.58,name='Fines • 2.7 mm')
  holes=mul(ramp(aggregate,.615,.744),near)
  sun=mix(mul(holes,.31),sun,(.246,.164,.095))
  b=nd('ShaderNodeBump','Pores • 1.2 mm')
  feed(b,'Height',add(aggregate,mul(sand,.22,ramp(d,1,5,1,0)),mul(holes,-.55)))
  feed(b,'Strength',mul(near,.64));feed(b,'Distance',.0012/U)
  out['Normal']=b.outputs['Normal']
 close(O,Color=sun,Roughness=add(.705,mul(.132,grain),mul(foot,.051)),**out)
 return g
def make153():
 assert all(n not in D.materials for n in names)
 h=metal_group(True);g=metal_group(False)
 surface(0,h,(.44,.469,.489),.423,1,Satin=.71)
 surface(1,g,(.21,.232,.25),.46,1,Satin=.215)
 surface(2,g,(.434,.465,.49),.412,1,Satin=.68)
 for k in (3,4):surface(k,basegroup(k==4),(.648,.518,.398),.793,0)
 # Match the study sand in tone and scale. Only the thin fans of sand around planting wells use this close shader.
 m=D.materials['ARR19 • Dune sand'].copy();m.name=names[5];m.use_fake_user=True
 if not m.asset_data:m.asset_mark()
 m.asset_data.description='Sand fans at the foot of the ritual date palms'
