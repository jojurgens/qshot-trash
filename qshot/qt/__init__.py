import os, sys
if 'Maya2014' in sys.executable:
	# temp hack: foce using Maya's PySide
	sys.path.insert(0, r'C:\Program Files\Autodesk\Maya2014\Python\Lib\site-packages')
elif not 'nuke' in sys.executable.lower() and not 'hiero' in sys.executable.lower():
	if os.path.exists(r'C:\Python26\Lib\site-packages\PyQt4'):
		sys.path.insert(0, r'C:\Python26\Lib\site-packages')

import QtGui
import QtCore
Qt = QtCore.Qt
if QtCore.PYSIDE:
	PYSIDE = True
	import PySide as PyQt_or_PySide
	__version__ = ('PySide', PyQt_or_PySide.__version__, PyQt_or_PySide.QtCore.__version__)
else:
	PYSIDE = False
	import PyQt4 as PyQt_or_PySide
	__version__ = ('PyQt4', QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR)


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
			#
			import ctypes
			ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(name)
		except:
			pass