import os
#from qshot import QT_VERSION
QT_VERSION = 'PyQt4'
if QT_VERSION.lower() == 'pyside':
	import PySide
	from PySide.QtCore import *
	print 'PySide.QtGui', PySide

	PYSIDE     = True
	pyqtSignal = Signal
	pyqtSlot   = Slot
	QString    = unicode
	pyqtProperty = Property
else:
	if QT_VERSION=='PyQt5':
		from PyQt5.QtCore import *

		class QObject(QObject):
			@classmethod
			def connect(*x):
				x
		def SIGNAL(*x):
			x

	else:
		from PyQt4.QtCore import *

	PYSIDE  = False
	QString = unicode
	Signal  = pyqtSignal
	Slot    = pyqtSlot
	Property = pyqtProperty


