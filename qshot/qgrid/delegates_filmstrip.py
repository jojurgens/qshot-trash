import time
from socket import gethostname
HOSTNAME = gethostname().lower()

from qshot.qt import QtGui, QtCore, Qt, PIXMAP_THREAD
from qshot import Path
import qshot.config as QCONFIG
import qshot.icons2 as qicons
from qshot.config_tasks import STATUSES, STEPS3
import qshot.loggers
DRAW_FILMSTRIP_DATA = False

import qshot.scratch
SOLAN = False
TIMING         = qshot.loggers.TIMING_DELEGATES['filmstrip']
_TIMING2       = qshot.loggers.TIMING_DELEGATES['filmstrip2']
TIMING_PIXMAPS = qshot.loggers.TIMING_DELEGATES['filmstrip_pixmaps']
___t           = qshot.loggers.TIMING_DELEGATES['filmstrip_timing']
___t = False

QIMAGE = QCONFIG.THUMBNAIL_QIMAGE
QtImageClass = [QtGui.QPixmap, QtGui.QImage][QIMAGE]

TCNF = qshot.config.qt_thumbnail_config()
if TCNF['testScaling']:
	TCNF['single'] = True

TEST_IMAGE = r"S:\pipeline\qshot_storage\thumbnails\Note\8\thumbnail_320.jpg"
TEST_IMAGE2 = "S:\pipeline\qshot_storage\placeholders\IndianHeadTestPattern16x9_redBorder_290.png"
TRANSPARENT = TEST_IMAGE2#"C:/qvisten_pipeline/qshot/icons/gui/transparent.png"
REPLACE_IMAGE = False
LOCAL_CACHE = False #if HOSTNAME in ('qlap01','knut'):


"""
Oh my GOD! The following line made Qt fail to display jpeg images globally:

TESTIMAGE = QtGui.QImage(TEST_IMAGE)

Took several hours to hunt down this bug. Don't try to create a QImage before QApplication
has been inited.
"""

def _useThreading(self):
	if not PIXMAP_THREAD:
		return False
	if not TCNF['thread']:
		return False
	if TCNF['mouseDown'] \
	   and QtGui.QApplication.mouseButtons() == Qt.LeftButton:
		return True

##	co = len(self.parent().CONTROLLER.DATA) \
##        > TCNF['threadMinimum']

	if TCNF['scrollWheel']:
		view = self.parent()
		if view._wheelEventHappened:
			when = time.time()-view._wheelEventHappened
			if when < 0.5 and len(view.CONTROLLER.DATA)>20:
				return True
			else:
				view._wheelEventHappened = None
	return False

if 1:

	def _getPixmap(self, index, path_template, thumbOrigWidth):
		if TCNF['testImage']:
			return  QtGui.QImage(TEST_IMAGE) # haaa haaa haaa - see above
		if ___t:
			tm = time.time()

		# path template is, for example, u'...thumbnails/Version/30361/shot_thumbnail_%i.jpg'
		key = (path_template, thumbOrigWidth)

		if self._guiType == 'QStyledItemDelegate':
			# When this is called by a delegate, the QPixmap loading *may* be
			# done in a separate thread
			useThreading = _useThreading(self)

			if not useThreading:
				# Not threaded load; instance QImage directly
				if '%' in path_template:
					img = QtImageClass(path_template % thumbOrigWidth)
				else:
					img = QtImageClass(path_template) # os.path.exists(path_template)
				if key not in self._loadedPixmaps:
					self._loadedPixmaps[key] = img
			else:
				if key in self._loadedPixmaps:
					if QIMAGE:
						img = self._loadedPixmaps[key]
					else:
						# QPixMap can't be created in a thread, so the cache
						# only contains QImage instances
						img = QtGui.QPixmap(self._loadedPixmaps[key])
				else:
					self._pixmapThread.PENDING.insert(0, [path_template, thumbOrigWidth,
										                  index.row(), index.column()])
					if path_template and QCONFIG.THUMBNAIL_PROXY:
						if '%' in path_template:
							img = QtImageClass(path_template % 64)
						else:
							img = QtImageClass(path_template)
					else:
						img = QtImageClass(TRANSPARENT)
		else:
			# Used in widget; no threaded image loading
			if path_template and QCONFIG.THUMBNAIL_PROXY:
				if '%' in path_template:
					img = QtImageClass(path_template % 64)
				else:
					img = QtImageClass(path_template)
			else:
				img = QtImageClass(TRANSPARENT)

		if ___t:
			TIMING_PIXMAPS['init_pixmap'] += time.time()-tm
		return img


	def _paintFilmStrip(self, painter, option, index,
		                rect=None,
		                entity_type='',
		                thumbnail=None,
		                filmstrip=None,
		                parentIsWidget=False,
		                showQuicktimeIcon=False):

		"""
		ITERS = 1000
		tm = time.time ()
		for i in range (ITERS):
				x = in dex.internalPointer().itemData[index.column()]
				#index .model().data(index, Qt.DisplayRole)
		print round(ti me.time()-tm, 3), 'index.internalPointer().itemData[index.column()]'
		# 0.051

		tm = time.time ()
		for i in range (ITERS):
				self.g etData(index, True)
		print round(ti me.time()-tm, 3), 'self.getData()'

		tm = time.time ()
		for i in range (ITERS):
			index.mode l().data(index, Qt.DisplayRole)
		print round(ti me.time()-tm, 3), 'index.model().data(index, Qt.DisplayRole)'

		tm = time.time ()
		for i in range (ITERS):
				index. column()
		print round(ti me.time()-tm, 3), 'index.column()'

		tm = time.time ()
		for i in range (ITERS):
				self.g etData(index, False)
		print round(ti me.time()-tm, 3), 'self.getData()'

		tm = time.time ()
		for i in range (ITERS):
				self.g etData(index, True)
		print round(ti me.time()-tm, 3), 'self.getData()'

		0.001 index.in ternalPointer().itemData[index.column()]
		0.001 self.get Data()
		0.008 index.mo del().data(index, Qt.DisplayRole)
		0.0 index.colu mn()
		0.016 self.get Data() # all
		0.001 self.get Data()
		"""

		if ___t:
			tm_total = time.time()
			tm_ix_in_dt = time.time()
			TIMING['calls_paintFilmStrip'] += 1

		RECT = option.rect
		if SOLAN:
			RECT = QtCore.QRect(RECT.x()+10, RECT.y()+10,
						        RECT.width()-20, RECT.height()-20)

		if parentIsWidget:
			VIEW_TYPE = None
			rowSourceData = {'entity_type': entity_type}
		else:
			if entity_type:
				raise Exception('oh, so it is passed')
			# Get item and cell from index, and the thumbnail entry from the
			# original sourcedata. If no thumbnail specified, or deferred load,
			# return transparent.png
			item, cell, rowSourceData, filmstrip, thumbnail = _getData(index)
			VIEW_TYPE = self.parent().CONTROLLER.viewManager.currentViewType # ugly
			self.viewType = VIEW_TYPE

			if ___t and _TIMING2:
				_TIMING2['index>item>data'].append(time.time()-tm_ix_in_dt)
				del(tm_ix_in_dt)
		"""else: # huh
			VIEW_TYPE = None
			entity_type = None"""

		is_filmstrip = filmstrip.get('path') and self.isUnderCursor(index)
		is_thumbnail = not is_filmstrip
		if not is_filmstrip:
			if not is_thumbnail or (is_thumbnail and not thumbnail):
				if index:
					self.drawGrid(painter, option, index)
				return

		#-----------------------------------------------------------------------
		if ___t:
			tm_a = time.time()

		if is_filmstrip:
##			if TCNF['testScaling']:global TCNF['single'];TCNF['single'] = False;pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\_get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail)
			pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth = \
				_get_filmstrip_ShizeSHIT(self, RECT, filmstrip)

			if (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth) == (None,None,None,None):
				is_filmstrip = False
				is_thumbnail = True

		elif is_thumbnail and thumbnail:
			pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\
				_get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail)

			if ___t:
				TIMING['A'] += time.time() - tm_a
		else:
			pixmap = None
		#-----------------------------------------------------------------------

		if ___t:
			tm_b = time.time()

		# Decide border (how much space around thumbnail in cell). This varies
		# depending on whether this is grid, box or card view
		rectWidth = RECT.width()
		if parentIsWidget:
			borderX2, borderY, borderX1 = 0,0,0
		else:
			borderX2, borderY, borderX1 = _getBorders(self, VIEW_TYPE, rectWidth)
		rectWidth = rectWidth - borderX1##-borderX2

		# 2.6.6 g.filmstrip
		thumbnailRatio = self.delegateConfig.get('thumbnailRatio', 1.7777)

		if index and rowSourceData['entity_type'] == 'Assetfile' and is_filmstrip:
			thumbnailRatio = 1.7777
		# /2.6.6 g.filmstrip

		if VIEW_TYPE=='cardView':
			rectWidth = rectWidth - 180
			imageHeight = rectWidth / thumbnailRatio # 2.6.6 g.filmstrip

		elif VIEW_TYPE=='boxView':
			imageHeight = rectWidth / thumbnailRatio # 2.6.6 g.filmstrip

		else:
			# standard grid view
			if thumbOrigHeight and scaleFactor:
				if self.isUnderCursor(index) and filmstrip:
					if index and rowSourceData['entity_type'] == 'Assetfile':
						imageHeight = rectWidth / thumbnailRatio
					else:
						imageHeight = thumbOrigHeight / scaleFactor
			else:
				imageHeight = 123

		try:
			origFactor = float(thumbOrigWidth)/float(thumbOrigHeight)
			finalFactor =  float(rectWidth)/float(imageHeight)
		except:
			# UGLY UGLY UGLY - none standard aspect ratios hack
			origFactor = finalFactor = 1
		if ___t:
			TIMING['B'] += time.time()-tm_b
			tm_scale = time.time()

		if QIMAGE and isinstance(pixmap, QtGui.QPixmap):
			pixmap = QtImageClass(TEST_IMAGE) # deprecate
		if not pixmap or REPLACE_IMAGE:
			pixmap = QtImageClass(TEST_IMAGE2)

		if TCNF['scale']:
			# scale the image to fit inside area
			pixmap = _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor,
						          scaleFactor, thumbOrigWidth, rectWidth, imageHeight,
						          thumbOrigHeight)


		if ___t:
			TIMING['scale'] += time.time()-tm_scale
		painter.save()

		x,y,w,h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
		if pixmap:
			if ___t:
				tm_c = time.time()
			pixmap_width = pixmap.width()
			if ___t:
				TIMING['pixmap_width'] += time.time() - tm_c
				tm_c = time.time()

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

			# 2.6.6 g.filmstrip
			if index and rowSourceData['entity_type'] == 'Assetfile' and is_filmstrip:
				##if VIEW_TYPE in ('cardView', 'boxView'):
				##	pixmap_y = (RECT.height() - imageHeight) / 2
				##else:
				pixmap_y = y + (RECT.height() - imageHeight) / 2
			else:
				pixmap_y = y +  borderY
			# /2.6.6 g.filmstrip

			# i dont think offsetting with borderX is correct; maybe image is squashed - fix later
			clipRect = QtCore.QRect(x + borderX1,# - int(offset/scaleFactor),
						            y + borderY,
						            w - borderX2, h)
##			else:
			# 2.6.6 g.filmstrip
			if index \
			   and rowSourceData['entity_type'] == 'Assetfile' \
			   and rowSourceData['format'] == 'movie' \
			   and not is_filmstrip:
				# todo> investigate Gallery image ratio and silly borders more
				imageRect = QtCore.QRect(x, pixmap_y,
				                         RECT.width(), imageHeight)
			else:
				# /2.6.6 g.filmstrip
				imageRect = QtCore.QRect(x + borderX1 + centerImageOffset,# - int(offset/scaleFactor),
				                         pixmap_y,
				                         pixmap_width - borderX2,
				                         imageHeight)
			painter.setClipRect(clipRect)
			#painter.fillRect(clipRect, QtGui.QColor('yellow'))
			#painter.fillRect(imageRect, QtGui.QColor('red'))

			if ___t:
				TIMING['C'] += time.time() - tm_c
				tm_c = time.time()

			if (rowSourceData
			    and 'version_latest' in rowSourceData
			    and rowSourceData['version_latest']
			    and rowSourceData['version_latest'].get(qshot.constants.VERSION_HACK_this_is_the_step_we_want) is False):
				# Paint transparent thumbnail/text on versions with other steps (HACK!!)
				painter.setOpacity(0.3)

			if QIMAGE:
				if isinstance(pixmap, QtGui.QPixmap):
					print 'what the fuck man'
					painter.drawImage(imageRect, QtGui.QImage(r'D:\Google Drive\pix_SATAN\_phun\Flip-the-frog.jpg'))
				else:
					painter.drawImage(imageRect, pixmap)
			else:
				painter.drawPixmap(imageRect, pixmap)

			if ___t:
				TIMING['drawPixmap'] += time.time() - tm_c
				tm_c = time.time()

		if TCNF['tooltip']:
			loc = locals().copy()
			del(loc['self'], loc['option'])
			self._drawDebugTooltip(option, **loc)
			del(loc)

		if is_filmstrip and DRAW_FILMSTRIP_DATA:
			draw_filmstrip_data(self, painter, x, y, locals().copy())

		# temp inline hack - show overlay icon
		if rowSourceData and rowSourceData['entity_type']=='Assetfile' and VIEW_TYPE=='boxView':
			_paintGalleryIcons(self, index, rowSourceData, painter, w, x, y, borderX1, borderY)

		if showQuicktimeIcon:
			_paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY)

		if VIEW_TYPE=='boxView' and paintWhat(self, 'text', w):
			thumbBox_paintText(self, painter, option, index,
						       imageHeight, borderX1, borderX2)

		elif VIEW_TYPE=='cardView':
			doc, HTML = self._getCardHtml(item, doc=None)
			doc.setHtml(HTML)

			if clipRect:
				painter.setClipRect(clipRect)
			painter.translate(QtCore.QPoint(x+rectWidth+5, y))

			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			doc.documentLayout().draw(painter, ctx)

		"""if index:
			if VIEW_TYPE=='boxView' \
			   and rowSourceData.get('entity_type') == 'Shot'\
			   and QCONFIG.NEW_STYLE_STATUSES:
				if qshot.scratch.RELOAD_CURRENTSTEP_PAINT:
					reload(qshot.scratch)
				qshot.scratch.draw_progress_bar(painter, item.get('status'), x, y, w, -1, RECT)
				                                66,
				                                x, y, w, -1, RECT)"""
		painter.restore()

		if index:
			self.drawGrid(painter, option, index)

		if ___t:
			TIMING['C'] += time.time() - tm_c
			TIMING['total'] += time.time() - tm_total


	def _getData(index):
		"""
		Get item and cell from index, and the thumbnail entry from the original
		sourcedata. If no thumbnail specified, or deferred load, return
		transparent.png"""
		tm = time.time()
		if not index.isValid():
			return None, None, None,None,None
		item = index.internalPointer()
		cell = item.getRowCell('thumbnail', eager=True,
				               caller='filmstrip._getData.')
		rowSourceData = cell._rowSourceData

		if cell.value == 'deferred':
			# todo: this should all have been handled by cell data class, but screw that
			cell.setCellData()

		if not cell.value or cell.value=='deferred':
			filmstrip = {}
			thumbnail = {'imageHeight': 135,
						 'path': TRANSPARENT,
						 'sizes': [64, 128, 240, 320, 512, 720]}
		else:
			filmstrip = cell.value.get('filmstrip', {})
			thumbnail = cell.value.get('thumbnail', {})

		if _TIMING2:
			_TIMING2['index>item>data2'].append(time.time()-tm)
		return item, cell, rowSourceData, filmstrip, thumbnail


	def _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor, scaleFactor,
		             thumbOrigWidth, rectWidth, imageHeight, thumbOrigHeight):

		if is_thumbnail and int(origFactor) != int(finalFactor):
			if TCNF['single']:
				if ___t:
					tm = time.time()
				pixmap = pixmap.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
								       *TCNF['quality'])
				if ___t:
					TIMING_PIXMAPS['scale_1'] += time.time()-tm
			else:
				if ___t:
					tm = time.time()
				pixmap = pixmap.scaled(thumbOrigWidth*12, imageHeight*2)\
				               .scaled(int(thumbOrigWidth/scaleFactor),
				                       imageHeight, *TCNF['quality'])
				if ___t:
					TIMING_PIXMAPS['scale_2'] += time.time()-tm

		elif thumbnail:
			pixmap = _scaleThumbnail(pixmap, rectWidth, imageHeight, thumbOrigWidth, thumbOrigHeight)
		return pixmap


	def _scaleThumbnail(pixmap, rectWidth, imageHeight, thumbOrigWidth, thumbOrigHeight):
		# This will print 'QPixmap::scaled: Pixmap is a null pixmap' if file missing
		scaledImageWidth, scaledImageHeight = rectWidth, int(imageHeight)
		if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
			# square thumb
			scaledImageWidth = scaledImageHeight

		if TCNF['single']:
			if ___t:
				tm = time.time()

			pixmap = pixmap.scaled(scaledImageWidth, scaledImageHeight,
						           *TCNF['quality'])
			if ___t:
				TIMING_PIXMAPS['scale_1'] += time.time()-tm
		else:
			# First scale up image to twice the desired size, then scale it down to target size
			# This gives better quality, but is slower
			if ___t:
				tm = time.time()
			pixmap = pixmap.scaled(scaledImageWidth*2, scaledImageHeight*2)\
				.scaled(scaledImageWidth, scaledImageHeight,
						*TCNF['quality'])
			if ___t:
				TIMING_PIXMAPS['scale_2'] += time.time()-tm
		return pixmap


	# SPEED TEST
	def _scalePixmap__SPEEDTEST(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor, scaleFactor,
		                        thumbOrigWidth, rectWidth, imageHeight, thumbOrigHeight):

		if is_thumbnail and int(origFactor) != int(finalFactor):

			tm = time.time()
			pixmap = pixmap.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
						           *TCNF['quality'])
			TIMING_PIXMAPS['scale_1'] += time.time()-tm

			tm = time.time()
			pixmap = pixmap.scaled(thumbOrigWidth*2, imageHeight*2)\
				.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
						*TCNF['quality'])
			TIMING_PIXMAPS['scale_2'] += time.time()-tm

		elif thumbnail:
			# prinxts QPixmap::scaled: Pixmap is a null pixmap if file missing
			scaledImageWidth, scaledImageHeight = rectWidth, imageHeight
			if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
				# square thumb
				scaledImageWidth = scaledImageHeight

			tm = time.time()
			pixmap = pixmap.scaled(scaledImageWidth, scaledImageHeight,
						           *TCNF['quality'])
			TIMING_PIXMAPS['scale_1'] += time.time()-tm


			tm = time.time()
			pixmap = pixmap.scaled(scaledImageWidth*2, scaledImageHeight*2)\
				.scaled(scaledImageWidth, scaledImageHeight,
						*TCNF['quality'])
			TIMING_PIXMAPS['scale_2'] += time.time()-tm
		return pixmap


	def _get_filmstrip_ShizeSHIT(self, RECT, filmstrip):
		frameWidth = 320
		filmstrip_path = filmstrip['path']
		if LOCAL_CACHE:
			filmstrip_path = filmstrip_path.replace('S:/pipeline/qshot_storage',
						                            'C:/qvisten_pipeline/qshot_storage')

		filmstrip_path = (filmstrip_path % frameWidth).replace('//','/')
		pixmap = QtGui.QImage(filmstrip_path)

		'''Figure out scale and offset amount in order to show the correct
		filmstrip frame. Note that we *first* crop the image, *then* scale it'''
		# TODO 2014-10-20: HANDLE MISSING IMGS HERE - SCALEFACTOR IS NONE
		crop, scaleFactor = _getFilmstripCropScale(self, RECT, filmstrip, pixmap)

		if scaleFactor is None:
			# appearantly no filmstrip of given size exists? OR GODDAMN QT IS BEING A CUNT
			return None, None, None, None

		imageHeight = filmstrip['imageHeight'] / scaleFactor

		if crop is None:
			print 'crop is none'
			return

		pixmap = pixmap.copy(*crop)
		thumbOrigHeight = 180 # oh lordie lord
		thumbOrigWidth = 320
		return pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth


	def _get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail):
		if ___t:
			tm = time.time()
		thumbOrigWidth, thumbOrigHeight = _getSizeFromThumbnailEntity(self, RECT, thumbnail)

		# end of thumbnail size getting
		thumbnail_path = thumbnail['path']
		if LOCAL_CACHE:
			thumbnail_path = thumbnail_path.replace('S:/pipeline/qshot_storage',
						                            'C:/qvisten_pipeline/qshot_storage')

		if thumbnail_path:
			pixmap = _getPixmap(self, index, thumbnail_path, thumbOrigWidth)

			if ___t:
				TIMING['get_thumbnail_size'] += time.time() - tm
				tm = time.time()

			thumbnail['imageHeight'] = thumbOrigHeight## pixmap.height()
			if thumbnail['imageHeight']==0:
				return
			scaleFactor = float(thumbnail['imageHeight']) / float(RECT.height())
		else:
			# HACK! ugly temp if missing thumb
			pixmap = self._transparent_png
			scaleFactor = 1
			thumbOrigWidth, thumbOrigHeight, scaleFactor = 1,1,1

		imageHeight = thumbOrigHeight / scaleFactor

		if ___t:
			TIMING['get_thumbnail_size'] += time.time() - tm
		return pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight


	def _getSizeFromThumbnailEntity(self, RECT, thumbnail):
		currentWidth = RECT.width() # - offset if thumbbox
		if len(thumbnail['sizes'])==1:
			# oold style sizes - eg Project: [(320, 180)]
			#raise DeprecationWarning('sizes')
			# OLD STYLE (EVER REACHED?)
			if thumbnail['sizes'] and isinstance(thumbnail['sizes'][0], int):
				thumbOrigWidth = thumbnail['sizes'][0]
				thumbOrigHeight = {64:36, 128:72, 128:72, 240:135,
								   320:180, 512:288, 720:405}[thumbOrigWidth]
			else:
				thumbOrigWidth = thumbnail['sizes'][0][0]
				thumbOrigHeight = thumbnail['sizes'][0][1]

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
				thumbOrigHeight = { 64:  36,
								    128:  72,
								    240: 135,
								    320: 180,
								    512: 288,
								    720: 405}[thumbOrigWidth]
			else:
				thumbOrigHeight = 111
		if not thumbOrigWidth:
			thumbOrigWidth = 100

		return thumbOrigWidth, thumbOrigHeight

	def _getBorders(self, VIEW_TYPE, rectWidth):
		""" Decide border (how much space around thumbnail in cell). This varies
		depending on whether this is grid, box or card view"""
		if VIEW_TYPE=='boxView':
			if paintWhat(self, 'boxBorder', rectWidth):
				borderX1,borderX2,borderY = 5,5,5
			else:
				borderX1,borderX2,borderY = 0,0,0
		elif VIEW_TYPE=='cardView':
			borderX1,borderX2,borderY = 5,0,6
		else:
			borderX1,borderX2,borderY  = 0,0,0
		return borderX2, borderY, borderX1

	_GALLERYCOLORS = {
	    'rect': QtGui.QColor(0, 0, 0, 80),
	    'white': QtGui.QColor('white')
	}

	def _paintStepIcon(self, painter, rowData, x, y, w, h):
		if rowData['step']:
			stepIcon = STEPS3._all[rowData['step']]['icon'].QPixmap
			y_pos = y + h - 15
			painter.drawPixmap(x, y_pos, 14, 14, stepIcon)

	def _paintGalleryIcons(self, index, data, painter, w, x, y, borderX1, borderY):
		if not paintWhat(self, 'galleryIcon', w):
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
				##if data['status_changed_by']:
				##	text += '\nby %s' % (data['status_changed_by'])
			##elif data['status_changed_by']:
			##		text += '\nStatus changed by %s' % (data['status_changed_by'])

			lineCount = len(text.split('\n'))
			lineLength = max(text.split('\n'), key=len)

			fontMetrics = QtGui.QFontMetrics(painter.font())
			lineLength = 0
			for x in text.split('\n'):
				length = fontMetrics.width(x)
				if length > lineLength:
					lineLength = length

			textRect = QtCore.QRect(leftPos, y,
			                        lineLength + 12,
			                        fontMetrics.height() * lineCount + 12)

			painter.fillRect(textRect, _GALLERYCOLORS['rect'])

			painter.setPen(_GALLERYCOLORS['white'].toRgb())
			painter.drawText(QtCore.QRect(leftPos+5, y + 7, 666, 666),
		                     Qt.AlignLeft|Qt.AlignTop, text)




	def _paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY):

		pixmap = qicons.apps.quicktime.getQPixmap()
		iconRect = QtCore.QRect(x + w - 25,
				                y + 5,
				                12, 12)
		painter.drawPixmap(iconRect, pixmap)

	def _getFilmstripCropScale(self, rect, filmstrip, deprecated_pixmap_arg, stupidArgumentWeDontNeed=True):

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
			return None, None

		unitsPerFrame = frameWidth / filmstrip['frames']##12#config['unitsPerFrame'].value()# / scaleFactor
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
		return crop, scaleFactor


	def _paintImage(self, painter, option, index, cell, pth=''):
		if not pth:
			if isinstance(cell.value, basestring):
				pth = cell.value
			else:
				pth = cell.value['thumbnail_path']

		if '%' in pth: # elif sizes
			# Using multiple resolutions. The View will have decided the best
			# one for current column width
			pth = pth % self._delegatesSharedConfig['thumbSize']

##		"""if BACKGROUND_IMAGE_LOAD:
##			if pth not in self.PIXMAPS:
##				self.pixThread.queue.append(pth)
##				PICFUCK = self.PICFUCK
##		else:

		# load all at once
		if pth not in self.PIXMAPS:
			self.PIXMAPS[pth] = QtGui.QPixmap(pth)

		rect = QtCore.QRect(option.rect.left(),
				            option.rect.top(),
				            self._delegatesSharedConfig['thumbnailWidth'],
				            self._delegatesSharedConfig['rowHeight'])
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
				   self._delegatesSharedConfig['rowHeight'], pth)

		self.drawGrid(painter, option, index)

##		QPaintDevice: Cannot destroy paint device that is being painted
##		Process terminated with an exit code of -1073741819


	def draw_filmstrip_data(self, painter, x, y, kw):
		font = QtGui.QFont('courier')
		fontColor = QtGui.QColor('yellow')
		painter.setFont(font)
		painter.setPen(fontColor.toRgb())

		def line(title, text):
			return (title + ':').rjust(23) + ' ' + str(text)

		debug_text = [
			line('thumbOrig', '%sx%s' % (kw['thumbOrigWidth'], kw['thumbOrigHeight'])),
			line('imageHeight', int(kw['imageHeight'])),
##			    line('crop', '%ix%i %ix%i'%kw['crop']),
line('scaleFactor', kw['scaleFactor']),
line('origFactor/finalFactor', '%s/%s'%(kw['origFactor'],kw['finalFactor'])),
line('centerImageOffset', kw['centerImageOffset']),
''
		]
##		for k in sorted(kw['cropLocals'].keys()):
##			debug_text.append(line(k, kw['cropLocals'][k]))

		debug_text = '\n'.join(debug_text)
		painter.drawText(QtCore.QRect(x + 3, y + 3, 666, 666),
				         Qt.AlignLeft|Qt.AlignTop, debug_text)


	def thumbBox_paintText(self, painter, option, index, imageHeight, borderX1, borderX2):
		rect = option.rect
		painter.setPen(self._CACHED_COLORS['fontColor'])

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
		if item._sourceData_['entity_type'] == 'Note':
			text = (item.getRowCellValue('subject') or item.getRowCellValue('content'))
		else:
			text = item.getRowCellValue('code')
		# fastgrid: Removed Rulletrappen hack

		painter.drawText(x, y, w, h,
				         Qt.AlignCenter | Qt.AlignBottom,
				         text)

		if item._sourceData_['entity_type']=='Assetfile':
			_paintStepIcon(self, painter, item._sourceData_, x, y, w, h)


def paintWhat(self, what, width):
	MINIMUM_WIDTH = 100
	if what == 'galleryIcon':
		if self.viewType == 'boxView' and width < MINIMUM_WIDTH:
			return False
	if what == 'boxBorder':
		if self.viewType == 'boxView' and width < MINIMUM_WIDTH:
			return False
	if what == 'text' and self.viewType == 'boxView' and width < MINIMUM_WIDTH:
		return False
	return True

		if item._sourceData_['entity_type']=='Assetfile':
			_paintStepIcon(self, painter, item._sourceData_, x, y, w, h)



##	def rectum(self, indexAt, event):
##		rect = self.visualRect(indexAt)
##		rect = self.mapToGlobal(QtCore.QPoint(rect.x(), rect.y()))
##		if isinstance(self, QtGui.QTreeView):
##			x,y = rect.x(), rect.y() + self.header().height()
##		else:
##			x,y = rect.x(), rect.y()
##
##		curPos = (self.cursor().pos())
##		print 'rect',x,y
##		print 'curPos',curPos.x(), curPos.y()
##		print
##		#return curPos.y() < y + 20 or
##		if _isInDragArea(self, indexAt, event):
##			self.setCursor(Qt.OpenHandCursor)
##		else:
##			self.setCursor(Qt.ArrowCursor)