# What the film camera does at the end. blender -b work/light.blend -P cam_read.py
import bpy,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));D=bpy.data;s=bpy.context.scene;c=s.camera
def anim(x):
    a=x.animation_data
    if not a:return None
    o=[]
    if a.action:
        for l in a.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for f in cb.fcurves:k=f.keyframe_points;o.append((f.data_path,f.array_index,len(k),round(k[0].co[0]),round(k[-1].co[0]),[round(p.co[0]) for p in k if p.co[0]>6150][:60]))
    return (a.action and a.action.name,o,[(d.data_path,d.driver.expression) for d in a.drivers],[(t.name,[z.action.name for z in t.strips if z.action]) for t in a.nla_tracks])
print('CAM',c.name,'parent',c.parent and c.parent.name,c.parent_type,'constraints',[(k.name,k.type,k.influence,getattr(k,'target',None) and k.target.name) for k in c.constraints]);print('CAM object',anim(c));print('CAM data',c.data.name,c.data.lens,c.data.sensor_width,'dof',c.data.dof.use_dof,c.data.dof.focus_distance,c.data.dof.focus_object and c.data.dof.focus_object.name,c.data.dof.aperture_fstop,anim(c.data))
p=c.parent
while p:print('CAM parent',p.name,p.type,[(k.name,k.type,k.influence,getattr(k,'target',None) and k.target.name) for k in p.constraints],anim(p));p=p.parent
import walk_apply;walk_apply.apply(only_walk=False)
H=D.objects['Hayt 1.6.2 rig'];P=D.objects['Paul 1.6.2 rig'];deck=D.objects['Palace landing decks | frame'];di=deck.matrix_world.inverted()
for f in list(range(6300,6540,30))+list(range(6540,6673,6)):
    s.frame_set(f);m=c.matrix_world;v=-(m.to_3x3().normalized()@__import__('mathutils').Vector((0,0,1)));e=m.translation;hh=H.matrix_world@H.pose.bones['head'].head;pp=P.matrix_world@P.pose.bones['head'].head;hr=P.matrix_world@P.pose.bones['hand_r'].head
    up=m.to_3x3().normalized()@__import__('mathutils').Vector((0,1,0));roll=math.degrees(math.asin(max(-1,min(1,(m.to_3x3().normalized()@__import__('mathutils').Vector((1,0,0))).z))));q=di@e
    print('CAM',f,'lens',round(c.data.lens,2),'focus',round(c.data.dof.focus_distance*1.5,2),'pitch',round(math.degrees(math.asin(v.z)),1),'heading',round(math.degrees(math.atan2(v.x,v.y)),1),'roll',round(roll,1),'| to his head m',round((hh-e).length*1.5,2),'to the hands',round((hr-e).length*1.5,2),'eye from Paul head joint',[round(x*1.5,3) for x in (P.matrix_world.to_3x3().normalized().transposed()@(e-pp))],'deck',[round(x,3) for x in q])
