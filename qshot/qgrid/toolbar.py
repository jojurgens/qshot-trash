import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.toolbar import *
else:
	from qshot.qgrid.qgrid3.toolbar import *