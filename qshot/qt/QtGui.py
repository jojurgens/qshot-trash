from qshot.qt._qt_version import QT_VERSION

if QT_VERSION.lower() == 'pyside':
	print 'PySide.QtGui'
	from PySide.QtGui import *

	def _setMargin(self, value):
		'''Replaces the setMargin(n) method on QVBoxLayout with setContentsMargins(0,0,0,0)

		setMargin is obsolete in Qt 4.3, but still available in PyQt4
		'''
		self.setContentsMargins(value,value,value,value)

	QVBoxLayout.setMargin = _setMargin
	QHBoxLayout.setMargin = _setMargin
	PYSIDE = True

else:
	#import qshot.qt._set_pyqt_api2
	from PyQt4.QtGui import *
	PYSIDE = False

##if _is_maya_nuke_hiero:
##	QApplication.dark = True