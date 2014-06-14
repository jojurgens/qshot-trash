from rv import rvtypes, extra_commands, commands
import sys, pprint

if 1:
	try:
		import wing
	except:
		pass

sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv\python_more_shit')
sys.path.insert(1, r'C:\qvisten_pipeline\qshot-dev')

import sip
sip.setapi(u'QDate', 2)
sip.setapi(u'QDateTime', 2)
sip.setapi(u'QString', 2)
sip.setapi(u'QTextStream', 2)
sip.setapi(u'QTime', 2)
sip.setapi(u'QUrl', 2)
sip.setapi(u'QVariant', 2)
from PyQt4 import QtGui, QtCore
import qshot.loggers
qshot.loggers.start()


class ExportGui(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		import qshot.apps.export_movie.gui as gui
		self.window = gui.ExportMovieWindow()
		self.setWidget(self.window.gui.scrollAreaWidgetContents)


class QgridGui(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		from qshot.qgrid.controller import Controller
		grid = Controller(None,
		              lazy = False,
		              name = 'asdfasf',
		              app_id = ['asdfasd', 'asdfasdf'],
		              columnConfig = [{'code': 'a'}, {'code': 'b'}],
		              data = [{'a': 'a1', 'b': 'b1'},
		                      {'a': 'a2', 'b': 'b2'},
		                      {'a': 'a3', 'b': 'b3'},
		                      {'a': 'a1', 'b': 'b1'}])
		self.setWidget(grid.gridView)


class RvQt(rvtypes.MinorMode):

	def __init__(self):
		rvtypes.MinorMode.__init__(self)
		self._exportGui = None
		self._qgridGui = None
		self.window = None

		# get the top leve; window, in order to dock things
		# this doesnt seem to work in PySide
		for w in QtGui.QApplication.topLevelWidgets():
			if "QMainWindow" in str(w):
				self.window = w
				break

		self.init(name="RvQt",
              globalBindings = None,
              #overrideBindings=[("key-down--F", self.toggleDialog, "F"),
              #                  ("before-session-deletion", self.shutdown, "")],
              overrideBindings = None,
              menu = [
                  ("Qvisten", [("Export Gui", self.toggleExportGui, "f", None)]),
                  ("Qvisten", [("QGrid Gui", self.toggleQgridGui, "", None)])
                  ],
              sortKey = None,
              ordering = 0)

	def shutdown(self, event):
		self.deactivate()

	def toggleExportGui(self, event):
		if not self._exportGui:
			self._exportGui = ExportGui()
			self.window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self._exportGui)

		if self._exportGui.isVisible():
			self._exportGui.hide()
		else:
			self._exportGui.show()

	def toggleQgridGui(self, event):
		if not self._qgridGui:
			self._qgridGui = QgridGui()
			self.window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self._qgridGui)

		if self._qgridGui.isVisible():
			self._qgridGui.hide()
		else:
			self._qgridGui.show()


def createMode():
	return RvQt()



##
##	def addDockWidget(self, dockWidget):
##		for w in QtGui.QApplication.topLevelWidgets():
##			if "QMainWindow" in str(w):
##				self.window.addDockWidget(QtCore.Qt.RightDockWidgetArea, dockWidget)
##
####				w.setPalette(QtGui.QPalette())
####				try:
####					import qshot.qt.darkscheme as dark
####					dark.applyScheme(w)
####				except:
####					pass


"""
Create the package.

The RvPckg is simply a zip file with the extension rvpck. Why not call it zip then?

Make sure that it contains it the name contains a version number, in the format PACKAGE-1.0

Once you load the package in Rv Preferences, the Python file is copied to
RV-4.0.9-64\plugins\Python\. Why not put it there in the first place, and not
have to mess with zip files with made up file extensions

While Python 26 (why not 27, like the current versions of Maya and Nuke?) can
be found in LLALAL ,a nd it has the lib/site-packages folder like any
standard Python install, that folder is not part of the sys.path,. So you
need to add it manually if you want to put PyQt/PySide there, like youre
supposed to do.

"""
