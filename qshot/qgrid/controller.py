import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.controller import *
else:
	from qshot.qgrid.qgrid3.controller import *