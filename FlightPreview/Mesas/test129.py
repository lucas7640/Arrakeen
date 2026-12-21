from roads129 import *
import tempfile
# Negative controls use their own working directory. Never replace the delivery report.
from types import FunctionType
with tempfile.TemporaryDirectory() as temp:
 sandbox=FunctionType(check.__code__,{**check.__globals__,'W':Path(temp)})
 for name,add,reason in [('floating',[[32000,32000],[32014,32017]],'disconnected'),('stub',[[0,8290],[0,8600]],'dangling'),('duplicate',read('network')['paths'][3]['points'],'duplicate_or_unregistered_intersection')]:
  try:
   n=read('network');n['paths'].append(dict(points=add,type='main'));sandbox(n)
  except ValueError:
   assert json.loads((Path(temp)/'graph.json').read_text())[reason]
   print(name,'rejected',flush=True)
  else:raise AssertionError(name)
check(read('network'))
