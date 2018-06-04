import time

from qshot import loggers2 as loggers2, Path
from qshot.qt import QtCore, QtGui, Qt
from .. import config as qgridconfig
from delegates_base import BaseDelegate
THUMBCONF = qgridconfig.THUMBNAIL_CONFIG


import qshot.loggers2 as loggers2
_LOGNAME = 'qshot.qgrid2.delegates'

_LOGNAME = loggers2.getLogName(__file__)
LOADLOG = loggers2.getLogger(_LOGNAME+'.ThumbLoad')
LOADLOG.setLevel(qgridconfig.LOGLEVELS['filmstrip'])

_UGLY_OLD_LOAD = False


def _getThumbnailPath(pathTemplate, thumbSize, globalGridOptions):
	if '%' in pathTemplate:
		path = pathTemplate % thumbSize
	else:
		path = pathTemplate
	return path
##	if (globalGridOptions['local_cache']
##	    and '/kutoppen/' in path
##	    and thumbSize!=720
##	    and 'filmstrip' not in path):
##		path = path.replace('S:/pipeline/qshot_storage2',
##		                    'C:/qvisten_pipeline/qshot_storage')
####	print ('{thumbSize}; local_cache:{local_cache}, pixmap_thread:{pixmap_thread} - {path}'
####	       .format(thumbSize=thumbSize, path=path, **globalGridOptions))
# total failure
##	local = path.replace('S:/pipeline/qshot_storage2',
##	                     'C:/qvisten_pipeline/qshot_storageFITTA')
##	if not Path(local).exists():
##		print 'copy', local
##		Path(path).copy(local)
##		return path
##	return local


class _PixmapThread(QtCore.QThread):
	"""
	Loads each thumbnail into a QImage, so that the image exists in memory,
	then emits a signal telling the delegate to create the thumbnauil pixmap
	"""
	PENDING = []
	LOADED = {}
	loadedPixmap = QtCore.Signal(str, int, int, int)

	def __init__(self, parent):
		super(_PixmapThread, self).__init__(parent)
		self._globalGridOptions2018 = parent._globalGridOptions2018

	def run(self):
		while 1:
			if self.PENDING:
				try:
					pathTemplate, thumbSize, row, col = self.PENDING.pop(0)
				except:
					continue
				key = (pathTemplate, thumbSize)
				if key not in self.LOADED:
					##:if TNEW:
					##:	TNEW['tm'] = ttime()

					path = _getThumbnailPath(pathTemplate, thumbSize, self._globalGridOptions2018)

					# QImageReader is a specialized class which gives you more control when
					# reading images. For example, you can read an image into a specific size
					# by calling setScaledSize(), and you can select a clip rect, effectively
					# loading only parts of an image, by calling setClipRect(). Depending on
					# the underlying support in the image format, this can save memory and
					# speed up loading of images.
					## imageReader = QtGui.QImageReader(path)
					## imageReader.setScaledSize(QtCore.QSize(320,240))
					## pixmap = imageReader.read()

					pixmap = QtGui.QImage(path)##str(path).replace('\\','/').replace('jpeg','jpg'))
					# check what happens with disconnected drives!
					if (pixmap.width(),pixmap.height()) == (0,0):
						LOADLOG.nag('LoadThread - No image found: %s' % path)
						self.loadedPixmap.emit(None, 0, row, col)
						self.LOADED[key] = False
					else:
						LOADLOG.nag('LoadThread - Emit: %s' % pathTemplate)
						self.loadedPixmap.emit(pathTemplate, thumbSize, row, col)
						if qgridconfig.USE_QIMAGE:
							self.LOADED[key] = pixmap
						else:
							if '%' in pathTemplate:
								self.LOADED[key] = pathTemplate % thumbSize
							else:
								self.LOADED[key] = pathTemplate

					##:if TNEW:
					##:	do_timing_stuff('tt_PixmapThread', TNEW['tm'])
					time.sleep(0.005)
			else:
				try:
					time.sleep(0.1)
				except AttributeError as err:
					break # probably shutting down
				except Exception as err:
					LOADLOG.exception(err)


class PixmapRefreshThread(QtCore.QThread):
	"""
	Emit a signal that tells the FilmStrip delegate to refresh once new
	thumbnails are loaded. Just doing that once is enough, as the gui will
	very often fail to update if the GIL is occupied elsewhere. So we have to
	make do with something that certainly looks like a pretty strange hack, but
	trust me - getting this to work propertly was no fun.
	"""
	# FilmStrip and HtmlBoxDelegate inherit from this, which is completely pointless.
	goBaby = QtCore.Signal(float)
	def __init__(self, parent):
		super(PixmapRefreshThread, self).__init__(parent)
		self.timePassed = 0
		v = self.parent()
		if not isinstance(v, (QtGui.QListView, QtGui.QTreeView)):
			v = v.parent()
			assert isinstance(v, (QtGui.QListView, QtGui.QTreeView))
		self.setObjectName(v.objectName()+'/PixmapRefreshThread')

	def run(self):
		while 1:
			if self.parent().isVisible():
				timePassed = time.time()-self.timePassed
				if timePassed < 2:
					print('RefreshThread - Emit refresh (%s)' % timePassed)
					self.goBaby.emit(timePassed)
				#	continue
				#elif timePassed < 5:
				#	LOADLOG.warn('FITTE - Emit refresh (%s)' % timePassed)
				#	self.goBaby.emit(timePassed)
			time.sleep(0.25)


class ThumbnailBaseClass(BaseDelegate):
	def __init__(self, parent, *args, **kwargs):
		super(ThumbnailBaseClass, self).__init__(parent, *args, **kwargs)
		self._loadedPixmaps2 = {}
		self._pixmapThread = None
		if self._globalGridOptions2018['pixmap_thread']:
			self._setupPixmapThreads()
		else:
			self._loadedPixmaps = {}

		self._placeholderImage = qgridconfig.QT_IMAGE_CLASS(THUMBCONF['placeHolderPath'])

	def _setupPixmapThreads(self):
		if self._pixmapThread is None:
			# Loads each thumbnail into a QImage, so that the image exists in memory,
			# then emits a signal telling the delegate to create the thumbnail pixmap
			self._pixmapThread = _PixmapThread(self)
			if _UGLY_OLD_LOAD:
				self._pixmapThread.loadedPixmap.connect(lambda *x: self._uglyOldOnPixmapLoaded(*x))
			else:
				self._pixmapThread.loadedPixmap.connect(lambda *x: self._onPixmapLoaded(*x))
				self._pixmapThread.start()
				self._loadedPixmaps = self._pixmapThread.LOADED

				# Emits a signal (several times) that tells the FilmStrip delegate to
				# refresh once new thumbnails are loaded
				self._pixmapRefreshThread = PixmapRefreshThread(self.parent())
				#viewName = view.objectName().split('/')[-1]
				self._pixmapRefreshThread.goBaby.connect(self.refresh)
				self._pixmapRefreshThread.start()

	def _onPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
		view = self.parent()
		print('Delegate - loaded %s  (<%s>, %i/%i)'
              % (Path(pathTemplate).name, view.objectName(), row, column))
		LOADLOG.nag('Delegate - loaded %s  (<%s>, %i/%i)'
                    % (Path(pathTemplate).name, view.objectName(), row, column))
		if '%' in pathTemplate:
			self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
		else:
			self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate

		index = self.parent().model().index(row, column)
		self.parent().model().dataChanged.emit(index, index)
		LOADLOG.nag('Reset RefreshThread timer')
		self._pixmapRefreshThread.timePassed = time.time()

	def refresh(self, timePassed):
		# Force a refresh when thumbnails are ready
		view = self.parent()
		if view.isVisible():
			indexes = view.visibleIndexes()
			if indexes:
				view.model().dataChanged.emit(indexes[0], indexes[-1])

			##print('Emit layoutChanged ({:2f}) {}'.format(timePassed, viewName))
			#LOADLOG.info('Emit layoutChanged ({:2f}) {} - {} indexes'
			#             .format(timePassed, view.objectName(), len(view.visibleIndexes())))
			#view.model().layoutChanged.emit()
			#QtGui.QApplication.processEvents()
		else:
			LOADLOG.nag2('View hidden: <%s>' % view.objectName())

	if _UGLY_OLD_LOAD:
		def _uglyOldOnPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
			if '%' in pathTemplate:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
			else:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate
			def dooba(index):
				self.parent().model().layoutChanged.emit()

			index = self.parent().model().index(row, column)

			dooba(index)
			if QtGui.QApplication.instance().mouseButtons() == Qt.LeftButton:
				QtCore.QTimer.singleShot(250, lambda: dooba(index))
				QtCore.QTimer.singleShot(500, lambda: dooba(index))
				QtCore.QTimer.singleShot(1000, lambda: dooba(index))
			else:
				QtCore.QTimer.singleShot(500, lambda: dooba(index))
				#QtCore.QTimer.singleShot(750, lambda: dooba(index))
				QtCore.QTimer.singleShot(1000, lambda: dooba(index))
				#QtCore.QTimer.singleShot(1250, lambda: dooba(index))
				QtCore.QTimer.singleShot(1500, lambda: dooba(index))
				QtCore.QTimer.singleShot(2000, lambda: dooba(index))
				QtCore.QTimer.singleShot(3000, lambda: dooba(index))
				QtCore.QTimer.singleShot(5000, lambda: dooba(index))
