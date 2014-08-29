from rv import rvtypes, extra_commands, commands
import sys, pprint
import __main__

"""
Rv uses Qt 4.8.5, but there appears to be no installers anywhere for that version of PyQt.

We have a very advanced QTreeView as part of our inhouse toolset. Loading
this in Rv - with PySide or PyQt, crashes Rv almost immediately. This works
fine inside Maya, Nuke and Hiero.

There appars to be no way of getting hold of the QMainWindow in PySide
(at least on Windows), so can't dock widgets. See
https://bugreports.qt-project.org/browse/PYSIDE-28

The most obvious use to us would be to be able to load combine our PyQt based Rv inside our PyQt based
asset management system, for viewing renders, playblasts etc (of course we would actually load our sys.
My general impression is that whereas getting ourPyQt guis to work in Hiero

I personally dislike the glossy black palette and/or stylesheet that Rv uses.
Ive been tying to get rid of it, but is so oggly

"""
import os, sys # sys.version
import __main__
##if os.path.exists(r'D:\sync\S\python_modules'):
##	sys.path.insert(0, r'D:\sync\S\python_modules\PyQt_4.8.3-Qt_4.7.1_Maya')
##	sys.path.insert(1, r'D:\sync\S\python_modules')
##else:
##	sys.path.insert(0, r'S:\python_modules\PyQt_4.8.3-Qt_4.7.1_Maya')
##	sys.path.insert(1, r'S:\python_modules')

sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv\python_more_shit')
sys.path.insert(1, r'D:\sync\S\python_modules')

sys.path.insert(2, 'C:\qvisten_pipeline\qshot-dev')
print 'Added that shit'
print 'Added that shit'

import MySQLdb

if 0:
	import sip
	sip.setapi(u'QDate', 2)
	sip.setapi(u'QDateTime', 2)
	sip.setapi(u'QString', 2)
	sip.setapi(u'QTextStream', 2)
	sip.setapi(u'QTime', 2)
	sip.setapi(u'QUrl', 2)
	sip.setapi(u'QVariant', 2)
	from PyQt4 import QtGui, QtCore
	__main__.QT_VERSION = 'PyQt4'
else:
	from PySide import QtGui, QtCore
	__main__.QT_VERSION = 'PySide'

import qshot.qt
print qshot.qt.__version__

if 1:
	try:
		import wing
	except:
		pass

class ExportGui(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		import qshot.apps.export_movie.gui as gui
		self.window = gui.ExportMovieWindow()
		self.setWidget(self.window)#.gui.scrollAreaWidgetContents)

class QshotPanel(QtGui.QDockWidget):
	def __init__(self):
		import MySQLdb
		import qshot.loggers
		qshot.loggers.start()
		QtGui.QDockWidget.__init__(self, None)
		import qshot.gui.main as gui
		self.window = gui.QshotWindow()
		self.setWidget(self.window)#.gui.scrollAreaWidgetContents)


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


class QtRv(rvtypes.MinorMode):

	def __init__(self):
		rvtypes.MinorMode.__init__(self)
		self._exportGui = None
		self._qgridGui = None
		self._qshotPanel = None
		self.window = None

		# get the top level window, in order to dock things
		# this doesnt seem to work in PySide
		for w in QtGui.QApplication.topLevelWidgets():
			if "QMainWindow" in str(w):
				self.window = w
##		# seriously, there doesnt apppear to be any way
##		if not self.window:
##			widgets =  [w for w in QtGui.QApplication.topLevelWidgets()
##			            if "QWidget" in str(w)]
##			self.window = widgets[0]

		self.init(name="QtRv",
				  globalBindings = None,
				  #overrideBindings=[("key-down--F", self.toggleDialog, "F"),
				  #                  ("before-session-deletion", self.shutdown, "")],
				  overrideBindings = None,
				  menu = [
				      ("Qvisten", [("Always on Top", setAlwaysOnTop, "", None)]),
				      ("Qvisten", [("Qshot", self.toggleQshot, "", None)]),
				      ("Qvisten", [("Export Movies", self.toggleExportGui, "f", None)]),
				      ("Qvisten", [("QGrid Demo", self.toggleQgridGui, "", None)])
				      ],
				  sortKey = None,
				  ordering = 0)

	def shutdown(self, event):
		self.deactivate()

	def setAlwaysOnTop(self):
		self.a = 1
		print 239393
		self.window.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.WindowStaysOnTopHint)

	def toggleExportGui(self, event):
		if not self._exportGui:
			self._exportGui = ExportGui()
			if self.window:
				self.window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self._exportGui)
			else:
				self._exportGui.window.show()

		if self._exportGui.isVisible():
			self._exportGui.hide()
		else:
			self._exportGui.show()

	def toggleQgridGui(self, event):
		if not self._qgridGui:
			self._qgridGui = QgridGui()
			if self.window:
				self.window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self._qgridGui)
			else:
				self._qgridGui.show()

		if self._qgridGui.isVisible():
			self._qgridGui.hide()
		else:
			self._qgridGui.show()

	def toggleQshot(self, event):
		if not self._qshotPanel:
			self._qshotPanel = QshotPanel()
			if self.window:
				self.window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self._qshotPanel)
			else:
				self._qshotPanel.show()

		if self._qshotPanel.isVisible():
			self._qshotPanel.hide()
		else:
			self._qshotPanel.show()


def createMode():
	return QtRv()

def setAlwaysOnTop(*x):
	for w in QtGui.QApplication.topLevelWidgets():
		if "QMainWindow" in str(w):
			w.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.WindowStaysOnTopHint)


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