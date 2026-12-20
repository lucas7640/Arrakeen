from pathlib import Path
try:exec((Path(__file__).parent/'city2_q.py').read_text(encoding='utf-8-sig'))
except Exception as e:
 import traceback
 print(type(e),str(e));traceback.print_tb(e.__traceback__);raise RuntimeError(str(e)) from None
