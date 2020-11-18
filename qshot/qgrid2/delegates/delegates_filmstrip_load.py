from __future__ import print_function

import os, time
import qshot
from qshot import loggers2 as loggers2, Path, STORAGE
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
from .. import config as qgridconfig
from delegates_base import BaseDelegate
THUMBCONF = qgridconfig.THUMBNAIL_CONFIG


import qshot.loggers2 as loggers2
_LOGNAME = loggers2.getLogName(__file__)
LOADLOG = loggers2.getLogger(_LOGNAME+'.ThumbLoad')
LOADLOG.setLevel(qgridconfig.LOGLEVELS['filmstrip'])
_DEBUG_PRINTING = qshot.debug.PRINTING.filmstrip_refreshThread


def _getThumbnailPath(pathTemplate, thumbSize, globalGridOptions):
	if '%' in pathTemplate:
		path = pathTemplate % thumbSize
	else:
		path = pathTemplate3
	if qshot._KARDEMOMME_FIXES:
		localpath = path.replace('\\', '/')\
		                .lower()\
		                .replace('s:/pipeline/qshot_storage2/thumbnails', 'C:/qvisten_pipeline/qshot_thumbnails')
		if not os.path.exists(localpath):
			path = Path(path)
			if path.exists():
				Path(path).copy(localpath)
				print('Copy '+localpath)
			else:
				print('Missing '+path)
		else:
			localfiledate  = os.path.getmtime(localpath)
			serverfiledate = os.path.getmtime(path)
			if int(serverfiledate) > int(localfiledate):
				path = Path(path)
				if path.exists():
					for f in Path(localpath).parent.files():
						f.remove()
					path.copy(localpath)
					print('Replace '+localpath)
				else:
					print('Missing '+path)

		return localpath
	return path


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
		timePassed = 0
		isVisible = self.parent().isVisible()
		i = 1
		while i:
			i += 1
			if _DEBUG_PRINTING['iterations']:
				if isVisible:
					print('\nt/i: %i/%s %s'
					      % (i, (round(time.time() - self.timePassed, 2) if self.timePassed else 'x'),
					         str(self).split(' ')[-1][:-1].replace('00','')),)
			if self.timePassed==0:
				# `ThumbnailBaseClass._onPixmapLoaded` hasn't updated
				# `self.timePassed` yet, so nothing to do
				if _DEBUG_PRINTING['timePassed']:
					print('timePassed is 0 (%i) %s' % ((i+1), self))
				#time.sleep(1)
				if isVisible and _DEBUG_PRINTING['killThread']:
					print('DIE MOTHAFUCKA 1')
				break
			else:
				timePassed = time.time() - self.timePassed
				if timePassed > 5:
					if isVisible and _DEBUG_PRINTING['killThread']:
						print('DIE MOTHAFUCKA 2')
					self.timePassed = 0
					break

				elif QtGui.QApplication.focusWidget() is None:
					if _DEBUG_PRINTING['windowFocus']:
						print('Window not focused %i (%s) %s' % (i+1, timePassed, self))
					time.sleep(1)

				elif isVisible:
					#if timePassed < 6:
					if _DEBUG_PRINTING['emit']:
						print('RefreshThread %i - Emit refresh (%s) %s' % (i+1, timePassed, self))
					self.goBaby.emit(timePassed)

					if timePassed < 0.45:
						time.sleep(0.1)
					if timePassed < 1:
						time.sleep(0.25)
					elif timePassed < 2:
						time.sleep(0.5)
					else:
						time.sleep(0.7)
				else:
					if _DEBUG_PRINTING['sleep']:
						print('sleep %i (%s) %s' % (i+1, timePassed, self))
					time.sleep(1)


class ThumbnailBaseClass(BaseDelegate):
	_transparentThumbnail =  {'path': qicons.gui.nothing}

	def __init__(self, parent, *args, **kwargs):
		super(ThumbnailBaseClass, self).__init__(parent, *args, **kwargs)
		self._placeholderImage = qgridconfig.QT_IMAGE_CLASS(THUMBCONF['placeHolderPath'])
		self._loadedPixmaps2 = {}
		self._pixmapThread = None

		if self._globalGridOptions2018['pixmap_thread']:
			self._setupPixmapThreads()
		else:
			self._loadedPixmaps = {}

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

		index = self.parent().model().index(row, column)
		self.parent().model().dataChanged.emit(index, index)

		LOADLOG.nag('Reset RefreshThread timer')
		if self._pixmapRefreshThread.timePassed == 0:
			self._pixmapRefreshThread.timePassed = time.time()
			##print('START THREAD')
			self._pixmapRefreshThread.start()
		else:
			self._pixmapRefreshThread.timePassed = time.time()

	def refresh(self, timePassed):
		# Force a refresh when thumbnails are ready
		view = self.parent()
		view.REFRESH_THREAD_TIMING = timePassed

		if view.isVisible():
			indexes = view.visibleIndexes()

			if indexes:
				view.model().dataChanged.emit(indexes[0], indexes[-1])

			if qshot.debug.PRINTING.filmstrip_layoutChanged:
				print('Emit layoutChanged: {0:.2f} - ({1})'
					  .format(timePassed, view.CONTROLLER.objectName()))
		else:
			LOADLOG.nag2('View hidden: <%s>' % view.objectName())