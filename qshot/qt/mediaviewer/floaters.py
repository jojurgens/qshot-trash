from __future__ import print_function
from __future__ import absolute_import
from __future__ import division
import os, sys
import os, sys
from qshot.qt import QtCore, QtGui, Qt, set_windows_app_id
import qshot.icons2 as qicons
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.qtwidgets2 as qtw2

from . import imageviewer as im

# Tried to refactor mouseButton stuff, but messed up
##class _NoChromeGraphicsView(im.SynchableGraphicsView):
##
##	def mousePressEvent(self, event):
##		self.parent().raise_()
##		self.cursorInResizeArea()
##		self._mousePressPos = self.mapToScene(event.pos())
##		if event.button()==Qt.RightButton:
##			self.rightMousePressPos = event.pos().x()
####			self.leftMousePressPos = None
##			self._leftMouseGlobalPressPos = None
##			self._leftMouseGlobalMovePos = None
####			self.wheelNotches.emit(event.delta() / 240.0)
##		else:
##			self.rightMousePressPos = None
##			self._leftMouseGlobalPressPos = event.globalPos()
##			self._leftMouseGlobalMovePos = event.globalPos()
##			super(_NoChromeGraphicsView, self).mousePressEvent(event)
#
### DEPR	def mouseMoveEvent(self, event):
####		resize = self.cursorInResizeArea()
####		if resize:
####			parent = self.parent()
####			if resize in ('left','right'):
####				distanceTravelled = event.pos().x() - self.rightMousePressPos
####				w,h = parent.width(), parent.height()
####				parent.resize(w+)
####		if event.button()==Qt.RightButton:
####		prinxt ('self.rightMousePressPos',self.rightMousePressPos)
##
### Alt Left zoom pathetic failure
####		elif (self.rightMousePressPos is not None
####		      or (qapp.mouseButtons()==Qt.LeftButton
####		          and qapp.keyboardModifiers() == Qt.AltModifier)): # right click zoom
####			mousePos = (self.rightMousePressPos
####			       if qapp.mouseButtons()==Qt.RightButton else self.leftMousePressPos)
####			distanceTravelled = event.pos().x() - mousePos
####			self.wheelNotches.emit(0.02 * distanceTravelled)
####			self.rightMousePressPos  = event.pos().x()
##
##	def mouseMoveEvent(self, event):
####		resize = self.cursorInResizeArea()
####		if resize:
####			parent = self.parent()
####			if resize in ('left','right'):
####				distanceTravelled = event.pos().x() - self.mousePressPos
####				w,h = parent.width(), parent.height()
####				parent.resize(w+)
####		if event.button()==Qt.RightButton:
####		prinxt ('self.mousePressPos',self.mousePressPos)
##		qapp = QtGui.QApplication
##		if qapp.mouseButtons() == Qt.LeftButton|Qt.RightButton:
##			distanceTravelled = (event.globalPos().x() - self._leftMouseGlobalMovePos.x(),
##			                     event.globalPos().y() - self._leftMouseGlobalMovePos.y())
##			parent = self.parent()
##			parent.resize(parent.width()  + distanceTravelled[0],
##			              parent.height() + distanceTravelled[1],
##			              )
##			self._leftMouseGlobalMovePos = event.globalPos()
##
##
##		elif self.rightMousePressPos is not None: # right click zoom
##			distanceTravelled = event.pos().x() - self.rightMousePressPos
##			self.wheelNotches.emit(0.02 * distanceTravelled)
##			self.rightMousePressPos = event.pos().x()
##
##
##		elif (qapp.mouseButtons()==Qt.LeftButton
##		     and qapp.keyboardModifiers() in (QtCore.Qt.AltModifier, Qt.ControlModifier))\
##		     or qapp.mouseButtons()==Qt.MiddleButton:
##			super(_NoChromeGraphicsView, self).mouseMoveEvent(event)
##
##		elif (qapp.mouseButtons()==Qt.LeftButton
##		     and qapp.keyboardModifiers() == Qt.ControlModifier)\
##		     or qapp.mouseButtons()==Qt.MiddleButton:
##			super(_NoChromeGraphicsView, self).mouseMoveEvent(event)
##
##		elif event.buttons() == QtCore.Qt.LeftButton:
##			# Adjust offset from clicked point to origin of widget
##			parent = self.parent()
##			currPos = parent.mapToGlobal(parent.pos())
##			globalPos = event.globalPos()
##			diff = globalPos - self._leftMouseGlobalMovePos
##			newPos = parent.mapFromGlobal(currPos + diff)
##			parent.move(newPos)
##
##			self._leftMouseGlobalMovePos = globalPos
####			distanceTravelled = (event.globalPos().x() - self.MOUSEPOSSOSO[0],
####			                     event.globalPos().y() - self.MOUSEPOSSOSO[1])
####			print('e.x: %i, start.x:%s' % (event.globalPos().x(),self.MOUSEPOSSOSO[0]))
####			win = self.parent()
####			winPos = win.pos()
####			print(winPos.x(), distanceTravelled[0])
####			win.move(winPos.x()+distanceTravelled[0],
####			         winPos.y()+distanceTravelled[1])

class _NoChromeGraphicsView(im.SynchableGraphicsView):

	def mousePressEvent(self, event):
		self.parent().raise_()
		self.cursorInResizeArea()
		self._mousePressPos = self.mapToScene(event.pos())
		if event.button()==Qt.RightButton:
			self.mousePressPos = event.pos().x()
##			self.wheelNotches.emit(event.delta() / 240.0)
		else:
			self.__mousePressPos = event.globalPos()
			self.__mouseMovePos = event.globalPos()
			super(_NoChromeGraphicsView, self).mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		self.mousePressPos = None
		super(_NoChromeGraphicsView, self).mouseReleaseEvent(event)

	def cursorInResizeArea(self):
		vp = self.viewport()
		globalPos = self.viewport().mapToGlobal(self.viewport().pos())
		x, y = globalPos.x(), globalPos.y()
		w,h = vp.width(), vp.height()
##		globalRect = QtCore.QRect(globalPos.x(), globalPos.y(), vp.width(), vp.height())
		x, y, w, h

		leftRect  = QtCore.QRect(x, y, 10,h)
		rightRect = QtCore.QRect(x + w - 10, y, 10,h)
		topRect   = QtCore.QRect(x, y, w, 10)
		bottomRect= QtCore.QRect(x, y+h-10, w, 10)

		if leftRect.contains(QtGui.QCursor.pos()):
			return 'left'
		if rightRect.contains(QtGui.QCursor.pos()):
			return 'right'
		if topRect.contains(QtGui.QCursor.pos()):
			return 'top'
		if bottomRect.contains(QtGui.QCursor.pos()):
			return 'bottom'

	def mouseMoveEvent(self, event):
##		resize = self.cursorInResizeArea()
##		if resize:
##			parent = self.parent()
##			if resize in ('left','right'):
##				distanceTravelled = event.pos().x() - self.mousePressPos
##				w,h = parent.width(), parent.height()
##				parent.resize(w+)
##		if event.button()==Qt.RightButton:
##		prinxt ('self.mousePressPos',self.mousePressPos)
		mouseButtons = QtGui.QApplication.mouseButtons()
		if mouseButtons == Qt.LeftButton|Qt.RightButton:
			distanceTravelled = (event.globalPos().x() - self.__mouseMovePos.x(),
			                     event.globalPos().y() - self.__mouseMovePos.y())
			parent = self.parent()
			parent.resize(parent.width()  + distanceTravelled[0],
			              parent.height() + distanceTravelled[1],
			              )
			self.__mouseMovePos = event.globalPos()

		elif self.mousePressPos is not None and mouseButtons!=Qt.MiddleButton:
			# right click zoom
			distanceTravelled = event.pos().x() - self.mousePressPos
##			print('distanceTravelled =',event.pos().x() - self.mousePressPos)
##			if distanceTravelled > 0:
			self.wheelNotches.emit(0.02 * distanceTravelled)
##			#else:
##			   self.wheelNotches.emit(-0.1)
			self.mousePressPos  = event.pos().x()

		elif mouseButtons==Qt.MiddleButton:
			# Trying to get pan towork with middle button. No big deal
			QtGui.QGraphicsView.mouseMoveEvent(self, event)

		elif (mouseButtons==Qt.LeftButton
		     and QtGui.QApplication.keyboardModifiers() in (QtCore.Qt.AltModifier, Qt.ControlModifier)):
			super(_NoChromeGraphicsView, self).mouseMoveEvent(event)

		elif event.buttons() == QtCore.Qt.LeftButton:
			# Adjust offset from clicked point to origin of widget
			parent = self.parent()
			currPos = parent.mapToGlobal(parent.pos())
			globalPos = event.globalPos()
			diff = globalPos - self.__mouseMovePos
			newPos = parent.mapFromGlobal(currPos + diff)
			parent.move(newPos)

			self.__mouseMovePos = globalPos
##			distanceTravelled = (event.globalPos().x() - self.MOUSEPOSSOSO[0],
##			                     event.globalPos().y() - self.MOUSEPOSSOSO[1])
##			print('e.x: %i, start.x:%s' % (event.globalPos().x(),self.MOUSEPOSSOSO[0]))
##			win = self.parent()
##			winPos = win.pos()
##			print(winPos.x(), distanceTravelled[0])
##			win.move(winPos.x()+distanceTravelled[0],
##			         winPos.y()+distanceTravelled[1])


GREY_BUTTON = """
QPushButton {
        padding: 3px;
        background: rgb(180,180,180, 220);
        color: rgb(40,40,40);
        border: solid 1px rgb(110,110,110);
        border-radius: 2px;
     }
    QPushButton::hover {background: orange; color: black;}
    QPushButton::checked {background: #4479BA; color: white;}"""

class NoChromeImageViewer(im.ImageViewer):
	_QGraphicsView_class = _NoChromeGraphicsView
	closeAll = QtCore.Signal()
	closeThis = QtCore.Signal(object)

	def __init__(self, *args, **kwargs):
		self._isResizing = False
		self._pixmap = qicons.actions.trash_blue.QPixmap
		self.mouseIsOver = None
		super(NoChromeImageViewer, self).__init__(*args, **kwargs)
		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.mainLayout.setSpacing(0)

		buttLay = QtGui.QHBoxLayout(self)
		buttLay.setSpacing(0)

		# Transparent button to preserve height
		butt = qtw2.PushButton(self, fixedHeight=22,
		                       styleSheet='background-color:transparent; border: solid 1px transparent',
		                       parentLayout=buttLay)

		buttLay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                  QtGui.QSizePolicy.Minimum))

		self.helpButton = qtw2.PushButton(self, text='Help',
		                                    clicked=self.showHelp,
		                                    fixedHeight = 22,
		                                    styleSheet = GREY_BUTTON,
		                                    hidden = True,
		                                    parentLayout=buttLay)
		buttLay.addWidget(QtGui.QLabel('  '))
		self.closeButton1 = qtw2.PushButton(self, text='Close',
		                                    clicked=lambda: self.closeThis.emit(self),
		                                    fixedHeight = 20,
		                                    hidden = True,
		                                    styleSheet = GREY_BUTTON,
		                                    parentLayout=buttLay)
		buttLay.addWidget(QtGui.QLabel(' '))
		self.closeButton2 = qtw2.PushButton(self, text='Close All',
		                                    clicked=self.closeAll,
		                                    fixedHeight = 22,
		                                    styleSheet = GREY_BUTTON,
		                                    hidden = True,
		                                    parentLayout=buttLay)
		self.mainLayout.insertLayout(0, buttLay)

	def enterEvent(self, event):
		for b in (self.closeButton1, self.closeButton2, self.helpButton):
			b.show()
		return super(NoChromeImageViewer, self).enterEvent(event)

	def leaveEvent(self, event):
		rect = self.rect()
		cursor = self.mapFromGlobal(QtGui.QCursor.pos())

		print('LEAVE - cursor: %s, rect: %s' % (cursor, rect))

		if cursor.x() > rect.width()-80 and cursor.y() < 25:
			# Don't do anything if mouse is in upper corner,
			# so that we can keep showing the Close buttons
			pass
		else:
			for b in (self.closeButton1, self.closeButton2, self.helpButton):
				b.hide()
		return super(NoChromeImageViewer, self).enterEvent(event)

	def event(self, event):
		TOOLTIP = True
		WINDOW_DRAGBORDER = 15

		def click_is_within_resize_area(event):
			return event.x() > (self.width() - WINDOW_DRAGBORDER) \
			       or event.y() > (self.height() - WINDOW_DRAGBORDER)

		if event.type() == QtCore.QEvent.MouseButtonPress:
			self._isResizing = click_is_within_resize_area(event)

			self._startResize = self.width(), self.height()
			self._initialSize = self.width()-event.x(), self.height()-event.y()
			self._isResizeing = click_is_within_resize_area(event)
##			print 'NoChromeImageViewer.press', event.x(), event.y()

		elif event.type() == QtCore.QEvent.MouseButtonRelease:
			self._isResizing = False

		elif event.type() == QtCore.QEvent.MouseMove:
			if not self._isResizing:
				return super(NoChromeImageViewer, self).event(event)
##			if self._startResize is None:
##				return super(NoChromeImageViewer, self).event(event)
			rect = self.rect()
			width, height = self.width(), self.height()
			x, y = event.x(), event.y()

			resizeWidth = True#(x > width-WINDOW_DRAGBORDER)
			resizeHeight = True # = (y > height-WINDOW_DRAGBORDER)
			self._previousSize = self.width(), self.height()

##			if TOOLTIP:
##				tooltiptext = ('global X: %04f, global Y: %04f\n'
##			                   'start X: %i, start Y: %i\n'
##			                   'initial X: %i, initial Y: %i\n'
##			                   'current X: %i, current Y: %i\n'
##			                   'width: %i, height: %i\n'
##			                   'resizeWidth/Height: %s/%s\n'
##			                   'previousSize: %s\n')\
##			                   % (event.globalX(), event.globalY(),
##			                      self._startResize[0], self._startResize[1],
##			                      self._initialSize[0], self._initialSize[1],
##			                      x,y,width,height, resizeWidth, resizeHeight, self._previousSize
			newWidth = width
			newHeight = height

			widthChange = x - self._initialSize[0]
##			prinxt 'is:',x, 'was:', self._startResize[0], 'change:', widthChange, 'full:',self._previousSize[0]
##			prinxt widthChange, self._initialSize

			if resizeWidth:
				if x < self._previousSize[0]:
					newWidth = newWidth - (self._previousSize[0]-x) + self._initialSize[0]
				elif x > self._previousSize[0]:
					newWidth = newWidth + (x-self._previousSize[0]) + self._initialSize[0]

			if resizeHeight:
				if x < self._previousSize[1]:
					newHeight = newHeight - (self._previousSize[1]-y) + self._initialSize[1]
				elif x > self._previousSize[1]:
					newHeight = newHeight + (y-self._previousSize[1]) + self._initialSize[1]
			self.resize(newWidth, newHeight)

			if TOOLTIP:
				tooltiptext += 'new width/height: %i/%i' % (newWidth, newHeight)
				QtGui.QToolTip.hideText() #Hide the old tooltip, so that it can move
				QtGui.QToolTip.showText(event.globalPos(), tooltiptext, self)
		return super(NoChromeImageViewer, self).event(event)

	def showHelp(self):
		text = """Move panel: Left mouse button.
Resize panel: Left + Right mouse button.
Zoom image: Right Mouse button
Pan Image: Control + Left Mouse button

Hotkeys...
F: Fit image to window
W: Fit width
H: Fit height
C: Center image
A: Actual size
"""
		QtGui.QMessageBox.information(self, 'Help', text,
		                              QtGui.QMessageBox.Ok)


class FloatersWindow(QtGui.QDialog):
	def __init__(self, parent=None, fuckLayout=False):
		super(FloatersWindow, self).__init__(parent)
		set_windows_app_id('FloatersWindow')

		self.setAttribute(Qt.WA_TranslucentBackground, True);
		#self.setWindowFlags(QtCore.Qt.CustomizeWindowHint | QtCore.Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
		self.setWindowFlags(QtCore.Qt.CustomizeWindowHint | QtCore.Qt.FramelessWindowHint)

		self.setWindowIcon(qicons.icons.gallery_grey.QIcon)
		self.setWindowTitle('Qshot Floaters')
##		self.stupidLayout = fuckLayout
##		if fuckLayout:
##			wid = QtGui.QWidget(self)
##			self.lay = QtGui.QHBoxLayout(wid)
##			wid.setLayout(self.lay)
##			self.setCentralWidget(wid)
		self._viewers = []
		self._images = []
		self.currentPos = 0

	def show(self):
		geo = QtGui.QDesktopWidget().screenGeometry()
		self.resize(geo.width(), geo.height())
		self.move(0,0)
		super(FloatersWindow, self).show()

	def close(self, deleteViewers=True):
		if deleteViewers:
			for v in self._viewers:
				v.hide()
				v.deleteLater()
			self._viewers = []
		super(FloatersWindow, self).close()

	def closeViewer(self, viewer):
		entry = self._viewers.index(viewer)
		self._viewers.pop(entry)
		self._images.pop(entry)
		viewer.close()
		if not self._viewers:
			super(FloatersWindow, self).close()

	def addImage(self, path):
		if path in self._images:
			return
		viewer = NoChromeImageViewer(self, path.replace('/','\\'))
		viewer.enableHandDrag(True)
		viewer.move(666+self.currentPos, 222+self.currentPos)
		viewer.resize(500,300)
		viewer.closeAll.connect(self.close)
		viewer.closeThis.connect(self.closeViewer)
		self.currentPos += 50
		self._viewers.append(viewer)
		self._images.append(path)
		viewer.show()
		viewer.raise_()
##		if self.stupidLayout:
##			self.lay.addWidget(viewer)
##			self.fitFuckers()


	def fitFuckers(self):
		for v in self._viewers:
			pixmap = list(v._scene.items())[0].pixmap()
			w,h = pixmap.width(), pixmap.height()
			factor = (pixmap.width()//720.0)
			v.resize((pixmap.width() // factor)-30,
		             (pixmap.height() // factor)-30)
			v.fitWidth()


# tank
##	def _fit_screen_geometry(self):
##		# Compute the union of all screen geometries, and resize to fit.
##		desktop = QtGui.QApplication.desktop()
##		workspace_rect = QtCore.QRect()
##		for i in range(desktop.screenCount()):
##			workspace_rect = workspace_rect.united(desktop.screenGeometry(i))
##		self.setGeometry(workspace_rect)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	images = sys.argv[1:]
	if not images:
		import qshot
		images = qshot.Path(qshot.PACKAGE_ROOT, 'splashscreens').files('*png')[:4]
		images = images[:10]

	widget = FloatersWindow(None, False)
	for img in images[:10]:
		widget.addImage(img)
	widget.show()
	sys.exit(qapp.exec_())
