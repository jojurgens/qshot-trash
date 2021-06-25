__all__ = ['LabelWithMenu', 'RotatedLabel', 'FlatHoverButt',
           'createIconButton', 'createCommandButton']
from qshot.qt import QtGui, QtCore, Qt

class LabelWithMenu(QtGui.QLabel):
	def setMenu(self, menu, window=None):
		self._menu = menu

	def contextMenuEvent(self, event):
		self._menu.exec_(event.globalPos())

class RotatedLabel(QtGui.QLabel):
	def __init__(self, text, direction=-90):
		super(RotatedLabel, self).__init__(text)
		self.text = text
		self.setFixedHeight(self.width())
		self.setFixedWidth(20)
		self.direction = direction

	def paintEvent(self, event):
		painter = QtGui.QPainter(self)
		#painter.setPen(QtGui.QColor(111,12,213))
		painter.setPen(QtGui.QColor(200,200,200))
		if self.direction==-90:
			painter.translate(20, self.height())
		painter.rotate(self.direction)
		painter.drawText(0, 0, self.text)
		painter.end()

class FlatHoverButt(QtGui.QPushButton):
	def __init__(self, parent, text='', tip='', icon=None, width=0, objectName='', parentLayout=None):
		super(FlatHoverButt, self).__init__(parent)
		self.setFlat(True)
		self.setMouseTracking(True)
		self.setFocusPolicy(Qt.NoFocus)
		if text:
			self.setText(text)
		if tip:
			self.setToolTip(tip)
			self.setStatusTip(tip)
		if icon:
			self.setIcon(icon)
		if width:
			self.setMinimumWidth(width)
			self.setMaximumWidth(width)
		if objectName:
			self.setObjectName(objectName)
		if parentLayout is not None:
			parentLayout.addWidget(self)

	def enterEvent(self, e):
		super(FlatHoverButt, self).enterEvent(e)
		self.setFlat(False)

	def leaveEvent(self, e):
		super(FlatHoverButt, self).leaveEvent(e)
		self.setFlat(True)


def createIconButton(owner, layout, text, iconPath, signal=None,
                    flat=True, iconWidth=16, iconHeight=16, enabled=True, tooltip='',
                    width=None, height=None, focusPolicy=Qt.NoFocus, objectName=''):
	#self._log.debug('')
	from qshot.qt.widgets.misc import FlatHoverButt
	button = FlatHoverButt(owner)
	button.setText(text)

	if iconPath:
		button.setIcon(QtGui.QIcon(iconPath))
		button.setIconSize(QtCore.QSize(iconWidth, iconHeight))

	if layout is not None:
		layout.addWidget(button)

	if signal is not None:
		button.clicked[bool].connect(signal)

	button.setFlat(flat)
	button.setEnabled(enabled)
	button.setObjectName(objectName)

	if width:
		button.setMinimumWidth(width)
		button.setMaximumWidth(width)
	if height:
		button.setMinimumHeight(height)
		button.setMaximumHeight(height)

	if tooltip:
		button.setToolTip(tooltip)
		button.setStatusTip(tooltip)
	return button

def createCommandButton(parent, text, callback, icon=None, toolTip='', flat=True,
						objectName='', enabled=True):
	if flat:
		b = widgets.FlatHoverButt(parent)
	else:
		b = QtGui.QPushButton()
	if objectName:
		b.setObjectName(objectName)
	b.clicked.connect(callback)
	#b.setFlat(True)
	b.setText(text)
	if toolTip:
		b.setToolTip(toolTip)
		b.setStatusTip(toolTip)
	if icon:
		b.setIcon(icon)
	if parent and hasattr(parent, 'addWidget'):
		parent.addWidget(b)
	b.setEnabled(enabled)
	return b

def createSpacer(parent, width, height, expanding):
	sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
	if isinstance(parent, QtGui.QToolBar):
		spacer = QtGui.QWidget(parent)
		spacer.setSizePolicy(sizePolicy, QtGui.QSizePolicy.Fixed)
		if parent:
			parent.addWidget(spacer)
	else:
		spacer = QtGui.QSpacerItem(width, height, sizePolicy)
		if parent:
			parent.addItem(spacer)
	return spacer

class MenuWithTips(QtGui.QMenu):
	def __init__(self, *args, **kwargs):
		super(MenuWithTips, self).__init__(*args, **kwargs)
		self.hovered.connect(self.showActionToolTip)

	def showActionToolTip(self, action):
		# Same
		tip = action.toolTip()
		if tip and tip != action.text():
			desktop = QtGui.QApplication.desktop()
			geometry = desktop.screenGeometry(self)

			pos = QtGui.QCursor.pos()
			menuGlobalPos = action.parent().mapToGlobal(QtCore.QPoint(0, 0))

			actionGeo = action.parent().actionGeometry(action)
			actionGeo = action.parent().mapToGlobal(QtCore.QPoint(actionGeo.x(), actionGeo.y()))

			availableSpace = geometry.width() - (menuGlobalPos.x() + self.width())
			tipFont = QtGui.QToolTip.font()
			metrics = QtGui.QFontMetrics(tipFont)
			textWidth = sorted([metrics.width(x) for x in tip.split('\n')])[-1]
			if availableSpace < textWidth:
				pos = QtCore.QPoint(actionGeo.x() - textWidth - 10, actionGeo.y() - 20)
			else:
				pos = QtCore.QPoint(actionGeo.x()+self.rect().width(), actionGeo.y() - 20)

			if tip != action.text() and tip+'...' != action.text():
				QtGui.QToolTip.showText(pos, tip,
			                            action.parent(),
			                            action.parent().actionGeometry(action))

