from qshot.config.debug2 import DEBUGGERI
if DEBUGGERI.qgrid==2:
	from qshot.qgrid2.delegates import *
else:
	from qshot.qgrid.qgrid3.delegates import *