# ------------------------------------------------------------------------------
if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from . import spiceworks_read
from . import spiceworks_to_qshot

if __name__=='__main__':
	spiceworks_read.main()
	spiceworks_to_qshot.main()