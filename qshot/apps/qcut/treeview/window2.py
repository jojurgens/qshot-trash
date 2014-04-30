import os, sys, time
TM = time.time()
tm = time.time()


def _printTime(what, tm):
	print '%s: %s seconds (%s total)' % (what, round(time.time()-tm, 5), round(time.time()-TM, 5))
	return time.time()

from qshot.qt import QtCore, QtGui

#_printTime('import qt', tm)

# the following import [aths may vary, depending on whether this script
# resides in the qtlib folder or in another package's dependencies folder
##try:
##	import _dependencies.helpers as h
##except:
##	import qtlib.helpers as h

from qshot.lib.dicts import sdict

##try:
##	import core as qtcore
##except:
##	import qtcore

###from qpath import Path
##_printTime('import modules', tm)

def log(text):
	pass


class q_MainWindow(object):
	'''A base class for qt windows that handles a number of common issues.

	   * Showing splash screens
	   * Showing windows inside Maya
	   * Showing windows as children of another window (crappy)
	   * Querying the main tab layout (if any)
	   * And a bunch of small helper methods.
	'''
	#__appname__ =
	_windowName = 'q_MainWindow'
	splashConfig = (QtCore.Qt.AlignRight, QtCore.Qt.white)
	docUrl = 'qtlib.window'

	@classmethod
	def launch(self, *args, **kwargs):
		launch(self, *args, **kwargs)

	def __init__(self, parent=None, app=None, splash=None, childProcess=False,
		         showWindow=True, delayWindow=False, width=None, height=None,
		         PASS_WINDOW=True, **swallow):
		del(swallow)
		log('q_MainWindow.__init__')
		#print locals()
		self.windowConfig = locals().copy()#.pop('self', None)#.pop('windowConfig')
		del(self.windowConfig['self'])

		tm = time.time()
		self.app = self._app = app
		self._parent = parent
		self.splashScreen = splash
		self._pydocWindows = []

		# init the main window
		# this will probably change, in case we want to parent this gui to another gui
		# This is TRICKY SHIT. Sometimes the subclass is a window, somethimes not
		# is window: treeview
		# Actually, NO. maybe it isnt - but why are window attrs applied to self?
		if not hasattr(self, 'window'):
			if not isinstance(self, QtGui.QMainWindow):
				self.window = QtGui.QMainWindow(parent=parent)
			else:
				self.window = self

		#self.window = QtGui.QMainWindow(parent=parent)

		if width and height:
			self.window.resize(width, height)
			#if app:
			#	app.processEvents()

		if not splash and showWindow and not delayWindow:
			# show window as quickly as possible; continue loading afterwards
			self.window.show()

		self._splash('Init GUI')

		# We always want to have a window close event, so set that here. If this is
		# called with childProcess=True, the window is parented to another window.
		# We'll only hide the window then, so it can be restored quickly.
		# This will change, be decrepated, forgotten
		self.window.closeEvent = self.closeEvent

##		# init slots that are neeeded BEFORE building gui (usually slots on
##		# self.window connected to signals on any part of the gui)
##		self.initSlots_before()

		# Call the setupUi method. By default, this is in the automatically
		# generated Ui_MainWindow class, but the user may override this in the
		# window's subclass
		tm = time.time()#_printTime('init UI', tm)

		try:
			# Call setupUi method in auto generated ui file
			if PASS_WINDOW:
				self.setupUi(self.window)
			else:
				self.setupUi(self)
		except AttributeError as err:
			'''Oops, no setupUi method. Most likely, this gui isn't based on a ui
			file. Just continue quietly and hope for the best.

			 We cold have had a placeholder setupUi method in this class, but
			 that will only work if q_MainWindow is inherited AFTER Ui_MainWindow.
			 '''
			pass

		tm = _printTime('initUI done', tm)

		# Set up signals/slots
		self.initSlots()

		# some standard slots
		if hasattr(self, 'action_showShell'):
			self.action_showShell.triggered.connect(self.internalshell)
		if hasattr(self, 'action_showPyDoc'):
			self.action_showPyDoc.triggered.connect(self.pyDoc)

		if showWindow:
			self.showWindow()
			tm = _printTime('show window', tm)


	def showWindow(self):
		'''Kill the splashScreen and show window.'''
		if self.splashScreen:
			self.splashScreen.finish(self.window)
			#self.splashScreen = False
		self.window.show()

	def connect(self, *args, **kwargs):
		self.window.connect(*args, **kwargs)

	def _splash(self, message):
		'''Updates the splash screen message'''
		if self.splashScreen \
		   and self.splashScreen.__dict__.get('_showMessages') is not False:
			self.splashScreen.showMessage(message, *self.splashConfig)

	def getActiveTab(self):
		'''Returns name, index, whatsThis and widget (the Qt object) for active tab.

		This is assuming that the gui has a tabLayout ``mainTabWidget``.

		**Decrepate!**
		'''
		#print 'FileManager.activeTab()'
		tab = self.mainTabWidget.currentWidget()
		index = self.mainTabWidget.currentIndex()
		return sdict(
			index = index,
			widget = tab,
			text = unicode(self.mainTabWidget.tabText(index)),
			whatsThis = tab.whatsThis()
		)

	@property
	def activeTab(self):
		'''Returns the active tab widget.\n

		This is assuming that the gui has a tab named ``mainTabWidget``. It's useful
		for quickly identifying what tab to deal with.

		**Decrepate!**
		'''
		return self.getActiveTab().whatsThis

##	def initSlots_before(self):
##		'''Init slots that are neeed *before* building gui (usually slots on
##		``self.window`` connected to signals on any part of the gui).
##
##		This is just a placeholder; the method must be implemented on the child class.'''
##		pass



	def initSlots(self):
		'''Init slots *after* building gui.

		This is just a placeholder; the method must be implemented on the child class.'''
		pass



##	def setupUi(self, *x):
##		'''Just a placeholder for cases where the child class does not
##		have a setupUi method (ie it isn;t based on a QT Desiner .ui file).
##
##		This is just a placeholder; the method must be implemented on the child class.'''
##		pass


	def dialog(self, title, message, okButtonText='OK'):
		'''Shows a dialog box.'''
		dialog = QtGui.QDialog(self.window)
		dialog.setWindowTitle(title)

		verticalLayout = QtGui.QVBoxLayout()
		verticalLayout.addWidget(QtGui.QLabel(message))

##		spaceButt = QtGui.QPushButton('')
##		spaceButt.setFixedHeight(10)
##		spaceButt.setFlat(True)
##		spaceButt.setDisabled(True)
##		verticalLayout.addWidget(spaceButt)
##		butt.setMaximumSize(QtCore.QSize(60, 60))
##		vbox.addWidget(butt)

		spacerItem = QtGui.QSpacerItem(10, 10, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		verticalLayout.addItem(spacerItem)

		horizontalLayout = QtGui.QHBoxLayout()
		spacerItem = QtGui.QSpacerItem(62, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		horizontalLayout.addItem(spacerItem)
		pushButton = QtGui.QPushButton(okButtonText)
		horizontalLayout.addWidget(pushButton)
		spacerItem1 = QtGui.QSpacerItem(62, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		horizontalLayout.addItem(spacerItem1)
		verticalLayout.addLayout(horizontalLayout)

		self.window.connect(pushButton, QtCore.SIGNAL("clicked()"), dialog.close)
		dialog.setLayout(verticalLayout)
		dialog.show()
		return dialog

	def closeEvent(self, event):
		'''Triggered when main window is closed. If running as child of another
		window or systray, only hides window and ignores close request.'''
		if hasattr(self, 'windowConfig') and self.windowConfig.get('childProcess') is True:
			print 'q_MainWindow.closeEvent(%s)' % event
			event.ignore()
			self.window.hide()

	def show(self):
		self.window.show()

	def about(self):
		self.dialog(self._windowName, self.__doc__)

	def showSplash(self):
		#QtGui.QMessageBox.about(self.window, 'hello, bitch', 'oh yeah')
		self.splashScreen.showMessage(u'Click me to make me go away!', *self.splashConfig)
		self.splashScreen.show()

	def aboutQt(self):
		QtGui.QMessageBox.aboutQt(self.window)

	def buildQtMenu(self):

		self.menuQt = QtGui.QMenu(self.menubar)
		self.menuQt.setTearOffEnabled(True)
		self.menuQt.setObjectName('qtMenu')
		self.menuQt.setTitle('Qt')
		self.menubar.addAction(self.menuQt.menuAction())

		def helpItem(parentMenu, label, url):
			action = QtGui.QAction(self.window)
			parentMenu.addAction(action)
			action.setText(label)
			action.triggered.connect(lambda x: help(url))

		def help(what):
			print what
			url = 'http://doc.qt.nokia.com/latest/%s' % what
			import webbrowser
			webbrowser.open_new_tab(url)

		for thing in ('QAbstractItemModel', 'QModelIndex', 'QTreeView', 'QHeaderView'):
			helpItem(self.menuQt, thing, thing+'.html')
		self.menuQt.addSeparator()
		helpItem(self.menuQt, 'Model/View Tutorial', 'modelview.html')
		helpItem(self.menuQt, 'Roles', 'qt.html#ItemDataRole-enum')
		helpItem(self.menuQt, 'Using Roles', 'modelview.html#2-2-extending-the-read-only-example-with-roles')

		self.menuQt.addSeparator()
		helpItem(self.menuQt, 'About Qt', self.aboutQt)
		helpItem(self.menuQt, 'About '+self._windowName, self.about)


##	# print columnwidth while they're being set (debug only)
##	def onColumnResized(idx, old, new):
##		print idx, old, new


	def setCursor(self, widget=None, busy=False, cursor=None):
		'''
		Show a wait cursor.Just a cheap hack to have a wait cursor show for a few seconds.

		:param object widget:
		   Use this if you're too lazy to check properly for the processs having
		   finished. Cursor will show for given number of seconds, then revert to default.

		if ``cursor`` isn't passed, just sets the standard arrow cursor.::

		  self.window.setCursor(QtCore.Qt.BusyCursor)
		  RvThread().setCursor(3, self.window())
		  # Do something. The cursor will change back to default after three seconds
		'''
		#endcursor = cursor or QtCore.Qt.WaitCursor
		widget = widget or self.window
		if cursor:
			widget.setCursor(cursor)
		elif busy:
			widget.setCursor(QtCore.Qt.BusyCursor)
		else:
			widget.setCursor(QtCore.Qt.ArrowCursor)

	def printValues(self):
		'''Prints name and value of most form field found in gui.'''
		for k in sorted(self.__dict__.keys()):
			v = self[k]
			if isinstance(v, QtGui.QLineEdit):
				print k.ljust(25, '.')+v.text()
			elif isinstance(v, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
				print k.ljust(25, '.') + str(v.value())
			if isinstance(v, QtGui.QComboBox):
				print k.ljust(25, '.') + str(v.currentText())
			if isinstance(v, QtGui.QRadioButton):
				print k.ljust(25, '.') + str(v.isChecked())

	def textWindow(self, title, text, **kwargs):
		'''Shows a Qscintilla (or just plain QTextBrowser if QScintilla is not
		available, like inside Maya) Textchild window containing a QPlainTextEdit
		widget with passed text. Nah, shows a QQSchintauta editor'''
		return qtcore.textWindow(self.window, title, text, **kwargs)


##	def qscintilla(self, title, text, width=800, height=600, font='Courier', fontSize=9):
##		self.textWindow(title, text, width, height, font, fontSize, scintilla=True)

	def internalshell(self, commands=None):
		'''Add a spyderlib internalshell'''
		commands = commands or []
		try:
			import spyderlib.widgets.internalshell as shell
		except:
			self.dialog('Error', 'spyderlib is not installed')
			return

		if hasattr(self, 'pythonshell'):
			# shell already exists; toggle visibility
			if self.dockWidget.isVisible():
				self.dockWidget.hide()
			else:
				self.dockWidget.show()
		else:
			# init shell
			glob = globals().copy()
			glob['GUI'] = self

			self.dockWidget = QtGui.QDockWidget("Python Shell")

			self.pythonshell = shell.InternalShell(
				self.dockWidget,
				namespace = glob,
				commands = commands)
			self.dockWidget.setWidget(self.pythonshell)

			dockArea = 2 # http://developer.qt.nokia.com/doc/qt-4.8/qt.html#DockWidgetArea-enum
			self.window.addDockWidget(QtCore.Qt.DockWidgetArea(dockArea), self.dockWidget)

			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap('S:/pipeline/qScripts/qScripts_current/qscripts/packages/gui/resources'+\
						                 '/icons/command_prompt_16.png'),
						   QtGui.QIcon.Normal, QtGui.QIcon.Off)
			self.dockWidget.setWindowIcon(icon)


	def pyDoc(self):
		'''Open module's documentation with spyderlib PydocBrowser in an external
		(unparented) window.'''
		class _PyDocUglyHackShit(QtGui.QWidget):
			def __init__(self, parent=None, url=None):
				QtGui.QWidget.__init__(self)

				try:
					import qtlib.spyder as spy
				except:
					parent.dialog('Error', 'spyderlib is not installed')
					return

				self.pydoc = spy.qPydocBrowser(self)
				self.pydoc.initialize()
				self.pydoc.go_to(self.pydoc.text_to_url(url))

				self.show()
		self._pydocWindows.append(_PyDocUglyHackShit(parent=self, url=self.__module_path__))




##class SuckFucker(QtGui.QWidget):
##	def __init__(self, parent=None):
##		QtGui.QWidget.__init__(self)
##		self.setWindowTitle("Arguments")
##		Layout = QtGui.QHBoxLayout(self)
##		# Create a Layout Object, attached to the Window.
##		self.textBox = QtGui.QLineEdit()
##		# Create a Line-Editor / Text-Box.
##		Layout.addWidget(self.textBox)
##		# Add it to the HBox Layout.
##		Label = QtGui.QLabel()
##		Layout.addWidget(Label)
##		self.textBox.connect(self.textBox, QtCore.SIGNAL("textChanged(QString)"),\
##		             Label, QtCore.SLOT("setText(QString)"))
##
##		# Connect the required signal and slot.
##		self.show()




##class SillyWindow(QtGui.QMainWindow):
##	windowList = []
##
##	def __init__(self, parent=None):
##		QtGui.QMainWindow.__init__(self)
##		import qshot.qt.uic
##		qshot.qt.uic.loadUi(r'S:\scripts\jjScripts_beta\qbrain\gui\qt_ui\tests\qApps.ui')
##
##	def addwindow(self, animal):
##		win = MainWindow(animal)
##		windowList.append(win)


def run(class_, app=None,
        showSplash=False, splashImage='', splashMessage=True,
        childProcess=False, showWindow=True, run_here=False, **kwargs):
	global gui
	if not app:
		import sys
		app = QtGui.QApplication(sys.argv)
		run_here = True

	if showSplash:
		splashImage = splashImage and splashImage or \
			os.path.dirname(os.path.dirname(__file__))+'/resources/file-box3.png'
		pixmap = QtGui.QPixmap(splashImage)
		splash = QtGui.QSplashScreen(pixmap)#, QtCore.Qt.WindowStaysOnTopHint
		splash.setMask(pixmap.mask()) # this is usefull if the splashscreen is  not a regular ractangle...
		splash.show()
		splash.raise_()
		splash._showMessages = splashMessage
		if splashMessage:
			splash.showMessage(u'Starting...', *class_.splashConfig) #!

		# make sure Qt really display the splash screen
		app.processEvents()
	else:
		splash = None

	# start the main app window
	gui = class_(app=app, splash=splash, childProcess=childProcess, **kwargs)#, showWindow=showWindow
	#COCK = gui
	#globalApp['gui'] = gui
	if run_here:
		sys.exit(app.exec_())
	return gui

def getMayaWindow():
	# PySide
	import pymel.all as p
	import maya.OpenMayaUI as apiUI

	if p.mel.getApplicationVersionAsFloat() >= 2014:
		# pyside
		import shiboken
		ptr = apiUI.MQtUtil.mainWindow()
		if ptr is not None:
			return shiboken.wrapInstance(long(ptr), QtGui.QMainWindow)
	else:
		# pyqt
		import sip
		mainWindow = apiUI.MQtUtil.mainWindow()
		return sip.wrapinstance(long(mainWindow), QtCore.QObject)


def launch(class_, parent=None, app=None, plastique=True, dark=False, show=True,
           run=None, sys_exit=True,
           *args, **kwargs):
	if 'maya' in sys.executable.lower():
##		import maya.cmds as m
##		if int(m.about(v=1)[:4]) < 2014:
##			def mayaWindow():
##				import maya.OpenMayaUI as mui
##				import sip
##				mainWindow = mui.MQtUtil.mainWindow()
##				return sip.wrapinstance(long(mainWindow), QtCore.QObject)
##		else:

		parent = getMayaWindow()
		gui = class_(parent, *args, **kwargs)
		gui.app = None
		return gui
	else:
		if run is not False:
			# gui will close immediately if run is False. Used when profiling.
			run = app is None and parent is None

		if not app and not parent:
			app = QtGui.QApplication(sys.argv)

		if plastique and app:
			app.setStyle('Plastique')

		app.dark = False
		if dark and app:
			app.dark = True

		gui = class_(parent, *args, **kwargs)
		gui.app = app
		#window.renameShots()

		if dark and app:
			import qshot.qt.darkscheme as darksch
			darksch.applyScheme(gui.window)
##			import darkPalette
##			drk = darkPalette.DarkPalette()
##			drk.apply(app)
##			try:
##				drk.applyWindowPalette(gui.window)
##			except:
##				print 'DarkPalette faaaail'

		if show:
			gui.show()

		if run:
			if sys_exit:
				# if not, script continues running. Like when opening multiple guis
				sys.exit(app.exec_())
			else:
				app.exec_()

def qApplication():
	"""
	Return QApplication instance. Creates it if it doesn't already exist
	"""
	app = QApplication.instance()
	if not app:
		app = QApplication([])
	return app