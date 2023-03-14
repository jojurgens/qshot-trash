"""
Demonstrates use of ``dataSetter`` methods to control how data is displayed in the grid.
"""
from __future__ import absolute_import

from random import randint
import _bootstrap
from _bootstrap import Controller, Column

from qshot.qt import QtGui, Qt, QtCore
import qshot.core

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
	columns = [{'code': 'column1',  'datatype': 'int',  'dataSetter': dataSetter1},
	          {'code': 'column2',  'dataSetter': dataSetter2},
	           MyColumn('column3')]

	qapp, dialog = _bootstrap.run_demo('Qgrid-DataSetters', columns, DATA,
					  defaultSortColumn = 'column1', # sort2016
					  size=(400,600), exec_=False)

	dialog.grid.setGroupingNEW([{'column': u'value1'}])
	qapp.exec_()

if __name__=='__main__':
	main()
