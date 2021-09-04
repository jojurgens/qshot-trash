import _bootstrap
import qshot.core
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
from qshot.qgrid2.controller import Controller
from qshot.qgrid2.grouping import GroupingControl, GroupingDialog


DATA = [{'project': 'MyMovie', 'type': '2 Char', 'code': 'Larry',     'status': '3 Final'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'BooBoo',    'status': '3 Final'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Billy',     'status': '3 Final'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Bunny',     'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Zach',      'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Albert',    'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Frank',     'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Alban',     'status': '3 Final'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Fritz',     'status': '3 Final'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Alfred',    'status': '3 Final'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Zephaniah', 'status': '3 Final'},
        {'project': 'MyMovie', 'type': '2 Char', 'code': 'Marvin',    'status': '3 Final'},
        {'project': 'MyMovie', 'type': '3 Prop', 'code': 'Hammer',    'status': '3 Final'},
        {'project': 'MyMovie', 'type': '3 Prop', 'code': 'Gun',       'status': '3 Final'},
        {'project': 'MyMovie', 'type': '3 Prop', 'code': 'Bottle',    'status': '0 Not Started'},
        {'project': 'MyMovie', 'type': '3 Prop', 'code': 'Thing',     'status': '0 Not Started'},
        {'project': 'MyMovie', 'type': '3 Prop', 'code': 'Stuff',     'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '1 Set',  'code': 'House',     'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '1 Set',  'code': 'Garage',    'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '1 Set',  'code': 'Car',       'status': '1 In Progress'},
        {'project': 'MyMovie', 'type': '1 Set',  'code': 'Boat',      'status': '3 Final'},

        {'project': 'Movie2', 'type': '2 Char', 'code': 'Dog',       'status': '1 In Progress'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Annie',     'status': '1 In Progress'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Bobby',     'status': '3 Final'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Benny',     'status': '3 Final'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Cat',       'status': '3 Final'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Ollie',     'status': '1 In Progress'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Monkey',    'status': '3 Final'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Zephaniah', 'status': '3 Final'},
        {'project': 'Movie2', 'type': '2 Char', 'code': 'Marvin',    'status': '3 Final'},

        {'project': 'Movie2', 'type': '3 Prop', 'code': 'Ball',      'status': '3 Final'},
        {'project': 'Movie2', 'type': '3 Prop', 'code': 'Apple',     'status': '3 Final'},
        {'project': 'Movie2', 'type': '3 Prop', 'code': 'Trumpet',   'status': '0 Not Started'},
        {'project': 'Movie2', 'type': '3 Prop', 'code': 'Bucket',    'status': '0 Not Started'},
        {'project': 'Movie2', 'type': '3 Prop', 'code': 'Stuff',     'status': '1 In Progress'},
        {'project': 'Movie2', 'type': '1 Set',  'code': 'House',     'status': '1 In Progress'},
        {'project': 'Movie2', 'type': '1 Set',  'code': 'GasStation','status': '1 In Progress'},
        {'project': 'Movie2', 'type': '1 Set',  'code': 'Guitar',    'status': '1 In Progress'},
        {'project': 'Movie2', 'type': '1 Set',  'code': 'Car',       'status': '1 In Progress'},
        {'project': 'Movie2', 'type': '1 Set',  'code': 'Boat',      'status': '3 Final'},
        ]

for i, row in enumerate(DATA):
	row['SORT_FIELD'] = '%s/%s/%s' % (row['project'],row['type'],row['code'])
	row['id'] = str(i)

if __name__=='__main__':
	qapp = QtGui.QApplication([])

	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/QGriD-GroupingxZ'])
	grid = Controller(None,
	                  APPX = app,
		              lazy = False,
		              objectName2018 = 'QGridDemo-Grouping',
	                  clearSettings = True,
	                  #defaultSortColumn = 'c',
	                  #defaultSortColumn='sort',
	                  defaultGrouping = [{'column': u'project'},
	                                     {'column': u'type'},
	                                     {'column': u'status'}],
		              columnConfig = [{'code': 'id',     'nicename':'id'},
	                                  {'code': 'project','nicename':'Project'},
	                                  {'code': 'type',   'nicename':'Type'},
	                                  {'code': 'code',   'nicename':'Name', 'width': 80},
	                                  {'code': 'status', 'nicename':'Status'},
	                                  {'code': 'hidden', 'hidden':True, 'width': 123},
	                                  {'code': 'created_at', 'hidden':True, 'private': True}])

	dialog = QtGui.QDialog()
	dialog.setWindowIcon(qicons.view.grouping.QIcon)
	lay = QtGui.QHBoxLayout(dialog)
	dialog.setLayout(lay)

	groupingControl =  GroupingControl(dialog, app, grid, showDebugButtons=True)
	lay.addWidget(grid.gridView)
	lay.addWidget(groupingControl)

	# ModelTest doesnt work w grouping
	##import _ModelTest as m
	##m.ModelTest(grid.model())
	dialog.move(1000,100)
	dialog.resize(700,900)
	app.window = dialog
	app.gui.save_on_close(True)
	app.gui.apply_dark_scheme()
	dialog.show()

	grid._loadGrid(DATA)
	#grid.setGroupingNEW('turnOffMotherFucker')
	#grid.setGroupingNEW([{'column': u'project'}, {'column': u'type'}])
	#grid.setGroupingNEW([{'column': u'project'}, {'column': u'type'}, {'column': u'status'}])


	##grid.VIEW.closeEvent = lambda x: grid.savedSettings.saveGridSettings()

	import sys
	sys.exit(qapp.exec_())

