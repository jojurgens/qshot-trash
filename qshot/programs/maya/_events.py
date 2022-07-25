from __future__ import print_function
import os, sys, time
import time
import datetime as dt

from qshot.qt import QtGui, QtCore, Qt
from qshot.qsix import unicode
if 'maya' in sys.executable:
	import pymel.all as p
else:
	class _FakePyMel(object):
		jobs = []
		def scriptJob(self, event):
			self.jobs.append(event)
			return len(self.jobs)



class EventLogWindow(QtGui.QMainWindow):
	cancel = QtCore.pyqtSignal()
	kill = QtCore.pyqtSignal()
	_default_app_id = ('qscripts', 'LogWindow')

	def __init__(self, parent):
		assert parent is not None
		super(EventLogWindow, self).__init__(parent)
		self.setupUi(self)


	def initSlots_after(self):
		self.clearButton.clicked[bool].connect(lambda x: self.setText(''))
		self.pushButton.clicked[bool].connect(self.cancelCommand)


	def setupUi(self, MainWindow):
		tr = QtGui.QApplication.translate
		utf8 = QtGui.QApplication.UnicodeUTF8
		utf = unicode

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/icons/Fire-icon.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)

		self.plainTextEdit = QtGui.QPlainTextEdit(self.centralwidget)
		self.plainTextEdit.setLineWrapMode(QtGui.QPlainTextEdit.NoWrap)
		self.plainTextEdit.setReadOnly(True)

		self.verticalLayout.addWidget(self.plainTextEdit)
		self.horizontalLayout = QtGui.QHBoxLayout()

		self.progressBar = QtGui.QProgressBar(self.centralwidget)
		self.progressBar.setMinimumSize(QtCore.QSize(200, 0))
		self.progressBar.setValue(0)
		self.progressBar.setMaximum(100)
##		if self.num_shots==1:
##			self.progressBar.setMaximum(100)
##		else:
##			self.progressBar.setMaximum(self.num_shots+1)


		self.horizontalLayout.addWidget(self.progressBar)
		self.label = QtGui.QLabel(self.centralwidget)

		self.horizontalLayout.addWidget(self.label)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.showProgressBar = False
		if not self.showProgressBar:
			# just hide existing progressbar if we're not supposed to show it
			self.progressBar.hide()
			self.label.hide()

##		#self.horizontalLayout.addWidget(self.checkBox_2)
##		self.checkBox = QtGui.QCheckBox(self.centralwidget)
##		self.checkBox.setText('Close window when done')
##		self.checkBox.setChecked(True)
##
##		self.horizontalLayout.addWidget(self.checkBox)

		self.clearButton = QtGui.QPushButton(self.centralwidget)
		self.clearButton.setText('Clear')
		self.horizontalLayout.addWidget(self.clearButton)

		self.pushButton = QtGui.QPushButton(self.centralwidget)
		self.pushButton.setText(tr("MainWindow", "Cancel", None, utf8))
		self.horizontalLayout.addWidget(self.pushButton)
		self.pushButton.clicked[bool].connect(self.cancelCommand)



		self.pushButton = QtGui.QPushButton(self.centralwidget)
		self.pushButton.setText(tr("MainWindow", "Event", None, utf8))
		self.horizontalLayout.addWidget(self.pushButton)
		self.pushButton.clicked[bool].connect(self._demo)

		self.verticalLayout.addLayout(self.horizontalLayout)
		self.setCentralWidget(self.centralwidget)

		self.setWindowTitle('Output Log')

		self.label.setText(tr("MainWindow", "Exporting x of x shots", None, utf8))
		#self.checkBox_2.setText(tr("MainWindow", "Open Movie when Done", None, utf8))

	def _demo(self):
		self.addText(str(dt.datetime.now()))
		#self.setMessage(str(time.time()))

##	def closeEvent(self, event):
##		self.cancel.emit()
##		super(LogWindow, self).closeEvent(event)

	def setMessage(self, text):
		self.label.setText(text)

	def setProgress(self, value):
		self.progressBar.setValue(value)

	def setText(self, text):
		self.plainTextEdit.setPlainText(text)

	def addText(self, text):
		oldtext = unicode(self.plainTextEdit.toPlainText())
		self.plainTextEdit.setPlainText(oldtext + text + '\n')
		scrollBar = self.plainTextEdit.verticalScrollBar()
		#scrollBar.setValue(2666)
		#pTextEdit->insertPlainText(strText);
		textCursor = self.plainTextEdit.textCursor()
		textCursor.movePosition(QtGui.QTextCursor.End);
		self.plainTextEdit.setTextCursor(textCursor);
		QtGui.QApplication.processEvents()

	def whenDone(self):
		if self.checkBox.isChecked():
			self.hide()

	def cancelCommand(self, *x):
		self.cancel.emit()
		self.hide()

	def onError(self, message):
		QtGui.QMessageBox.critical(self.centralwidget, 'Error',
				                   message, QtGui.QMessageBox.Ok)

class EventManager(object):
##	_instance = None
##	def __new__(cls, *args, **kwargs):
##		if not cls._instance:
##			cls._instance = super(Singleton, cls).__new__(
##				cls, *args, **kwargs)
##		return cls._instance

	def __init__(self):
		self.scriptJobs = {}
		self.callbacks = {}
		for event in ('SceneOpened', 'SceneSaved', 'NewSceneOpened'):
			self.scriptJobs[event] = p.scriptJob(event=[event, "EVENTMANAGER.event('%s')" % event])
			self.callbacks[event] = []

		self.gui = EventLogWindow()

##		self.scripJobs = {
##		    'SceneOpened': p.scriptJob(event=['SceneOpened', 'EVENTMANAGER.event()']),
##		    'SceneSaved': p.scriptJob(event=['SceneSaved', 'EVENTMANAGER.onSceneSaved()']),
##		    'NewSceneOpened': p.scriptJob(event=['NewSceneOpened', 'EVENTMANAGER.onNewSceneOpened()']),
##		    }
##
##		self.callbacks = {
##		    'SceneOpened': [],
##		    'SceneSaved': [],
##		    'NewSceneOpened': [],
##		    }


	def event(self, name):
		print("EVENTMANAGER.event('%s')" % name)
		self.gui.addText('%s: %s' % (dt.datetime.now(), name))

	def showWindow(self):
		self.gui.show()




if __name__=='__main__':
	app = QtGui.QApplication([])
	win = EventLogWindow()
	win.show()
	app.exec_()