#!/usr/bin/env python

"""
http://stackoverflow.com/questions/6542141/painting-using-pyqt

Just learning pyqt, but I modified the code to take care of the cursor
mismatch problem (and modified the openImage method to also keep the image
size in sync with the window)
"""

#############################################################################
##
## Copyright (C) 2010 Riverbank Computing Limited.
## Copyright (C) 2010 Nokia Corporation and/or its subsidiary(-ies).
## All rights reserved.
##
## This file is part of the examples of PyQt.
##
## $QT_BEGIN_LICENSE:BSD$
## You may use this file under the terms of the BSD license as follows:
##
## "Redistribution and use in source and binary forms, with or without
## modification, are permitted provided that the following conditions are
## met:
##   * Redistributions of source code must retain the above copyright
##     notice, this list of conditions and the following disclaimer.
##   * Redistributions in binary form must reproduce the above copyright
##     notice, this list of conditions and the following disclaimer in
##     the documentation and/or other materials provided with the
##     distribution.
##   * Neither the name of Nokia Corporation and its Subsidiary(-ies) nor
##     the names of its contributors may be used to endorse or promote
##     products derived from this software without specific prior written
##     permission.
##
## THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
## "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
## LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
## A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
## OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
## SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
## LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
## DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
## THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
## (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
## OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE."
## $QT_END_LICENSE$
##
#############################################################################



from qshot.qt import QtCore, QtGui, Qt
QSHOT = True
SHOW_TOOLBAR = True
SHOW_MENUS = False

FIX_SIZE_TINY_IMAGE = False

COLORS = [
    ('black',  (0, 0, 0), 'red'),
    ('white',  (255, 255, 255), 'red'),
    ('red',    (255, 0, 0), 'yellow'),
    ('yellow', (255, 255, 0), 'red'),
    ('green',  (0, 255, 0), 'red'),
    ('lightBlue', (85, 255, 255), 'red'),
    ('blue',   (0, 0, 255), 'red')
]
DEFAULT_COLOR = COLORS[2]
DEFAULT_PEN_WIDTH = 4

import qshot.entities.note.ui.scribble_toolbar_ui as scribble_toolbar_ui

class ScribbleArea(QtGui.QWidget):

	"""
	  this scales the image but it's not good, too many refreshes really mess it up!!!
	"""
	def __init__(self, parent):
		assert parent is not None
		super(ScribbleArea, self).__init__(parent)

		self.setAttribute(QtCore.Qt.WA_StaticContents)
		self.modified = False
		self.scribbling = False
		self.myPenWidth = DEFAULT_PEN_WIDTH
		self.myPenColor = QtGui.QColor(*DEFAULT_COLOR[1])
		imageSize = QtCore.QSize(500, 500)
#		self.image = QtGui.QImage()
		self.image = QtGui.QImage(imageSize, QtGui.QImage.Format_RGB32)
		self.lastPoint = QtCore.QPoint()

##	def openImage(self, fileName, refresh=False):
##		import qshot.qt.scribble_scratch as scratch
##		reloax(scratch)
##		scratch.openImage(self, fileName, refresh=False)

	def openImage(self, fileName, refresh=False):
		chromeHeight = 16 + 84
		chromeWidth = 16 * 2

		self.sourceImage = fileName
		availableGeometry = QtGui.QDesktopWidget().availableGeometry()
		#MAX_W, MAX_H = availableGeometry, 1057.0
		if availableGeometry.width() >= 1920:
			MAX_W, MAX_H = availableGeometry.width()-100, availableGeometry.height()-200
		else:
			MAX_W, MAX_H = 1500, 1000 # fix later

		pixmap = QtGui.QPixmap(fileName)
		w,h = pixmap.width(), pixmap.height()

		if w > MAX_W:
			#pixmap = pixmap.scaledToWidth(MAX_W)
			#w2,h2 = pixmap.width(), pixmap.height()
			scaleFactor = float(w) / MAX_W
			w = int(MAX_W)
			h = int(h/scaleFactor)
		if h > MAX_H:
			#pixmap = pixmap.scaledToHeight(MAX_H)
			#w2,h2 = pixmap.width(), pixmap.height()
			scaleFactor = float(h) / MAX_H
			h = int(MAX_H)
			w = int(w/scaleFactor)
		#prinxt 'scaled:',w,h,#,'- scaled2:',w2,h2

		#if not refresh:
		#self.ScribbleWindow.resize(w, h)

		#pixmap = pixmap.scaled(MAX_W, MAX_H)
		# HACK: Dont scale if it's already an annotated Qshot image
		if '_annotated' not in fileName:
			pixmap = pixmap.scaled(w*2, h*2).scaled(w, h,
				                                    Qt.KeepAspectRatio ,
				                                    Qt.SmoothTransformation)
		#prinxt 'pixmap', pixmap.width(),pixmap.height()

		w += 18
		h += 64
		self.resizedImageDimensions = (w,h)

		loadedImage = pixmap.toImage()
		#prinxt 'loadedImage', loadedImage.width(),loadedImage.height()

		#self.ScribbleWindow.resize(w, h)
		#prinxt 'ANAL'

##		prinxt 'window:',(w, h + chromeHeight)
		if FIX_SIZE_TINY_IMAGE:
			#self.resize(w, h + chromeHeight)
			self.setMinimumWidth(w)
			self.setMinimumHeight(h + chromeHeight)

		# Hack: resisze the parent window
##		if w < 500:
##			w = 500
		self.ScribbleWindow.resize(w, h + chromeHeight)

		#loadedImage = QtGui.QImage(QtCore.QSize(1280, 720))
##		if not loadedImage.load(fileName):
##			return False

##		w = loadedImage.width()
##		h = loadedImage.height()

##		newSize = loadedImage.size().expandedTo(self.size())
##		self.resizeImage(loadedImage, newSize)
		self.image = loadedImage
		self.modified = False
		self.update()
		return True

	def saveImage(self, fileName, fileFormat):
		visibleImage = self.image
		self.resizeImage(visibleImage, self.size())

		if visibleImage.save(fileName, fileFormat):
			self.modified = False
			return True
		else:
			return False

	def setPenColor(self, newColor):
		self.myPenColor = newColor

	def setPenWidth(self, newWidth):
		self.myPenWidth = newWidth

	def clearImage(self):
		self.image.fill(QtGui.qRgb(255, 255, 255))
		self.modified = True
		self.update()

	def mousePressEvent(self, event):
#		prinxt "self.image.width() = %d" % self.image.width()
#		prinxt "self.image.height() = %d" % self.image.height()
#		prinxt "self.image.size() = %s" % self.image.size()
#		prinxt "self.size() = %s" % self.size()
#		prinxt "event.pos() = %s" % event.pos()
		if event.button() == QtCore.Qt.LeftButton:
			self.lastPoint = event.pos()
			self.scribbling = True

	def mouseMoveEvent(self, event):
		if (event.buttons() & QtCore.Qt.LeftButton) and self.scribbling:
			self.drawLineTo(event.pos())

	def mouseReleaseEvent(self, event):
		if event.button() == QtCore.Qt.LeftButton and self.scribbling:
			self.drawLineTo(event.pos())
			self.scribbling = False

	def paintEvent(self, event):
		painter = QtGui.QPainter(self)
		painter.drawImage(event.rect(), self.image)

	def resizeEvent(self, event):
#		prinxt "resize event"
#		prinxt "event = %s" % event
#		prinxt "event.oldSize() = %s" % event.oldSize()
#		prinxt "event.size() = %s" % event.size()

		self.resizeImage(self.image, event.size())
		#self.resizeImage(self.image, QtCore.QSize(*self.resizedImageDimensions))

#		if self.width() > self.image.width() or self.height() > self.image.height():
#			newWidth = max(self.width() + 128, self.image.width())
#			newHeight = max(self.height() + 128, self.image.height())
#			prinxt "newWidth = %d, newHeight = %d" % (newWidth, newHeight)
#			self.resizeImage(self.image, QtCore.QSize(newWidth, newHeight))
#			self.update()

		super(ScribbleArea, self).resizeEvent(event)

	def drawLineTo(self, endPoint):
		painter = QtGui.QPainter(self.image)
		painter.setPen(QtGui.QPen(self.myPenColor, self.myPenWidth,
				                  QtCore.Qt.SolidLine, QtCore.Qt.RoundCap, QtCore.Qt.RoundJoin))
		painter.drawLine(self.lastPoint, endPoint)
		self.modified = True

		# rad = self.myPenWidth / 2 + 2
		# self.update(QtCore.QRect(self.lastPoint, endPoint).normalized().adjusted(-rad, -rad, +rad, +rad))
		self.update()
		self.lastPoint = QtCore.QPoint(endPoint)

	def resizeImage(self, image, newSize):
		if image.size() == newSize:
			return

		newImage = QtGui.QImage(newSize, QtGui.QImage.Format_RGB32)
		newImage.fill(QtGui.qRgb(255, 255, 255))
		painter = QtGui.QPainter(newImage)
		painter.drawImage(QtCore.QPoint(0, 0), image)
		self.image = newImage


##	def resizeImage(self, image, newSize):
##		if image.size() == newSize:
##			return
##
###		prinxt "image.size() = %s" % repr(image.size())
###		prinxt "newSize = %s" % newSize
##
### this resizes the canvas without resampling the image
##		newImage = QtGui.QImage(newSize, QtGui.QImage.Format_RGB32)
##		newImage.fill(QtGui.qRgb(255, 255, 255))
##		painter = QtGui.QPainter(newImage)
##		painter.drawImage(QtCore.QPoint(0, 0), image)
##
##
####  this resampled the image but it gets messed up with so many events...
####      painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)
####      painter.setRenderHint(QtGui.QPainter.HighQualityAntialiasing, True)
###
###       newImage = QtGui.QImage(newSize, QtGui.QImage.Format_RGB32)
###       newImage.fill(QtGui.qRgb(255, 255, 255))
###       painter = QtGui.QPainter(newImage)
###       srcRect = QtCore.QRect(QtCore.QPoint(0,0), image.size())
###       dstRect = QtCore.QRect(QtCore.QPoint(0,0), newSize)
####      print "srcRect = %s" % srcRect
####      print "dstRect = %s" % dstRect
###       painter.drawImage(dstRect, image, srcRect)
##
##
##		self.image = newImage

	def print_(self):
		printer = QtGui.QPrinter(QtGui.QPrinter.HighResolution)

		printDialog = QtGui.QPrintDialog(printer, self)
		if printDialog.exec_() == QtGui.QDialog.Accepted:
			painter = QtGui.QPainter(printer)
			rect = painter.viewport()
			size = self.image.size()
			size.scale(rect.size(), QtCore.Qt.KeepAspectRatio)
			painter.setViewport(rect.x(), rect.y(), size.width(), size.height())
			painter.setWindow(self.image.rect())
			painter.drawImage(0, 0, self.image)
			painter.end()

	def isModified(self):
		return self.modified

	def penColor(self):
		return self.myPenColor

	def penWidth(self):
		return self.myPenWidth


class ToolBar(QtGui.QWidget):
	signal_setPenColor = QtCore.Signal(int, int, int)
	signal_setPenWidth = QtCore.Signal(int)
	signal_clearImage = QtCore.Signal()
	signal_saveFile = QtCore.Signal()
	signal_revertImage = QtCore.Signal()
	colors = COLORS

	def __init__(self, parent):
		super(ToolBar, self).__init__(parent)
		self.gui = scribble_toolbar_ui.Ui_Form()
		self.gui.setupUi(self)

		for name, color, border in self.colors:
			butt = self.gui.__dict__[name]
			butt.clicked[bool].connect(lambda x, n=name: self.onChecked(n))

		self.gui.lineWidth.valueChanged.connect(lambda x: self.signal_setPenWidth.emit(x))
		self.gui.save.clicked[bool].connect(lambda: self.signal_saveFile.emit())
		#self.gui.clear.clicked[bool].connect(lambda: self.signal_clearImage.emit())
		self.gui.revert.clicked[bool].connect(lambda: self.signal_revertImage.emit())

		self.onChecked(DEFAULT_COLOR)

	def onChecked(self, which):
		if isinstance(which, (tuple, list)):
			which = which[0]
		for name, color, border in self.colors:
			butt = self.gui.__dict__[name]
			if name==which:
				css = ('background-color: rgb(%i, %i, %i); '
				       'border: 1px solid %s;')\
				    % (color[0],color[1],color[2], border)
				self.signal_setPenColor.emit(color[0],color[1],color[2])
			else:
				css = ('background-color: rgb(%i, %i, %i)'\
				       % (color[0],color[1],color[2]))

			butt.setStyleSheet(css)


class ScribbleWindow(QtGui.QMainWindow):
	signal_saveFile = QtCore.Signal()

	def __init__(self, parent, image=None, doSaveFile=True):
		assert parent is not None
		super(ScribbleWindow, self).__init__(parent)
		import qshot.qt
		qshot.qt.set_windows_app_id('Qshot')

		self.saveAsActs = []
		self.doSaveFile = doSaveFile

		widget = QtGui.QWidget(self)
		widget.setStyleSheet('background-color: rgb(50,50,50)')
		layout = QtGui.QVBoxLayout(widget)
		widget.setLayout(layout)
		self.setCentralWidget(widget)

		if SHOW_TOOLBAR:
			self.toolbar = ToolBar(self)
			self.toolbar.setMaximumHeight(40)
			layout.addWidget(self.toolbar)
			self.connectToolbarSignals()

		self.scribbleArea = ScribbleArea(self)
		self.scribbleArea.clearImage()
		self.scribbleArea.ScribbleWindow = self  # maybe not using this?

		if FIX_SIZE_TINY_IMAGE:
			hlayout = QtGui.QHBoxLayout(widget)
			hlayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                 QtGui.QSizePolicy.Minimum))
			hlayout.addWidget(self.scribbleArea)
			hlayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                  QtGui.QSizePolicy.Minimum))
			layout.addLayout(hlayout)
		else:
			layout.addWidget(self.scribbleArea)

		if SHOW_MENUS:
			self.createActions()
			self.createMenus()

		self.setWindowTitle("Scribble")

		if image:
			self.setImage(image)
			#self.centerOnScreen()
			#self.setFixedSize(self.width(), self.height())
		else:
			self.resize(800, 600)

	def closeEvent(self, event):
		if self.maybeSave():
			event.accept()
		else:
			event.ignore()

	def showEvent(self, event):
		# this is some hacky shit, but somehow it works
		super(ScribbleWindow, self).showEvent(event)
		size = self.scribbleArea.image.size()
		w,h = self.scribbleArea.resizedImageDimensions

		#should make sure window is wide enohght to fit toolbar, but looks ugly, and
		#other funky stuff happens
		# if w < 500: # w = 500
##		w += (16 * 2)
##		h += (16 + 84)
		self.setFixedSize(w,h)
		#prinxt 'windows size',(size.width(),size.height()), (w,h)


	def centerOnScreen (self):
		availableGeometry = QtGui.QDesktopWidget().availableGeometry()
		self.move((availableGeometry.width() / 2) - (self.frameSize().width() / 2),
		          (availableGeometry.height() / 2) - (self.frameSize().height() / 2))

	def setImage(self, path):
		self.scribbleArea.openImage(path)

	def open(self):
		if self.maybeSave():
			fileName = QtGui.QFileDialog.getOpenFileName(self, "Open File",
						                                 QtCore.QDir.currentPath())
			if fileName:
				self.scribbleArea.openImage(fileName)

	def save(self):
		action = self.sender()
		fileFormat = action.data()
		self.saveFile(fileFormat)

	if SHOW_MENUS:
		def penColor(self):
			newColor = QtGui.QColorDialog.getColor(self.scribbleArea.penColor())
			if newColor.isValid():
				self.scribbleArea.setPenColor(newColor)

		def penWidth(self):
			newWidth, ok = QtGui.QInputDialog.getInteger(self, "Scribble",
				                                         "Select pen width:", self.scribbleArea.penWidth(), 1, 50, 1)
			if ok:
				self.scribbleArea.setPenWidth(newWidth)
	else:
		def setPenColor(self, r, g, b):
			self.scribbleArea.setPenColor(QtGui.QColor(r,g,b))

		def setPenWidth(self, width):
			self.scribbleArea.setPenWidth(width)

		def clearImage(self):
			self.scribbleArea.clearImage()

		def revertImage(self):
			self.scribbleArea.clearImage() # todo: restore
			self.scribbleArea.openImage(self.scribbleArea.sourceImage)


	def about(self):
		QtGui.QMessageBox.about(self, "About Scribble",
				                "<p>The <b>Scribble</b> example shows how to use "
				                "QMainWindow as the base widget for an application, and how "
				                "to reimplement some of QWidget's event handlers to receive "
				                "the events generated for the application's widgets:</p>"
				                "<p> We reimplement the mouse event handlers to facilitate "
				                "drawing, the paint event handler to update the application "
				                "and the resize event handler to optimize the application's "
				                "appearance. In addition we reimplement the close event "
				                "handler to intercept the close events before terminating "
				                "the application.</p>"
				                "<p> The example also demonstrates how to use QPainter to "
				                "draw an image in real time, as well as to repaint "
				                "widgets.</p>")

	if SHOW_TOOLBAR:
		def connectToolbarSignals(self):
			self.toolbar.signal_setPenColor.connect(self.setPenColor)
			self.toolbar.signal_setPenWidth.connect(self.setPenWidth)
			self.toolbar.signal_clearImage.connect(self.clearImage)
			self.toolbar.signal_saveFile.connect(self.saveFile)
			self.toolbar.signal_revertImage.connect(self.revertImage)

	if SHOW_MENUS:
		def createActions(self):
			self.openAct = QtGui.QAction("&Open...", self, shortcut="Ctrl+O",
				                         triggered=self.open)

			for format in QtGui.QImageWriter.supportedImageFormats():
				format = str(format)

				text = format.upper() + "..."

				action = QtGui.QAction(text, self, triggered=self.save)
				action.setData(format)
				self.saveAsActs.append(action)

			self.printAct = QtGui.QAction("&Print...", self,
				                          triggered=self.scribbleArea.print_)

			self.exitAct = QtGui.QAction("E&xit", self, shortcut="Ctrl+Q",
				                         triggered=self.close)

			self.penColorAct = QtGui.QAction("&Pen Color...", self,
				                             triggered=self.penColor)

			self.penWidthAct = QtGui.QAction("Pen &Width...", self,
				                             triggered=self.penWidth)

			self.clearScreenAct = QtGui.QAction("&Clear Screen", self,
				                                shortcut="Ctrl+L", triggered=self.scribbleArea.clearImage)

			self.aboutAct = QtGui.QAction("&About", self, triggered=self.about)

			self.aboutQtAct = QtGui.QAction("About &Qt", self,
				                            triggered=QtGui.qApp.aboutQt)

		def createMenus(self):
			self.saveAsMenu = QtGui.QMenu("&Save As", self)
			for action in self.saveAsActs:
				self.saveAsMenu.addAction(action)

			fileMenu = QtGui.QMenu("&File", self)
			fileMenu.addAction(self.openAct)
			fileMenu.addMenu(self.saveAsMenu)
			fileMenu.addAction(self.printAct)
			fileMenu.addSeparator()
			fileMenu.addAction(self.exitAct)

			optionMenu = QtGui.QMenu("&Options", self)
			optionMenu.addAction(self.penColorAct)
			optionMenu.addAction(self.penWidthAct)
			optionMenu.addSeparator()
			optionMenu.addAction(self.clearScreenAct)

			helpMenu = QtGui.QMenu("&Help", self)
			helpMenu.addAction(self.aboutAct)
			helpMenu.addAction(self.aboutQtAct)

			self.menuBar().addMenu(fileMenu)
			self.menuBar().addMenu(optionMenu)
			self.menuBar().addMenu(helpMenu)

	def maybeSave(self):
		if self.scribbleArea.isModified():
			ret = QtGui.QMessageBox.warning(self, "Scribble",
		                                    "The image has been modified.\n"
		                                    "Do you want to save your changes?",
		                                    QtGui.QMessageBox.Save | QtGui.QMessageBox.Discard |
		                                    QtGui.QMessageBox.Cancel)
			if ret == QtGui.QMessageBox.Save:
				return self.saveFile('png')
			elif ret == QtGui.QMessageBox.Cancel:
				return False

		return True

	def saveFile(self, fileFormat='png', filepath=''):
		if not self.doSaveFile:
			self.signal_saveFile.emit()
			return True

		if not filepath:
			initialPath = QtCore.QDir.currentPath() + '/untitled.' + fileFormat

			filepath = QtGui.QFileDialog.getSaveFileName(self, "Save As",
				                                         initialPath,
				                                         "%s Files (*.%s);;All Files (*)" % (fileFormat.upper(), fileFormat))
		if filepath:
			return self.scribbleArea.saveImage(filepath, fileFormat)

		return False


if __name__ == '__main__':
	from qshot.qt.launch import launch
	launch(ScribbleWindow,
	       image = r"C:\_drive\pix\1\Lupino, Ida_03.jpg",
	       dark = True,
	       sysexit=False)
	launch(ScribbleWindow,
	       image = r"G:\Airena wallapack 336 (42).jpg",
	       dark = True,
	       sysexit=False)
	launch(ScribbleWindow,
	       image = r"G:\HDPackBeautifulWallpapers124 Wallpapers-060.jpg",
	       dark = True,
	       sysexit=False)
##	import sys
##
##	qapp = QtGui.QApplication(sys.argv)
##	window = ScribbleWindow()
##	window.show()
##	sys.exit(qapp.exec_())