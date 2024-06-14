from qshot.qt import QtGui, QtCore, Qt, _PYQT4
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons


def __QtWidgets(): pass


class ToggleOrientationSplitter(QtGui.QSplitter):
	orientationChanged = QtCore.Signal(int)

	def __init__(self, parent, app, objectName,
				 defaultOrientation=Qt.Horizontal,
				 stretchFactor=None):
		super(ToggleOrientationSplitter, self).__init__(parent)
		self.app = app
		self.setObjectName(objectName)

		prefs = self.app.preferences(self.objectName())
		orientation = prefs.get('split', defaultOrientation)
		if _PYQT4:
			self._orientation = orientation
		else:
			self._orientation = (
				Qt.Orientation.Vertical
				if orientation  in (Qt.Orientation.Vertical, 2)
				else Qt.Orientation.Horizontal
			)
		self.setOrientation(self._orientation)

##		if stretchFactor:
##			self.setStretchFactor(*stretchFactor)

	def createHandle(self):
		class SplitterHandle(QtGui.QSplitterHandle):
			def __init__(self, orientation,  parent):
				super(SplitterHandle, self).__init__(orientation, parent)
				palette = self.palette()
				palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
				self.setPalette(palette)
		return SplitterHandle(self._orientation, self)

	def contextMenuEvent(self, event):
		menu = QtGui.QMenu(self)
		if self.orientation()==Qt.Horizontal:
			#   QMenu.addAction(QIcon, QString, callable, QKeySequence shortcut=0) -> QAction """
			menu.addAction(qicons.arrow.thin_down_12.QIcon, 'Horizontal Split', self.setVertical)
		else:
			menu.addAction(qicons.arrow.thin_right_12.QIcon, 'Vertical Split', self.setHorizontal)
		menu.exec_(self.mapToGlobal(event.pos()))

	def setHorizontal(self, *x):
		self.setOrientation(Qt.Horizontal)
		self.savePreference({'split': Qt.Horizontal})
		self.orientationChanged.emit(Qt.Horizontal)

	def setVertical(self, *x):
		self.setOrientation(Qt.Vertical)
		self.savePreference({'split': Qt.Vertical})
		self.orientationChanged.emit(Qt.Vertical)

	def toggleOrientation(self):
		if self.orientation()==Qt.Vertical:
			self.setHorizontal()
		else:
			self.setVertical()

	def preferences(self):
		return self.app.preferences(self.objectName())

	def savePreference(self, data):
		self.app.save_preferences(self.objectName(), data)


class _NoteScrollArea(QtGui.QScrollArea):
	def show(self):
		super(_NoteScrollArea, self).show()
	def hide(self):
		super(_NoteScrollArea, self).hide()
	def setVisible(self, state):
		super(_NoteScrollArea, self).setVisible(state)


class _NoteWidget(qtw.Widget):
	##def show(self):
	##	super(_NoteWidget, self).show()
	##def hide(self):
	##	super(_NoteWidget, self).hide()
	##def setVisible(self, state):
	##	super(_NoteWidget, self).setVisible(state)

	def setObjectName(self, name):
		super(_NoteWidget, self).setObjectName(name)
		if isinstance(self, QtGui.QGroupBox):
			self.setTitle(name)

	def setMinimumSize(self, size):
		if isinstance(self, QtGui.QGroupBox):
			size = QtCore.QSize(size.width(), size.height()+50)
		super(_NoteWidget, self).setMinimumSize(size)


class _NoteButton(QtGui.QPushButton):
	def show(self):
		super(_NoteButton, self).show()
	def hide(self):
		super(_NoteButton, self).hide()
	def setVisible(self, state):
		super(_NoteButton, self).setVisible(state)


class _NoteRadioButton(QtGui.QRadioButton):
	def show(self):
		super(_NoteRadioButton, self).show()
	def hide(self):
		super(_NoteRadioButton, self).hide()
	def setVisible(self, state):
		super(_NoteRadioButton, self).setVisible(state)


class _NoteComboBox(QtGui.QComboBox):
	def show(self):
		super(_NoteComboBox, self).show()
	def hide(self):
		super(_NoteComboBox, self).hide()
	def setVisible(self, state):
		super(_NoteComboBox, self).setVisible(state)


class _NoteLabel(QtGui.QLabel):
	def show(self):
		super(_NoteLabel, self).show()
	def hide(self):
		super(_NoteLabel, self).hide()
	def setVisible(self, state):
		super(_NoteLabel, self).setVisible(state)


class _widgetOrQGroup_GROUP(QtGui.QGroupBox):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_GROUP, self).__init__(parent)
		if name:
			self.setTitle(name)
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)


class _widgetOrQGroup_WIDGET(QtGui.QWidget):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_WIDGET, self).__init__(parent)
		if name:
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)

	def setTitle(self, x):
		pass



QGROUPS = False
if QGROUPS:
	_widgetOrQGroup = _widgetOrQGroup_GROUP
else:
	_widgetOrQGroup = _widgetOrQGroup_WIDGET