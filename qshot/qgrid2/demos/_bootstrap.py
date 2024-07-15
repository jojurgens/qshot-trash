import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
imp.load_module("startup", *imp.find_module('startup', [x])).startup()
del(os, sys, imp, x)

from qshot.qt import QtGui, QtCore
import qshot.core
from qshot.qt.window import FunkyDialog
import qshot.qt.settings as qtsettings

if 'qgrid2' in __file__:
	from qshot.qgrid2 import *
	from qshot.qgrid2.grouping import GroupingControl, GroupingDialog
	import qshot.qgrid2.toolbar as qgrid_toolbar
else:
	from qshot.qgrid.qgrid3 import *
	from qshot.qgrid.qgrid3.grouping import GroupingControl, GroupingDialog
	import qshot.qgrid.qgrid3.toolbar as qgrid_toolbar



class DemoWindow(FunkyDialog):
	def __init__(self, parent, grid, windowId=None, defaultSize=None):
		super(DemoWindow, self).__init__(
			parent,
			autoSaveSettings=True,
			autoRestoreSettings=True,
			windowId=windowId,
			defaultSize=defaultSize
		)

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.grid = grid
		self.mainLayout.addWidget(self.grid.VIEW)

	def saveWindowSettings(self):
		qsettings = super(DemoWindow, self).saveWindowSettings()
		qsettings.setValue(
			self.grid.objectName(), self.grid.getPreferences_grid()
		)
		qtsettings.QSettingsOverride.saveOnQuit()

def run_demo(
	    name, columns, data, parent=None, size=None, pos=None,
	    app=None, exec_=True, show=True, **qgrid_args
	):

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	qtsettings.patchQSettings()

	if not app:
		app = qshot.core.DemoApplication(id_2018=['demos', name])

	grid = Controller(
		parent,
		APPX = app,
		objectName2018 = 'GRID-DEMO-2024',
		columnConfig = columns,
		qsettingsRefactorHack2024 = ['demos', name],
		**qgrid_args
	)
	grid._loadGrid(data)

	dialog = DemoWindow(
		parent, grid, ['demos', name], size
	)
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