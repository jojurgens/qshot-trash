#!/usr/bin/python
# -*- coding: utf-8-*-
__all__ = ['BaseDelegate', 'CheckBoxDelegate', 'Color2', 'ColumnError', 'ComboDelegate',
           'CompleterDelegate', 'DataError', 'DateDelegate', 'EntityDelegate',
           'FilmStripDelegate', 'FuckDolly', 'GridDelegate', 'GuiError', 'HtmlBoxDelegate',
           'HtmlDelegate', 'ImageDelegate', 'ModelError', 'ProgressBarDelegate',
           'Qt', 'SpinBoxDelegate', 'ViewError']

'''
http://www.qtcentre.org/threads/16364-row-height-with-QTreeView-and-delegates

I'm not sure if there is a better way of doing this, but your
MyDelegate::sizeHint() will be leaking memory if you do not delete the editor
after calling its sizeHint(). Usually view takes this responsibility but you
are not returning the editor to the view.
'''
import time
tm = time.time()
import qshot
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtGui import QPixmap
from qshot.qt.color import Color2
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.configg.gui as guiConfig

from _import_modules import *
from delegates_base import BaseDelegate, GridDelegate
import delegates_filmstrip

TIMING = {
    'HtmlDelegate-total': 0,
    'HtmlDelegate-DOC-total': 0,
    'HtmlDelegate': {},
    'HtmlDelegate-calls': 0
}
TIMING = None
WORDWRAP = True
REUSE = True

class HtmlDelegate(BaseDelegate):
	'''Handles drawing html *and* word wrapped plain text'''
	_minimumWrapHeight = 30
	_manualWordWrap = WORDWRAP
##	def __init__(self, *args, **kwargs):
##		super(HtmlDelegate, self).__init__(*args, **kwargs)

	def __init__(self, *args, **kwargs):
		super(HtmlDelegate, self).__init__(*args, **kwargs)
		self._metrics = None
		self._lineHeight = None
		self._margin_left = 2
		self._margin_right = 2
		self._horizontal_align = Qt.AlignLeft
		self._vertical_align = Qt.AlignTop

	def paintText(self, painter, option, index, cell, fontColor, text):
		self.__timing0_a(cell)

		if self._manualWordWrap and not self.columnSingle['html']:
			self.__paintText_wordWrap(painter, option, index, cell, fontColor, text)
		else:
			self.__paintText_Qdoc(painter, option, cell, fontColor, text)

		self.__timing0_b()


	def __paintText_wordWrap(self, painter, option, index, cell, fontColor, text):
		"""
		Caculate wordwrap with QFontMetrics rather than using a QTextDocument
		for wordwrap. This is signifantly faster.

		Html is not supported, so the delegate will switch to __paintText_Qdoc automatically when needed.

		TODO: Deal w backslah/forward slash
			  Allow breaking anywhere when only one word on line (Qt default)
			  Consider supporting som kind of word wrap library?
		"""
		TM, tmm = self.__timing1()
		rect = option.rect

		painter.setPen(fontColor.toRgb())
		if not self._metrics:
			# Store metrics for painter's font the fist time this method is called
			self._metrics = QtGui.QFontMetrics(painter.font())
			self._lineHeight = self._metrics.height()
		metrics = self._metrics

		rectWidth = rect.width() - self._margin_left - self._margin_right
		rectHeight = rect.height()

		tmm = self.__timing2(tmm)

		maxLines = rectHeight / self._lineHeight
		wordWidths = []
		if ':' in text and ('/' in text or '\\' in text):
			# todo: specify in columnConfig if this is a path, oh and win/lin slash setting
			text = text.replace('/','\\') # if nt
			separatorWidth = metrics.width('\\')
			for x in text.split('\\'):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth+separatorWidth, wordWidth, x+'\\'])
			wordWidths[-1][2] = wordWidths[-1][2][:-1]
		elif ' ' in text:
			separatorWidth = metrics.width(' ') # separatorWIdth is width of single space
			for x in text.split(' '):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth+separatorWidth, wordWidth, x+' '])
		elif '_' in text:
			separatorWidth = metrics.width('_')
			for x in text.split('_'):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth+separatorWidth, wordWidth, x+' '])
			wordWidths[-1][2] = wordWidths[-1][2][:-1]
		else:
			for x in list(text):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth, wordWidth, x])

		LINES = []
		currentLine = []
		currentLineWidth = 0
		for i, (wordWidth, wordWidthNoSpace, word) in enumerate(wordWidths):
			if currentLineWidth + wordWidth <= rectWidth:
				currentLine.append(word)
				currentLineWidth += wordWidth
			elif currentLineWidth + wordWidthNoSpace <= rectWidth:
				# last word will fit when leaving out trailing space
				currentLine.append(word)
				#currentLineWidth += wordWidth
				if len(LINES)==maxLines:
					break
				LINES.append(''.join(currentLine))
				currentLine = []
				currentLineWidth = 0
			elif len(LINES)==0 and i==0:
				# first word is too long
				currentLine.append(word)
				currentLineWidth += wordWidth
			else:
				if len(LINES)==maxLines:
					break
				LINES.append(''.join(currentLine))
				currentLine = [word]
				currentLineWidth = wordWidth
		LINES.append(''.join(currentLine))

		tmm = self.__timing3(tmm)

		textRect = QtCore.QRect(rect.x() + self._margin_left,
		                        rect.y() + 2,
		                        rectWidth,
		                        rectHeight) # rectHeight not -10, because the row might not be high enough for this

		painter.drawText(rect.x() + self._margin_left,
		                        rect.y() + 2,
		                        rectWidth,
		                        rectHeight,
	                     self._vertical_align | self._horizontal_align,
	                     '\n'.join(LINES))
		self.__timing4(tmm, TM)


	def __paintText_Qdoc(self, painter, option, cell, fontColor, text):
		"""Use a QTextDocument for draing text, rather than calculating wordwrap manually"""
		TMD = time.time()
		rect = option.rect
		width, height = rect.width(), rect.height()
		if hasattr(self, 'textDocument_class'):
			self._doc = self.textDocument_class()
		else:
			self._doc = QtGui.QTextDocument(self) # QTextDocument WrapAtWordBoundaryOrAnywhere
##			QtGui.QTextDocument.setDefaultTextOption(QtGui.QTextOption. )
##			self._doc.setWordWrapMode(Qt.QTextOption.WrapAtWordBoundaryOrAnywhere)

		self._doc.setDefaultFont(option.font)

		option.displayAlignment = Qt.AlignTop

		if not self.columnSingle['wordwrap']:
			self._doc.setTextWidth(999)
		elif height < self._minimumWrapHeight:
##			text = text.split('\n')[0].split('<br>')[0]
			self._doc.setTextWidth(999)
		else:
			self._doc.setTextWidth(width)

		if cell.get('textColor'):
			print Exception('Cannot use textColor with html and wordwrap')

		if 'dialogue' in self.columnSingle['code']:
			text = '<span style="color:rgb(245,240,197)">'+text+'</span>'
			self._doc.setHtml(text)
		elif self.columnSingle['html']:
##			if guiConfig.PRETTY_BLUE:
##				text = '<font color=blue>'+text+'</font>'
			self._doc.setHtml(text)
		else:
##			 how to set stupid color
##			self._doc.firstBlock().blockFormat().setForeground(QtGui.QBrush(Qt.green,Qt.SolidPattern))
##			painter.setBrush(QtGui.QBrush(Qt.green,Qt.SolidPattern));
##			painter.setPen(QtGui.QColor(Qt.red))
##			painter.setPen(fontColor.toRgb())
			self._doc.setPlainText(text)

		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
		painter.save()
##		painter.setPen(fontColor.toRgb()) # does this work? - todo: cache this or dont set rgb or whatever
		painter.translate(option.rect.topLeft())#, option.rect.top());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = self._doc.documentLayout()
		self._doc.documentLayout().draw(painter, ctx)

		painter.restore()
		if TIMING:
			TMD =  time.time() - TMD
			TIMING['HtmlDelegate'][self.columnSingle['code']+'-DOC'] += TMD
			TIMING['HtmlDelegate-DOC-total'] += TMD





	def __timing0_a(self, cell):
			if TIMING:
				TM = time.time()
				colName = cell._columnConfig.code
				TIMING['HtmlDelegate'].setdefault(colName, 0)
##			TIMING['HtmlDelegate'].setdefault(colName+'-setup', 0)
##			TIMING['HtmlDelegate'].setdefault(colName+'-wrap', 0)
##			TIMING['HtmlDelegate'].setdefault(colName+'-paint', 0)
				TIMING['HtmlDelegate'].setdefault(colName+'-DOC', 0)
	def __timing0_b(self):
		if TIMING:
			if TIMING['HtmlDelegate-calls'] % 1000 == 0:
				text = ('\n\nHtmlDelegate %i calls; '
			            '\nWRAP total: %s'
			            '\nDOC  total: %s') % (TIMING['HtmlDelegate-calls'],
			                                   round(TIMING['HtmlDelegate-total'], 4),
			                                   round(TIMING['HtmlDelegate-DOC-total'], 4))
				for k in sorted(TIMING['HtmlDelegate']):
					text += '\n%s%s' % (k.ljust(23, '.'),
				                        round(TIMING['HtmlDelegate'][k], 4))
					if 'DOC' in k:
						text += '\n'
				#text += '%sDOC: %s'
				print text
	def __timing1(self):
		if TIMING:
			TM = time.time()
			if colName+'-setup' in TIMING['HtmlDelegate']:
				tmm = time.time()
			return TM, tmm
		return None, None
	def __timing2(self, tmm):
		if TIMING:
			if colName+'-setup' in TIMING['HtmlDelegate']:
				TIMING['HtmlDelegate'][colName+'-setup'] += time.time() - tmm
			if colName+'-wrap' in TIMING['HtmlDelegate']:
				tmm = time.time()
		return tmm
	def __timing3(self, tmm):
		if TIMING:
			if colName+'-wrap' in TIMING['HtmlDelegate']:
				TIMING['HtmlDelegate'][colName+'-wrap'] += time.time() - tmm
			if colName+'-paint' in TIMING['HtmlDelegate']:
				tmm = time.time()
		return tmm
	def __timing4(self, tmm, TM):
		if TIMING:
			if colName+'-paint' in TIMING['HtmlDelegate']:
				TIMING['HtmlDelegate'][colName+'-paint'] += time.time() - tmm

			TM = time.time() - TM
			TIMING['HtmlDelegate-total'] += TM
			TIMING['HtmlDelegate-calls'] += 1
			TIMING['HtmlDelegate'][colName] += TM

"""

	def createEditor(self, parent, option, index):
		# BaseDelegate's createEditor isn't called by PySide for some reason
		pass
##	def createEditor(self, parent, option, index):
##		if not self.editable:
##			return
##		if not self.columnSingle.lineBreaks:
##			return super(HtmlDelegate, self).createEditor(parent, option, index)
####		if self._height < self._minimumWrapHeight:
####			self._editor = QtGui.QPlainTextDocumentLayout(parent)
####			self._editorType = 'QtGui.QLineEdit'
####		else:
##		self._editor = QtGui.QPlainTextEdit(parent)
##		self._editor.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
##		self._editor.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
##		self._editor.setCenterOnScroll(True)
##		self._editor.selectAll()
##		self._editorType = 'QPlainTextEdit'
##
##
##		return self._editor
##
##	def setEditorData(self, editor, index):
##		if not self.columnSingle.lineBreaks:
##			return super(HtmlDelegate, self).setEditorData(editor, index)
##
##		value = index.model().data(index, QtCore.Qt.EditRole)
##
##		if value is None:
##			value = ''
##
##		if self._editorType == 'QPlainTextEdit':
##			editor.setPlainText(value)
##		else:
##			editor.setText(value)
##
##		#cursor = QtGui.QTextCursor(self._editor)
##		cursor = self._editor.textCursor()
##		editor.selectAll()
##		#cursor.movePosition(QtGui.QTextCursor.Start);
##		#cursor.movePosition(QtGui.QTextCursor.EndOfLine, QtGui.QTextCursor.KeepAnchor);
####		pos = cursor.position()
##		#cursor.setPosition(1);
####		cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor);
####		editor.selectAll()
####		cursor.setPosition(0);
####		self.setTextCursor(cursor);
####		prinxt 'len(value)',len(value)
####		editor.selectAll()
####		cursor.setPosition(0)
####		cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor)
"""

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

		self.parent().isEditing = True # must be included in all createEditor methods
		return self.editor

	def setEditorData(self, spinBox, index):
		value = index.model().data(index, QtCore.Qt.EditRole)
		if value in (None, ''):
			value = -99
##		if isinstance(value, basestring):
		spinBox.setValue(value)
##		if value == -666:
##			spinBox.lineEdit().setText('kik')

	def setModelData(self, spinBox, model, index):
		if CONFIG.PRINT_SETTING_DATA:
			print '\n$edit: setModelData (int)'
		spinBox.interpretText()
		value = spinBox.value()
		model.setData(index, value, QtCore.Qt.EditRole)

	def updateEditorGeometry(self, editor, option, index):
		editor.setGeometry(option.rect)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class DateDelegate(BaseDelegate):
	def createEditor(self, parent, option, index):
		"""
		:param option: use an option with version 5 to indicate the widget
		will be put onto a form
		"""
		if index.internalPointer().isGroupingRow:
			return

		import camelot_editors
		self.eeditor = camelot_editors.DateEditor(parent)
		self.eeditor.editingFinished.connect(self.commitAndCloseEditor) # camelot specific. do we need this?

		self.parent().isEditing = True # must be included in all createEditor methods
		return self.eeditor

	def setModelData(self, editor, model, index):
		if CONFIG.PRINT_SETTING_DATA:
			print '\n$edit: setModelData (date)'
		value = editor.get_value()
		model.setData(index, value, QtCore.Qt.EditRole)



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

# icons are non-resizable images. Just draw it

"""
# Tried to load thumbnails in thread, but it crashes quite a lot, and the delay
# for each thumbnail is annoying. Try preloading in the background instead
BACKGROUND_IMAGE_LOAD = False
if BACKGROUND_IMAGE_LOAD:
	import time
	class PixThread(QtCo re.QTh read):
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
					#prinxt round(time.time()-tm, 4),'    ',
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
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)

		self.paintBackground(painter, option, index, cell)

		if not pth:
			pth = cell['value'] or self._transparent_png

		if (cell is self.underCursor['data']) and self.columnSingle['hoverImage']:
			# alternate image to show when mouse is over row
			pth = self.columnSingle['hoverImage']

		if cell._columnConfig.datatype in ('icon', 'bool'):
			self._paintIcon(pth, option, painter)
		else:
			self._paintImage(painter, option, index, cell, pth)

	fuck_COUNT = 0
	def _paintImage(self, painter, option, index, cell, pth=''):
# fastgrid----------------------------------------------------------------------
		try:
			import delegates_filmstrip as delegates_filmstrip
			delegates_filmstrip._paintImage(self, painter, option, index, cell, pth)
		except:
			self.paintText(painter, option, index, cell, None, '#-21')
# /end fastgrid-----------------------------------------------------------------

	def _paintIcon(self, pth, option, painter):
		pixmap = QtGui.QPixmap(pth)
		# TODO: icon rezize

# JUST ALIGN TOP AND BE DONE WITH IT 2014-09-13
##		# align middle
##		# painter.drawPixmap((option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x(),
##		#                   (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y(), pixmap)
##		if self.columnSingle.get('valign') in ('top',None):
		offsetTop = self.columnSingle.get('offsetTop', 3)
		offsetLeft = self.columnSingle.get('offsetLeft', 3)
		left = (option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x() + offsetLeft
		top = option.rect.y() + offsetTop

##		else:
##			# valign center
##			left = (option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x()
##			top  = (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y()
		painter.drawPixmap(left, top, pixmap)


	def sizeHint(self, option, index):
		cell = self.getData(index, True)
		if cell['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		if cell._columnConfig.datatype=='icon':
			pixmap = QtGui.QPixmap(cell['value'])
			height = pixmap.rect().height() + 5
			if self.delegateConfig['maximumRowHeight'] \
			   and height > self.delegateConfig['maximumRowHeight']:
				height = self.delegateConfig['maximumRowHeight']
			return QtCore.QSize(pixmap.rect().width() + 5, height)
		return QtCore.QSize(1, self.delegateConfig['minimumRowHeight'])

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------



class PixmapThread(QtCore.QThread):
	PENDING = []
	LOADED = {}
	loadedPixmap = QtCore.Signal(str, int, int, int)
	def __init__(self, parent):
		assert parent is not None
		super(PixmapThread, self).__init__(parent)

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

					pixmap = QtGui.QImage(str(path).replace('\\','/').replace('jpeg','jpg'))
					# check what happens with disconnected drives!
					if (pixmap.width(),pixmap.height()) == (0,0):
						self.loadedPixmap.emit(None, 0, row, col)
						self.LOADED[key] = False
					else:
						self.loadedPixmap.emit(pathTemplate, thumbSize, row, col)
						if CONFIG.THUMBNAIL_QIMAGE:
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
			self._pixmapThread = PixmapThread(self)
			self._pixmapThread.loadedPixmap.connect(self._onPixmapLoaded)
			self._pixmapThread.start()
			self._loadedPixmaps = self._pixmapThread.LOADED
		else:
			self._loadedPixmaps = {}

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

	def _paintFilmStrip(self, painter, option, index):
		# used by boxView - not gridView
		import delegates_filmstrip as delegates_filmstrip
		if CONFIG.debug['reload_paint_thumbnail']:
			reload(delegates_filmstrip)#
		delegates_filmstrip._paintFilmStrip(self, painter, option, index)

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




class FilmStripDelegate(_FilmStripMixin):
##	def __init__(self, parent, height=666, imageSize=64, sizes=None, **kwargs): # deprecated imageSize, sizes
##		super(FilmStripDelegate, self).__init__(parent, **kwargs)
##		BaseDelegate.__init__(self, parent, height=height, **kwargs)
##		_FilmStripMixin.__init__(self)
	_guiType = 'QStyledItemDelegate'

	def paint(self, painter, option, index):
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)

		# draw grid
		#self.paintBackground(painter, option, index, cell, drawTopGridLine=True)
		# We only realy need to paint the background for kwjkkdjkwjdkj
		fontColor, backgroundColor = self.getColors(painter, option, index, cell)
		painter.fillRect(option.rect, backgroundColor)

		# draw image etc
		self._paintFilmStrip(painter, option, index)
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
		#BaseDelegate.__init__(self, parent,  **kwargs)
		#_FilmStripMixin.__init__(self)
		self.delegateConfig = delegateConfig

		self.setDimensions(imageWidth)
		self.thumbnailSizes = thumbnail_sizes[:]
		self.thumbnailSizes.reverse()
		self.editable = False

		transparent = qicons.gui.transparent
		self._icons = {'status':      {None: transparent, '':transparent},
		               'project_type':{None: transparent, '':transparent},  # project specific
		               'technique':   {None: transparent, '':transparent},    # project specific
		               'transparent': transparent,
		               'black_1pix':  qicons2.gui.black_1pix}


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
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)

		self._TIMING['calls'] += 1
		tm_total = time.time()


		imageColumnKey = [c.code for c in index.model().COLUMNS
		                  if c['datatype'] in ('image','filmstrip')]
		img = item.getRowCellValue(imageColumnKey[0], eager=True)

# oh no fuckbrain - downport to 2.6
##		if not img or img == 'deferred':
##			self.paintBackground(painter, option, index, cell, drawTopGridLine=True)
##			return
		if not img or img == 'deferred':
			img = {'thumbnail_path': ''}

		#img = item.itemGetCell(imageColumns[0]['name'])['value'] or ''
##		if isinstance(img, dict):
##			# moviedrop bug
##			if 'thumbnail_path' not in img and 'thumbnail' in img:
##				img = img['thumbnail']['path']
##			else:
		img = img['thumbnail_path']
		if '%' in img:
			img = img % self.getThumbnailSize(self.imageWidth)

##			fontColor, backgroundColor = self.getColors(painter, option, index, data,
##			painter.fillRect(option.rect, backgroundColor)
##			self.drawGrid(painter, option, index, drawTopGridLine)
##			if self.gridXConfig['gradiated']:
##				self.drawGradient(painter, option, index)
		self.paintBackground(painter, option, index, cell, drawTopGridLine=True)



		if 1:

			self._TIMING['total'] += time.time()-tm_total
			tm_paint = time.time()

			# do paint
			delegates_filmstrip._paintFilmStrip(self, painter, option, index)

			self._TIMING['total+paint'] += time.time()-tm_total
			self._TIMING['paint'] += time.time()-tm_paint

			if self._TIMING['print'] and self._TIMING['calls'] % 100 == 0:
				print 'PAINT:'
				print '        total', round(self._TIMING['total'], 3)
				print '        paint', round(self._TIMING['paint'], 3)
				print '  total+paint', round(self._TIMING['total+paint'], 3)
		"""
##				if self.isUnderCursor(index):
##					if 'jsj' in __file__:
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
##							#prinxt 'HtmlBoxDelegate.paint() - ',err
##							pass # Doesnt use FilmStrip. Fix later
##
##			# draw thumbnail\
##			import scratch as scratch
##			if 'jsj' in __file__:
##				relo ad(scratch)
##			scratch.doRemainingThing(**locals())
"""


##	def UGLY_FILMSTRIP_HACK(self, index, item, imageColumns):
##		data = item.getRowCell(index)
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
##		elif isinstance(sourcedata, data.Cell):
##			return self.value
##		return sourcedata

##			if self.isUnderCursor(index) and img or img != 'Loading...':
##				self._paintFilmStrip(painter, option, index, data[1], isHtmlBox=True)
	def paintBackground(self, painter, option, index, cell,
	                    drawTopGridLine=False, drawBottomLine=False,
	                    gridColor = None, hoverColor = None):
		#painter.save()
		if TIMING:
			tm = time.time()
		fontColor, backgroundColor = self.getColors(painter, option, index, cell)
		painter.setBrush(backgroundColor)
##		if self.isUnderCursor(index):
##			gridColor = QtGui.QColor('lightBlue')
		gridColor = QtGui.QColor(40,40,40)
		pen = QtGui.QPen(gridColor)
		pen.setWidthF(0.8)
		painter.setPen(pen)
		painter.setRenderHints(QtGui.QPainter.Antialiasing, True)
		painter.drawRoundedRect(option.rect, 5.0, 5.0)

	def _getCardHtml(self, textWidth, rowSourceData, doc):
		import delegates_scratch as scratch
		html, data = scratch.getCardHtml(self, rowSourceData, doc)

		if not doc:
			doc = QtGui.QTextDocument(self)

##		if data['entity_type'] == 'Note':
##			doc.setTextWidth(180)
##			doc.setTextHeight(textHeight)
##		else:
##		textOption = QtGui.QTextOption()
##		textOption.setWrapMode(QtGui.QTextOption.WordWrap)
##		doc.setDefaultTextOption(textOption)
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
##		item.get('name', item.get('code', {})).get('value', '')}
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
		if CONFIG.debug['reload_paint_thumbnail']:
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

##	def _tip(self, k, v):
##		return '<tr><td><b>%s:</b></td><td>%s</td></tr>' % (k, v)

	ADD_WIDTH_FUCKER = 0
	def sizeHint(self, option, index):
		if not index.isValid():
			# New bug - seen this happening with the hacky first column while grouping
			print 'sizeHint: invalid index (maybe hackColumn)',index.row(),index.column(), time.time()
			return QtCore.QSize(-666, -666)
		item = index.internalPointer()
		if item.isGroupingRow:
			return QtCore.QSize(self.totalWidth-4, 4)

		addHeight, addWidth = 0, 0
		cardWidth = self.delegateConfig['cardWidth']

		projectname = item.itemRowSourceData.get('projectname')# fastgrid
		entity_type = item.itemRowSourceData.get('entity_type')# fastgrid

		if entity_type=='Version':
			# such an ugly hack, should move to totalHeight and then totally extract
			addHeight = 20
			addWidth=100
##		elif entity_type=='Note':
##			return QtCore.QSize(self.totalWidth + self.delegateConfig['cardWidth'] + self.ADD_WIDTH_FUCKER+100, self.totalHeight)
##		elif entity_type=='ProjectFile':
##			# such an ugly hack, should move to totalHeight and then totally extract
##			addWidth = self.totalWidth / 10
##			print addWidth
##			#addWidth=100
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
##			FIXME self.gridXConfig['showColumnBorders'] = False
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




class CheckBoxDelegate(ImageDelegate):
	iconOn  = qicons.gui.checkbox_dark_on
	iconOff = qicons.gui.checkbox_dark_off

	def paint(self, painter, option, index):
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)

		icon = self.iconOff
		if cell.value:
			icon = cell._columnConfig.get('iconOn', self.iconOn)
		else:
			icon = cell._columnConfig.get('iconOff', self.iconOff)
		super(CheckBoxDelegate, self).paint(painter, option, index, icon)

	def sizeHint(self, option, index):
		item = index.internalPointer()
		if item.isGroupingRow:
			return self.sizeHint_groupRow(option, index)
		cell = item.getRowCell(index.column())
		if cell and cell.isGroupingRow:
			return self.sizeHint_groupRow(option, index)

		return QtCore.QSize(1, 20)



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class EntityDelegate(HtmlDelegate):
	def paint(self, painter, option, index):
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)

		entitylist = cell['_cell']

		self.paintBackground(painter, option, index, cell)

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

	def paintText(self, painter, option, index, cell, fontColor, text, **kwargs):
		text = '%s %% ' % text
		super(ProgressBarDelegate, self).paintText(painter, option, index, cell,
		                                           fontColor, text, **kwargs)

	def paint(self, painter, option, index):
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)

		r = option.rect

		painter.save();
		fontColor, backgroundColor = self.getColors(painter, option, index, cell)
		painter.fillRect(option.rect, backgroundColor)
		painter.restore()

		# minimalist Windows 8 style progressbar
		bar = QtGui.QProgressBar(self);

		bar.resize(option.rect.size());
		bar.setMinimum(0);
		bar.setMaximum(100);
		bar.setValue(cell['value']);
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
	        background: %s;
	        border-top-right-radius: 3px;
	        border-bottom-right-radius: 3px;
	        border: None;
	    }
	    ''' % (fisse,bg.red(), bg.green(), bg.blue(), self._getBarColor(cell)))

		painter.save();
		painter.translate(option.rect.topLeft());
		bar.render(painter);
		painter.restore()

		self.paintText(painter, option, index, cell, fontColor, value,
	                  horizontal_align=Qt.AlignHCenter)

		self.drawGrid(painter, option, index)

	def _getBarColor(self, data):
		status = data._rowSourceData['status']
		if status in ('wtg','rdy','hld','omt',None,'','-1'):
			return 'grey'
		if status in ('fin','omt'):
			return 'rgb(99,99,99)'
		if status in ('ip',):
			return 'darkGreen'
		if status in ('rev','apr','tchck'):
			return 'rgb(90,88,192)'
		if status in ('rej','tfix'):
			return 'darkRed'
		return 'yellow'

	def setEditorData(self, editor, index):
		# temp hack while editor is lineEdit
		value = index.model().data(index, QtCore.Qt.EditRole)
		if value == '':
			value = 0
		editor.set_value(int(value))


	def setModelData(self, editor, model, index):
		if CONFIG.PRINT_SETTING_DATA:
			print '\n$edit: setModelData (progressBar)'
		import qshot.qt.qthelpers as qth
		value = qth.getValue(editor)
		model.setData(index, int(value), QtCore.Qt.EditRole)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

class CompleterDelegate(BaseDelegate):
	"""This is deprecated, I think"""
	def __init__(self, parent,
	             allow_custom = True,
	             listGetter = None,
	             listWidth = None, # not used?
	             after_delegate_setvalue = None,
	             whatsThisThing='', **kwargs):
		super(CompleterDelegate, self).__init__(parent, **kwargs)
		self.listGetter = listGetter
		self.after_delegate_setvalue = after_delegate_setvalue
		self.allow_custom = allow_custom
		self.whatsThisThing = whatsThisThing
		self.customEnteredHack = []

	def createEditor(self, parent, option, index):
		import qshot.scratch
		reload(qshot.scratch)
		qshot.scratch.CompleterDelegate_createEditor(self, parent, option, index)

	def onItemSelected(self, text):
		self._editorShowing = False
		self.parent().DELEGATE_WITH_EDITOR = None
		show_message(self.parent(), 'onItemSelected: '+ text)
		self.commitData
		self.setModelData(text)


	def onUnknownEntered(self, text):
		if text in self.customEnteredHack:
			self.setModelData(text)
			return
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
		                                   QtGui.QMessageBox.Yes)

		self.parent().DELEGATE_WITH_EDITOR = None
		message = "Added new %s: '%s" % (self.whatsThisThing, text)
		if qshot.DEV:
			message += ' (CompleterDelegate.onUnknownEntered)' # breakpoint
		show_message(self.parent(), message)
		if reply==QtGui.QMessageBox.Yes:
			self.commitData
			self.closeEditor
			self.setModelData(text)
			self.customEnteredHack.append(text)

			if self.after_delegate_setvalue is not None:
				# this will just delete subtype from cached queries, so that
				# we'll fetch it again next time
				# should we pass the modelIndex? It ain't persistent
				self.after_delegate_setvalue(self.parent(), text)
			# todo: post commit action?

	def setModelData(self, value):
		if CONFIG.PRINT_SETTING_DATA:
			print '\n$edit: setModelData (completer)'
		self.model.setData(self.index, value, QtCore.Qt.EditRole)




class ComboDelegate(BaseDelegate):
	def __init__(self, parent,
	             allow_custom = True,
	             listGetter = None,
	             listWidth = None, # not used?
	             after_delegate_setvalue = None,
	             whatsThisThing='', **kwargs):
		super(ComboDelegate, self).__init__(parent, **kwargs)
		self.listGetter = listGetter
		self.after_delegate_setvalue = after_delegate_setvalue
		self.allow_custom = allow_custom
		self.whatsThisThing = whatsThisThing

	def createEditor(self, parent, option, index):
		import qshot.qt.widgets.completer as cmpl
##		self.model = self.parent().model()
		self.index = index

##		import qshot.qt.qthelpers as qth
		combo = self.widget = FuckDolly(parent)

		entries = [x for x in self.listGetter(parent, option, index) if x!='']
		value = index.internalPointer().itemData[index.column()]['value']
		if value != '' and value not in entries:
			entries.insert(0, value)
		entries.insert(0, '')
##		print entries

		for it in self.listGetter(parent, option, index):
			combo.addItem(it)
		if value != '':
			combo.lineEdit().setText(value)

		coords = option.rect.getCoords()
		combo.move(coords[0],coords[1])
		combo.resize(option.rect.width(), option.rect.height())
		combo.show()
##		combo.showPopup()

		combo.fuckYeah.connect(self.setModelData)
##		def currentIndexChanged(i):
##			print 'CURRENT INDEX', i, combo.lineEdit().text(), combo.currentText()
##		combo.currentIndexChanged.connect(currentIndexChanged)

		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]

		self.parent().isEditing = True # must be included in all createEditor methods
		return combo


##	def onItemSelected(self, text):
##		self._editorShowing = False
##		self.parent().DELEGATE_WITH_EDITOR = None
##		show_message(self.parent(), 'onItemSelected: '+ text)
##		self.commitData
##		self.setModelData(text)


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
		message = "Added new %s: '%s" % (self.whatsThisThing, text)
		if qshot.DEV:
			message += ' (CompleterDelegate.onUnknownEntered)' # breapoint
		show_message(self.parent(), message)
		if reply==QtGui.QMessageBox.Yes:
			self.commitData
			self.closeEditor
			self.setModelData(text)

			if self.after_delegate_setvalue is not None:
				# this will just delete subtype from cached queries, so that
				# we'll fetch it again next time
				# should we pass the modelIndex? It ain't persistent
				self.after_delegate_setvalue(self.parent(), text)
			# todo: post commit action?

	def setModelData(self, value):
		if CONFIG.PRINT_SETTING_DATA:
			print '\n$edit: setModelData (combo)'
		self.parent().model().setData(self.index, value, QtCore.Qt.EditRole)




class FuckDolly(QtGui.QComboBox):
	fuckYeah = QtCore.Signal(str)
	def __init__(self, parent):
		super(FuckDolly, self).__init__(parent)
		self.setEditable(True)
		self.lineEdit().setAlignment(Qt.AlignLeft|Qt.AlignTop)
		self.currentIndexChanged.connect(lambda *x: self.close())
		self.setStyleSheet("""
	    QComboBox  {
	        border: 1px solid transparent;
	        border-radius: 3px;
	        padding: 1px 1px 1px 1px;
	        min-width: 50px;
	        height: 20px;
	    }
	    QComboBox::drop-down  {
	                subcontrol-origin: padding;
	                subcontrol-position: top right;
	                width: 15px;
	                height:15px
	            }

	    """)

	def close(self):
		"""Can be closed by TreeView.clickEvent, or self.keyReleaseEvent"""
		super(FuckDolly, self).close()
		self.fuckYeah.emit(self.lineEdit().text())


	def showEvent(self, event):
		super(FuckDolly, self).showEvent(event)
		self.setFocus()
		self.lineEdit().selectAll()

##	def closeEvent(self, event):
##		self.deleteLater()
##		super(FuckDolly, self).closeEvent(event)

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		if e.key() == QtCore.Qt.Key_Escape:
			self.close()
			self.hide()
		if e.key() == QtCore.Qt.Key_Tab:
			print 'TAB', self.lineEdit().text()
			self.close()
		if e.key() in (QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return):
			print 'ENTER', self.lineEdit().text()
			self.close()

	def event(self, event):
		"""Make tab trigger returnPressed

		Also emit signals for the up/down arrows, and escape.
		"""

		is_keypress = event.type() == QtCore.QEvent.KeyPress

		if is_keypress and event.key() == QtCore.Qt.Key_Tab:
			# Can't access tab key in keyPressedEvent
			self.fuckYeah.emit(self.lineEdit().text())
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Escape:
			print 'ESCAPE'
			self.hide()
			return True

		else:
			return super(FuckDolly, self).event(event)





def show_message(widget, text, timeout=2000):
	'''Display overlay messages. Debug only'''
	assert widget is not None
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = PopupMessageWidget(widget)
	popup.showMessage(text, timeout=timeout)
	popup.updatePosition(QtCore.QPoint((widget.width()-popup.width()-20), 20))
	return popup


DELEGATES = {
    'HtmlBoxDelegate': HtmlBoxDelegate,
    'SpinBoxDelegate':  SpinBoxDelegate,
    'DateDelegate': DateDelegate,
    'ImageDelegate': ImageDelegate,
    'FilmStripDelegate': FilmStripDelegate,
    'HtmlBoxDelegate': HtmlBoxDelegate,
    'CheckBoxDelegate': CheckBoxDelegate,
    'EntityDelegate': EntityDelegate,
    'ProgressBarDelegate': ProgressBarDelegate,
    'CompleterDelegate': CompleterDelegate,
    'ComboDelegate': ComboDelegate,
    'FuckDolly': FuckDolly
}
