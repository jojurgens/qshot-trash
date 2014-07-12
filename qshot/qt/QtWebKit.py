from qshot.qt._qt_version import QT_VERSION

if QT_VERSION.lower() == 'pyside':
	from PySide.QtWebKit import *
	PYSIDE = True
else:
	from PyQt4.QtWebKit import *
	PYSIDE = False