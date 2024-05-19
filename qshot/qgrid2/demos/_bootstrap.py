import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
imp.load_module("startup", *imp.find_module('startup', [x])).startup()
del(os, sys, imp, x)

from qshot.qt import QtGui
import qshot.core

if 'qgrid2' in __file__:
	from qshot.qgrid2 import *
	from qshot.qgrid2.grouping import GroupingControl, GroupingDialog
	import qshot.qgrid2.toolbar as qgrid_toolbar
else:
	from qshot.qgrid.qgrid3 import *
	from qshot.qgrid.qgrid3.grouping import GroupingControl, GroupingDialog
	import qshot.qgrid.qgrid3.toolbar as qgrid_toolbar



class DemoWindow(QtGui.QDialog):
	def __init__(self, parent, grid):
		super(DemoWindow, self).__init__(parent)

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.grid = grid
		self.mainLayout.addWidget(self.grid.VIEW)

def run_demo(
	name, columns, data, parent=None, size=None, pos=None,
	app=None, exec_=True, show=True, **controller_args
	):

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	if not app:
		app = qshot.core.DemoApplication(id_2018=[qshot.__id2__, 'Demo/'+name])

	grid = Controller(
		parent,
		APPX = app,
		objectName2018 = controller_args.get('objectName', name),
		#sort2016 = 'c',
		columnConfig = columns,
		**controller_args
	)
	grid._loadGrid(data)

	dialog = DemoWindow(parent, grid)
	if size:
		dialog.resize(*size)
	if pos:
		dialog.move(*pos)
	app.window = dialog
	app.gui.apply_dark_scheme()

	if show:
		dialog.show()
	if exec_:
		qapp.exec_()
	else:
		return qapp, dialog