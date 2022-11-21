# type: ignore
import _init_qt

# Deleted various debugging functionality, mainly borrowed from Tank.
# Adds monitor_qobject_lifetime to all widgets
# Last seen in 413207b51c5aec2ee6a601cfe9856425fe766317

if _init_qt._PYQT4:
	from PyQt4.QtGui import *       # type: ignore

elif _init_qt._PYQT5:
	from PyQt5.QtGui import *       # type: ignore
	from PyQt5.QtWidgets import *   # type: ignore
	from PyQt5 import QtCore        # type: ignore

elif _init_qt._PYSIDE1:
	from PySide.QtGui import *      # type: ignore

elif _init_qt._PYSIDE2:
	from PySide2.QtGui import *     # type: ignore
	from PySide2.QtWidgets import * # type: ignore
	from PySide2 import QtCore      # type: ignore

if _init_qt._QT5:
	QAbstractProxyModel = QtCore.QAbstractProxyModel
	QSortFilterProxyModel = QtCore.QSortFilterProxyModel
	QItemSelection = QtCore.QItemSelection
	QItemSelectionModel = QtCore.QItemSelectionModel
	QItemSelectionRange = QtCore.QItemSelectionRange
	if _init_qt.QT_VERSION=='PyQt5':
		QStringListModel = QtCore.QStringListModel
	del(QtCore)

if not _init_qt._PYQT4:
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


if _init_qt._QT5:
	QHeaderView.setMovable = QHeaderView.setSectionsMovable	#lambda *x: deprecatedMethod('QHeaderView.setMovable', *x)
	QHeaderView.setClickable = QHeaderView.setSectionsClickable #lambda *x: deprecatedMethod('QHeaderView.setClickable', *x)
	QHeaderView.setResizeMode = QHeaderView.setSectionResizeMode #lambda *x: deprecatedMethod('QHeaderView.setClickable', *x)

	# Monkeypatch a few things. This is safer than subclassing, to avoid wrong
	# results when calling isinstance(x, QApplication) etc
	QApplication.UnicodeUTF8 = None

	@classmethod
	def translate(class_, objectName, text, *xx):
		return text
	QApplication.translate = translate

# Somw widgets' clicked signal is causing a lot of grief.
# We add an alias to `clicked` to make it easier to locate in the code
QCheckBox.cbClicked = QCheckBox.clicked
QRadioButton.rbClicked = QRadioButton.clicked
