# the greens to choose from, on the uniform in studio light: samples.py -- numbers views
import bpy,sys,time;sys.path.insert(0,'.');import studio,onegreen
n,v=sys.argv[-2:];studio.setup(56)
for c in n:onegreen.apply(c);studio.shoot('S'+c+'_6480',v.split(','),6480,hair=False)
