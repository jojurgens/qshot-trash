from qshot.config.debug2 import DEBUGGERI

if DEBUGGERI.qgrid==2==2:
	from qshot.qgrid2.controller import *
else:
	from qshot.qgrid.qgrid3.controller import *