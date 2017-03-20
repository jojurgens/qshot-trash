__all__ = ['FilmStripDelegate', 'ImageDelegate', 'HtmlBoxDelegate']

import time
ttime = time.time
from socket import gethostname
HOSTNAME = gethostname().lower()

import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as QCONFIG
import qshot.icons2 as qicons
from qshot.config_tasks import STATUSES
import qshot.loggers
import qshot._timing
import qshot.config2.gui as confgui
from delegates_base import BaseDelegate, GridDelegate
from delegates_base import TIMING as DELEGATE_TIMING

class _PixmapThread(QtCore.QThread):
	PENDING = []
	LOADED = {}
	loadedPixmap = QtCore.Signal(str, int, int, int)
	def __init__(self, parent):
		assert parent is not None
		super(_PixmapThread, self).__init__(parent)

	def run(self):
		while 1:
			if self.PENDING:
				try:
					pathTemplate, thumbSize, row, col = self.PENDING.pop(0)
				except:
					continue
				key = (pathTemplate, thumbSize)
				if key not in self.LOADED:
					if '%' in pathTemplate:
						path = pathTemplate % thumbSize
					else:
						path = pathTemplate

					"""
					QImageReader is a specialized class which gives you more control when
					reading images. For example, you can read an image into a specific size by
					calling setScaledSize(), and you can select a clip rect, effectively loading
					only parts of an image, by calling setClipRect(). Depending on the underlying
					support in the image format, this can save memory and speed up loading of
					images."""
##					imageReader = QtGui.QImageReader(path)
##					imageReader.setScaledSize(QtCore.QSize(320,240))
##					pixmap = imageReader.read()

					#print '     THREAD LOAD', Path(str(path)).name
					pixmap = QtGui.QImage(str(path).replace('\\','/').replace('jpeg','jpg'))
					# check what happens with disconnected drives!
					if (pixmap.width(),pixmap.height()) == (0,0):
						self.loadedPixmap.emit(None, 0, row, col)
						self.LOADED[key] = False
					else:
						self.loadedPixmap.emit(pathTemplate, thumbSize, row, col)
						if QCONFIG.THUMBNAIL_QIMAGE:
							#if '%' in pathTemplate:
							self.LOADED[key] = pixmap
							#else:
							#	self.LOADED[key] = pixmap
						else:
							if '%' in pathTemplate:
								self.LOADED[key] = pathTemplate % thumbSize
							else:
								self.LOADED[key] = pathTemplate

					time.sleep(0.005)
			else:
				try:
					time.sleep(0.1)
				except AttributeError as err:
					break # probably shutting down
				except Exception as err:
					print 'WHAT THE SHITFUCK', repr(err)


class _FilmStripMixin(BaseDelegate):
	def __init__(self, parent, *args, **kwargs):
		super(_FilmStripMixin, self).__init__(parent, *args, **kwargs)
		self._loadedPixmaps2 = {}
		if qshot.qt.PIXMAP_THREAD:
			self._pixmapThread = _PixmapThread(self)
			self._pixmapThread.loadedPixmap.connect(self._onPixmapLoaded)
			self._pixmapThread.start()
			self._loadedPixmaps = self._pixmapThread.LOADED
		else:
			self._loadedPixmaps = {}

		self._placeholderImage = QtImageClass(TEST_IMAGE2)

	# 02-07  - before crash
	if qshot.qt.PIXMAP_THREAD:
		def _onPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
			if '%' in pathTemplate:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
			else:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate

			#self.parent().model().layoutChanged.emit()
			#self.parent().repaint()

			def dooba(index):
				self.parent().model().layoutChanged.emit()
				#self.parent().repaint()
				#self.parent().model().dataChanged.emit(index, index)

			index = self.parent().model().index(row, column)

			# model.layoutChanged emits may be swallowed if Qt is busy processing
			# thumbnails, so keep banging the model
			dooba(index)
			if QtGui.QApplication.instance().mouseButtons() == Qt.LeftButton:
				QtCore.QTimer.singleShot(500, lambda: dooba(index))
				QtCore.QTimer.singleShot(1000, lambda: dooba(index))
			else:
				QtCore.QTimer.singleShot(250, lambda: dooba(index))
				QtCore.QTimer.singleShot(500, lambda: dooba(index))
				#QtCore.QTimer.singleShot(750, lambda: dooba(index))
				QtCore.QTimer.singleShot(1000, lambda: dooba(index))
				#QtCore.QTimer.singleShot(1250, lambda: dooba(index))
				QtCore.QTimer.singleShot(1500, lambda: dooba(index))
				QtCore.QTimer.singleShot(2000, lambda: dooba(index))
				QtCore.QTimer.singleShot(3000, lambda: dooba(index))
				QtCore.QTimer.singleShot(5000, lambda: dooba(index))


	"""
	new, crashy?
	if qshot.qt.PIXMAP_THREAD:
		def _onPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
			if '%' in pathTemplate:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
			else:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate
			print Path(pathTemplate).name
			#self.parent().model().layoutChanged.emit()
			#self.parent().repaint()

			def emitDataChanged(index):
				#self.parent().model().layoutChanged.emit()
				#self.parent().repaint()
				self.parent().model().dataChanged.emit(index, index)

			index = self.parent().model().index(row, column)

			# model.layoutChanged emits may be swallowed if Qt is busy processing
			# thumbnails, so keep banging the model
			emitDataChanged(index)
			QtCore.QTimer.singleShot(250, lambda: emitDataChanged(index))
			if QtGui.QApplication.instance().mouseButtons() == Qt.LeftButton:
				QtCore.QTimer.singleShot(500, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(1000, lambda: emitDataChanged(index))
			else:
				QtCore.QTimer.singleShot(250, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(500, lambda: emitDataChanged(index))
				#QtCore.QTimer.singleShot(750, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(1000, lambda: emitDataChanged(index))
				#QtCore.QTimer.singleShot(1250, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(1500, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(2000, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(3000, lambda: emitDataChanged(index))
				QtCore.QTimer.singleShot(5000, lambda: emitDataChanged(index))
	"""
	def _paintFilmStrip(self, painter, option, index):
		# used by boxView - not gridView
		_paintFilmStrip(self, painter, option, index)

	def _drawDebugTooltip(self, option, cell, **kwargs):
		# show a tooltip BELOW the cell
		rect = option.rect

		text = ('row/column: %i/%i'
		        '<br>F@red>x/F  F@brown>y/F  F@green>w/F  F@blue>h/F'
		        ' = F@red>%s/F  F@brown>%s/F  F@green>%s/F  F@blue>%s/F')\
		    % (kwargs['index'].row(), kwargs['index'].column(),
		       rect.x(), rect.y(), rect.width(), rect.height())
		text = text.replace('F@', '<font color=').replace('/F', '</font>')

##		if 'thumbnailWidth' in self._delegatesSharedConfig:
##			# listView only
##			text += '<br>thumbnailWidth/rowHeight): %i/%i' \
##				   % (self._delegatesSharedConfig['thumbnailWidth'],
##				   self.delegateConfig['minimumRowHeight'])

		r = option.rect
		text += '<table>'
		text += '<tr><td>option.rect:</td><td>%s</td></tr>' % '%s/%s %s/%s' % (r.x(),r.y(),r.width(),r.height())
		r = option.rect
		text += '<tr><td>image rect:</td><td>%s</td></tr>' % '%s/%s %s/%s' % (r.x(),r.y(),r.width(),r.height())

##		coords = option.rect.getCoords()
##		coords_widget = self.parent().mapToGlobal(
##		    QtCore.QPoint(coords[0]+rect.width()+10, coords[3]))

		if 'filmstrip' in kwargs:
			#'<br>mouseLocalX:{mouseLocalX}'
			#'<br>unitsPerFrame: {unitsPerFrame}'
			#  '<br>frames: {frames}'
			#  '<br>offset:{offset}<br>'
			# '<br>crop:{crop}<br>'

			kwargs.update(kwargs['filmstrip'])
			text += ('<tr><td>scaleFactor:</td><td>{scaleFactor}</td></tr>'
			         '<tr><td>final w/h:</td><td>  {rectWidth}/{imageHeight}</td></tr>'
			         '</table>'
			         ).format(**kwargs)
		else:
			mapToGlobal = option.rect
			text += ('<br>option.rect: %s').format(**kwargs)
			text += ('<br>mouseLocalX:{mouseLocalX}').format(**kwargs)


		mousePos = self.parent().mapToGlobal(self.parent().cursor().pos())
		cell.tooltip = text
		#QtGui.QToolTip.showText(QtCore.QPoint(1,2), text, self.parent())
		#self.parent().setToolTip(text)




class _FilmStripMixin_QT_5_crashy(_FilmStripMixin):

	if not qshot.qt.PIXMAP_THREAD:

		def __init__(self, parent, *args, **kwargs):
			super(_FilmStripMixin, self).__init__(parent, *args, **kwargs)
			self._placeholderImage = QtImageClass(TEST_IMAGE2)

	else:

		_emitDataChanged = QtCore.Signal(QtCore.QModelIndex)

		if qshot.QT_VERSION=='PyQt5':
			# awful attempt at fixing crash in  PyQt5 5.6/5.6.2 (Python 2.7.13 |Anaconda 4.3.0)
			# when model.dataChanged() is emitted.
			# Actually none of this works, so PIXMAP_THREAD is disabled in PyQt5 altogether.
			# This makes loading a lot slower, but so be it
			_emitLotsaSignals = False
			_emitDelayedSignal = 0.1
			qt5_emit = QtCore.Signal(QtCore.QModelIndex)
		else:
			_emitLotsaSignals = True
			_emitDelayedSignal = False

		def __init__(self, parent, *args, **kwargs):
			super(_FilmStripMixin, self).__init__(parent, *args, **kwargs)
			self._loadedPixmaps2 = {}
			if qshot.qt.PIXMAP_THREAD:
				self._pixmapThread = _PixmapThread(self)
				self._pixmapThread.loadedPixmap.connect(self._onPixmapLoaded)
				self._pixmapThread.start()
				self._loadedPixmaps = self._pixmapThread.LOADED
			else:
				self._loadedPixmaps = {}

			self._placeholderImage = QtImageClass(TEST_IMAGE2)

			if self._emitDelayedSignal:
				import qshot.qt.delayedSignalProxy as delay
				tm = time.time()
				def dataChanged(index):
					print round(time.time()-tm, 3),'delayed layoutChanged'
					self.parent().model().layoutChanged.emit()
					#print 'delayed dataChanged'
					#self.parent().model().dataChanged.emit(index, index, [Qt.DisplayRole])

				self._delayedSignalProxy = \
					delay.SignalProxy(signal = self._emitDataChanged,
					                  delay = self._emitDelayedSignal,
					                  slot = dataChanged)


		if _emitLotsaSignals:
			def emitDataChanged(self, index):
				##print '_emitLotsaSignals'
				##self.parent().model().layoutChanged.emit()
				##self.parent().repaint()
				if qshot.QT_VERSION.lower()=='pyqt5':
					self.parent().model().dataChanged.emit(index, index, [Qt.DisplayRole])
				else:
					self.parent().model().dataChanged.emit(index, index)

		def _onPixmapLoaded(self, pathTemplate, thumbOrigWidth, row, column):
			if '%' in pathTemplate:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = (pathTemplate % thumbOrigWidth)
			else:
				self._loadedPixmaps2[(pathTemplate, thumbOrigWidth)] = pathTemplate
			#print Path(pathTemplate).name

			index = self.parent().model().index(row, column)
			if self._emitDelayedSignal:
				self._emitDataChanged.emit(index)
			elif self._emitLotsaSignals:
				index = self.parent().model().index(row, column)

				# model.layoutChanged emits may be swallowed if Qt is busy processing
				# thumbnails, so keep banging the model
				emit = self.emitDataChanged
				emit(index)
				QtCore.QTimer.singleShot(250, lambda: emit(index))
				if QtGui.QApplication.instance().mouseButtons() == Qt.LeftButton:
					QtCore.QTimer.singleShot(500, lambda: emit(index))
					QtCore.QTimer.singleShot(1000, lambda: emit(index))
				else:
					QtCore.QTimer.singleShot(250, lambda: emit(index))
					QtCore.QTimer.singleShot(500, lambda: emit(index))
					#QtCore.QTimer.singleShot(750, lambda: emit(index))
					QtCore.QTimer.singleShot(1000, lambda: emit(index))
					#QtCore.QTimer.singleShot(1250, lambda: emit(index))
					QtCore.QTimer.singleShot(1500, lambda: emit(index))
					QtCore.QTimer.singleShot(2000, lambda: emit(index))
					QtCore.QTimer.singleShot(3000, lambda: emit(index))
					QtCore.QTimer.singleShot(5000, lambda: emit(index))
			else:
				self.qt5_emit.emit(index)



class FilmStripDelegate(_FilmStripMixin):
##	def __init__(self, parent, height=666, imageSize=64, sizes=None, **kwargs): # deprecated imageSize, sizes
##		super(FilmStripDelegate, self).__init__(parent, **kwargs)
##		BaseDelegate.__init__(self, parent, height=height, **kwargs)
##		_FilmStripMixin.__init__(self)
	_guiType = 'QStyledItemDelegate'

	def paint(self, painter, option, index):
		# todo 2016-12-31: getData called by _paintFilmStrip as well
		item, colConfig, rowSourceData, value = self.getCellDataX(index)

		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		fontColor, backgroundColor = \
		    self.getColors2019(painter, option, index, colConfig)
		painter.fillRect(option.rect, backgroundColor)

		# draw image etc
		#self._paintFilmStrip(painter, option, index)
		_paintFilmStrip(self, painter, option, index)
		self.drawGrid(painter, option, index,
		              drawTopGridLine=False, drawBottomLine=True)


##	def sizeHint(self, option, index):
##		data = index.internalPointer().itemData[index.column()]
##		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
##			return self.sizeHint_groupRow(option, index)
##		"""
##		# speedup fail
##		elif isinstance(data, dict):
##			class_ = data.pop('class')
##			args = data.copy()
##			args.pop('isGroupingRow')
##			data = class_(**args)
##			index.internalPointer().itemData[index.column()] = data
##		"""
##
##		if data._columnConfig.datatype=='icon':
##			pixmap = QtGui.QPixmap(data['value'])
##			return QtCore.QSize(pixmap.rect().width() + 5, pixmap.rect().height() + 5)
##		return QtCore.QSize(1, self.delegateConfig['minimumRowHeight'])

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable

	def createEditor(self, parent, option, index):
		# BaseDelegate's createEditor isn't called by PySide for some reason
		pass


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


# todo: this should be set permanently
# todotodo: reuse icon pixmaps
# is sizeHint called before paint. Gotta reuse sttuff
# hmm, store pixmap by row/col

thumbnail_sizes = [
    ( 64,  36),
    #( 96,  54),
    (128,  72),
    (320, 180),
    #(512, 288),
    (720, 405)]


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class HtmlBoxDelegate(_FilmStripMixin):
	FISKEFEST = False
	_DELEGATE_DRAW_GRID = False
	_guiType = 'QStyledItemDelegate'
	pixmaps = {}
	cellcolor = '3c3c3c'
	boxColors = {
	    'hex_42': '2a2a2a',
	    'hex_60': '3c3c3c',
	    'hex_68': '444444',
	    'bgcolor':'BGCOLOR="#%s"' % cellcolor
	}
	boxColors['bgcolor'] = ''

	htmlTemplate = '''
		<table border="0"><!-- padding=1 cellpadding=1 -->
		    <tr>
		        <td align=center valign=center %(bgcolor)s>
	                <img src="%(url)s" width=%(imageWidth)i height=%(imageHeight)i> <br>
		            %(text)s
		    </td></tr>
		</table>'''

	def __init__(self, parent, delegateConfig=None, imageWidth=200, imageHeight=None,
	             thumbnailRatio = None, **kwargs):
		super(HtmlBoxDelegate, self).__init__(parent,  **kwargs)
		self.delegateConfig = delegateConfig

		self.setDimensions(imageWidth)
		self.thumbnailSizes = thumbnail_sizes[:]
		self.thumbnailSizes.reverse()
		self.editable = False
		self._cachedColorsHtmlBox = None

		transparent = qicons.gui.transparent
		self._icons = {'status':      {None: transparent, '':transparent},
		               'project_type':{None: transparent, '':transparent},  # project specific
		               'technique':   {None: transparent, '':transparent},  # project specific
		               'transparent': transparent,
		               'black_1pix':  qicons.gui.black_1pix}


	def setDimensions(self, imageWidth):
		self.imageWidth = imageWidth
		self.imageHeight= int((imageWidth/self.delegateConfig['thumbnailRatio']))
		self.totalWidth = self.imageWidth + 4
		self.totalHeight = self.imageHeight + 20


	def getThumbnailSize(self, imageSize):
		for i, (width, height) in enumerate(self.thumbnailSizes):
			if imageSize>=width:
				if i != 0:
					return self.thumbnailSizes[i-1][0]
				else:
					return self.thumbnailSizes[i][0]
		return self.thumbnailSizes[-1][0]

	DOVCTIME = 0
	_TIMING = {
	    'calls': 0,
	    'total': 0,
	    'total+paint':0,
	    'paint': 0,
	    'print': False
	}

	def paint(self, painter, option, index):
		item, colConfig, rowSourceData, filmstrip, thumbnail = _getData(self, index)

		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self._TIMING['calls'] += 1
		tm_total = ttime()

##		imageColumnKey = [c.code for c in index.model().COLUMNS
##		                  if c['datatype'] in ('image','filmstrip')]
##		img = (item.getRowCellValue(imageColumnKey[0], eager=True)
##		       if imageColumnKey else None)
##
### oh no fuckbrain - downport to 2.6
####		if not img or img == 'deferred':
####			self.paintBackground(painter, option, index, cell, drawTopGridLine=True)
####			return
##		if not img or img == 'deferred':
##			img = ''
##		else:
##			img = img['thumbnail_path']
##		if '%' in img:
##			img = img % self.getThumbnailSize(self.imageWidth)

		self.paintBackground(painter, option, index, colConfig)

		self._TIMING['total'] += ttime()-tm_total
		tm_paint = ttime()

		# do paint
		_paintFilmStrip(self, painter, option, index)

		self._TIMING['total+paint'] += ttime()-tm_total
		self._TIMING['paint'] += ttime()-tm_paint

		if self._TIMING['print'] and self._TIMING['calls'] % 100 == 0:
			print 'PAINT:'
			print '        total', round(self._TIMING['total'], 3)
			print '        paint', round(self._TIMING['paint'], 3)
			print '  total+paint', round(self._TIMING['total+paint'], 3)


	def cachedHtmlColors(self, color=''):
		QColor, QBrush = QtGui.QColor, QtGui.QBrush
		gridColors = confgui.colors.grid
		rowColor = gridColors['rowLight'][0]
		colors = {'fontColor':              QColor(*gridColors['text'] ),
		          'boxBorder':              QColor(20,20,20),
		          'boxBorderHover':         QColor(20,20,20),
		          'boxBorderSelected':      QColor('lightblue'),
		          'boxBorderSelectedHover': QColor('lightblue'),

		          'rowLightRefactor':       QBrush(QColor(rowColor,rowColor,rowColor)),
		          'rowHover':               QBrush(QColor(rowColor+10,rowColor+10,rowColor+10)),
		          'rowSelected':            QBrush(QColor(rowColor+30,rowColor+30,rowColor+30)),
		          'rowSelected_hover':      QBrush(QColor(rowColor+35,rowColor+35,rowColor+35)),
		          }
		self._cachedColorsHtmlBox = colors
		return colors


	def paintBackground(self, painter, option, index, colConfig,
	                    drawTopGridLine=False, drawBottomLine=False,
	                    gridColor = None, hoverColor = None):

		if not self._cachedColorsHtmlBox or self.gridColors2016['colors_updated_by_gui']:
			self.cachedHtmlColors()
		COLORS = self._cachedColorsHtmlBox

		HOVER = self.delegateConfig['hoverRows']\
			and (option.state & QtGui.QStyle.State_MouseOver)
		SELECTED = option.state & QtGui.QStyle.State_Selected

		if SELECTED and self.delegateConfig['highlightSelectedRow']:
			backgroundColor = 'rowSelected'
			borderColor = 'boxBorderSelected'
			if HOVER:
				backgroundColor = 'rowSelected_hover'
				borderColor = 'boxBorderSelectedHover'
		elif HOVER:
			backgroundColor = 'rowHover'
			borderColor = 'boxBorderHover'
		else:
			backgroundColor = 'rowLightRefactor'
			borderColor = 'boxBorder'

		painter.setBrush(COLORS[backgroundColor])

		pen = QtGui.QPen(COLORS[borderColor])
		pen.setWidthF(0.5)
		painter.setPen(pen)
		painter.setRenderHints(QtGui.QPainter.Antialiasing, True)
		painter.drawRoundedRect(option.rect, 5.0, 5.0)

	def _getCardHtml(self, textWidth, rowSourceData, doc):
		if not doc:
			doc = QtGui.QTextDocument(self)

		import delegates_scratch as scratch
		html, data = scratch.getCardHtml(self, rowSourceData, doc)

		doc.setTextWidth(textWidth)
		return doc, html


	def _get_html__thumbBox_empty(self, item, doc):
		img = r"S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/gui/transparent.png"
		if img not in self.pixmaps:
			pixmap = QtGui.QPixmap(img)
			self.pixmaps[img] = [pixmap, 290]

		url = 'file:///'+img
		doc.addResource(QtGui.QTextDocument.ImageResource,
		                QtCore.QUrl(url), self.pixmaps[img][0])
		url = ('<img src="%s" width=%i>'  % (url, self.imageWidth-10))

		html = '''
	        <table border="0">
	            <tr>
	                <td align=center valign=center>%(url)s
	                <br>%(text)s</td>
	            </tr>
	        </table>''' % {'url': url,
		                   'text': self.getText(item, doc)}
		return html


	def getText(self, item, doc):
		rowdata = item.sourceData()

		if rowdata.get('entity_type')=='Version':
			args = {'master_icon':'', 'spacer':''}
			args['shot'], args['step'], args['name'] = \
			    rowdata['shot']['code'], rowdata['step'], rowdata['name']

			if rowdata['master']:
				if args['step']=='comp':
					icon = qicons.gui.checkbox_12_green
				elif args['step']=='light':
					icon = qicons.gui.checkbox_12_blue
				else:
					icon = qicons.gui.checkbox_12_grey

				pixmap = icon.getQPixmap()
				doc.addResource(QtGui.QTextDocument.ImageResource,
				                QtCore.QUrl('file:///'+icon), pixmap)

				doc.addResource(QtGui.QTextDocument.ImageResource,
				                QtCore.QUrl('file:///'+qicons.gui.transparent),
				                qicons.gui.transparent.getQPixmap())
				args['master_icon'] = '<img src=file:///%s> '%icon
				args['spacer']      = '<img src="file:///%s" width=14> '%qicons.gui.transparent

			text = ('{master_icon}{shot} {step}{spacer}<br>'
			        '{spacer}{name}{spacer}').format(**args)

		else:
			text = (item.getDisplayValue('name', '') \
			        or item.getDisplayValue('code', '83ji2'))
		return text


	def _get_html__infoBox(self, img, item, doc):
		import delegates_scratch as scratch
		if QCONFIG.debug['reload_paint_thumbnail']:
			reload(scratch)#
		return scratch.paint_info_fucker(self, img, item, doc)


	def _paintGroupRow(self, option, painter):
		doc = QtGui.QTextDocument(self)
		doc.setPlainText('x')
		doc.setTextWidth(option.rect.width())
		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		painter.save()
		painter.translate(option.rect.topLeft());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = doc.documentLayout()
		dl.draw(painter, ctx)
		painter.restore()


	ADD_WIDTH_FUCKER = 0
	def sizeHint(self, option, index):
		if not index.isValid():
			# New bug - seen this happening with the hacky first column while grouping
			print 'sizeHint: invalid index (maybe hackColumn)',index.row(),index.column(), ttime()
			return QtCore.QSize(-666, -666)
		item = index.internalPointer()
		if item.isGroupingRow:
			return QtCore.QSize(self.totalWidth-4, 4)

		addHeight, addWidth = 0, 0
		cardWidth = self.delegateConfig['cardWidth']

		projectname = item.itemRowSourceData.get('projectname', '')# fastgrid
		entity_type = item.itemRowSourceData.get('entity_type')# fastgrid

		if entity_type=='Version':
			# such an ugly hack, should move to totalHeight and then totally extract
			addHeight = 20
			addWidth=100
		elif entity_type==qshot.ASSETFILE \
		     and self.parent().CONTROLLER.viewManager.currentViewType=='cardView':
			addWidth = self.ADD_WIDTH_FUCKER
		elif entity_type == 'Sequence' \
		     and projectname in ('knutsen','solan2')\
		     and self.parent().CONTROLLER.viewManager.currentViewType=='cardView':
			minimumHeight = {'knutsen':170, 'solan2':115}
			if self.totalHeight < minimumHeight[projectname]:
				addHeight = minimumHeight[projectname] - self.totalHeight
		elif entity_type == 'Shot' \
		     and projectname in ('knutsen','solan2')\
		     and self.parent().CONTROLLER.viewManager.currentViewType=='cardView':
			minimumHeight = {'knutsen':190, 'solan2':142}
			if self.totalHeight < minimumHeight[projectname]:
				addHeight = minimumHeight[projectname] - self.totalHeight

		if self.FISKEFEST:
			width = self.totalWidth + self.delegateConfig['cardWidth'] + self.ADD_WIDTH_FUCKER
			height = self.totalHeight + addHeight
			return QtCore.QSize(width, height)

		if self.imageWidth < 80:
			return QtCore.QSize(self.totalWidth-4 + addWidth,
			                    self.totalHeight - 24 + addHeight)

		try:
			if  'ExportMovieWindow' in self.parent().topLevelWidget()\
			    and self.parent().CONTROLLER.viewManager.currentViewType=='cardView':
				return QtCore.QSize(self.totalWidth+200, self.totalHeight + addHeight)
		except:
			pass

		return QtCore.QSize(self.totalWidth + addWidth,
		                    self.totalHeight + addHeight)


class ImageDelegate(BaseDelegate):
	_transparent_png = qicons.gui.transparent

	def __init__(self, parent, height=666, imageSize=64, sizes=None, **kwargs):
		BaseDelegate.__init__(self, parent, **kwargs)
		self.imageSize = imageSize
		self.sizes = sizes
		self.HEIGHT = height
		self.width = 64
		self.height = height
		self.PIXMAPS = {}
	"""
		if BACKGROUND_IMAGE_LOAD:
			self.PICFUCK = QtGui.QPixmap(r"D:\sync\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\gui\transparent.png")

			self.pixThread = PixThread(self)
			self.pixThread.loadedImage.connect(
				lambda path, pixmap: self.onImageLoaded(path, pixmap))
			self.pixThread.start()
	if BACKGROUND_IMAGE_LOAD:
		def onImageLoaded(self, path, pixmap):
			#prinxt 'onImageLoaded', path, pixmap
			self.PIXMAPS[path] = pixmap
			self.parent().model().layoutChanged.emit()
			pass
	"""


	def setImageSize(self, size, width):
		self.imageSize = size
		self.columnWidth = width


	def paint(self, painter, option, index, pth=None):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)

		if not pth:
			pth = cellDataX['value'] or self._transparent_png

##		# alternate image to show when mouse is over row
##		if (cellDataX['value'] is self.underCursor['data']) and self.columnSingle['hoverImage']:
##			pth = colConfigX.hoverImage

		if colConfigX.datatype in ('icon', 'bool'):
			try:
				self._paintIcon(cellDataX['value'], option, painter)
			except:
				pass
		else:
			try:
				_paintImage(self, painter, option, index, cell, pth)
			except:
				pass

##	def _paintImage(self, painter, option, index, cell, pth=''):
##		# fastgrid----------------------------------------------------------------------
##		try:
##			_paintImage(self, painter, option, index, cell, pth)
##		except:
##			self.paintText(painter, option, index, cell, None, '#-21')
##		# /end fastgrid-----------------------------------------------------------------


	def _paintIcon(self, pixmap, option, painter):# 2.6.5 gridCheckBox
		if DELEGATE_TIMING:
			tm = time.time()
		if isinstance(pixmap, basestring):
			pixmap = QtGui.QPixmap(pixmap)

		# Aligned center
		##left = (option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x()
		##top  = (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y()

		# Aligned top/middle
		left = ((option.rect.width() - pixmap.width())
		        / 2 + option.rect.x() + self.columnSingle.get('offsetLeft', 3))
		top = option.rect.y() + self.columnSingle.get('offsetTop', 3)
		painter.drawPixmap(left, top, pixmap)
		if DELEGATE_TIMING:
			DELEGATE_TIMING['paintIcon'][1] += time.time()-tm
			DELEGATE_TIMING['paintIcon'][0] += 1


	def sizeHint(self, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		if colConfigX.datatype=='icon':
			pixmap = QtGui.QPixmap(cellDataX['value'])
			height = pixmap.rect().height() + 5
			if self.delegateConfig['maximumRowHeight'] \
			   and height > self.delegateConfig['maximumRowHeight']:
				height = self.delegateConfig['maximumRowHeight']
			return QtCore.QSize(pixmap.rect().width() + 5, height)
		return QtCore.QSize(1, self.delegateConfig['minimumRowHeight'])

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable



def __FILMSTRIP_FUNCTIONS(): pass


DRAW_FILMSTRIP_DATA = False

import qshot.scratch
SOLAN = False

___t           = qshot._timing.OPTIONS['filmstrip_timing']
if ___t:
	TIMING         = qshot._timing.TIMING_DELEGATES['filmstrip']
	_TIMING2       = qshot._timing.TIMING_DELEGATES['filmstrip2']
	TIMING_PIXMAPS = qshot._timing.TIMING_DELEGATES['filmstrip_pixmaps']

QIMAGE = QCONFIG.THUMBNAIL_QIMAGE
QtImageClass = [QtGui.QPixmap, QtGui.QImage][QIMAGE]

TCNF = qshot.config.qt_thumbnail_config()
if TCNF['testScaling']:
	TCNF['single'] = True

TEST_IMAGE = r"S:\pipeline\qshot_storage2\thumbnails\Note\8\thumbnail_320.jpg"
TEST_IMAGE2 = "S:\pipeline\qshot_storage2\placeholders\IndianHeadTestPattern16x9_redBorder_290.png"
TRANSPARENT = "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"
REPLACE_IMAGE = False
LOCAL_CACHE = False #if HOSTNAME in ('qlap01','knut'):


"""
Oh my GOD! The following line made Qt fail to display jpeg images globally:

TESTIMAGE = QtGui.QImage(TEST_IMAGE)

Took several hours to hunt down this bug. Don't try to create a QImage before QApplication
has been inited.
"""

def _useThreading(self):
	if not qshot.qt.PIXMAP_THREAD:
		return False
	if not TCNF['thread']:
		return False
	if TCNF['mouseDown'] \
	   and QtGui.QApplication.mouseButtons() == Qt.LeftButton:
		return True

##	co = len(self.parent().CONTROLLER.DATA)  > TCNF['threadMinimum']

	if TCNF['scrollWheel']:
		view = self.parent()
		if view._wheelEventHappened:
			when = ttime()-view._wheelEventHappened
			if when < 0.5 and len(view.CONTROLLER.DATA)>20:
				return True
			else:
				view._wheelEventHappened = None
	return False


if 1:

	def _getPixmap(self, index, path_template, thumbOrigWidth):
		if TCNF['testImage']:
			return  QtGui.QImage(TEST_IMAGE) # haaa haaa haaa - see above
##		if ___t:
##			tm = ttime()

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
			if QCONFIG.THUMBNAIL_PROXY \
			   and path_template and '%' in path_template:
				img = QtImageClass(path_template % 64)
			elif '%' in path_template:
				img = QtImageClass(path_template % thumbOrigWidth)
			else:
				img = QtImageClass(path_template) # os.path.exists(path_template)

##		if ___t:
##			TIMING_PIXMAPS['init_pixmap'] += ttime()-tm
		return img


	def __PAINT(): pass

	def _paintFilmStrip(self, painter, option, index,
		                rect=None,
		                entity_type='',
		                thumbnail=None,
		                filmstrip=None,
		                parentIsWidget=False,
		                showQuicktimeIcon=False):
		if entity_type:
			raise Exception('entity_type shouldnt be passed here')
		_times = {}
##		if ___t:
##			_times['total'] = ttime()
##			_times['tm_ix_in_dt'] = ttime()
##			TIMING['calls_paintFilmStrip'] += 1

		if parentIsWidget:
			VIEW_TYPE = None
			rowSourceData = {'entity_type': entity_type}
		else:
			item, colConfig, rowSourceData, filmstrip, thumbnail = _getData(self, index)

			VIEW_TYPE = self.parent().CONTROLLER.viewManager.currentViewType # ugly
			self.viewType = VIEW_TYPE

			"""
##			if ___t and _TIMING2:
##				_TIMING2['index>item>data'].append(ttime()-_times['tm_ix_in_dt'])
##		""else: # huh
##				VIEW_TYPE = None
##				entity_type = None" "
			"""

		is_filmstrip = filmstrip and filmstrip['path'] and self.isUnderCursor(index)
		is_thumbnail = thumbnail and not is_filmstrip

		#-----------------------------------------------------------------------
##		if ___t:
##			_times['tm_a'] = ttime()

		RECT = option.rect

		if SOLAN:
			RECT = QtCore.QRect(RECT.x()+10, RECT.y()+10,
				                RECT.width()-20, RECT.height()-20)

		if is_filmstrip:
##			# if TCNF['testScaling']:global TCNF['single'];TCNF['single'] = False;pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\_get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail)
			pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth = \
				_get_filmstrip_ShizeSHIT(self, RECT, filmstrip)

			if (pixmap, scaleFactor, thumbOrigHeight, thumbOrigWidth) == (None,None,None,None):
				is_filmstrip = False
				is_thumbnail = True

		elif is_thumbnail:
			pixmap, scaleFactor, thumbOrigWidth, thumbOrigHeight =\
				_get_thumbnail_ShizeSHIT(self, index, RECT, thumbnail)

##			if ___t:
##				TIMING['A'] += ttime() - _times['tm_a']
		else:
			pixmap = None
			return
		#-----------------------------------------------------------------------

##		if ___t:
##			_times['tm_b'] = ttime()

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

		try:
			origFactor  = float(thumbOrigWidth)/float(thumbOrigHeight)
			finalFactor = float(rectWidth)/float(imageHeight)
		except:
			# UGLY UGLY UGLY - none standard aspect ratios hack
			origFactor = finalFactor = 1

##		if ___t:
##			TIMING['B'] += ttime()-_times['tm_b']
##			_times['tm_scale'] = ttime()

##		if QIMAGE and isinstance(pixmap, QtGui.QPixmap):
##			raise Exception(pixmap = QtImageClass(TEST_IMAGE) # deprecate
		if not pixmap or REPLACE_IMAGE:
			pixmap = self._placeholderImage

		if pixmap.width()==0:
			# Image probably doesn't xist on disk
			pixmap = self._placeholderImage

		if TCNF['scale']:
			# scale the image to fit inside area
			pixmap = _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor,
				                  scaleFactor, thumbOrigWidth, rectWidth, imageHeight,
				                  thumbOrigHeight)
##		if ___t:
##			TIMING['scale'] += ttime()-_times['tm_scale']

		painter.save()

		x,y,w,h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
		if pixmap:
##			if ___t:
##				_times['tm_c'] = ttime()

			pixmap_width = pixmap.width()
##			if ___t:
##				TIMING['pixmap_width'] += ttime() - _times['tm_c']
##				_times['tm_c'] = ttime()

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

			# Comment from 2014:
			# I don't think offsetting with bordeX is correct; maybe image is squashed - fix later
			clipRect = QtCore.QRect(x + borderX1,# - int(offset/scaleFactor),
				                    y + borderY,
				                    w - borderX2, h)

			imageRect = QtCore.QRect(x + borderX1 + centerImageOffset,# - int(offset/scaleFactor),
				                     y + borderY,
				                     pixmap_width - borderX2,
				                     imageHeight)

			painter.setClipRect(clipRect)
##			if ___t:
##				TIMING['C'] += ttime() - _times['tm_c']
##				_times['tm_c'] = ttime()

##			if QIMAGE:
			painter.drawImage(imageRect, pixmap)
##			else: painter.drawPixmap(imageRect, pixmap)
##			if ___t:
##				TIMING['drawPixmap'] += ttime() - _times['tm_c']
##				_times['tm_c'] = ttime()

		##if TCNF['tooltip']:
		##	loc = locals().copy()
		##	del(loc['self'], loc['option'])
		##	self._drawDebugTooltip(option, **loc)
		##	del(loc)

		if is_filmstrip and DRAW_FILMSTRIP_DATA:
			_draw_filmstrip_data(self, painter, x, y, locals().copy())

		# temp inline hack - show overlay icon
		if rowSourceData.get('entity_type')==qshot.ASSETFILE and VIEW_TYPE=='boxView':
			_paintGalleryIcons(self, index, rowSourceData, painter, w, x, y, borderX1, borderY)

		if showQuicktimeIcon:
			_paintQuicktimeIcon(self, painter, w, x, y, borderX1, borderY)

		if VIEW_TYPE=='boxView' and _paintWhat(self, 'text', w):
			_thumbBox_paintText(self, painter, option, index,
				                imageHeight, borderX1, borderX2)
		elif VIEW_TYPE=='cardView':
			textWidth = clipRect.width() - imageRect.width() - 10
			doc, HTML = self._getCardHtml(textWidth, rowSourceData, doc=None)
			doc.setHtml(HTML)

			if clipRect:
				#cardRect = QtCore.QRect
				clipRect.setHeight(clipRect.height()-10)
				painter.setClipRect(clipRect)

			# position the QTextDocument
			painter.translate(QtCore.QPoint(x+rectWidth+10, y))

			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			doc.documentLayout().draw(painter, ctx)

##		"""if index:
##				if VIEW_TYPE=='boxView' \
##				   and rowSourceData.get('entity_type') == 'Shot'\
##				   and QCONFIG.NEW_STYLE_STATUSES:
##					if qshot.scratch.RELOAD_CURRENTSTEP_PAINT:
##						reload(qshot.scratch)
##					qshot.scratch.draw_progress_bar(painter,
##													item.get('status'),
##													66,
##													x, y, w, -1, RECT)"""
		painter.restore()

		if index:
			self.drawGrid(painter, option, index)

##		if ___t:
##			TIMING['C'] += ttime() - _times['tm_c']
##			TIMING['total'] += ttime() - _times['total']
##


	import qshot.sql.base as sql_base
	THUMBNAIL_TIMING = qshot._timing.MAIN_TIMING['FilmStripCell']
	def _getData(self, index):
		"""
		Get item and cell from index, and the thumbnail entry from the original
		sourcedata. If no thumbnail specified, or deferred load, return
		transparent.png"""
		tm = ttime()

		item = index.internalPointer()

		if item.rowObject.TOTALLY_FUCKING_REFACTOR:
			colConfigX = item.rowObject.DATA.columns[index.column()]
		elif item.rowObject.LAZY_TUPLES:
			colConfigX = item.rowObject.LAZY[index.column()][1]
		else:
			colConfigX = item.rowObject.LAZY[index.column()]['columnConfig']

		if THUMBNAIL_TIMING:
			tm = time.time()
			THUMBNAIL_TIMING['count'] += 1
			THUMBNAIL_TIMING['calls'] += 1

		rowSourceData = item.rowObject._rowSourceData
		extractThumbnail = False
		if 'thumbnail' in rowSourceData:
			# Qshot hack
			thumbnailData = rowSourceData['thumbnail']
		else:
			thumbnailData = rowSourceData['_thumbnail']
			extractThumbnail = True

		if not thumbnailData:
			return (item, colConfigX, rowSourceData, None, None)
		elif extractThumbnail:
			if THUMBNAIL_TIMING:
				tmx = time.time()
			thumbnailData = sql_base.extract_thumbnail(thumbnailData, force=True)

			if THUMBNAIL_TIMING:
				THUMBNAIL_TIMING['extract'] += time.time()-tmx

		#self.friendly_sort_hack()

		if THUMBNAIL_TIMING:
			THUMBNAIL_TIMING['all'] += time.time()-tm
			##if THUMBNAIL_TIMING['count'] % 1000 == 0:
			##	print 'THUMB CALLS:  ',round(THUMBNAIL_TIMING['calls'], 3)
			##	print 'THUMB EXTRACT:',round(THUMBNAIL_TIMING['extract'], 3)
			##	print 'THUMB ALL:    ',round(THUMBNAIL_TIMING['all'], 3)
			##	print
			##	THUMBNAIL_TIMING['count'] = 0
		self._cellTime = time.time()-tm

##		if not thumbnailData:
##			return (item, colConfigX, rowSourceData, {}, {})
##		else:
		return (item, colConfigX, rowSourceData,
	            thumbnailData['filmstrip'], thumbnailData['thumbnail'])

##	else:
##		# old style, using Cell.setData
##		def _getData(self, index):
##			"""
##			Get item and cell from index, and the thumbnail entry from the original
##			sourcedata. If no thumbnail specified, or deferred load, return
##			transparent.png"""
##			tm = ttime()
##			if not index.isValid():
##				return None, None, None,None,None
##			item = index.internalPointer()
##			cell = item.getRowCell('thumbnail', eager=True,
##				                   caller='filmstrip._getData.')
##			rowSourceData = cell._rowSourceData
##
##			if cell.value == 'deferred':
##				# todo: this should all have been handled by cell data class, but screw that
##				cell.setCellData()
##
##			if not cell.value or cell.value=='deferred':
##				filmstrip = {}
##				thumbnail = cell.placeHolderThumbnail()
##			else:
##				filmstrip = cell.value.get('filmstrip', {})
##				thumbnail = cell.value.get('thumbnail', {})
##
##	##		if _TIMING2:
##	##			_TIMING2['index>item>data2'].append(ttime()-tm)
##			return item, cell, rowSourceData, filmstrip, thumbnail



	def _scalePixmap(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor, scaleFactor,
		             thumbOrigWidth, rectWidth, imageHeight, thumbOrigHeight):

		if is_thumbnail and int(origFactor) != int(finalFactor):
			if TCNF['single']:
##				if ___t:
##					tm = ttime()
				pixmap = pixmap.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
								       *TCNF['quality'])
##				if ___t:
##					TIMING_PIXMAPS['scale_1'] += ttime()-tm
			else:
##				if ___t:
##					tm = ttime()
				pixmap = pixmap.scaled(thumbOrigWidth*12, imageHeight*2)\
					.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
							*TCNF['quality'])
##				if ___t:
##					TIMING_PIXMAPS['scale_2'] += ttime()-tm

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
##			if ___t:
##				tm = ttime()

			pixmap = pixmap.scaled(scaledImageWidth, scaledImageHeight,
						           *TCNF['quality'])
##			if ___t:
##				TIMING_PIXMAPS['scale_1'] += ttime()-tm
		else:
			# First scale up image to twice the desired size, then scale it down to target size
			# This gives better quality, but is slower
##			if ___t:
##				tm = ttime()
			pixmap = pixmap.scaled(scaledImageWidth*2, scaledImageHeight*2)\
				.scaled(scaledImageWidth, scaledImageHeight,
						*TCNF['quality'])
##			if ___t:
##				TIMING_PIXMAPS['scale_2'] += ttime()-tm
		return pixmap


# SPEED TEST
##	def _scalePixmap__SPEEDTEST(pixmap, thumbnail, is_thumbnail, origFactor, finalFactor, scaleFactor,
##		                        thumbOrigWidth, rectWidth, imageHeight, thumbOrigHeight):
##
##		if is_thumbnail and int(origFactor) != int(finalFactor):
##
##			tm = ttime()
##			pixmap = pixmap.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
##						           *TCNF['quality'])
##			TIMING_PIXMAPS['scale_1'] += ttime()-tm
##
##			tm = ttime()
##			pixmap = pixmap.scaled(thumbOrigWidth*2, imageHeight*2)\
##				.scaled(int(thumbOrigWidth/scaleFactor), imageHeight,
##						*TCNF['quality'])
##			TIMING_PIXMAPS['scale_2'] += ttime()-tm
##
##		elif thumbnail:
##			# prinxts QPixmap::scaled: Pixmap is a null pixmap if file missing
##			scaledImageWidth, scaledImageHeight = rectWidth, imageHeight
##			if thumbOrigWidth and thumbOrigWidth == thumbOrigHeight:
##				# square thumb
##				scaledImageWidth = scaledImageHeight
##
##			tm = ttime()
##			pixmap = pixmap.scaled(scaledImageWidth, scaledImageHeight,
##						           *TCNF['quality'])
##			TIMING_PIXMAPS['scale_1'] += ttime()-tm
##
##
##			tm = ttime()
##			pixmap = pixmap.scaled(scaledImageWidth*2, scaledImageHeight*2)\
##				.scaled(scaledImageWidth, scaledImageHeight,
##						*TCNF['quality'])
##			TIMING_PIXMAPS['scale_2'] += ttime()-tm
##		return pixmap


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
##		if ___t:
##			tm = ttime()
		try:
			thumbOrigWidth, thumbOrigHeight = _getSizeFromThumbnailEntity(self, RECT, thumbnail)
		except:
			thumbOrigWidth, thumbOrigHeight = _getSizeFromThumbnailEntity(self, RECT, thumbnail)

		# end of thumbnail size getting
		thumbnail_path = thumbnail['path']
		if LOCAL_CACHE:
			thumbnail_path = thumbnail_path.replace('S:/pipeline/qshot_storage',
						                            'C:/qvisten_pipeline/qshot_storage')

		if thumbnail_path:
			pixmap = _getPixmap(self, index, thumbnail_path, thumbOrigWidth)

##			if ___t:
##				TIMING['get_thumbnail_size'] += ttime() - tm
##				tm = ttime()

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

##		if ___t:
##			TIMING['get_thumbnail_size'] += ttime() - tm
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

		if RECT.width() > thumbnail['sizes'][-1]:
			if isinstance(thumbnail['sizes'][-1], int):
				thumbOrigWidth = thumbnail['sizes'][-1]
				thumbOrigHeight = None
			else:
				thumbOrigWidth, thumbOrigHeight = thumbnail['sizes'][-1]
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
			if _paintWhat(self, 'boxBorder', rectWidth):
				borderX1,borderX2,borderY = 5,5,5
			else:
				borderX1,borderX2,borderY = 0,0,0
		elif VIEW_TYPE=='cardView':
			borderX1,borderX2,borderY = 5,0,6
		else:
			borderX1,borderX2,borderY  = 0,0,0
		return borderX2, borderY, borderX1

	def _paintGalleryIcons(self, index, data, painter, w, x, y, borderX1, borderY):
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
			for x in text.split('\n'):
				length = fontMetrics.width(x)
				if length > lineLength:
					lineLength = length

			textRect = QtCore.QRect(leftPos, y,
			                        lineLength + 12,
			                        fontMetrics.height() * lineCount + 12)

			painter.fillRect(textRect, QtGui.QColor(0, 0, 0, 80))

			fontColor = QtGui.QColor('white')
			painter.setPen(fontColor.toRgb())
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


	def _draw_filmstrip_data(self, painter, x, y, kw):
		font = QtGui.QFont('courier')
		fontColor = QtGui.QColor('yellow')
		painter.setFont(font)
		painter.setPen(fontColor.toRgb())

		def line(title, text):
			return (title + ':').rjust(23) + ' ' + str(text)

		debug_text = [
			line('thumbOrig', '%sx%s' % (kw['thumbOrigWidth'], kw['thumbOrigHeight'])),
			line('imageHeight', int(kw['imageHeight'])),
			## line('crop', '%ix%i %ix%i'%kw['crop']),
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


	def _thumbBox_paintText(self, painter, option, index, imageHeight, borderX1, borderX2):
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
		if item.itemRowSourceData.get('entity_type') == 'ProjectFile':
			text = item.getRowCellValue('name')
		else:
			text = item.getRowCellValue('code')
		# fastgrid: Removed Rulletrappen hack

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


"""
_paintFilmStrip timing
	ITERS = 1000
	tm = ttime()
	for i in range(ITERS):
			x = index.internalPointer().itemData[index.column()]
			#index.model().data(index, Qt.DisplayRole)
	print round(ttime()-tm, 3), 'index.internalPointer().itemData[index.column()]'
	# 0.051

	tm = ttime()
	for i in range(ITERS):
		self.getData(index, True)
	print round(ttime()-tm, 3), 'self.getData()'

	tm = ttime()
	for i in range(ITERS):
		index.model().data(index, Qt.DisplayRole)
	print round(ttime()-tm, 3), 'index.model().data(index, Qt.DisplayRole)'

	tm = ttime()
	for i in range(ITERS):
		index.column()
	print round(ttime()-tm, 3), 'index.column()'

	tm = ttime()
	for i in range(ITERS):
		self.getData(index, False)
	print round(ttime()-tm, 3), 'self.getData()'

	tm = ttime()
	for i in range(ITERS):
			self.getData(index, True)
	print round(ttime()-tm, 3), 'self.getData()'

	0.001 index.internalPointer().itemData[index.column()]
	0.001 self.getData()
	0.008 index.model().data(index, Qt.DisplayRole)
	0.0 index.column()
	0.016 self.getData() # all
	0.001 self.getData()
"""
