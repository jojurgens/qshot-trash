from qshot.qt import QtCore, QtGui

try:
	QtCore.pyqtSignal
except:
	print 'PYSIDE'
	QtCore.pyqtSignal = QtCore.Signal
	QtCore.pyqtSlot = QtCore.Slot
	QtCore.QString = unicode