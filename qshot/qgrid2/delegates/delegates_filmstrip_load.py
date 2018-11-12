import time
import qshot
from qshot import loggers2 as loggers2, Path, STORAGE
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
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

	#if 'sabeltann' in path:
	#	path = path.replace(STORAGE, 'C:/qvisten_pipeline/qshot_storage')
	return path

##	if (globalGridOptions['local_cache']
##	    and '/kutoppen/' in path
##	    and thumbSize!=720
##	    and 'filmstrip' not in path):
##		path = path.replace(qshot.STORAGE,
##		                    'C:/qvisten_pipeline/qshot_storage')
####	print ('{thumbSize}; local_cache:{local_cache}, pixmap_thread:{pixmap_thread} - {path}'
####	       .format(thumbSize=thumbSize, path=path, **globalGridOptions))
# total failure
##	local = path.replace(STORAGE,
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


	def _run(self): # disaster zone
		timePassed = 0
		i = 1
		while i:
			if self.timePassed==0:
				# ThumbnailBaseClass._onPixmapLoaded hasnt updated
				# self.timePassed yet, so nothing to do
				time.sleep(1)
				continue

			timePassed = time.time() - self.timePassed
			if self.parent().isVisible():
				if timePassed < 4:
					if qshot.debug.PRINTING.filmstrip_refreshThread:
						print('RefreshThread %i - Emit refresh (%s)' % (i+1, timePassed))
					self.goBaby.emit(timePassed)
				#	continue
				#elif timePassed < 5:
				#	LOADLOG.warn('Emit refresh (%s)' % timePassed)
				#	self.goBaby.emit(timePassed)
				if timePassed < 0.1:
					time.sleep(0.02)
				if timePassed < 0.2:
					time.sleep(0.05)
				elif timePassed < 0.4:
					time.sleep(0.1)
				elif timePassed < 1:
					time.sleep(0.25)
				elif timePassed < 2:
					time.sleep(0.45)
				elif timePassed < 3:
					time.sleep(0.9)
				elif timePassed < 5:
					time.sleep(2)
			else:
				time.sleep(1)
			i += 1

	def run(self):
		timePassed = 0
		i = 1
		while i:
			i += 1
			if self.timePassed==0:
				# ThumbnailBaseClass._onPixmapLoaded hasnt updated
				# self.timePassed yet, so nothing to do
				print('timePassed is 0 (%i)' % (i+1))
				time.sleep(1)
				continue

			timePassed = time.time() - self.timePassed

			if QtGui.QApplication.focusWidget() is None:
				print('Window not focused %i (%s)' % (i+1, timePassed))
				time.sleep(1)
			elif self.parent().isVisible():
				if timePassed < 4:
					if qshot.debug.PRINTING.filmstrip_refreshThread:
						print('RefreshThread %i - Emit refresh (%s)' % (i+1, timePassed))
					self.goBaby.emit(timePassed)
				#	continue
				#elif timePassed < 5:
				#	LOADLOG.warn('Emit refresh (%s)' % timePassed)
				#	self.goBaby.emit(timePassed)
				focused = self.parent().hasFocus()
				if timePassed < 0.1 and focused:
					time.sleep(0.1)
				elif timePassed < 0.2 and focused:
					time.sleep(0.15)
				elif timePassed < 1:
					time.sleep(0.25)
				elif timePassed < 2:
					time.sleep(0.45)
				elif timePassed < 3:
					time.sleep(0.9)
				elif timePassed < 5:
					time.sleep(2)
			else:
				if qshot.debug.PRINTING.filmstrip_refreshThread:
					print('sleep %i (%s)' % (i+1, timePassed))
				time.sleep(1)


class ThumbnailBaseClass(BaseDelegate):
	_transparentThumbnail =  {'path': qicons.gui.nothing}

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
			self._pixmapThread.loadedPixmap.connect(lambda *x: self._onPixmapLoaded(*x))
			self._pixmapThread.start()
			self._loadedPixmaps = self._pixmapThread.LOADED

			# Emits a signal (several times) that tells the FilmStrip delegate to
			# refresh once new thumbnails are loaded
			self._pixmapRefreshThread = PixmapRefreshThread(self.parent())
			#viewName = view.objectName().split('/')[-1]
			self._pixmapRefreshThread.goBaby.connect(self.refresh)
			self._pixmapRefreshThread.start()

	fuckYou = []
	def _onPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
		view = self.parent()
		##print('Delegate - loaded %s  (<%s>, %i/%i)'
        ##      % (Path(pathTemplate).name, view.objectName(), row, column))
		#LOADLOG.nag('Delegate - loaded %s  (<%s>, %i/%i)'
        #            % (Path(pathTemplate).name, view.objectName(), row, column))
		if '%' in pathTemplate:
			self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
		else:
			self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate

##		v = self.parent()
##		visibleIndexes = []
##		visibleIndex = v.indexAt(v.rect().topLeft())
##		visibleIndexes.append(visibleIndex.row())
##		while visibleIndex.isValid():
##			visibleIndex = v.indexBelow(visibleIndex)
##			visibleIndexes.append(visibleIndex.row())
##			print visibleIndex.row()
####			if visibleIndex not in self.fuckYou:
####				visibleIndexes.append(visibleIndex)
####				self.fuckYou.append(visibleIndex)
####		for index in visibleIndexes:
####			v.model().dataChanged.emit(index, index)
####		#for index in visibleIndexes:
####		#	self.parent().model().dataChanged.emit(v.indexAt(v.rect().topLeft()),
####		#	                                       v.indexAt(v.rect().bottomRight()))
####
######			tableview->indexAt(tableview->rect().bottomRight())
##
##		index = self.parent().model().index(row, column)
##		if index.row() in visibleIndexes:
##			self.parent().model().dataChanged.emit(index, index)
##		else:
##			print('Not visible: %i' % row)
##		#v = self.parent()
##		#v.CONTROLLER.parent().setFocus()
##		#v.setFocus()
		index = self.parent().model().index(row, column)
		self.parent().model().dataChanged.emit(index, index)

		LOADLOG.nag('Reset RefreshThread timer')
		self._pixmapRefreshThread.timePassed = time.time()

	def refresh(self, timePassed):
		# Force a refresh when thumbnails are ready
		view = self.parent()
		view.REFRESH_THREAD_TIMING = timePassed
		if view.isVisible():
			indexes = view.visibleIndexes()

			all_indexes = []
##			visibleIndex = view.indexAt(view.rect().topLeft())
##			all_indexes.append(visibleIndex.row())
##			while visibleIndex.isValid():
##				visibleIndex = view.indexBelow(visibleIndex)
##				all_indexes.append(visibleIndex.row())

			if indexes:
				view.model().dataChanged.emit(indexes[0], indexes[-1])

			if qshot.debug.PRINTING.filmstrip_layoutChanged:
				print('Emit layoutChanged: {0:.2f} - ({1})'
					  .format(timePassed, view.CONTROLLER.objectName()))
			#LOADLOG.info('Emit layoutChanged ({:2f}) {} - {} indexes'
			#             .format(timePassed, view.objectName(), len(view.visibleIndexes())))
			#view.model().layoutChanged.emit()
			#QtGui.QApplication.processEvents()
		else:
			LOADLOG.nag2('View hidden: <%s>' % view.objectName())