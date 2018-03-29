if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module("startup", *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot.qt import QtGui

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	import qshot.configg.gui
	import qshot.core
	qshot.configg.gui.SCHEME = 'light'
	from qshot.qgrid2.controller import Controller
	DATA = [{'type': 'Char', 'code': 'Larry',     'status': 'Final'},
	        {'type': 'Char', 'code': 'Bunny',     'status': 'In Progress'},
	        {'type': 'Char', 'code': 'Benny',     'status': 'Final'},
	        {'type': 'Char', 'code': 'Bobby',     'status': 'In Progress'},
	        {'type': 'Char', 'code': 'Billy',     'status': 'Final'},
	        {'type': 'Prop', 'code': 'House',     'status': 'Final'},
	        {'type': 'Prop', 'code': 'AnalPlug',  'status': 'Not Started'},
	        {'type': 'Prop', 'code': 'Thing',     'status': 'Not Started'},
	        {'type': 'Prop', 'code': 'Stuff',     'status': 'In Progress'},
	        {'type': 'Set',  'code': 'House',     'status': 'In Progress'},
	        {'type': 'Set',  'code': 'GasStation','status': 'In Progress'},
	        {'type': 'Set',  'code': 'Car',       'status': 'In Progress'},
	        {'type': 'Set',  'code': 'Boat',      'status': 'Final'}]

	for i, row in enumerate(DATA):
		row['SORT_FIELD'] = '%03d' % i
		row['id'] = str(i)

	app = qshot.core.Application()
	grid = Controller(None,
	                  APPX = app,
		              lazy = False,
		              objectName2018 = 'asdfasf-2.4-a',
	                  clearSettings = True,
	                  sort2016 = 'c',
		              columnConfig = [{'code': 'id',     'nicename':'id'},
	                                  {'code': 'type',   'nicename':'Type'},
	                                  {'code': 'code',   'nicename':'Name'},
	                                  {'code': 'status', 'nicename':'Status'},
	                                  {'code': 'created_at', 'hidden':True, 'private': True}])
	grid.load(DATA)
	grid.setGroupingNEW('turnOffMotherFucker')

	#grouping = [{'column': u'type'}]
	grid.setGroupingNEW([{'column': u'type'}, {'column': u'status'}])

	import _ModelTest as m
	# ModelTest doesnt work w grouping
##	m.ModelTest(grid.model())
	grid.gridView.move(1000,100)
	grid.gridView.resize(350,380)
	grid.gridView.show()
	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(grid.gridView)

	grid.VIEW.closeEvent = lambda x: grid.savedSettings.save()
	qapp.exec_()
