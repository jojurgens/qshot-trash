from qshot.qt import QtCore, QtGui, Qt
import qshot.qgrid.delegates_filmstrip


imageWidth = 240
frames = 20

class FilmStrip(object):
	offset = 0
	CALLS = 0


	def showEvent(self, event):
		super(self.__class__, self).showEvent(event)
		self.offset = 240
		self.repaint()

	def setSource(self, thumbail, filmstrip, movie=None, reallyDoShowHaha=True):
		self._thumbnail = thumbail
		self._filmstrip = filmstrip
		self._movie = movie
		self._showQuicktimeIcon = movie is not None
		if reallyDoShowHaha and (thumbail or filmstrip):
			self.show()
			self.repaint()


	def paintEvent( self, event ):
		if not self._thumbnail:
			return super(self.__class__, self).paintEvent(event)
		painter = QtGui.QPainter()
		self._option.rect.rect = self.rect()
		painter.begin(self)
		qshot.qgrid.delegates_filmstrip._paintFilmStrip(
		                               self, painter, self._option, None,
		                               self.rect(),
		                               'Shot',
		                               self._thumbnail,
		                               self._filmstrip,
		                               parentIsWidget = True,
		                               showQuicktimeIcon = self._showQuicktimeIcon,
		)
		painter.end()
		#return super(self.__class__, self).paintEvent(event)
##		painter.begin(self)
##
##		x = self.rect().x()
##		y = self.rect().y()
##		w = self.rect().width() - 1
##		h = self.rect().height() - 1
##
##		pixmap = QtGui.QPixmap((r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages"
##		                        r"\qshot\qshot_2_1\qshot\im\solan.jpg"))
##
##		painter.drawPixmap(-self.offset, 0, pixmap)
##		painter.end()

	def wheelEvent(self, event):
		numDegrees = event.delta() / 8
		numSteps = numDegrees / 15.0
		mouseDirection = ('down','up')[event.delta()>0]
		if mouseDirection=='down' and self.offset>0:
			newOffset = self.offset - 240 * 1
			if newOffset >-1:
				self.offset = newOffset
		elif mouseDirection=='up' and self.offset < 240*19:
			newOffset = self.offset + (240 * 2)
			if newOffset < 240*19:
				self.offset = newOffset
		self.repaint()

##	def fitHeight(self, *x):
##		w,h = self.width(), self.height()
##		h2 = int(w / 1.777777)
##		#print 'FILMSTRIP',w,h,h2
##		self.resize(QtCore.QSize(w,h2))
##		self.setMinimumHeight(h2)
##		self.setMaximumHeight(h2)

##	def resizeEvent(self, event):
##		super(self.__class__, self).resizeEvent(event)
##		w,h = self.width(), self.height()
##		print self._lastWidth, w
##		print self._lastHeight, h
##		if w != self._lastWidth:
##			self._lastWidth = w
##			h = int(w / 1.777777)
##			self._lastHeight = h
##			print '(w,h)',(w,h)
##			self.resize(QtCore.QSize(w,h))
##		print

	def enterEvent(self, event):
		super(self.__class__, self).enterEvent(event)
		self._isUnderCursor = True

	def leaveEvent(self, event):
		super(self.__class__, self).leaveEvent(event)
		self._isUnderCursor = False

	def mouseMoveEvent(self, event):
		if not self._thumbnail:
			return
		#frames =
		pos = QtCore.QPoint(event.pos()).x()
		unitsPerFrame = imageWidth/frames
		#print pos, unitsPerFrame, (pos/unitsPerFrame)

		self.offset = 240 * (pos/unitsPerFrame)
		self.repaint()

	def isUnderCursor(self, *x):
		return self._isUnderCursor



class FilmStripLabel(QtGui.QLabel, FilmStrip):
	_guiType = 'QLabel'

	def __init__(self, parent):
		self._option = _Option()
		self._thumbnail = None
		self._filmstrip = None
		self._movie = None
		self._isUnderCursor = False
		self._lastWidth = None
		self._lastHeight = None
		self.__showQuicktimeIcon = False

		super(FilmStripLabel, self).__init__(parent)
		self.setMouseTracking(True)
		self._lastWidth = self.width()
		self._lastHeight = self.height()


class FilmStripButton(QtGui.QPushButton, FilmStrip):
	_guiType = 'QPushButton'

	def __init__(self, parent):
		self._option = _Option()
		self._thumbnail = None
		self._filmstrip = None
		self._isUnderCursor = False
		self._lastWidth = None
		self._lastHeight = None
		self.__showQuicktimeIcon = False

		super(FilmStripButton, self).__init__(None)
		self.setMouseTracking(True)
		self._lastWidth = self.width()
		self._lastHeight = self.height()

	def setIcon(self, path):
		super(FilmStripButton, self).setIcon(path)
		self._thumbnail = None

"""
if __name__=='__main__':
	app = QtGui.QApplication([])
	window = QtGui.QMainWindow()
	centralWidget = QtGui.QWidget(window)
	layout = QtGui.QHBoxLayout(centralWidget)

	widget = QtGui.QPushButton('hello')
	#sekk = QtGui.QWidget()

	app.exec_()
"""

class _Rect(object):
	def x(self):
		return self.rect.x()
	def y(self):
		return self.rect.y()
	def width(self):
		return self.rect.width()
	def height(self):
		return self.rect.height()
##
class _Option(object):
	def __init__(self):
		self.rect = _Rect()

class Widget(QtGui.QWidget):
	def resizeEvent(self, event):
		super(Widget, self).resizeEvent(event)
		self.LA_____________BEL.fitHeight()


if __name__=='__main__':
	import datetime
	_THUMBNAIL = {'created_at': datetime.datetime(2014, 2, 26, 10, 29, 0, 75000),
	 'ext': u'jpeg',
	 'filmstrip': {'frames': 16,
		           'gapsize': 6L,
		           'imageHeight': 180,
		           'imageWidth': 8640,
		           'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
		           'sizes': '320'},
	 'filmstrip_frames': 16,
	 'filmstrip_gapsize': 6L,
	 'filmstrip_': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
	 'filmstrip_sizes': '320',
	 'movie': {'height': 720,
		       'path': u'N:/rulletrappen/editorial/sequences/q001.0/shots/q001.0_s001.0_anim.mov',
		       'width': 1280},
	 'shot_id': 17027L,
	 'source': (u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_comp/v001/q001.0_s001.0_comp_v001.%04d.%s'),
	 'source_in': 1001L,
	 'source_out': 1095L,
	 'step': 'comp',
	 'thumbnail': {'imageHeight': 72,
		           'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
		           'sizes': [64, 128, 240, 320, 512, 720],
		           'sourceframe': None},
	 'thumbnail_': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
	 'thumbnail_sizes': [64, 128, 240, 320, 512, 720],
	 'thumbnail_sourceframe': None,
	 'version_id': 17027L}


	imageWidth = 240
	frames = 20


	app = QtGui.QApplication([])
	window = QtGui.QMainWindow()
	widget = Widget(None)
	layout = QtGui.QHBoxLayout(widget)

	widget.LABEL = FilmStripLabel(widget)
	widget.LABEL.setMinimumSize(240, 153)
	widget.LABEL.setSource(_THUMBNAIL['thumbnail'], _THUMBNAIL['filmstrip'])
	widget.LABEL.offset = 240
	widget.LABEL.repaint()

	layout.addWidget(widget.LABEL)
	widget.show()
	app.exec_()