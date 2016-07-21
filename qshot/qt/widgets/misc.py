from qshot.qt import QtGui, QtCore, Qt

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
	def __init__(self, parent, text='', tip='', icon=None, width=0, objectName=''):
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

	def enterEvent(self, e):
		super(FlatHoverButt, self).enterEvent(e)
		#self.setFlat(False)
		self.setStyleSheet('background-color: rgb(80,80,80); color: rgb(255,255,255);')

	def leaveEvent(self, e):
		super(FlatHoverButt, self).leaveEvent(e)
		self.setStyleSheet('')
		#self.setFlat(False)