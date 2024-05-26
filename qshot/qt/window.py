# pyright: reportAttributeAccessIssue=false
# pyright: reportRedeclaration=false
# pyright: reportAssignmentType=false

from __future__ import division
from qshot.qsix import basestring
import datetime as dt
import warnings

import qshot
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt import set_windows_app_id
from qshot.qt.widgets import dialogs
import qshot.qt.qtwidgets2 as qtw
from qshot.qsix import unicode
from qshot.lib import qdebug
from qshot import loggers

if qshot._NAVIGATION_HELPER:
	# Shortcuts to various usages of these classes - only the main ones
	from qshot.gui.main import QshotWindow
	from qshot.apps.taskstatus.gui import StatusWindow
	from qshot.apps.qproject.dialog import MegaProjectDialog
	from qshot.entities.project.form.create_project_form import CreateProjectDialog
	from qshot.apps.qclock.gui.activity_panel.gui import ActivityDialog
	from qshot.apps.qclock.gui.create_activity_panel.gui import ActivityDialog

_SLEEP_BETWEEN_CLOSE_EVENTS = False
_REUSE_EXISTING_WINDOWS = True #'dev' not in __file__
_PREFSLOG = loggers.getLogger('qshot.SETTINGS.qt_window')


def _cast(cls, obj):
	# type: (...) -> FunkyWindow
	return obj

class FunkyCore(qtw.Base):
	_windowIcon = ''

	def __init__(
		    self,
		    parent = None, # type # QtGui.QWidget | None
		    app = None, # type: qshot.core.app.Application | qshot.core.app22022.CoreApp
		    windowId = None, # type: tuple | list | str | None
		    icon = None, # type # QtGui.QIcon | basestring
		    buildWindow = False,
		    centered = False,
		    hideOnClose = False,
		    showWindow = False,
		    processGroupId = '',
		    autoSaveSettings = False,
		    autoRestoreSettings = False,
		    defaultSize = None, # type: tuple[int] | list[int] | None
		    defaultPosition = None, # type: tuple[int] | list[int] | None
			**kwargs
	   ):

		"""
		Constructor for the FunkyCore class.

		:param parent: The parent widget of the window.
		:param app: A ``qshot.core.app.Application`` instance (optional).
		:param windowId: An identifier used when saving preferences.
		:param icon: The path to the window icon.
		:param buildWindow: If True, build the window upon creation.
		:param centered: If True, center the window on the screen.
		:param hideOnClose: If True, hide the window instead of closing it.
		:param showWindow: If True, show the window upon creation.
		:param processGroupId: A unique identifier used for grouping multiple instances of the same window in the Windows TaskBar.
		:param autoSaveSettings: If True, automatically save window settings.
		:param autoRestoreSettings: If True, automatically restore window settings.
		"""
		self._super.__init__(self, parent)

		qtw.Base.__init__(self, **kwargs)
		if isinstance(self, QtGui.QMainWindow) and not windowId:
			qshot._BREAKPOINT
		self.app = app
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		self.things = {'popupThing': None}
		self._windowChildren = []

		if isinstance(windowId, basestring):
			self._windowId = (qshot.__id2__, windowId) # type: tuple[str, str]
		elif windowId:
			assert isinstance(windowId, (tuple, list)) and len(windowId)==2
			self._windowId = windowId # type: tuple[str, str]
		elif autoRestoreSettings or autoSaveSettings:
			raise Exception('Must pass windowId when autoRestoreSettings or autoSaveSettings are True')
		else:
			self._windowId = None

		if not self.objectName() and self._windowId:
			self.setObjectName(self._windowId[1]) # type: ignore

		if processGroupId:
			# Group windows separately in Windows Taskbar, instead of under one Python icon.
			set_windows_app_id(processGroupId)

		self._windowOptions = {
			'autoSaveSettings': autoSaveSettings,
			'autoRestoreSettings': autoRestoreSettings,
			'hideOnClose': hideOnClose,
			'defaultSize': defaultSize,
			'defaultPosition': defaultPosition
		}
		self._hideOnClose = hideOnClose
		self._hotkeyActions = []

		self._things = {
		    'popupWidget': None,
		}
		"""
		if isinstance(self, QtGui.QDialog):
			self._qtBaseClass = QtGui.QDialog
		elif isinstance(self, QtGui.QMainWindow):
			self._qtBaseClass = QtGui.QMainWindow
		elif isinstance(self, QtGui.QWidget):
			self._qtBaseClass = QtGui.QMainWindow
		else:
			raise TypeError('Who am I')
		"""

		if icon:
			if not isinstance(icon, QtGui.QIcon):
				icon = QtGui.QIcon(icon)
				icon.addPixmap(QtGui.QPixmap(icon))
			self.setWindowIcon(icon)

		if buildWindow:
			self.buildWindow()

		if windowId and autoRestoreSettings:
			self.restoreWindowSettings()

		if centered:
			self.centerOnScreen()

		if showWindow:
			self.show()

	def buildWindow(self):
		"""Builds the window. This should be overridden in a subclass."""
		pass

	@classmethod
	def launch(self,
               parent=None, # type: QtGui.QWidget | None
               qapp=None, # type: QtGui.QApplication | None
               plastique=False, dark=False, show=True,
               child=None, sysexit=True, exec_=True, *args, **kwargs):
		"""
		Creates a new QApplication or uses the one that is already running,
		then shows the window. Additional argunents are passed on to the window class'
		constructor.
		"""
		kwargs.update({k: v for k, v in locals().copy().items()
					   if k not in ('self', 'args', 'kwargs')})
		from qshot.qt.launch import launch
		return launch(self, *args, **kwargs)

	if qshot._NAVIGATION_HELPER:
		def _SHOW_HIDE_CLOSE_WINDOW________________________________(self): self

	def beforeShow(self):
		pass

	def afterShow(self):
		pass

	def show(self, force=True):
		'''
		Kills any splashScreen and shows window. If `force` (default), also
		calls `raise_() and `showNormal()` on the window.
		'''
		self = _cast(FunkyWindow, self)
		if self.isVisible():
			self.showNormal()
			self.raise_()
			return

		self.beforeShow()

		# If any splashscreen exists, it's time to get rid of it
		splashScreens = [w for w in QtGui.QApplication.topLevelWidgets()
						 if isinstance(w, QtGui.QSplashScreen)]
		if splashScreens:
			splashScreens[0].hide()
			splashScreens[0].deleteLater()

		self.showNormal()
		self._shown = True
		self.afterShow()

		# Return self, so that we can call `win = MyWindow().show()` in one line
		return self

	def showEvent(self, *args, **kwargs):
		'''Called *after* window is shown'''
		self = _cast(FunkyWindow, self)
		self._super.showEvent(self, *args, **kwargs)
		self.afterShown.emit(self)

	def _closeChildren(self):
		for win in self._windowChildren:
			if not qshot.qt.isdeleted(win):
				_PREFSLOG.debug('[shutdown]: %s close child: %s' % (self.__class__.__name__, win))
				try:
					win.close(force=True)
				except TypeError:
					win.close()
				win.deleteLater()

	def closeEvent(self, event):
		# type: (QtCore.QEvent) -> None
		import time
		self = _cast(FunkyWindow, self)
		_PREFSLOG.debug('[shutdown]: %s closeEvent' % self.__class__.__name__)

		if self._windowChildren:
			if self._windowOptions['hideOnClose']:
				def recursiveHide(childWindow):
					if hasattr(childWindow, '_windowChildren'):
						for subChild in childWindow._windowChildren:
							if subChild.isVisible() and not qshot.qt.isdeleted(subChild):
								recursiveHide(subChild)
					if hasattr(childWindow, 'saveWindowSettings'):
						childWindow.saveWindowSettings()
					childWindow.hide()
					if _SLEEP_BETWEEN_CLOSE_EVENTS:
						QtGui.QApplication.processEvents()
						time.sleep(0.2)
				recursiveHide(self)
			else:
				# Close any child windows first, in order to trigger any close events,
				# like saving preferences - plus it looks ugly if the child windows
				# remain visible after parent window has disappeared
				self._closeChildren()
				if _SLEEP_BETWEEN_CLOSE_EVENTS:
					QtGui.QApplication.processEvents()
					time.sleep(0.2)

		if self.isMaximized():
			# Save the unmaximized size.
			self.hide()
			self.showNormal()

		#  If `hideOnClose` is True, hides the window and ignores the event.
		if self._windowOptions['hideOnClose']:
			self.hide()
			event.ignore()
		else:
			event.accept()

		if self._windowOptions['autoSaveSettings']:
			self.saveWindowSettings()

	def _closeChildren(self):
		for win in self._windowChildren:
			if not qshot.qt.isdeleted(win):
				if getattr(win, '_windowOptions', {}).get('hideOnClose'):
					self._windowOptions['hideOnClose'] = False
					win.close()
				win.deleteLater()

	def toggleMaximize(self, restorePosition=True):
		"""
		Toggles the window between maximized and normal size. If
		``restorePosition`` is True (default), restores the window's
		position and size before maximizing.
		"""
		self = _cast(FunkyWindow, self)
		if self.isMaximized():
			self.showNormal()
		else:
			self.showMaximized()

	def centerOnScreen (self):
		'''Centers the window on the screen.'''
		# http://bashelton.com/2009/06/pyqt-center-on-screen
		# works by taking the desktop's current resolution and
		# dividing it by 2 to get half of the viewport. Next, it takes half of the
		# window size (including the border) and subtracts that from the viewport
		# half. This provides an origin for the upper-left corner of the window to be
		# located such that the window itself is fully 'centered'.
		self = _cast(FunkyWindow, self)

		resolution = QtGui.QDesktopWidget().screenGeometry()
		self.move(
			(resolution.width() // 2) - (self.frameSize().width() // 2),
			(resolution.height() // 2) - (self.frameSize().height() // 2)
		)

	def moveToMouse(self, offsetX=0, offsetY=20, centered=True):
		self = _cast(FunkyWindow, self)
		#self.centerOnScreen()
		#point = self.mapFromGlobal(QtGui.QCursor.pos())
		point = QtGui.QCursor.pos()
		if centered:
			x = point.x() - (self.width() // 2) + offsetX
		else:
			x = point.x() + offsetX
		y = point.y() + offsetY
		self.move(x, y)

	if qshot._NAVIGATION_HELPER:
		def _SETTINGS______________________________________________(self): self

	def settings(self):
		# type: () -> dict
		"""Get all QSettings data translated to a nice Python dict"""
		settings = {}
		qsettings = QtCore.QSettings(*self._windowId) # type: ignore
		for k in qsettings.allKeys():
			value = qsettings.value(k)
			if value=='false':
				value = False
			if value=='true':
				value = True
			settings[k] = value
		return settings

	def saveWindowSettings(self): # type: () -> QtCore.QSettings | None
		self = _cast(FunkyWindow, self)
		if not self._windowId:
			return
		_PREFSLOG.debug('[shutdown]: FunkyCore.saveWindowSettings()')
		qsettings = QtCore.QSettings(*self._windowId)
		if not self._windowId:
			qshot.RAISE_HELL('Window %s has no windowId - cannot save settings')
		if not self.objectName():
			qshot.RAISE_HELL('Window %s has no objectName - cannot save settings')

##		qsettings.beginGroup(self.objectName())
		geometry = self.geometry()
##		qsettings.setValue("size", (geometry.width(), geometry.height()))
##		qsettings.setValue("pos", (geometry.x(), geometry.y()))
##		qsettings.setValue("POOOOO", 'anal21')
##		qsettings.endGroup()

		qsettings.setValue(self.objectName(), {
			'size': (geometry.width(), geometry.height()),
			'pos':  (geometry.x(), geometry.y()),
			'saved': dt.datetime.now()
		})
		qsettings.value(self.objectName())
		return qsettings
	"""
	print(self.objectName(), qsettings.value('size'), qsettings.value('pos'), qsettings.value('POOOOO'))
	qsettings.allKeys()
	qsettings.value('PISSEBALL')
	"""

##	def resizeEvent(self, e):
##		super(FunkyCore, self).resizeEvent(e)

	def restoreWindowSettings(self):
		self = _cast(FunkyWindow, self)

		if not self._windowId:
			qshot.RAISE_HELL('Window %s has no windowId - cannot restore settings')
			return None, None
		if not self.objectName():
			qshot.RAISE_HELL('Window %s has no objectName - cannot restore settings')
			return None, None

		qsettings = QtCore.QSettings(*self._windowId)
##		qsettings.beginGroup(self.objectName())
##
##		size = qsettings.value('size') # or self._windowOptions['defaultSize']
##		pos = qsettings.value('pos')   # or self._windowOptions['defaultPosition']
##		qsettings.endGroup()

		windowSettings = qsettings.value(self.objectName(), {})
		size = windowSettings.get('size')
		pos = windowSettings.get('pos')

		if size:
			size = list(map(int, size)) # huh
			self.resize(*size)  # Restore window size

		if pos:
			pos = list(map(int, pos)) # huh
			self.move(*pos)  # Restore window position
			geometry = self.geometry()  # Get the current geometry after moving
			availableGeometry = QtGui.QApplication.desktop().availableGeometry()  # Get available screen geometry
			adjustPos = False

			# Adjust if the window is off-screen (or almost off-screen) vertically
			if geometry.top() > availableGeometry.bottom() - 200:
				pos[1] = availableGeometry.bottom() - 200  # move window up a little
				adjustPos = True
			elif geometry.top() < availableGeometry.top():
				pos[1] = 0  # Adjust position to top of the screen
				adjustPos = True

			# Check if the window is off-screen horizontally
			if geometry.right() < availableGeometry.left() + 200:
				pos[0] = 100  # Move whole window so that left side is on left edge of monitor
				adjustPos = True
			elif geometry.left() > availableGeometry.right() - 200:
				pos[0] = availableGeometry.right() - 400  # Adjust position so more of window is visble on the right
				adjustPos = True
			if adjustPos:
				self.move(*pos)  # Apply the adjusted position
		return size, pos


	# -------------------------------------------------------------------------
	# methods moved from core.gui
	if qshot._NAVIGATION_HELPER:
		def _DIALOGS_______________________________________________(self): self

	_showWindowQuestion = lambda slf, *x, **xx: slf.showQuestion(*x, **xx)

	def showQuestion(
		    self,
		    text = '',
		    title = 'Confirm',
		    informativeText = '',
		    detailedText = '',
		    defaultButton = None, # type: ignore # (QtGui.QMessageBox button or string)
		    buttons = None, # type: ignore # (QtGui.QMessageBox button or string)
		    moveToCursor = True,
		    moveToWidget = None, # type QtGui.QWidget
		    returnBool = True,
		    exec_ = True
		):
		""" ::
		Shows a question QMessageBox.

		    --------------------------------------
		   | title                                |
		   |--------------------------------------|
		   |   text                               |
		   |                                      |
		   |   detailedText                       |
		   |                                      |
		   |   button detailedText-button button  |
		   |                                      |
		   |   -------------------------------    |
		   |  |      detailedText box         |   |
		   |  |                               |   |
		   |   -------------------------------    |
		   |                                      |
		    --------------------------------------

		* Returns QMessageBox if ``returnBool`` and ``exec_`` are False.
		* Returns True or False if ``returnBool`` and ``exec_`` are True.
		* Returns button role if ``returnBool`` is False and ``exec_`` is True.
		* Type hinting be damned.
		"""
		args = qdebug.locals_to_dict(locals(), exclude=[None, ''])
		return dialogs.showQuestion(parent=self, **args)

	def showMessagebox(
		    self,
		    level = 'info',
		    title = '',
		    text = '',
		    infomativeText = '',
		    detailedText = '',
		    showDetailedText = True,
		    detailedTextFont = '', # type: str | QtCore.QFont
		    defaultButton = None, # type: QtGui.QMessageBox.StandardButton | str | None
		    buttons = None,
		    moveToCursor = False,
		    moveToWidget = False,
		    exec_ = True
		):
		args = qdebug.locals_to_dict(locals(), exclude=[None, ''])
		dialogs.showMessageBox(self, **args)

	def showInfo(self, message, title=''):
		self.showMessagebox('info', title, message)

	def showWarning(self, message, title=''):
		self.showMessagebox('warn', title, message)

	def showError(self, message, title='', raise_exception=False, report_exception=True):
		if isinstance(message, Exception):
			if not title:
				self.showMessagebox(
                    'critical', message.__class__.__name__, unicode(message)
                )
			else:
				self.showMessagebox('critical', title, repr(message))
		else:
			self.showMessagebox('critical', title, message)

		if isinstance(message, Exception):
			if raise_exception:
				self.app.raise_exception(message)
			elif report_exception:
				self.app.report_exception()
		else:
			if raise_exception:
				raise Exception(message)
			elif report_exception:
				if message and title and len(title)>len(message):
					# damnit - stupid backw compatibility
					message = title

	def showTraceback(self, exception, raise_exception=False, width=700, height=360):
		"""
		Show a big and scary dialog to the user displaying a complete traceback
		and the exception text. Then re-raise the actual exception.
		"""
		self = _cast(FunkyWindow, self)

		# todo: Show a slightly more friendly gui, with traceback text hidden by default.
		stack = qdebug.format_traceback(exception)

		if 'stacktrace_window' not in self.things:
			from qshot.lib.qdebug.widgets import showTracebackDialog
			dlg = showTracebackDialog(
                self, exception, raise_exception, width=width, height=height
            )
			self.things['stacktrace_window'] = dlg

		dlg = self.things['stacktrace_window']
		dlg.update(exception.__class__.__name__, unicode(exception), '\n'.join(stack)) # type: ignore
		dlg.show() # type: ignore

		self.app.raise_exception(exception)

	def hidePopup(self):
		import qshot.qt.gpl.message as pop
		try:
			parent = self.gui.top_navBar_scrollAreaWidgetContents
			pop.hidePopup(parent)
		except:
			pass
		pop.hidePopup(self)

	def showPopup(
        self, message='', timeout=4000, parent=None,
            underMouse=False, aboveMouse=False, point=None,
            centered=True, centeredTop=False, centeredBottom=False,
            closable=False, undoable=False, undo_callback=None
            ):
		import qshot.qt.gpl.message as pop
		if not message:
			pop.hidePopup(self)
			return

		if not parent:
			try:
				parent = self.gui.top_navBar_scrollAreaWidgetContents
			except:
				parent = self
		args = qdebug.locals_to_dict(locals(), exclude=[None, 'pop', 'parent'])
		return pop.showPopup(parent, **args)

	if qshot._NAVIGATION_HELPER:
		def _MISC__________________________________________________(self): pass

	def setBusyCursor(self, restore=1000, widget=None):
		"""Set the cursor to BusyCursor on App's window. Optionally run a timer
		that restores to ArrowCursor after given amount of time (in milliseconds),
		in case something fails in the calling code, so that the cursor is never
		restored there"""
		assert isinstance(restore, int)
		from qshot.qt import QtGui, QtCore, Qt
		if widget is None:
			widget = self
		widget = widget # type: QtGui.QMainWindow

		widget.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		if restore:
			if not isinstance(restore, int):
				raise TypeError('restore argument must be int')
			if restore < 10:
				print('Application.setBusyCursor(): Maybe you should try milliseconds')
			QtCore.QTimer.singleShot(restore,
                                     lambda: widget.setCursor(Qt.ArrowCursor))

	def setArrowCursor(self, widget=None):
		if widget is None:
			widget = self
			if widget is None:
				return
		widget = widget # type: QtGui.QMainWindow
		widget.setCursor(Qt.ArrowCursor)

	def applyDarkScheme(self, *args, **kwargs):
		"""
		Apply dark stylesheet and palette. For Qshot's main window, this is done by
		_init_qt.show_splashscreen().

		Note that you should do this  as early in the application's life cycle as
		possible - preferably *before* building the gui. Doing it after a lot of
		widgets have been created may be significantly slower.
		"""
		import qshot, qshot.qt.style
		qshot.RAISE_HELL('applyDarkScheme')
		qshot.qt.style.applyStyle()

	if qshot._NAVIGATION_HELPER:
		def _DEBUG_________________________________________________(self): pass

	def showShell(self):
		'''Add a spyderlib internalShell'''
		if 'shell' not in self.things:
			import qshot.qt.widgets.shells as shells
			window, shell = shells.spyder_shell(self, app=self.app, window=self)
			self.things['shell'] = window
		self.things['shell'].show()

	def showScriptEditor(self):
		# Add a Shotgun Console widget
		if 'scripteditor' not in self.things:
			import qshot.qt.widgets.shells as shells
			wdg = shells.qshot_scripteditor(self, app=self.app, window=self)
			self.things['scripteditor'] = wdg
		self.things['scripteditor'].show()
		return self.things['scripteditor'].show()

	def showIPython(self):
		if 'ipython' not in self.things:
			import qshot.qt.widgets.shells as shells
			wdg = shells.ipython(self, app=self.app, window=self)
			# HACK - namespace doesnt alway show on first instance
			wdg.stop()
			wdg.deleteLater()
			wdg2 = shells.ipython(parent=self, app=self.app, window=self)
			def killed():
				self.things.pop('ipython')
			wdg2.killed.connect(killed)
			self.things['ipython'] = wdg2
		return self.things['ipython'].show()

	def vlcWidget(self, parent=None, destroyPrevious=True):
		if not hasattr(self, '_vlc_widget'):
			self._vlc_widget = None
		parent = self
		if destroyPrevious:
			import qshot.qt.mediaviewer.vlc.gui as vlcgui
			widget = vlcgui.PlayerWidget(parent, self.app)
			return widget
		elif not self._vlc_widget:
			import qshot.qt.mediaviewer.vlc.gui as vlcgui
			self.__class__._vlc_widget = vlcgui.PlayerWidget(parent, self.app)
		return self._vlc_widget

	def _setWidgetStylesheet(self, name, widget, *args, **kwargs):
		# This was meant to be centralized method for settingstylesheets,k so
		# that one can easily replacve with other styles. Very stupid idea.
		# All calls to this method are being deprecated
		import weakref
		if qshot._GUI_STYLE == 'light':
			import qshot.qt.style.stylesheet.light_stylesheet as stylesheet
		else:
			import qshot.qt.style.stylesheet.dark_stylesheet as stylesheet

		# This is too much: Register the widget so that we can dynamically change the stylesheet.
		# Im sure we should use a global stylesheet for this and just reapply it
		# Deal with later - keeping this as a reminder
		styled = self.app.registry.styled_widgets
		styled.setdefault(name, {})
		if str(widget) not in styled[name]:
			styled[name][str(widget)] = [weakref.proxy(widget), None]

		if name in ('greyButton', 'greyButton2', 'blueButton'):
			style = stylesheet.BUTTON_CSS[name]
		else:
			style = getattr(stylesheet, name, None)

		if not style:
			warnings.warn('No stylesheet named %s exists' % name)
		else:
			if callable(style):
				style = style(*args, **kwargs)
			widget.setStyleSheet(style)
		self.app.registry.styled_widgets[name][str(widget)][1] = style
		return style


class FunkyWindow(FunkyCore, QtGui.QMainWindow): # type: ignore
	_super = QtGui.QMainWindow
	afterShown = QtCore.Signal(object)
	afterClosed = QtCore.Signal(object)
	"""
	def __init__(
		    self,
		    parent = None, # type # QtGui.QWidget | None
		    app = None, # type: qshot.core.app.Application | qshot.core.app22022.CoreApp
		    windowId = None, # type: tuple | list | basestring | None
		    icon = None, # type # QtGui.QIcon | basestring
		    buildWindow = False,
		    centered = False,
		    hideOnClose = False,
		    showWindow = False,
		    processGroupId = '',
		    autoSaveSettings = False,
		    autoRestoreSettings = False,
		    defaultSize = None, # type: tuple[int] | list[int] | None
		    defaultPosition = None, # type: tuple[int] | list[int] | None
			**kwargs
	   ):
		# This is just for syntax completion when calling instancing FunkyWindow
		kwargs.update({k: v for k, v in locals().copy().items() if k not in ('self', 'args', 'kwargs')})
		FunkyCore.__init__(self, **kwargs)
	"""

class FunkyDialog(FunkyCore, QtGui.QDialog): # type: ignore
	_super = QtGui.QDialog
	afterShown = QtCore.Signal(object)
	afterClosed = QtCore.Signal(object)

	## def accept(self):
	## 	if self._windowId:
	## 		self.saveWindowSettings()
	## 	super(FunkyDialog, self).accept()

	# Do we actually want to save prefs when dialog is rejected?
	##def reject(self):
	##	if self._windowId:
	##		self.saveWindowSettings()
	##	super(FunkyDialog, self).reject()

def _demo():
	from qshot.qt.QtGui import QPushButton, QVBoxLayout, QHBoxLayout, QLabel

	import qshot.qt.settings as qtsettings
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	if qtsettings.PY2_DUMP_ON_QUIT:
		qtsettings.connectAboutToQuit('qshot', qtsettings.dump_py2_settings)
	elif qtsettings.OVERRIDE_QSETTINGS:
		qtsettings.patchQSettings(autoSave=True)

	class DemoWindow(FunkyDialog):

		def buildWindow(self):

			self.foo_action = QtGui.QAction(self)
			self.foo_action.setShortcut(QtGui.QKeySequence('M'))
			self.foo_action.triggered.connect(self.moveToMouse)
			self.addAction(self.foo_action)

			main_layout = QVBoxLayout()
			self.setLayout(main_layout)

			main_layout.addWidget(QLabel('Press M to move window to mouse cursor'))

			# Center on Screen button
			center_btn = QPushButton('Center on Screen', self)
			center_btn.clicked.connect(self.centerOnScreen)
			main_layout.addWidget(center_btn)

			# Save Position buttons
			savePosLayout = QHBoxLayout()
			for i in range(1, 5):
				butt = QPushButton('Save Position %i' % i, self)
				butt.clicked[bool].connect(lambda x, idx=i: self.savePos(idx))
				savePosLayout.addWidget(butt)
			main_layout.addLayout(savePosLayout)

			# Save Size buttons
			setSizeLayout = QHBoxLayout()
			for i in range(1, 5):
				butt = QPushButton('Set Position %i' % i, self)
				butt.clicked[bool].connect(lambda x, idx=i: self.setPos(idx))
				setSizeLayout.addWidget(butt)
			main_layout.addLayout(setSizeLayout)

			# Close button
			close_btn = QPushButton('Close', self)
			close_btn.setStyleSheet("background-color: red; color: white;")
			close_btn.clicked.connect(self.close)
			main_layout.addWidget(close_btn)

			self.setLayout(main_layout)
			self.setWindowTitle('Qt Layout Example')
			self.show()

		def savePos(self, idx):
			qsettings = QtCore.QSettings(*self._windowId)
			qsettings.setValue('pos-%i' % idx, self.pos())

		def setPos(self, idx):
			qsettings = QtCore.QSettings(*self._windowId)
			pos = qsettings.value('pos-%i' % idx)
			self.move(pos)

	window = DemoWindow(
		windowId = ('qshot','demos'),
		objectName = 'qt.window.DEMO',
		windowTitle = 'Funky Window Demo',
		autoSaveSettings = True,
		autoRestoreSettings = True,
		buildWindow=True,
		showWindow=True
	)
	window.show()
	qapp.exec_()

if __name__=='__main__':
	_demo()
	#win = FunkyWindow.launch(
	#	windowId=('qshot','demos'),
	#	windowTitle = 'Funky Window Demo',
	#	autoSaveSettings = True,
	#	autoRestoreSettings = True,
	#	buildWindow=True, showWindow=True
	#)
