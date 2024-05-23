import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.delegates import *
else:
	from qshot.qgrid.qgrid3.delegates import *