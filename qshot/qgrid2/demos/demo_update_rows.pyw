"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
import time
import datetime as dt
import _bootstrap
from qshot.qt import QtGui, Qt, QtCore
import qshot.core
from qshot.qgrid2.controller import Controller
from qshot.qgrid2.columns import Column
import qshot.qt.qtwidgets2 as qtw


if __name__=='__main__':
	qapp = QtGui.QApplication([])

	DATA = []
	for i in range(10):
		DATA.append({'id': i, 'time': time.time(), 'date': str(dt.datetime.now())})

	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/qgrid_datasetters'])
	grid = Controller(None,
	                  APPX = app,
		              objectName2018 = 'asdfasf-2.4-b',
	                  sort2016 = 'c',
		              columnConfig = [{'code': 'id',   'datatype': 'int'},
	                                  {'code': 'time', 'datatype': 'float', 'width': 100},
	                                  {'code': 'date', 'datatype': 'int'}])

	grid.load(DATA)

	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	layout.addWidget(grid.gridView)

	def updateRows():
		rows = []
		for row in DATA:
			rows.append({'id': row['id'], 'time': time.time()})
		grid.DATA.updateRows(rows)
		grid.MODEL.layoutChanged.emit()

	def updateRows2():
		rows = []
		for row in DATA:
			# Do NOT do this, even though it is possible. Use grid.DATA.updateRows
			# to ensure that cached attrs etc are set correctly
			row['date'] = str(dt.datetime.now())
		grid.MODEL.layoutChanged.emit()

	##def addRow():
	##	grid.DATA.addRows([{'id': len(DATA), 'time': time.time(),
	##	                    'date': str(dt.datetime.now())}])
	##	grid.MODEL.layoutChanged.emit()

	qtw.PushButton(mainWidget, 'Update Rows 1', clicked=updateRows, parentLayout=layout)
	qtw.PushButton(mainWidget, 'Update Rows 2', clicked=updateRows2, parentLayout=layout)
	##qtw.PushButton(mainWidget, 'Add Row', clicked=addRow, parentLayout=layout)

	mainWidget.move(1000,100)
	mainWidget.resize(400,600)
	app.window = mainWidget
	app.gui.apply_dark_scheme()
	mainWidget.show()

	qapp.exec_()
