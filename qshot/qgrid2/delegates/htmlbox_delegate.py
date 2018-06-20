__all__ = ['HtmlBoxDelegate', 'TRANSPARENT']
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.config as QCONFIG

import qshot.config2.gui as confgui
import delegates_filmstrip
import delegates_filmstrip_load
ttime = delegates_filmstrip.ttime

import qshot.icons2 as _qicons
TRANSPARENT = _qicons.gui.windows7_maximize

class HtmlBoxDelegate(delegates_filmstrip_load.ThumbnailBaseClass):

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
	_transparentThumbnail = {
	    #'date': '2017-10-30 10:26:18',
	    #'fit': 'square',
	    #'imageHeight': 320,
	    #'origin': 'c:\\users\\randi\\appdata\\local\\temp\\screengrab_randi_2017-10-30_10.26.11.png',
	    # 'path': str(qicons.gui.transparent),
	    'path': r"C:\qvisten_pipeline\qshot-dev\icons\gui\nothing.png",
	    'sizes': [(320, 320)],
	    #'source': 'S:/pipeline/qshot_storage2/thumbnail_source/Asset/7494/screengrab_randi_2017-10-30_10.26.11.png',
	    #'source_date': '2017-10-30 10:26:14',
	    #'source_dimensions': (540, 555),
	    #'source_filesize': 359.92
	}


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
		self.thumbnailSizes = QCONFIG.THUMBNAIL_SIZES[:]
		self.thumbnailSizes.reverse()
		self.editable = False
		self._cachedColorsHtmlBox = None

		self._icons = {'status':      {None: TRANSPARENT, '':TRANSPARENT},
		               'project_type':{None: TRANSPARENT, '':TRANSPARENT},  # project specific
		               'technique':   {None: TRANSPARENT, '':TRANSPARENT},  # project specific
		               'transparent': TRANSPARENT,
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


	_TIMING = {
	    'calls': 0,
	    'total': 0,
	    'total+paint':0,
	    'paint': 0,
	    'print': False
	}
	def paint(self, painter, option, index):
		#item, colConfig, rowSourceData, filmstrip, thumbnail = _getData(self, index)
		itemX, colConfigX, rowDataX, cellDataX, filmstrip, thumbnail = delegates_filmstrip._getData(self, index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self._TIMING['calls'] += 1
		tm_total = ttime()

		self.paintBackground(painter, option, index, colConfigX)
		self._TIMING['total'] += ttime()-tm_total
		tm_paint = ttime()

		# do paint
		if not thumbnail:
			thumbnail = self._transparentThumbnail
		delegates_filmstrip._paintFilmStrip(self, painter, option, index,
	                                        itemX, colConfigX, rowDataX, cellDataX,
	                                        filmstrip, thumbnail)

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

		HOVER = (self.delegateConfig['hoverRows']\
		         and (option.state & QtGui.QStyle.State_MouseOver))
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
			args = {'master_icon':'', 'spacer':'',
			        'shot': rowdata['shot']['code'],
			        'step': rowdata['step'],
			        'name': rowdata['name']}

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
				                QtCore.QUrl('file:///'+TRANSPARENT),
				                TRANSPARENT.getQPixmap())
				args['master_icon'] = '<img src=file:///%s> '%icon
				args['spacer']      = '<img src="file:///%s" width=14> '%TRANSPARENT

			text = ('{master_icon}{shot} {step}{spacer}<br>'
			        '{spacer}{name}{spacer}').format(**args)

		else:
			text = (item.getDisplayValue('name', '') \
			        or item.getDisplayValue('code', '83ji2'))
		return text


	def _get_html__infoBox(self, img, item, doc):
		import delegates_scratch as scratch
		if QCONFIG.debug['reload_paint_thumbnail']:
			reload(scratch) # ok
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

		elif (entity_type==qshot.constants.GALLERY \
		      and self.parent().CONTROLLER.viewManager.currentViewType=='cardView'):
			addWidth = self.ADD_WIDTH_FUCKER

		if self.FISKEFEST:
			width = self.totalWidth + self.delegateConfig['cardWidth'] + self.ADD_WIDTH_FUCKER
			height = self.totalHeight + addHeight
			return QtCore.QSize(width, height)

		if self.imageWidth < 80:
			return QtCore.QSize(self.totalWidth-4 + addWidth,
			                    self.totalHeight - 24 + addHeight)

		try:
			if 'ExportMovieWindow' in self.parent().topLevelWidget()\
			    and self.parent().CONTROLLER.viewManager.currentViewType=='cardView':
				return QtCore.QSize(self.totalWidth+200, self.totalHeight + addHeight)
		except:
			pass

		return QtCore.QSize(self.totalWidth + addWidth,
		                    self.totalHeight + addHeight)


