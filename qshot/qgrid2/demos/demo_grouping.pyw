import _bootstrap
import qshot.core
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
from qshot.qgrid2.controller import Controller
from qshot.qgrid2.grouping import GroupingControl, GroupingDialog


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
        {'project': 'Movie2', 'type': 'Char', 'code': 'Cat',       'status': 'Final'},
        {'project': 'Movie2', 'type': 'Char', 'code': 'Ollie',     'status': 'In Progress'},
        {'project': 'Movie2', 'type': 'Char', 'code': 'Monkey',    'status': 'Final'},
        {'project': 'Movie2', 'type': 'Char', 'code': 'Zephaniah', 'status': 'Final'},
        {'project': 'Movie2', 'type': 'Char', 'code': 'Marvin',    'status': 'Final'},

        {'project': 'Movie2', 'type': 'Prop', 'code': 'Ball',      'status': 'Final'},
        {'project': 'Movie2', 'type': 'Prop', 'code': 'Apple',     'status': 'Final'},
        {'project': 'Movie2', 'type': 'Prop', 'code': 'Trumpet',   'status': 'Not Started'},
        {'project': 'Movie2', 'type': 'Prop', 'code': 'Bucket',    'status': 'Not Started'},
        {'project': 'Movie2', 'type': 'Prop', 'code': 'Stuff',     'status': 'In Progress'},
        {'project': 'Movie2', 'type': 'Set',  'code': 'House',     'status': 'In Progress'},
        {'project': 'Movie2', 'type': 'Set',  'code': 'GasStation','status': 'In Progress'},
        {'project': 'Movie2', 'type': 'Set',  'code': 'Guitar',    'status': 'In Progress'},
        {'project': 'Movie2', 'type': 'Set',  'code': 'Car',       'status': 'In Progress'},
        {'project': 'Movie2', 'type': 'Set',  'code': 'Boat',      'status': 'Final'},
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

