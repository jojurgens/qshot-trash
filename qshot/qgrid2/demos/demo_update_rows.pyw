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

def _now():
	return dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
if __name__=='__main__':
	qapp = QtGui.QApplication([])

	DATA = []
	for i in range(15):
		DATA.append({'id': i, 'time': time.time(), 'date': _now()})
	COUNT = len(DATA)

	app = qshot.core.Application(id_2018=['QgridDemos','Demo/qgrid_datasetters'])
	grid = Controller(None,
	                  APPX = app,
		              objectName2018 = 'qgrid_datasetters',
	                  defaultSortColumn = 'c',
		              columnConfig = [{'code': 'id',   'datatype': 'int'},
	                                  {'code': 'time', 'datatype': 'float', 'width': 100},
	                                  {'code': 'date', 'datatype': 'int'}])
	tm = time.time()
	grid.load(DATA)
	print 'grid.load in {0:.2f} sec'.format(time.time()-tm)
	tm = time.time()
	mainWidget = QtGui.QWidget()

	def updateRows():
		rows = []
		for row in DATA:
			rows.append({'id': row['id'], 'time': time.time()})
		grid.updateRows(rows)

	def updateRows2():
		rows = []
		for row in DATA:
			rows.append({'id': row['id'], 'date': _now()})
		grid.updateRows(rows)

	def addRow():
		global COUNT
		row = {'id': COUNT, 'time': time.time(), 'date': 'new:'+_now()}
		COUNT += 1
		grid.updateRows([row], insertNew=True)

	def removeRow():
		global COUNT
		row = {'id': COUNT, 'time': time.time(), 'date': _now()}
		COUNT += 1
		grid.updateRows([row], insertNew=True)

	def removeRow():
		# Todo: Implement this as a method on qgrid
		grid.DATA.gridRows18.pop(0)
		grid._onDisplayDataBuilt(grid.DATA)


	with qtw.VBoxLayout(mainWidget) as layout:
		layout.addWidget(grid.gridView)
		with qtw.HBoxLayout() as layout2:
			qtw.PushButton(mainWidget, 'Update Rows 1', clicked=updateRows)
			qtw.PushButton(mainWidget, 'Update Rows 2', clicked=updateRows2)
		with qtw.HBoxLayout() as layout2:
			qtw.PushButton(mainWidget, 'Add Row', clicked=addRow)
			qtw.PushButton(mainWidget, 'Remove Row', clicked=removeRow)

	import qshot.lib.debug
	qshot.lib.debug.build_reload_button(mainWidget, parentLayout=layout )

	mainWidget.move(1000,100)
	mainWidget.resize(400,600)
	app.window = mainWidget
	app.gui.apply_dark_scheme()
	mainWidget.show()
	print 'Show window in {0:.2f} sec'.format(time.time()-tm)

	qapp.exec_()
