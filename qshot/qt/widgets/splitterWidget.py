import qshot
from qshot.qt import QtGui, QtCore, Qt

class SplitterWidget(QtGui.QPushButton):
	def __init__(self, parent, objectName='', stateful=True):
		"""Creates a button that emulates a QSplitter. Moving it will resize the parent widget"""
		super(SplitterWidget, self).__init__(parent)
		self.setMouseTracking(True)
		self._mouseDown = False
		self._mouseOver = False
		self._stateful = stateful
		self._shown = False
		self._currentCursor = None
		self._WIDGETNAMEX = objectName
		self.setObjectName(objectName)
		self.setFlat(True)
		self.setFixedHeight(10)
		self.setFocusPolicy(Qt.NoFocus)

	def paintEvent(self, event):
		super(SplitterWidget, self).paintEvent(event)
		# FIXME MAYA:
		#TypeError: 'PySide2.QtWidgets.QPushButton.paintEvent' called with wrong argument types:
		painter = QtGui.QPainter(self)
		painter.save()
		color = [(155,155,155),(40,40,40)][self._mouseOver]
		pen = QtGui.QPen(QtGui.QColor(*color),1, Qt.DotLine)
		painter.setPen(pen)
		r = self.rect()
		if self._mouseOver:
			highlightRect = QtCore.QRect(r.x(),r.y()+3, r.width(),6)
			painter.fillRect(highlightRect, QtGui.QBrush(QtGui.QColor(166,166,166)))
		painter.drawRect(r.x()+(r.width()/4), r.y()+5,
	                     (r.width()/4)*2, 1)
		painter.restore()

	def setParentHeight(self, height):
		self.parent().content.setFixedHeight(height)

	def enterEvent(self, event):
		self._mouseOver = True
		self._currentCursor = self.cursor().shape()
		self.setCursor(Qt.SplitVCursor)

	def leaveEvent(self, event):
		self._mouseOver = False
		self.setCursor(self._currentCursor)

	def mousePressEvent(self, event):
		self._mouseDown = True
		self.daddyHeight = self.parent().height()
		self.seqListHeight = self.parent().content.height()
		self.startPos = self.cursor().pos().y()

	def mouseReleaseEvent(self, event):
		self._mouseDown = False

	def mouseMoveEvent(self, event):
		if self._mouseDown:
			change = self.startPos-self.cursor().pos().y()
			self.setParentHeight(self.seqListHeight - change)

	def showEvent(self, event):
		if not self._shown:
			self.apply_settings()
		self._shown = True
		super(SplitterWidget, self).showEvent(event)

	def apply_settings(self):
		settings = QtCore.QSettings(*qshot.__id__)\
		    .value('widgets///'+self.objectName(), {})
		parentHeight = settings.get('parentHeight')
		if parentHeight:
			self.setParentHeight(parentHeight)

	def save_settings(self):
		data = {'parentHeight': self.parent().content.height()}
		qsettings = QtCore.QSettings(*qshot.__id__)
		QtCore.QSettings(*qshot.__id__)\
		    .setValue('widgets///'+self.objectName(),  data)

##if __name__=='__main__':
##	qapp = QtGui.QApplication([])
##	mainWidget = QtGui.QWidget()
##	layout = QtGui.QVBoxLayout(mainWidget)
##	layout.addWidget(QtGui.QPushButton('A'))
##	w
##
##	layout.addWidget(widget)
##	qapp.exec_()