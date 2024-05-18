# pyright: reportGeneralTypeIssues=false, reportMissingImports=false

import _init_qt
import qshot as _qshot
from qshot.config import DISABLE_SCROLLWHEEL_VALUECHANGE

# Deleted various debugging functionality, mainly borrowed from Tank.
# Adds monitor_qobject_lifetime to all widgets
# Last seen in 413207b51c5aec2ee6a601cfe9856425fe766317

if _init_qt._PYQT4:
	from PyQt4.QtGui import *

elif _init_qt._PYQT5:
	from PyQt5.QtGui import *
	from PyQt5.QtWidgets import *
	from PyQt5 import QtCore
elif _init_qt._PYSIDE2:
	from PySide2.QtGui import *
	from PySide2.QtWidgets import *
	from PySide2 import QtCore


##elif _init_qt._PYQT6 \
##     or _init_qt._PYSIDE6:
##	from qtpy.QtGui import *
##	from qtpy.QtWidgets import *
##	from qtpy import QtCore
##
##	QApplication = QGuiApplication


if not _init_qt._PYQT4:
	QAbstractProxyModel = QtCore.QAbstractProxyModel
	QSortFilterProxyModel = QtCore.QSortFilterProxyModel
	QItemSelection = QtCore.QItemSelection
	QItemSelectionModel = QtCore.QItemSelectionModel
	QItemSelectionRange = QtCore.QItemSelectionRange
	if _init_qt.QT_VERSION=='PyQt5':
		QStringListModel = QtCore.QStringListModel
	del(QtCore)

	#QPyTextObject = QTextObject # PySide2?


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
	QHeaderView.setMovable    = lambda slf, *x: slf.setSectionsMovable(*x)
	QHeaderView.setClickable  = lambda slf, *x: slf.setSectionsClickable(*x)
	QHeaderView.setResizeMode = lambda slf, *x: slf.setSectionResizeMode(*x)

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


# Qt's default behavior whereby it's possible to change values with the scroll wheel
# leads to way too many accidental edits, so we're disabling it by default
if _qshot.TYPE_CHECKING:
	# Hack to avoid problems with auto completion in Wing IDE:
	from PySide2.QtWidgets import QComboBox, QSpinBox, QDoubleSpinBox
_OrigQSpinBox = QSpinBox
_OrigQDoubleSpinBox = QDoubleSpinBox
_OrigQComboBox = QComboBox

class QSpinBox(_OrigQSpinBox):
	def wheelEvent(self, event):
		if DISABLE_SCROLLWHEEL_VALUECHANGE and not hasattr(self, 'ENABLE_SCROLLWHEEL_VALUECHANGE'):
			return
		_OrigQSpinBox.wheelEvent(self, event)

class QDoubleSpinBox(_OrigQDoubleSpinBox):
	def wheelEvent(self, event):
		if DISABLE_SCROLLWHEEL_VALUECHANGE and not hasattr(self, 'ENABLE_SCROLLWHEEL_VALUECHANGE'):
			return
		_OrigQDoubleSpinBox.wheelEvent(self, event)

class QComboBox(_OrigQComboBox):
	def wheelEvent(self, event):
		if DISABLE_SCROLLWHEEL_VALUECHANGE and not hasattr(self, 'ENABLE_SCROLLWHEEL_VALUECHANGE'):
			return
		_OrigQComboBox.wheelEvent(self, event)

# ......................................................................................

# QMessageBOxes can be parented to all sorts of silly things in PyQt4, like menus,
#  but this will cause instant crashes in PySide2. So let's try to avoid that

_qmsg_info     = QMessageBox.information
_qmsg_warn     = QMessageBox.warning
_qmsg_critical = QMessageBox.critical
_qmsg_question = QMessageBox.question
"""
class QMessageBox(QMessageBox):

	@classmethod
	def _doDingDong(self, parent, func, *args, **kwargs):
		if isinstance(parent, QMenu):
			_qshot.RAISE_HELL('parent is QMenu')
		return func(parent, *args, **kwargs)

	@classmethod
	def information(cls, parent, *args, **kwargs):
		return cls._doDingDong(parent, _qmsg_info, *args, **kwargs)

	@classmethod
	def warning(cls, parent, *args, **kwargs):
		return cls._doDingDong(parent, _qmsg_warn, *args, **kwargs)
	warn = warning

	@classmethod
	def critical(cls, parent, *args, **kwargs):
		return cls._doDingDong(parent, _qmsg_critical, *args, **kwargs)

	@classmethod
	def question(cls, parent, *args, **kwargs):
		return cls._doDingDong(parent, _qmsg_question, *args, **kwargs)

if 'dev' in __file__.lower():
	class QWidget(QWidget):
		def __repr__(self):
			address = str(hex(id(self)).upper().replace('X', 'x'))[0:-1]
			if hasattr(self, 'objectName'):
				return "<%s '%s' object at %s>" % (
					self.__class__.__name__.replace(
						'qshot.qt.QtGui', 'QtGui'
						).replace(
							'qshot.qt.QtWidgets', 'QtWidgets'
							),
					self.objectName(),
					address
				)
			else:
				return "<%s object at %s>" % (self.__class__.__name__, address)
"""