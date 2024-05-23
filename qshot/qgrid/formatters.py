import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.formatters import *
else:
	from qshot.qgrid.qgrid3.formatters import *