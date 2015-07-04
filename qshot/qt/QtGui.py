import os,sys
from qshot.qt._qt_version import QT_VERSION

def _setMargin(self, value):
	"""Replaces the setMargin(n) method on QVBoxLayout with setContentsMargins(0,0,0,0)

	setMargin is obsolete in Qt 4.3, but still available in PyQt4"""
	self.setContentsMargins(value,value,value,value)

if QT_VERSION.lower() == 'pyside':
	print 'PySide.QtGui'
	from PySide.QtGui import *

	QVBoxLayout.setMargin = _setMargin
	QHBoxLayout.setMargin = _setMargin
	PYSIDE = True

else:
	#import qshot.qt._set_pyqt_api2
	if QT_VERSION=='PyQt5':
		from PyQt5.QtGui import *
		from PyQt5.QtWidgets import *
		from PyQt5.QtCore import QSortFilterProxyModel
		qt5 = True

		QVBoxLayout.setMargin = _setMargin
		QHBoxLayout.setMargin = _setMargin

		class QApplication(QApplication):
			@classmethod
			def translate(class_, objectName, text, *xx):
				return text
			UnicodeUTF8 = None
	else:
		from PyQt4.QtGui import *
		qt5 = False
	PYSIDE = False

##if _is_maya_nuke_hiero:
##	QApplication.dark = True