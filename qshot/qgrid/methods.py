import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.methods import *
else:
	from qshot.qgrid3.methods import *