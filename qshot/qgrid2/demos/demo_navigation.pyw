import _bootstrap
import qshot.core
from qshot.qt import QtGui, Qt, QtCore
import qshot.qt.qtwidgets2 as qtw2
import qshot.icons2 as qicons
from qshot.qgrid2 import Controller
from qshot.qgrid2 import gridCombo
from qshot.qgrid2.grouping import GroupingControl, GroupingDialog
import qshot.qgrid2.toolbar as qgrid_toolbar


DATA = [{'code': 'a', 'value': '1', '_thumbnail': None},
        {'code': 'b', 'value': '2', '_thumbnail': None},
        {'code': 'c', 'value': '3', '_thumbnail': None},
        {'code': 'd', 'value': '4', '_thumbnail': None},
        {'code': 'e', 'value': '1', '_thumbnail': None},
        {'code': 'f', 'value': '2', '_thumbnail': None},
        {'code': 'g', 'value': '3', '_thumbnail': None},
        {'code': 'h', 'value': '4', '_thumbnail': None},
        {'code': 'i', 'value': '1', '_thumbnail': None},
        {'code': 'j', 'value': '2', '_thumbnail': None},
        {'code': 'k', 'value': '3', '_thumbnail': None},
        {'code': 'l', 'value': '4', '_thumbnail': None},
        ]

for i, row in enumerate(DATA):
	row['id'] = str(i)


if __name__=='__main__':
	import _qshot_bootstrap
	_qshot_bootstrap.setup_logging(1)

	qapp = QtGui.QApplication([])

	app = qshot.core.DemoApplication(id_2018=[qshot.__id2__,'Demo/QGriD-GroupingZ'])
	grid = Controller(None,
	                  APPX = app,
		              lazy = False,
		              objectName2018 = 'QGridDemo-Grouping-simple',
	                  clearSettings = True,
	                  sort2016 = 'code',
		              columnConfig = [{'code': 'code'},
									  {'code': 'value'}])

	dialog = QtGui.QDialog()
	dialog.setWindowIcon(qicons.view.grouping.QIcon)

	combo = gridCombo.GridSelectCombo(dialog)
	gridCombo.connectComboToGrid(grid, combo)

	with qtw2.VBoxLayout(dialog) as lay:
		dialog.setLayout(lay)
		lay.addWidget(combo)
		lay.addWidget(grid.gridView)

	dialog.move(1000, 100)
	dialog.resize(400, 420)

	app.window = dialog
	app.gui.apply_dark_scheme()
	dialog.show()

	grid._loadGrid(DATA)

	import sys
	sys.exit(qapp.exec_())

