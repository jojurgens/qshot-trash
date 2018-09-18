"""
Qshot's ``qt`` module wraps PyQt and PySide, to minimize incompatibilities
between the two. By default, it will select PyQt4 - except when running inside
Maya, Rv or Nuke/Hiero, in which case PySide or PySide2 will be preferred.

   >>> from qshot.qt import QtGui
   >>> QtGui.PYSIDE
   False
   >>> QtGui.__file__
   'C:\\qvisten_pipeline\\qshot\\qshot\\qt\\QtGui.py'
   >>> QtGui.__file_original__
   'C:\\Python27\\lib\\site-packages\\PyQt4\\QtGui.pyd'

You can change the default, as long as you do it *before* importing Qt: ::

   >>> import qshot
   >>> QT_VERSION = 'PySide'
   >>> from qshot.qt import QtGui
   >>> QtGui.PYSIDE
   True
   >>> QtGui.__file_original__
   'C:\\Python27\\lib\\site-packages\\PySide\\QtGui.pyd'

When importing PyQt4, Qshot automatically sets ``sip.api`` to version 2.

PyQt4 is the only oficially supported Qt binding. PySide, PySide2 and PyQt5 can
all be used, but expect some bugs here and there.

To load ui files, qshot provides a wrapper function that uses the appropiate
PySide or PyQt equivalent (``QtUiTools.QUiLoader`` for PySide, ``uic`` for PyQt). ::

   >>> import qshot.qt
   >>> qshot.qt.loadUi('myUi.ui', parentWidget)

The same goes for finding the main Maya window: ::

   from qshot.qt import mayaWindow
   mayaWindow()
   # Result: <PySide.QtGui.QMainWindow object at 0x000000001FB53548> #
"""
__all__ = ['BlockAppSignals', 'CommandThread', 'CommandWrapper', 'MAYA_THREADING',
           'NoCrashThread', 'PIXMAP_THREAD', 'PYSIDE_QSETTINGS', 'PainterSaveRestore',
           'assertParent', 'getWindowParent', 'isValid', 'isdeleted', 'loadUi',
           'mayaWindow', 'setObjectName2018', 'setPasteBuffer', 'set_windows_app_id',
           'QtGui', 'QtCore', 'Qt']

import os, sys
import qshot
from qshot import QT_VERSION

##if QT_VERSION.lower() == 'pyqt5':
##	#import tank.pyside2_patcher as _patch
##	#_patch.main()

if QT_VERSION == 'PyQt4':
	try:
		import sip
		sip.setapi(u'QDate', 2)
		sip.setapi(u'QDateTime', 2)
		sip.setapi(u'QString', 2)
		sip.setapi(u'QTextStream', 2)
		sip.setapi(u'QTime', 2)
		sip.setapi(u'QUrl', 2)
		sip.setapi(u'QVariant', 2)
	except:
		# Let's just asume this has already been done; it will fail soon enough otherwise
		pass

PYSIDE_QSETTINGS = True

##if QT_VERSION in ('PySide2','PyQt5'):
##	import _QtWrapper
##	from _QtWrapper import QtGui, QtWidgets, QtCore
##	Qt = QtCore.Qt
##	#QT_VERSION = _QtWrapper.__qt_version__
##	__version__ = _QtWrapper.__qt_version__
##	for k in dir(QtWidgets):
##		setattr(QtGui, k, getattr(QtWidgets, k))
##	#Qt.__binding_version__ = Qt._QtCore.PYQT_VERSION_STR
##else:
if 1:
	import QtGui
	import QtCore

	Qt = QtCore.Qt

##	if QT_VERSION.startswith('PySide'):
##		QtCore.PYSIDE = True
##		QtGui.PYSIDE = True
##	else:
##		QtCore.PYSIDE = True
##		QtGui.PYSIDE = True

	# Todo: Assert version info is correct
	"""
	from PyQt4.QtCore import QT_VERSION_STR
	from PyQt4.pyqtconfig import Configuration

	print("Qt version:", QT_VERSION_STR)
	cfg = Configuration()
	print("SIP version:", cfg.sip_version_str)
	print("PyQt version:", cfg.pyqt_version_str)
	"""

	if QT_VERSION.startswith('PySide'):
		if QT_VERSION=='PySide':
			import PySide as PyQt_or_PySide
		else:
			import PySide2 as PyQt_or_PySide
		__versiondata__ = {'binding_version': PyQt_or_PySide.__version__,
		                   'qt_version': PyQt_or_PySide.QtCore.__version__}
	else:
		if QT_VERSION=='PyQt5':
			import PyQt5 as PyQt_or_PySide
		else:
			import PyQt4 as PyQt_or_PySide

		__versiondata__ = {'binding_version': PyQt_or_PySide.QtCore.PYQT_VERSION_STR,
		                   'qt_version': PyQt_or_PySide.QtCore.QT_VERSION_STR}

	__versiondata__.update({'binding': QT_VERSION,
	                        'binding_path': os.path.dirname(PyQt_or_PySide.__file__)})

	del(PyQt_or_PySide)

# PySide 1.2.4 (Qt 4.8.7)
# PyQt4 4.11.3 (Qt 4.8.6)
__version__ = '{binding} {binding_version} (Qt {qt_version})'.format(**__versiondata__)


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

##"""Init Statuses
##
#This is only done here, so that we dont waste time (0.2 sec) on it
#while just importing the API"""
import qshot.config_tasks as config_tasks
config_tasks.STATUSES._init()
del(config_tasks)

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
	if os.name=='nt':
		try:
			import ctypes
			ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(name)
		except:
			pass


##class Base(object):
##	def topLevelWidget(self):
##		"""Step up in widget hierarchy until we hit a QMainWindow or QDialog"""
##		self


def setPasteBuffer(command, force=False):
	if force or qshot.USERNAME in ('jo','joju'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command)


##def blockAppSignals(func):
##	def wrapper(*args, **kwargs):
##		if not kwargs.get('blockSignals') is False:
##			QtGui.QApplication.instance().blockSignals(True)
##		res = func(*args, **kwargs)
##		if not kwargs.get('blockSignals') is False:
##			QtGui.QApplication.instance().blockSignals(False)
##		return res
##	return wrapper


class BlockAppSignals():
	_state = False
	def __init__(self, caller=''):
		self.qapp = QtGui.QApplication.instance()
		self.caller = caller

	def __enter__(self):
		if BlockAppSignals._state:
			raise RuntimeError('Already blocked by context')
		if self.qapp.signalsBlocked():
			raise RuntimeError('Already blocked')
		self.qapp.blockSignals(True)
		BlockAppSignals._state = True

	def __exit__(self, *args):
		if not BlockAppSignals._state:
			raise RuntimeError('Signals already restored by context')
		if not self.qapp.signalsBlocked():
			raise RuntimeError('Signals not blocked')
		self.qapp.blockSignals(False)
		BlockAppSignals._state = False


class PainterSaveRestore():
	_state = False
	def __init__(self, painter):
		self.painter = painter

	def __enter__(self):
		if PainterSaveRestore._state:
			print Exception('Painter already saved')
		PainterSaveRestore._state = True
		self.painter.save()

	def __exit__(self, *args):
		if not PainterSaveRestore._state:
			print Exception('Painter already restored')
		PainterSaveRestore._state = False
		self.painter.restore()

def sipboken():
	"""Import sip, shiboken or shiboken2, depending on which Qt binding is being used."""
	if QT_VERSION.startswith('PySide'):
		if qshot.QT_VERSION =='PySide':
			import PySide.shiboken as module
		elif qshot.QT_VERSION=='PySide2':
			try:
				import shiboken2 as module
			except ImportError:
				from PySide2 import shiboken2  as module
	else:
		import sip as module
	return module

def isdeleted(widget):
	if qshot._PYQT:
		return sipboken().isdeleted(widget)
	else:
		return sipboken().isValid(widget)
isValid = isdeleted


def loadUi(path, parent):
	if QT_VERSION.startswith('PySide'):
		from PySide import QtUiTools
		loader = QtUiTools.QUiLoader()
		uifile = QtCore.QFile(path)
		uifile.open(QtCore.QFile.ReadOnly)
		return loader.load(uifile, parent)
	else:
		import logging
		import PyQt4.uic as uic
		currentLevel = uic.properties.logger.level
		uic.properties.logger.setLevel(logging.WARNING)
		uic.uiparser.logger.setLevel(logging.WARNING)
		widget = uic.loadUi(path, parent)
		uic.properties.logger.setLevel(currentLevel)
		uic.uiparser.logger.setLevel(currentLevel)

		#import qshot.loggers
		#qshot.loggers.register_logger('BANANA BOOGIE').debug("loadUi('%s'" % path)
		return widget

def getWindowParent():
	"""
	Figures out the default parent widget for a widget or window. If gui is
	running inside Maya, Nuke, Rv etc, the parent will be the main application
	window. When running standalone, the default parent is ``None``."""
	if qshot.EXECUTABLE=='nuke':
		return QtGui.QApplication.activeWindow()
	elif qshot.EXECUTABLE=='houdini':
		import hou
		return hou.qt.mainWindow()
	elif qshot.EXECUTABLE=='maya':
		import maya.OpenMayaUI as apiUI

		if qshot._PYSIDE:
			if QT_VERSION=='PySide':
				import shiboken
			else:
				import shiboken2 as shiboken
			ptr = apiUI.MQtUtil.mainWindow()
			if ptr is not None:
				return shiboken.wrapInstance(long(ptr), QtGui.QMainWindow)
		else:
			import sip
			mainWindow = apiUI.MQtUtil.mainWindow()
			return sip.wrapinstance(long(mainWindow), QtGui.QObject)
mayaWindow = getWindowParent

def assertParent(parent):
	if parent=='noparent':
		parent = None
	elif parent is None:
		raise RuntimeError('parent is None')
	elif not isinstance(parent, QtGui.QWidget):
		raise TypeError("parent isn't QWidget instance")
	return parent

_OBJECTNAMES = []
def setObjectName2018(widget, name):
	"""
	A custom objectName setter that ensures we don't have any duplicate
	objectnames anywhere. We need this method everywhere, so it's available on QtGui,
	because having to import it everywhere is boring.
	"""
	if not name:
		qshot.RAISE_HELL('objectName2018 missing')
	if name in _OBJECTNAMES:
		qshot.RAISE_HELL("Duplicate objectName: '%s'" % objectName2018)

	widget.objectName2018 = name
	if hasattr(widget, 'setObjectName'):
		widget.setObjectName(name)
	return name
QtGui.setObjectName2018 = setObjectName2018

# We load thumbnails in a separate thread, which speeds up grid scrolling a lot.
# But this requires emitting model.dataChanged(), which will crash
# PyQt5 5.6/5.6.2 with Python 2.7.13/Anaconda 4.3.0 on Windows, so it is disabled
PIXMAP_THREAD = QT_VERSION.lower() != 'pyqt5'

MAYA_THREADING = False
class NoCrashThread(QtCore.QThread):
	progress = QtCore.Signal(int, int, str)
	done = QtCore.Signal(dict)

	def start(self, secretArgument=None):
		if secretArgument!=939202:
			raise Exception('Whats the secret: %s' % self.__class__.__name__)
		if not MAYA_THREADING and 'maya' in sys.executable:
			raise Exception('No threading in Maya: %s' % self.__class__.__name__)
		super(NoCrashThread, self).start()

	def startOrRun(self, checkSqlite=False):
		print 'Run NoCrashThread %s' % self.__class__.__name__
		self.run()


class CommandThread(NoCrashThread):
	report = QtCore.Signal(unicode, unicode, object) # rollbar
	showMessage = QtCore.Signal(str, str, unicode) # level, title, message

	def __init__(self, parent, func, **kwargs):
		super(CommandThread, self).__init__(parent)
		self._func = func
		self._kwargs = kwargs
		self._callback = kwargs.pop('callback', self.callback)

	def run(self):
		result = self._func(callback=self._callback, **self._kwargs)
		self.done.emit(result)

	def callback(self, num, total, message):
		self.progress.emit(num, total, message)

##		if checkSqlite and os.getenv('QSHOT_SQLITE'):
##			self.run()
##		elif 'maya' in sys.executable:
##			self.run()
##		else:
##			self.start()

class CommandWrapper(qshot.Command):
	#command_run = QtCore.Signal(str, object)
	_lazy = True
	_extra_report_data = []
	_report = False

	def __init__(self, parent, lazy=None,
	             function=None, callback=None, **kwargs):
		assert parent is not None
		# todo 2015-09-02 - equivalent action in take_menu; merge it
		self._parent = parent
		self._args = kwargs
		self._function = function


	def execute(self):
		self.result = self._function(**self._args)
		if self._report:
			self.report()
		return self

	def execute_in_thread(self):
		from qshot.qt import CommandThread
		self.thread = CommandThread(self._parent, self.main, self._args)
		self.thread.report.connect(lambda *x: self.report(*x))
		self.thread.showMessage.connect(lambda *x: self.messageBox(*x))
		self.thread.start()
		return self


	def before(self):
		pass

	def main(self):
		raise Exception('The main() method must be implemented on the subclass')

	def after(self):
		pass

	# def messageBox(self, level, message, title=''):


	# def report(self, message='', level='info', **extra_data):


	# def raise_exception(self, err):
		raise type(err), err, _sys.exc_info()[2]


	# def show_traceback(self, exception):


def _getThreadClass():
	# Wrapped inside a function so we dont have to import Qt too soon
	from qshot.qt import QtGui, QtCore, Qt

	class CommandThread(NoCrashThread):
		report = QtCore.Signal(unicode, unicode, object) # rollbar - level, text, extra_data
		showMessage = QtCore.Signal(unicode)
		warn   = QtCore.Signal(unicode)
		error  = QtCore.Signal(unicode)

		def __init__(self, parent, func, **kwargs):
			super(CommandThread, self).__init__(parent)
			self._func = func
			self._kwargs = kwargs
			self._callback = kwargs.pop('callback', self.callback)

		def run(self):
			result = self._func(callback=self._callback, **self._kwargs)
			self.done.emit(result)

		def callback(self, num, total, message):
			self.progress.emit(num, total, message)
	return CommandThread


# Work in progress: Generate a file containing QtGui subclasses whose __init__
# method takes arguments corresponding to all properties normally accessed by
# setter methods.
'''
from qshot.qt import QtGui

for thing in [x for x in sorted(dir(QtGui)) if x.startswith('Q')]:
    cls = getattr(QtGui, thing)
    if callable(cls):
        print """

class %s(QtGui.%s):
    def __init__(self, parent,""" % (thing, thing)
        setters = [x for x in sorted(dir(cls)) if x.startswith('set')]
        for setter in setters:
            method = getattr(cls, setter)
            getter = setter[3].lower() + setter[4:]
            if not hasattr(cls, getter):
                if not hasattr(cls, 'is'+getter.capitalize()):
                    #print 'QtGui.%s.is%s' % (thing, getter.capitalize())
                    #print 'QtGui.%s.%s' % (thing, getter), '-', method
                    #thing
                    pass
            if getter != 'XXXparent':
                print '	             %s = None,' % getter
        print """	             ):
        args = locals(); del(args['self'])
        super(QtGui.%s, self).__init__(parent)
        setProperties(self, args)""" % thing

'''
if __name__=='__main__':
	from types import ModuleType
	globs = []
	for k in sorted(globals()):
		if not isinstance(globals()[k], ModuleType) and not k.startswith('_'):
			print k
			globs.append(k)
	print globs
