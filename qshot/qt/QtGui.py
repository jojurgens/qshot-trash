import os, sys
from _qshot_bootstrap import (QT_VERSION, _QT5, _AVOID_QT5_ERRORS,
                              _PYQT, _PYQT4, _PYQT5, _PYSIDE, _PYSIDE1,
                              _PYSIDE2, _QWEBVIEW)

# Deleted various debugging functionality, mainly borrowed from Tank.
# Adds monitor_qobject_lifetime to all widgets
# Last seen in 413207b51c5aec2ee6a601cfe9856425fe766317

if QT_VERSION == 'PyQt4':
	from PyQt4.QtGui import *

elif QT_VERSION == 'PyQt5':
	from PyQt5.QtGui import *
	from PyQt5.QtWidgets import *
	from PyQt5 import QtCore

elif QT_VERSION == 'PySide':
	from PySide.QtGui import *

elif QT_VERSION == 'PySide2':
	from PySide2.QtGui import *
	from PySide2.QtWidgets import *
	from PySide2 import QtCore

if _QT5:
	QAbstractProxyModel = QtCore.QAbstractProxyModel
	QSortFilterProxyModel = QtCore.QSortFilterProxyModel
	QItemSelection = QtCore.QItemSelection
	QItemSelectionModel = QtCore.QItemSelectionModel
	QItemSelectionRange = QtCore.QItemSelectionRange
	if QT_VERSION=='PyQt5':
		QStringListModel = QtCore.QStringListModel
	del(QtCore)

##import qshot as _qshot
##from _QtWrapper.QtGui import *
##
##PYSIDE = _qshot.QT_VERSION.startswith('PySide')
##
##if _qshot.QT_VERSION in ('PySide2', 'PyQt5'):
##	from _QtWrapper.QtWidgets import *
##else:
##	from PyQt4.QtGui import *
##
##PYSIDE = _qshot.QT_VERSION.startswith('PySide2')
##
####import os,sys
####from qshot import QT_VERSION
####
####if QT_VERSION.lower() == 'pyside':
####	print 'PySide.QtGui'
####	from PySide.QtGui import *
####	qt5 = False
####	PYSIDE = True
####	import PySide.QtGui as PyQt_or_PySide
####
####elif QT_VERSION.lower() == 'pyside2':
####	print 'PySide2.QtGui'
####	from PySide2.QtGui import *
####	qt5 = True
####	PYSIDE = True
####	import PySide2.QtGui as PyQt_or_PySide
####
####else:
####	if QT_VERSION=='PyQt5':
####		from PyQt5.QtGui import *
####		import PyQt5.QtGui as PyQt_or_PySide
####		qt5 = True
####
####		class QApplication(QApplication):
####			@classmethod
####			def translate(class_, objectName, text, *xx):
####				return text
####			UnicodeUTF8 = None
####	else:
####		from PyQt4.QtGui import *
####		import PyQt4.QtGui as PyQt_or_PySide
####		qt5 = False
####	PYSIDE = False
####
####__file_original__ = PyQt_or_PySide.__file__
####del(PyQt_or_PySide)
####

if  QT_VERSION in ('PySide', 'PySide2', 'PyQt5'):
	def _setMargin(self, value):
		"""Adds a setMargin(n) method. This is obsolete in Qt 4.3, but still available in PyQt4"""
		self.setContentsMargins(value,value,value,value)
	QVBoxLayout.setMargin = _setMargin
	QHBoxLayout.setMargin = _setMargin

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
			raise Exception('The topLevelWidget method is not supported in PySide')
		return windows[0]

	QVBoxLayout.setMargin = _setMargin
	QHBoxLayout.setMargin = _setMargin
	QWidget.topLevelWidget =  topLevelWidget


if QT_VERSION in ('PyQt5','PySide2'):
	import warnings
	def deprecatedMethod(name, *x):
		warnings.warn('PyQt5/PySide2 deprecated method: '+name)

	QHeaderView.setMovable = lambda *x: deprecatedMethod('QHeaderView.setMovable', *x)
	QHeaderView.setClickable = lambda *x: deprecatedMethod('QHeaderView.setClickable', *x)

if QT_VERSION == 'PyQt5':
	# Monkeypatch a few things. This is safer than subclassing, to avoid wrong
	# results when calling isisnstace(x, QApplication) etc
	QApplication.UnicodeUTF8 = 111

	@classmethod
	def translate(class_, objectName, text, *xx):
		return text
	QApplication.translate = translate

##	# It would be safer to monkeypathch this, to avoid wrong
##	# results when calling isinstance(x, QApplication) etc
##
##	class QApplication(QApplication):
##		UnicodeUTF8 = 111
##
##		@classmethod
##		def translate(cls, objectName, text, *xx):
##			return text


del(os)