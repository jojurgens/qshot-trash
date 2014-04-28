#!/usr/bin/python
# -*- coding: utf-8-*-
'''
http://www.qtcentre.org/threads/16364-row-height-with-QTreeView-and-delegates

I'm not sure if there is a better way of doing this, but your
MyDelegate::sizeHint() will be leaking memory if you do not delete the editor
after calling its sizeHint(). Usually view takes this responsibility but you
are not returning the editor to the view.
'''
from qshot.qgrid._import_modules import *
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.color import Color2
import qshot.qt.icons as qicons
import qshot.qgrid.editors
from qshot.qgrid.delegates_base import BaseDelegate, GridDelegate
RELOAD_THUMB = False#'jj' in __file__

class HtmlDelegate(BaseDelegate):
	'''Handles drawing html *and* word wrapped plain text'''
	_minimumWrapHeight = 28
	def paintText(self, painter, option, index, fontColor, data, text):
		rect = option.rect
		width, height = rect.width(), rect.height()
		if hasattr(self, 'textDocument_class'):
			self._doc = self.textDocument_class()
		else:
			self._doc = QtGui.QTextDocument() # resuse?QTextDocument WrapAtWordBoundaryOrAnywhere
			#QtGui.QTextDocument.setDefaultTextOption(QtGui.QTextOption. )
			#self._doc.setWordWrapMode(Qt.QTextOption.WrapAtWordBoundaryOrAnywhere)

		self._doc.setDefaultFont(option.font)
		option.displayAlignment = Qt.AlignTop

		if not self.columnConfig['wordwrap']:
			self._doc.setTextWidth(999)
		elif height < self._minimumWrapHeight:
			#text = text.split('\n')[0].split('<br>')[0]
			self._doc.setTextWidth(999)
		else:
			self._doc.setTextWidth(width)

		if self.column['html']:
			self._doc.setHtml(text)
		else:
			self._doc.setPlainText(text)

		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
		painter.save()
		painter.setPen(fontColor.toRgb()) # does this work?
		painter.translate(option.rect.topLeft())#, option.rect.top());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = self._doc.documentLayout()
		self._doc.documentLayout().draw(painter, ctx)

		painter.restore()

	def createEditor(self, parent, option, index):
		if not self.editable:
			return
##		if self._height < self._minimumWrapHeight:
##			self._editor = QtGui.QPlainTextDocumentLayout(parent)
##			self._editorType = 'QtGui.QLineEdit'
##		else:
		self._editor = QtGui.QPlainTextEdit(parent)
		self._editor.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		self._editor.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._editor.setCenterOnScroll(True)
		self._editor.selectAll()
		self._editorType = 'QPlainTextEdit'


		return self._editor

	def setEditorData(self, editor, index):
		value = index.model().data(index, QtCore.Qt.EditRole)

		if value is None:
			value = ''

		if self._editorType == 'QPlainTextEdit':
			editor.setPlainText(value)
		else:
			editor.setText(value)

		#cursor = QtGui.QTextCursor(self._editor)
		cursor = self._editor.textCursor()
		editor.selectAll()
		#cursor.movePosition(QtGui.QTextCursor.Start);
		#cursor.movePosition(QtGui.QTextCursor.EndOfLine, QtGui.QTextCursor.KeepAnchor);
##		pos = cursor.position()
		#cursor.setPosition(1);
##		cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor);
##		editor.selectAll()
##		cursor.setPosition(0);
##		self.setTextCursor(cursor);
##		print 'len(value)',len(value)
##		editor.selectAll()
##		cursor.setPosition(0)
##		cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class SpinBoxDelegate(BaseDelegate):
	def __init__(self, parent,  minimum=-999999999, maximum=999999999,
		         noButtons=True, prefix='', suffix='', **kwargs):
		BaseDelegate.__init__(self, parent, **kwargs)

		self.noButtons = noButtons
		self.minimum = minimum
		self.maximum = maximum
		self.prefix = prefix
		self.suffix = suffix
		self.editable = kwargs['editable']

	def createEditor(self, parent, option, index):
		if not self.editable:
			return
		if index.internalPointer().isGroupingRow:
			return

		self.editor = QtGui.QSpinBox(parent)
		self.editor.setCursor(QtCore.Qt.SizeVerCursor)

		def _setCommonEditorConfig(editor, horizontalAlign): # what the hell
			editor.setAlignment(horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)
			font = QtGui.QFont()
			font.setFamily("Segoe UI")
			font.setPointSize(8)
			editor.setFont(font)

		_setCommonEditorConfig(self.editor, QtCore.Qt.AlignRight)

		self.editor.setMinimum(self.minimum)
		self.editor.setMaximum(self.maximum)

		if self.prefix:
			self.editor.setSuffix(self.prefix)
		if self.prefix:
			self.editor.setSuffix(self.suffix)

		if self.noButtons:
			self.editor.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		return self.editor

	def setEditorData(self, spinBox, index):
		value = index.model().data(index, QtCore.Qt.EditRole)
		if value is None:
			value = -1
		spinBox.setValue(value)

	def setModelData(self, spinBox, model, index):
		spinBox.interpretText()
		value = spinBox.value()
		model.setData(index, value, QtCore.Qt.EditRole)

	def updateEditorGeometry(self, editor, option, index):
		editor.setGeometry(option.rect)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class DateDelegate(BaseDelegate):
	#editor = qshot.qgrid.camelot_editors.DateEditor
	def createEditor(self, parent, option, index):
		"""
		:param option: use an option with version 5 to indicate the widget
		will be put onto a form
		"""
		if index.internalPointer().isGroupingRow:
			return

		import qshot.qgrid.camelot_editors
		reload(qshot.qgrid.camelot_editors)

		self.eeditor = qshot.qgrid.camelot_editors.DateEditor(parent)

##		horizontalAlign = QtCore.Qt.AlignLeft
##		if self.columnConfig['datatype'] in ('float', 'int') \
##		   or self.columnConfig.get('align')=='right':
##			horizontalAlign = QtCore.Qt.AlignRight
##
##		self.eeditor.setAlignment(horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)
##
##		font = QtGui.QFont()
##		font.setFamily("Segoe UI")
##		font.setPointSize(9)
##		self.eeditor.setFont(font)
##
##		#self.eeditor.setAutoFillBackground(True) # ?
##
##		#assert self.eeditor != None
##		#assert isinstance(self.eeditor, (QtGui.QWidget,))
##		# jj removed
##		#if getattr(option, 'version')option.version != 5:
##		#	self.eeditor.setAutoFillBackground(True)
		self.eeditor.editingFinished.connect(self.commitAndCloseEditor) # camelot specific. do we need this?
		return self.eeditor

	def setModelData(self, editor, model, index):
		value = editor.get_value()
		model.setData(index, value, QtCore.Qt.EditRole)



class _FilmStripMixin(object):

	def _paintFilmStrip(self, painter, option, index):

		import qshot.qgrid.scratch as scratch
		if RELOAD_THUMB:
			reload(scratch)
		scratch._paintFilmStrip(self, painter, option, index)
##		FILMSTRIP = True
##		rect = option.rect
##		if 'filmstrip_path' in data:
##			# CLEAN UP - HtmlBox jadda jadda
##			filmstrip = data['filmstrip']
##		else:
##			filmstrip = data.value['filmstrip']
##
##		if not filmstrip['path']:
##			return
##
##		frameWidth = 320#filmstrip['sizes'][320]#[option.rect.width()>320]
##		pixmap = QtGui.QPixmap(filmstrip['path']%frameWidth)
##
##		if 'imageWidth' not in filmstrip:
##			filmstrip['imageWidth'] = pixmap.width()
##			filmstrip['imageHeight'] = pixmap.height()
##
##		if filmstrip['imageWidth']==0:
##			# file probably missing
##			return
##
##		unitsPerFrame = frameWidth / filmstrip['frames']#12#config['unitsPerFrame'].value()# / scaleFactor
##		scaleFactor = float(filmstrip['imageHeight']) / float(option.rect.height())
##
##		if not mouseLocalX:
##			mouseLocalX = option.widget.mapFromGlobal(QtGui.QCursor.pos()).x()
##			mouseLocalX -= option.rect.x()
##
##		mouseLocalX_scaled = mouseLocalX * scaleFactor
##		if mouseLocalX_scaled == 0:
##			mouseLocalX_scaled = 1
##
##		offset = int(frameWidth * int(mouseLocalX_scaled / unitsPerFrame))
##		#rectWidth = frameWidth / scaleFactor
##
##		# hacky: just make sure we dont move past the width of image
##		if offset > filmstrip['imageWidth']-frameWidth:
##			offset = filmstrip['imageWidth'] - frameWidth
##		if offset < 0:
##			offset = 0
##
##		crop = (offset, 0, frameWidth, filmstrip['imageHeight'])
##		pixmap = pixmap.copy(*crop)
##
##		#finalImageWidth =
##		borderX1,borderX2,borderY  = 0,0,0
##		if isHtmlBox:
##			borderX1,borderX2,borderY = 7,7,6
##
##		rectWidth = option.rect.width() - borderX1#-borderX2
##
##		if isHtmlBox:
##			imageHeight = rectWidth / self.thumbnailRatio
##		else:
##			imageHeight = filmstrip['imageHeight'] / scaleFactor
##
##		#,imageHeight,scale = filmstrip['imageWidth'], filmstrip['imageHeight'], scaleFactor
##		pixmap = pixmap.scaled(rectWidth*2, imageHeight*2).scaled(rectWidth, imageHeight,
##		                                                           Qt.IgnoreAspectRatio,
##		                                                           Qt.SmoothTransformation)
##
##		painter.save()
##
##		clipRect = QtCore.QRect(option.rect.left() + borderX1,# - int(offset/scaleFactor),
##		                        option.rect.top() + borderY,
##		                        option.rect.width() - borderX2,
##		                        imageHeight)
##		imageRect = QtCore.QRect(option.rect.left() + borderX1,# - int(offset/scaleFactor),
##		                         option.rect.top() + borderY,
##		                         pixmap.width() - borderX2,
##		                         imageHeight)
##
##		painter.setClipRect(clipRect)
##		painter.drawPixmap(imageRect, pixmap)
##		painter.restore()
##
##		if isHtmlBox:
##			import qshot.qgrid.scratch as scratch
##			if 'jj' in __file__:
##				reload(scratch)
##			scratch.thumbBox_paintText(self, painter, option, index, data,
##			                           imageHeight, borderX1, borderX2)
##
##		else:
##			self.drawGrid(painter, option, index)
##
####		if self.isUnderCursor(index) and 'jj' in __file__:
####			loc = locals().copy()
####			loc.pop('self')
####			self._drawDebugTooltip(**loc)


	def _drawDebugTooltip2(self, option, **kwargs):
		import qshot.qgrid.scratch as scratch
		if RELOAD_THUMB:
			reload(scratch)
		scratch._drawDebugTooltip2(self, option, **kwargs)

	def _drawDebugTooltip(self, option, **kwargs):
		# show a tooltip BELOW the cell
		rect = option.rect

		text = ('row/column: %i/%i'
		        '<br>F@red>x/F  F@orange>y/F  F@lightGreen>w/F  F@lightBlue>h/F'
		        ' = F@red>%s/F  F@orange>%s/F  F@lightGreen>%s/F  F@lightBlue>%s/F')\
		    % (kwargs['index'].row(), kwargs['index'].column(),
		       rect.x(), rect.y(), rect.width(), rect.height())
		text = text.replace('F@', '<font color=').replace('/F', '</font>')

		if 'thumbnailWidth' in self._delegatesSharedConfig:
			# listView only
			text += '<br>thumbnailWidth/rowHeight): %i/%i' \
				   % (self._delegatesSharedConfig['thumbnailWidth'],
				   self._delegatesSharedConfig['rowHeight'])

		r = option.rect
		text += '<br><font color=orange>option.rect: %s</font>' % '%s/%s %s/%s' % (r.x(),r.y(),r.width(),r.height())
		r = option.rect
		text += '<br><font color=lightBlue>image rect: %s</font>' % '%s/%s %s/%s' % (r.x(),r.y(),r.width(),r.height())

		coords = option.rect.getCoords()
		coords_widget = option.widget.mapToGlobal(
		    QtCore.QPoint(coords[0]+rect.width()+10, coords[3]))

		if self.isUnderCursor(kwargs['index']):
			self
		if 'filmstrip' in kwargs:
			kwargs.update(kwargs['filmstrip'])
			text += ('<br>unitsPerFrame: {unitsPerFrame}'
				     '<br>scaleFactor:{scaleFactor}'
				     '<br>mouseLocalX:{mouseLocalX}'
				     '<br>frames: {frames}'
				     '<br>offset:{offset}<br>'
				     '<br>crop:{crop}<br>'
			         '<br>final w/h : {rectWidth}/{imageHeight}'
				     ).format(**kwargs)
		else:
			mapToGlobal = option.rect
			text += ('<br>option.rect: %s').format(**kwargs)
			text += ('<br>mouseLocalX:{mouseLocalX}').format(**kwargs)


		#QtGui.QToolTip.showText(coords_widget, text, option.widget)
		QtGui.QToolTip.showText(QtCore.QPoint(10,10), text, option.widget)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

# icons are non-resizable images. Just draw it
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


class HtmlBoxDelegate(BaseDelegate, _FilmStripMixin):
	FISKEFEST = False
	pixmaps = {}
	cellcolor = '3c3c3c'
	boxColors = {
        'hex_42': '2a2a2a',
        'hex_60': '3c3c3c',
        'hex_68': '444444',
        'bgcolor': 'BGCOLOR="#%s"' % cellcolor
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

	def __init__(self, parent=None, imageWidth=200, imageHeight=None,
	             thumbnailRatio = None, **kwargs):
		super(HtmlBoxDelegate, self).__init__(parent,  **kwargs)

		self.thumbnailRatio = thumbnailRatio or 1.7777777777777 # 16:9
		self.setDimensions(imageWidth)
		self.thumbnailSizes = thumbnail_sizes[:]
		self.thumbnailSizes.reverse()
		self.editable = False

		self.gridXConfig['showColumnBorders'] = True

		transparent = qicons.gui.transparent
		self._icons = {'status':{None: transparent, '':transparent},
		               'project_type':{None: transparent, '':transparent},  # project specific
		               'technique':{None: transparent, '':transparent},    # project specific
		               'transparent': transparent,
		               'grey': qicons.gui.grey128}


	def setDimensions(self, imageWidth):
		self.imageWidth = imageWidth

		self.imageHeight= int((imageWidth/self.thumbnailRatio))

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


	def paint(self, painter, option, index):
		model = index.model()
		item = index.internalPointer()

		if item.isGroupingRow:
			self._paintGroupRow(option, painter)
			return

		#rect = QtCore.QRect(rect.left(), rect.top(), 111, 88)
		sourcedata = item.cell(index)._rowSourceData

		imageColumns = [c for c in model.COLUMNS if c['datatype'] in ('image','filmstrip')]
		doc = QtGui.QTextDocument(self)

		img = item.get(imageColumns[0]['name'])['value'] or ''
		if isinstance(img, dict):
			img = img['thumbnail_path']
		if '%' in img:
			img = img % self.getThumbnailSize(self.imageWidth)

##		def paintBackground():
##			data = data or index.internalPointer().itemData[index.column()]
##			fontColor, backgroundColor = self.getColors(painter, option, index, data,
##				                                        alternatingRowColors)
##			painter.fillRect(option.rect, backgroundColor)
##			self.drawGrid(painter, option, index, drawTopGridLine)
##			if self.gridXConfig['gradiated']:
##				self.drawGradient(painter, option, index)

		self.paintBackground(painter, option, index, drawTopGridLine=True,
		                     alternatingRowColors=False, hover=False)

		if imageColumns:
			if img and img not in self.pixmaps:
				pixmap = QtGui.QPixmap(img)
				self.pixmaps[img] = [pixmap, pixmap.width()]

##			if self.FISKEFEST:
##				html = self._get_html__infoBox(img, item, doc)
##			else:
##			if sourcedata['entity_type'] not in ('Shot','Version','Task'):
##				import qshot.qgrid.scratch as scratch
##				if 'jj' in __file__:
##					reload(scratch)
##				scratch.doOldStyleThing(**locals())

			if not img or img == 'Loading...': # decrepate Loading...
				html = self._get_html__thumbBox_empty(item, doc)
				return
			else:
				#sourcedata = self.UGLY_FILMSTRIP_HACK(index, item, imageColumns)
				#if sourcedata:
				self._paintFilmStrip(painter, option, index)

##				if self.isUnderCursor(index):
##					if 'jj' in __file__:
##						sourcedata = self.UGLY_FILMSTRIP_HACK(index, item, imageColumns)
##						if sourcedata:
##							self._paintFilmStrip(painter, option, index, sourcedata, isHtmlBox=True)
##						return
##					else:
##						# dear me, this is so full of old dirt
##						try:
##							sourcedata = self.UGLY_FILMSTRIP_HACK(index, item, imageColumns)
##							if sourcedata:
##								self._paintFilmStrip(painter, option, index, sourcedata, isHtmlBox=True)
##							return
##						except Exception as err:
##							#print 'HtmlBoxDelegate.paint() - ',err
##							pass # Doesnt use FilmStrip. Fix later
##
##			# draw thumbnail\
##			import qshot.qgrid.scratch as scratch
##			if 'jj' in __file__:
##				reload(scratch)
##			scratch.doRemainingThing(**locals())


##	def UGLY_FILMSTRIP_HACK(self, index, item, imageColumns):
##		data = item.cell(index)
##		if imageColumns[0].code in data._rowSourceData:
##			sourcedata = data._rowSourceData[imageColumns[0].code]
##
##		elif '_thumbnail' in data._rowSourceData: # hmmm
##			sourcedata = data._rowSourceData['_thumbnail']
##
##		elif 'path_thumbnail' in data._rowSourceData:
##			if data._rowSourceData['path_thumbnail']:
##				# ugly butt hack OH MY GOD
##				path, sizes = data._rowSourceData['path_thumbnail'].split('|')
##				sizes = sizes.split(',')
##				data._rowSourceData['_thumbnail'] = {
##					'source': data._rowSourceData['path_thumbnail_source'],
##				    'path':  path,
##				    'sizes': map(int, sizes)}
##				sourcedata = data._rowSourceData['_thumbnail']
##
##		if isinstance(sourcedata, basestring):
##			# CLEAN UP - HtmlBox jadda jadda
##			import datetime
##			from qshot import Path
##			sourcedata = eval(sourcedata)
##
##			sourcedata['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##		                              for k,v in sourcedata.items() if k.startswith('filmstrip_'))
##			sourcedata['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##		                              for k,v in sourcedata.items() if k.startswith('thumbnail_'))
##
##			data._rowSourceData[imageColumns[0].code] = sourcedata
##		elif isinstance(sourcedata, qshot.qgrid.data.Cell):
##			return self.value
##		return sourcedata

##			if self.isUnderCursor(index) and img or img != 'Loading...':
##				self._paintFilmStrip(painter, option, index, data[1], isHtmlBox=True)


	def _get_html__thumbBox_empty(self, item, doc):
		#img = os.path.dirname(__file__).replace('\\','/')+'/gui/transparent.png'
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
		#item.get('name', item.get('code', {})).get('value', '')}
		return html



	def getText(self, item, doc):
		rowdata = item.rowSourceData()

		if rowdata.get('entity_type')=='Version':
			shot, step, name = rowdata['shot']['code'], rowdata['step'], rowdata['name']

			master_icon, spacer = '', ''
			if rowdata['master']:
				if step=='comp':
					icon = qicons.gui.checkbox_12_green
				elif step=='light':
					icon = qicons.gui.checkbox_12_blue
				else:
					icon = qicons.gui.checkbox_12_grey

				pixmap = icon.getQPixmap()
				doc.addResource(QtGui.QTextDocument.ImageResource,
			                    QtCore.QUrl('file:///'+icon), pixmap)

				doc.addResource(QtGui.QTextDocument.ImageResource,
			                    QtCore.QUrl('file:///'+qicons.gui.transparent),
				                qicons.gui.transparent.getQPixmap())
				#master_icon = '<table border=1><tr><td><img src=file:///%s></td><td>'%icon
				master_icon = '<img src=file:///%s> '%icon
				spacer = '<img src="file:///%s" width=14> '%qicons.gui.transparent

			text = ('{master_icon}{shot} {step}{spacer}<br>'
			        '{spacer}{name}{spacer}').format(**locals())
			#if master_icon:
			#	text += '</td></tr></table>'

		else:
			text = (item.getDisplayValue('name', '') \
		            or item.getDisplayValue('code', '83ji2'))
		return text

	def _get_html__infoBox(self, img, item, doc):
		import qshot.qgrid.delegates_scratch as scratch
		if RELOAD_THUMB:
			reload(scratch)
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

##	def _tip(self, k, v):
##		return '<tr><td><b>%s:</b></td><td>%s</td></tr>' % (k, v)



	CARD_WIDTH = 200

	def sizeHint(self, option, index):
		self.gridXConfig['showColumnBorders'] = True
		rowdata = index.internalPointer().rowSourceData()
		addHeight = 0
		if rowdata.get('entity_type')=='Version':
			# such an ugly hack, should move to totalHeight and then totally extract
			addHeight = 20

		if self.FISKEFEST:
			page_type = option.widget.CONTROLLER.config_page['page_type']
			card_width = self.CARD_WIDTH
			if page_type=='Project':
				card_width = 300

			return QtCore.QSize(self.totalWidth + card_width,
			                    self.totalHeight + addHeight)

		if self.imageWidth < 80:
			self.gridXConfig['showColumnBorders'] = False
			return QtCore.QSize(self.totalWidth-4, self.totalHeight - 24 + addHeight)

		return QtCore.QSize(self.totalWidth, self.totalHeight + addHeight)
"""
# Tried to load thumbnails in thread, but it crashes quite a lot, and the delay
# for each thumbnail is annying. Try preloading in the background instead
BACKGROUND_IMAGE_LOAD = False
if BACKGROUND_IMAGE_LOAD:
	import time
	class PixThread(QtCore.QThread):
		loadedImage = QtCore.pyqtSignal(str, QtGui.QPixmap)
		def __init__(self, parent):
			super(PixThread, self).__init__(parent)
			self.queue = []
			self.done = []
			self.i = 0

		def run(self):
			while 1:
				if self.i < len(self.queue):
					tm = time.time()
					pixmap = QtGui.QPixmap(self.queue[self.i]) # shold we store this somewhere or keep redrawing?
					#print round(time.time()-tm, 4),'    ',
					self.loadedImage.emit(self.queue[self.i], pixmap)
					self.i += 1
				else:
					time.sleep(0.1)
"""

# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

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
			#print 'onImageLoaded', path, pixmap
			self.PIXMAPS[path] = pixmap
			self.parent().model().layoutChanged.emit()
			pass
	"""


	def setImageSize(self, size, width):
		self.imageSize = size
		self.columnWidth = width


	def paint(self, painter, option, index, data=None, pth=''):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		data = data or index.internalPointer().itemData[index.column()]

		if data['isGroupingRow']: # This must be at beginning of all paint methods, if they call super
			return self.paintGroupRow(painter, option, index, data)

		pth = pth or data['value']

		if not pth:
			#pth = r"S:\pipeline\qshot_storage\placeholders\drop_image_square_163.png"
			#return super(ImageDelegate, self).paint(painter, option, index, data)
			pth = self._transparent_png

		self.paintBackground(painter, option, index)

		if (data is self.underCursor['data']) and self.column['hoverImage']:
			# alternate image to show when mouse is over row
			pth = self.column['hoverImage']

		if data._columnConfig.datatype in ('icon', 'bool'):
			self._paintIcon(pth, option, painter)
		else:
			self._paintImage(painter, option, index, data, pth)

	fuck_COUNT = 0
	def _paintImage(self, painter, option, index, data, pth=''):
		import qshot.qgrid.scratch as scratch
		if RELOAD_THUMB:
			reload(scratch)
		scratch._paintImage(self, painter, option, index, data, pth)

	def _paintIcon(self, pth, option, painter):
		pixmap = QtGui.QPixmap(pth)
		# TODO: icon rezize

		# align middle
		# painter.drawPixmap((option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x(),
		#                   (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y(), pixmap)
		if self.column.get('valign')=='top':
			offsetTop = self.column.get('offsetTop', 3)
			offsetLeft = self.column.get('offsetLeft', 3)
			left = (option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x() + offsetLeft
			top = option.rect.y() + offsetTop

		else:
			# valign center
			left = (option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x()
			top  = (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y()
		painter.drawPixmap(left, top, pixmap)


	def sizeHint(self, option, index):
		data = index.internalPointer().itemData[index.column()]
		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		if data._columnConfig.datatype=='icon':
			pixmap = QtGui.QPixmap(data['value'])
			return QtCore.QSize(pixmap.rect().width() + 5, pixmap.rect().height() + 5)
		return QtCore.QSize(1, self._delegatesSharedConfig['rowHeight'])

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class FilmStripDelegate(BaseDelegate, _FilmStripMixin):
##	def __init__(self, *args, **kwargs):
##		super(FilmStripDelegate, self).__init__(*args, **kwargs)
##		#if QtCore.PYSUI
	def __init__(self, parent, height=666, imageSize=64, sizes=None, **kwargs):
		BaseDelegate.__init__(self, parent, **kwargs)
##		self.imageSize = imageSize
##		self.sizes = sizes
##		self.HEIGHT = height
##		self.width = 64
##		self.height = height
		#self.PIXMAPS = {'transparent':qicons.gui.transparent}
		self._transparent_png = qicons.gui.transparent.QPixmap

	def paint(self, painter, option, index):
		data = index.internalPointer().itemData[index.column()]
		if data['isGroupingRow']: # This must be at beginning of all paint methods, if they call super
			return self.paintGroupRow(painter, option, index, data)
		if QtCore.PYSIDE:
			option.widget = self.parent()

		# draw grid
		self.paintBackground(painter, option, index)

##		# this gives us the mouse position relative to the TreeView, NOT the cell
##		# so if the filmstrip cell isnt the FIRST column, this won't work
##		mouseLocalX = option.widget.mapFromGlobal(QtGui.QCursor.pos()).x()
##		mouseLocalX -= option.rect.x()
##		#start, end = 10, option.rect.width()-10
##		start, end = 0, option.rect.width()
##		isInDragArea = mouseLocalX >= start and mouseLocalX <= end

##		if option.state and QtGui.QStyle.State_MouseOver \
##		   and isinstance(data.value, dict) and data.value['filmstrip_path']:

##		isUnderCursor = self.isUnderCursor(index)
##		if isUnderCursor and isInDragArea \
##		   and isinstance(data.value, dict) and data.value['filmstrip_path']:
##			#   and (isInDragArea or mouseLocalX <= end+10):
		self._paintFilmStrip(painter, option, index)#, data, mouseLocalX)
##		else:
##			self._paintImage(painter, option, index, data)
# draw x
##			if not data.value['filmstrip_path']:
##				x,y = option.rect.x()+10,option.rect.y()+10
##				pen = QtGui.QPen(Qt.gray)
##				pen.setWidth(2)
##				painter.setPen(pen)
##				painter.drawLine(x, y, x+8, y+8)
##				painter.drawLine(x, y+8, x+8, y)
# draw tooltip
##		if self.isUnderCursor(index) and 'jj' in __file__:
##			loc = locals().copy()
##			loc.pop('self')
##			self._drawDebugTooltip(**loc)


	def sizeHint(self, option, index):
		data = index.internalPointer().itemData[index.column()]
		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		if data._columnConfig.datatype=='icon':
			pixmap = QtGui.QPixmap(data['value'])
			return QtCore.QSize(pixmap.rect().width() + 5, pixmap.rect().height() + 5)
		return QtCore.QSize(1, self._delegatesSharedConfig['rowHeight'])


##	def sizeHint(self, option, index):
##		data = index.internalPointer().itemData[index.column()]
##		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
##			return self.sizeHint_groupRow(option, index)
##
##		if data._columnConfig.datatype=='icon':
##			pixmap = QtGui.QPixmap(data['value'])
##			return QtCore.QSize(pixmap.rect().width() + 5, pixmap.rect().height() + 5)
##		return QtCore.QSize(1, self._delegatesSharedConfig['rowHeight'])

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable

# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

class CheckBoxDelegate(ImageDelegate):
	iconOn  = qicons.gui.checkbox_dark_on
	iconOff = qicons.gui.checkbox_dark_off
	#def __init__(self, *args, **kwargs):
		#super(CheckBoxDelegate, self).__init__(*args, **kwargs)

	def paint(self, painter, option, index):
		data = index.internalPointer().itemData[index.column()]
		icon = self.iconOff
		if data['value']:
			icon = data._columnConfig.get('iconOn', self.iconOn)
		else:
			icon = data._columnConfig.get('iconOff', self.iconOff)
		super(CheckBoxDelegate, self).paint(painter, option, index, data, icon)

	def sizeHint(self, option, index):
		data = index.internalPointer().itemData[index.column()]
		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		return QtCore.QSize(1, 20)



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class EntityDelegate(HtmlDelegate):
	def paint(self, painter, option, index):
		model = index.model()
		item = index.internalPointer()
		data = item.itemData[index.column()]
		entitylist = data['_cell']

		self.paintBackground(painter, option, index)

		if not entitylist or entitylist == 'no data':
			return

		rect = option.rect
		rect = QtCore.QRect(rect.left(), rect.top(), 111, 88)

		doc = QtGui.QTextDocument(self)

		html = []

##		for e in entitylist:
##			key = 'name' in e and 'name' or 'code'
##			if 'status' in e:
##				img = status_icons.get(e['status'])
##				if img:
##					url = 'file:///' + img
##					pixmap = QtGui.QPixmap(img) # cache this!!!
##					doc.addResource(QtGui.QTextDocument.ImageResource,
##					                QtCore.QUrl(url), pixmap)
##
##					html.append('<img src="%s">%s</img>' % (url, e[key]))
##				else:
##					html.append(e[key])
##			else:
##				html.append(e[key])


		doc.setHtml(', '.join(html))
		doc.setTextWidth(option.rect.width())
		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		painter.save()
		painter.translate(option.rect.topLeft());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = doc.documentLayout()
		dl.draw(painter, ctx)
		painter.restore()



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


WIDTH = 200
class ProgressBarDelegate(BaseDelegate):

	def paintText(self, painter, option, index,
	              fontColor, data, text, **kwargs):
		text = '%s %% ' % text
		super(ProgressBarDelegate, self).paintText(painter, option, index,
		                                           fontColor, data, text, **kwargs)

	def paint(self, painter, option, index, data=None):
		data = data or index.internalPointer().itemData[index.column()]
		value = data['value']

		r = option.rect

		painter.save();
		fontColor, backgroundColor = self.getColors(painter, option, index, data)
		painter.fillRect(option.rect, backgroundColor)
		painter.restore()

		# minimalist Windows 8 style progressbar
		bar = QtGui.QProgressBar();

		bar.resize(option.rect.size());
		bar.setMinimum(0);
		bar.setMaximum(100);
		bar.setValue(value);
		bar.font().setBold(False)
		font = QtGui.QFont()
		font.setBold(False)
		bar.setFont(font)
		bar.text = ''
		bar.setTextVisible(False)


		bg = backgroundColor.color()
		# http://thesmithfam.org/blog/2009/10/13/cool-qprogressbar-stylesheet/
		rectHeight = r.height()
		height = 20
		#fisse = (rectHeight/2)-10
		fisse = rectHeight - height

		bar.setStyleSheet('''
	    QProgressBar {
	        border: none;
	        text-align: top;
	        padding: 1px;
	        padding-bottom: %ipx;
	        background: none;
	        width: 15px;
	        background: rgb(%s, %s, %s)
	    }
	    QProgressBar::chunk {
	        background: darkGreen;
	        border-top-right-radius: 3px;
	        border-bottom-right-radius: 3px;
	        border: None;
	    }
	    ''' % (fisse,bg.red(), bg.green(), bg.blue()))

		painter.save();
		painter.translate(option.rect.topLeft());
		bar.render(painter);
		painter.restore()

		self.paintText(painter, option, index, fontColor, data, value,
	                  horizontal_align=Qt.AlignHCenter)

		self.drawGrid(painter, option, index)

	def setEditorData(self, editor, index):
		# temp hack while editor is lineEdit
		value = index.model().data(index, QtCore.Qt.EditRole)
		if value == '':
			value = 0
		editor.set_value(int(value))


	def setModelData(self, editor, model, index):
		import qshot.qt.qthelpers as qth
		value = qth.getValue(editor)
		model.setData(index, int(value), QtCore.Qt.EditRole)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class LinkItemDelegate(QtGui.QItemDelegate): # not in use, but we gonna
	"""http://stackoverflow.com/questions/7102397/hyperlinks-in-qtreeview-without-qlabel"""
	linkActivated = QtCore.pyqtSignal(str)
	linkHovered = QtCore.pyqtSignal(str)  # to connect to a QStatusBar.showMessage slot
	def setScheme(self, **kwargs):
		pass
	def __init__(self, parentView, **kwargs):
		super(LinkItemDelegate, self).__init__(parentView)#, **kwargs)

		assert isinstance(parentView, QAbstractItemView), \
			   "The first argument must be the view"

		# We need that to receive mouse move events in editorEvent
		parentView.setMouseTracking(True)

		# Revert the mouse cursor when the mouse isn't over
		# an item but still on the view widget
		parentView.viewportEntered.connect(parentView.unsetCursor)

		# documents[0] will contain the document for the last hovered item
		# documents[1] will be used to draw ordinary (not hovered) items
		self.documents = []
		for i in range(2):
			self.documents.append(QtGui.QTextDocument(self))
			self.documents[i].setDocumentMargin(0)
		self.lastTextPos = QPoint(0,0)


	def drawDisplay(self, painter, option, rect, text):
		# Because the state tells only if the mouse is over the row
		# we have to check if it is over the item too
		mouseOver = option.state & QStyle.State_MouseOver \
			and rect.contains(
		        self.parent().viewport().mapFromGlobal(QCursor.pos())) \
			and option.state & QStyle.State_Enabled

		if mouseOver:
			# Use documents[0] and save the text position for editorEvent
			doc = self.documents[0]
			self.lastTextPos = rect.topLeft()
			doc.setDefaultStyleSheet("")
		else:
			doc = self.documents[1]
			# Links are decorated by default, so disable it
			# when the mouse is not over the item
			doc.setDefaultStyleSheet("a {text-decoration: none; color:yellow}")

		doc.setDefaultFont(option.font)
		doc.setHtml(text)

		painter.save()
		painter.translate(rect.topLeft())
		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
		ctx.palette = option.palette
		doc.documentLayout().draw(painter, ctx)
		painter.restore()

		#self.paint

	def editorEvent(self, event, model, option, index):
		if event.type() not in [QEvent.MouseMove, QEvent.MouseButtonRelease] \
		   or not (option.state & QStyle.State_Enabled):
			return False
		# Get the link at the mouse position
		# (the explicit QPointF conversion is only needed for PyQt)
		pos = QPointF(event.pos() - self.lastTextPos)
		anchor = self.documents[0].documentLayout().anchorAt(pos)
		if anchor == "":
			self.parent().unsetCursor()
		else:
			self.parent().setCursor(Qt.PointingHandCursor)
			if event.type() == QEvent.MouseButtonRelease:
				self.linkActivated.emit(anchor)
				return True
			else:
				self.linkHovered.emit(anchor)
		return False

	def sizeHint(self, option, index):
		# The original size is calculated from the string with the html tags
		# so we need to subtract from it the difference between the width
		# of the text with and without the html tags
		size = QtGui.QItemDelegate.sizeHint(self, option, index)

		# Use a QtGui.QTextDocument to strip the tags
		doc = self.documents[1]
		html = index.data() # must add .toString() for PyQt "API 1"
		#html = html.toString() #
		doc.setHtml(html)
		plainText = doc.toPlainText()

		fontMetrics = QFontMetrics(option.font)
		diff = fontMetrics.width(html) - fontMetrics.width(plainText)

		return size - QtCore.QSize(diff, 0)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class CompleterDelegate(BaseDelegate):
	def __init__(self, parent, allow_custom=True, listGetter=None,
	             after_delegate_setvalue=None, whatsThisThing='', **kwargs):
		super(CompleterDelegate, self).__init__(parent, **kwargs)
		self.listGetter = listGetter
		self.after_delegate_setvalue = after_delegate_setvalue
		self.allow_custom = allow_custom
		self.whatsThisThing = whatsThisThing

	def createEditor(self, parent, option, index):
		import qshot.qt.widgets.completer as cmpl

		self.model = option.widget.model()
		self.index = index

		import qshot.qt.qthelpers as qth
		#daddy = qth.findTopParent(self)

		self.widget = cmpl.CompleterWidget(self.parent(), option, index,
		                                   nodes=self.listGetter(parent, option, index),
		                                   default_value=index.data())

		#get, cell_coordinates relative to viewport, move widget
		coords = option.rect.getCoords()
		self.widget.move(coords[0],coords[1]+25)

		self.widget.show()
		self.widget.raise_()

		self.widget.itemSelected.connect(self.onItemSelected)
		self.widget.unknownEntered.connect(self.onUnknownEntered)

		# This tells the delegate's paint method to not draw anything while the
		# editor is showing
		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]
		return None

	def onItemSelected(self, text):
		print 'onItemSelected', text
		self._editorShowing = False
		self.parent().DELEGATE_WITH_EDITOR = None
		show_message(self.parent(), 'onItemSelected: '+ text)
		self.commitData
		self.setModelData(text)


	def onUnknownEntered(self, text):
		if not self.allow_custom:
			QtGui.QMessageBox.question(self.parent(),
		                        'Error', "Unknown %s: '%s'" % (self.whatsThisThing, text),
		                        QtGui.QMessageBox.Ok)
			return

		message = ("No previous entry for %s '%s' exists. Do you want to add it?" \
		           % (self.whatsThisThing,text))
		reply = QtGui.QMessageBox.question(self.parent(),
		                        'Unknown Value', message,
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)

		self.parent().DELEGATE_WITH_EDITOR = None
		show_message(self.parent(), 'onUnknownEntered: '+ text)
		if reply==QtGui.QMessageBox.Yes:
			self.commitData
			self.closeEditor
			self.setModelData(text)

			if self.after_delegate_setvalue is not None:
				# should we pass the modelIndex? It ain't persistent
				# this will just delete subtype from cached queries, so that we'll fetch it again next time
				self.after_delegate_setvalue(text)
			# todo: post commit action?

	def setModelData(self, value):
		self.model.setData(self.index, value, QtCore.Qt.EditRole)


def show_message(widget, text, timeout=2000):
	'''Display overlay messages. Debug only'''
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = PopupMessageWidget(widget)
	popup.showMessage(text, timeout=timeout)
	popup.updatePosition(QtCore.QPoint((widget.width()-popup.width()-20), 20))
	return popup