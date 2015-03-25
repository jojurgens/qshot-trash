from qshot.qt._qt_version import QT_VERSION

if QT_VERSION.lower() == 'pyside':
	from PySide.WHATTHEFUCK import *
	PYSIDE = True
else:
	from PyQt4.uic import *
	PYSIDE = False