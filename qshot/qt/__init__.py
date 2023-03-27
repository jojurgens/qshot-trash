
"""
Qshot's ``qt`` module wraps PyQt and PySide, to minimize incompatibilities
between the two. By default, it will select PyQt4 - except when running
inside Maya, Rv or Nuke/Hiero, in which case PySide or PySide2 will be
preferred.

The PySide/PyQt compatibility is dirty and hacky - and is *not* a proper
library like ``Qt.py``. Its only purpose is to allow running Qshot with
PyQt5 or PySide without having to make any changes to the code. This is
done by merging the contents of QtWidgets and QtGui into one module.

* PyQt4 is the only officially supported Qt binding.
* PySide probably works, but should be avoided.
* PySide2 pretty much works, but is less stable than PyQt4 with Python2
* PyQt5 will be supported once QShot is ported to Python 3

   >>> import _qshot_bootstrap
   >>> import qshot.qt
   >>> qshot.qt.__version__
   'PyQt4 4.11.4 (Qt 4.8.7)'

You can change the default, as long as you do it *before* importing any part of Qshot: ::

   >>> _init_qt.QT_VERSION = 'PySide2'
   >>> # or...
   >>> _os.environ['QSHOT_QT_VERSION'] = 'PySide2'
   ...
   >>> import qshot.qt
   >>> import qshot.qt
   >>> qshot.qt.__version__
   'PySide2 5.9.0a1.dev1528389443 (Qt 5.9.6)' # or something like that


To load ui files, qshot provides a wrapper function that uses the appropiate
PySide or PyQt equivalent (``QtUiTools.QUiLoader`` for PySide, ``uic`` for PyQt). ::

   >>> import qshot.qt
   >>> qshot.qt.loadUi('myUi.ui', parentWidget)

The same goes for finding the main Maya window: ::

   from qshot.qt import mayaWindow
   mayaWindow()
   # Result: <PySide.QtGui.QMainWindow object at 0x000000001FB53548> #

When importing PyQt4, Qshot automatically sets ``sip.api`` to version 2.

"""
from __future__ import absolute_import
__all__ = ['BlockAppSignals', 'NoCrashThread',
           'PainterSaveRestore', 'Qt', 'QtCore', 'QtGui', 'QtWidgets',
           'getWindowParent', 'isValid', 'isdeleted', 'loadUi', 'mayaWindow',
           'setStrictObjectName', 'setPasteBuffer', 'set_windows_app_id', 'sipboken',
           'QT_VERSION', '_PYQT4', '_PYQT5', '_PYSIDE1', '_QT5']

import os as _os, sys as _sys

import qshot as _qshot
from qshot import loggers as _loggers
import _qshot_bootstrap
from _init_qt import (QT_VERSION, _PYQT4, _PYQT5,
                      _PYSIDE1, _PYSIDE2, _PYSIDE, _QT5)
from qshot.qsix import long
_LOG = _loggers.getLogger('qshot.qt')

# -----------------------------------------------------------------------------

def _choose_qt_version():
	if QT_VERSION == 'PyQt4':
		try:
			import sip
			for thing in ('QDate', 'QDateTime', 'QString', 'QTextStream',
				          'QTime', 'QUrl', 'QVariant'):
				sip.setapi(thing, 2)
		except:
			# Let's just asume this has already been done - Qt will fail soon enough otherwise
			pass

	if QT_VERSION.startswith('PySide'):
		if QT_VERSION=='PySide':
			import PySide as _binding
			__versiondata__ = {'binding_version': _binding.__version__,
			                   'qt_version': _binding.QtCore.__version__}
		else:
			import PySide2 as _binding
			from PySide2 import QtCore # type: ignore
			__versiondata__ = {'binding_version': _binding.__version__,
			                   'qt_version': QtCore.__version__}
	else:
		if QT_VERSION=='PyQt5':
			import PyQt5 as _binding
			from PyQt5 import QtCore # type: ignore
		else:
			import PyQt4 as _binding
			from PyQt4 import QtCore # type: ignore

		__versiondata__ = {'binding_version': QtCore.PYQT_VERSION_STR,
			               'qt_version': QtCore.QT_VERSION_STR}

	__versiondata__.update({'binding': QT_VERSION,
		                    'binding_path': _os.path.dirname(_binding.__file__)})

	__version__ = '{binding} {binding_version} (Qt {qt_version})'.format(**__versiondata__)
	return __versiondata__, __version__
__versiondata__, __version__ = _choose_qt_version()

from . import QtGui
from . import QtCore
QtWidgets = QtGui # type: ignore
Qt = QtCore.Qt    # type: ignore

def _patch_qsettings():
	from . import qsettingshack
	if qsettingshack.ENABLED:
		QtCore._QSettings_original = QtCore.QSettings
		QtCore.QSettings = qsettingshack.QSettingsHack

def _import_qtest():
	if QT_VERSION=='PySide':
		from PySide.QtTest import QTest
	elif QT_VERSION=='PySide2':
		from PySide2.QtTest import QTest
	elif QT_VERSION=='PyQt5':
		from PyQt5.QtTest import QTest
	else:
		from PyQt4.QtTest import QTest
	return QTest

# -----------------------------------------------------------------------------

def set_windows_app_id(name):
	"""
	Group windows separately in Windows Taskbar, instead of under one Python icon.

	http://stackoverflow.com/questions/1551605/how-to-set-applications-taskbar-icon-in-windows-7

	In Windows 7, the taskbar is not for "Application Windows" per se, it's for
	"Application User Models". For example, if you have several different
	instances of your application running, and each instance has its own icon,
	then they will all be grouped under a single taskbar icon. Windows uses
	various heuristics to decide whether different instances should be grouped
	or not, and in this case it decided that everything hosted by Pythonw.exe
	should be grouped under the icon for Pythonw.exe.

	The correct solution is for Pythonw.exe to tell Windows that it is merely
	hosting other applications. Perhaps a future release of Python will do this.
	Alternatively, you can add a registry key to tell Windows that Pythonw.exe
	is just a host rather than an application in its own right. See MSDN
	documentation for AppUserModelIDs.

	Alternatively, you can use a Windows call from Python, to explicitly tell
	Windows what the correct AppUserModelID is for this process: ::

	    import ctypes
		myappid = 'mycompany.myproduct.subproduct.version' # arbitrary string
		ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
	"""
	if _os.name=='nt':
		_LOG.debug(name)
		try:
			import ctypes
			ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(name)
		except:
			pass

def setPasteBuffer(command, force=False):
	if force or _qshot.USERNAME in ('jo','jo.jurgens'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command)

class QApplicationContext():
	"""
	If no ``QApplication`` instance exists, constructs a new one and calls ``exec_()``
	on it. If ``exit`` is True, wraps it in ``sys.exit()``. Does nothing if a
	``QApplication`` already does exist. ::

        with QApplicationContext():
            mainWidget = QtGui.QWidget()
            layout = QtGui.QVBoxLayout(mainWidget)
            widget = QtGui.QPushButton('hello')
            layout.addWidget(widget)
            mainWidget.show()
	"""
	def __init__(self, exit=True):
		self.exit = exit

	def __enter__(self):
		self.qapp = QtGui.QApplication.instance()
		if self.qapp is None:
			self.qapp = QtGui.QApplication(_sys.argv)
			self.exec_ = True
		else:
			self.exec_ = False

	def __exit__(self, *args):
		if self.exec_:
			if self.exit:
				_sys.exit(self.qapp.exec_())
			else:
				self.qapp.exec_()

class BlockAppSignals():
	_state = False
	def __init__(self, caller=''):
		self.qapp = QtGui.QApplication.instance()
		self.caller = caller

	def __enter__(self):
		if BlockAppSignals._state:
			print('BlockAppSignals enter: _state already set to %s' % BlockAppSignals._state)
		if self.qapp.signalsBlocked():
			print('BlockAppSignalss enter: QApp already blocked')
			#raise RuntimeError('Already blocked')
		self.qapp.blockSignals(True)
		BlockAppSignals._state = True
		_LOG.nag('Block app signals')


	def __exit__(self, *args):
		if not BlockAppSignals._state:
			print('BlockAppSignals exit: _state already set to %s' % BlockAppSignals._state)
		if not self.qapp.signalsBlocked():
			print('BlockAppSignals exit: Signals not blocked %s')

		self.qapp.blockSignals(False)
		BlockAppSignals._state = False
		_LOG.nag('Unlock app signals')

class PainterSaveRestore():
	_state = False
	def __init__(self, painter):
		self.painter = painter

	def __enter__(self):
		if PainterSaveRestore._state:
			_LOG.warn('Painter already saved')
		PainterSaveRestore._state = True
		self.painter.save()

	def __exit__(self, *args):
		if not PainterSaveRestore._state:
			_LOG.warn('Painter already restored')
		PainterSaveRestore._state = False
		self.painter.restore()

def sipboken():
	"""Import sip, shiboken or shiboken2, depending on which Qt binding is being used."""
	if QT_VERSION.startswith('PySide'):
		if QT_VERSION =='PySide':
			try:
				import PySide.shiboken as module
			except ImportError:
				import shiboken as module
		elif QT_VERSION=='PySide2':
			try:
				import shiboken2 as module
			except ImportError:
				from PySide2 import shiboken2  as module
	else:
		import sip as module
	return module

def isdeleted(widget):
	if '_SplashScreenDummy' in str(widget):
		return None
	if not isinstance(widget, (QtCore.QObject, QtGui.QWidget, QtCore.QModelIndex)):
		import qshot
		qshot.RAISE_HELL('%s not an instance of QObject or QWidget' % widget)
	if _PYQT4 or _PYQT5:
		return sipboken().isdeleted(widget)
	else:
		return not sipboken().isValid(widget)
isValid = isdeleted

def loadUi(path, parent):
	if _PYSIDE2:
		from PySide2 import QtUiTools
		loader = QtUiTools.QUiLoader()
		uifile = QtCore.QFile(path)
		uifile.open(QtCore.QFile.ReadOnly)
		return loader.load(uifile, parent)
	else:
		import logging # ok
		import PyQt4.uic as uic
		currentLevel = uic.properties.logger.level
		uic.properties.logger.setLevel(logging.WARNING)
		uic.uiparser.logger.setLevel(logging.WARNING)
		widget = uic.loadUi(path, parent)
		uic.properties.logger.setLevel(currentLevel)
		uic.uiparser.logger.setLevel(currentLevel)

		#_qshot.loggers.getLogger('BANANA BOOGIE').debug("loadUi('%s'" % path)
		_LOG.debug("loadUi('%s')" % path)
		return widget

def getMainWindow():
	"""
	Figures out the default parent widget for a widget or window. If gui is
	running inside Maya, Nuke, Rv etc, the parent will be the main application
	window. When running standalone, the default parent is ``None``."""
	window = None # type: QtGui.QMainWindow|None
	if _qshot_bootstrap._IS_RV:
		try:
			import rv.qtutils
			window = rv.qtutils.sessionWindow()
		except ImportError:
			# Probably running standalone in rv/bin/py-interp.exe
			pass

	elif _qshot_bootstrap._IS_NUKE:
		window = QtGui.QApplication.activeWindow()

	elif _qshot_bootstrap._IS_HOUDINI:
		import hou
		window = hou.qt.mainWindow()

	elif _qshot_bootstrap._IS_MAYA:
		import maya.OpenMayaUI as apiUI
		import shiboken2 as shiboken
		ptr = apiUI.MQtUtil.mainWindow()
		if ptr is not None:
			window = shiboken.wrapInstance(long(ptr), QtGui.QMainWindow)
	return window

mayaWindow = getMainWindow
getWindowParent = getMainWindow

_OBJECTNAMES = []

_OBJECTNAMES = []
def setStrictObjectName(widget, name):
	"""
	A custom objectName setter that ensures we don't have any duplicate
	objectnames anywhere.
	"""
	if not name:
		_qshot.RAISE_HELL('objectName2018 missing')
	if name in _OBJECTNAMES:
		print("Duplicate objectName: '%s'" % name)
	_OBJECTNAMES.append(name)

	if not _qshot.DEBUGMODE:
		widget.objectName2018 = name
	if hasattr(widget, 'setObjectName'):
		widget.setObjectName(name)
	else:
		# Set as property on none-Qt class
		widget.objectName2018 = name
	return name

# We load thumbnails in a separate thread, which speeds up grid scrolling a lot.
# But this requires emitting model.dataChanged(), which will crash
# PyQt5 5.6/5.6.2 with Python 2.7.13/Anaconda 4.3.0 on Windows, so it is disabled
## PIXMAP_THREAD = QT_VERSION.lower() != 'pyqt5'

class NoCrashThread(QtCore.QThread):
	progress = QtCore.Signal(int, int, str)
	done = QtCore.Signal(dict)

	def start(self, secretArgument=None):
		##if 'maya' in _sys.executable:
		##	raise Exception('No threading in Maya: %s' % self.__class__.__name__)
		super(NoCrashThread, self).start()

	def startOrRun(self, checkSqlite=False):
		self.start()

		from qshot.qt import QtCore

def installMessageHandler():
	"""Qt logging - so that we can set breakpoints on Qt warnings"""
	def messy(mode, context, message):
		if message.startswith('QLayout: Attempting to add QLayout'):
			return
		if mode == QtCore.QtInfoMsg:
			mode = 'Info'
		elif mode == QtCore.QtWarningMsg:
			mode = 'Warning'
		elif mode == QtCore.QtCoreriticalMsg:
			mode = 'critical'
		elif mode == QtCore.QtFatalMsg:
			mode = 'fatal'
		else:
			mode = 'Debug'
		print("QT: %s: %s (%s:%d, %s)" % (mode, message, context.file,
										  context.line, context.file))

	if hasattr(QtCore, 'qInstallMessageHandler'):
		try:
			print('qshot.qt.installMessageHandler()')
			QtCore.qInstallMessageHandler(messy)
			print('qshot.qt.installMessageHandler() done')
		except Exception as err:
			print('qshot.qt.installMessageHandler() failed: %s' % repr(err))


if __name__=='__main__':
	_globs = []
	for k in sorted(globals()):
		if not k.startswith('_'):
			_globs.append(k)
	#print(_globs)
