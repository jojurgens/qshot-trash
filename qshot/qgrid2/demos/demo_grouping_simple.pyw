import _bootstrap
import qshot.core
from qshot.qt import QtGui, Qt, QtCore
import qshot.qt.qtwidgets2 as qtw2
import qshot.icons2 as qicons
from qshot.qgrid2.controller import Controller
from qshot.qgrid2.grouping import GroupingControl, GroupingDialog
import qshot.qgrid2.toolbar as qgrid_toolbar


DATA = [{'value1': 'a', 'value2': '1', '_thumbnail': None},
        {'value1': 'a', 'value2': '2', '_thumbnail': None},
        {'value1': 'a', 'value2': '3', '_thumbnail': None},
        {'value1': 'a', 'value2': '4', '_thumbnail': None},
        {'value1': 'b', 'value2': '1', '_thumbnail': None},
        {'value1': 'b', 'value2': '2', '_thumbnail': None},
        {'value1': 'b', 'value2': '3', '_thumbnail': None},
        {'value1': 'b', 'value2': '4', '_thumbnail': None},
        {'value1': 'c', 'value2': '1', '_thumbnail': None},
        {'value1': 'c', 'value2': '2', '_thumbnail': None},
        {'value1': 'c', 'value2': '3', '_thumbnail': None},
        {'value1': 'c', 'value2': '4', '_thumbnail': None},
        ]

for i, row in enumerate(DATA):
	row['customSort'] = '%s/%s' % (row['value1'],row['value2'])
	row['id'] = str(i)


if __name__=='__main__':
	import _qshot_bootstrap
	_qshot_bootstrap.setup_logging(1)

	qapp = QtGui.QApplication([])

	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/QGriD-GroupingZ'])
	grid = Controller(None,
	                  APPX = app,
		              lazy = False,
		              objectName2018 = 'QGridDemo-Grouping-simple',
	                  clearSettings = True,
	                  defaultSortColumn = 'customSort',
	                  defaultSortColumn = [{'column': u'value1'}],
		              columnConfig = [{'code': 'value1'},
	                                  {'code': 'value2'}])

	dialog = QtGui.QDialog()
	dialog.setWindowIcon(qicons.view.grouping.QIcon)
	with qtw2.HBoxLayout(dialog) as lay:

		dialog.setLayout(lay)
		with qtw2.VBoxLayout(dialog) as gridParentLayout:
			#lay = QtGui.QHBoxLayout(dialog)
			viewButtons= \
				qgrid_toolbar.ViewButtonsController(dialog, grid, ['grid','box','card'])
			viewButtons.menuButton.hide()
			#self.mainLayout.addWidget(v.menuButton)
			with qtw2.HBoxLayout(dialog) as buttonLayout:
				qtw2.SpacerItem(dialog, expandWidth=True)
				gridParentLayout.addWidget(viewButtons.buttonWidget)

			gridParentLayout.addWidget(grid.gridView)
			gridParentLayout.addWidget(grid.boxView)

		#lay.addWidget(QtGui.QPushButton('piss'))
		with qtw2.VBoxLayout(dialog) as lay2:
			callb = lambda: grid.setGroupingNEW('value1')
			qtw2.PushButton(dialog, 'Group on Value 1', clicked=callb)

			callb = lambda: grid.setGroupingNEW([{'column': u'value2'}])
			qtw2.PushButton(dialog, 'Group on Value 2', clicked=callb)

			callb = lambda: grid.setGroupingNEW('turnOffMotherFucker')
			qtw2.PushButton(dialog, 'Clear Grouping', clicked=callb)

			qtw2.SpacerItem(dialog, expandHeight=True)

	dialog.move(1000,100)
	dialog.resize(400,420)

	app.window = dialog
	app.gui.apply_dark_scheme()
	dialog.show()

	grid.load(DATA)

	import sys
	sys.exit(qapp.exec_())

