import os
from qshot import QT_VERSION
from _QtWrapper.QtCore import *

##
##if QT_VERSION.startswith('PySide'):
##	PYSIDE     = True
##	pyqtSignal = Signal
##	pyqtSlQtot   = Slot
##	QString    = unicode
##	pyqtProperty = Property
##	PYSIDE  = True


##	import PySide.QtCore as PyQt_or_PySide
##else:
##	if QT_VERSION=='PyQt5':
##		from PyQt5.QtCore import *
##
##		class QObject(QObject):
##			@classmethod
##			def connect(*x):
##				x
##		def SIGNAL(*x):
##			x
##		import PyQt5.QtCore as PyQt_or_PySide
##
##	else:
##		from PyQt4.QtCore import *
##		import PyQt4.QtCore as PyQt_or_PySide
##
##	PYSIDE  = False
##	QString = unicode
##	Signal  = pyqtSignal
##	Slot    = pyqtSlot
##	Property = pyqtProperty
##
##__file_original__ = PyQt_or_PySide.__file__
##del(PyQt_or_PySide)


