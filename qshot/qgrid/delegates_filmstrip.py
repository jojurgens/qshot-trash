import time
from socket import gethostname
HOSTNAME = gethostname().lower()

from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.config as QCONFIG
import qshot.icons2 as qicons
from qshot.config_tasks import STATUSES
DRAW_FILMSTRIP_DATA = False

import qshot.scratch
SOLAN = False
TIMING = {
    'total': 0,
    'get_thumbnail_size': 0,
    'init_pixmap': 0,
    'init_pixmap_count': 0,
    'index>item>data': 0,
    'A': 0,
    'B': 0,
    'C': 0,
    'D': 0,
    'E': 0,
    'drawPixmap': 0,
    'pixmap_width': 0,
    'scale': 0
}

TIMING_PIXMAPS = {
    'init_pixmap': 0,
    'init_pixmap_count': 0,
    'scale_1': 0,
    'scale_2': 0,
    'scale_count': 0
}
TIMING = None
TIMING_PIXMAPS = None

QIMAGE = QCONFIG.THUMBNAIL_QIMAGE
SINGLE_SCALE = True
TEST_SCALING = False

if 1:
##	DEBUG_USE_SAME_IMAGE = None

	def _getPixmap(self, index, path_template, thumbOrigWidth):
##		global DEBUG_USE_SAME_IMAGE
##		if not DEBUG_USE_SAME_IMAGE:
##			DEBUG_USE_SAME_IMAGE = QtGui.QImage("C:/qvisten_pipeline/qshot/icons/gui/transparent.png")
##		return DEBUG_USE_SAME_IMAGE
		if TIMING_PIXMAPS:
			tm = time.time()
		key = (path_template, thumbOrigWidth)
		imgClass = [QtGui.QPixmap, QtGui.QImage][QIMAGE]
		if not QCONFIG.THUMBNAIL_THREAD:
			if '%' in path_template:
				img = imgClass(path_template % thumbOrigWidth)
			else:
				img = imgClass(path_template)
		else:
			if key in self._loadedPixmaps:
				if QIMAGE:
					img = self._loadedPixmaps[key]
				else:
					img = imgClass(self._loadedPixmaps[key])
			else:
				self._pixmapThread.PENDING.insert(0, [path_template, thumbOrigWidth,
				                                      index.row(), index.column()])
				if path_template and QCONFIG.THUMBNAIL_PROXY:
					if '%' in path_template:
						img = imgClass(path_template % 64)
					else:
						img = imgClass(path_template)
				else:
					img = imgClass("C:/qvisten_pipeline/qshot/icons/gui/transparent.png")
		if TIMING_PIXMAPS:
			TIMING_PIXMAPS['init_pixmap'] += time.time()-tm
			TIMING_PIXMAPS['init_pixmap_count'] += 1
			if TIMING_PIXMAPS['init_pixmap_count'] % 10 == 0:
				print TIMING_PIXMAPS['init_pixmap_count'], TIMING_PIXMAPS['init_pixmap']
		#img = imgClass("C:/qvisten_pipeline/qshot/icons/gui/transparent.png")
		return img


	def _paintFilmStrip(self, painter, option, index,
	                    rect=None,
	                    entity_type='',
	                    thumbnail=None,
	                    filmstrip=None,
	                    isLabel=False,
	                    showQuicktimeIcon=False):
		if TIMING:
			tm_total = time.time()
			tmxi = time.time()
			self.CALLS += 1

		RECT = option.rect
		if SOLAN:
			RECT = QtCore.QRect(RECT.x()+10, RECT.y()+10,
			                    RECT.width()-20, RECT.height()-20)

		if index:
			item, cell, rowSourceData, filmstrip, thumbnail = _getData(index)
			entity_type = rowSourceData.get('entity_type')
			VIEW_TYPE = self.parent().CONTROLLER.viewManager.currentViewType # ugly

			if TIMING:
				TIMING['index>item>data'] += time.time()-tmxi
		else:
			VIEW_TYPE = None
			entity_type = None

		if TIMING:
			tm_a = time.time()
		is_filmstrip = filmstrip.get('path') and self.isUnderCursor(index)
		is_thumbnail = not is_filmstrip

		#-----------------------------------------------------------------------
		pixmap = None

		if is_filmstrip:
			if TEST_SCALING:
				global SINGLE_SCALE
				SINGLE_SCALE = False
				pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\
					_get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail)

			else:
				pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth = \
				    _get_filmstrip_ShizeSHIT(self, RECT, filmstrip)

			if (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth) == (None,None,None,None):
				is_filmstrip = False
				is_thumbnail = True
		if TIMING:
			TIMING['A'] += time.time() - tm_a

		if is_thumbnail and thumbnail:
			if TEST_SCALING:
				global SINGLE_SCALE
				SINGLE_SCALE = True
			pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\
			    _get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail)
		#-----------------------------------------------------------------------

		if TIMING:
			tm_b = time.time()
		if VIEW_TYPE=='boxView':
			borderX1,borderX2,borderY = 5,5,5
		elif VIEW_TYPE=='cardView':
			borderX1,borderX2,borderY = 5,0,6
		else:
			borderX1,borderX2,borderY  = 0,0,0

		rectWidth = RECT.width() - borderX1#-borderX2

		if VIEW_TYPE=='cardView':
			rectWidth = rectWidth - 180
			imageHeight = rectWidth / self.delegateConfig['thumbnailRatio']

		elif VIEW_TYPE=='boxView':
			imageHeight = rectWidth / self.delegateConfig['thumbnailRatio']

		else:
			# standard grid view
			if self.isUnderCursor(index) and filmstrip:
				imageHeight = thumbOrigHeight / scaleFactor
			else:
				imageHeight = thumbOrigHeight / scaleFactor

		try:
			origFactor = float(thumbOrigWidth)/float(thumbOrigHeight)
			finalFactor =  float(rectWidth)/float(imageHeight)
		except:
			# UGLY UGLY UGLY - none standard aspect rations hack
			origFactor = finalFactor = 1
		if TIMING:
			TIMING['B'] += time.time()-tm_b
			tm_scale = time.time()

		if QIMAGE and isinstance(pixmap, QtGui.QPixmap):
			pixmap = QtGui.QImage(r'D:\Google Drive\pix_SATAN\_phun\858.jpg')
		if not pixmap:
			if QIMAGE:
				pixmap = QtGui.QImage(r'D:\Google Drive\pix_SATAN\_phun\Flip-the-frog.jpg')
			else:
				pixmap = QtGui.QImage(r'D:\Google Drive\pix_SATAN\_phun\Flip-the-frog.jpg')

		pixmap = _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor,
		                      scaleFactor, thumbOrigWidth, rectWidth, imageHeight,
		                      thumbOrigHeight)


		if TIMING:
			TIMING['scale'] += time.time()-tm_scale
		painter.save()

		x,y,w,h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
		if pixmap:
			if TIMING:
				tm_c = time.time()
			pixmap_width = pixmap.width()
			if TIMING:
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

			# i dont think offsetting with bordeX is correct; maybe image is squashed - fix later
			clipRect = QtCore.QRect(x + borderX1,# - int(offset/scaleFactor),
				                    y + borderY,
				                    w - borderX2, h)

			imageRect = QtCore.QRect(x + borderX1 + centerImageOffset,# - int(offset/scaleFactor),
				                    y + borderY,
				                    pixmap_width - borderX2,
				                    imageHeight)
			painter.setClipRect(clipRect)
			if TIMING:
				TIMING['C'] += time.time() - tm_c
				tm_c = time.time()

			if QIMAGE:
				if isinstance(pixmap, QtGui.QPixmap):
					painter.drawImage(imageRect, QtGui.QImage(r'D:\Google Drive\pix_SATAN\_phun\Flip-the-frog.jpg'))
				else:
					painter.drawImage(imageRect, pixmap)
			else:
				painter.drawPixmap(imageRect, pixmap)
			if TIMING:
				TIMING['drawPixmap'] += time.time() - tm_c
				tm_c = time.time()

##		loc = locals().copy()
##		del(loc['self'], loc['option'])
##		self._drawDebugTooltip(option, **loc)
##		del(loc)

		if is_filmstrip and DRAW_FILMSTRIP_DATA:
			draw_filmstrip_data(self, painter, x, y, locals().copy())

		# temp inline hack - show overlay icon
		if entity_type=='Assetfile' and VIEW_TYPE=='boxView':
			_paintGalleryIcons(self, rowSourceData, painter, w, x, y, borderX1, borderY)

		if showQuicktimeIcon:
			_paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY)

		if VIEW_TYPE=='boxView':
			thumbBox_paintText(self, painter, option, index,
			                   imageHeight, borderX1, borderX2)
		elif VIEW_TYPE=='cardView':
			import qshot.qgrid.delegates_scratch as scratch
			doc, HTML = scratch._paintCardText(self, '', index, None)
			doc.setHtml(HTML)

			if clipRect:
				painter.setClipRect(clipRect)
			painter.translate(QtCore.QPoint(x+rectWidth+5, y))

			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			doc.documentLayout().draw(painter, ctx)

		if index:
			if VIEW_TYPE=='boxView' and entity_type == 'Shot'\
			   and QCONFIG.NEW_STYLE_STATUSES:
				if qshot.scratch.RELOAD_CURRENTSTEP_PAINT:
					reload(qshot.scratch)
				qshot.scratch.draw_progress_bar(painter,
				                                item.get('status'),
				                                66,
				                                x, y, w, -1, RECT)
		painter.restore()

		if index:
			self.drawGrid(painter, option, index)

		if TIMING:
			TIMING['C'] += time.time() - tm_c
			TIMING['total'] += time.time() - tm_total
			if self.CALLS % 100 == 0:
				print '-'*80
				print '\n_paintFilmStrip', self.CALLS#, TIMING['path']
				for k in sorted(TIMING):
					if k=='path':
						continue
					print k.ljust(20), round(TIMING[k], 4)
				print '-'*80


	def _getData(index):
		tm = time.time()
		item = index.internalPointer()
		cell = item.getCell('thumbnail')#_rowSourceData['thumbnail']
		rowSourceData = cell._rowSourceData

		if cell.value == 'deferred':
			# todo: this should all have been handled by cell data class, but shit on that
			cell.set_data()

		if not cell.value or cell.value=='deferred':
			filmstrip = {}
			thumbnail = {'imageHeight': 135,
		                 'path': "C:/qvisten_pipeline/qshot/icons/gui/transparent.png",
		                 'sizes': [64, 128, 240, 320, 512, 720]}
		else:
			filmstrip = cell.value.get('filmstrip', {})
			thumbnail = cell.value.get('thumbnail', {})

		#entity_type = cell._rowSourceData.get('entity_type')

		if TIMING:
			TIMING['index>item>data'] += time.time()-tm
		return item, cell, rowSourceData, filmstrip, thumbnail



	def _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor, scaleFactor,
	                 thumbOrigWidth, rectWidth, imageHeight, thumbOrigHeight):

		if is_thumbnail and int(origFactor) != int(finalFactor):
			if SINGLE_SCALE:
				if TIMING_PIXMAPS:
					tm = time.time()
				pixmap = pixmap.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
					                   Qt.IgnoreAspectRatio,
					                   Qt.SmoothTransformation)
				if TIMING_PIXMAPS:
					TIMING_PIXMAPS['scale_1'] += time.time()-tm
			else:
				if TIMING_PIXMAPS:
					tm = time.time()
				pixmap = pixmap.scaled(thumbOrigWidth*12, imageHeight*2)\
					           .scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
					                   Qt.IgnoreAspectRatio,
					                   Qt.SmoothTransformation)
				if TIMING_PIXMAPS:
					TIMING_PIXMAPS['scale_2'] += time.time()-tm

		elif thumbnail:
			# prinxts QPixmap::scaled: Pixmap is a null pixmap if file missing
			scaledImageWidth, scaledImageHeight = rectWidth, imageHeight
			if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
				# square thumb
				scaledImageWidth = scaledImageHeight

			if SINGLE_SCALE:
				if TIMING_PIXMAPS:
					tm = time.time()
				pixmap = pixmap.scaled(scaledImageWidth, scaledImageHeight,
					                   Qt.IgnoreAspectRatio,
					                   Qt.SmoothTransformation)
				if TIMING_PIXMAPS:
					TIMING_PIXMAPS['scale_1'] += time.time()-tm
			else:
				if TIMING_PIXMAPS:
					tm = time.time()
				pixmap = pixmap.scaled(scaledImageWidth*12, scaledImageHeight*2)\
					           .scaled(scaledImageWidth, scaledImageHeight,
					                   Qt.IgnoreAspectRatio,
					                   Qt.SmoothTransformation)
				if TIMING_PIXMAPS:
					TIMING_PIXMAPS['scale_2'] += time.time()-tm

		if TIMING_PIXMAPS:
			TIMING_PIXMAPS['scale_count'] += 1
			if TIMING_PIXMAPS['scale_count'] % 10 == 0:
				print 'scale:%s - 1/2: %s/%s' % (TIMING_PIXMAPS['scale_count'],TIMING_PIXMAPS['scale_1'],TIMING_PIXMAPS['scale_2'])
		return pixmap



	# SPEED TEST
	def _scalePixmap__SPEEDTEST(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor, scaleFactor,
	                 thumbOrigWidth, rectWidth, imageHeight, thumbOrigHeight):

		if is_thumbnail and int(origFactor) != int(finalFactor):

			tm = time.time()
			pixmap = pixmap.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
		                           Qt.IgnoreAspectRatio,
		                           Qt.SmoothTransformation)
			TIMING_PIXMAPS['scale_1'] += time.time()-tm

			tm = time.time()
			pixmap = pixmap.scaled(thumbOrigWidth*2, imageHeight*2)\
		                   .scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
		                           Qt.IgnoreAspectRatio,
		                           Qt.SmoothTransformation)
			TIMING_PIXMAPS['scale_2'] += time.time()-tm

		elif thumbnail:
			# prinxts QPixmap::scaled: Pixmap is a null pixmap if file missing
			scaledImageWidth, scaledImageHeight = rectWidth, imageHeight
			if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
				# square thumb
				scaledImageWidth = scaledImageHeight

			tm = time.time()
			pixmap = pixmap.scaled(scaledImageWidth, scaledImageHeight,
		                           Qt.IgnoreAspectRatio,
		                           Qt.SmoothTransformation)
			TIMING_PIXMAPS['scale_1'] += time.time()-tm


			tm = time.time()
			pixmap = pixmap.scaled(scaledImageWidth*2, scaledImageHeight*2)\
		                   .scaled(scaledImageWidth, scaledImageHeight,
		                           Qt.IgnoreAspectRatio,
		                           Qt.SmoothTransformation)
			TIMING_PIXMAPS['scale_2'] += time.time()-tm


		TIMING_PIXMAPS['scale_count'] += 1
		if TIMING_PIXMAPS['scale_count'] % 10 == 0:
			print 'scale:%s - 1/2: %s/%s' % (TIMING_PIXMAPS['scale_count'],TIMING_PIXMAPS['scale_1'],TIMING_PIXMAPS['scale_2'])
		return pixmap


	def _get_filmstrip_ShizeSHIT(self, RECT, filmstrip):
		frameWidth = 320
		filmstrip_path = filmstrip['path']
		if HOSTNAME == 'qlap01':
			filmstrip_path = filmstrip_path.replace('S:/pipeline/qshot_storage',
		                                            'C:/qvisten_pipeline/qshot_storage')

		pixmap = QtGui.QImage(filmstrip_path % frameWidth)

		'''Figure out scale and offset amount in order to show the correct
		filmstrip frame. Note that we *first* crop the image, *then* scale it'''
		# TODO 2014-10-20: HANDLE MISSING IMGS HERE - SCALEFACTOR IS NONE
		crop, scaleFactor, cropLocals = _getFilmstripCropScale(self, RECT, filmstrip, pixmap)

		if scaleFactor is None:
			# appearantly no filmstrip of given size exists?
			return None, None, None, None
##				is_thumbnail = True
##				crop, scaleFactor, cropLocals = _getFilmstripCropScale(self, RECT, filmstrip, pixmap,
##			                                                       stupidArgumentWeDontNeed=index is not None)
##			else:
		imageHeight = filmstrip['imageHeight'] / scaleFactor

		if crop is None:
			return
		pixmap = pixmap.copy(*crop)
		thumbOrigHeight = 180 # oh lordie lord
		thumbOrigWidth = 320
		return pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth


	def _get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail):
		if TIMING:
			tm = time.time()
		currentWidth = RECT.width() # - offset if thumbbox
		thumbOrigWidth, thumbOrigHeight = None, None

		if len(thumbnail['sizes'])==1:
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
				thumbOrigHeight = {64:36, 128:72, 128:72, 240:135,
			                       320:180, 512:288, 720:405}[thumbOrigWidth]
			else:
				thumbOrigHeight = 111
		if not thumbOrigWidth:
			thumbOrigWidth = 100

		# end of thumbnail size getting
		thumbnail_path = thumbnail['path']
		if HOSTNAME == 'stasjon70 NO WAY COCKSUCKER':
			import qshot.scratch
			#reload(qshot.scratch)
			thumbnail_path = qshot.scratch.local_thumbnails(thumbnail, thumbOrigWidth)
			#thumbnail_path = thumbnail_path.replace('S:/pipeline/qshot_storage',
			#                                        'D:/sync/S/pipeline/qshot_storage')
		if HOSTNAME == 'qlap01':
			thumbnail_path = thumbnail_path.replace('S:/pipeline/qshot_storage',
		                                            'C:/qvisten_pipeline/qshot_storage')

		if TIMING:
			TIMING['get_thumbnail_size'] += time.time() - tm
			tm = time.time()

		if thumbnail_path:
			pixmap = _getPixmap(self, index, thumbnail_path, thumbOrigWidth)

			thumbnail['imageHeight'] = thumbOrigHeight# pixmap.height()
			if thumbnail['imageHeight']==0:
				return
			scaleFactor = float(thumbnail['imageHeight']) / float(RECT.height())
		else:
			# HACK! ugly temp if missing thumb
			pixmap = self._transparent_png
			scaleFactor = 1
			thumbOrigWidth, thumbOrigHeight, scaleFactor = 1,1,1

		imageHeight = thumbOrigHeight / scaleFactor

		if TIMING:
			TIMING['get_thumbnail_size'] += time.time() - tm
		return pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight


	def _paintGalleryIcons(self, rowSourceData, painter, w, x, y, borderX1, borderY):
		cardView = self.parent().CONTROLLER.viewManager.currentViewType=='cardView'

		status = rowSourceData['status']
		format = rowSourceData['format']
		if status:
			leftPos = [x+w-16, x + borderX1][cardView]

			pixmap = STATUSES[status].icon.getQPixmap()
			iconRect = QtCore.QRect(leftPos,
		                            y + 5,
		                            pixmap.width(),
		                            pixmap.height())
			painter.drawPixmap(iconRect, pixmap)

		if format=='movie':
			# paint assetFile movie icon
			leftPos = x + borderX1
			if cardView and status:
				leftPos += 16
			pixmap2 = qicons.filetypes.mov.getQPixmap()
			iconRect2 = QtCore.QRect(leftPos,
		                             y + 10,
		                             16,
		                             16)
			painter.drawPixmap(iconRect2, pixmap2)

		elif format=='imseq':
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



	def _paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY):

		pixmap = qicons.apps.quicktime.getQPixmap()
		iconRect = QtCore.QRect(x + w - 25,
		                        y + 5,
	                            12, 12)
		painter.drawPixmap(iconRect, pixmap)

	def _getFilmstripCropScale(self, rect, filmstrip, deprecated_pixmap_arg, stupidArgumentWeDontNeed=True):

		# Get mouse position. This is relative to the TreeView, NOT the hovered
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

		unitsPerFrame = frameWidth / filmstrip['frames']#12#config['unitsPerFrame'].value()# / scaleFactor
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
		# i think locals() is for debug. DEPRECATE
		loc = locals().copy()
		for k in ('self', 'crop', 'scaleFactor', 'deprecated_pixmap_arg',
		          'filmstrip', 'rect', 'frameWidth'):
			del(loc[k])
		return crop, scaleFactor, loc


	def _paintImage(self, painter, option, index, data, pth=''):
		if not pth:
			if isinstance(data.value, basestring):
				pth = data.value
			else:
				pth = data.value['thumbnail_path']
		if '%' in pth: # elif sizes
			# Using multiple resolutions. The View will have decided the best
			# one for current column width
			pth = pth % self._delegatesSharedConfig['thumbSize']

		"""if BACKGROUND_IMAGE_LOAD:
			if pth not in self.PIXMAPS:
				self.pixThread.queue.append(pth)
				PICFUCK = self.PICFUCK
		else:
		"""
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

		if QCONFIG.IS_DEV:
			self.count_calls += 1
			data['tooltip'] = '%i - rect.left/top: %s/%s - w/h: %i/%i<br>%s' \
		        % (self.count_calls, option.rect.left(), option.rect.top(),
		           self._delegatesSharedConfig['thumbnailWidth'],
		           self._delegatesSharedConfig['rowHeight'], pth)

		self.drawGrid(painter, option, index)

		#QPaintDevice: Cannot destroy paint device that is being painted
		#Process terminated with an exit code of -1073741819


	def draw_filmstrip_data(self, painter, x, y, kw):
		font = QtGui.QFont('courier')
		fontColor = QtGui.QColor('yellow')
		painter.setFont(font)
		painter.setPen(fontColor.toRgb())
		#if thumbOrigWidth:
		calls = self.CALLS

		def line(title, text):
			return (title + ':').rjust(23) + ' ' + str(text)

		debug_text = [
			    line('thumbOrig', '%sx%s' % (kw['thumbOrigWidth'], kw['thumbOrigHeight'])),
			    line('imageHeight', int(kw['imageHeight'])),
			    #line('crop', '%ix%i %ix%i'%kw['crop']),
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
		fontColor = QtGui.QColor(*self.colors['text'].rgb)
		painter.setPen(fontColor.toRgb())

		if rect.height()<60:
			return
		x = rect.x() + borderX1
		y = rect.y()
		w = rect.width() - borderX2
		h = rect.height()-2

		textRect = QtCore.QRect(rect.x() + borderX1,# - int(offset/scaleFactor),
		                        imageHeight + 2,
		                        rect.width() - borderX2,
		                        rect.height())
		textPoint = QtCore.QPoint(rect.x() + borderX1,
		                          imageHeight + 2)
		item = index.internalPointer()

		# RULLETRAPPEN HACK
		if 'entity_type' in item._sourceData_:
			if item._sourceData_['entity_type'] == 'Version':
				text = item.getValue('code')
			else:
				text = (item.get('name') or item.get('code'))['value']
		elif 'imseq_name' in item._sourceData_:
			# moviedrop hack
			text = item.getValue('code')
		else:
			text = 'bug #3831'

		painter.drawText(x, y, w, h,
		                 Qt.AlignCenter | Qt.AlignBottom,
		                 text)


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