# Runs a 1.6.2 tailoring script with the people of this folder: blender ... --python run.py -- script.py args
import sys, os, runpy
H=os.path.dirname(os.path.abspath(__file__)); O=os.path.join(os.path.dirname(H),"Cast162"); i=sys.argv.index("--"); name=sys.argv[i+1]; sys.argv=sys.argv[:i+1]+sys.argv[i+2:]
sys.path[:0]=[H,O,os.path.join(os.path.dirname(H),"Cast160")]; import folk; sys.modules["people"]=folk
p=os.path.join(H,name); runpy.run_path(p if os.path.exists(p) else os.path.join(O,name),run_name="__main__")
