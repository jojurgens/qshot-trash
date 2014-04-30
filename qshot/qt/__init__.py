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
