from pathlib import Path
import bpy
out=Path(__file__).parent/'Procession/Review'
for p in out.glob('*.png'):
 if p.stem.startswith('check'):continue
 a=bpy.data.images.load(str(p));w,h=a.size;a.scale(482,int(h*482/w));a.filepath_raw=str(out/('check'+p.name));a.save()


