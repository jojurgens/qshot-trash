from qshot.qt._qt_version import QT_VERSION

if QT_VERSION == 'PySide':
	from PySide.QtWebKit import *
	PYSIDE = True
else:
	from PyQt4.QtWebKit import *
	PYSIDE = False