"""Ornithopter 3.2 | surface candidate. Run only on the unmodified 3.1 file in background Blender 5.3."""
from pathlib import Path
from mathutils import Matrix,Vector
from math import radians
import bpy,sys,hashlib,os
D=bpy.data
P=Path(__file__).resolve().parent
source=P.parents[1]/'Ornithopter31'/'Ornithopter_v31.blend'
target=P.parent/'Ornithopter_v32.blend'
assert Path(D.filepath).samefile(source)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='edc6e4d55e2e940a74a03d88b877969699504fa89eb12601daa5d0325521f946'
if target.exists() or target.is_symlink(): raise FileExistsError(target)
# Prevent Blender from pruning any unassigned packed source image on write.
for im in D.images:
    if im.packed_file and im.users==0: im.use_extra_user=True
s=bpy.context.scene
bpy.context.view_layer.update()
assert s.camera.name=="Paul's eye" and s.frame_current==1 and s.render.threads_mode=='AUTO'
assert s.eevee.taa_render_samples==64 and s.render.resolution_percentage==100 and abs(s.camera.data.clip_start-.02)<1e-6
housing=D.objects['C Ornithopter 2.3 | Panel housing']
visor=D.objects['C Ornithopter 2.3 | Panel visor']
roll=D.objects['Glare shield roll']
assert all(o.data.users==1 for o in (housing,visor,roll))
assert all(abs(b-a)<1e-6 for u,v in zip(housing.matrix_world,visor.matrix_world) for a,b in zip(u,v))
base=D.materials['2.4 panel paint']
paint=base.copy()
paint.name='3.2 | Dashboard • panel paint'
for o,i in ((housing,1),(visor,13)):
    assert {p.material_index for p in o.data.polygons}=={i}
    assert o.material_slots[i].material==base
    o.material_slots[i].material=paint
leather=roll.material_slots[0].material
assert leather.name=='2.4 visor leather' and leather.users==1
# The object transform is used once to define a material-space reference, never animated.
# No UVs, attributes, modifiers, objects or image files are added.
normal=Vector((0,.92,.392)).normalized()
right=Vector((1,0,0))
basis=Matrix((right,right.cross(normal),normal)).to_4x4()
to_panel=Matrix.Scale(1000,4)@basis@Matrix.Translation((0,.7925,.3548))@housing.matrix_world
location,rotation,scale=to_panel.decompose()
rotation=rotation.to_euler()
err=Matrix.LocRotScale(location,rotation,scale)-to_panel
assert max(abs(q) for row in err for q in row)<.001
types={'f':'NodeSocketFloat','v':'NodeSocketVector','c':'NodeSocketColor'}
def put(tree,dst,value):
    if isinstance(value,bpy.types.NodeSocket): tree.links.new(value,dst)
    else: dst.default_value=value
def arrange(tree):
    # Lay out the shader from output to input, reflowing the original stacked nodes
    # only on the two materials receiving this pass.
    levels={}; incoming={}
    for link in tree.links:incoming.setdefault(link.to_node,[]).append(link.from_node)
    def visit(n,x):
        if x<=levels.get(n,-1):return
        levels[n]=x
        for q in incoming.get(n,[]):visit(q,x+1)
    for n in tree.nodes:
        if n.type in {'OUTPUT_MATERIAL','GROUP_OUTPUT'}:visit(n,0)
    for i in range(max(levels.values())+1):
        col=[n for n in levels if levels[n]==i]
        heights=[{'BSDF_PRINCIPLED':650,'TEX_NOISE':460,'TEX_VORONOI':525,'GROUP_INPUT':480,'GROUP':490,'MAPPING':495,'TEX_COORD':340,'BUMP':300,'MIX':330,'MAP_RANGE':330,'VECT_MATH':295,'VECTOR_ROTATE':355}.get(n.type,245) for n in col]
        y=sum(heights)/2
        for n,h in zip(col,heights):
            n.width=225 if n.type in ('GROUP','GROUP_INPUT','BSDF_PRINCIPLED') else 185
            n.location=(480-295*i,y);y-=h
class Group:
    def __init__(self,title,ins,outs):
        self.t=t=D.node_groups.new('3.2 | '+title,'ShaderNodeTree')
        for sockets,io in ((ins,'INPUT'),(outs,'OUTPUT')):
            for desc in sockets:
                name,typ=desc[:2]
                sk=t.interface.new_socket(name=name,in_out=io,socket_type=types[typ])
                if len(desc)>2:
                    sk.min_value=0.;sk.max_value=1.;sk.default_value=desc[2]
        self.i=t.nodes.new('NodeGroupInput').outputs
        self.o=t.nodes.new('NodeGroupOutput').inputs
    def node(self,typ,txt='',**attr):
        x=self.t.nodes.new('ShaderNode'+typ);x.label=txt
        for k,v in attr.items():setattr(x,k,v)
        return x
    def feed(self,x,values):
        for key,v in values.items():put(self.t,x.inputs[key],v)
        return x
    def out(self,**vals):
        for name,v in vals.items():put(self.t,self.o[name],v)
        arrange(self.t)
    def calc(self,op,x,y=0,txt=''):
        a=self.node('Math',txt,operation=op)
        return self.feed(a,{0:x,1:y}).outputs[0]
    def vm(self,op,x,y=None,txt=''):
        a=self.node('VectorMath',txt,operation=op)
        self.feed(a,{0:x,**({1:y} if y is not None else {})})
        return a.outputs['Value' if op in {'DOT_PRODUCT','LENGTH','DISTANCE'} else 'Vector']
    def ramp(self,x,a,b,l=0,h=1,txt=''):
        u=self.node('MapRange',txt,interpolation_type='SMOOTHSTEP',clamp=True)
        return self.feed(u,{0:x,1:a,2:b,3:l,4:h}).outputs[0]
    def mix(self,x,a,b,txt=''):
        u=self.node('Mix',txt,data_type='RGBA')
        return self.feed(u,{0:x,6:a,7:b}).outputs[2]
    def sub(self,child,vals):
        u=self.node('Group',child.t.name.split('| ')[1],node_tree=child.t)
        return self.feed(u,vals).outputs
    def mul(self,x,y,txt=''):return self.calc('MULTIPLY',x,y,txt)
    def add(self,x,y,txt=''):return self.calc('ADD',x,y,txt)
    def maximum(self,*items):
        while len(items)>1:
            items=[self.calc('MAXIMUM',items[j],items[j+1]) if j+1<len(items) else items[j] for j in range(0,len(items),2)]
        return items[0]
    def noise(self,xyz,scale,detail,txt):
        u=self.node('TexNoise',txt)
        return self.feed(u,{'Vector':xyz,'Scale':scale,'Detail':detail,'Roughness':.57}).outputs[0]
def install(m,g,feeds,channels):
    t=m.node_tree
    shader=t.nodes['Principled BSDF']
    n=t.nodes.new('ShaderNodeGroup');n.node_tree=g.t;n.label=g.t.name;n.use_custom_color=True;n.color=(.14,.29,.27)
    for k,socket in channels.items():
        orig=shader.inputs[socket]
        assert orig.is_linked
        put(t,n.inputs[k],orig.links[0].from_socket)
        put(t,orig,n.outputs[k])
    for k,(name,out) in feeds.items():put(t,n.inputs[k],t.nodes[name].outputs[out])
    arrange(t)
    for q in t.nodes:q.select=(q==n)
    t.nodes.active=n
# Distances in panel millimetres. Confine the sand to actual junctions in the casting.
g=dust=Group('Sand in panel corners',[('Panel mm','v'),('Sand breakup','f'),('Fine grain','f')],[('Deposit','f')])
p=g.i['Panel mm']
def pocket(point,rx,ry,title):
    delta=g.vm('SUBTRACT',p,(*point,-14.15),title)
    return g.vm('LENGTH',g.vm('MULTIPLY',delta,(1/rx,1/ry,.29)))
def nearest(*distances):
    while len(distances)>1:
        distances=[g.calc('MINIMUM',distances[j],distances[j+1]) if j+1<len(distances) else distances[j] for j in range(0,len(distances),2)]
    return distances[0]
d1=nearest(pocket((-154,-39),20,9,'Map • outboard foot'),pocket((-52,-40),15,10,'Map • inner foot'),
           pocket((57,-76),17,9,'Radio • under lip'),pocket((108,-77),14,10,'Radio • outside corner'),
           pocket((-94,-84),16,8,'Switch recess'),pocket((185,-39),21,8,'Power • adjacent boots'),
           pocket((-52,-83),11,8,'Switch • inner foot'),pocket((134,-39),13,9,'Power • lower screw'),
           pocket((44,-39),10,7,'Horizon • screw head'))
# Symmetrical casting, irregular deposition. Top of cheek and under the visor.
mir=g.vm('ABSOLUTE',p)
def cheek(point,rx,ry,title):
    v=g.vm('SUBTRACT',mir,(*point,14.15),title)
    return g.vm('LENGTH',g.vm('MULTIPLY',v,(1/rx,1/ry,.28)))
d2=nearest(cheek((236,35),20,10,'Visor return'),cheek((239,20),8,16,'Side seam'))
jitter=g.ramp(g.i['Fine grain'],.32,.68,-.19,.19,'Uneven deposit edges')
fall=g.ramp(g.add(nearest(d1,d2),jitter),.14,1.08,1,0,'Taper to clean paint')
grain=g.ramp(g.i['Sand breakup'],.385,.615,.4,1.,'Existing sand pattern')
g.out(Deposit=g.mul(fall,grain))

# A few short, tapered strokes in two directions. The random cell ID rejects entire marks.
g=traces=Group('Fine finish scratches',[('Panel mm','v')],[('Scuff','f')])
p=g.i['Panel mm']
def strokes(angle,len_mm,width,threshold,offset):
    n=g.node('VectorRotate','Direction of wiping',rotation_type='Z_AXIS')
    rot=g.feed(n,{'Vector':p,'Angle':radians(angle)}).outputs[0]
    pos=g.vm('ADD',g.vm('MULTIPLY',rot,(1/len_mm,1/width,0)),offset)
    v=g.node('TexVoronoi','Tapered marks',voronoi_dimensions='2D',feature='F1',distance='EUCLIDEAN')
    g.feed(v,{'Vector':pos,'Scale':1.,'Detail':0.,'Randomness':1.})
    line=g.ramp(v.outputs['Distance'],.045,.275,1,0,'Hairline width')
    seed=g.feed(g.node('SeparateColor','Cell selection'),{0:v.outputs['Color']}).outputs[0]
    return g.mul(line,g.ramp(seed,threshold,.995),'Isolated strokes')
t=g.maximum(strokes(-9,49,1.45,.82,(0.,1.,0.)),strokes(24,33,1.08,.906,(21.,-.5,0.)))
xy=g.feed(g.node('SeparateXYZ'),{0:p}).outputs
lower=g.ramp(xy['Y'],-32,-69,.18,1,'Handled lower return')
side=g.ramp(g.calc('ABSOLUTE',xy['X']),196,242,0,.86,'Outer ends')
lip=g.ramp(xy['Y'],32,51,0,.78,'Visor lip')
# A sparse pair just below the radio and a short mark beside the controls.
def nick(x,y,angle,rx,ry):
    pos=g.vm('SUBTRACT',p,(x,y,-14.15))
    rot=g.node('VectorRotate','Hairline stroke',rotation_type='Z_AXIS')
    u=g.feed(rot,{'Vector':pos,'Angle':radians(angle)}).outputs[0]
    k=g.vm('MULTIPLY',u,(1/rx,1/ry,1.))
    return g.ramp(g.vm('LENGTH',k),.10,1,1,0)
tips=g.maximum(nick(79,-86,-11,11,.44),nick(75,-88.1,-10,5,.31),nick(-47,-53,26,7,.36),nick(41,-59,52,5,.32))
g.out(Scuff=g.maximum(g.mul(t,g.maximum(lower,side,lip)),tips))

# Reuse the v3.1 wear signal. A curved return by itself never makes fresh chips.
g=edge=Group('Polish inside existing wear',[('Panel mm','v'),('Old edge wear','f'),('Breakup','f')],[('Polish','f')])
p=g.i['Panel mm']
z=g.feed(g.node('SeparateXYZ','Panel depth'),{0:p}).outputs['Z']
r1=g.mul(g.ramp(z,-17.45,-16.45),g.ramp(z,-14.148,-14.26),'Housing return only')
r2=g.ramp(z,25.7,27.8,0,.74,'Visor lip only')
old=g.ramp(g.i['Old edge wear'],.00001,.003,0,1,'Only worn paint')
frac=g.ramp(g.i['Breakup'],.37,.61,.36,1,'Interrupted glints')
g.out(Polish=g.mul(g.mul(g.maximum(r1,r2),old),frac))

main_channels=[('Paint','c'),('Roughness','f'),('Metallic','f'),('Normal','v')]
g=finish=Group('Dashboard finish',main_channels+[('Object space','v'),('Old edge wear','f'),('Sand breakup','f'),('Fine grain','f'),
            ('Satin variation','f',.126),('Hairline marks','f',.87),('Edge polish','f',.56),('Corner sand','f',.335)],main_channels)
i=g.i
mapper=g.node('Mapping','Casting axes in mm',vector_type='POINT')
p=g.feed(mapper,{'Vector':i['Object space'],'Scale':scale,'Rotation':rotation,'Location':location}).outputs[0]
sand=g.mul(g.sub(dust,{'Panel mm':p,'Sand breakup':i['Sand breakup'],'Fine grain':i['Fine grain']})[0],i['Corner sand'])
scratch=g.mul(g.sub(traces,{'Panel mm':p})[0],i['Hairline marks'])
glint=g.mul(g.sub(edge,{'Panel mm':p,'Old edge wear':i['Old edge wear'],'Breakup':i['Fine grain']})[0],i['Edge polish'])
sweep=g.noise(g.vm('MULTIPLY',p,(.50,1.26,.86)),.080,3,'Satin in the direction of handling')
var=g.mul(g.ramp(sweep,.36,.63,-1,1),i['Satin variation'])
r=g.add(i['Roughness'],var)
r=g.add(r,g.mul(scratch,-.16),'Burnished scratches')
r=g.add(r,g.mul(glint,-.245),'Polished metal')
r=g.add(r,g.mul(sand,.58),'Dry particles')
m=g.add(i['Metallic'],g.mul(g.calc('SUBTRACT',1,i['Metallic']),glint))
m=g.mul(m,g.calc('SUBTRACT',1,sand))
# Couple a small tonal change in the same pigment to the satin variation.
# The value is centred on the existing paint and fades out under existing wear.
tone=g.mul(var,g.calc('SUBTRACT',1,i['Old edge wear']))
tint=g.node('Mix','Satin finish on intact paint',data_type='RGBA',blend_type='MULTIPLY')
factor=g.add(1.,g.mul(tone,-1.20))
col=g.feed(tint,{0:1.,6:i['Paint'],7:factor}).outputs[2]
col=g.mix(g.mul(scratch,.48),col,(.29,.27,.232,1),'Scuffed paint')
col=g.mix(glint,col,(.365,.348,.317,1),'Existing chip colour')
col=g.mix(sand,col,(.53,.345,.195,1),'Local sand')
b=g.node('Bump','Hairlines only',invert=True)
norm=g.feed(b,{'Strength':.35,'Distance':.000038,'Height':scratch,'Normal':i['Normal']}).outputs[0]
g.out(Paint=col,Roughness=r,Metallic=m,Normal=norm)
install(paint,finish,{'Object space':('Texture Coordinate','Object'),'Old edge wear':('Map Range.002',0),'Sand breakup':('Math.009',0),'Fine grain':('Noise Texture.005',0)},
        {'Paint':'Base Color','Roughness':'Roughness','Metallic':'Metallic','Normal':'Normal'})

# This material belongs to the roll alone. Follow both existing grain scales and preserve its dye.
g=grain=Group('Glare shield leather grain',[('Dye','c'),('Roughness','f'),('Pores','f'),('Grain','f'),('Relief contrast','f',.084)],[('Dye','c'),('Roughness','f')])
i=g.i
creases=g.add(g.mul(i['Pores'],.62),g.mul(i['Grain'],.38))
a=g.mul(g.ramp(creases,.06,.99,1,-.72,'Satin ridges and matte pores'),i['Relief contrast'])
dye=g.node('Mix','Same dye in the creases',data_type='RGBA',blend_type='MULTIPLY')
c=g.feed(dye,{0:1.,6:i['Dye'],7:g.add(1.,g.mul(a,-1.6))}).outputs[2]
g.out(Dye=c,Roughness=g.add(i['Roughness'],a))
install(leather,grain,{'Pores':('Map Range.005',0),'Grain':('Map Range.006',0)},{'Dye':'Base Color','Roughness':'Roughness'})
leather.node_tree.nodes['Bump'].inputs['Strength'].default_value=.64
leather.node_tree.nodes['Bump.001'].inputs['Strength'].default_value=.40
assert paint.users==2 and leather.users==1
print('MATERIAL CHECK',[(o.name,o.material_slots[k].name) for o,k in [(housing,1),(visor,13),(roll,0)]])
if '--save-candidate' in sys.argv:
    assert not target.is_symlink() and target.resolve()!=source.resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False,copy=True)
    print('Saved once',target)
