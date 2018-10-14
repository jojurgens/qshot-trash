import os, sys
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth

class MainWindow(QtGui.QMainWindow):
	'''A base class for qt windows that handles a number of common issues.

	   * Showing splash screens
	   * Showing windows inside Maya
	   * Showing windows as children of another window (crappy)
	   * Querying the main tab layout (if any)
	   * And a bunch of small helper methods.
	'''
	windowIcon = ''
	afterShown = QtCore.Signal(object)
	afterClosed = QtCore.Signal(object)
	#afterDestroyed = QtCore.Signal(object)

	def __init__(self, parent=None,
	             splashScreen = None,
		         hideWindowOnClose=False,
		         showWindow=False,
		         delayWindow=False,
		         width=None,
		         height=None,
	             app_id = None,
	             _refactor_restoreSettings = False,
		         **swallow):
		super(MainWindow, self).__init__(parent)
		del(swallow) # so fokkin stupid - whatabout args to gui class, bitch?
		self._app_id_refactor = app_id
		self._refactor_restoreSettings = _refactor_restoreSettings
##		if not app_id and not hasattr(self, '_app_id'):
##			print Exception('missing app_id')

		if 'maya' in sys.executable:
			splashScreen = None


		if width and height:
			self.resize(width, height)

		self._previousSize = self.width(), self.height()
		self._hideWindowOnClose = hideWindowOnClose

		if not splashScreen and showWindow and not delayWindow:
			# show window as quickly as possible; continue loading afterwards
			self.show()

		self._splash('Build Gui')

		# Call the setupUi method. By default, this is in the automatically
		# generated Ui_MainWindow class, but the user may override this in the
		# window's subclass
		self.setupUi(self)

		if self.windowIcon:
			icon = self.windowIcon
			if not isinstance(icon, QtGui.QIcon):
				icon = QtGui.QIcon(icon)
				#icon.addPixmap(QtGui.QPixmap(icon))
			self.setWindowIcon(icon)

		# Set up signals/slots
		if hasattr(self, '_setupSignals'):
			self._setupSignals()
		else:
			self.initSlots()

		if showWindow:
			self.show()


	@classmethod
	def launch(self, *args, **kwargs):
		from qshot.qt.launch import launch
		return launch(self, *args, **kwargs)

	def show(self, force=True):
		'''Kill the splashScreen and show window. If `force` (default), also
		calls `raise_() and `showNormal()` on the window.'''
		#if hasattr(self, 'splashScreen')  and self.splashScreen:
		#	self.splashScreen.finish(self)

		if self.isVisible():
			self.showNormal()
			self.raise_()
			return

		self.setupUi_after()
		self.initSlots_after()

		self.restoreWindowSettings()

		super(MainWindow, self).show()
		#self.shown = True


	def showEvent(self, event):
		'''Called *after* window is shown'''
		super(MainWindow, self).showEvent(event)
		self.afterShown.emit(self)

	#def destroyed(self):
	#	super(MainWindow, self).destroyed()
	#	self.afterDestroyed.emit(self)


	def closeEvent(self, event):
		'''Triggered when main window is closed. If running as child of another
		window or systray, only hides window and ignores close request.'''
		if self._hideWindowOnClose:
			event.ignore()
			self.hide()

		self.settingsWrite()
		super(MainWindow, self).closeEvent(event)
		self.afterClosed.emit(self)
		#import qshot.qt.tank.debug as qtdb
		#qtdb.report_non_destroyed_qobjects()

##	def close(self):
##		super(MainWindow, self).close()
##		#self.afterClosed.emit(self)
##		self


	def toggleMaximize(self, restorePosition=True):
		if self.isMaximized():
			self.showNormal()
		else:
			self.showMaximized()


	def _splash(self, message):
		'''Updates the splash screen message'''
		pass


	def initSlots(self):
		'''Init slots. This is just a placeholder; the method must be implemented
		by the child class.'''
		pass


	def initSlots_after(self):
		'''Init slots *after* building gui.

		This is just a placeholder; the method must be implemented by the child class.'''
		pass


	def setupUi_after(self):
		'''Optional final cleanup that should run *after* the standard setupUi method(s).

		This is just a placeholder; this method must be implemented on the child
		class if it's needed.'''
		pass


	def setupUi(self, *x):
		'''Just a placeholder for cases where the child class does not
		have a setupUi method (ie it isn't based on a QT Designer .ui file).

		This is just a placeholder; the method must be implemented on the child class.'''
		#raise Exception('Must have setupUi in parent method')
		pass
##	try:
##			# attempt to call setupUi method in auto genrerated ui file
##			# really don't know how this will turn out
##			super(MainWindow, self).setupUi(*x)
##		except:
##			pass


	def getValue(self, widget):
		return qth.getValue(widget)


	def setValue(self, widget, value, blockSignals=False):
		return qth.setValue(widget, value)


	def showSplash(self):
		#self.log(c='qMainWindow')
		self.splashScreen.showMessage(u'Click me to make me go away!', *self.splashConfig)
		self.splashScreen.show()


	def getName(self):
		return getattr(self, 'name', self.__class__.__name__)


##	def about(self):
##		#self.log(c='qMainWindow')
##		self.dialog(self.getName(), self.__doc__)


##	def textWindow(self):
##		window = TextWindow(self.centralwidget, 'adsd')
##		window.show()
##		return window


##	def dialog(self, *args, **kwargs):
##		#self.log(c='qMainWindow')
##		return dialog(self, *args, **kwargs)


	def centerOnScreen (self):
		'''Centers the window on the screen.'''
		# http://bashelton.com/2009/06/pyqt-center-on-screen
		# works by taking the desktop's current resolution and
		# dividing it by 2 to get half of the viewport. Next, it takes half of the
		# window size (including the border) and subtracts that from the viewport
		# half. This provides an origin for the upper-left corner of the window to be
		# located such that the window itself is fully 'centered'.

		resolution = QtGui.QDesktopWidget().screenGeometry()
		self.move((resolution.width() / 2) - (self.frameSize().width() / 2),
			              (resolution.height() / 2) - (self.frameSize().height() / 2))


	def qsettings(self):
		#qshot.RAISE_HELL('qsettings')
		if self._app_id_refactor:
			return QtCore.QSettings(*self._app_id_refactor)
		else:
			print 'app_id not set #034848'
			return None

	def settingsWrite(self):
		#print 'DEPRECATED window.settingsWrite()',
		settings = self.qsettings()
		if not settings:
			return
		settings.beginGroup("MainWindow")

		# http://pastebin.com/FCH5Wbk3
		settings.setValue('geometry', self.saveGeometry())
		settings.setValue('state', self.saveState(1))
		settings.setValue("size", self.size())
		settings.setValue("pos", self.pos())
		settings.endGroup()
		return settings

	def restoreWindowSettings(self):
		if self._refactor_restoreSettings:
			self.restoreSettings()

	def restoreSettings(self):
		try:
			qsettings = QtCore.QSettings(*self._app_id_refactor)
			qsettings.beginGroup("MainWindow")
			geometry = qsettings.value('geometry', None)
			if geometry:
				self.restoreGeometry(qsettings.value('geometry', None))#.toByteArray())
				self.restoreState(qsettings.value('state', 1))#.toByteArray())
			qsettings.endGroup()
			return qsettings
		except:
			pass

class Dialog(QtGui.QMainWindow):
	clickedOk = QtCore.pyqtSignal()
	clickedCancel = QtCore.pyqtSignal()

	def __init__(self, parent, title='', text='', font='', fontSize=9,
	             okButtonText='OK', cancelButtonText='Cancel',
	             buttons=True, show=True, width=300, height=200, app_id=None,
	             horizontalLayout = True, wait=None):
		assert parent is not None
		QtGui.QDialog.__init__(self, parent)
		print 'windows.Dialog is deprecated' # breakpoint 2015-09-02
		self._app_id = app_id
		self.title = title

		if horizontalLayout:
			self.layout = QtGui.QHBoxLayout(self)
		else:
			self.layout = QtGui.QVBoxLayout(self)
		self.setLayout(self.layout)
		self.textBox = QtGui.QTextBrowser()

		self.textBox.setOpenLinks(False)
		self.textBox.anchorClicked.connect(self.linkClicked)

		if title:
			try:
				self.setCaption(title)
			except:
				pass
		if text:
			self.textBox.setText(text)
		if font:
			self.textBox.setStyleSheet('font: %spt "%s";' % (fontSize, font))
		self.layout.addWidget(self.textBox)


		if QtCore.PYSIDE:
			self.resize(width, height)
		else:
			geometry = None
			if self._app_id:
				qsettings = QtCore.QSettings(*self._app_id)
				qsettings.beginGroup('Dialog/'+self.title)
				if map(str, qsettings.allKeys()):
					geometry = qsettings.value('geometry', None).toByteArray()

			if geometry:
				self.restoreGeometry(geometry)
			elif width:
				self.resize(width, height)

		if wait:
			pushButton = WaitButton(self, text='Close', wait=wait)
			self.layout.addWidget(pushButton)
			self.connect(pushButton, QtCore.SIGNAL("clicked()"), self.close)
		elif buttons:
			pushButton = QtGui.QPushButton(okButtonText)
			self.layout.addWidget(pushButton)
			self.connect(pushButton, QtCore.SIGNAL("clicked()"), self.close)

		if show:
			self.show()

	def linkClicked(self, url):
		#prinxt str(url.toString()) #PYSIDE
		print 'Dialog.linkClicked', url

	def addResource(self, url, pixmap):
		self.textBox.addResource(QtGui.QTextBrowser.ImageResource,
		                         QtGui.QUrl(url), pixmap)

	def closeEvent(self, event):
		if self._app_id:
			qsettings = QtCore.QSettings(*self._app_id)
			qsettings.beginGroup('WaitWindow/'+self.title)
			qsettings.setValue('geometry', self.saveGeometry())
			qsettings.endGroup()
		super(Dialog, self).closeEvent(event)


class WaitButton(QtGui.QPushButton):
	def __init__(self, parent, text='Close', wait=10):
		super(WaitButton, self).__init__(parent)
		self.wait = wait
		self.waited = 0
		self.text = text
		self.setDisabled(True)
		self.setText('%s (%i)' % (text, wait))

		self.timer = QtCore.QTimer()
		self.timer.start(1000)
		self.timer.timerEvent = self.timerEvent

	def timerEvent(self, event):
		self.waited += 1
		if self.waited == self.wait:
			self.setEnabled(True)
			self.setText(self.text)
			self.timer.stop()
		else:
			self.setText('%s (%i)' % (self.text, self.wait-self.waited))
			super(WaitButton, self).timerEvent(event)


class MessageDialog(QtGui.QDialog):
	buttonClicked = QtCore.Signal(str)

	def __init__(self, parent,
	             title = 'Error',
	             message ="I'm Angry Now",
	             text = 'asdsadasdasd',
	             message2 = "Do you want to restart Qshot?",
	             offerRestart = False,
	             buttons = None,
	             showOk = False,
	             showYes = True,
	             showCancel = True,
	             width = 400,
	             height = 130,
	             exitOnClose = False,
	             showDetails= False
	             ):
		parent = qth.assertParent(parent)
		super(MessageDialog, self).__init__(parent)

		self.setWindowModality(QtCore.Qt.ApplicationModal)
		self.resultText = ''
		self.resultCodes = {
		  'Ok': QtGui.QDialogButtonBox.Ok,
		  'Cancel': QtGui.QDialogButtonBox.Cancel,
		  'Yes': QtGui.QDialogButtonBox.Yes,
		}
		self.exitOnClose = exitOnClose
		self.defaultHeight = None
		self.offerRestart = offerRestart

		from qshot.ui.message_with_details_ui import Ui_Form
		self.gui = Ui_Form()
		self.gui.setupUi(self)
		self.gui.message.setTextInteractionFlags(Qt.TextSelectableByMouse)
		#import qshot.icons2 as qicons2
		#self.gui.unicorn.setPixmap(qicons2.stupid.rails_unicorn.getQPixmap())
		import qshot.icons2 as qicons2
		self.setWindowIcon(qicons2.stupid.rails_unicorn.getQIcon())
		self.gui.plainTextEdit.setVisible(showDetails)
		self.gui.showDetails.hide()
		self.gui.showDetails.setChecked(showDetails)
		self.gui.unicorn.hide()
		self.resize(width, height)

		self.gui.message.setText(message)
		if text:
			self.gui.plainTextEdit.setPlainText(text)
			self.gui.showDetails.show()

		if offerRestart:
			self.gui.message2.setText(message2)
		else:
			self.gui.message2.hide()

		if showOk and showCancel:
			self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		elif showYes and showCancel:
			self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Yes)
		else:
			if showOk:
				self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok)
			elif showCancel:
				self.gui.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel)
			else:
				self.gui.buttonBox.hide()
			self.gui.buttonBox.setMaximumWidth(75)

##		self.gui.buttonBox.accepted.connect(lambda *x: self.onClicked('Ok'))
##		self.gui.buttonBox.rejected.connect(lambda *x: self.onClicked('Cancel'))

		self.buttons = {}
		if buttons:
			layout = self.gui.buttonArea.layout()
			buttons.reverse()
			for label in buttons:
				self.buttons[label] = QtGui.QPushButton(label)
				self.gui.buttonArea.layout().insertWidget(1, self.buttons[label])
				self.buttons[label].clicked.connect(lambda *x: self.onClicked(label))
				#self.resultCodes[label] = resultCode
		self.show()

		self.gui.buttonBox.rejected.connect(lambda *x: self.onClicked('Cancel'))
		self.gui.buttonBox.accepted.connect(lambda *x: self.onClicked('OK'))
		self.gui.showDetails.clicked.connect(self.toggleDetails)

	def toggleDetails(self, onOff):
		if not self.defaultHeight:
			self.defaultHeight = self.height()
		if onOff:
			self.gui.plainTextEdit.show()
			self.resize(self.width(), self.defaultHeight + 200)
		else:
			self.gui.plainTextEdit.hide()
			self.resize(self.width(), self.defaultHeight)

	def onClicked(self, what):
		#self.clicked.emit(what)
		#print what, self.resultCodes[what]
		#self.setResult(self.resultCodes[what])
		self.resultText = what
		self.buttonClicked.emit(what)
		self.close()
		if self.offerRestart and what.lower()=='ok':
			self.parent().restart()

	def closeEvent(self, event):
		super(MessageDialog, self).closeEvent(event)
		if self.exitOnClose:
			# probably redundant, but just to be on the safe side
			sys.exit(0)

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	self = Dialog2(None)
	self.show()
	sys.exit(app.exec_())

def internalShell(parent, commands=None):
	'''Add a spyderlib internalShell'''
	# todo: Use Maya Scripteditor inside Maya?
	# todo: support blur banana?
	import qshot
	qshot.ROOT
	if not any(['spyderlib-py26' in p for p in sys.path]):
		sys.path.append(qshot.ROOT_EXTERNAL+'/spyderlib-py26')
	#commands = commands or ['from pprint import pprint']
	#try:
	import spyderlib.widgets.internalshell as shell
##	except:
##		parent.dialog('Error', 'spyderlib is not installed')
##		return

	if not hasattr(parent, 'shellWidgetPythonSPYDER'):
		# init shellX
		glob = globals().copy()
		import pprint
		import qshot
		glob['qs'] = parent
		glob['window'] = parent
		def refreshGlobals(*x):
			glob['app'] = glob['qs'].APP
			glob['gui'] = glob['qs'].APP
			glob['page'] = glob['qs'].page()
			glob['data'] = getattr(glob['page'], 'ENTITY_LIST2', None)
			glob['grid'] = getattr(glob['page'], 'pageGrid', None)
			if glob['grid']:
				glob['view'] = glob['page'].pageGrid.VIEW
				glob['viewManager'] = glob['page'].pageGrid.viewManager
			else:
				for k in ('controller', 'view', 'viewManager'):
					glob[k] = None
			glob['subtabs'] = glob['page'].__dict__.get('subtabs')
			glob['noteWidget'] = glob['page'].__dict__.get('note_edit')

			print ("""Welcome to the Qshot shell.
A couple of globals:
qs          {qs}
window      {window}
app         {app}
gui         {gui} (app.gui)
page        {page}
data        <list>
subtabs     {subtabs}
noteWidget  {noteWidget}
controller  {controller}
view        {view}
viewManager {viewManager}
""").format(**glob)
		refreshGlobals()
		glob['refreshGlobals'] = refreshGlobals

		import qshot.icons2 as qicons
		#parent.dockWidget = QtGui.QDockWidget("Python Shell")

		#import qshot.qt.all as q
		window = QtGui.QMainWindow(parent)
		window.resize(600, 500)
		window.setWindowTitle("Qshot Shell")
		window.setWindowIcon(qicons.icons.command_prompt_16.QIcon)

		widget = QtGui.QWidget(window)
		lay = QtGui.QVBoxLayout()
		widget.setLayout(lay)
		window.setCentralWidget(widget)
		widget.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)

		shellWidget = shell.InternalShell(window,
		                                  namespace = glob,
		                                  commands = ['refreshGlobals()'])
		parent.shellWidgetPythonSPYDER = shellWidget
		lay.addWidget(shellWidget)

		butt = QtGui.QPushButton("Refresh Globals")
		butt.clicked.connect(refreshGlobals)
		lay.addWidget(butt)
		#parent.dockWidget.setWidget(parent.pythonShell)

		#dockArea = 2 # http://developer.qt.nokia.com/doc/qt-4.8/qt.html#DockWidgetArea-enum
		#parent.window.addDockWidget(Qt.DockWidgetArea(dockArea), parent.dockWidget)
		window.show()


# trash
def __setHalfSize(window, corner):
	#x,y = QtGui.QCursor().x()
	desktop = QtGui.QApplication.desktop()
	geometry = desktop.screenGeometry(window.gui.widget)
	availableGeometry = desktop.availableGeometry(window.gui.widget)
	window._unMaximisedSize = window.width(), window.height(), window.x(), window.y()

	window.resize(availableGeometry.width()/2, availableGeometry.height())
	if corner=='left':
		window.move(0, 0)
	else:
		window.move(availableGeometry.width()/2, 0)

if __name__=='__main__':
	win = MainWindow.launch(app_id=('x','y'))
##	app = QtGui.QApplication([])
##	butt = WaitButton(None, 'Close')
##	butt.show()
####	dlg = Dialog(text='sdlsdklskdlksldkslkdlskd', wait=10)
####	dlg.show()
####	app.exec_()
