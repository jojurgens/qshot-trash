from __future__ import print_function, absolute_import, division
__all__ = ['FilmStripDelegate']

import time
ttime = time.time


import qshot
from qshot.qt import QtGui, QtCore, Qt, PainterSaveRestore
import qshot.config
import qshot.icons2 as qicons
import qshot.core._timing
import qshot.thumbnail
from qshot.config.tasks import STATUSES
from qshot import loggers
from .. import config as qgridconfig
from .. config import THUMBNAIL_CONFIG, CINEMASCOPE_HACK
from . delegates_filmstrip_load import ThumbnailBaseClass

LOG = loggers.getLogger('qshot.qgrid.filmstrip')
LOADLOG = loggers.getLogger(__name__+'.ThumbLoad')
LOADLOG.setLevel(qgridconfig.LOGLEVELS['qshot.qgrid.filmstrip'])

if qshot.core._timing.OPTIONS['FilmStripDelegate-newTiming']:
	TNEW = qshot.core._timing.MAIN_TIMING['FilmStripDelegate-newTiming']
else:
	TNEW = None

_CLEAN_2024 = qshot.DEBUGMODE

# Deleted some code for painting icons - __paintImage(), _paintShotIcons - ae794cd06568cc10459d7a9c3e30d159a3479238


class FilmStripDelegate(ThumbnailBaseClass):
	_guiType = 'QStyledItemDelegate'

	def paint(self, painter, option, index):
		"""
		Renders the cell's content, including filmstrip or thumbnail images.

		This method overrides the paint method to draw the cell content, handling different view types,
		hover states, and drawing images accordingly.
		"""
		if TNEW:
			# Start timing if TNEW is enabled
			tm = ttime()

		#if hasattr(self, 'x_colConfigX'):
		#	del self.x_colConfigX
		#	del self.x_rowDataX
		#	del self.x_cellDataX
		#	del self.x_filmstrip
		#	del self.x_thumbnail
		#	#del self.x_filmstripDebug
		#	#del self.x_finalFactor
		#	del self.x_imageHeight
		#	del self.x_is_filmstrip
		#	del self.x_is_thumbnail
		#	del self.x_origFactor
		#	del self.x_pixmap
		#	del self.x_rectWidth
		#	del self.x_rectWidth1
		#	del self.x_scaleFactor
		#	del self.x_thumbOrigHeight
		#	del self.x_thumbOrigWidth

		# Retrieve necessary data for painting
		itemX, colConfigX, rowDataX, cellDataX, filmstrip, thumbnail = self._getData(index)
		if _CLEAN_2024:
			self.x_colConfigX = colConfigX
			self.x_rowDataX = rowDataX
			self.x_cellDataX = cellDataX
			self.x_filmstrip = filmstrip
			self.x_thumbnail = thumbnail

		if itemX.isGroupingRow:
			# If it's a grouping row, use the group row painter
			return self.paintGroupRow(painter, option, index)

		# Get font and background colors based on the item state
		fontColor, backgroundColor = \
			self.getColors2019(painter, option, index, colConfigX)
		# Fill the cell background
		painter.fillRect(option.rect, backgroundColor)

		# Draw the image (filmstrip or thumbnail)
		self._paintFilmStrip(painter, option, index,
		                itemX, colConfigX, rowDataX, cellDataX, filmstrip, thumbnail)
		# Draw grid lines
		self.drawGrid(painter, option, index, colConfigX,
		              drawTopGridLine=False, drawBottomLine=True)

		if TNEW:
			# Record timing information
			do_timing_stuff('tt_PAINT_TOTAL', tm)

	def flags(self, index):
		"""
		Returns the item flags for the given index, setting the item as enabled and selectable.
		"""
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable

	def createEditor(self, parent, option, index):
		"""
		Creates an editor widget for the item.

		Overrides the createEditor method to provide a custom editor when editing is enabled.
		"""
		# BaseDelegate's createEditor isn't called by PySide for some reason
		if qshot.DEBUGMODE:
			# Call the superclass method for debugging purposes
			super(FilmStripDelegate, self).createEditor(parent, option, index)

	def _paintFilmStrip(self, painter, option, index,
	                    itemX, colConfigX, rowDataX, cellDataX, filmstrip, thumbnail,
	                    parentIsWidget=False,
	                    showQuicktimeIcon=False): # HtmlBox
		"""
		Paints the filmstrip or thumbnail image in the cell.

		This method handles the drawing of filmstrip images when hovering over a cell,
		or thumbnail images when not hovering. It adjusts scaling, borders, and overlays
		based on the view type and cell state.
		"""
		if _CLEAN_2024:
			assert colConfigX is self.x_colConfigX
			assert rowDataX   is self.x_rowDataX
			assert cellDataX  is self.x_cellDataX
			assert filmstrip  is self.x_filmstrip
			assert thumbnail  is self.x_thumbnail

		if TNEW:
			# Start timing if TNEW is enabled
			T = TNEW['_timing']
			T['t_PAINT_FILMSTRIP'] = ttime()

		if parentIsWidget:
			VIEW_TYPE = None
		else:
			# Get the current view type (grid, box, card)
			VIEW_TYPE = self.parent().CONTROLLER.viewManager.currentViewType # ugly
			self.viewType = VIEW_TYPE

		# Determine if we should display a filmstrip or thumbnail
		is_filmstrip = filmstrip and filmstrip['path'] and self.isUnderCursor(index)
		is_thumbnail = thumbnail and not is_filmstrip

		#-----------------------------------------------------------------------

		RECT = option.rect
		if is_filmstrip:
			"""
			Figure out scale and offset amount of filmstrip in order to show the
			correct frame, then return that frame as a QImage/QPixMap.
			"""

			pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth, filmstripDebug = \
			    self._getFilmStripFrame(RECT, filmstrip)
			#if CINEMASCOPE_HACK:
			#	thumbOrigHeight = 135
			#	scaleFactor = 2.39
			#	shitSais = pixmap.size()
			#	print(('{shitSais} - filmstrip 2892: scaleFactor:{scaleFactor}, thumbOrigHeight:{thumbOrigHeight},'
			#		   ' thumbOrigHeight:{thumbOrigHeight}, thumbOrigWidth:{thumbOrigWidth}').format(**locals()))
            #
			if (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth) == (None,None,None,None):
				# If we couldn't retrieve the filmstrip frame, fall back to thumbnail
				is_filmstrip = False
				is_thumbnail = True

		elif is_thumbnail:
			# Retrieve the thumbnail image and scaling factors
			pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\
			    self._get_thumbnail_ShizeSHIT(index, RECT, thumbnail)
			filmstripDebug = None
		else:
			pixmap = None
			return
		if _CLEAN_2024:
			self.x_pixmap, self.x_scaleFactor, self.x_thumbOrigHeight, self.x_thumbOrigWidth, self.x_filmstripDebug, self.x_is_filmstrip, self.x_is_thumbnail \
				= pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth, filmstripDebug, is_filmstrip, is_thumbnail
		#-----------------------------------------------------------------------

		if TNEW:
			T['tm_b'] = ttime()


		# Decide border (space around thumbnail in cell) based on view type
		rectWidth = RECT.width()
		self.x_rectWidth1 = rectWidth
		if parentIsWidget:
			borderX2, borderY, borderX1 = 0,0,0
		else:
			borderX2, borderY, borderX1 = self._getBorders(VIEW_TYPE, rectWidth)
		rectWidth = rectWidth - borderX1##-borderX2
		self.x_rectWidth = rectWidth

		if VIEW_TYPE=='cardView':
			# Adjustments specific to card view
			rectWidth = rectWidth - 180
			self.x_rectWidth = rectWidth
			imageHeight = int(rectWidth / self.delegateConfig['thumbnailRatio'])
			self.x_imageHeight = imageHeight

		elif VIEW_TYPE=='boxView':
			# Adjustments specific to box view
			imageHeight = int(rectWidth / self.delegateConfig['thumbnailRatio'])
			self.x_imageHeight = imageHeight

		else:
			# Standard grid view
			if thumbOrigHeight and scaleFactor:
				if self.isUnderCursor(index) and filmstrip:
					# Use adjusted height for filmstrip under cursor
					imageHeight = int(thumbOrigHeight / scaleFactor)
					self.x_imageHeight = imageHeight
				else:
					# Use adjusted height for thumbnail
					imageHeight = int(thumbOrigHeight / scaleFactor)
					self.x_imageHeight = imageHeight
			else:
				# Default image height
				imageHeight = 123
				self.x_imageHeight = imageHeight
			# Ensure image height matches cell height
			imageHeight = RECT.height()
			self.x_imageHeight = imageHeight
		try:
			# Calculate original and final aspect ratios
			origFactor  = float(thumbOrigWidth)//float(thumbOrigHeight)
			finalFactor = float(rectWidth)//float(imageHeight)
		except:
			# UGLY UGLY UGLY - none standard aspect ratios hack
			origFactor = finalFactor = 1
		if _CLEAN_2024:
			self.x_origFactor = origFactor
			self.x_finalFactor = finalFactor
			self.x_imageHeight = imageHeight

		if TNEW:
			# Record timing
			do_timing_stuff('_paintFilmStrip-B', T['tm_b'])

		if not pixmap:
			# Use placeholder image if pixmap is not available
			pixmap = self._placeholderImage
			if _CLEAN_2024:
				self.x_pixmap = pixmap
				pixmap.PIKK = 2938

		if pixmap.width() == 0:
			# Image file probably doesn't exist on disk
			pixmap = self._placeholderImage
			if _CLEAN_2024:
				self.x_pixmap = pixmap
				pixmap.PIKK = 3323

		if THUMBNAIL_CONFIG['scale']:
			# Scale the image to fit inside the area
			PIXMAP_BEFORE_TRANSFORM = pixmap

			if CINEMASCOPE_HACK and is_thumbnail:
				# Handle special scaling for CinemaScope thumbnails
				pixmap = _scaleThumbnail(pixmap, option.rect.width(), option.rect.height(),
					                     thumbOrigWidth, thumbOrigHeight)
				if _CLEAN_2024:
					self.x_pixmap = pixmap
					pixmap.PIKK = 4341
			else:
				# Scale the pixmap based on various factors
				pixmap = self._scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor,
				                           scaleFactor, thumbOrigWidth, rectWidth, imageHeight,
				                           thumbOrigHeight)
				if _CLEAN_2024:
					self.x_pixmap = pixmap
					pixmap.PIKK = 2318
				##if CINEMASCOPE_HACK and is_filmstrip:
				##	print(pixmap.size())

		painter.save()

		x,y,w,h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
		if pixmap:
			if TNEW:
				# Record timing
				T['tm_c'] = ttime()

			pixmap_width = pixmap.width()

			if thumbOrigWidth == thumbOrigHeight:
				# Center square thumbnails
				centerImageOffset = int((w - pixmap_width)//2)

			if VIEW_TYPE=='cardView':
				centerImageOffset = 0
			elif VIEW_TYPE=='boxView':
				centerImageOffset = 0
			else:
				centerImageOffset = int((w - pixmap_width)//2)
				if centerImageOffset < 0:
					centerImageOffset = 0

			if TNEW:
				# Record timing
				do_timing_stuff('_paintFilmStrip-C', T['tm_c'])
				T['rect'] = ttime()

			# Define the clipping rectangle for the image
			# Comment from 2014:
			# I don't think offsetting with bordeX is correct; maybe image is squashed - fix later
			clipRect = QtCore.QRect(x + borderX1,# - int(offset/scaleFactor),
			                        y + borderY,
			                        w - borderX2, h+40)

			# Define the rectangle where the image will be drawn
			imageRect = QtCore.QRect(x + borderX1 + centerImageOffset,# - int(offset/scaleFactor),
			                         y + borderY,
			                         pixmap_width - borderX2,
			                         imageHeight)

			# Set the clipping region, meaning the area where the image will be drawn
			painter.setClipRect(clipRect)

			if TNEW:
				do_timing_stuff('tt_setRect', T['rect'])
				T['_paintFilmStrip-D'] = ttime()

			if (rowDataX.get('version_latest') not in (None, 'deferred_load')
			    and rowDataX['version_latest'].get(qshot.constants.VERSION_HACK_this_is_the_step_we_want) is False):
				# Paint transparent thumbnail/text on versions with other steps (HACK!!)
				painter.setOpacity(0.3)

			if qgridconfig.USE_QIMAGE:
				# Draw the image
				painter.drawImage(imageRect, pixmap)
			else:
				# Draw the pixmap
				painter.drawPixmap(imageRect, pixmap)

			if TNEW:
				# Record timing
				do_timing_stuff('_paintFilmStrip-D', T['_paintFilmStrip-D'])
				T['_paintFilmStrip-E'] = ttime()

		if is_filmstrip and self._globalGridOptions2018['show_filmstrip_overlay']:
			# Draw overlay with debug information if enabled
			self._drawFilmstripDebugOverlay(painter, x, y, locals().copy())

		# Temporary inline hack - show overlay icons for specific entity types
		if rowDataX.get('entity_type')==qshot.constants.GALLERY and VIEW_TYPE=='boxView':
			self._paintGalleryIcons(index, rowDataX, painter, w, x, y, borderX1, borderY)

		if showQuicktimeIcon:
			# Paint QuickTime icon if requested
			self._paintQuicktimeIcon(painter, w, x, y, borderX1, borderY)

		if VIEW_TYPE=='boxView' and self._paintWhat('text', w):
			# Paint text below the thumbnail in box view
			self._thumbBox_paintText(painter, option, index,
			                         imageHeight, borderX1, borderX2,
			                         rowDataX)
		elif VIEW_TYPE=='cardView':
			# Paint text in card view
			textWidth = clipRect.width() - imageRect.width() - 10
			doc, HTML = self._getCardHtml(textWidth, rowDataX, doc=None)
			doc.setHtml(HTML)

			if clipRect:
				# Adjust clipping rectangle
				clipRect.setHeight(clipRect.height()-10)
				painter.setClipRect(clipRect)

			# Position the QTextDocument
			painter.translate(QtCore.QPoint(x+rectWidth+10, y))

			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			doc.documentLayout().draw(painter, ctx)

		if TNEW:
			do_timing_stuff('_paintFilmStrip-E', T['_paintFilmStrip-E'])
			T['_paintFilmStrip-F'] = ttime()

		painter.restore()

		if index:
			# Draw grid lines
			self.drawGrid(painter, option, index, colConfigX)

		if TNEW:
			# Record timing
			do_timing_stuff('_paintFilmStrip-F', T['_paintFilmStrip-F'])
			do_timing_stuff('t_PAINT_FILMSTRIP', T['t_PAINT_FILMSTRIP'])

	def _getData(self, index):  # HtmlBox
		"""
		Retrieves necessary data for painting from the index.

		Returns Cell and row datal, filmstrip` data if available and thumbnail
		data if filmstrip is not available.
		"""
		if TNEW:
			__tm_all = ttime()

		# Retrieve cell and row data, then return early if no row data
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if not rowDataX:
			return itemX, colConfigX, rowDataX, cellDataX, None, None

		# If the rowDataX is missing 'thumbnail' value or it is set to
		# 'deferred', 'not_extracted', or None, call `qshot.thumbnail.extract_thumbnail()`
		# to extract the thumbnail data from the json encoded `_thumbnail` value.
		if 'thumbnail' not in rowDataX:
			# todo: thumbnail placeholder data MUST be set by the reader
			rowDataX['thumbnail'] = 'not_extracted'

		if rowDataX['thumbnail'] in ('deferred', None, 'not_extracted'):
			# Extract thumbnail data if not already available
			thumbnailData = qshot.thumbnail.extract_thumbnail(rowDataX, sql=True, inject=True)
		else:
			thumbnailData = rowDataX['thumbnail']

		# Separate the `thumbnailData` into `filmstrip` and `thumbnail` dicts,
		# which are used by the rest of the class.
		if 'filmstrip' not in thumbnailData:
			thumbnailData['filmstrip'] = {}
		if 'thumbnail' not in thumbnailData:
			thumbnailData['thumbnail'] = {}

		if TNEW:
			# Record timing
			do_timing_stuff('tt_getData', __tm_all)

		if not thumbnailData:
			# Return None if no thumbnail data
			return (itemX, colConfigX, rowDataX, cellDataX, None, None)
		else:
			# Return data along with filmstrip and thumbnail info
			return (
			    itemX, colConfigX, rowDataX, cellDataX,
			    thumbnailData['filmstrip'],
			    thumbnailData['thumbnail']
			)

	# TODO: _scalePixmap, _scaleThumbnail and _get_thumbnail_ShizeSHIT seem to be quite similar
	# I really can't remember which is which and what is needed when

	def _scalePixmap(
		    self,
		    pixmap,  # type: QPixmap
		    thumbnail,  # type: dict
		    is_thumbnail,  # type: bool
		    origFactor,  # type: float
		    finalFactor,  # type: float
		    scaleFactor,  # type: float
		    thumbOrigWidth,  # type: int
		    rectWidth,  # type: int
		    imageHeight,  # type: int
		    thumbOrigHeight,  # type: int
	    ):
		"""
		Scales the pixmap to fit the desired size, handling aspect ratio differences.
		The image is scaled twice, to increase visual quality.

		- `origFactor`: Original aspect ratio.
		- `finalFactor`: Final aspect ratio.
		- `scaleFactor`: Scaling factor.
		- `thumbOrigWidth`: Original width of the thumbnail.
		- `rectWidth`: Width of the rectangle to fit the image.
		- `imageHeight: Desired image height.
		- `thumbOrigHeight`: Original height of the thumbnail.

		Returns:
			QPixmap: The scaled pixmap.
		"""
		if _CLEAN_2024:
			assert thumbOrigWidth == self.x_thumbOrigWidth
			assert thumbOrigHeight == self.x_thumbOrigHeight
			assert rectWidth == self.x_rectWidth
			assert scaleFactor == self.x_scaleFactor
			assert pixmap == self.x_pixmap
			assert thumbnail == self.x_thumbnail
			assert is_thumbnail == self.x_is_thumbnail
			assert origFactor == self.x_origFactor
			assert finalFactor == self.x_finalFactor

		if TNEW:
			# Start timing
			tm = ttime()
		# Handle aspect ratio differences for square thumbnails
		if is_thumbnail and (int(origFactor) != int(finalFactor)):
			if not THUMBNAIL_CONFIG['scaleTwice'] and all([thumbOrigWidth, scaleFactor]):
				# Scale the pixmap directly
				pixmap = pixmap.scaled(int(thumbOrigWidth//scaleFactor), imageHeight,
				                       *THUMBNAIL_CONFIG['quality'])
			else:
				# First scale up image to twice the desired size, then scale it
				# down to target size. This gives better quality, but is twice as slow
				# Huh - why scale up to 12? Must be a typo
				# FixMe: This is expensive - would it be happy balzz to FIRST scale normally while user is scrolling, and then refine afterwards
				pixmap = pixmap.scaled(thumbOrigWidth*12, imageHeight*2)\
				               .scaled(int(thumbOrigWidth//scaleFactor), imageHeight,
				                       *THUMBNAIL_CONFIG['quality'])
		elif thumbnail:
			# Scale the thumbnail using helper method
			pixmap = self._scaleThumbnail(pixmap, rectWidth, imageHeight,
			                              thumbOrigWidth, thumbOrigHeight)
		if TNEW:
			# Record timing
			do_timing_stuff('tt_scalePixmap', tm)
		return pixmap

	def _scaleThumbnail(self, pixmap, rectWidth, imageHeight, thumbOrigWidth, thumbOrigHeight): # HtmlBox
		"""
		Scales the thumbnail pixmap to fit the desired size.

		Parameters:
			pixmap (QPixmap): The thumbnail image to be scaled.
			rectWidth (int): Width of the rectangle to fit the image.
			imageHeight (int): Desired image height.
			thumbOrigWidth (int): Original width of the thumbnail.
			thumbOrigHeight (int): Original height of the thumbnail.

		Returns:
			QPixmap: The scaled thumbnail pixmap.
		"""
		# This will print 'QPixmap::scaled: Pixmap is a null pixmap' if file missing
		if _CLEAN_2024:
			assert thumbOrigWidth is self.x_thumbOrigWidth
			assert thumbOrigHeight is self.x_thumbOrigHeight
			assert rectWidth is self.x_rectWidth
			assert pixmap is self.x_pixmap
			assert imageHeight is self.x_imageHeight

		if TNEW:
			# Start timing
			tm = ttime()

		scaledImageWidth, scaledImageHeight = rectWidth, int(imageHeight)
		if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
			# Adjust for square thumbnails
			scaledImageWidth = scaledImageHeight

		if not THUMBNAIL_CONFIG['scaleTwice']:
			# Scale the pixmap directly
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

	def _getFilmStripFrame(self, RECT, filmstrip):  # HtmlBox
		# type: (QRect, dict) -> tuple[QPixmap, float, int, int, dict] | tuple[None, None, None, None, None]
		"""
		Calculates the correct frame from the `filmstrip` image to display based on mouse position.

		Parameters:
			RECT (QRect): The rectangle area of the cell.
			filmstrip (dict): Filmstrip data containing path and other info.

		Returns:
			tuple: (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth, filmstripDebug)
		"""
		if _CLEAN_2024:
			filmstrip = self.x_filmstrip

		frameWidth = 320 # Frame width for the filmstrip images

		filmstrip_path = filmstrip['path']
		filmstrip_path = (filmstrip_path % frameWidth).replace('//', '/')

		# Load the filmstrip image
		pixmap = QtGui.QImage(filmstrip_path)

		# TODO 2014-10-20: HANDLE MISSING IMGS HERE - SCALEFACTOR IS NONE
		# fixme 2018-01-07: Combine _getFilmStripFrame/_getFilmstripCropScale?
		# Calculate the crop area and scaling factor
		crop, scaleFactor, filmstripDebug = \
			self._getFilmstripCropScale(RECT, filmstrip, pixmap)

		if scaleFactor is None:
			# No filmstrip image available
			return None, None, None, None, None

		# imageHeight = filmstrip['imageHeight'] / scaleFactor

		if crop is None:
			# Crop area is invalid
			LOG.warn('crop is none')
			return

		# Crop the filmstrip image to get the desired frame
		pixmap = pixmap.copy(*crop)
		thumbOrigHeight = 180  # Original thumbnail height (could vary)
		thumbOrigWidth = 320
		return (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth, filmstripDebug)

	def _get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail):  # HtmlBox
		"""
		Retrieves the thumbnail image and calculates scaling factors.

		Parameters:
			index (QModelIndex): The index of the cell.
			RECT (QRect): The rectangle area of the cell.
			thumbnail (dict): Thumbnail data.

		Returns:
			tuple: (pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight)
		"""
		if _CLEAN_2024:
			assert thumbnail == self.x_thumbnail

		if TNEW:
			# Start timing
			tm = ttime()
		try:
			# Get the original size of the thumbnail
			thumbOrigWidth, thumbOrigHeight = self._getSizeFromThumbnailEntity(RECT, thumbnail)
		except:
			# Retry if there was an error
			thumbOrigWidth, thumbOrigHeight = self._getSizeFromThumbnailEntity(RECT, thumbnail)

		# End of thumbnail size retrieval
		thumbnail_path = thumbnail['path']

		if thumbnail_path:
			# Load the thumbnail image
			pixmap = self._getPixmap(index, thumbnail, thumbOrigWidth)

			# Update thumbnail data with image height
			thumbnail['imageHeight'] = thumbOrigHeight  # pixmap.height()
			if thumbnail['imageHeight'] == 0:
				return
			scaleFactor = float(thumbnail['imageHeight']) / float(RECT.height())
		else:
			# Use transparent placeholder if thumbnail is missing
			pixmap = self._transparent_png
			scaleFactor = 1
			thumbOrigWidth, thumbOrigHeight, scaleFactor = 1, 1, 1

		# imageHeight = thumbOrigHeight / scaleFactor
		return pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight

	def _getSizeFromThumbnailEntity(self, RECT, thumbnail):  # HtmlBox
		"""
		Determines the original size of the thumbnail image. Returns tuple
		with (`thumbOrigWidth`, `thumbOrigHeight`).

		Extracts the original thumbnail size from the thumbnail data. If the
		exact size is not available, it adjusts to the nearest available size.
		When multiple thumbnails are avilable, we choose the smallest thumbnail
		size that is larger than or equal to the cell's width.

		The height is determined by the width and aspect ratio of the thumbnail.

		"""
		if _CLEAN_2024:
			assert thumbnail == self.x_thumbnail

		currentWidth = RECT.width()  # Current width of the cell
		if thumbnail == self._transparentThumbnail:
			# Use cell dimensions if thumbnail is transparent placeholder
			return RECT.width(), RECT.height()

		if len(thumbnail['sizes']) == 1:
			# Handle old style sizes (e.g., Project)
			if thumbnail['sizes'] and isinstance(thumbnail['sizes'][0], int):
				thumbOrigWidth = thumbnail['sizes'][0]
				thumbOrigHeight = {64:36, 128:72, 128:72, 240:135,
				                   320:180, 512:288, 720:405}[thumbOrigWidth]
			else:
				thumbOrigWidth = thumbnail['sizes'][0][0]
				thumbOrigHeight = thumbnail['sizes'][0][1]

		thumbSize = thumbnail['sizes'][-1]
		if isinstance(thumbSize, (list, tuple)):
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
			# Find the smallest thumbnail size that is larger than current width
			for size in thumbnail['sizes']:
				if isinstance(size, int):
					# 2.3 style: storing only width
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
				# Adjust to the nearest available thumbnail size
				if thumbOrigWidth ==  64:
					thumbOrigWidth = 128
				if thumbOrigWidth == 150:
					thumbOrigWidth = 128
				if thumbOrigWidth == 240:
					thumbOrigWidth = 320
				if thumbOrigWidth == 512:
					thumbOrigWidth = 720

				thumbOrigHeight = { ##64:  36,  # deprecated thumbnail size
				                    128:  72,
				                    ##150: 150, # deprecated thumbnail size - pelle2 used this
				                    ##240: 135, # deprecated thumbnail size
				                    320: 180,
				                    #512: 288, # deprecated thumbnail size+
				                    720: 405
				                    }.get(thumbOrigWidth, 111)
			else:
				thumbOrigHeight = 111
		if not thumbOrigWidth:
			thumbOrigWidth = 100

		self.x_thumbOrigWidth = thumbOrigWidth
		self.x_thumbOrigHeight = thumbOrigHeight

		return thumbOrigWidth, thumbOrigHeight

	def _getBorders(self, VIEW_TYPE, rectWidth):  # HtmlBox
		"""
		Determines the border sizes around the thumbnail based on the view type.

		Parameters:
			VIEW_TYPE (str): The current view type ('gridView', 'boxView', 'cardView').
			rectWidth (int): The width of the cell rectangle.

		Returns:
			tuple: (borderX2, borderY, borderX1)
		"""
		if _CLEAN_2024:
			assert rectWidth == self.x_rectWidth1

		# Decide border based on view type
		if VIEW_TYPE=='boxView':
			if self._paintWhat('boxBorder', rectWidth):
				borderX1,borderX2,borderY = 5,5,5
			else:
				borderX1,borderX2,borderY = 0,0,0
		elif VIEW_TYPE=='cardView':
			borderX1,borderX2,borderY = 5,0,6
		else:
			borderX1,borderX2,borderY  = 0,0,0
		return borderX2, borderY, borderX1

	def _paintGalleryIcons(self, index, data, painter, w, x, y, borderX1, borderY): # HtmlBox ONLY
		"""
		Paints overlay icons on gallery items in box view.

		Parameters:
			index (QModelIndex): The index of the cell.
			data (dict): Row data.
			painter (QPainter): The painter object.
			w, x, y (int): Dimensions and position.
			borderX1, borderY (int): Border sizes.
		"""
		if not self._paintWhat('galleryIcon', w):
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
			# Draw the status icon
			painter.drawPixmap(iconRect, pixmap)

		leftPos = x + borderX1
		if format=='movie':
			# paint gallery movie icon
			if cardView and status:
				leftPos += 16
			pixmap2 = qicons.filetypes.mov.getQPixmap()
			iconRect2 = QtCore.QRect(leftPos,
			                         y + 10,
			                         16,
			                         16)
			painter.drawPixmap(iconRect2, pixmap2)
			leftPos += 16

		elif format == 'imseq':
			# Paint image sequence icon
			leftPos += borderX1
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
			# Display additional information when hovering over the item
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

			# Draw semi-transparent background for text
			painter.fillRect(textRect, QtGui.QColor(0, 0, 0, 80))

			fontColor = QtGui.QColor('white')
			painter.setPen(fontColor.toRgb())
			# Draw the text
			painter.drawText(QtCore.QRect(x, y + 7, 666, 666),
			                 Qt.AlignLeft|Qt.AlignTop, text)

	def _paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY):
		"""
		Paints the QuickTime icon overlay on the cell.

		Parameters:
			painter (QPainter): The painter object.
			w, x, y (int): Dimensions and position.
			borderX1, borderY (int): Border sizes.
		"""
		# Get the QuickTime icon pixmap
		pixmap = qicons.apps.quicktime.getQPixmap()
		iconRect = QtCore.QRect(x + w - 25,
		                        y + 5,
		                        12, 12)
		# Draw the QuickTime icon
		painter.drawPixmap(iconRect, pixmap)

	def _getFilmstripCropScale(self, rect, filmstrip, deprecated_pixmap_arg, stupidArgumentWeDontNeed=True):
		# HtmlBox
		"""
		Calculates the crop area and scale factor for the filmstrip image based on mouse position.

		Parameters:
			rect (QRect): The rectangle area of the cell.
			filmstrip (dict): Filmstrip data.
			deprecated_pixmap_arg (QPixmap): Deprecated argument, not used.
			stupidArgumentWeDontNeed (bool): Unused argument.

		Returns:
			tuple: (crop, scaleFactor, locals())
		"""
		if _CLEAN_2024:
			assert filmstrip == self.x_filmstrip

		# Get mouse position relative to the QTreeView
		mouseLocalX = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
		mouseLocalX -= rect.x()

		frameWidth = 320  # Width of individual frames in filmstrip #filmstrip['sizes'][320]#[option.rect.width()>320]
		if 'imageWidth' not in filmstrip:
			# Set image dimensions if not already set
			filmstrip['imageWidth'] = deprecated_pixmap_arg.width()
			filmstrip['imageHeight'] = deprecated_pixmap_arg.height()

		if filmstrip['imageWidth']==0:
			# File probably missing
			return None, None, None

		frameCount = filmstrip['frames']
		if frameCount == 0:
			# Handle cases where frame count is zero
			if 'framenums' not in filmstrip:
				raise qshot.exc.QshotError('framenums: %s' % filmstrip['path'])
			frameCount = len(filmstrip['framenums'])
		unitsPerFrame = frameWidth // frameCount ## config['unitsPerFrame'].value()# / scaleFactor
		scaleFactor = float(filmstrip['imageHeight']) // float(rect.height())

		mouseLocalX_scaled = mouseLocalX * scaleFactor
		if mouseLocalX_scaled == 0:
			mouseLocalX_scaled = 1

		# Calculate the offset to display the correct frame
		offset = int(frameWidth * int(mouseLocalX_scaled // unitsPerFrame))

		# Ensure offset is within image bounds
		if offset > filmstrip['imageWidth']-frameWidth:
			offset = filmstrip['imageWidth'] - frameWidth
		if offset < 0:
			offset = 0

		# Define the crop area
		crop = (offset, 0, frameWidth, filmstrip['imageHeight'])

		self.x_crop = crop
		self.x_scaleFactor = scaleFactor

		del(filmstrip, deprecated_pixmap_arg, self, stupidArgumentWeDontNeed)
		return crop, scaleFactor, locals()

	def _drawFilmstripDebugOverlay(self, painter, x, y, kw):
		"""
		Draws a debug overlay on the filmstrip showing various parameters.

		Parameters:
			painter (QPainter): The painter object.
			x, y (int): Position coordinates.
			kw (dict): Local variables for debugging information.
		"""
		font = QtGui.QFont('courier')
		fontColor = QtGui.QColor('yellow')

		with PainterSaveRestore(painter):
			painter.setFont(font)
			painter.setPen(fontColor.toRgb())

			def line(title, text):
				return (title + ':').rjust(8) + ' ' + str(text)

			# Prepare debug text with various parameters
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
			# Draw the debug text on the image
			painter.drawText(QtCore.QRect(x + 3, y + 3, 666, 666),
				             Qt.AlignLeft|Qt.AlignTop, debug_text)

	def _thumbBox_paintText(self, painter, option, index, imageHeight,
							borderX1, borderX2, rowDataX):  # HtmlBox
		"""
		Paints text below the thumbnail in box view.

		Parameters:
			painter (QPainter): The painter object.
			option (QStyleOptionViewItem): Style options.
			index (QModelIndex): The index of the cell.
			imageHeight (int): Height of the image.
			borderX1, borderX2 (int): Border sizes.
			rowDataX (dict): Row data.
		"""
		rect = option.rect
		painter.setPen(self._cachedColors['cachedColors_fontColor'])

		if rect.height() < 60:
			# Skip painting text if cell height is too small
			return
		x = rect.x() + borderX1
		y = rect.y()
		w = rect.width() - borderX2
		h = rect.height() - 2

		"""
		textRect = QtCore.QRect(rect.x() + borderX1,
								imageHeight + 2,
								rect.width() - borderX2,
								rect.height())
		textPoint = QtCore.QPoint(rect.x() + borderX1,
								  imageHeight + 2)

		item = index.internalPointer()
		"""
		# cheap QLoad hack - should use columnConfig for this

		# Determine the text to display
		text = (rowDataX['name'] if rowDataX.get('entity_type') == 'ProjectFile'\
		        else rowDataX['code'])

		# Draw the text centered at the bottom
		painter.drawText(x, y, w, h,
		                 Qt.AlignCenter | Qt.AlignBottom,
		                 text)

	def _paintWhat(self, what, width):
		"""
		Determines whether to paint certain elements based on cell width.

		Parameters:
			what (str): The element to consider ('galleryIcon', 'boxBorder', 'text').
			width (int): The width of the cell.

		Returns:
			bool: True if the element should be painted, False otherwise.
		"""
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



def do_timing_stuff(key, tm):
	if TNEW:
		TNEW[key][0] += 1
		TNEW[key][1] += ttime() - tm


