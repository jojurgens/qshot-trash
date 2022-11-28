"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
import time
import datetime as dt
import uuid
import _bootstrap
from qshot import constants as c
from qshot.qt import QtGui, Qt, QtCore
from qshot.lib.qdebug import widgets as qdebug_widgets
import qshot.core
from qshot.qgrid3.controller import Controller
from qshot.qgrid3.columns import Column
import qshot.qt.qtwidgets2 as qtw

def _now():
	return dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

if __name__=='__main__':
	qapp = QtGui.QApplication([])

	DATA = []
	for i in range(15):
		DATA.append({'id': i, 'a': str(uuid.uuid1()), 'b': str(uuid.uuid4())})
	COUNT = len(DATA)

	app = qshot.core.DemoApplication(id_2018=['QgridDemos','Demo/qgrid_datasetters'])
	grid = Controller(None,
	                  APPX = app,
		              objectName2018 = 'qgrid_datasetters',
	                  sort2016 = 'c',
		              columnConfig = [{'code': 'id', 'datatype': 'int'},
	                                  {'code': 'a', 'datatype': 'str', 'width': 230},
	                                  {'code': 'b', 'datatype': 'str'}])
	tm = time.time()
	grid._loadGrid(DATA)
	print 'grid.load in {0:.2f} sec'.format(time.time()-tm)
	tm = time.time()
	mainWidget = QtGui.QWidget()

	def updateRows():
		rows = []
		for row in (grid.selectedData() or DATA):
			rows.append({'id': row['id'], 'a': _now()})
		grid._gridUpdateRows(rows)

	def updateRows2(value):
		rows = []
		for row in (grid.selectedData() or DATA):
			rows.append({'id': row['id'], 'b': value})
		grid._gridUpdateRows(rows)

	def addRow():
		global COUNT
		row = {'id': COUNT, 'a': 'new row - %s' % _now(), 'b': 'so new'}
		COUNT += 1
		grid._gridUpdateRows([row], insertNew=True)

	def removeRow():
		# Todo: Implement this as a method on qgrid
		selectedRows = [idx.row() for idx in grid.selectedIndexes()]
		for row in sorted(set(selectedRows), reverse=True):
			grid.DATA.gridRows18.pop(selectedRows[0])
			grid._onDisplayDataBuilt(grid.DATA)
			QtGui.QApplication.processEvents()
			time.sleep(0.01)
			QtGui.QApplication.processEvents()
			time.sleep(0.01)
	with qtw.VBoxLayout(mainWidget) as layout:
		layout.addWidget(grid.gridView)
		with qtw.HBoxLayout() as layout2:
			updateRows1 = qtw.PushButton(mainWidget, 'Update Rows 1',
										 clicked=updateRows)
			qtw.Label('Row 2 text:')
			text = qtw.LineEdit(mainWidget, text='Hello',
								textChanged = updateRows2,
								placeholderText='Row 2 value')
		with qtw.HBoxLayout() as layout2:
			addRow = qtw.PushButton(mainWidget, 'Add Row', clicked=addRow)
			removeRow = qtw.PushButton(mainWidget, 'Remove Row', clicked=removeRow)

	def selectionChanged(selectionData):
		rows = selectionData[c.qgrid.sl_selectedRowsData]
		if rows:
			updateRows1.setText('Update %i Rows' % len(rows))
			removeRow.setText('Remove %i Rows' % len(rows))
		else:
			updateRows1.setText('Update Rows' % len(rows))
			removeRow.setText('Remove Row' % len(rows))

	grid.signal_gridSelectionChanged.connect(selectionChanged)

	qdebug_widgets.makeReloadButton(mainWidget, parentLayout=layout )

	mainWidget.move(1000,100)
	mainWidget.resize(600,600)
	app.window = mainWidget
	app.gui.apply_dark_scheme()
	mainWidget.show()
	print 'Show window in {0:.2f} sec'.format(time.time()-tm)

	qapp.exec_()
