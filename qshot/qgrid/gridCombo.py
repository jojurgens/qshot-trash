import qshot
if qshot._QGRID==2:
	from qshot.qgrid2.gridCombo import *
else:
	from qshot.qgrid.qgrid3.gridCombo import * 