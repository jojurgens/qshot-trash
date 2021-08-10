import qshot
if qshot._QGRID==2:
	from qshot.qgrid2 import Controller, GridPreferences, TreeView
else:
	from qshot.qgrid3 import Controller, GridPreferences, TreeView