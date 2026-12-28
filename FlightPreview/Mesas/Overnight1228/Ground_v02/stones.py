# Materials for the ground behind the palace: deck stone recipes from RoyalPads\mats.py, as own copies named "Pads ground | ...",
# so that dust gathers at ground level and not at deck height. Added here: sand lying on the slabs, read from the mesh attribute "sandy".
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[2]/'RoyalPads'))
import bpy,mats
D=bpy.data
def sanded(m,amount=.92):
    """lays blown sand over the upward faces of a stone"""
    t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');c=b.inputs['Base Color'].links[0].from_socket;r=b.inputs['Roughness'];rs=r.links[0].from_socket
    new=t.nodes.new;L=t.links.new;co=new('ShaderNodeTexCoord').outputs['Object']
    def noise(k,d,dist=0.):
        s=new('ShaderNodeVectorMath');s.operation='MULTIPLY';s.inputs[1].default_value=k;L(co,s.inputs[0]);n=new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=d;n.inputs['Distortion'].default_value=dist;L(s.outputs[0],n.inputs['Vector']);return n.outputs[0]
    def ma(op,a,b):
        n=new('ShaderNodeMath');n.operation=op
        for i,v in zip(n.inputs,(a,b)):
            if hasattr(v,'links'):L(v,i)
            else:i.default_value=v
        return n.outputs[0]
    def ramp(v,a,b,lo=0.,hi=1.):
        n=new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L(v,n.inputs['Value'])
        for k,x in(('From Min',a),('From Max',b),('To Min',lo),('To Max',hi)):n.inputs[k].default_value=x
        return n.outputs[0]
    at=new('ShaderNodeAttribute');at.attribute_name='sandy';g=new('ShaderNodeNewGeometry');z=new('ShaderNodeSeparateXYZ');L(g.outputs['Normal'],z.inputs[0])
    big=noise((.055,.12,.1),5.,.6);mid=noise((.42,.75,.5),5.,.8);fine=noise((6.,6.,6.),4.);v=ma('ADD',ma('ADD',ma('MULTIPLY',at.outputs['Fac'],.62),ma('MULTIPLY',big,.95)),ma('ADD',ma('MULTIPLY',mid,.42),ma('MULTIPLY',fine,.20)))
    f=ma('MULTIPLY',ma('MULTIPLY',ramp(v,.92,1.24),ramp(z.outputs[2],.55,.9)),amount);sc=new('ShaderNodeMix');sc.data_type='RGBA';L(ramp(mid,.3,.7),sc.inputs[0]);sc.inputs[6].default_value=(.36,.235,.135,1);sc.inputs[7].default_value=(.52,.36,.215,1)
    x=new('ShaderNodeMix');x.data_type='RGBA';L(f,x.inputs[0]);L(c,x.inputs[6]);L(sc.outputs[2],x.inputs[7]);L(x.outputs[2],b.inputs['Base Color']);L(ma('MAXIMUM',rs,ma('MULTIPLY',f,.95)),r);return m
def make():
    """names used by ground.py"""
    P=mats.make(.35,tag=' ground');S=lambda n,*a,**k:mats.stone('Pads ground | '+n,*a,**k)
    lane=sanded(S('deck paving, sanded',(.118,.104,.090),(.215,.188,.158),(.320,.283,.236),-9.,layers=.12));land=sanded(S('landing stone, sanded',(.092,.083,.075),(.172,.154,.136),(.262,.236,.206),-9.,layers=.10))
    band=sanded(S('path sandstone, sanded',(.36,.255,.165),(.52,.385,.262),(.65,.505,.360),-9.,layers=.22,vary=.8));walk=sanded(S('pale sandstone, sanded',(.30,.205,.135),(.47,.345,.235),(.60,.47,.335),-9.));packed=S('packed ground',(.215,.138,.082),(.315,.205,.122),(.40,.268,.162),-9.,layers=0.,wet=0.,vary=.3,scale=.45)
    return dict(stone=P['sandstone'],pale=P['path'],floor=walk,paving=lane,landing=land,pave_pale=band,green=P['green'],bronze=P['bronze'],lamp=P['lamp'],dark=P['dark'],joint=P['joint'],packed=packed,sand=D.materials.get('ARR19 • Dune sand') or P['sand'])
