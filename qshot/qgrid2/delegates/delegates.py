from __future__ import print_function
__all__ = ['CheckBoxDelegate', 'ComboDelegate', 'CompleterDelegate',
		   'HtmlDelegate', 'ImageDelegate', 'ProgressBarDelegate',
		   'SpinBoxDelegate', 'checkBoxRect', 'DoubleSpinBoxDelegate',
		   'FunkyFloatDelegate']

import time
import warnings
import pprint
import qshot
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtGui import QPixmap
from qshot.qt.color import Color2
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config._stupid_gui_config as guiConfig
from qshot import loggers
from delegates_base import BaseDelegate
from .. import config as qgridconfig


class HtmlDelegate(BaseDelegate):
	'''Handles drawing html *and* word wrapped plain text'''
	_minimumWrapHeight = 30
	_manualWordWrap = False

	_timing = (loggers.MAIN_TIMING['HtmlDelegate'] \
	           if loggers.MAIN_TIMING['HtmlDelegate_timing']\
	           else None)

	def __init__(self, *args, **kwargs):
		super(HtmlDelegate, self).__init__(*args, **kwargs)
		self._metrics = None
		self._lineHeight = None
		self._margin_left = 2
		self._margin_right = 2
		self._horizontal_align = Qt.AlignLeft
		self._vertical_align = Qt.AlignTop
		self._wrappedTextCache = {}


	def paintText2019(self, painter, option, index, colConfigX, rowDataX, cellDataX,
	                  fontColor, marginLeft=0, marginRight=0,
	                  horizontalAlign=None, verticalAlign=Qt.AlignTop):
		if self._manualWordWrap and not colConfigX.html:
			# Caculate wordwrap with QFontMetrics rather than using a QTextDocument.
			self.__paintText_wordWrap(painter, option, index, colConfigX,
			                          rowDataX, cellDataX, fontColor)
		else:
			if CONFIG.DONT_PAINT_WHILE_MOUSE_DOWN\
			   and QtGui.QApplication.mouseButtons() == Qt.MiddleButton:
				# Scrolling can be slow because of time spent painting cells. This is
				# just for testing how fast we can scroll with less paint
				return
			# Paint text with QTextDocument
			try:
				self._paintText_Qdoc(painter, option, colConfigX, fontColor, cellDataX['display'])
			except Exception as err:
				self._paintText_Qdoc(painter, option, colConfigX, fontColor, repr(err))

		#if self._timing:
		#	if self._timing['calls'] and self._timing['calls'] % 10000 == 0:
		#		print '_paintText_Qdoc', colConfigX.code, self._qTextDoumentsCount
		#		pprint.pprint(self._timing)
		#		print '_paintText_Qdoc', colConfigX.code, self._qTextDoumentsCount
		#	self._timing['calls'] += 1


	def __paintText_wordWrap(self, painter, option, index, colConfigX,
	                         rowDataX, cellDataX, fontColor):
		"""
		Caculate wordwrap with QFontMetrics rather than using a QTextDocument
		for wordwrap. This appears to be signifantly faster, but is currently
		disabled, because it's a bit too buggy

		Html is not supported, so the delegate will switch to _paintText_Qdoc
		automatically when needed.

		TODO:
		  * Deal with backslah/forward slash
		  * Allow breaking anywhere when only one word on line (Qt default)
		  * Consider supporting som kind of word wrap library?
		  * Line breaks!
		"""
		if self._timing:
			tm_total = time.time()
		colName = colConfigX.code
		rect = option.rect

		painter.setPen(fontColor.toRgb())
		if not self._metrics:
			# Store metrics for painter's font the first time this method is called
			self._metrics = QtGui.QFontMetrics(painter.font())
			self._lineHeight = self._metrics.height()
		metrics = self._metrics

		rectWidth = rect.width() - self._margin_left - self._margin_right
		rectHeight = rect.height()

		wrappedText = self.__wrapText(rectHeight, metrics, rectWidth,
		                             colConfigX, rowDataX, cellDataX['display'])

		textRect = QtCore.QRect(rect.x() + self._margin_left,
		                        rect.y() + 2,
		                        rectWidth,
		                        rectHeight)

		painter.drawText(rect.x() + self._margin_left, rect.y() + 2,
		                 rectWidth, rectHeight,
	                     self._vertical_align | self._horizontal_align,
	                     wrappedText)
		if self._timing:
			self._timing['wrap-calls'] += 1
			self._timing['wrap-total'] += time.time() - tm_total


	def __wrapText(self, rectHeight, metrics, rectWidth, columnConfig, rowSourceData, text):
		tm = time.time()
		if not rowSourceData:
			return ''
		# Should have gotten item and/or rowObject down here in order to store
		# cached wrap result on Row._cachedAttributes, instead of having a separate cache onthis delegate. But it works, so leave it for now.
		key = (rowSourceData['entity_type'], columnConfig.code,
		       rowSourceData['id'], rectWidth)

		if key in self._wrappedTextCache\
		   and text == self._wrappedTextCache[key][0]:
			return self._wrappedTextCache[key][1]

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
		if self._timing:
			self._timing['getWrapText'] += time.time() - tm
		result = '\n'.join(LINES)
		self._wrappedTextCache[key] = [text, result]
		return result

	_qTextDoumentsCount = 0

	def _paintText_Qdoc(self, painter, option, columnConfig, fontColor, text):
		"""Use a QTextDocument for drawing text, rather than calculating wordwrap manually"""
		tm = time.time()

		rect = option.rect
		width, height = rect.width(), rect.height()

		doc = QtGui.QTextDocument(self)
		self._qTextDoumentsCount += 1

		doc.setDefaultFont(option.font)

		option.displayAlignment = Qt.AlignTop

		if not self.columnSingle['wordwrap']:
			doc.setTextWidth(999)
		elif height < self._minimumWrapHeight:
			doc.setTextWidth(999)
		else:
			doc.setTextWidth(width)

		if columnConfig.get('textColor'):
			warnings.warn('%s: Cannot use textColor with html and wordwrap' % columnConfig.__class__.__name__)

		if self.columnSingle['html']:
##			#text = '<div style="background-color:grey">%s</span>' % text or 'piss'
##			if columnConfig.code == 'version_latest':
##				if text=='deferred_load':
##					doc.setHtml('... #81673')
##				else:
##					doc.setHtml('%s #81673' % text['code'])
##			else:
			doc.setHtml(text)
		else:
			doc.setPlainText(text)

		MEMLEAK = 1
		if MEMLEAK == 1:
			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			painter.save()
			painter.translate(option.rect.topLeft())#, option.rect.top());
			painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
			dl = doc.documentLayout()
			doc.documentLayout().draw(painter, ctx)
		else:
			painter.save()
			painter.translate(option.rect.topLeft())#, option.rect.top());
			doc.drawContents(painter, QtCore.QRectF(option.rect.translated(-option.rect.topLeft())))

		painter.restore()

		if self._timing:
			self._timing['doc-total'] += time.time() - tm
			self._timing['doc-calls'] += 1

		# QTextDocument leaks memory like crazy.
		# Deleting the object appears to help - we'll see how it goes
		doc.deleteLater()

	def setModelData(self, editor, model, index):
		"""
		Call parent class' setModelData() method, and then delete any cached
		QTextDocument and/or wrapped text so that he updated value is shown
		next time paint() is called"""
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		for key in self._wrappedTextCache.keys():
			if key[:3] == (rowDataX['entity_type'], colConfigX.code, rowDataX['id']):
				del(self._wrappedTextCache[key])
		super(HtmlDelegate, self).setModelData(editor, model, index)
# =============================================================================

class ImageDelegate(BaseDelegate):
	# Subclassed by CheckBoxDelegate, VersionMasterDelegate;
	# Used by columns with datatype 'image'
	# FixMe: IconTextDelegate and ImageDelegate kind'a overlap
	def __init__(self, parent, height=666, imageSize=64, sizes=None, **kwargs):
		BaseDelegate.__init__(self, parent, **kwargs)
		self.imageSize = imageSize
		self.sizes = sizes
		self.HEIGHT = height
		self.width = 64
		self.height = height
		self.PIXMAPS = {}

	##def setImageSize(self, size, width):
	##	self.imageSize = size
	##	self.columnWidth = width

	def paint(self, painter, option, index, pth=None):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)

		if not pth:
			pth = cellDataX['value'] or qgridconfig.THUMBNAIL_CONFIG['placeHolderPath']

##		# alternate image to show when mouse is over row
##		if (cellDataX['value'] is self.underCursor['data']) and self.columnSingle['hoverImage']:
##			pth = colConfigX.hoverImage

		if colConfigX.datatype in ('icon', 'bool'):
			self._paintIcon(painter, option, pth)
		else:
			qshot.RAISE_HELL('delegates_filmstrip._paintImage(painter, option, index, cell, pth)')

	def _paintIcon(self, painter, option, icon, iconIsPixmap=False):
		if not iconIsPixmap:
			if icon not in self.PIXMAPS:
				pixmap = QtGui.QPixmap(icon)
				self.PIXMAPS[icon] = pixmap
			else:
				pixmap = self.PIXMAPS[icon]
		else:
			pixmap = icon

		# Aligned center
		##left = (option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x()
		##top  = (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y()

		# Aligned top/middle
		r = option.rect
		left = ((r.width() - pixmap.width()) / 2 + r.x() + (self.columnSingle.offsetLeft or 3))
		top = r.y() + (self.columnSingle.offsetTop or 3)
		painter.drawPixmap(left, top, pixmap)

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




# =============================================================================


class SpinBoxDelegate(BaseDelegate):
	editorClass = QtGui.QSpinBox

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
		if index.internalPointer().isGroupingRow:
			return

		if not self.editable:
			# Create a none-editable text editor so that user can copy the contents
			return super(SpinBoxDelegate, self).createEditor(parent, option, index)

		self.editor = self.editorClass(parent)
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

	def setEditorData(self, editor, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		value = cellDataX['edit']
		if not value:
			value = 0
		editor.setValue(value)

	def setModelData(self, spinBox, model, index):
		if CONFIG.PRINT_SETTING_DATA:
			print('\n$edit: setModelData (int)')
		# Seems this is deprecated:  spinBox.interpretText()
		# QSpinBox calls this after the user has manually edited the contents of
		# the spin box (i.e. by typing in the embedded QLineEdit, rather than
		# using the up/down buttons/keys). The default implementation
		# interprets the new text using mapTextToValue(). If mapTextToValue()
		# is successful, it changes the spin box's value; if not, the value is
		# left unchanged.
		##spinBox.interpretText()
		value = spinBox.value()
		model.setData(index, value, QtCore.Qt.EditRole)

	def updateEditorGeometry(self, editor, option, index):
		editor.setGeometry(option.rect)


class DoubleSpinBoxDelegate(SpinBoxDelegate):
	editorClass = QtGui.QDoubleSpinBox

	def setEditorData(self, editor, index):
		super(DoubleSpinBoxDelegate, self).setEditorData(editor, index)
		editor.setSingleStep(0.5)


class FunkyFloatDelegate(SpinBoxDelegate):
	from qshot.qt.widgets.lineEdit2 import FunkyFloatEdit as editorClass

# =============================================================================


class CheckBoxDelegate(ImageDelegate):
	_CHECKBOX_DEBUG = False

	def __init__(self, *args, **kwargs):
		super(CheckBoxDelegate, self).__init__(*args, **kwargs)
		##iconOn  = qicons.gui.cb_checked
		##iconOff = qicons.gui.cb_unchecked
		##iconOn  = QtGui.QPixmap(':/icons/checkBox/checked.png')
		self.iconOn  = qicons.gui_checkboxes.checked.QPixmap
		self.iconOff = qicons.gui_checkboxes.unchecked.QPixmap
		self.iconHoverOn  = qicons.gui_checkboxes.checked_hover.QPixmap
		self.iconHoverOff = qicons.gui_checkboxes.unchecked_hover.QPixmap

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		del(itemX, rowDataX)

		view = self.parent()
		cbRect, cursorLocalPos, hovering = None, None, None
		underCursor = view._underCursor['index']
		if underCursor\
	       and (underCursor.row(),underCursor.column()) == (index.row(),index.column())\
	       and (option.state & QtGui.QStyle.State_MouseOver):
				cbRect, cursorLocalPos, hovering = checkBoxRect(view, option.rect)
		# moved some code to qgrid2\_deprecated\deprecated_2018_delegates.py

		icon = self.iconOff
		if cellDataX['value']:
			if hovering:
				icon = colConfigX.get('iconHoverOn', self.iconHoverOn)
			else:
				icon = colConfigX.get('iconOn', self.iconOn)
		else:
			if hovering:
				icon = colConfigX.get('iconHoverOn', self.iconHoverOff)
			else:
				icon = colConfigX.get('iconOff', self.iconOff)

		self.paintBackground(painter, option, index, colConfigX)
		super(CheckBoxDelegate, self)._paintIcon(painter, option, icon, iconIsPixmap=True)

		if hovering and self._CHECKBOX_DEBUG:
			pen = QtGui.QPen(QtGui.QColor('white'))
			painter.setPen(pen)

			text = '%s  - %s/%s' % (hovering, index.row(), index.column())
			text += '\ncursorLocalPos:   x:%s y:%s ' % (cursorLocalPos.x(),cursorLocalPos.y())
			text += '\nrect:   x:%s y:%s w:%s h:%s' % (option.rect.x(),option.rect.y(),option.rect.width(),option.rect.height())
			text += '\ncbrect: x:%s y:%s w:%s h:%s' % (cbRect.x(),cbRect.y(),
		                                       cbRect.width(),cbRect.height())

			painter.drawText(option.rect, Qt.AlignLeft|Qt.AlignBottom, text)

	def sizeHint(self, option, index):
		item = index.internalPointer()
		if item.isGroupingRow:
			return self.sizeHint_groupRow(option, index)
		if item.isGroupingRow:
			return self.sizeHint_groupRow(option, index)

		return QtCore.QSize(1, 20)

def checkBoxRect(view, rect): # 2.6.5 gridCheckBox
	cursorLocalPos = view.mapFromGlobal(QtGui.QCursor.pos())
	cursorLocalPos = QtCore.QPoint(cursorLocalPos.x(),
                                   cursorLocalPos.y() - view.header().height())
	#else:
	#	cursorLocalPos = self.parent().mapFromGlobal(QtGui.QCursor.pos())
	rectSize = 24
	middle = int(rect.width() / 2)
	checkBoxRect = QtCore.QRect(rect.x() + middle - 12, rect.y(), 28, 24)
	return checkBoxRect, cursorLocalPos, checkBoxRect.contains(cursorLocalPos)


# =============================================================================


class ProgressBarDelegate(BaseDelegate):

	def paintText(self, painter, option, index, cell, fontColor, text, **kwargs):
		text = '%s %% ' % text
		super(ProgressBarDelegate, self).paintText(painter, option, index, cell,
		                                           fontColor, text, **kwargs)

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		item =  itemX
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		r = option.rect

		painter.save();
		fontColor, backgroundColor = self.getColors2019(painter, option, index, colConfigX)
		painter.fillRect(option.rect, backgroundColor)
		painter.restore()

		# minimalist Windows 8 style progressbar
		bar = QtGui.QProgressBar(self.parent());

		bar.resize(option.rect.size())
		bar.setMinimum(0);
		bar.setMaximum(100)
		bar.setValue(cellDataX['value'])
		bar.setTextVisible(False)


		bg = backgroundColor.color()
		# http://thesmithfam.org/blog/2009/10/13/cool-qprogressbar-stylesheet/
		rectHeight = r.height()
		height = 20
		#fisse = (rectHeight/2)-10
		height = rectHeight - height

		bar.setStyleSheet("""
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
	        }""" % (r.height() - 20,
		            bg.red(), bg.green(), bg.blue(),
		            self._getBarColor(rowDataX.get('status'))))

		painter.save();
		painter.translate(option.rect.topLeft());
		bar.render(painter);
		painter.restore()

		self.paintText2019(painter, option, index, colConfigX, rowDataX, cellDataX,
		                   fontColor, horizontalAlign=Qt.AlignHCenter)

		self.drawGrid(painter, option, index, colConfigX)

	def _getBarColor(self, status):
		if status in ('wtg','rdy','hld','omt','NONE',None,'','-1'):
			return 'grey'
		if status in ('ip','WORK'):
			return '#3BDE36'
		if status in ('rej','tfix'):
			return '#DE4336'
		if status in ('rev','apr','tchck'):
			return '#4A92E6'
		if status in ('fin','omt','wish','DONE'):
			return '#3655FD'
		return 'yellow'

	def setEditorData(self, editor, index):
		if self.eeditor._editing:
			return
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		value = cellDataX['edit']
		if value in (None, ''):
			value = 0
		editor.setValue(value)

		# temp hack while editor is lineEdit
		value = index.model()._modelData(index, QtCore.Qt.EditRole)
		if value == '':
			value = 0
		editor.set_value(int(value))


	def setModelData(self, editor, model, index):
		if CONFIG.PRINT_SETTING_DATA:
			print('\n$edit: setModelData (progressBar)')
		value = qth.getValue(editor)
		model.setData(index, int(value), QtCore.Qt.EditRole)


# =============================================================================


class CompleterDelegate(BaseDelegate):
	"""Only used by Asset page"""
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
		reload(qshot.scratch) # ok
		qshot.scratch.CompleterDelegate_createEditor(self, parent, option, index)

	def onItemSelected(self, text):
		self._editorShowing = False
		self.parent().DELEGATE_WITH_EDITOR = None
		_show_message(self.parent(), 'onItemSelected: '+ text)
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
		_show_message(self.parent(), message)
		if reply==QtGui.QMessageBox.Yes:
			self.commitData
			self.closeEditor
			self.setModelData(text)
			self.customEnteredHack.append(text)

			if self.after_delegate_setvalue is not None:
				# This will just delete subtype from cached queries, so that
				# we'll fetch it again next time
				# should we pass the modelIndex? It ain't persistent
				# ide helpers:
				import qshot.entities.asset.page.asset_columns as c
				c._refreshSidebar_and_invalidateCache

				# Do it
				self.after_delegate_setvalue(self.parent(), text)

	def setModelData(self, value):
		if CONFIG.PRINT_SETTING_DATA:
			print('\n$edit: setModelData (completer)')
		self.model.setData(self.index, value, QtCore.Qt.EditRole)


# =============================================================================


class ComboDelegate(BaseDelegate):
	"""Only used by Version page"""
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

	def setModelData(self, editor, model, index, value=qshot.NULL):
		# some double-call bug, deal w it later
		if value==qshot.NULL:
			return
		BaseDelegate.setModelData(self, editor, model, index, value)

	def createEditor(self, parent, option, index):
		self.eeditor = combo = _Combo(parent)

		entries = [x for x in self.listGetter(parent, option, index) if x!='']
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		value = cellDataX['value']

		if value != '' and value not in entries:
			entries.insert(0, value)
		entries.insert(0, '')
##		print entries
		combo.blockSignals(True)
		for it in self.listGetter(parent, option, index):
			combo.addItem(it)
		combo.blockSignals(False)

		if value != '':
			combo.lineEdit().setText(value)

		coords = option.rect.getCoords()
		combo.move(coords[0],coords[1])
		combo.resize(option.rect.width(), option.rect.height())
		combo.show()

		combo.comboChanged.connect(
		    lambda v: self.setModelData(self, index.model(), index, v))
		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		##self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]

		self.parent().isEditing = True # must be included in all createEditor methods
		return combo

	def onUnknownEntered(self, index, text):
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
			message += ' (CompleterDelegate.onUnknownEntered)'

		show_message(self.parent(), message)
		if reply==QtGui.QMessageBox.Yes:
			##self.commitData
			##self.closeEditor
			self.setModelData(text)

			if self.after_delegate_setvalue is not None:
				# This will just delete subtype from cached queries, so that
				# we'll fetch it again next time
				# should we pass the modelIndex? It ain't persistent
				self.after_delegate_setvalue(self.parent(), text)
			# todo: post commit action?


class _Combo(QtGui.QComboBox):
	comboChanged = QtCore.Signal(str)
	def __init__(self, parent):
		super(_Combo, self).__init__(parent)

		# Editing the combo causes instant crashing. Just have to fix later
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
	def setValue(self, value):
		qth.setComboValue(self, value, blockSignals=True)

	def showEvent(self, event):
		super(_Combo, self).showEvent(event)
		self.setFocus()
		self.lineEdit().selectAll()

	def closeEvent(self, event):
		text = self.lineEdit().text()
		super(_Combo, self).closeEvent(event)
		self.deleteLater() # ...or crash Qt bigtime
		self.comboChanged.emit(text)

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		if e.key() == QtCore.Qt.Key_Escape:
			self.close()
		if e.key() == QtCore.Qt.Key_Tab:
			print('TAB %s' % self.lineEdit().text())
			self.close()
		if e.key() in (QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return):
			print('ENTER %s' % self.lineEdit().text())
			self.close()

	def event(self, event):
		"""Make tab trigger returnPressed

		Also emit signals for the up/down arrows, and escape.
		"""
		isKeyPress = event.type() == QtCore.QEvent.KeyPress

		if event.type() == QtCore.QEvent.KeyPress and event.key() == QtCore.Qt.Key_Tab:
			# Can't access tab key in keyPressedEvent
			#self.comboChanged.emit(self.lineEdit().text())
			self.close()
			return True
		else:
			return super(_Combo, self).event(event)


def _show_message(widget, text, timeout=2000):
	'''Display overlay messages. Debug only'''
	assert widget is not None
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = PopupMessageWidget(widget)
	popup.showMessage(text, timeout=timeout)
	popup.updatePosition(QtCore.QPoint((widget.width()-popup.width()-20), 20))
	return popup


class __LinkDelegate(QtGui.QItemDelegate): # not in use, but we gonna
	"""http://stackoverflow.com/questions/7102397/hyperlinks-in-qtreeview-without-qlabel"""
	linkActivated = QtCore.pyqtSignal(str)
	linkHovered = QtCore.pyqtSignal(str)  # to connect to a QStatusBar.showMessage slot
##	def setScheme(self, **kwargs):
##		pass
	def __init__(self, parent, **kwargs):
		super(LinkDelegate, self).__init__(parent)

		assert isinstance(parent, QtGui.QAbstractItemView), \
			   "The first argument must be the view"

		# We need that to receive mouse move events in editorEvent
		#parent.setMouseTracking(True)

		# Revert the mouse cursor when the mouse isn't over
		# an item but still on the view widget
		parent.viewportEntered.connect(parent.unsetCursor)

		# documents[0] will contain the document for the last hovered item
		# documents[1] will be used to draw ordinary (not hovered) items
		self.documents = []
		for i in range(2):
			self.documents.append(QtGui.QTextDocument(self))
			self.documents[i].setDocumentMargin(0)
		self.lastTextPos = QtCore.QPoint(0,0)


	def drawDisplay(self, painter, option, rect, text):
		# Because the state tells only if the mouse is over the row
		# we have to check if it is over the item too
		mouseOver = option.state & QtGui.QStyle.State_MouseOver \
			and rect.contains(
		        self.parent().viewport().mapFromGlobal(QtGui.QCursor.pos())) \
			and option.state & QtGui.QStyle.State_Enabled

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
		if event.type() not in [QtCore.QEvent.MouseMove, QtCore.QEvent.MouseButtonRelease] \
		   or not (option.state & QtGui.QStyle.State_Enabled):
			return False
		# Get the link at the mouse position
		# (the explicit QPointF conversion is only needed for PyQt)
		pos = QtCore.QPointF(event.pos() - self.lastTextPos)
		anchor = self.documents[0].documentLayout().anchorAt(pos)
		if anchor == "":
			self.parent().unsetCursor()
		else:
			self.parent().setCursor(Qt.PointingHandCursor)
			if event.type() == QtCore.QEvent.MouseButtonRelease:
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

		fontMetrics = QtGui.QFontMetrics(option.font)
		diff = fontMetrics.width(html) - fontMetrics.width(plainText)

		return size - QtCore.QSize(diff, 0)