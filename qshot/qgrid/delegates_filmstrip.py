from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.config as QCONFIG
import qshot.qt.icons as qicons
from qshot.config_tasks import STATUSES
DRAW_FILMSTRIP_DATA = False

if 1:
	def _paintFilmStrip(self, painter, option, index,
	                    rect=None,
	                    entity_type='',
	                    thumbnail=None,
	                    filmstrip=None,
	                    isLabel=False,
	                    showQuicktimeIcon=False):
		self.CALLS += 1
		if index:
			item = index.internalPointer()
			data = item.getCell('thumbnail')#_rowSourceData['thumbnail']

			if data.value == 'deferred':
				# todo: this should all have been handled by cell data class, but shit on that
				data.set_data()
			#if not data.value:
			#	return

			value = data.value
	##		if isinstance(data.value, basestring):
	##			filmstrip = None
	##			thumbnail = {'path': data.value}
	##		else:
##			if data.value=='deferred':
##				# todo: this should all have been handled by cell data class, but shit on that
##				data.set_data()
			filmstrip = data.value.get('filmstrip', {})
			thumbnail = data.value.get('thumbnail', {})

			VIEW_TYPE = self.parent().CONTROLLER.viewManager.currentViewType # ugly
			rect = option.rect
			entity_type = data._rowSourceData.get('entity_type')
		else:
			VIEW_TYPE = None

		if VIEW_TYPE=='boxView':
			borderX1,borderX2,borderY = 5,5,5
		elif VIEW_TYPE=='cardView':
			borderX1,borderX2,borderY = 5,0,6
		else:
			borderX1,borderX2,borderY  = 0,0,0

		rectWidth = rect.width() - borderX1#-borderX2

		#try:
		is_filmstrip = filmstrip.get('path') and self.isUnderCursor(index)
		is_thumbnail = not is_filmstrip

		#-----------------------------------------------------------------------
		pixmap, clipRect = None, None
		if is_filmstrip:
			frameWidth = 320
			pixmap = QtGui.QPixmap(filmstrip['path']%frameWidth)

			'''Figure out scale and offset amount in order to show the correct
			filmstrip frame. Note that we *first* crop the image, *then* scale it'''
			crop, scaleFactor, cropLocals = _getFilmstripCropScale(self, option, filmstrip, pixmap,
			                                                       stupidArgumentWeDontNeed=index is not None)
			if scaleFactor is None:
				# appearantly no filmstrip of given size exists?
				is_thumbnail = True
				crop, scaleFactor, cropLocals = _getFilmstripCropScale(self, option, filmstrip, pixmap,
			                                                       stupidArgumentWeDontNeed=index is not None)
			else:
				imageHeight = filmstrip['imageHeight'] / scaleFactor

				if crop is None:
					return
				pixmap = pixmap.copy(*crop)
				#imageHeight = 180 # oh lordie lord
				thumbOrigHeight = 180 # oh lordie lord
				thumbOrigWidth = None

		# else
		if is_thumbnail and thumbnail:
			currentWidth = rect.width() # - offset if thumbbox
			thumbOrigWidth, thumbOrigHeight = None, None
			if len(thumbnail['sizes'])==1:
				# OLD STYLE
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
			# end of thumbnail size getting

			if thumbnail['path']:
				if '%' in thumbnail['path']:
					pixmap = QtGui.QPixmap(thumbnail['path'] % thumbOrigWidth)
				else:
					pixmap = QtGui.QPixmap(thumbnail['path'])
				thumbnail['imageHeight'] = thumbOrigHeight# pixmap.height()
				if thumbnail['imageHeight']==0:
					return
				scaleFactor = float(thumbnail['imageHeight']) / float(rect.height())
			else:
				# HACK! ugly temp if missing thumb
				pixmap = self._transparent_png
				#				QtGui.QPixmap(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\BigBuckBunny_640.png")
				#thumbnail['imageHeight'] = 100 # fixarooni
				scaleFactor = 1
				thumbOrigWidth, thumbOrigHeight, scaleFactor = 1,1,1

			imageHeight = thumbOrigHeight / scaleFactor
		# end of thumbnail path & size getting
		#-----------------------------------------------------------------------

		if VIEW_TYPE=='cardView':
			rectWidth = rectWidth - 180
			imageHeight = rectWidth / self.delegateConfig['thumbnailRatio']

		elif VIEW_TYPE=='boxView':
			#rectWidth -= 10
			imageHeight = rectWidth / self.delegateConfig['thumbnailRatio']
		elif pixmap:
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

		if is_thumbnail and int(origFactor) != int(finalFactor):
			# prinxts QPixmap::scaled: Pixmap is a null pixmap if file missing
			pixmap = pixmap.scaled(thumbOrigWidth*2, imageHeight*2)\
				           .scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
				                   Qt.IgnoreAspectRatio,
				                   Qt.SmoothTransformation)
		elif thumbnail:
			# prinxts QPixmap::scaled: Pixmap is a null pixmap if file missing
			scaledImageWidth, scaledImageHeight = rectWidth, imageHeight
			if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
				# square thumb
				scaledImageWidth = scaledImageHeight

			pixmap = pixmap.scaled(scaledImageWidth*2, scaledImageHeight*2)\
				           .scaled(scaledImageWidth, scaledImageHeight,
				                   Qt.IgnoreAspectRatio,
				                   Qt.SmoothTransformation)

		painter.save()

		x,y,w,h = rect.x(), rect.y(), rect.width(), rect.height()
		if pixmap:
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

			# i dont think offsetting with bordeX is correct; maybe image is squashed - fix later
			clipRect = QtCore.QRect(x + borderX1,# - int(offset/scaleFactor),
				                    y + borderY,
				                    w - borderX2, h)

			imageRect = QtCore.QRect(x + borderX1 + centerImageOffset,# - int(offset/scaleFactor),
				                    y + borderY,
				                    pixmap_width - borderX2,
				                    imageHeight)
			painter.setClipRect(clipRect)
			painter.drawPixmap(imageRect, pixmap)

		#draw_debug_text(locals())
		#def draw_debug_text(locals_):
		if is_filmstrip and DRAW_FILMSTRIP_DATA:
			draw_filmstrip_data(self, painter, x, y, locals().copy())

		# temp inline hack - show overlay icon
		if entity_type=='Assetfile':
			_paintGalleryIcons(self, data, painter, w, x, y, borderX1, borderY)

		if showQuicktimeIcon:
			_paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY)

		if VIEW_TYPE=='boxView':
			thumbBox_paintText(self, painter, option, index, data,
			                   imageHeight, borderX1, borderX2)
		elif VIEW_TYPE=='cardView':
			#self._get_html__infoBox
			import qshot.qgrid.delegates_scratch as scratch
			#print 'reload delegates_scratch'
			#re load(scratch)

			doc, HTML = scratch._paintCardText(self, '', index, None)
			#except:
			#	return
			doc.setHtml(HTML)

			#doc = QtGui.QTextDocument(self)
			#painter.save()
			if clipRect:
				painter.setClipRect(clipRect)
			painter.translate(QtCore.QPoint(x+rectWidth+5, y));
			#painter.setClipRect(rect.translated(-rect.topLeft()))

			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			doc.documentLayout().draw(painter, ctx)

		painter.restore()
		if index:
			self.drawGrid(painter, option, index)

	def _paintGalleryIcons(self, data, painter, w, x, y, borderX1, borderY):
		cardView = self.parent().CONTROLLER.viewManager.currentViewType=='cardView'

		status = data._rowSourceData['status']
		format = data._rowSourceData['format']
		if status:
			leftPos = [x+w-16, x + borderX1][cardView]

			pixmap = STATUSES[status].icon.getQPixmap()
			iconRect = QtCore.QRect(leftPos,
		                            y + 10,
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

	def _getFilmstripCropScale(self, option, filmstrip, decrepated_pixmap_arg, stupidArgumentWeDontNeed=True):

		# Get mouse position. This is relative to the TreeView, NOT the hovered
		# cell so if the filmstrip cell isn't in the FIRST column, this won't work
		mouseLocalX = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
		mouseLocalX -= option.rect.x()

##		if not QtCore.PYSIDE and stupidArgumentWeDontNeed:
##			# Dont think this matters, but what does it mean?
##			_parent_x = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
##			_option_x = option.widget.mapFromGlobal(QtGui.QCursor.pos()).x()
##			if _parent_x != _option_x:
##				print 'self.parent() != option.widget', (self.parent(), option.widget,
##				       self.parent().mapFromGlobal(QtGui.QCursor.pos()).x(),
##				       option.widget.mapFromGlobal(QtGui.QCursor.pos()).x())

		# start, end = 0, option.rect.width()
		#isInDragArea = mouseLocalX >= start and mouseLocalX <= end

		frameWidth = 320#filmstrip['sizes'][320]#[option.rect.width()>320]
		if 'imageWidth' not in filmstrip:
			filmstrip['imageWidth'] = decrepated_pixmap_arg.width()
			filmstrip['imageHeight'] = decrepated_pixmap_arg.height()

		if filmstrip['imageWidth']==0:
			# file probably missing
			return None, None, None

		unitsPerFrame = frameWidth / filmstrip['frames']#12#config['unitsPerFrame'].value()# / scaleFactor
		scaleFactor = float(filmstrip['imageHeight']) / float(option.rect.height())

##		if not mouseLocalX:
##			mouseLocalX = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
##			mouseLocalX -= option.rect.x()

		mouseLocalX_scaled = mouseLocalX * scaleFactor
		if mouseLocalX_scaled == 0:
			mouseLocalX_scaled = 1

		offset = int(frameWidth * int(mouseLocalX_scaled / unitsPerFrame))
		##rectWidth = frameWidth / scaleFactor

		# hacky: just make sure we dont move past the width of image
		if offset > filmstrip['imageWidth']-frameWidth:
			offset = filmstrip['imageWidth'] - frameWidth
		if offset < 0:
			offset = 0

		crop = (offset, 0, frameWidth, filmstrip['imageHeight'])
		loc = locals().copy()
		for k in ('self', 'crop', 'scaleFactor', 'decrepated_pixmap_arg',
		          'filmstrip', 'option', 'frameWidth'):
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
			#self.PIXMAPS[pth] = QtGui.QPixmap('S:/pipeline/qshot_storage/thumbnails/Asset/4216/thumbnail_320.png')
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

##		if '%' in pth: # elif sizes
##			# Using multiple resolutions. The View will have decided the best
##			# one for current column width
##			pth = pth % self._delegatesSharedConfig['thumbSize']
##
##		if pth in self.PIXMAPS:
##			pixmap = self.PIXMAPS[pth]
##			if pixmap is None:
##				return
##		else:
##			PIXFUCK = self.PIXMAPS
##
##			class PixThread(QtCore.QThread):
##				def __init__(self, parent, pth):
##					super(PixThread, self).__init__(parent)
##					self.pth = pth
##
##				def run(self):
##					pixmap = QtGui.QPixmap(pth)
##					pixmap = QtGui.QPixmap(pth) # shold we store this somewhere or keep redrawing?
##					PIXFUCK[pth] = pixmap
##			PixThread(self, pth).start()
##			return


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
			    line('crop', '%ix%i %ix%i'%kw['crop']),
			    line('scaleFactor', kw['scaleFactor']),
			    line('origFactor/finalFactor', '%s/%s'%(kw['origFactor'],kw['finalFactor'])),
			    line('centerImageOffset', kw['centerImageOffset']),
			    ''
			]
		for k in sorted(kw['cropLocals'].keys()):
			debug_text.append(line(k, kw['cropLocals'][k]))

		debug_text = '\n'.join(debug_text)
		painter.drawText(QtCore.QRect(x + 3, y + 3, 666, 666),
			                 Qt.AlignLeft|Qt.AlignTop, debug_text)


	def thumbBox_paintText(self, painter, option, index, data, imageHeight, borderX1, borderX2):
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
		if item._sourceData_['entity_type'] == 'Version':
			text = item.getValue('code')
		else:
			text = (item.get('name') or item.get('code'))['value']

		painter.drawText(x, y, w, h,
		                 Qt.AlignCenter | Qt.AlignBottom,
		                 text)
##		painter.drawText(textPoint,
##		                 Qt.AlignCenter | Qt.AlignTop,
##		                 text)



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
##

# ------------------------------------------------------------------------------

import datetime
_THUMBNAIL = {'created_at': datetime.datetime(2014, 2, 26, 10, 29, 0, 75000),
 'ext': u'jpeg',
 'filmstrip': {'frames': 16,
               'gapsize': 6L,
               'imageHeight': 180,
               'imageWidth': 8640,
               'path': u'S pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
               'sizes': '320'},
 'filmstrip_frames': 16,
 'filmstrip_gapsize': 6L,
 'filmstrip_path': u'S pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
 'filmstrip_sizes': '320',
 'movie': {'height': 720,
           'path': u'N rulletrappen/editorial/sequences/q001.0/shots/q001.0_s001.0_anim.mov',
           'width': 1280},
 'shot_id': 17027L,
 'source': Path(u'N rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_comp/v001/q001.0_s001.0_comp_v001.%04d.%s'),
 'source_in': 1001L,
 'source_out': 1095L,
 'step': 'comp',
 'thumbnail': {'imageHeight': 72,
               'path': u'S pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
               'sizes': [64, 128, 240, 320, 512, 720],
               'sourceframe': None},
 'thumbnail_path': u'S pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
 'thumbnail_sizes': [64, 128, 240, 320, 512, 720],
 'thumbnail_sourceframe': None,
 'version_id': 17027L}


imageWidth = 240
frames = 20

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