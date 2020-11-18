__all__ = ['FilmStripDelegate']

import os, time
ttime = time.time

import qshot
from qshot.qt import QtGui, QtCore, Qt, PainterSaveRestore
import qshot.config
import qshot.icons2 as qicons
from qshot.config.tasks import STATUSES
import qshot._timing
from qshot.qgrid2 import config as qgridconfig
from qshot.qgrid2.config import THUMBNAIL_CONFIG, QT_IMAGE_CLASS, CINEMASCOPE_HACK
import qshot.thumbnail
from delegates_base import BaseDelegate
from .. import constants as qgconst

if qgridconfig.FAST_AND_BUGGY:
	from delegates_filmstrip_load import ThumbnailBaseClass
else:
	from delegates_filmstrip_loadslow import ThumbnailBaseClass
from delegates_filmstrip_load import _getThumbnailPath

import qshot.loggers2 as loggers2
_LOGNAME = 'qshot.qgrid2.delegates'
LOG = loggers2.getLogger(_LOGNAME)

_LOGNAME = loggers2.getLogName(__file__)
LOADLOG = loggers2.getLogger(_LOGNAME+'.ThumbLoad')
LOADLOG.setLevel(qgridconfig.LOGLEVELS['filmstrip'])

_SHOW_TESTIMAGE = False

if qshot._timing.OPTIONS['FilmStripDelegate-newTiming']:
	TNEW = qshot._timing.MAIN_TIMING['FilmStripDelegate-newTiming']
else:
	TNEW = None
_USER = qshot.LoggedInUser.user.shortname

class FilmStripDelegate(ThumbnailBaseClass):
	_guiType = 'QStyledItemDelegate'

	def paint(self, painter, option, index):
		if TNEW:
			tm = ttime()
			tm_entry = TNEW['tt_PAINT_TOTAL']

		itemX, colConfigX, rowDataX, cellDataX, filmstrip, thumbnail = _getData(self, index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		fontColor, backgroundColor = \
		    self.getColors2019(painter, option, index, colConfigX)
		painter.fillRect(option.rect, backgroundColor)

		# draw image etc
		_paintFilmStrip(self, painter, option, index,
		                itemX, colConfigX, rowDataX, cellDataX, filmstrip, thumbnail)
		self.drawGrid(painter, option, index, colConfigX,
		              drawTopGridLine=False, drawBottomLine=True)

		if TNEW:
			do_timing_stuff('tt_PAINT_TOTAL', tm)
##			tm_entry = TNEW['tt_PAINT_TOTAL']
##			if print_every and tm_entry[0] > 0 and tm_entry[0] % print_every == 0:
##				print 'PAINT', TNEW

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable

	def createEditor(self, parent, option, index):
		# BaseDelegate's createEditor isn't called by PySide for some reason
		pass

	def _getPixmap(self, index, path_template, thumbOrigWidth): # HtmlBox
		if _SHOW_TESTIMAGE:
			return  QtGui.QImage(THUMBNAIL_CONFIG['testImagePath']) # haaa haaa haaa - see above
		if TNEW:
			tm = ttime()

		# path template is, for example, u'...thumbnails/Version/30361/shot_thumbnail_%i.jpg'
		key = (path_template, thumbOrigWidth)

		if self._guiType == 'QStyledItemDelegate':
			# Ugly none-threaded hacks. Gonna get rid of this. Used this with PyQt5,
			# When this is called by a delegate, the QPixmap loading *may* be
			# done in a separate thread.
			# Note that we also use instaLoad in subTabs, as there are some
			# gui refresh issues with threaded loading
			if ((qgridconfig.FAST_AND_BUGGY
			     and self.delegateConfig['instaLoadThumbnails'])
			    or not self._globalGridOptions2018['pixmap_thread']
			    or qshot._KARDEMOMME_FIXES):
				path = _getThumbnailPath(path_template, thumbOrigWidth, self._globalGridOptions2018)
				img = QT_IMAGE_CLASS(path)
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
					entry = [path_template, thumbOrigWidth, index.row(), index.column()]
					##if entry in self._pixmapThread.PENDING: pass; else:
					self._pixmapThread.PENDING.insert(0, entry)
					# Show a transparent image until the real one is ready
					img = self._placeholderImage
		else:
			# Used in widget; no threaded image loading
			if qgridconfig.THUMBNAIL_PROXY \
			   and path_template and '%' in path_template:
				img = QT_IMAGE_CLASS(path_template % 64)
			elif '%' in path_template:
				img = QT_IMAGE_CLASS(path_template % thumbOrigWidth)
			else:
				img = QT_IMAGE_CLASS(path_template) # os.path.exists(path_template)

		if TNEW:
			do_timing_stuff('tt_getPixmap', tm)
		return img






class __METHODS:
	pass




if 1:
	# The remaining are NOT methods on the class yet. Long Story!

	def do_timing_stuff(key, tm):
		if TNEW:
			TNEW[key][0] += 1
			TNEW[key][1] += ttime() - tm

	def __PAINT(): pass

	def _paintFilmStrip(self, painter, option, index,
	                    itemX, colConfigX, rowDataX, cellDataX, filmstrip, thumbnail,
	                    parentIsWidget=False,
	                    showQuicktimeIcon=False): # HtmlBox
		if TNEW:
			T = TNEW['_timing']
			T['t_PAINT_FILMSTRIP'] = ttime()

		if parentIsWidget:
			VIEW_TYPE = None
		else:
			VIEW_TYPE = self.parent().CONTROLLER.viewManager.currentViewType # ugly
			self.viewType = VIEW_TYPE

		is_filmstrip = filmstrip and filmstrip['path'] and self.isUnderCursor(index)
		is_thumbnail = thumbnail and not is_filmstrip

		#-----------------------------------------------------------------------

		RECT = option.rect
		if is_filmstrip:
			"""
			Figure out scale and offset amount of filmstrip in order to show the
			correct frame, then return that frame as a QImage/QPixMap."""
			pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth, filmstripDebug = \
			    _getFilmStripFrame(self, RECT, filmstrip)
			#if CINEMASCOPE_HACK:
			#	thumbOrigHeight = 135
			#	scaleFactor = 2.39
			#	shitSais = pixmap.size()
			#	print(('{shitSais} - filmstrip 2892: scaleFactor:{scaleFactor}, thumbOrigHeight:{thumbOrigHeight},'
			#		   ' thumbOrigHeight:{thumbOrigHeight}, thumbOrigWidth:{thumbOrigWidth}').format(**locals()))
            #
			if (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth) == (None,None,None,None):
				is_filmstrip = False
				is_thumbnail = True

		elif is_thumbnail:
			pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\
			    _get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail)
		else:
			pixmap = None
			return
		#-----------------------------------------------------------------------

		if TNEW:
			T['tm_b'] = ttime()

		# Decide border (how much space around thumbnail in cell). This varies
		# depending on whether this is grid, box or card view
		rectWidth = RECT.width()
		if parentIsWidget:
			borderX2, borderY, borderX1 = 0,0,0
		else:
			borderX2, borderY, borderX1 = _getBorders(self, VIEW_TYPE, rectWidth)
		rectWidth = rectWidth - borderX1##-borderX2

		if VIEW_TYPE=='cardView':
			rectWidth = rectWidth - 180
			imageHeight = rectWidth / self.delegateConfig['thumbnailRatio']

		elif VIEW_TYPE=='boxView':
			imageHeight = rectWidth / self.delegateConfig['thumbnailRatio']

		else:
			# standard grid view
			if thumbOrigHeight and scaleFactor:
				if self.isUnderCursor(index) and filmstrip:
					imageHeight = thumbOrigHeight / scaleFactor
				else:
					imageHeight = thumbOrigHeight / scaleFactor
			else:
				imageHeight = 123
			imageHeight = RECT.height()
		try:
			origFactor  = float(thumbOrigWidth)/float(thumbOrigHeight)
			finalFactor = float(rectWidth)/float(imageHeight)
		except:
			# UGLY UGLY UGLY - none standard aspect ratios hack
			origFactor = finalFactor = 1

		if TNEW:
			do_timing_stuff('_paintFilmStrip-B', T['tm_b'])

		if not pixmap:
			pixmap = self._placeholderImage

		if pixmap.width()==0:
			# Image probably doesn't xist on disk
			pixmap = self._placeholderImage

		if THUMBNAIL_CONFIG['scale']:
			# scale the image to fit inside area
			PIXMAP_BEFORE_TRANSFORM = pixmap

			if CINEMASCOPE_HACK and is_thumbnail:
				pixmap = _scaleThumbnail(pixmap, option.rect.width(), option.rect.height(),
					                     thumbOrigWidth, thumbOrigHeight)
			else:
				pixmap = _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor,
					                  scaleFactor, thumbOrigWidth, rectWidth, imageHeight,
					                  thumbOrigHeight)
				##if CINEMASCOPE_HACK and is_filmstrip:
				##	print(pixmap.size())

		painter.save()

		x,y,w,h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
		if pixmap:
			if TNEW:
				T['tm_c'] = ttime()

			pixmap_width = pixmap.width()

			if thumbOrigWidth == thumbOrigHeight:
				# square thumbnail
				centerImageOffset = int((w - pixmap_width)/2)

			if VIEW_TYPE=='cardView':
				centerImageOffset = 0
			elif VIEW_TYPE=='boxView':
				centerImageOffset = 0
			else:
				centerImageOffset = int((w - pixmap_width)/2)
				if centerImageOffset < 0:
					centerImageOffset = 0

			if TNEW:
				do_timing_stuff('_paintFilmStrip-C', T['tm_c'])
				T['rect'] = ttime()

			# Comment from 2014:
			# I don't think offsetting with bordeX is correct; maybe image is squashed - fix later
			clipRect = QtCore.QRect(x + borderX1,# - int(offset/scaleFactor),
			                        y + borderY,
			                        w - borderX2, h+40)

			imageRect = QtCore.QRect(x + borderX1 + centerImageOffset,# - int(offset/scaleFactor),
			                         y + borderY,
			                         pixmap_width - borderX2,
			                         imageHeight)

			painter.setClipRect(clipRect)

			if TNEW:
				do_timing_stuff('tt_setRect', T['rect'])
				T['_paintFilmStrip-D'] = ttime()

			if (rowDataX.get('version_latest') not in (None, 'deferred_load')
			    and rowDataX['version_latest'].get(qshot.constants.VERSION_HACK_this_is_the_step_we_want) is False):
				# Paint transparent thumbnail/text on versions with other steps (HACK!!)
				painter.setOpacity(0.3)

			if qgridconfig.USE_QIMAGE:
				painter.drawImage(imageRect, pixmap)
			else:
				painter.drawPixmap(imageRect, pixmap)

			if TNEW:
				do_timing_stuff('_paintFilmStrip-D', T['_paintFilmStrip-D'])
				T['_paintFilmStrip-E'] = ttime()

		if is_filmstrip and self._globalGridOptions2018['show_filmstrip_overlay']:
			_drawFilmstripDebugOverlay(self, painter, x, y, locals().copy())

		# temp inline hack - show overlay icon
		if rowDataX.get('entity_type')==qshot.constants.GALLERY and VIEW_TYPE=='boxView':
			_paintGalleryIcons(self, index, rowDataX, painter, w, x, y, borderX1, borderY)

		if (rowDataX.get('entity_type') in ('Shot', 'Slate')
		    and rowDataX['projectname']==qshot.KARDEMOMMEBY
		    and _USER in ('Jo', 'Angel', 'Morten.S')):
			_paintShotIcons(self, option, index, rowDataX, painter, w, x, y, borderX1, borderY)

		if showQuicktimeIcon:
			_paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY)

		if VIEW_TYPE=='boxView' and _paintWhat(self, 'text', w):
			_thumbBox_paintText(self, painter, option, index,
			                    imageHeight, borderX1, borderX2,
			                    rowDataX)
		elif VIEW_TYPE=='cardView':
			textWidth = clipRect.width() - imageRect.width() - 10
			doc, HTML = self._getCardHtml(textWidth, rowDataX, doc=None)
			doc.setHtml(HTML)

			if clipRect:
				clipRect.setHeight(clipRect.height()-10)
				painter.setClipRect(clipRect)

			# position the QTextDocument
			painter.translate(QtCore.QPoint(x+rectWidth+10, y))

			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			doc.documentLayout().draw(painter, ctx)

		if TNEW:
			do_timing_stuff('_paintFilmStrip-E', T['_paintFilmStrip-E'])
			T['_paintFilmStrip-F'] = ttime()

		painter.restore()

		if index:
			self.drawGrid(painter, option, index, colConfigX)

		if TNEW:
			do_timing_stuff('_paintFilmStrip-F', T['_paintFilmStrip-F'])
			do_timing_stuff('t_PAINT_FILMSTRIP', T['t_PAINT_FILMSTRIP'])

	def _getData(self, index): # HtmlBox
		"""
		Get itemX, colConfigX, rowDataX, cellDataX from index, and the
		thumbnail/filmstrip entry from the original sourcedata.

		TODO: If no thumbnail specified, or deferred load, return
		transparent.png"""
		if TNEW:
			__tm_all = ttime()

		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if not rowDataX:
			return itemX, colConfigX, rowDataX, cellDataX, None, None
		if 'thumbnail' not in rowDataX:
			# todo: thumbnail placeholder data MUST be set by the reader
			rowDataX['thumbnail'] = 'not_extracted'

		if rowDataX['thumbnail'] in ('deferred',None,'not_extracted'):
			thumbnailData = qshot.thumbnail.extract_thumbnail(rowDataX, sql=True, inject=True)
		else:
			thumbnailData = rowDataX['thumbnail']
		if 'filmstrip' not in thumbnailData:
			thumbnailData['filmstrip'] = {}
		if 'thumbnail' not in thumbnailData:
			thumbnailData['thumbnail'] = {}

		if TNEW:
			do_timing_stuff('tt_getData', __tm_all)

		if not thumbnailData:
			return (itemX, colConfigX, rowDataX, cellDataX, None, None)
		else:
			return (itemX, colConfigX, rowDataX, cellDataX,
			        thumbnailData['filmstrip'], thumbnailData['thumbnail'])


	def _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor, scaleFactor,
		             thumbOrigWidth, rectWidth, imageHeight, thumbOrigHeight): # HtmlBox
		if TNEW:
			tm = ttime()
		# I honestly dont remember what this is supposed to do. But there are
		# issues with square thumbnails being shown in 16:9 boxes *asset tasks, for
		# example, so this needs to be looked into
		if is_thumbnail and (int(origFactor) != int(finalFactor)):
			if not THUMBNAIL_CONFIG['scaleTwice']:
				pixmap = pixmap.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
				                       *THUMBNAIL_CONFIG['quality'])
			else:
				# First scale up image to twice the desired size, then scale it
				# down to target size. This gives better quality, but is twice as slow
				# Huh - why scale up to 12? Must be a typo
				pixmap = pixmap.scaled(thumbOrigWidth*12, imageHeight*2)\
				    .scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
				            *THUMBNAIL_CONFIG['quality'])
		elif thumbnail:
			pixmap = _scaleThumbnail(pixmap, rectWidth, imageHeight,
			                         thumbOrigWidth, thumbOrigHeight)
		if TNEW:
			do_timing_stuff('tt_scalePixmap', tm)
		return pixmap


	def _scaleThumbnail(pixmap, rectWidth, imageHeight, thumbOrigWidth, thumbOrigHeight): # HtmlBox
		# This will print 'QPixmap::scaled: Pixmap is a null pixmap' if file missing
		if TNEW:
			tm = ttime()
		scaledImageWidth, scaledImageHeight = rectWidth, int(imageHeight)
		if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
			# square thumb
			scaledImageWidth = scaledImageHeight

		if not THUMBNAIL_CONFIG['scaleTwice']:
			pixmap = pixmap.scaled(scaledImageWidth, scaledImageHeight,
			                       *THUMBNAIL_CONFIG['quality'])
		else:
			# First scale up image to twice the desired size, then scale it
			# down to target size. This gives better quality, but is twice as slow
			pixmap = pixmap.scaled(scaledImageWidth*2, scaledImageHeight*2)\
			    .scaled(scaledImageWidth, scaledImageHeight,
			            *THUMBNAIL_CONFIG['quality'])
		if TNEW:
			do_timing_stuff('tt_scaleThumbnail', tm)
		return pixmap


	def _getFilmStripFrame(self, RECT, filmstrip): # HtmlBox
		"""
		Figure out scale and offset amount of filmstrip (using _getFilmstripCropScale),
		in order to show the correct frame, then return that frame as a QImage/QPixMap.
		Note that we *first* crop the image, *then* scale it.
		"""
		frameWidth = 320
		filmstrip_path = filmstrip['path']
		filmstrip_path = (filmstrip_path % frameWidth).replace('//','/')

		if qshot._KARDEMOMME_FIXES:
			localpath = filmstrip_path.replace('\\', '/')\
				                      .lower()\
			                          .replace('s:/pipeline/qshot_storage2/thumbnails', 'C:/qvisten_pipeline/qshot_thumbnails')
			if not os.path.exists(localpath) and os.path.exists(filmstrip_path):
				qshot.Path(filmstrip_path).copy(localpath)
				print(localpath)
			pixmap = QtGui.QImage(localpath)
		else:
			pixmap = QtGui.QImage(filmstrip_path)


		# TODO 2014-10-20: HANDLE MISSING IMGS HERE - SCALEFACTOR IS NONE
		# fixme 2018-01-07: Combine _getFilmStripFrame/_getFilmstripCropScale?
		crop, scaleFactor, filmstripDebug =\
		    _getFilmstripCropScale(self, RECT, filmstrip, pixmap)

		if scaleFactor is None:
			# Appearantly no filmstrip of given size exists?
			return None, None, None, None, None

		#imageHeight = filmstrip['imageHeight'] / scaleFactor

		if crop is None:
			LOG.warn('crop is none')
			return

		pixmap = pixmap.copy(*crop)
		thumbOrigHeight = 180 # oh lordie lord, on IKnutsen2 (scope) it's 135!
		thumbOrigWidth = 320
		return (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth, filmstripDebug)


	def _get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail): # HtmlBox
		if TNEW:
			tm = ttime()
		try:
			thumbOrigWidth, thumbOrigHeight = _getSizeFromThumbnailEntity(self, RECT, thumbnail)
		except:
			thumbOrigWidth, thumbOrigHeight = _getSizeFromThumbnailEntity(self, RECT, thumbnail)

		# end of thumbnail size getting
		thumbnail_path = thumbnail['path']

		if thumbnail_path:
			pixmap = self._getPixmap(index, thumbnail_path, thumbOrigWidth)

			thumbnail['imageHeight'] = thumbOrigHeight## pixmap.height()
			if thumbnail['imageHeight']==0:
				return
			scaleFactor = float(thumbnail['imageHeight']) / float(RECT.height())
		else:
			# HACK! ugly temp if missing thumb
			pixmap = self._transparent_png
			scaleFactor = 1
			thumbOrigWidth, thumbOrigHeight, scaleFactor = 1,1,1

		#imageHeight = thumbOrigHeight / scaleFactor
		return pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight


	def _getSizeFromThumbnailEntity(self, RECT, thumbnail): # HtmlBox
		currentWidth = RECT.width() # - offset if thumbbox
		if thumbnail==self._transparentThumbnail:
			return RECT.width(), RECT.height()

		if len(thumbnail['sizes'])==1:
			# Old style sizes - eg Project: [(320, 180)] - also AssetFile, User pages
			if thumbnail['sizes'] and isinstance(thumbnail['sizes'][0], int):
				thumbOrigWidth = thumbnail['sizes'][0]
				thumbOrigHeight = {64:36, 128:72, 128:72, 240:135,
				                   320:180, 512:288, 720:405}[thumbOrigWidth]
			else:
				thumbOrigWidth = thumbnail['sizes'][0][0]
				thumbOrigHeight = thumbnail['sizes'][0][1]

		thumbSize = thumbnail['sizes'][-1]
		if isinstance(thumbSize, (list,tuple)):
			# Some thumbnail configs have just [(w, h)] - Project, for example,
			# instead of a list of possible sizes.
			thumbSize = thumbSize[0]
		if RECT.width() > thumbSize:
			if isinstance(thumbSize, int):
				thumbOrigWidth = thumbSize
				thumbOrigHeight = None
			else:
				thumbOrigWidth, thumbOrigHeight = thumbSize
		else:
			for size in thumbnail['sizes']:
				if isinstance(size, int):
					# 2.3 style: Storing only width. Are we gonna store both?
					# TEMP UGLY BUD
					width = size
					height = None
				else:
					width, height = size
				if width >= currentWidth:
					thumbOrigWidth = width
					thumbOrigHeight = height
					break

		if not thumbOrigHeight:
			if thumbOrigWidth:
				#qgridconfig.THUMBNAIL_SIZES
				thumbOrigHeight = { 64:  36,
				                    128:  72,
				                    150:  150, # pelle2 uses this
				                    240: 135,
				                    320: 180,
				                    512: 288,
				                    720: 405}[thumbOrigWidth]
			else:
				thumbOrigHeight = 111
		if not thumbOrigWidth:
			thumbOrigWidth = 100

		return thumbOrigWidth, thumbOrigHeight

	def _getBorders(self, VIEW_TYPE, rectWidth): # HtmlBox
		""" Decide border (how much space around thumbnail in cell). This varies
		depending on whether this is grid, box or card view"""
		if VIEW_TYPE=='boxView':
			if _paintWhat(self, 'boxBorder', rectWidth):
				borderX1,borderX2,borderY = 5,5,5
			else:
				borderX1,borderX2,borderY = 0,0,0
		elif VIEW_TYPE=='cardView':
			borderX1,borderX2,borderY = 5,0,6
		else:
			borderX1,borderX2,borderY  = 0,0,0
		return borderX2, borderY, borderX1

	def _paintGalleryIcons(self, index, data, painter, w, x, y, borderX1, borderY): # HtmlBox ONLY
		if not _paintWhat(self, 'galleryIcon', w):
			return
		cardView = self.parent().CONTROLLER.viewManager.currentViewType=='cardView'

		status = data['status']
		format = data['format']
		if status:
			statusIconPos = [x+w-16, x + borderX1][cardView]

			pixmap = STATUSES[status].icon.getQPixmap()
			iconRect = QtCore.QRect(statusIconPos,
			                        y + 5,
			                        pixmap.width(),
			                        pixmap.height())
			painter.drawPixmap(iconRect, pixmap)

		leftPos = x + borderX1
		if format=='movie':
			# paint assetFile movie icon
			if cardView and status:
				leftPos += 16
			pixmap2 = qicons.filetypes.mov.getQPixmap()
			iconRect2 = QtCore.QRect(leftPos,
			                         y + 10,
			                         16,
			                         16)
			painter.drawPixmap(iconRect2, pixmap2)
			leftPos += 16

		elif format=='imseq':
			leftPos += borderX1
			# paint assetFile movie icon
			leftPos = x + borderX1
			if cardView and status:
				leftPos += 16
			pixmap2 = qicons.apps.rv.getQPixmap()
			iconRect2 = QtCore.QRect(leftPos,
			                         y + 10,
			                         14,
			                         14)
			painter.drawPixmap(iconRect2, pixmap2)
			leftPos += 16

		if self.isUnderCursor(index):
			text = 'File saved %s\nAdded by %s, %s' % (data['file_modified'].strftime('%Y-%m-%d'),
			                                           data['created_by_str'],
			                                           data['created_at'].strftime('%Y-%m-%d'),)
			if data['type']:
				text = '%s\n%s' % (data['type'].capitalize(),  text)
			if data['status_changed']:
				text += '\nStatus changed: %s' % (data['status_changed'].strftime('%Y-%m-%d'))

			lineCount = len(text.split('\n'))
			lineLength = max(text.split('\n'), key=len)

			fontMetrics = QtGui.QFontMetrics(painter.font())
			lineLength = 0
			for line in text.split('\n'):
				length = fontMetrics.width(line)
				if length > lineLength:
					lineLength = length

			textRect = QtCore.QRect(leftPos, y,
			                        lineLength + 12,
			                        fontMetrics.height() * lineCount + 12)

			painter.fillRect(textRect, QtGui.QColor(0, 0, 0, 80))

			fontColor = QtGui.QColor('white')
			painter.setPen(fontColor.toRgb())
			painter.drawText(QtCore.QRect(x, y + 7, 666, 666),
			                 Qt.AlignLeft|Qt.AlignTop, text)


	def _paintShotIcons(self, option, index, data, painter, w, x, y, borderX1, borderY):
		if data['entity_type']=='Shot':
			focalLength = data['sm_focallength']
		else:
			try:
				focalLength = int(float(data['focal_length']))
			except:
				focalLength = None
		moco = 'moco' in data['tagstr'] if data['entity_type']=='Shot' else data['moco']

		if self.parent().CONTROLLER.viewManager.currentViewType=='boxView':
			leftPos = x + 7
			rightPos = x + w - 20
			topPos = y + option.rect.height()-15
			fontColor = 'orange'
		else:
			leftPos = x + 2
			rightPos = x + w - 15
			topPos = y + 1
			fontColor = 'yellow'

		fontColor = QtGui.QColor(fontColor)
		painter.setPen(fontColor.toRgb())
		if focalLength:
			painter.drawText(QtCore.QRect(leftPos, topPos, 30, 12),
		                     Qt.AlignLeft|Qt.AlignTop, '%s' % focalLength)
		if moco:
			painter.drawText(QtCore.QRect(rightPos, topPos, 12, 12),
		                     Qt.AlignLeft|Qt.AlignTop, 'M')


	def _paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY):

		pixmap = qicons.apps.quicktime.getQPixmap()
		iconRect = QtCore.QRect(x + w - 25,
		                        y + 5,
		                        12, 12)
		painter.drawPixmap(iconRect, pixmap)

	def _getFilmstripCropScale(self, rect, filmstrip, deprecated_pixmap_arg, stupidArgumentWeDontNeed=True):
		# HtmlBox
		# Get mouse position. This is relative to the QTreeView, NOT the hovered
		# cell so if the filmstrip cell isn't in the FIRST column, this won't work
		mouseLocalX = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
		mouseLocalX -= rect.x()

		frameWidth = 320#filmstrip['sizes'][320]#[option.rect.width()>320]
		if 'imageWidth' not in filmstrip:
			filmstrip['imageWidth'] = deprecated_pixmap_arg.width()
			filmstrip['imageHeight'] = deprecated_pixmap_arg.height()

		if filmstrip['imageWidth']==0:
			# file probably missing
			return None, None, None

		frameCount = filmstrip['frames']
		if frameCount == 0:
			# Only seen this on kutoppen/Sequence/3112/q044.0_filmstrip_%i.jpg
			frameCount = len(filmstrip['framenums'])
		unitsPerFrame = frameWidth / frameCount ## config['unitsPerFrame'].value()# / scaleFactor
		scaleFactor = float(filmstrip['imageHeight']) / float(rect.height())

		mouseLocalX_scaled = mouseLocalX * scaleFactor
		if mouseLocalX_scaled == 0:
			mouseLocalX_scaled = 1

		offset = int(frameWidth * int(mouseLocalX_scaled / unitsPerFrame))

		# hacky: just make sure we dont move past the width of image
		if offset > filmstrip['imageWidth']-frameWidth:
			offset = filmstrip['imageWidth'] - frameWidth
		if offset < 0:
			offset = 0

		crop = (offset, 0, frameWidth, filmstrip['imageHeight'])
		del(filmstrip, deprecated_pixmap_arg, self, stupidArgumentWeDontNeed)
		return crop, scaleFactor, locals()


	def __paintImage(self, painter, option, index, cell, pth=''): # not in use - overlaps with delegates.ImageDelegate
		if not pth:
			if isinstance(cell.value, basestring):
				pth = cell.value
			else:
				pth = cell.value['thumbnail_path']

		if '%' in pth: # elif sizes
			# Using multiple resolutions. The View will have decided the best
			# one for current column width
			pth = pth % self._delegatesSharedConfig['thumbSize']

		# load all at once
		if pth not in self.PIXMAPS:
			self.PIXMAPS[pth] = QtGui.QPixmap(pth)

		rect = QtCore.QRect(option.rect.left(),
		                    option.rect.top(),
		                    self._delegatesSharedConfig['thumbnailWidth'],
		                    self._delegatesSharedConfig['delegateRowHeight'])
		painter.save()
		painter.drawPixmap(rect, self.PIXMAPS[pth])
		pen = QtGui.QPen(Qt.transparent)
		pen.setWidth(44)
		painter.setPen(pen)
		painter.drawRect(rect)
		painter.restore()

		if qshot.DEV:
			self.count_calls += 1
			cell['tooltip'] = '%i - rect.left/top: %s/%s - w/h: %i/%i<br>%s' \
			    % (self.count_calls, option.rect.left(), option.rect.top(),
			       self._delegatesSharedConfig['thumbnailWidth'],
			       self._delegatesSharedConfig['delegateRowHeight'], pth)

		self.drawGrid(painter, option, index, cell._columnConfig)


	def _drawFilmstripDebugOverlay(self, painter, x, y, kw):
		font = QtGui.QFont('courier')
		fontColor = QtGui.QColor('yellow')

		with PainterSaveRestore(painter):
			painter.setFont(font)
			painter.setPen(fontColor.toRgb())

			def line(title, text):
				return (title + ':').rjust(8) + ' ' + str(text)

			debug_text = [
				line('w/h', '{w}x{h} ({thumbOrigWidth}x{thumbOrigHeight})'.format(**kw)),
				line('mouse x',     kw['filmstripDebug']['mouseLocalX']),
				line('offset',      kw['filmstripDebug']['offset']),
				line('scale',       round(kw['scaleFactor'], 3)),
				line('crop',        kw['filmstripDebug']['crop']),
				line('centerImageOffset', kw['centerImageOffset']),
				line('x/y','{x}/{y}'.format(**kw)),
				line('origFactor/finalFactor', '%s/%s'%(kw['origFactor'],kw['finalFactor'])),
				''
			]

			debug_text = '\n'.join(debug_text)
			painter.drawText(QtCore.QRect(x + 3, y + 3, 666, 666),
				             Qt.AlignLeft|Qt.AlignTop, debug_text)


	def _thumbBox_paintText(self, painter, option, index, imageHeight,
	                        borderX1, borderX2, rowDataX): # HtmlBox
		rect = option.rect
		painter.setPen(self._cachedColors['fontColor'])

		if rect.height()<60:
			return
		x = rect.x() + borderX1
		y = rect.y()
		w = rect.width() - borderX2
		h = rect.height()-2

		textRect = QtCore.QRect(rect.x() + borderX1, ## - int(offset/scaleFactor),
		                        imageHeight + 2,
		                        rect.width() - borderX2,
		                        rect.height())
		textPoint = QtCore.QPoint(rect.x() + borderX1,
		                          imageHeight + 2)

		item = index.internalPointer()
		# cheap QLoad hack - should use columnConfig for this
		text = (rowDataX['name'] if rowDataX.get('entity_type') == 'ProjectFile'\
		        else rowDataX['code'])

		painter.drawText(x, y, w, h,
		                 Qt.AlignCenter | Qt.AlignBottom,
		                 text)

def _paintWhat(self, what, width):
	MINIMUM_WIDTH = 100
	if all([what == 'galleryIcon',
	        self.viewType == 'boxView',
	        width < MINIMUM_WIDTH]):
		return False
	if all([what == 'boxBorder',
	        self.viewType == 'boxView',
	        width < MINIMUM_WIDTH]):
		return False
	if all([what == 'text',
	        self.viewType == 'boxView',
	        width < MINIMUM_WIDTH]):
		return False
	return True
