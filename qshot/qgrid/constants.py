import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.constants import *
else:
	from qshot.qgrid3.constants import *