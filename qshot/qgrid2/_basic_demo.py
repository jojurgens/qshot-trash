if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module("startup", *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot.qt import QtGui

if __name__=='__main__':
	app = QtGui.QApplication([])
	import qshot.configg.gui
	qshot.configg.gui.SCHEME = 'light'
	from controller import Controller
	DATA = [{'a': 'Char', 'b': 'Larry',    'c': 'Final'},
	        {'a': 'Char', 'b': 'Bunny',    'c': 'In Progress'},
	        {'a': 'Char', 'b': 'Benny',    'c': 'Not Started'},
	        {'a': 'Char', 'b': 'Bobby',    'c': 'In Progress'},
	        {'a': 'Char', 'b': 'Billy',    'c': 'Final'},
	        {'a': 'Prop', 'b': 'House',    'c': 'Final'},
	        {'a': 'Prop', 'b': 'AnalPlug', 'c': 'Not Started'},
	        {'a': 'Prop', 'b': 'Thing',    'c': 'Not Started'},
	        {'a': 'Prop', 'b': 'Stuff',    'c': 'In Progress'},
	        {'a': 'Set',  'b': 'House',    'c': 'In Progress'},
	        {'a': 'Set',  'b': 'Car',      'c': 'In Progress'},
	        {'a': 'Set',  'b': 'Boat',     'c': 'Final'}]
	for i, row in enumerate(DATA):
		row['SORT_FIELD'] = '%03d' % i
		row['id'] = str(i)

	grid = Controller(None,
		              lazy = False,
		              name = 'asdfasf-2.4',
	                  #grouping2016 = 'a',
	                  #defaultGrouping = 'b',
	                  sort2016 = 'c',
		              app_id_REFACTOR_2015 = ['asdsddasd', 'daas'],
		              columnConfig = [{'code': 'id','nicename':'id'},
	                                  {'code': 'a', 'nicename':'Type'},
	                                  {'code': 'b', 'nicename':'Name'},
	                                  {'code': 'c', 'nicename':'Status'},
	                                  {'code': 'created_at', 'hidden':True, 'private': True}])
	grid.load(DATA)

	import _ModelTest as m
	# ModelTest doesnt work w grouping
##	m.ModelTest(grid.model())
	grid.gridView.move(1000,100)
	grid.gridView.resize(350,380)
	grid.gridView.show()
	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(grid.gridView)

	grid.VIEW.closeEvent = lambda x: grid.savedSettings.save()
	app.exec_()
