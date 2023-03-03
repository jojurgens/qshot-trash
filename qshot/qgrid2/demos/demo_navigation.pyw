import _bootstrap
from _bootstrap import Controller, gridCombo, GroupingControl, GroupingDialog, qgrid_toolbar
import qshot
import qshot.core
from qshot import constants as c
from qshot.qt import QtGui, Qt, QtCore
import qshot.qt.qtwidgets2 as qtw2
import qshot.icons2 as qicons


DATA = [
	{'code': 'a', 'value': '1', c.THUMBNAIL: None},
	{'code': 'b', 'value': '2', c.THUMBNAIL: None},
	{'code': 'c', 'value': '3', c.THUMBNAIL: None},
	{'code': 'd', 'value': '4', c.THUMBNAIL: None},
	{'code': 'e', 'value': '1', c.THUMBNAIL: None},
	{'code': 'f', 'value': '2', c.THUMBNAIL: None},
	{'code': 'g', 'value': '3', c.THUMBNAIL: None},
	{'code': 'h', 'value': '4', c.THUMBNAIL: None},
	{'code': 'i', 'value': '1', c.THUMBNAIL: None},
	{'code': 'j', 'value': '2', c.THUMBNAIL: None},
	{'code': 'k', 'value': '3', c.THUMBNAIL: None},
	{'code': 'l', 'value': '4', c.THUMBNAIL: None},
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

