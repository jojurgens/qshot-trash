import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
imp.load_module("startup", *imp.find_module('startup', [x])).startup()
del(os, sys, imp, x)

from qshot.qt import QtCore, QtGui
import qshot.core
from qshot.qgrid2.controller import Controller

class QgridDemoApp(qshot.core.Application):
	pass


class DemoWindow(QtGui.QDialog):
	def __init__(self, parent, app, columns, data):
		super(DemoWindow, self).__init__(parent)

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.grid = Controller(objectName2018 = 'qGrid Demo',
		                       APPX = app,
		                       columnConfig = columns)
		self.grid._loadGrid(data)

		self.mainLayout.addWidget(self.grid.VIEW)
		self.resize(1100, 800)

def run_demo(columns, data, name=''):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	app = QgridDemoApp(id_2018=['QgridDemos', name or 'QgridDemo'])
	window = DemoWindow(None, app, columns, data)
	app.window = window
	app.gui.apply_dark_scheme()
	window.show()
	qapp.exec_()