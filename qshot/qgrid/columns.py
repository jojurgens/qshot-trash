import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.columns import *
else:
	from qshot.qgrid.qgrid3.columns import *