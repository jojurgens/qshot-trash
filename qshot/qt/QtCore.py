from qshot.qt._qt_version import QT_VERSION

if QT_VERSION.lower() == 'pyside':
	import PySide
	from PySide.QtCore import *
	print 'PySide.QtGui', PySide

	# https://github.com/matplotlib/matplotlib/blob/master/lib/matplotlib/backends/qt4_compat.py
	PYSIDE     = True
	pyqtSignal = Signal
	pyqtSlot   = Slot
	QString    = unicode
	pyqtProperty = Property
else:
	#import qshot.qt._set_pyqt_api2
	from PyQt4.QtCore import *

	PYSIDE  = False
	QString = unicode
	Signal  = pyqtSignal
	Slot    = pyqtSlot
	Property = pyqtProperty


