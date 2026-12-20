from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
dest=out/'Arrakis_West_Ridge.blend'
assert not dest.exists() and Path(D.filepath).name=='Arrakis_West_Divide.blend'
o=D.objects['Western divide | folded sandstone']
m=o.data.materials[0].copy();m.name='Ridge | Windblown sandstone'
nt=m.node_tree;N=nt.nodes.new;L=nt.links.new;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
rock=bs.inputs['Base Color'].links[0].from_socket
def node(kind,x,y):
 n=N('ShaderNode'+kind);n.location=x,y;return n
p=node('NewGeometry',-1250,650).outputs['Position'];sep=node('SeparateXYZ',-980,840);L(p,sep.inputs[0])
noise=node('TexNoise',-990,570);L(p,noise.inputs['Vector']);noise.inputs['Scale'].default_value=.027;noise.inputs['Detail'].default_value=5
def mathnode(mode,a,b,x,y):
 n=node('Math',x,y);n.operation=mode;L(a,n.inputs[0])
 if isinstance(b,float):n.inputs[1].default_value=b
 else:L(b,n.inputs[1])
 return n.outputs[0]
bias=mathnode('MULTIPLY',noise.outputs[0],78.,-740,530)
elev=mathnode('ADD',sep.outputs['Z'],bias,-530,770)
ramp=node('ValToRGB',-100,800);L(mathnode('MULTIPLY',elev,.006,-310,790),ramp.inputs[0])
a,b=ramp.color_ramp.elements;a.position=.24;b.position=.87;ramp.color_ramp.interpolation='EASE'
shade=node('MixRGB',210,700);L(ramp.outputs[0],shade.inputs[0]);shade.inputs[1].default_value=(.77,.425,.19,1);L(rock,shade.inputs[2]);L(shade.outputs[0],bs.inputs['Base Color'])
bump=node('Bump',200,340);bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=3;L(noise.outputs[0],bump.inputs['Height']);L(bump.outputs[0],bs.inputs['Normal'])
bs.location=500,510
for n in nt.nodes:
 if n.type=='OUTPUT_MATERIAL':n.location=850,500
for i in range(len(o.data.materials)):o.data.materials[i]=m
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
