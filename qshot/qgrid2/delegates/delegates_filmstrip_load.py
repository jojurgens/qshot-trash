from __future__ import print_function

import os, time
from datetime import datetime
datetime.strptime('20110101','%Y%m%d') # https://stackoverflow.com/questions/16309650/python-importerror-for-strptime-in-spyder-for-windows-7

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

import qshot._timing
if qshot._timing.OPTIONS['FilmStripDelegate-newTiming']:
	TNEW = qshot._timing.MAIN_TIMING['FilmStripDelegate-newTiming']
else:
	TNEW = None

_QImageOrPixmap = QtGui.QImage if qgridconfig.USE_QIMAGE else QtGui.QPixmap

def _getThumbnailPath(thumbnail, thumbSize, globalGridOptions):
	if isinstance(thumbnail, basestring):
		path_template = thumbnail # when called from thread - fix later
	else:
		path_template = thumbnail['path']
	if '%' in path_template:
		path = path_template % thumbSize
	else:
		path = path_template

	if qshot.HOSTNAME.startswith('kr'):
		localpath = path.replace('\\', '/')\
		                .lower()\
		                .replace('s:/pipeline/qshot_storage2/thumbnails', 'C:/qvisten_pipeline/qshot_thumbnails')

		if not os.path.exists(localpath):
			path = Path(path)
			if path.exists():
				try:
					Path(path).copy(localpath)
					print('Copy '+localpath)
				except Exception as err:
					print(repr(err))
			else:
				print('Missing '+path)
		else:
			if not thumbnail or not thumbnail.get('created_at'):
				return localpath

			localfiledate = Path(localpath).modified().datetime
			if isinstance(thumbnail['created_at'], datetime):
				thumb_created = thumbnail['created_at']
			else:
				thumb_created = datetime.strptime(thumbnail['created_at'].split('.')[0],
				                                  '%Y-%m-%d %H:%M:%S')
			if thumb_created > localfiledate:
				path = Path(path)
				if path.exists():
					try:
						for f in Path(localpath).parent.files():
							f.remove()
						path.copy(localpath, copy2=False)
						print('Replace '+localpath)
					except Exception as err:
						print(repr(err))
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
					thumbnail, thumbSize, row, col = self.PENDING.pop(0)
					pathTemplate = thumbnail['path']
				except:
					continue
				key = (pathTemplate, thumbSize)
				if key not in self.LOADED:
					##:if TNEW:
					##:	TNEW['tm'] = ttime()

					path = _getThumbnailPath(thumbnail, thumbSize, self._globalGridOptions2018)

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
	_showTestImage = False
	_transparentThumbnail =  {'path': qicons.gui.nothing}

	def __init__(self, parent, *args, **kwargs):
		super(ThumbnailBaseClass, self).__init__(parent, *args, **kwargs)
		self._placeholderImage = _QImageOrPixmap(THUMBCONF['placeHolderPath'])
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

	def _getPixmap(self, index, thumbnail, thumbOrigWidth): # HtmlBox
		if self._showTestImage:
			return  QtGui.QImage(THUMBNAIL_CONFIG['testImagePath']) # haaa haaa haaa - see above
		if TNEW:
			tm = ttime()

		# thumbnail['path'], is, for example, u'...thumbnails/Version/30361/shot_thumbnail_%i.jpg'
		key = (thumbnail['path'], thumbOrigWidth)

		if 1:## self._guiType == 'QStyledItemDelegate':
			# Ugly none-threaded hacks. Gonna get rid of this. Used this with PyQt5,
			# When this is called by a delegate, the QPixmap loading *may* be
			# done in a separate thread.
			# Note that we also use instaLoad in subTabs, as there are some
			# gui refresh issues with threaded loading
			if (self.delegateConfig['instaLoadThumbnails']
			    or not self._globalGridOptions2018['pixmap_thread']):
				path = _getThumbnailPath(thumbnail, thumbOrigWidth,
				                         self._globalGridOptions2018)
				img = _QImageOrPixmap(path)
				if key not in self._loadedPixmaps:
					self._loadedPixmaps[key] = img
			else:
				# Threaded thumbnail loading
				if key in self._loadedPixmaps:
					if qgridconfig.USE_QIMAGE:
						# Use the QImage that already has been instanced by _PixmapThread
						img = self._loadedPixmaps[key]
					else:
						# QPixMap can't be created in a thread, so the cache
						# only contains QImage instances. Create the QPixmap now.
						# Presumably this *may* still be faster because the image has
						# already been loaded (or perhaps cached by the server's
						# file system, but haven't really tested this)
						##TNEW['] = time.time()
						img = QtGui.QPixmap(self._loadedPixmaps[key])
				else:
					# Insert the thumbnail path into load queue
					entry = [thumbnail.copy(), thumbOrigWidth, index.row(), index.column()]
					##if entry in self._pixmapThread.PENDING: pass; else:
					self._pixmapThread.PENDING.insert(0, entry)
					# Show a transparent image until the real one is ready
					img = self._placeholderImage
		##else:
		##	# Used in widget; no threaded image loading
		##	if qgridconfig.THUMBNAIL_PROXY \
		##	   and thumbnail['path'] and '%' in thumbnail['path']:
		##		img = _QImageOrPixmap(thumbnail['path'] % 64)
		##	elif '%' in thumbnail['path']:
		##		img = _QImageOrPixmap(thumbnail['path'] % thumbOrigWidth)
		##	else:
		##		img = _QImageOrPixmap(thumbnail['path']) # os.path.exists(thumbnail['path'])

		if TNEW:
			do_timing_stuff('tt_getPixmap', tm)
		return img