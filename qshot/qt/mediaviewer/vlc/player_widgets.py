import sys

import qshot
from qshot.gui import main_config as main_config
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.delayedSignalProxy import SignalProxy
from qshot.thumbnail import widgets as thumbnail_widgets


class FullScreenWidget(QtGui.QWidget):
	restore = QtCore.Signal()
	def __init__(self, videoFrame):
		super(FullScreenWidget, self).__init__(None)
		self.videoFrame = videoFrame
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		#self.widget = QtGui.QWidget(self)
		#self.setCentralWidget(self.widget)

	def showFullScreen(self):
		self.mainLayout.addWidget(self.videoFrame)
		#self._embedVLC()
		super(FullScreenWidget, self).showFullScreen()

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			self.restore.emit()
		super(FullScreenWidget, self).keyPressEvent(event)


##	def _embedVLC(self):
##		# the media player has to be 'connected' to the QFrame
##		# (otherwise a video would be displayed in it's own window)
##		# this is platform specific!
##		# you have to give the id of the QFrame (or similar object) to
##		# vlc, different platforms have different functions for this
##		if sys.platform.startswith('linux'): # for Linux using the X Server
##			self.mediaPlayer.set_xwindow(self.widget.winId())
##		elif sys.platform == "win32": # for Windows
##			self.mediaPlayer.set_hwnd(self.widget.winId())
##		elif sys.platform == "darwin": # for MacOS
##			self.mediaPlayer.set_nsobject(int(self.widget.winId()))


class ControlBar(QtGui.QWidget):
	def __init__(self, parent):
		super(ControlBar, self).__init__(parent)


class SettingsMenu(main_config.SettingsMenu):
	_what = 'mediaviewer'
	def __init__(self, parent, app):
		self.app = app
		super(SettingsMenu, self).__init__(parent, app.global_config, None)

	def build(self):
		settings = self.settings()
		self.createAction('Auto Play', 'auto_play', None,
		           lambda x: self.setValue('auto_play', x),
		           checked=settings.get('auto_play'))



_STRIP_DEBUG = False
_PAINT_DEBUG = False

class FilmStripButton(thumbnail_widgets.FilmStripButton):
	shown = False
	debug = False

	def setFilmStripSize(self):
##		print QtGui.QApplication.mouseButtons() == Qt.LeftButton
##		print QtGui.QApplication.mouseButtons() == Qt.RightButton
##		print QtGui.QApplication.mouseButtons() == Qt.MiddleButton
##		if QtGui.QApplication.mouseButtons() == Qt.LeftButton:
##			return
		#scrollArea = self.parent().parent().parent().parent()
		#parentWidth, parentHeight = scrollArea.viewport().width(), scrollArea.viewport().height()
		if not self.isVisible():
			return
		parentWidth, parentHeight = self.parent().width(), self.parent().height()
		if not parentWidth or not parentHeight:
			return 1, 1
		aspect = round(parentWidth/parentHeight,1)
		h2 = parentWidth // 1.777777
		w2 = int(parentHeight * 1.777777)
		self.scale_factor = aspect
		result = []
		if _STRIP_DEBUG or _PAINT_DEBUG:
##			self.setStyleSheet('background:lightblue')
			if _PAINT_DEBUG:
				self.info = {'parentWidth': parentWidth,
					         'parentHeight': parentHeight,
					         'rect': self.rect()}

		if aspect > 1.8:
			QtGui.QApplication.instance().blockSignals(True)
			w2 = int(parentHeight * 1.777777)
##			print 'A, w/h: %i/%i - w2/h2: %i/%i  -- rz: %ix%i' % (parentWidth,parentHeight,w2,h2,w2, parentHeight)
			self.resize(w2, parentHeight)
##			self.updateGeometry()
			self.parent().resize(w2, parentHeight)
			if not self.shown:
				self.setMaximumWidth(w2)
				self.setMaximumHeight(parentHeight)
				self.setMaximumWidth(1111111)
				self.setMaximumHeight(1111111)
##			QtGui.QApplication.instance().blockSignals(False)
			self.shown = True
			if _STRIP_DEBUG:
				self.info.update({'width': w2, 'height': parentHeight})
			else:
				return (w2, parentHeight)
		else:
			QtGui.QApplication.instance().blockSignals(True)
##			print 'B, orig: %ix%i - new %ix%i - change: %ix%i' % (parentWidth,parentHeight, parentWidth,h2, 0, parentHeight-h2)
			self.resize(parentWidth, h2)
##			#self.updateGeometry()
##			#self.parent().resize(w2, parentHeight)
			if not self.shown:
				self.setMaximumWidth(parentWidth)
				self.setMaximumHeight(h2)
				self.setMaximumWidth(1111111)
				self.setMaximumHeight(1111111)
			self.shown = True

			if _STRIP_DEBUG:
				self.info.update({'width': parentWidth,
				                  'height': h2})
			else:
				return (parentWidth, h2)

		if _STRIP_DEBUG:
			self.info['aspectRatio'] = (self.info['width'] /  self.info['height'])

			return self.info['width'], self.info['height']

	if _STRIP_DEBUG:
		def paintEvent(self, event):
			thumbnail_widgets.FilmStrip.paintEvent(self, event)
			text = ('rect: {rect}'
		            '\nfilmstrip w/h: {width}/{height}'
		            '\nparent w/h: {parentWidth}/{parentHeight}'
		            '\n{aspectRatio}').format(**self.info)
			if _PAINT_DEBUG:
				painter = QtGui.QPainter(self)
				painter.setPen(QtGui.QPen(QtGui.QColor('white')))
				painter.drawText(self.rect(), Qt.AlignLeft | Qt.AlignTop, text)
##			print '\n'+text


class FilmStripWidget(QtGui.QFrame):
	requestResize = QtCore.Signal()
	spacerLabel = False
	def __init__(self, parent):
		super(FilmStripWidget, self).__init__(parent)
		self.setStyleSheet('background:black')
		self.delayedSignal = SignalProxy(self.requestResize, 0.3, self.setFilmStripSize)
		#self.widget = QtGui.QWidget(parent)
		self.setMouseTracking(True)

		self.filmStrip = FilmStripButton(self)
		self.filmStrip.setMaximumSize(QtCore.QSize(720, 16777215))
		self.filmStrip.setFocusPolicy(QtCore.Qt.NoFocus)
		self.filmStrip.setFlat(True)

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
##		def label(x):
##			label = QtGui.QLabel(x)
##			label.setStyleSheet('background:yellow')
##			return label
##
##		if self.spacerLabel:
##			self.spacerLeft = label('1')
##			self.spacerRight = label('2')
##			self.mainLayout.addWidget(self.spacerLeft)
##			self.mainLayout.addWidget(self.filmStrip)
##			self.mainLayout.addWidget(self.spacerRight)
##		else:
		if self.SPACER:
			self.spacerLeft = QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Fixed,
				                             QtGui.QSizePolicy.Minimum)
			self.spacerRight = QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Fixed,
				                             QtGui.QSizePolicy.Minimum)

			self.spacerTop = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum,
				                             QtGui.QSizePolicy.Fixed)
			self.spacerBottom = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum,
				                             QtGui.QSizePolicy.Fixed)

			self.filmstripLayout = QtGui.QVBoxLayout(self)
			self.filmstripLayout.addItem(self.spacerTop)
			self.filmstripLayout.addWidget(self.filmStrip)
			self.filmstripLayout.addItem(self.spacerBottom)

			self.mainLayout.addItem(self.spacerLeft)
			self.mainLayout.addLayout(self.filmstripLayout)
			self.mainLayout.addItem(self.spacerRight)
		else:
			self.spacerLeft = QtGui.QPushButton('l')
			self.spacerRight = QtGui.QPushButton('r')
			self.spacerTop = QtGui.QPushButton('t')
			self.spacerBottom = QtGui.QPushButton('b')

			self.filmstripLayout = QtGui.QVBoxLayout(self)
			self.filmstripLayout.addWidget(self.spacerTop)
			self.filmstripLayout.addWidget(self.filmStrip)
			self.filmstripLayout.addWidget(self.spacerBottom)

			self.mainLayout.addWidget(self.spacerLeft)
			self.mainLayout.addLayout(self.filmstripLayout)
			self.mainLayout.addWidget(self.spacerRight)

		for x in (self.mainLayout, self.filmstripLayout):
			x.setContentsMargins(0,0,0,0)
			x.setSpacing(0)
		self._currentWidth = 0
		self._currentHeight = 0

	def show(self): # trying to fix a show/hide bug
		super(FilmStripWidget, self).show()

	def hide(self): # trying to fix a show/hide bug
		super(FilmStripWidget, self).hide()

	def setVisible(self, state): # trying to fix a show/hide bug
		super(FilmStripWidget, self).setVisible(state)

	SPACER = True
	def setThumbnail(self, entity):
		if not entity:
			self.gui.filmStrip.setSource(None, None, None)
			return
		if not entity.get('thumbnail') and entity.get('_thumbnail'):
			entity['thumbnail'] = qshot._extract_thumbnail(entity, sql=True)

		if entity.get('thumbnail'):
			if entity['thumbnail'] and entity['thumbnail']['thumbnail']:
				self.filmStrip.setSource(entity['thumbnail']['thumbnail'],
				                                  entity['thumbnail']['filmstrip'],
				                                  entity['thumbnail'].get('movie'),
				                                  reallyDoShowHaha = False)
				#self.show()
				return
		self.filmStrip.setSource(None,None,None)

	def resizeEvent(self, event):
		#if self.filmStrip.shown:
		#	#self.setFilmStripSize()
		#	self.requestResize.emit()
		#	self.fuckThisShit = True
		if self.parent().width() != self._currentWidth or self.parent().height() != self._currentHeight:
			self._currentWidth = self.parent().width()
			self._currentHeight = self.parent().height()
			if not self._currentWidth or not self._currentHeight:
				super(FilmStripWidget, self).resizeEvent(event)
				return
			self.setFilmStripSize()
##		print 'w/h %i/%i - current w/h %i/%i' % (self.parent().width(), self.parent().height(), self._currentWidth, self._currentHeight)
		super(FilmStripWidget, self).resizeEvent(event)

	def showEvent(self, event):
		self.setFilmStripSize()

	def mouseMoveEvent(self, event):
		if getattr(self, 'fuckThisShit', False):
			self.filmStrip.updateGeometry()
			self.setFilmStripSize()
			self.fuckThisShit = False

	def setFilmStripSize(self):
		w, h = self.filmStrip.setFilmStripSize()
		remainingWidth = self.width()-w
		remainingHeight = self.height()-h
##		if self.spacerLabel:
##			self.spacerLeft.resize(remainingWidth//2, 20)
##			self.spacerRight.resize(remainingWidth//2, 20)
##		else:
		#print 'remaioningWidth', remainingWidth, remainingWidth // 2
		if self.SPACER:
			self.spacerLeft.changeSize(remainingWidth // 2, 11)
			self.spacerRight.changeSize(remainingWidth // 2, 11)
			self.spacerTop.changeSize(1, remainingHeight // 2)
			self.spacerBottom.changeSize(1, remainingHeight // 2)
			self.mainLayout.invalidate()
		else:
			self.spacerLeft.setMinimumWidth(remainingWidth // 2)
			self.spacerRight.setMinimumWidth(remainingWidth // 2)
			self.spacerLeft.setMaximumWidth(remainingWidth // 2)
			self.spacerRight.setMaximumWidth(remainingWidth // 2)

			self.spacerTop.setMinimumHeight(remainingHeight // 2)
			self.spacerBottom.setMinimumHeight(remainingHeight // 2)
			self.spacerTop.setMaximumHeight(remainingHeight // 2)
			self.spacerBottom.setMaximumHeight(remainingHeight // 2)
			self.mainLayout.invalidate()

class VideoFrame(QtGui.QFrame):

	def show(self): # trying to fix a show/hide bug
		super(VideoFrame, self).show()

	def hide(self): # trying to fix a show/hide bug
		super(VideoFrame, self).hide()

	def setVisible(self, state): # trying to fix a show/hide bug
		super(VideoFrame, self).setVisible(state)