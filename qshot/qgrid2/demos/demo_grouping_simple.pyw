import _bootstrap
import qshot.core
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
from qshot.qgrid2.controller import Controller
from qshot.qgrid2.grouping import GroupingControl, GroupingDialog


DATA = [{'value1': 'a', 'value2': '1'},
        {'value1': 'a', 'value2': '2'},
        {'value1': 'a', 'value2': '3'},
        {'value1': 'a', 'value2': '4'},
        {'value1': 'b', 'value2': '1'},
        {'value1': 'b', 'value2': '2'},
        {'value1': 'b', 'value2': '3'},
        {'value1': 'b', 'value2': '4'},
        {'value1': 'c', 'value2': '1'},
        {'value1': 'c', 'value2': '2'},
        {'value1': 'c', 'value2': '3'},
        {'value1': 'c', 'value2': '4'},
        ]

for i, row in enumerate(DATA):
	row['SORT_FIELD'] = '%s/%s' % (row['value1'],row['value2'])
	row['id'] = str(i)

if __name__=='__main__':
	qapp = QtGui.QApplication([])

	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/QGriD-GroupingZ'])
	grid = Controller(None,
	                  APPX = app,
		              lazy = False,
		              objectName2018 = 'QGridDemo-Grouping-simple',
	                  clearSettings = True,
	                  sort2016 = 'value1',
	                  defaultGrouping = [{'column': u'value1'}],
		              columnConfig = [{'code': 'value1'},
	                                  {'code': 'value2'}])

	dialog = QtGui.QDialog()
	dialog.setWindowIcon(qicons.view.grouping.QIcon)
	lay = QtGui.QHBoxLayout(dialog)
	dialog.setLayout(lay)
	lay.addWidget(grid.gridView)

	dialog.move(1000,100)
	dialog.resize(400,420)

	app.window = dialog
	app.gui.apply_dark_scheme()
	dialog.show()

	grid.load(DATA)

	import sys
	sys.exit(qapp.exec_())

