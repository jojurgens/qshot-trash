#!/usr/bin/env python
# $RCSfile: imageviewer.py,v $ $Revision: 527a78cd8251 $ $Date: 2010/10/18 20:47:58 $

"""
Adapted from http://tpgit.github.io/MDIImageViewer/introduction.html.
Dont know the license.
"""
import imageviewer as im
from qshot.qt import QtCore, QtGui, Qt

# ====================================================================

class SynchableGraphicsView(im.SynchableGraphicsView):

	def mousePressEvent(self, event):
		self.parent().raise_()
		self.cursorInResizeArea()
		self._mousePressPos = self.mapToScene(event.pos())
		if event.button()==Qt.RightButton:
			self.mousePressPos = event.pos().x()
			#self.wheelNotches.emit(event.delta() / 240.0)
		else:
			self.__mousePressPos = event.globalPos()
			self.__mouseMovePos = event.globalPos()
			super(SynchableGraphicsView, self).mousePressEvent(event)

	def mouseReleaseEvent(self, event):
		self.mousePressPos = None
		super(SynchableGraphicsView, self).mouseReleaseEvent(event)

	def cursorInResizeArea(self):
		vp = self.viewport()
		globalPos = self.viewport().mapToGlobal(self.viewport().pos())
		x, y = globalPos.x(), globalPos.y()
		w,h = vp.width(), vp.height()
		#globalRect = QtCore.QRect(globalPos.x(), globalPos.y(), vp.width(), vp.height())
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
		qapp = QtGui.QApplication
		#print('button:', qapp.mouseButtons()==Qt.LeftButton)
		#print('altkey:', qapp.keyboardModifiers() == QtCore.Qt.AltModifier)
		#print('leftright:', qapp.mouseButtons()==Qt.LeftButton|Qt.RightButton)
		if qapp.mouseButtons() == Qt.LeftButton|Qt.RightButton:
			distanceTravelled = (event.globalPos().x() - self.__mouseMovePos.x(),
			                     event.globalPos().y() - self.__mouseMovePos.y())

			#print 'KJKJKJJK'
			#currSize = parent.width(), parentHeight()
			parent = self.parent()
			parent.resize(parent.width()  + distanceTravelled[0],
			              parent.height() + distanceTravelled[1],
			              )
			self.__mouseMovePos = event.globalPos()

		elif self.mousePressPos is not None: # right click zoom
			distanceTravelled = event.pos().x() - self.mousePressPos
			print ('distanceTravelled =',event.pos().x() - self.mousePressPos)
##			if distanceTravelled > 0:
			self.wheelNotches.emit(0.02 * distanceTravelled)
##			#else:
##			   self.wheelNotches.emit(-0.1)
			self.mousePressPos  = event.pos().x()

		elif (qapp.mouseButtons()==Qt.LeftButton
		     and qapp.keyboardModifiers() in (QtCore.Qt.AltModifier, Qt.ControlModifier))\
		     or qapp.mouseButtons()==Qt.MiddleButton:
			super(SynchableGraphicsView, self).mouseMoveEvent(event)

		elif event.buttons() == QtCore.Qt.LeftButton:
			# adjust offset from clicked point to origin of widget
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
##			print (winPos.x(), distanceTravelled[0])
##			win.move(winPos.x()+distanceTravelled[0],
##			         winPos.y()+distanceTravelled[1])


class ImageViewer(im.ImageViewer):
	"""Image Viewer than can pan & zoom images (|QPixmap|\ s)."""
	_QGraphicsView_class = SynchableGraphicsView
	def __init__(self, *args, **kwargs):
		self._isResizing = False
		super(ImageViewer, self).__init__(*args, **kwargs)

	def event(self, event):
		TOOLTIP = False
		WINDOW_DRAGBORDER = 15

		def click_is_within_resize_area(event):
			return event.x() > (self.width() - WINDOW_DRAGBORDER) \
			       or event.y() > (self.height() - WINDOW_DRAGBORDER)

		if event.type() == QtCore.QEvent.MouseButtonPress:
			self._isResizing = click_is_within_resize_area(event)

			self.startResize = self.width(), self.height()
			self.initialNigger = self.width()-event.x(), self.height()-event.y()
			self.isResizeing = click_is_within_resize_area(event)
			#event.x(), event.y()
			print 'MainWindow.press', event.x(), event.y()

		elif event.type() == QtCore.QEvent.MouseButtonRelease:
			self._isResizing = False

		elif event.type() == QtCore.QEvent.MouseMove:
			if not self._isResizing:
				return super(MainWindow, self).event(event)
			#if self.startResize is None:
			#	return super(MainWindow, self).event(event)
			rect = self.rect()
			width, height = self.width(), self.height()
			x, y = event.x(), event.y()

			resizeWidth = True#(x > width-WINDOW_DRAGBORDER)
			resizeHeight = True# = (y > height-WINDOW_DRAGBORDER)
			self._previousSize = self.width(), self.height()

			if TOOLTIP:
				tooltiptext = ('global X: %04f, global Y: %04f\n'
			                   'start X: %i, start Y: %i\n'
			                   'nigger X: %i, nigger Y: %i\n'
			                   'current X: %i, current Y: %i\n'
			                   'width: %i, height: %i\n'
			                   'resizeWidth/Height: %s/%s\n'
			                   'previousSize: %s\n')\
			                   % (event.globalX(), event.globalY(),
			                      self.startResize[0], self.startResize[1],
			                      self.initialNigger[0], self.initialNigger[1],
			                      x,y,width,height, resizeWidth, resizeHeight, self._previousSize
			                  )
			newWidth = width
			newHeight = height

			widthChange = x - self.initialNigger[0]
			#prinxt 'is:',x, 'was:', self.startResize[0], 'change:', widthChange, 'full:',self._previousSize[0]
			#prinxt widthChange, self.initialNigger

			if resizeWidth:
				if x < self._previousSize[0]:
					newWidth = newWidth - (self._previousSize[0]-x) + self.initialNigger[0]
				elif x > self._previousSize[0]:
					newWidth = newWidth + (x-self._previousSize[0]) + self.initialNigger[0]

			if resizeHeight:
				if x < self._previousSize[1]:
					newHeight = newHeight - (self._previousSize[1]-y) + self.initialNigger[1]
				elif x > self._previousSize[1]:
					newHeight = newHeight + (y-self._previousSize[1]) + self.initialNigger[1]
			self.resize(newWidth, newHeight)

			if TOOLTIP:
				tooltiptext += 'new width/height: %i/%i' % (newWidth, newHeight)
				QtGui.QToolTip.hideText() #Hide the old tooltip, so that it can move
				QtGui.QToolTip.showText(event.globalPos(), tooltiptext, self)
		return super(ImageViewer, self).event(event)

FUCKLAYOUT = True
class WhiteBoard(QtGui.QMainWindow):
	def __init__(self, parent=None, fuckLayout=False):
		super(WhiteBoard, self).__init__(parent)
		self.setAttribute(Qt.WA_TranslucentBackground, True);
		self.setWindowFlags(QtCore.Qt.CustomizeWindowHint)
		self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
		self.fuckLayout = fuckLayout
		if fuckLayout:
			wid = QtGui.QWidget(self)
			self.lay = QtGui.QHBoxLayout(wid)
			wid.setLayout(self.lay)
			self.setCentralWidget(wid)
		self._viewers = []
		self.currentPos = 0

	def show(self):
		geo = QtGui.QDesktopWidget().screenGeometry()
		self.resize(geo.width(), geo.height())
		self.move(0,0)
		super(WhiteBoard, self).show()

	def addImage(self, path):
		viewer = ImageViewer(self, path.replace('/','\\'))

##		viewer.setWindowFlags(QtCore.Qt.FramelessWindowHint)
##		viewer.setAttribute(QtCore.Qt.WA_TranslucentBackground)
##		viewer._view.setWindowFlags(QtCore.Qt.FramelessWindowHint)
##		viewer._view.setAttribute(QtCore.Qt.WA_TranslucentBackground)
		viewer.setFrameShape(QtGui.QFrame.NoFrame)
		viewer._view.setFrameShape(QtGui.QFrame.NoFrame)
		viewer.setStyleSheet("background: transparent")
		viewer._view.setStyleSheet("background: transparent")
		viewer._view.setStyleSheet("background: transparent")
		#viewer.setFrameShape(QtGui.QFrame.NoFrame)

		viewer.enableHandDrag(True)
		viewer.move(666+self.currentPos, 222+self.currentPos)
		viewer.resize(500,300)
		self.currentPos += 50
		self._viewers.append(viewer)
		if self.fuckLayout:
			self.lay.addWidget(viewer)
			self.fitFuckers()

	def paintEvent(self, event):
		painter = QtGui.QPainter()
		painter.begin(self)

		pen = QtGui.QPen(QtGui.QColor('red'))
		painter.setPen(pen)
		font = QtGui.QFont()#'Arial')
		font.setPixelSize(20)
		painter.setFont(font)

		painter.drawText(200, 200, str(self))
		super(WhiteBoard, self).paintEvent(event)

	def fitFuckers(self):
		#QtGui.QApplication.processEvents()
		for v in self._viewers:
			pixmap = v._scene.items()[0].pixmap()
			w,h = pixmap.width(), pixmap.height()
			factor = (pixmap.width()/720.0)
			v.resize((pixmap.width() / factor)-30,
		             (pixmap.height() / factor)-30)
			v.fitWidth()


# tank
##	def _fit_screen_geometry(self):
##		# Compute the union of all screen geometries, and resize to fit.
##		desktop = QtGui.QApplication.instance().desktop()
##		workspace_rect = QtCore.QRect()
##		for i in range(desktop.screenCount()):
##			workspace_rect = workspace_rect.united(desktop.screenGeometry(i))
##		self.setGeometry(workspace_rect)

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = WhiteBoard(None, False)
	widget.addImage(r"S:\pipeline\qshot_storage2\attachments\kutoppen\Assetfile\17593\kutoppen_look_still01.jpeg")
	widget.addImage(r"S:\pipeline\qshot_storage2\attachments\kutoppen\Assetfile\16613\Kutoppen_concept_karakterer.jpg")
	widget.addImage(r"S:\pipeline\qshot_storage2\attachments\kutoppen\Assetfile\16614\livingroom_clean.jpg")
	widget.addImage(r"S:\pipeline\qshot_storage2\attachments\kutoppen\Assetfile\16616\Saeter_aa_02.jpg")
	widget.show()
	app.exec_()
##	mainWindow = QtGui.QMainWindow()
##	mainWindow.setAttribute(Qt.WA_TranslucentBackground, True);
##	mainWindow.setWindowFlags(QtCore.Qt.CustomizeWindowHint)
##	mainWindow.setWindowFlags(QtCore.Qt.FramelessWindowHint)
##
##	viewer = ImageViewer(mainWindow,
##	                     pixmap = r"S:\pipeline\qshot_storage2\attachments\kutoppen\Assetfile\17593\kutoppen_look_still01.jpeg",
##	                     name = "View 1",
##	                     parentedToMainWindow=False)
##	viewer.enableHandDrag(True)
##	viewer.resize(500,300)
##	#viewer.setStyleSheet('border-image:none;')
##	#viewer.setAttribute(Qt.WA_TranslucentBackground, True);
##	#viewer.setWindowFlags(QtCore.Qt.CustomizeWindowHint)
##	#viewer.setWindowFlags(QtCore.Qt.FramelessWindowHint)
##	#viewer.show()



	viewer2 = ImageViewer(mainWindow,
	                     pixmap = r"S:\pipeline\qshot_storage2\attachments\kutoppen\Assetfile\16613\Kutoppen_concept_karakterer.jpg",
	                     name = "View 1",
	                     parentedToMainWindow=False)
	viewer2.enableHandDrag(True)
	viewer2.resize(500,300)
	viewer2.move(0, 100)
	#viewer2.setStyleSheet('border-image:none;')
	#viewer2.setAttribute(Qt.WA_TranslucentBackground, True);
	#viewer2.setWindowFlags(QtCore.Qt.CustomizeWindowHint)
	#viewer2.setWindowFlags(QtCore.Qt.FramelessWindowHint)
	#viewer2.show()
	geo = QtGui.QDesktopWidget().screenGeometry()
	mainWindow.show()

	mainWindow.resize(geo.width(), geo.height())
	mainWindow.move(0,0)
	app.exec_()