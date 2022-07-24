"""
A resizable and movable widget.

http://qt-project.org/forums/viewthread/24104/#111591
"""
from __future__ import print_function

from PyQt4 import QtGui,QtCore
Qt = QtCore.Qt


class ResizableFrame(QtGui.QFrame):
	def __init__(self, parent,
	             movable = True,
	             realResize = True,
	             left = True,
	             right = True,
	             top = True,
	             bottom = True):
		super(ResizableFrame, self).__init__(parent)
		self.setMouseTracking(True)
		self.setMinimumHeight(50)
		self._leftButtonPressed = False
		self._left = left
		self._right = right
		self._up = top
		self._down = bottom
		self._realResize = 0
		self.setMinimumWidth(22)

		self._movable = movable


	def mousePressEvent(self, event):
		if event.button() == Qt.LeftButton:
			self._startPosition = event.pos()
			self._dragStartGeometry = self.geometry()
			self._dragStartWidth = self.width()
			self._leftButtonPressed = True
		super(ResizableFrame, self).mousePressEvent(event)


	def mouseReleaseEvent(self, event):
		self._leftButtonPressed = False
		super(ResizableFrame, self).mouseReleaseEvent(event)


	def mouseMoveEvent(self, event):
		if not self._leftButtonPressed:
			# No drag, just change the cursor and return
			if self._left and self._up \
			   and event.x() <= 3 and event.y() <= 3:
				self._startPos = 'topleft'
				self.setCursor(Qt.SizeFDiagCursor)

			elif self._left and self._down\
			    and event.x() <= 3 and event.y() >= self.height() - 3:
					self._startPos = 'bottomleft'
					self.setCursor(Qt.SizeFDiagCursor)

			elif self._right and self._up \
			     and event.x() >= self.width() - 3 and event.y() <= 3:
				self._startPos = 'topright'
				self.setCursor(Qt.SizeBDiagCursor);

			elif self._right and self._down \
			     and event.x() >= self.width() - 3 and event.y() >= self.height() - 3:
				self._startPos = 'bottomright'
				self.setCursor(Qt.SizeFDiagCursor);

			elif self._left and event.x() <= 3:
				self._startPos = 'left'
				self.setCursor(Qt.SizeHorCursor);

			elif self._right and event.x() >= self.width() - 3:
				self._startPos = 'right'
				self.setCursor(Qt.SizeHorCursor);

			elif self._up and event.y() <= 3:
				self._startPos = 'top'
				self.setCursor(Qt.SizeVerCursor);

			elif self._down and event.y() >= self.height() - 3:
				self._startPos = 'bottom'
				self.setCursor(Qt.SizeVerCursor);

			elif self._movable:
				self._startPos = 'move'
				self.setCursor(Qt.SizeAllCursor);

			else:
				self._startPos = ''
				self.setCursor(Qt.ArrowCursor);

			return  # event.button != Qt.LeftButton

		else:
			dragStartGeo, dragStartPos = self._dragStartGeometry, self._startPosition

			if self._startPos == 'topleft':
				self.setGeometry(dragStartGeo.left() - (dragStartPos.x() - event.x()),
				                 dragStartGeo.top() - (dragStartPos.y() - event.y()),
				                 dragStartGeo.width() + (dragStartPos.x() - event.x()),
				                 self.height() + (dragStartPos.y() - event.y()));
				self._dragStartGeometry = self.geometry()

			elif self._startPos == 'bottomleft':
				self.setGeometry(dragStartGeo.left() - (dragStartPos.x() - event.x()),
				                 dragStartGeo.top(),
				                 dragStartGeo.width() + (dragStartPos.x() - event.x()),
				                 event.y());
				self._dragStartGeometry = self.geometry()

			elif self._startPos == 'topright':
				self.setGeometry(dragStartGeo.left(),
				                 dragStartGeo.top() - (dragStartPos.y() - event.y()),
				                 event.x(),
				                 self.height() + (dragStartPos.y() - event.y()));
				self._dragStartGeometry = self.geometry()

			elif self._startPos == 'bottomright' and self._right:
				self.setGeometry(dragStartGeo.left(),
				                 dragStartGeo.top(),
				                 event.x(),
				                 event.y());

			elif self._startPos == 'left' and self._left:
				self.setGeometry(dragStartGeo.left() - (dragStartPos.x() - event.x()),
						             dragStartGeo.top(),
						             dragStartGeo.width() + (dragStartPos.x() - event.x()),
						             self.height());
				self._dragStartGeometry = self.geometry()
				self._dragStartWidth = self.width()

			if self._startPos == 'right' and self._right:
				if self._realResize:
					print(self._dragStartWidth, (event.x() - self._dragStartWidth))
					self._dragStartWidth += (event.x() - self._dragStartWidth)
					self.setFixedWidth(self._dragStartWidth)
					QtGui.QApplication.processEvents()
				else:
					print('right, setGeometry x/w: %s/%s, geo.left: %s, geo top: %s, h: %s' % (event.x(),
					                                                                        self.width(),
					                                                                      dragStartGeo.left(),
					                                                                      dragStartGeo.top(),
					                                                                      self.height()))

					self.setGeometry(dragStartGeo.left(),
					                 dragStartGeo.top(),
					                 event.x(),
					                 self.height());
					#self._dragStartGeometry = self.geometry()
##					QtGui.QApplication.pro2cessEvents()
##				self._dragStartWidth = self.width()

			elif self._startPos == 'top' and self._up:
				self.setGeometry(dragStartGeo.left(),
				                 dragStartGeo.top() - (dragStartPos.y() - event.y()),
				                 dragStartGeo.width(),
				                 self.height() + (dragStartPos.y() - event.y()));
				self._dragStartGeometry = self.geometry()

			elif self._startPos == 'bottom' and self._down:
				self.setGeometry(dragStartGeo.left(),
				                 dragStartGeo.top(),
				                 self.width(),
				                 event.y());

			elif self._startPos == 'move' and self._movable:
				self.setGeometry(dragStartGeo.left() - (dragStartPos.x() - event.x()),
				                 dragStartGeo.top() - (dragStartPos.y() - event.y()),
				                 self.width(),
				                 self.height());
				self._dragStartGeometry = self.geometry()

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QHBoxLayout()
	frame1 = ResizableFrame(left=False, top=False, bottom=False, realResize=True)
	frame2 = ResizableFrame(left=False, top=False, bottom=False, realResize=True)

	layout.addWidget(QtGui.QLabel('a'))
	layout.addWidget(frame1)
	layout.addWidget(frame2)
	layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed))
	frame1.setStyleSheet('background-color:blue')
	frame2.setStyleSheet('background-color:green')
	layout.addWidget(QtGui.QLabel('b'))
	layoutMain = QtGui.QVBoxLayout(mainWidget)
	layoutMain.addLayout(layout)
	layoutMain.addWidget(QtGui.QPushButton('ssss'))
	mainWidget.resize(400, 100)

	mainWidget.show()
	qapp.exec_()