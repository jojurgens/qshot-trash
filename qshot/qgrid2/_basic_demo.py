if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module("startup", *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot.qt import QtGui



def _advancedGroupingButtons(toolbar, app, grid, parentLayout=None):
	import menus as qgrid_menus
	if parentLayout is None:
		parentLayout = toolbar

	def tryToGetMultiGroupingToWork(button, level, code):
		button.setText('%s: %s' % (level+1, code))
		grid._setMultiGrouping(level, code)

	#columns = config_columns.ColumnConfig()
	toolbar.groupingButtons = []
	for i in range(3):
		groupButt = QtGui.QPushButton('Group %i' % (i+1))
		menu = qgrid_menus.GroupingMenu(toolbar, app, grid.COLUMNS,
	                                    view = grid.viewManager.gridView)
		menu.sig_setGrouping.connect(
	        lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))
		groupButt.setMenu(menu)
		toolbar.groupingButtons.append(groupButt)
		parentLayout.addWidget(groupButt)

	import qshot.qt.qtwidgets as qtwidgets
	def clearPriority():
		grid.setGroupingNEW('turnOffMotherFucker')
		for i,w in enumerate(toolbar.groupingButtons):
			w.setText('Group %i' % (i+1))

	removeGrouping = \
            qtwidgets.FlatHoverButt2(toolbar, text='x',
                                     parentLayout = parentLayout,
                                     fixedSize = (20,20),
                                     clicked=clearPriority)



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	import qshot.configg.gui
	import qshot.core
	qshot.configg.gui.SCHEME = 'light'
	from qshot.qgrid2.controller import Controller
	DATA = [{'project': 'MyMovie', 'type': 'Char', 'code': 'Larry',     'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'BooBoo',    'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Billy',     'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Bunny',     'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Zach',      'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Albert',    'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Frank',     'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Alban',     'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Fritz',     'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Alfred',    'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Zephaniah', 'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Char', 'code': 'Marvin',    'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Prop', 'code': 'Hammer',    'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Prop', 'code': 'Gun',       'status': 'Final'},
	        {'project': 'MyMovie', 'type': 'Prop', 'code': 'Bottle',    'status': 'Not Started'},
	        {'project': 'MyMovie', 'type': 'Prop', 'code': 'Thing',     'status': 'Not Started'},
	        {'project': 'MyMovie', 'type': 'Prop', 'code': 'Stuff',     'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Set',  'code': 'House',     'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Set',  'code': 'Garage',    'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Set',  'code': 'Car',       'status': 'In Progress'},
	        {'project': 'MyMovie', 'type': 'Set',  'code': 'Boat',      'status': 'Final'},



	        {'project': 'Movie2', 'type': 'Char', 'code': 'Dog',       'status': 'In Progress'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Annie',     'status': 'In Progress'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Bobby',     'status': 'Final'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Benny',     'status': 'Final'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Cat',        'status': 'Final'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Ollie',     'status': 'In Progress'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Monkey',    'status': 'Final'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Zephaniah', 'status': 'Final'},
	        {'project': 'Movie2', 'type': 'Char', 'code': 'Marvin',    'status': 'Final'},

	        {'project': 'Movie2', 'type': 'Prop', 'code': 'Ball',    'status': 'Final'},
	        {'project': 'Movie2', 'type': 'Prop', 'code': 'Apple',       'status': 'Final'},
	        {'project': 'Movie2', 'type': 'Prop', 'code': 'Trumpet',  'status': 'Not Started'},
	        {'project': 'Movie2', 'type': 'Prop', 'code': 'Bucket',     'status': 'Not Started'},
	        {'project': 'Movie2', 'type': 'Prop', 'code': 'Stuff',     'status': 'In Progress'},
	        {'project': 'Movie2', 'type': 'Set',  'code': 'House',     'status': 'In Progress'},
	        {'project': 'Movie2', 'type': 'Set',  'code': 'GasStation','status': 'In Progress'},
	        {'project': 'Movie2', 'type': 'Set',  'code': 'Car',       'status': 'In Progress'},
	        {'project': 'Movie2', 'type': 'Set',  'code': 'Boat',      'status': 'Final'},
	        ]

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
