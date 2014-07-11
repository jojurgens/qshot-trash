from rv import rvtypes, extra_commands, commands


##class PyMyStuffMode(rvtypes.MinorMode):
##
##    def faster(self, event):
##        setFPS(fps() * 1.5)
##        displayFeedback("%g fps" % fps(), 2.0);
##
##    def slower(self, event):
##        setFPS(fps() * 1.0/1.5)
##        displayFeedback("%g fps" % fps(), 2.0);
##
##    def __init__(self):
##        MinorMode.__init__(self)
##        self.init("py-mystuff-mode",
##                  [ ("key-down-->", self.faster, "speed up fps"),
##                    ("key-down--<", self.slower, "slow down fps") ],
##                  None,
##                  [ ("MyStuff",
##                     [ ("Increase FPS", self.faster, "=", None),
##                       ("Decrease FPS", self.slower, "-", None)] )] )
##
##def createMode():
##    return PyMyStuffMode()


import sys
sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv\python_more_shit')

from PySide import QtGui, QtCore
QtCore.PYSIDE = True
##import sip
##sip.setapi(u'QDate', 2)
##sip.setapi(u'QDateTime', 2)
##sip.setapi(u'QString', 2)
##sip.setapi(u'QTextStream', 2)
##sip.setapi(u'QTime', 2)
##sip.setapi(u'QUrl', 2)
##sip.setapi(u'QVariant', 2)


from rv import rvtypes, extra_commands, commands
import sys, pprint

if 1:
	try:
		import wing
	except:
		pass

sys.path.insert(1, r'C:\qvisten_pipeline\qshot-dev')

class SampleDialog(QtGui.QDockWidget):

	def __init__(self):
		QtGui.QDockWidget.__init__(self, None)

		widget = QtGui.QWidget()
		mainLayout = QtGui.QVBoxLayout()

		button = QtGui.QPushButton("Button")
		mainLayout.addWidget(button)

		combo = QtGui.QComboBox()
		combo.addItem("Combo")
		mainLayout.addWidget(combo)

		tree = QtGui.QTreeWidget()
		item = QtGui.QTreeWidgetItem(tree)
		item.setText(0,"Tree Item")
		tree.addTopLevelItem(item)
		mainLayout.addWidget(tree)

		line = QtGui.QLineEdit("Line Edit")
		mainLayout.addWidget(line)

		widget.setLayout(mainLayout)
		self.setWidget(widget)

##		self.window = gui.ExportMovieWindow()
##		self.setWidget(self.window.gui.scrollAreaWidgetContents)

class ExportGuiWidget(QtGui.QWidget):
	def __init__(self):
		QtGui.QWidget.__init__(self, None)
		import qshot.apps.export_movie.gui as gui
		layout = QtGui.QVBoxLayout(self)
		self.window = gui.ExportMovieWindow()
		#self.setWidget(self.window.gui.scrollArea)
		layout.addWidget(self.window.gui.scrollAreaWidgetContents)
		self.setLayout(layout)


class RvQt(rvtypes.MinorMode):

	def __init__(self):
		rvtypes.MinorMode.__init__(self)
		self.dialog = SampleDialog()
		widgets = QtGui.QApplication.topLevelWidgets()
		for w in widgets:
			if "QMainWindow" in str(w):
				w.addDockWidget(QtCore.Qt.RightDockWidgetArea,self.dialog)

		self.init("PyQtExample2", None, [("key-down--X", self.toggleDialog, ""),
				                        ("before-session-deletion", self.shutdown, "")],
				  [("PyQtExample2", [("Example 1", self.toggleDialog, "", None)])])
		#self.dialog.show()
		#self._exportGui.show()

##	self.init(name="RvQt",
##              globalBindings = None,
##              #overrideBindings=[("key-down--F", self.toggleDialog, "F"),
##              #                  ("before-session-deletion", self.shutdown, "")],
##              overrideBindings = None,
##              menu = [
##                  ("PyQt Fail", [("Export Gui", self.toggleExportGui, "f", None)]),
##                  ("PyQt Fail", [("Example 2", self.toggleExportGui, "", None)])
##                  ],
##              sortKey = None,
##              ordering = 0)

	def addDockWidget(self, dockWidget):
		for w in QtGui.QApplication.topLevelWidgets():
			if "QMainWindow" in str(w):
				print 'DOCK', svetteBolla
				w.addDockWidget(QtCore.Qt.RightDockWidgetArea, dockWidget)


	def toggleDialog(self, event):
		if self.dialog.isVisible():
			self.dialog.hide()
		else:
			self.dialog.show()

	def shutdown(self, event):
		self.deactivate()


def createMode():
	return RvQt()