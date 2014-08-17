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
if 'Maya2014' in sys.executable:
	# temp hack: foce using Maya's PySide
	sys.path.insert(0, r'C:\Program Files\Autodesk\Maya2014\Python\Lib\site-packages')
elif not 'nuke' in sys.executable.lower() and not 'hiero' in sys.executable.lower():
	if os.path.exists(r'C:\Python26\Lib\site-packages\PyQt4'):
		sys.path.insert(0, r'C:\Python26\Lib\site-packages')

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
	__version__ = ('PySide', PyQt_or_PySide.__version__, PyQt_or_PySide.QtCore.__version__)
else:
	PYSIDE = False
	import PyQt4 as PyQt_or_PySide
	__version__ = ('PyQt4', QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR)
