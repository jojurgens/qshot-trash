import os,sys
from qshot import QT_VERSION

if QT_VERSION.lower() == 'pyside':
	print 'PySide.QtGui'
	from PySide.QtGui import *
	qt5 = False
	PYSIDE = True
	import PySide.QtGui as PyQt_or_PySide

else:
	#import qshot.qt._set_pyqt_api2
	if QT_VERSION=='PyQt5':
		from PyQt5.QtGui import *
		from PyQt5.QtWidgets import *
		from PyQt5.QtCore import QSortFilterProxyModel
		import PyQt5.QtGui as PyQt_or_PySide
		qt5 = True

		class QApplication(QApplication):
			@classmethod
			def translate(class_, objectName, text, *xx):
				return text
			UnicodeUTF8 = None
	else:
		from PyQt4.QtGui import *
		import PyQt4.QtGui as PyQt_or_PySide
		qt5 = False
	PYSIDE = False

__file_original__ = PyQt_or_PySide.__file__
del(PyQt_or_PySide)

if PYSIDE or qt5:
	def _setMargin(self, value):
		"""Adds a setMargin(n) method. This is obsolete in Qt 4.3, but still available in PyQt4"""
		self.setContentsMargins(value,value,value,value)

		
	def topLevelWidget(self):
		"""Adds a topLevelWidget() method. This is obsolete, but still available in PyQt4"""
		windows = []
		for x in QApplication.topLevelWidgets():
			if isinstance(x, QMainWindow):	
				windows.append(x)
		if len(windows) > 1:	
			import qshot.gui.main
			for w in windows:
				if isinstance(w, qshot.gui.main.QshotWindow):
					return w
			raise Exception('The topLevelWidget method is not supported in PySide and PyQt4')
		return windows[0]

	QVBoxLayout.setMargin = _setMargin
	QHBoxLayout.setMargin = _setMargin
	QWidget.topLevelWidget =  topLevelWidget