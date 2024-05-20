import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.view import *
else:
	from qshot.qgrid.qgrid3.view import *