"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
from random import randint
import _bootstrap
from qshot.qt import QtGui, Qt, QtCore
import qshot.core
from qshot.qgrid3 import Controller, Column

DATA = []
for i in range(30):
	DATA.append({'id': i, 'column2': i, 'column3': i})
i = 0
for y in range(3):
	for x in range(10):
		DATA[i]['column1'] = x
		i += 1



def dataSetter1(item, rowObject, colConfig, rowData):
	value = rowData[colConfig.code]
	return {'value':   value,
	        'display': str(value),
	        'group':   'GroupValue: %03d' % value,
	        'sort':    value}

def dataSetter2(item, rowObject, colConfig, rowData):
	value = rowData[colConfig.code]
	return {'value':   value,
	        'display': '#%03d' % value,
	        'group':   'column2: %03d' % value,
	        'sort':    randint(0,10)}


class MyColumn(Column):
	def dataSetter(self, item, rowObject, colConfig, rowData):
		value = rowData[colConfig.code]
		return {'value':   value,
		        'display': 'The number is %i' % value,
		        'group':   'My Number: %03d' % value,
		        'sort':    randint(0,10)}

def main():
	qapp = QtGui.QApplication([])

	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/qgrid_datasetters'])
	grid = Controller(None,
	                  APPX = app,
		              objectName2018 = 'asdfasf-2.4-b',
	                      defaultSortColumn = 'column1',
		              columnConfig = [{'code': 'column1',  'datatype': 'int',  'dataSetter': dataSetter1},
	                                  {'code': 'column2',  'dataSetter': dataSetter2},
	                                  MyColumn('column3')])

	grid._loadGrid(DATA)
	grid.setGroupingNEW([{'column': u'column1'}])

	widget = grid.gridView
	widget.move(1000,100)
	widget.resize(400,600)
	app.window = widget
	app.gui.apply_dark_scheme()
	widget.show()
	qapp.exec_()

if __name__=='__main__':
	main()
