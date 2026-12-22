# Local append of only requested finished asset collections. No external libraries or review sets.
from mathutils import Quaternion
def import_asset(idx,tag):
 path=repo/assets[idx]
 with D.libraries.load(str(path),link=False) as (src,dst):
  assert tag in src.collections
  dst.collections=[tag]
 c=dst.collections[0]
 assert c and not c.library
 home.children.link(c);c['Source']=assets[idx]
 return c
def rootname(c,name):return next(o for o in c.all_objects if o.name==name and o.parent==None)
def stage(c,n,x,y,z,yaw):
 o=rootname(c,n);o.location=pos(x,y,z);o.rotation_euler.z=radians(yaw)
 return o
def hide(o):
 o.hide_render=True;o.hide_viewport=True
def drive(o,key,axis,src,field,expr):
 fc=o.driver_add(key,axis);d=fc.driver;d.type='SCRIPTED'
 var=d.variables.new();var.type='SINGLE_PROP';var.name='v';var.targets[0].id=src;var.targets[0].data_path=field;d.expression=expr
 return d
heroes=import_asset(0,'Heroes v01')
tribe=import_asset(1,'Water keeper and Fremen v01')
stage(heroes,'Alia',1113.54,229.39,483.644,10)
# These two only step into the shot once both ships have arrived.
for who,x,y,yaw in [('Paul',-190,1013,12),('Duncan',-188.38,1013.7,-14)]:
 hero=stage(heroes,who,x,y,22.912,yaw)
 for i in range(3):hero.driver_add('scale',i).driver.expression='1.0 if frame >= 5730 else 0.0'
rot=pi/18
for who,x,y,yaw in [('Fremen scout',61.3,-246.4,48),('Fremen elder',62.5,-246.2,-12),('Fremen woman',61.6,-245.3,5),('Water keeper',75.7,-249,10)]:stage(tribe,who,x,y,-.058,yaw)
rot=0
say('actors',[(o.name,tuple(np.round(local(o.location),2))) for c in [heroes,tribe] for o in c.all_objects if not o.parent])
