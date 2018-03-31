from rv import rvtypes, extra_commands, commands
import sys, pprint
import __main__
setattr(__main__,'QT_VERSION', 'PyQt4')
setattr(__main__,'AVOID_IMPORT_STUPIDITY', True)

##if 1:
##	try:
##		import wing
##	except:
##		pass

sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv-win64-x86-64-4.2.0\qvisten')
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

"""
instacrash

		#painter.save()
		text = index.data(Qt.DisplayRole) #or ''
		#print index.row(), index.column(), options.text, text
		painter.drawText(option.rect, Qt.AlignLeft, options.text)
		#painter.restore()
		super(Delegate, self).paint(painter, option, index)
"""

class NotesDemo(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		import qshot.entities.note.ui.note2_ui as ui
		ScrollArea = QtGui.QScrollArea()
		ui = ui.Ui_ScrollArea()
		ui.setupUi(ScrollArea)
		self.window = ScrollArea
		self.setWidget(self.window.gui.scrollAreaWidgetContents)

class ExportGui(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		import qshot.apps.export_movie.gui as export_movie_gui
		self.window = export_movie_gui.ExportMovieWindow()
		self.setWidget(self.window.gui.scrollAreaWidgetContents)

class SimpleGrid(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		import qshot.qgrid2.simpleGrid.simpleGrid_rv as simpleGrid
		grid = simpleGrid._example3()
		self.setWidget(grid)

class InstaCrash(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		import qshot.qgrid2.simpleGrid.simpleGrid_rv as simpleGrid
		simpleGrid.INSTACRASH = True
		grid = simpleGrid._example3()
		self.setWidget(grid)

class ProjexUi(QtGui.QDockWidget):
	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)
		#sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev\external')

		import wing

		import projexui.xtreewidget.xtreewidget as xtreewidget
		self._widget = xtreewidget._demo()
		self.setWidget(self._widget)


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
		self._guis = {}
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
                  ("Qvisten", [("SimpleGrid", lambda e: self.toggleGui(e, 'SimpleGrid'), '@', None)]),
                  ("Qvisten", [("Notes",      lambda e: self.toggleGui(e, 'Notes'),      'N', None)]),
                  ("Qvisten", [("InstaCrash", lambda e: self.toggleGui(e, 'InstaCrash'),  "", None)]),
                  ("Qvisten", [("ProjexUi",   lambda e: self.toggleGui(e, 'ProjexUi'),    "", None)]),
                  ("Qvisten", [("Export Gui", lambda e: self.toggleGui(e, 'ExportGui'),   "", None)]),
                  ("Qvisten", [("QGrid Gui",   lambda e: self.toggleGui(e, 'QGrid'),      "", None)])
                  ],
              sortKey = None,
              ordering = 0)

	def shutdown(self, event):
		self.deactivate()

	def toggleGui(self, event, what):
		if what not in self._guis:
			if what=='SimpleGrid':
				self._guis[what] = SimpleGrid()
			elif what=='InstaCrash':
				self._guis[what] = InstaCrash()
			elif what=='ProjexUi':
				self._guis[what] = ProjexUi()
			elif what=='ExportGui':
				self._guis[what] = ExportGui()
			elif what=='QGrid':
				self._guis[what] = QgridGui()
			elif what=='Notes':
				self._guis[what] = NotesDemo()

			self.window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self._guis[what])

		if self._guis[what].isVisible():
			self._guis[what].hide()
		else:
			self._guis[what].show()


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
