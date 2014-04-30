import os, sys
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qg
from qshot.qt.QtCore import Qt
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
from qshot.qt import QtCore, QtGui
from darkscheme import DarkScheme, applyScheme

MOVE_WINDOW = False
DEFAULT_STYLE = 'Plastique'
import qshot.config
if qshot.config.SCHEME=='motif':
	DEFAULT_STYLE = 'motif'

'''
todo:
stupidity when using ui file directly
gui = qshot.gui.misc.MailWindow(subject='this is lost').launch(subject=shotname, child=True)
'''
class MainWindow(object):
	'''A base class for qt windows that handles a number of common issues.

	   * Showing splash screens
	   * Showing windows inside Maya
	   * Showing windows as children of another window (crappy)
	   * Querying the main tab layout (if any)
	   * And a bunch of small helper methods.
	'''
	splashConfig = (Qt.AlignRight, Qt.white)
	docUrl = 'qshot.qgrid._dependencies.window2' # nooo
	# nooooo:
	windowIcon = 'qgrid' in __file__\
		and r'S:\pipeline\qScripts\qScripts_jj\qscripts\packages\gui\resources\icons\columns.gif' \
	    or 'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/icons/view/famfam--application_view_buttText.png'


	def log(self, *args, **kwargs):
		# empty placeholder
		pass

	def __init__(self, parent=None,
		         splashScreen=None,
		         hideWindowOnClose=False,
		         showWindow=False,
		         delayWindow=False,
		         width=None,
		         height=None,
		         PASS_WINDOW=True,
		         **swallow):
		del(swallow) # so fokkin stupid - whatabout args to gui class, bitch?
		if 'maya' in sys.executable:
			#prinxt 'WINDOW', locals()
			splashScreen = None #
			# maya doing something silly here
##			WINDOW {'PASS_WINDOW': True,
##			        'parent': <qshot.export_gui.ExportWindow object at 0x0000000035055E80>,
##			        'self': <qshot.export_gui.ExportWindow object at 0x0000000035055E80>,
##			        'height': None, 'hideWindowOnClose': False,
##			        'width': None, 'showWindow': False,
##			        'splashScreen': <qt.Qg.QMainWindow object at 0x0000000035073268>,
##			        'delayWindow': False}

		self.splashScreen = splashScreen
		self.childWindows = []
		self.hideWindowOnClose = hideWindowOnClose
		#self.shown = False

		# init the main window
		# this will probably change, in case we want to parent this gui to another gui
		# This is TRICKY SHIT. Sometimes the subclass is a window, somethimes not
		# is window: qgrid
		# Actually, NO. maybe it isnt't - but why are window attrs applied to self?
		if not hasattr(self, 'window'):
			if not isinstance(self, Qg.QMainWindow):
				self.window = Qg.QMainWindow(parent=parent)
			else:
				self.window = self

		#self.window = Qg.QMainWindow(parent=parent)

		if width and height:
			self.window.resize(width, height)
			#if app:
			#	app.processEvents()

		self.window.showEvent = self.showEvent
		#self.window.keyPressEvent = self.keyPressEvent

		# We always want to have a window close event, so set that here. If this is
		# called with childProcess=True, the window is parented to another window.
		# We'll only hide the window then, so it can be restored quickly.
		# This will change, be decrepated, forgotten
		self.window.closeEvent = self.closeEvent
		if not splashScreen and showWindow and not delayWindow:
			# show window as quickly as possible; continue loading afterwards
			self.show()

		self._splash('Init GUI')

##		# init slots that are neeeded BEFORE building gui (usually slots on
##		# self.window connected to signals on any part of the gui)
##		self.initSlots_before()

		# Call the setupUi method. By default, this is in the automatically
		# generated Ui_MainWindow class, but the user may override this in the
		# window's subclass
		#tm = time.time()#_prinxtime('init UI', tm)
		if hasattr(self, 'setupUi'):
			if hasattr(self, 'window') and not isinstance(self, Qg.QWidget):
				self.setupUi(self.window)
			else:
				self.setupUi(self)

####		try:
####			# Call setupUi method in auto generated ui file
####			if PASS_WINDOW: # huh
####				self.setupUi(self.window)
####			else:
####				self.setupUi(self)
####		except AttributeError as err:
####			'''Oops, no setupUi method. Most likely, this gui isn't based on a ui
####			file. Just continue quietly and hope for the best.
####
####			 We cold have had a placeholder setupUi method in this class, but
####			 that will only work if qMainWindow is inherited AFTER Ui_MainWindow.
####			 '''
####			pass
##
##		#tm = _prinxtime('initUI done', tm)
##		self.window.setWindowFlags(QtCore.Qt.FramelessWindowHint)
##		self.window.setWindowFlags(QtCore.Qt.FramelessWindowHint)
##		self.window.setStyleSheet('border: 20px; border-radius 20px;')
##		self.window.setStyleSheet(
##		    r'QMainWindow {background-image: C:\Users\joju\Downloads\Wallpapers-room_com___Surface_Pack_Grey_by_Alexander-GG_1920x1200.jpg"; border: 20px; border-radius 20px;}')
##
##
##		#img = QImage(r"C:\Users\joju\Downloads\Wallpapers-room_com___Surface_Pack_Grey_by_Alexander-GG_1920x1200.jpg")
####		pm = QPixmap.fromImage(img)
####		#if not pm.mask():
####		#if img.hasAlphaBuffer():
####		bm = img.createAlphaMask()
######		else:
######			bm = img.createHeuristicMask()
####		self.window.setMask(pm)
####		#if pm.mask(): splash.setMask(pm.mask())
####		#splash.setPixmap(pm)

##		if MOVE_WINDOW:
##			def mousePressEvent(event):
##				self.window.offset = event.pos()
##
##			def mouseMoveEvent(event):
##				try:
##					x=event.globalX()
##					y=event.globalY()
##					x_w = self.window.offset.x() + 5
##					y_w = self.window.offset.y() + 30
##					self.window.move(x-x_w, y-y_w)
##				except:
##					pass
##
##			self.window.mousePressEvent = mousePressEvent
##			self.window.mouseMoveEvent = mouseMoveEvent

		# Set up signals/slots
		self.initSlots()

		# some standard slots
		if hasattr(self, 'action_showShell'):
			self.action_showShell.triggered.connect(self.internalShell)
##		if hasattr(self, 'action_showPyDoc'):
##			self.action_showPyDoc.triggered.connect(self.pyDoc)

		if showWindow: # balle
			try:
				self.showWindow()
			except:
				self.show()
			#tm = _prinxtime('show window', tm)


#	def keyPressEvent(self, e):
#		if e.key() == Qt.Key_Escape:
#			self.close()

##	def keyPressEvent(self, event):
##		if not getattr(self, '_app_id', ['',''])[1]=='CutListGui': # class hack, not sure we need it
##			super(self.window, self).keyPressEvent(event)
##			return
##
##		keyPress = Qc.QEvent.KeyPress
##		if (event.modifiers() and Qt.ControlModifier):
##			if event.type() == keyPress:
##				if event.key() == Qt.Key_Space:
##					self.play()
##		elif event.type() == keyPress and event.key() == Qt.Key_Space:
##			self.play(selectedOnly=True)
##
##		#self.window.keyPressEvent(event)

	@classmethod
	def launch(self, *args, **kwargs):
		return launch(self, *args, **kwargs)

	def show(self):
		'''Kill the splashScreen and show window.'''
		#self.log(c='q_MainWindow')
		self.setWindowIcon()

		if hasattr(self, 'splashScreen')  and self.splashScreen:
			self.splashScreen.finish(self.window)

		if self.window.isVisible():
			#prinxt ('Window is already visible')
			return

		self.setupUi_after()
		self.initSlots_after()

		self.window.show()
		# self.shown = True  # why>
#		self.showEvent_afterShow()

	def showEvent(self, event):
		'''Called *after* window is shown'''
		pass

#	def showEvent_afterShow(self):
#		pass

	def connect(self, *args, **kwargs):
		#self.log(c='qMainWindow', loc=locals())
		self.window.connect(*args, **kwargs)

	def _splash(self, message):
		'''Updates the splash screen message'''
		pass
##		#self.log(c='qMainWindow', a=message)
##		if self.splashScreen \
##		   and self.splashScreen.__dict__.get('_showMessages') is not False:
##			self.splashScreen.showMessage(message, *self.splashConfig)

##	def setCursor(self, widget=None, busy=False, cursor=None):
##		'''
##		Show a wait cursor.Just a cheap hack to have a wait cursor show for a few seconds.
##
##		:param QWidget widget:
##		   Optional. uSes ``self.window`` by default.
##		'''
##		#self.log(c='q_MainWindow')
##		if isinstance(widget, int):
##			super(self.__c
##		widget = widget or self.window
##		if cursor:
##			widget.setCursor(cursor)
##		elif busy:
##			widget.setCursor(Qt.BusyCursor)
##		else:
##			widget.setCursor(Qt.ArrowCursor)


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
		try:
			# attempt to call setupUi method in auto genrerated ui file
			# really don't know how this will turn out
			super(MainWindow, self).setupUi(*x)
		except:
			pass

	def closeEvent(self, event):
		'''Triggered when main window is closed. If running as child of another
		window or systray, only hides window and ignores close request.'''
		#self.log(c='qMainWindow', a=event)
		# hide window as quickly as possible, in case we're going to save porefe
		# self.window.hide()
		if self.hideWindowOnClose:#hasattr(self, 'windowConfig') and self.windowConfig.get('childProcess') is True:
			#self.log(c='qMainWindow', message='Hide Window')
			event.ignore()
			self.window.hide()

	def getValue(self, widget):
		import qshot.qt.qthelpers as qth
		return qth.getValue(widget)

	def setValue(self, widget, value, blockSignals=False):
		import qshot.qt.qthelpers as qth
		return qth.setValue(widget, value)

	def showSplash(self):
		#self.log(c='qMainWindow')
		self.splashScreen.showMessage(u'Click me to make me go away!', *self.splashConfig)
		self.splashScreen.show()

	def setWindowIcon(self, icon=None):
		icon = icon or self.windowIcon
		if not isinstance(icon, Qg.QIcon):
			icon = Qg.QIcon()
			icon.addPixmap(Qg.QPixmap(self.windowIcon))
		self.window.setWindowIcon(icon)

	def getName(self):
		return getattr(self, 'name', self.__class__.__name__)

	def about(self):
		#self.log(c='qMainWindow')
		self.dialog(self.getName(), self.__doc__)

	def _aboutQt(self):
		#self.log(c='qMainWindow')
		Qg.QMessageBox._aboutQt(self.window)

	def _buildQtMenu(self, parent):
		return QtHelpMenu(parent)

	def textWindow(self, title, text, **kwargs):
		'''Shows a Qscintilla (or just plain QTextBrowser if QScintilla is not
		available, like inside Maya) Textchild window containing a QPlainTextEdit
		widget with passed text. Nah, shows a QQSchintauta editor'''
		#self.log(c='qMainWindow')
		return textWindow(self.window, title, text, **kwargs)

	def textWindow2(self):
		window = TextWindow(self.centralwidget, 'adsd')
		window.show()
		return window

	def dialog(self, *args, **kwargs):
		#self.log(c='qMainWindow')
		return dialog(self, *args, **kwargs)

	def internalShell(self, *args, **kwargs):
		#self.log(c='qMainWindow')
		return internalShell(self, *args, **kwargs)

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

	def setWindowSize(self, defaultWidth=1000, defaultHeight=800, force=False):
		# Read from prefs, if it's been stored previously
		# otherwise, use default (1000x800)
		settings = Qc.QSettings(*self._app_id)
		settings.beginGroup("MainWindow")
		if force:
			size = Qc.QSize(defaultWidth, defaultHeight)
		else:
			size = settings.value("windowSize", Qc.QSize(defaultWidth, defaultHeight))

		pos = settings.value("windowPos", Qc.QPoint(200, 200))
		point = pos.toPoint()
		x, y = point.x(), point.y()

		# make sure window won't end up outside desktop (if user had two monitors
		# in last session, but not now, for example)
		desktop = Qg.QApplication.desktop()
		if x > desktop.width()-100:
			x = 200
		if y > desktop.height()-100:
			y = 200

		try:
			try:
				self.window.resize(size.toSize())
			except:
				self.window.resize(size)
			self.window.move(Qc.QPoint(x, y))
		except Exception as err:
			print 'setWindowSize error', err.__class__.__name__, str(err)
##		except:
##			# This works in standalone Python (on WinXP anyway)
##			self.window.resize(size.toSize())
##			try:
##				self.window.move(pos)
##			except:
##				pass

	def settingsWrite(self): # move to qtlib_window
		settings = Qc.QSettings(*self._app_id)
		settings.beginGroup("MainWindow")
		settings.setValue("windowSize", self.window.size())
		settings.setValue("windowPos", self.window.pos())
		settings.endGroup()
		return settings

	def getSetting(self, what, default=None):
		self.log()
		settings = Qc.QSettings(*self._app_id)
		settings.beginGroup("MainWindow")
		value = settings.value(what, default)
		settings.endGroup()

		return value



def dialog(parent, title, message, okButtonText='OK', buttons=True): # decrepate!
	'''Shows a dialog box.'''
	dialog = Qg.QDialog(parent.window)
	#dialog.setWindowTitle(title)

	verticalLayout = Qg.QVBoxLayout()
	verticalLayout.addWidget(Qg.QLabel(message))

	spacerItem = Qg.QSpacerItem(10, 10, Qg.QSizePolicy.Minimum, Qg.QSizePolicy.Expanding)
	verticalLayout.addItem(spacerItem)

	horizontalLayout = Qg.QHBoxLayout()
	spacerItem = Qg.QSpacerItem(62, 20, Qg.QSizePolicy.Expanding, Qg.QSizePolicy.Minimum)
	horizontalLayout.addItem(spacerItem)

	if buttons:
		pushButton = Qg.QPushButton(okButtonText)
		horizontalLayout.addWidget(pushButton)
		dialog.connect(pushButton, Qc.SIGNAL("clicked()"), dialog.close)

	spacerItem1 = Qg.QSpacerItem(62, 20, Qg.QSizePolicy.Expanding, Qg.QSizePolicy.Minimum)
	horizontalLayout.addItem(spacerItem1)
	verticalLayout.addLayout(horizontalLayout)


##	action_quit = Qg.QAction(dialog)
##	action_quit.setShortcut('esc')
##	dialog.connect(action_quit, Qc.SIGNAL('triggered()'), dialog.close)
##	dialog.addAction(action_quit)

	dialog.setLayout(verticalLayout)
	dialog.show()
	return dialog

class TextWindow(QtGui.QDialog):
	def __init__(self, parent, title='Info', text='', width=800, height=600, font='',
               fontSize=9):
		print 'TextWindow DECREPATED?'
		Qg.QWidget.__init__(self)
		self.centralWidget = QtGui.QWidget(parent)
		self.layout = Qg.QHBoxLayout(self.centralWidget)
		self.textBox = Qg.QTextBrowser()
		if text:
			self.textBox.setText(text)
		if font:
			self.textBox.setStyleSheet('font: %spt "%s";' % (fontSize, font))
		self.layout.addWidget(self.textBox)

		self.setWindowTitle(title)
		self.setMinimumSize(width, height)

		action_quit = Qg.QAction(self.centralWidget)
		action_quit.setShortcut('esc')
		self.connect(action_quit, Qc.SIGNAL('triggered()'), self.close)
		self.centralWidget.addAction(action_quit)


class Dialog(QtGui.QDialog):
	clickedOk = QtCore.pyqtSignal()
	clickedCancel = QtCore.pyqtSignal()

	def __init__(self, parent, title='', text='', font='', fontSize=9,
	             okButtonText='OK', cancelButtonText='Cancel',
	             buttons=True, show=True, width=300, height=200, app_id=None,
	             horizontalLayout = True):
		QtGui.QDialog.__init__(self, parent)
		self._app_id = app_id
		self.title = title

		if horizontalLayout:
			self.layout = Qg.QHBoxLayout(self)
		else:
			self.layout = Qg.QVBoxLayout(self)

		self.textBox = Qg.QTextBrowser()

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

		if buttons:
			pushButton = Qg.QPushButton(okButtonText)
			horizontalLayout.addWidget(pushButton)
			dialog.connect(pushButton, Qc.SIGNAL("clicked()"), dialog.close)

		if show:
			self.show()

	def linkClicked(self, url):
		#PYSIDE print str(url.toString())
		print url

	def addResource(self, url, pixmap):
		self.textBox.addResource(QtGui.QTextBrowser.ImageResource,
		                         QtGui.QUrl(url), pixmap)

	def closeEvent(self, event):
		if self._app_id:
			qsettings = QtCore.QSettings(*self._app_id)
			qsettings.beginGroup('Dialog/'+self.title)
			qsettings.setValue('geometry', self.saveGeometry())
			qsettings.endGroup()
		super(Dialog, self).closeEvent(event)


def textWindow(parent, title, text, width=800, height=600, font='Courier',
               fontSize=9, scintilla=False, modal=True):
	'''Shows a window containing a QTextBrowser.
	If ``scintilla`` is True *and* Qscintilla is available, shows a QScintilla
	editor (derrived from spyderlib).'''
	#app = Qg.QApplication([])
	class TextWindow(Qg.QWidget):
		def __init__(self, text='', font='', fontSize=''):
			Qg.QWidget.__init__(self)
			Layout = Qg.QHBoxLayout(self)
			self.textBox = Qg.QTextBrowser()
			if text:
				self.textBox.setText(text)
			if font:
				self.textBox.setStyleSheet('font: %spt "%s";' % (fontSize, font))
			Layout.addWidget(self.textBox)
			#self.show()

	if scintilla:
		try:
			from scintilla_editor import ScintillaEditor
		except:
			try:
				from qtlib.scintilla_editor import ScintillaEditor
			except:
				scintilla = False

	if text.__class__.__name__ in ('sdict','odict', 'sdict'):
		import pprint
		text = pprint.pformat(text)

	dialog = Qg.QDialog(parent)
	dialog.setWindowTitle(title)
	dialog.setMinimumSize(width, height)
	layout = Qg.QVBoxLayout(dialog)

	if scintilla:
		textEdit = ScintillaEditor(dialog)
		textEdit.setText(text)
	else:
		textEdit = TextWindow(text, font, fontSize)
		#textEdit.setStyleSheet('font: %spt "%s";' % (fontSize, font))
		#textEdit.textBox.setText(text)

	action_quit = Qg.QAction(dialog)
	action_quit.setShortcut('esc')
	dialog.connect(action_quit, Qc.SIGNAL('triggered()'), dialog.close)
	dialog.addAction(action_quit)

	layout.addWidget(textEdit)
	dialog.setModal(True)
	dialog.show()


##class TextWindow(QtGui.QDialog):
##	def __init__(self, parent, title='Info', text='', width=800, height=600, font='',
##               fontSize=9):
##		Qg.QWidget.__init__(self)
##		self.centralWidget = QtGui.QWidget(parent)
##		self.layout = Qg.QHBoxLayout(self.centralWidget)
##		self.textBox = Qg.QTextBrowser()
##		if text:
##			self.textBox.setText(text)
##		if font:
##			self.textBox.setStyleSheet('font: %spt "%s";' % (fontSize, font))
##		self.layout.addWidget(self.textBox)
##
##		self.setWindowTitle(title)
##		self.setMinimumSize(width, height)
##
##		action_quit = Qg.QAction(self.centralWidget)
##		action_quit.setShortcut('esc')
##		self.connect(action_quit, Qc.SIGNAL('triggered()'), self.close)
#		self.centralWidget.addAction(action_quit)


def internalShell(parent, commands=None):
	'''Add a spyderlib internalShell'''
	# todo: Use Maya Scripteditor inside Maya?
	# todo: support blur banana?
	commands = commands or []
	try:
		import spyderlib.widgets.internalshell as shell
	except:
		parent.dialog('Error', 'spyderlib is not installed')
		return

	if hasattr(parent, 'pythonshell'):
		# shell already exists; toggle visibility
		if parent.dockWidget.isVisible():
			parent.dockWidget.hide()
		else:
			parent.dockWidget.show()
	else:
		# init shell
		glob = globals().copy()
		glob['GUI'] = parent

		parent.dockWidget = Qg.QDockWidget("Python Shell")

		parent.pythonshell = shell.InternalShell(
			parent.dockWidget,
			namespace = glob,
			commands = commands)
		parent.dockWidget.setWidget(parent.pythonshell)

		dockArea = 2 # http://developer.qt.nokia.com/doc/qt-4.8/qt.html#DockWidgetArea-enum
		parent.window.addDockWidget(Qt.DockWidgetArea(dockArea), parent.dockWidget)

		icon = Qg.QIcon()
		icon.addPixmap(Qg.QPixmap('S:/pipeline/qScripts/qScripts_current/qscripts/packages/gui/resources'+\
				                     '/icons/command_prompt_16.png'),
				       Qg.QIcon.Normal, Qg.QIcon.Off)
		parent.dockWidget.setWindowIcon(icon)



class QtHelpMenu(Qg.QMenu):#self.log(c='qMainWindow')
	pages = ('Qc.QObject', 'Qg.QWidget', 'Qg.QApplication',
	         'Qg.QAction','Qg.QMenu',  'Qg.QMainWindow',
             '', 'Qg.QAbstractItemModel', 'Qg.QModelIndex',
             'Qg.QTreeView', 'Qg.QHeaderView',
	         '', 'Qg.QItemDelegate',
	         '',
	         'Qg.QCheckBox',
	         'Qg.QRadioButton',
	         'Qg.QLineEdit',
	         'Qg.QSpinBox')
	source = 'qt'

	def __init__(self, parent):
		super(QtHelpMenu, self).__init__(parent)
		#menuBar = menuBar or self.menuBar
		#self = Qg.QMenu(parent)
		self.setTearOffEnabled(True)
		#self.setObjectName('qtMenu')
		self.setTitle('Qt')
		parent.addAction(self.menuAction())

		self.main()

		self.url = 'http://doc.qt.nokia.com/latest/%s.html'
		self.setSource(self.source)

	def helpItem(self, label, thing, shitbang=False):
		action = Qg.QAction(self)
		self.addAction(action)
		action.setText(label)
		action.triggered.connect(lambda x: self.help(thing, shitbang))

	def help(self, what, shitbang):
		import webbrowser
		if shitbang:
			webbrowser.open_new_tab('http://doc.qt.nokia.com/latest/%s' % what)
		else:
			if self.source=='qt':
				what = what.split('.')[-1]
			else:
				what = what.replace('.', '/')
			webbrowser.open_new_tab((self.url % what) + '.html')

	def setBold(self, menuItem, bold):
		font = Qg.QFont()
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)

	def setSource(self, what):
		self.__class__.source = what
		self.action_qt.setChecked(what=='qt')
		self.action_pyside.setChecked(what!='qt')
		if what=='qt':
			self.url = 'http://doc.qt.nokia.com/latest/%s.html'
		else:
			self.url = 'http://www.pyside.org/docs/pyside/PySide/%s.html'


	def main(self):
		self.action_qt = Qg.QAction(self)
		self.action_qt.setText('Qt')
		self.action_qt.triggered.connect(lambda x: self.setSource(x))
		self.action_qt.setCheckable(True)
		self.action_qt.toggled.connect(lambda x: self.setSource('qt'))
		self.addAction(self.action_qt)

		self.action_pyside = Qg.QAction(self)
		self.action_pyside.setText('PySide')
		self.action_pyside.triggered.connect(lambda x: self.setSource(x))
		self.action_pyside.setCheckable(True)
		self.action_pyside.toggled.connect(lambda x: self.setSource('pyside'))
		self.addAction(self.action_pyside)

		self.addSeparator()

		for thing in self.pages:
			if not thing:
				self.addSeparator()
			else:
				self.helpItem(thing, thing)
		self.addSeparator()
		self.helpItem('Model/View Tutorial', 'modelview.html', True)
		self.helpItem('Roles', 'qt.html#ItemDataRole-enum', True)
		self.helpItem('Using Roles', 'modelview.html#2-2-extending-the-read-only-example-with-roles', True)

		self.addSeparator()

		action = Qg.QAction(self)
		self.addAction(action)
		action.setText('About Qt')
		action.triggered.connect(lambda x: Qg.QMessageBox.aboutQt(self))
		self.addAction(action)

class DarkScheme():
	"""Applies a dark color scheme to widget. The scheme is fairy similar to that used in Autodesk Maya.
	baseColor: This is the main background color.
	highlightColor: Typically contrasting the baseColor (e.g. used to highlight current focus)
	spread: Float value indicating the brightness range generated by generateColors
	        (1.5-2.0 seems most reasonable)
	highlight_orange: Use same orange highlight color as Nuke.
	highlight_blue: Use same blue highlight color as Maya. (default True)

	* Adapted from QColorScheme
	  http://code.google.com/p/qcolorscheme/source/browse/trunk/src/QColorScheme/QColorScheme.py

	"""
	_highlight = (103,141,178)
	_text = (200,200,200)

	def __init__(self,
		         baseColor = Qg.QColor(68,68,68),
		         baseColor_light = Qg.QColor(68,68,68),
		         highlightColor=None,
		         spread = 1,
		         highlight_orange = False,
		         highlight_blue = True,
	             style = DEFAULT_STYLE,
	             **kwargs):

##		if highlight_orange:
##			highlightColor = Qg.QColor(247,147,30)
##		elif highlight_blue:
##			highlightColor = Qg.QColor(103,141,178)

		self.style = style
		self.palette = QPalette()
		self.baseColor = baseColor
		#self.baseColor_light = baseColor
		kwargs={}
		self.text           = kwargs.get('text',           self._text)
		self.highlightColor = kwargs.get('highlightColor', self._highlight)
		self.spread = spread
		self.generateScheme()

	def lightness(self, color):
		"""Returns simple averaged lightness of a QColor
		Newer Qt Versions implement this as part of QColor
		Reimplemented for backwards-compatibility
		"""
		hsv = color.toHsv()
		return hsv.valueF()

	def generateScheme(self, apply=True):
		"""Generate color palette
		By default the generated palette is also applied to the whole application
		To override supply the apply=False argument
		"""
		if 'maya' in sys.executable.lower():
			return

		if self.style:
			QApplication.setStyle(self.style)

		BASE_COLOR = self.baseColor
		HIGHLIGHT_COLOR = Qg.QColor(*self.highlightColor)
		BRIGHTNESS_SPREAD = self.spread

		if self.lightness(BASE_COLOR) > 0.5:
			SPREAD = 100/BRIGHTNESS_SPREAD
		else:
			SPREAD = 100*BRIGHTNESS_SPREAD

		if self.lightness(HIGHLIGHT_COLOR)>0.6:
			HIGHLIGHTEDTEXT_COLOR= BASE_COLOR.darker(SPREAD*2)
		else:
			HIGHLIGHTEDTEXT_COLOR= BASE_COLOR.lighter(SPREAD*2)
		SPREAD = 255

		self.palette.setBrush(QPalette.Window, QBrush(BASE_COLOR))

		self.palette.setBrush(QPalette.WindowText, QBrush(BASE_COLOR.lighter(SPREAD)))
		#self.palette.setBrush(QPalette.Foreground, QBrush(self.baseColor_light))
		self.palette.setBrush(QPalette.Base, QBrush(BASE_COLOR))
		self.palette.setBrush(QPalette.AlternateBase, QBrush(BASE_COLOR.darker(SPREAD)))
		self.palette.setBrush(QPalette.ToolTipBase, QBrush(BASE_COLOR))
		self.palette.setBrush(QPalette.ToolTipText, QBrush(BASE_COLOR.lighter(SPREAD)))

		TEXTCOLOR = QBrush(Qg.QColor(*self.text))
		TEXTCOLOR_disabled = QBrush(Qg.QColor(100,100,100))
		#TEXTCOLOR = QBrush(BASE_COLOR.lighter(SPREAD*1.2))

		# textColor (groupBox, checBox cross on Platique,  NOT checkBox, butttons)
		#self.palette.setBrush(QPalette.Text, QBrush(BASE_COLOR.lighter(SPREAD*1.2)))
		self.palette.setBrush(QPalette.Text, TEXTCOLOR)
		self.palette.setBrush(QPalette.ButtonText, TEXTCOLOR)
		self.palette.setBrush(QPalette.WindowText, TEXTCOLOR)


		self.palette.setBrush(QPalette.Text, TEXTCOLOR)
		self.palette.setBrush(QPalette.ButtonText, TEXTCOLOR)
		self.palette.setBrush(QPalette.WindowText, TEXTCOLOR)
		self.palette.setBrush(QPalette.BrightText, QBrush(QColor(240, 240, 240)))
		self.palette.setBrush(QPalette.HighlightedText, QBrush(HIGHLIGHTEDTEXT_COLOR))

		self.palette.setBrush(QPalette.Button, QBrush(BASE_COLOR))
		#self.palette.setBrush(QPalette.ButtonText, QBrush(BASE_COLOR.lighter(SPREAD)))

		self.palette.setBrush(QPalette.Light, QBrush(BASE_COLOR.lighter(SPREAD)))
		self.palette.setBrush(QPalette.Midlight, QBrush(BASE_COLOR.lighter(SPREAD/2)))
		self.palette.setBrush(QPalette.Dark, QBrush(BASE_COLOR.darker(SPREAD)))
		self.palette.setBrush(QPalette.Mid, QBrush(BASE_COLOR))
		self.palette.setBrush(QPalette.Shadow, QBrush(BASE_COLOR.darker(SPREAD*2)))

		self.palette.setBrush(QPalette.Highlight, QBrush(HIGHLIGHT_COLOR))
		#self.palette.setBrush(QPalette.HighlightedText, QBrush(HIGHLIGHTEDTEXT_COLOR))

		self.applyDisabledColors()

		if apply:
			QApplication.setPalette(self.palette)

	def applyDisabledColors(self):

		def setBrush(whats, values):
			brush = Qg.QBrush(Qg.QColor(*values))
			brush.setStyle(Qt.SolidPattern)
			for what in whats:
				self.palette.setBrush(QPalette.Disabled, what, brush)

		setBrush((QPalette.WindowText, QPalette.Dark, QPalette.Text, QPalette.ButtonText),
				 (115, 115, 115))

		# background color of disabled items
		setBrush((QPalette.Button, QPalette.Base, QPalette.Window, QPalette.AlternateBase),
				 (60,60,60))

		palette = self.palette


		setBrush([QPalette.Light], (67, 67, 67))
		setBrush([QPalette.Midlight], (56, 56, 56))
		setBrush([QPalette.Mid], (30, 30, 30))
		setBrush([QPalette.BrightText], (255, 255, 255))
		setBrush([QPalette.ToolTipBase], (255, 255, 220))
		setBrush((QPalette.Shadow, QPalette.ToolTipText), (0, 0, 0))

	def applyViewScheme(self, widget):
		'''Apply dark scheme to View widgets (TreeView etc)'''

		color = 50
		palette = Qg.QPalette()
		brush = Qg.QBrush(Qg.QColor(color,color,color))
		brush.setStyle(Qt.SolidPattern)

		palette.setBrush(Qg.QPalette.Active, Qg.QPalette.Base, brush)
		brush = Qg.QBrush(Qg.QColor(color,color,color))
		brush.setStyle(Qt.SolidPattern)

		palette.setBrush(Qg.QPalette.Inactive, Qg.QPalette.Base, brush)
		brush = Qg.QBrush(Qg.QColor(42, 42, 42))
		brush.setStyle(Qt.SolidPattern)

		palette.setBrush(Qg.QPalette.Disabled, Qg.QPalette.Base, brush)
		widget.setPalette(palette)

		def setBrush(whats, values):
			brush = Qg.QBrush(Qg.QColor(*values))
			brush.setStyle(Qt.SolidPattern)
			for what in whats:
				self.palette.setBrush(QPalette.Active, what, brush)

		setBrush((QPalette.WindowText, QPalette.Dark, QPalette.Text, QPalette.ButtonText),
				 (1, 205, 255))


	def applyStyle(self, target=QApplication):
		"""Apply the color scheme in self.palette
		When called without arguments the whole application will be styled
		If a widget is supplied as argument only this widget will be styled
		"""
		target.setPalette(self.palette)


##def pyDoc(parent, url):
##	'''Open module's documentation with spyderlib PydocBrowser in an external
##	(unparented) window.'''
##	class _PyDocUglyHackShit(Qg.QWidget):
##		def __init__(self, parent=None, url=None):
##			Qg.QWidget.__init__(parent)
##
##			try:
##				import qtlib.spyder as spy
##			except:
##				parent.dialog('Error', 'spyderlib is not installed')
##				return
##
##			parent.pydoc = spy.qPydocBrowser(parent)
##			parent.pydoc.initialize()
##			parent.pydoc.go_to(parent.pydoc.text_to_url(url))
##
##			parent.show()
##	pydocWindow = _PyDocUglyHackShit(parent=parent, url=url)
##	if hasattr(parent, 'childWindows'):
##		parent.childWindows.append(pydocWindow)




def qApplication(app=None):
	"""
	Return QApplication instance. Creates it if it doesn't already exist
	"""
	instance = Qg.QApplication.instance()
	if instance and app and instance is not app:
		raise Exception('instance is not app')
	if not instance:
		return Qg.QApplication(sys.argv)
	return instance



def _showWidget(widget=None, parent=None):
	if hasattr(widget, 'show'):
		widget.show()
	elif hasattr(widget, 'window'):
		widget.window.show()
	elif hasattr(widget, 'widget'):
		widget.widget.show()
	else:
		parent.show()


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
		return sip.wrapinstance(long(mainWindow), Qc.QObject)


def launch(thing, parent=None, app=None, plastique=False, dark=False, show=True,
           child=None, sysexit=True,  *args, **kwargs):
	#prinxt __file__, 'launch', locals()
	if isinstance(thing, Qg.QWidget):
		widget = thing
		class_ = None
	else:
		widget = None
		class_ = thing
	del(thing)


	if 'maya' in sys.executable.lower():
		parent = getMayaWindow()
		widget = class_(parent, *args, **kwargs)
		widget.app = None
		if show:
			_showWidget(widget, parent)
		return widget

	elif 'nuke' in sys.executable.lower():
		app = QtGui.QApplication # create app if doesnt exist, or use instance
		app.dark = True
		parent = QtGui.QApplication.activeWindow()
		widget = class_(parent, *args, **kwargs)
		if show:
			_showWidget(widget, parent)

	else:
		app = qApplication(app) # create app if doesnt exist, or use instance
		app.dark = dark # hack
		app.DARK_SCHEME = dark # hack
		app.setStyle(DEFAULT_STYLE) # jadda jadda, just set it no matter what foer nwo, to get white sceme to work

		if class_ is not None:
			widget = class_(parent, *args, **kwargs)
		#else:

		if dark or plastique:
			app.setStyle(DEFAULT_STYLE)

		if dark:
			widget.colorScheme = applyScheme(widget, dark, style='')

		if show:
			_showWidget(widget, parent)

		# from orig:
		if not child: # how to know if this belongs to a running app instance? query for other app children?
			if sysexit:
				sys.exit(app.exec_())
			else:
				app.exec_()

		return widget # caller class instance

launch.__doc__ = '''\
There are several ways of launching a gui. To load any gui - whether it be an
instance of QMainWindow or any QWidget, you can call launch directly
with the gui class as the first argument, followed by any arguments that
willl be passed to the gui's constructor (__init__) method.

So, instead of the traditional

  app = Qc.Qapplication()
  gui = MyGui(parent=None)
  gui.show()
  sys.exit(app.exec_())

You can do this:

  launch(MyGui, parent=None)

Aditionally, you can add the launch as a classmethod on the gui class:

  MyClass(QWidget):
     def __init__(self, parent):
         super(MyClass, self).__init__(parent)

     @classmethod
     def launch(self, *args, **kwargs):
         return launch(self, *args, **kwargs)

And then just start the gui by calling

  MyGui.launch(parent=None)


Launch automatically figures out if you're running inside Maya, so that any
gui launched inside Maya is parented properly to the main Maya window.
'''


class OnlineHelp(Qc.QObject):
	"""
	Install help buttons and an F1 event filter both of which direct to a web
	url with appropriate anchor points (for context specific help).

	For context sensitive help, the F1 key is linked to the same URL with an
	anchor suffix.  The suffix comes from the active control BoundFieldClass
	property.  This property is set for controls bound by an :class:`InputYoke`.

	:param parent: the parent window to which help applies
	:param url: the URL to direct the user to when help is needed
	:param buttonBox:  optional QDialogButtonBox object to receive the help button
	:param button:  optional button to bind directly to the help URL
	:param contextHelp:  flag to determine whether the F1 key is bound for fields
	    with the BoundFieldClass property (default True)
	"""
	def __init__(self, parent, url=None, buttonBox=None, button=None, contextHelp=True):
		Qc.QObject.__init__(self, parent)
		self.parent = parent
		if url is None:
			url = "{0}_Screen.html".format(parent.objectName())
		self.url = url

		if buttonBox is not None:
			self.add_button(buttonBox)
		else:
			self.button = button
			self.button.clicked[bool].connect(self.global_help)

		if contextHelp:
			self.parent.installEventFilter(self)

	def add_button(self, buttonBox):
		self.button = Qg.QPushButton("Help", self.parent)
		self.button.clicked[bool].connect(self.global_help)
		buttonBox.addButton(self.button, Qg.QDialogButtonBox.HelpRole)

	def global_help(self):
		#from qtalchemy import xplatform
		import webbrowser
		webbrowser.open_new_tab(self.url)

	def eventFilter(self, obj, event):
		if event.type() == Qc.QEvent.KeyPress and event.key() == Qt.Key_F1:
			# iterate from the current focus up the parent chain looking for a
			# qtalchemy yoke bound control with the BoundClassField property.
			prop = None
			focus = Qg.QApplication.focusWidget()
			while focus is not None and focus is not self.parent:
				prop = focus.property("BoundClassField")
				if prop is None:
					focus = focus.parentWidget()
				else:
					break
			if prop is not None:
				self.context_help(prop)

		return Qc.QObject.eventFilter(self, obj, event)

	def context_help(self, anchor):
		# reStructuredText anchors are sanitized rather harshly -- we must do likewise here
		import webbrowser
		if anchor:#QtCore.toString(anchor):
			import re
			anchor = re.sub('[._]', '-', anchor.lower())
			anchored = "{0}#{1}".format(self.url, anchor)
			webbrowser.open_new_tab(anchored)
		else:
			self.global_help()


class _Demo(MainWindow):
	__doc__ = MainWindow.__doc__
	def setupUi(self, parent=None):
		self.PARENT = parent
		assert parent is self.window

		self.centralwidget = Qg.QWidget(parent)
		self.mainLayout = Qg.QVBoxLayout(self.centralwidget)

		self.button1 = self.makeButton('About', self.about)
		self.button2 = self.makeButton('Add menu', self.addMenu)
		self.button3 = self.makeButton('Show QScintilla', self.showScintilla)
		#self.button4 = self.makeButton('Show PyDoc', self.pyDoc)
		self.button5 = self.makeButton('Show Shell', self.internalShell)
		self.button6 = self.makeButton('Show textWindow2', self.textWindow2)
		#def dialog(parent, title, message, okButtonText='OK', buttons=True): # decrepate!

		self.button6 = self.makeButton('Show Dialog',
		                        lambda: Dialog(self.centralwidget, 'Hello', 'blah blah blah', buttons=False))

		self.button_help = self.makeButton('Show Help (F1)', self.internalShell)

		parent.setCentralWidget(self.centralwidget)

		OnlineHelp(self.PARENT, 'https://www.google.com/search?btnG=1&pws=0&q=help', button=self.button_help)


	def addMenu(self):
		self.menuBar = Qg.QMenuBar(self.PARENT)
		self.PARENT.setMenuBar(self.menuBar)
		self._buildQtMenu(self.menuBar)

	def makeButton(self, name, callback=None):
		button = Qg.QPushButton(self.centralwidget)
		button.setText(name)
		if callback:
			button.clicked[bool].connect(callback)
		self.mainLayout.addWidget(button)
		return button

	def showScintilla(self):
		text = open(__file__.replace('.pyc', '.py')).read()
		self.textWindow(__file__, text, scintilla=False)

if __name__=='__main__':
	from qtlib.demos import demo_gui

	class Demo2(MainWindow):
		def __init__(self, parent):
			# must call parent MainWindow class first
			super(Demo2, self).__init__(parent)

			# required. This will be the parent to rest of the gui
			# Make sure you set this as the window's central widget
			self.widget = QtGui.QWidget()

			# MainWindow is not a QMainWindow subclass in itself. The actual
			# Qt window is simply an attribyte on the MainWindow instance
			self.window.setCentralWidget(self.widget)

			# All layouts and widgets, except the main widget and toolbars,
			# are accessible through the gui attribute. This keeps the MainWindow
			# instance nice and clean, woth only custom attributes
			self.gui = demo_gui.Ui_Form()

			# Execute the Qt ui file
			self.gui.setupUi(self.widget)

	launch(Demo2, dark=True, sysexit=False)
	launch(Demo2, sysexit=False)
	launch(_Demo, dark=True)





##if __name__=='__main__':
##    from qtlib.window2 import launch, qApplication
##    import sys
##    app = qApplication()
##    g = QWidget(None)
##    E4ArrowItem(g)
##    launch(g, sysexit=False)
##    launch(QWidget(None), sysexit=False)
##    launch(QWidget(None), sysexit=False)
##    launch(QWidget(None))
