"""
Qshot's ``qt`` module wraps PyQt and PySide, to minimize incompatibilities
between the two. By default, it will select PyQt4 - except when running inside
Maya or Nuke, in which case PySide will be preferred. PyQt5 can also be used, if
it is installed.

   >>> from qshot.qt import QtGui
   >>> QtGui.PYSIDE
   False
   >>> QtGui.__file__
   'C:\\qvisten_pipeline\\qshot\\qshot\\qt\\QtGui.py'
   >>> QtGui.__file_original__
   'C:\\Python27\\lib\\site-packages\\PyQt4\\QtGui.pyd'

You can change the default, as long as you do it *before* importing Qt: ::

   >>> import qshot
   >>> qshot.QT_VERSION = 'PySide'
   >>> from qshot.qt import QtGui
   >>> QtGui.PYSIDE
   True
   >>> QtGui.__file_original__
   'C:\\Python27\\lib\\site-packages\\PySide\\QtGui.pyd'

When importing PyQt, qshot automatically sets ``sip.api`` to version 2.

To load ui files, qshot provides a wrapper function that uses the appropiate
PySide or PyQt equivalent (``QtUiTools.QUiLoader`` for PySide, ``uic`` for PyQt). ::

   >>> import qshot.qt
   >>> qshot.qt.loadUi('myUi.ui', parentWidget)

The same goes for finding the main Maya window: ::

   from qshot.qt import mayaWindow
   mayaWindow()
   # Result: <PySide.QtGui.QMainWindow object at 0x000000001FB53548> #

This will use ``sip`` or ``shiboken``, depending on which Qt
version has been chosen. It will return ``None`` when used in standalone
Maya, so the same code can run in standalone Python.

"""

# Hiero Python 2.6.5
# Hiero Pyside 1.0.9
# Hiero Qt     4.7.2

# Maya 2014 - PySide 1.1.1
# Maya 2014 - Qt     4.8.2

# Maya 2012 - Python 2.6.4
# Maya 2012 - PyQt   4.8.3
# Maya 2012 - Qt     4.7.1

# Rv Qt 4.8


import os, sys
import __main__

##if 'Maya2014' in sys.executable:
##	# temp hack: foce using Maya's PySide
##	sys.path.insert(0, r'C:\Program Files\Autodesk\Maya2014\Python\Lib\site-packages')
##elif not 'nuke' in sys.executable.lower() \
##     and not 'hiero' in sys.executable.lower()\
##     and not 'python27' in sys.executable.lower():
##	if os.path.exists(r'C:\Python2x\Lib\site-packages\PyQt4')\
##	   and not getattr(__main__, 'AVOID_IMPORT_STUPIDITY', None): # rv
##		sys.path.insert(0, r'C:\Python2x\Lib\site-packages')

import qshot
import sys, os
import __main__

DEFAULT = 'PyQt4'

is_maya_nuke_hiero = any([x in sys.executable.lower() \
                          for x in ('maya', 'hiero', 'rv', 'nuke')])
_maya_version = 0
if 'Maya2012' in sys.executable:
	_maya_version = 2012
if 'Maya2013' in sys.executable:
	_maya_version = 2013
if 'Maya2014' in sys.executable:
	_maya_version = 2014

if 'nuke' in sys.executable.lower():
	qshot.QT_VERSION = 'PySide'

if qshot.QT_VERSION == 'PyQt5':
	sys.path.insert(0, r'C:\qvisten_pipeline\pyblish-suite\python-qt5')
else:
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
		# Let's just asume this has already been done; it'll fail soon enough otherwise
		pass

import QtGui
import QtCore
Qt = QtCore.Qt
Qg = QtGui
Qc = QtCore
QT_VERSION = QtGui.QT_VERSION
PYSIDE_QSETTINGS = True

if QtCore.PYSIDE:
	PYSIDE = True
	import PySide as PyQt_or_PySide
	__file_original__ = PyQt_or_PySide.__file__
	__version__ = ('PySide',
	               PyQt_or_PySide.__version__,
	               PyQt_or_PySide.QtCore.__version__,
	               __file_original__)
else:
	PYSIDE = False
	import PyQt4 as PyQt_or_PySide
	__file_original__ = PyQt_or_PySide.__file__
	__version__ = ('PyQt4',
	               QtCore.PYQT_VERSION_STR,
	               QtCore.QT_VERSION_STR,
	               __file_original__)
del(PyQt_or_PySide)

def set_windows_app_id(name):
	"""
	Don't group windows under one Python icon in Windows Taskbar.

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
	if force \
	   or os.getenv('USERNAME', os.getenv('USER')) in ('jo','joju'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command)

def isdeleted(widget):
	if QtCore.PYSIDE:
		try:
			import PySide.shiboken as shiboken
		except ImportError:
			# Probably running inside Maya
			import shiboken
		return shiboken.isValid(widget)
	else:
		import sip
		return sip.isdeleted(widget)
isValid = isdeleted

def loadUi(path, parent):
	if QtCore.PYSIDE:
		from PySide import QtUiTools
		loader = QtUiTools.QUiLoader()
		uifile = QtCore.QFile(path)
		uifile.open(QtCore.QFile.ReadOnly)
		return loader.load(uifile, parent)
	else:
		import PyQt4.uic
		return PyQt4.uic.loadUi(path, parent)


def mayaWindow():
	if 'maya' not in sys.executable.lower():
		return None
	import maya.OpenMayaUI as apiUI

	if QtCore.PYSIDE:
		import shiboken
		ptr = apiUI.MQtUtil.mainWindow()
		if ptr is not None:
			return shiboken.wrapInstance(long(ptr), QtGui.QMainWindow)
	else:
		import sip
		mainWindow = apiUI.MQtUtil.mainWindow()
		return sip.wrapinstance(long(mainWindow), Qc.QObject)

'''
Work in progress: Generate a file containing QtGui subclasses whose __init__
method takes arguments correspondimg to all properties normally accessed by
setter methods.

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
