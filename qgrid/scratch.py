from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.config as QCONFIG
from qshot.config_tasks import STATUSES
DRAW_FILMSTRIP_DATA = False
#from qshot import Path


"""
import nukescripts.drop
nukescripts.drop._gDropDataCallbacks
nukescripts.drop.addDropDataCallback(doDrop)


def doDrop(*x):
    pri nt 'did drop', x
    return True
"""

if 1:
	def _paintFilmStrip(self, painter, option, index):
		self.CALLS += 1
		item = index.internalPointer()
		data = item.get('thumbnail')#_rowSourceData['thumbnail']

		if not data.value:
			return
		value = data.value
##		if isinstance(data.value, basestring):
##			filmstrip = None
##			thumbnail = {'path': data.value}
##		else:
		filmstrip = data.value.get('filmstrip', {})
		thumbnail = data.value.get('thumbnail', {})

		VIEW_TYPE = self.parent().CONTROLLER.viewManager.currentViewType # ugly
		rect = option.rect

		if VIEW_TYPE=='boxView':
			borderX1,borderX2,borderY = 7,7,6
		elif VIEW_TYPE=='cardView':
			borderX1,borderX2,borderY = 5,0,6
		else:
			borderX1,borderX2,borderY  = 0,0,0


		rectWidth = option.rect.width() - borderX1#-borderX2

		#if 1:
		is_filmstrip = filmstrip.get('path') and self.isUnderCursor(index)
		is_thumbnail = not is_filmstrip

		if is_filmstrip:
			frameWidth = 320
			pixmap = QtGui.QPixmap(filmstrip['path']%frameWidth)

			'''Figure out scale and offset amount in order to show the correct
			filmstrip frame. Note that we *first* crop the image, *then* scale it'''
			crop, scaleFactor, cropLocals = _getFilmstripCropScale(self, option, filmstrip, pixmap)
			imageHeight = filmstrip['imageHeight'] / scaleFactor

			if crop is None:
				return
			pixmap = pixmap.copy(*crop)
			#imageHeight = 180 # oh lordie lord
			thumbOrigHeight = 180 # oh lordie lord
			thumbOrigWidth = None
		else:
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
				scaleFactor = float(thumbnail['imageHeight']) / float(option.rect.height())
			else:
				# HACK! ugly temp if missing thumb
				pixmap = self._transparent_png
				#				QtGui.QPixmap(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\BigBuckBunny_640.png")
				#thumbnail['imageHeight'] = 100 # fixarooni
				scaleFactor = 1
				thumbOrigWidth, thumbOrigHeight, scaleFactor = 1,1,1

			imageHeight = thumbOrigHeight / scaleFactor
		# end of thumbnail path & size getting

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

		if is_thumbnail and int(origFactor) != int(finalFactor):
			# prinxts QPixmap::scaled: Pixmap is a null pixmap if file missing
			pixmap = pixmap.scaled(thumbOrigWidth*2, imageHeight*2)\
				           .scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
				                   Qt.IgnoreAspectRatio,
				                   Qt.SmoothTransformation)
		else:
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
		pixmap_width = pixmap.width()

		if thumbOrigWidth == thumbOrigHeight:
			# square thumbnail
			centerImageOffset = int((w - pixmap_width)/2)

		if VIEW_TYPE=='cardView':
			centerImageOffset = 0
		else:
			centerImageOffset = int((w - pixmap_width)/2)
			if centerImageOffset < 0:
				centerImageOffset = 0

		clipRect = QtCore.QRect(x + borderX1,# - int(offset/scaleFactor),
		                        y + borderY,
		                        w, h)

		imageRect = QtCore.QRect(x + borderX1 + centerImageOffset,# - int(offset/scaleFactor),
		                        y + borderY,
		                        pixmap_width,
		                        imageHeight)

		painter.setClipRect(clipRect)
		painter.drawPixmap(imageRect, pixmap)

		#draw_debug_text(locals())
		#def draw_debug_text(locals_):
		if is_filmstrip and DRAW_FILMSTRIP_DATA:
			draw_filmstrip_data(self, painter, x, y, locals().copy())

		# temp inline hack - show overlay icon
		if data._rowSourceData.get('entity_type')=='Assetfile':
			status = data._rowSourceData['status']
			if status:
				pixmap = STATUSES[status].icon.getQPixmap()
				iconRect = QtCore.QRect(x + borderX1,
				                        y + borderY,
				                        pixmap.width(),
				                        pixmap.height())
				painter.drawPixmap(iconRect, pixmap)

		if VIEW_TYPE=='boxView':
			thumbBox_paintText(self, painter, option, index, data,
			                   imageHeight, borderX1, borderX2)
		elif VIEW_TYPE=='cardView':
			#self._get_html__infoBox
			import qshot.qgrid.delegates_scratch as scratch
			#reload(scratch)
			#try:
			doc, HTML = scratch.paint_info_fucker(self, '', index, None)
			#except:
			#	return
			doc.setHtml(HTML)

			#doc = QtGui.QTextDocument(self)
			#painter.save()
			painter.setClipRect(clipRect)
			painter.translate(QtCore.QPoint(x+rectWidth+5, y));
			#painter.setClipRect(rect.translated(-rect.topLeft()))

			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			doc.documentLayout().draw(painter, ctx)

		painter.restore()
		self.drawGrid(painter, option, index)


	def _getFilmstripCropScale(self, option, filmstrip, decrepated_pixmap_arg):

		# Get mouse position. This is relative to the TreeView, NOT the hovered
		# cell so if the filmstrip cell isn't in the FIRST column, this won't work
		mouseLocalX = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
		mouseLocalX -= option.rect.x()

		if not QtCore.PYSIDE:
			_parent_x = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
			_option_x = option.widget.mapFromGlobal(QtGui.QCursor.pos()).x()
			if _parent_x != _option_x:
				print 'self.parent() != option.widget', (self.parent(), option.widget,
				       self.parent().mapFromGlobal(QtGui.QCursor.pos()).x(),
				       option.widget.mapFromGlobal(QtGui.QCursor.pos()).x())

		# start, end = 0, option.rect.width()
		#isInDragArea = mouseLocalX >= start and mouseLocalX <= end

		frameWidth = 320#filmstrip['sizes'][320]#[option.rect.width()>320]
		if 'imageWidth' not in filmstrip:
			filmstrip['imageWidth'] = decrepated_pixmap_arg.width()
			filmstrip['imageHeight'] = decrepated_pixmap_arg.height()

		if filmstrip['imageWidth']==0:
			# file probably missing
			return None, None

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

		# CONFIG.debug['show_thumbnailpath_tooltip']
		if 'jj' in __file__:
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

		text = (item.get('name') or item.get('code'))['value']
		painter.drawText(x, y, w, h,
		                 Qt.AlignCenter | Qt.AlignBottom,
		                 text)
##		painter.drawText(textPoint,
##		                 Qt.AlignCenter | Qt.AlignTop,
##		                 text)


	def _startDragging(self, event=None):
		indexAt = self._drag['indexAt']

		selectedIndexes = self.getSelectedIndexes()
		if indexAt.row() not in [x.row() for x in self.getSelectedIndexes()]:
			print 'SELECT DRAG ROW', indexAt.row()
			itemAt = indexAt.internalPointer()
			if not itemAt:
				self.stopDrag()
				return
			indexes = [indexAt]
			slected = [itemAt.sourceData()]
		else:
			indexes = self.getSelected()
			slected = [x.sourcedata for x in indexes]
		print 'dragging %i files' % len(slected)

		isWithinDragArea = True
		if 1:#(event.button() == Qt.LeftButton and isWithinDragArea):
			pixmap = _getDragImage(self, slected, indexAt)
			mimeData = QtCore.QMimeData()

			# set pickled row data. This is used when
			pickle = indexAt.internalPointer().sourceData()
			pickle = pickle.copy()

			for k, v in pickle.items():
				if v is None or isinstance(v, dict):
					continue
				if isinstance(v, Path):
					pickle[k] = unicode(v)
				elif not isinstance(v, (basestring, int, float)):
					pickle[k] = unicode(v)

			import cPickle
			mimeData.setData('application/qgrid_dragdrop', cPickle.dumps(pickle))

			# maya
			operation = 'reference'
			paths = []
			entity_type = slected[0]['entity_type']
			if entity_type=='Shot':
				slected = [slected[0]]
				operation = 'open'

			paths = _getDragFiles(self, entity_type, slected)

			if not paths:
				return

			# for assets, use custom drag metadata format, in order to drag drop assets into Maya
			# TODO: Different drag options for shots/seqs: Maya Nuke Premiere etc
			if entity_type in ('Asset', 'Shot'):
				paths = 'qshot_drag|%s|%s||%s' % (entity_type, operation, paths)
				mimeData.setUrls([QtCore.QUrl.fromLocalFile(paths)])
			else:
				urls = [QtCore.QUrl.fromLocalFile(p['path']) for p in paths]
				mimeData.setUrls(urls)
			#    r"P:\fjordland\fjordland_alver\footage\q001.0_alvefilm2013\q001.0_s002.0\output_comp\v003\q001.0_s002.0_comp_v003.0325.png")])

			# create the drag
			drag = QtGui.QDrag(self)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)

			dropAction = drag.exec_(QtCore.Qt.CopyAction, QtCore.Qt.CopyAction)

		else:
			event.ignore()


	def _getDragPath(self, x):
		filepath = ''
		entity_type = x['entity_type']
		code = x['code']
		if entity_type=='Asset':
			filepath = x['path_ref']
			if not filepath:
				return
			if filepath and '/' not in filepath:
				# new/old style
				filepath = '{path_root}/{path_ref}'.format(**x)

		elif entity_type=='Assetfile':
			filepath = x['path']

		elif entity_type == 'Shot':
			scene_id = x['scene_id']
			if scene_id:
				from qshot.sql.model import Scene
				scene = Scene.find_one(Scene.id == scene_id)
				filepath = 'N:/footage/%s/anim/%s_anim.ma' \
			        % (scene.seqname, scene.code)

		return filepath

	def _getDragFiles(self, entity_type, slected):
		paths = []
		for x in slected:
			filepath = Path(_getDragPath(self, x))

			if not filepath:
				return
			if not Path(filepath).exists():
				#pos = self.mapToGlobal(self.cursor().pos())
				#self.showPopupMessage(
				#   "File '%s' could not be found" % filepath)
				return
			elif Path(filepath).size_bytes()==0:
				#self.showPopupMessage(
				#   "File '%s' is an empty placeholder that can't be loaded in Maya" % filepath)
				return

			entry = {
		        'entity_type': entity_type,
		        'path': unicode(filepath),
		        #'namespace': filepath
		    }
			if entity_type=='Asset':
				entry['namespace'] = x['code']
			if not filepath:
				entry['error'] = ('No master file has been registered in qShot '
			                      r'for %s `%s`' % (entity_type.lower(), code))
			paths.append(entry)
		return paths


	def _getDragImage(self, slected, indexAt):
		visualRect = self.visualRect(indexAt)
		if isinstance(self, QtGui.QTreeView) and self.header().isVisible():
			visualRect = QtCore.QRect(visualRect.x(),
		                              visualRect.y() + self.header().height(),
		                              visualRect.width(),
		                              visualRect.height())# + self.header().height())

		pixmap = QtGui.QPixmap.grabWidget(self, visualRect)

		#// paints a midget of icon2 onto icon1
		#icon2 = icon2.scaled(QSize(12,12),Qt::KeepAspectRatio, Qt::SmoothTransformation);
		if len(slected)>1:
			painter = QtGui.QPainter(pixmap)
			#painter.setCompositionMode(painter.CompositionMode_DestinationIn)
			#painter.fillRect(pixmap.rect(), QtGui.QColor(10, 110, 220, 200))
			r = pixmap.rect()
			painter.fillRect(pixmap.rect(), QtGui.QColor(110, 110, 110, 210))
			paintRect = QtCore.QRect(r.x(), r.y(), r.width()+30, r.height()+30)
			#painter.setcol
			painter.drawText(r,
		                     Qt.AlignLeft | Qt.AlignBottom, '%i files' % len(slected))
			#painter.fillRect(paintRect, QtGui.QColor(220, 220, 220, 223))
			painter.end()
		return pixmap


	def contextMenu(self, position):

		# -----------------------------------------------------
		def emit_signal(signal, *args):
			name = str(signal).split(' ')[2]
			try:
				self.__signal(u'emit %s(*%s)' % (name, args))
			except:
				self.__signal(u'emit %s(...)' % name)

			signal.emit(*args)
		# -----------------------------------------------------

		selected = self.getSelected()
		if not selected:
			return
		first = selected[0]

		if first.treeItemx.isGroupingRow:
			# Show default qGrid menu on grouping rows.
			# isGroupingRow is set by model on each TreeItem
			menu = self._setupViewContextMenu(self, '')

		elif first.columnConfig.cellContextMenu:
			# Clicked column has a custom contextmenu. This is set in the column config
			if QCONFIG.debug['reload_menu'] \
			   and first.columnConfig.__module__ == 'qshot.entities.task.page.task_cell':
				import qshot.entities.task.page.task_cell as cell
				import qshot.entities.task.page.task_menu as task_menu

				task_menu
				code = first.columnConfig.code
				show_task_history = False
				if code=='status':
					class_ = task_menu.TaskStatusMenu
				elif code=='usernames':
					class_ = task_menu.TaskUserMenu
				else:
					class_ = task_menu.TaskSummaryMenu
					show_task_history = True

				menu = class_(self, position, selected,
				              columnConfig = first.columnConfig,
				              show_task_history = show_task_history)
			else:
				class_ = first.columnConfig.cellContextMenu
				import qshot.entities.task.page.task_menu
				reload(qshot.entities.task.page.task_menu)
				menu = qshot.entities.task.page.task_menu.TaskSummaryMenu(self, position, selected,
				              columnConfig=first.columnConfig)

		elif self.classes.get('GridContextMenuX'):
			# Entity type has custom menu class. Note that this is overridden by
			# the cell specific option above (first.columnConfig.cellContextMenu)
			# TODO: clean this up a lot better later
			#if QCONFIG.debug['reload_menu']
			if QCONFIG.debug['reload_menu']:
				entity_type = first.sourcedata.get('entity_type')
				if entity_type=='Shot':
					import qshot.entities.shot.page.shot_menu as module
				elif entity_type=='Asset':
					import qshot.entities.asset.page.asset_menu as module
				elif entity_type=='Project':
					import qshot.entities.project.page.project_menu as module
				else:
					import qshot.gui.menus as module
				reload(module)
				menu = module.ViewContextMenu(self, position)
			else:
				menu = self.classes['GridContextMenuX'](self, position)

		if not position:
			globalPosition = QtGui.QCursor.pos()
		else:
			globalPosition = self.viewport().mapToGlobal(position)

		# signals (passed up to parent)
		self.emit_signal(self.showingContextMenu, menu)

##		# signalsexecuted from view
##		if hasattr(menu, 'sig_emitDoubleClicked'):
##			menu.sig_emitDoubleClicked.connect(self.onDoubleClicked)

		menu.exec_(globalPosition)