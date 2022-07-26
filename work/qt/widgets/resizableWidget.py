"""
A resizable and movable widget.

http://qt-project.org/forums/viewthread/24104/#111591
"""
from __future__ import print_function

from PyQt4 import QtGui,QtCore
from qshot.qsix import range2
Qt = QtCore.Qt

class ResizableWidget(QtGui.QFrame):
	def __init__(self, parent):
		super(ResizableWidget, self).__init__(parent)
		self.setMouseTracking(True)
		self.setMinimumHeight(50)
		self._leftButtonPressed = False
		self.setFixedWidth(66)

	def mousePressEvent(self, event):
		if event.button() == Qt.LeftButton:
			self._startPosition = event.pos()
			self._dragStartGeometry = self.geometry()
			self._dragStartWidth = self.width()
			self._leftButtonPressed = True
		super(ResizableWidget, self).mousePressEvent(event)


	def mouseReleaseEvent(self, event):
		self._leftButtonPressed = False
		super(ResizableWidget, self).mouseReleaseEvent(event)


	def mouseMoveEvent(self, event):
		if not self._leftButtonPressed:
			# No drag, just change the cursor and return
			if event.x() >= self.width() - 3:
				self._startPos = 'right'
				self.setCursor(Qt.SizeHorCursor)
			else:
				self._startPos = ''
				self.setCursor(Qt.ArrowCursor)

		elif self._startPos == 'right':
			#print self._dragStartWidth, (event.x() - self._dragStartWidth)
			self._dragStartWidth += (event.x() - self._dragStartWidth)
			self.setFixedWidth(self._dragStartWidth)

	def paintEvent(self, event):
		super(ResizableWidget, self).paintEvent(event)
		painter = QtGui.QPainter(self)
		r = self.rect()
		#x,y,w,h = self.rect().x(), self.rect().y()
		painter.drawText(self.rect(), Qt.AlignCenter | Qt.AlignVCenter, str(self.width()))



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	mainWidget.setFixedWidth(500)
	layout = QtGui.QHBoxLayout(mainWidget)

	def shitBangsResized(widget):
		print(frame1.width()+frame2.width()+frame3.width())

	boxes = []
	for i in range2(3):
		box = ResizableWidget(mainWidget)
		boxes.append(box)
		box.resized.connect(shitBangsResized)
	frame2 = ResizableWidget(mainWidget)
	frame3 = ResizableWidget(mainWidget)
	#remainingSpace = QtGui.QWidget()
	#remainingSpace.setFixedWidth(10)


	layout.addWidget(QtGui.QLabel('a'))
	layout.addWidget(frame1)
	layout.addWidget(frame2)
	layout.addWidget(frame3)
	layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed))
	layout.addWidget(remainingSpace)

	frame1.setStyleSheet('background-color:yellow')
	frame2.setStyleSheet('background-color:green')
	frame3.setStyleSheet('background-color:orange')
	remainingSpace.setStyleSheet('background-color:red')

	layout.addWidget(QtGui.QLabel('b'))
	mainWidget.resize(400, 100)

	mainWidget.show()
	qapp.exec_()