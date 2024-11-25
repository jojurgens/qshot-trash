
"""
Qshot's ``qt`` module wraps PyQt and PySide, to minimize
incompatibilities between the two. By default, it will select PyQt4 when
running in standalone Python 2. When running in Python 3, Maya, Rv or
Nuke/Hiero, in which case PySide or PySide2 will be preferred.

The PySide/PyQt compatibility is dirty and hacky - and is *not* a proper
package like ``Qt.py``. Its only purpose is to allow running Qshot with
PyQt5 or PySide without having to make any changes to the code. We'll
replace this with a mpore proper package once PyQt4/Python 2 support has
been removed. BIUt thi solution has worked for 10+ years, so I\m not in a
hurry. This is done by merging the contents of QtWidgets and QtGui into
one module.

* PyQt4 is the only officially supported Qt binding.
* PySide is not supported.
* PySide2 and PyQt5 mostly works
* PySide6 and PyQt6 are not supported yet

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

# QT 6 CRASH FUCK:
# CRASH FUCK:
"""
      GridLoader._loadProgressively Separate thumbnail load                                                                                                  - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:242
                               _fnd FIND Version, [['shot_id','is',[59173L,59174L,59175L,59176L,59178L,59180L,, None, None                                   - qshot.api.find                                - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\find.py:156
      GridLoader._loadProgressively Delayed load tasks - set entity.tasks='deferred_load'                                                                    - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:256
      GridLoader._loadProgressively Fill grid                                                                                                                - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:280
      GridLoader._loadProgressively Fill grid DONE - 14 rows: 0.004 sec                                                                                      - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:286
      GridLoader._loadProgressively Do tasks                                                                                                                 - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:320
             DisplayData.updateRows Update 14 rows                                                                                                           - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
      GridLoader._loadProgressively Do assets                                                                                                                - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:331
             DisplayData.updateRows Update 0 rows                                                                                                            - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
             DisplayData.updateRows Update 14 rows                                                                                                           - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
      GridLoader._loadProgressively _loadProgressively Sequence (caller: reloadPageGrid.load >)                                                              - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:219
                          get_stuff Sequence {'operator': 'all', 'conditions': [['project_id', 'is', 1476L]]}                                                - qshot.gui.readers.readers                     - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\readers\readers.py:30
                               _fnd FIND Sequence, {op:'all',cond: [['project_id','is',1476L]]}, None, None                                                  - qshot.api.find                                - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\find.py:156
                               _fnd FIND CustomColumn, None, [['sequence_id','is',[5057L,5076L,5077L,5053L,5054L,5001L,50, None                              - qshot.api.find                                - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\find.py:156
      GridLoader._loadProgressively Delayed load tasks - set entity.tasks='deferred_load'                                                                    - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:256
      GridLoader._loadProgressively Fill grid                                                                                                                - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:280
      GridLoader._loadProgressively Fill grid DONE - 191 rows: 0.015 sec                                                                                     - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:286
      GridLoader._loadProgressively Do tasks                                                                                                                 - qshot.gui.LOAD.loadprog                       - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\pages\entity_grid_load.py:320
             DisplayData.updateRows Update 191 rows                                                                                                          - qshot.gui.LOAD.DisplayData                    - C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid\qgrid3\data.py:295
 Page.afterGridSelectionChangedSlot _after_grid_selection_changed_DATA start

"""

__all__ = [
	'BlockAppSignals', 'NoCrashThread',
	'PainterSaveRestore', 'Qt', 'QtCore', 'QtGui', 'QtWidgets',
	'getWindowParent', 'isValid', 'isdeleted', 'loadUi', 'mayaWindow',
	'setStrictObjectName', 'setPasteBuffer', 'set_windows_app_id', 'sipboken',
	'QT_VERSION', '_PYQT4', '_PYQT5', '_QT5'
]

import os as _os, sys as _sys

import _qshot_bootstrap
import qshot as _qshot
from qshot import loggers as _loggers
from _init_qt import (
	QT_VERSION,
	_QT5, _QT6, FUCK_QT6,
	_PYQT, _PYQT4, _PYQT5, _PYQT6,
	_PYSIDE2, _PYSIDE6,
	QT_VERSIONDATA as __versiondata__,
	QT_VERSION_STR as __version__
) # type: ignore
_ENABLE_WEBVIEW = not _QT6
from qshot.qsix import long

_LOG = _loggers.getLogger(__name__)

# -----------------------------------------------------------------------------
if not _qshot_bootstrap.NO_QT:
	from . import QtGui
	from . import QtCore
	QtWidgets = QtGui # type: ignore
	Qt = QtCore.Qt    # type: ignore
##else:
##	print('No Qt for you!')
##	QtGui = QtCore = QtWidgets = Qt = object   # type: ignore


def _import_qtest():
	if QT_VERSION=='PySide2':
		from PySide2.QtTest import QTest
	elif QT_VERSION=='PyQt5':
		# Fails in Python 3.7.9
		from PyQt5.QtTest import QTest
	elif QT_VERSION=='PySide6':
		from PySide6.QtTest import QTest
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
	if force or _qshot.USERNAME == 'jo.jurgens':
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
			print('BlockAppSignals enter: QApp already blocked')
			#raise RuntimeError('Already blocked')
		self.qapp.blockSignals(True)
		BlockAppSignals._state = True
		_LOG.nag('Block app signals')


	def __exit__(self, *args):
		if not BlockAppSignals._state:
			if _qshot.DEBUGMODE:
				print('BlockAppSignals exit: _state already set to %s' % BlockAppSignals._state)
		if not self.qapp.signalsBlocked():
			if _qshot.DEBUGMODE:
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
	if hasattr(widget, '_dummy'): # _init_qt._SplashScreenDummy
		return False
	if not isinstance(widget, (QtCore.QObject, QtGui.QWidget, QtCore.QModelIndex)):
		import qshot
		qshot.RAISE_HELL('%s not an instance of QObject or QWidget' % widget)
	if _PYQT4 or _PYQT5:
		return sipboken().isdeleted(widget)
	else:
		return not sipboken().isValid(widget)
isValid = isdeleted

def loadUi(path, parent):
	if isinstance(path, QtGui.QWidget) or not isinstance(parent, QtGui.QWidget):
		raise TypeError('First argument is path, second is parent widget')
	_LOG.debug("loadUi('%s')" % path)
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
		import hou # type: ignore
		window = hou.qt.mainWindow()

	elif _qshot_bootstrap._IS_MAYA:
		import maya.OpenMayaUI as apiUI # type: ignore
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

	if name in _OBJECTNAMES and _qshot.DEBUGMODE:
		# Potentially bad, since we can't save and reapply prefs correctly
		# unless objectName is unique
		if _qshot.DEBUGMODE and not _qshot.debug._ignoreDuplicateObjectName(name):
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

if not _qshot_bootstrap.NO_QT:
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

from fnmatch import fnmatch
_DISPLAYED_WARNINGS = {}

def _patch_qt_logging():
	# FixMe: This modifies default Qt behaviour. Do we want that in Maya etc?
	if not QtGui.QApplication.instance():
		return

	SKIP = [
		'*known incorrect sRGB profile*',
		'Attempting to set * which already has a layout'
	]
	def installMessageHandler():
		"""Qt logging - so that we can set breakpoints on Qt warnings"""
		def messageHandler(mode, context, message):
			mode = int(mode) # qt5
			if message.startswith('QLayout: Attempting to add QLayout'):
				return
			if mode == 4:
				mode = 'Info'
			elif mode == 1:
				mode = 'Warning'
			elif mode == 2:
				mode = 'Critical'
			elif mode == 3:
				mode = 'Fatal'
			else:
				mode = 'Debug'
			if mode=='Warning':
				if context:
					key = (message, context.file, context.line) # qt5
				else:
					key = '%s: %s' % (mode, message) # qt4
				if 'QPainter::end: Painter ended with' in message:
					print(message)
				if key in _DISPLAYED_WARNINGS:
					_DISPLAYED_WARNINGS[key] += 1
					return
				else:
					_DISPLAYED_WARNINGS[key] = 1

			if _qshot.DEBUGMODE or _qshot.EXECUTABLE != 'python':
				if not any ([fnmatch(message, x) for x in SKIP]):
					if context: # qt5
						print(
							"QT {md}: {msg} ({file}:{line}, {line})"
							.format(md=mode, msg=message, file=context.file, line=context.line)
						)
					else:
						print("QT: {md}: {msg}".format(md=mode, msg=message))

		if hasattr(QtCore, 'qInstallMessageHandler'):
			QtCore.qInstallMessageHandler(messageHandler)

		elif hasattr(QtCore, 'qInstallMsgHandler') and 'dev' in __file__.lower():
			QtCore.qInstallMsgHandler(
				lambda level, message: messageHandler(level, None, message)
			)

	try:
		installMessageHandler()

		def _showAllWarning(*args):
			if _DISPLAYED_WARNINGS and _qshot.DEBUGMODE:
				print(
					'\nSwallowed %i different types of warnings while app was running:'
					  % len(_DISPLAYED_WARNINGS)
				)
				for w in sorted(_DISPLAYED_WARNINGS):
					if hasattr(QtCore, 'qInstallMessageHandler'):
						message, filepath, linenum = w
						count = _DISPLAYED_WARNINGS[w]
						print(
							'   {count:>4} warnings: {message} ({filepath}, {linenum})'
							.format(**locals())
						)
					else:
						print(
							'   {count:>4} warnings: {text}'
							.format(count=_DISPLAYED_WARNINGS[w], text=w[2:])
						)
				print('\n')

			from _qshot_bootstrap import VerboseSysPath
			print('\n'.join(VerboseSysPath._changes))

		QtGui.QApplication.instance().aboutToQuit.connect(_showAllWarning)
	except:
		pass


class QWebViewPlaceHolder(QtGui.QWidget):
	def __init__(self, *args, **kwargs):
		super(QWebViewPlaceHolder, self).__init__(*args, **kwargs)
		self.layout = QtGui.QVBoxLayout(self)

		self.text_browser = QtGui.QTextBrowser(self)
		self.text_browser.hide()

		self.button = QtGui.QPushButton(self)
		self.button.hide()
		self.button.clicked.connect(self.open_url)

		self.layout.addWidget(self.text_browser)
		self.layout.addWidget(self.button)

		self.url = ""

	def setHtml(self, html, **swallow):
		self.text_browser.setHtml(html)
		self.text_browser.show()
		self.button.hide()

	def setUrl(self, url):
		url = url.toString()
		self.url = url
		self.button.setText(url)
		self.button.show()
		self.text_browser.hide()

	def open_url(self):
		import webbrowser
		if self.url:
			webbrowser.open(self.url)
__QWebViewPlaceHolder = QWebViewPlaceHolder

if __name__=='__main__':
	_globs = []
	for k in sorted(globals()):
		if not k.startswith('_'):
			_globs.append(k)
	#print(_globs)
