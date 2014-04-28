#!/usr/bin/python
# -*- coding: utf-8-*-
'''
http://www.qtcentre.org/threads/16364-row-height-with-QTreeView-and-delegates

I'm not sure if there is a better way of doing this, but your
MyDelegate::sizeHint() will be leaking memory if you do not delete the editor
after calling its sizeHint(). Usually view takes this responsibility but you
are not returning the editor to the view.
'''
from math import floor

import qshot.config as qsconfig
from qshot.qgrid._import_modules import *

from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.color import Color2
import qshot.qt.icons as qicons
import qshot.qgrid.editors
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors


status_icons = qicons.StatusIcons()

VERTICAL_ALIGN=Qt.AlignTop

class GridDelegate(QtGui.QStyledItemDelegate):
	'''
	Provides a simple way to draw grids for trees

	Derrived from blurdev.gui.delegates.griddelegate. Setters and getters
	methods, and editor functionality, have been removed.
	'''

	def __init__(self, parent,
	             gridXConfig = None,
	             delegatesSharedConfig = None,
	             editable = True,
	             alternatingRowColors = True,
	             minimumHeight = None,
	             underCursor = None,
	             colors = None,
	             dark = None,
	             gradiated = None,
	             **kwargs):
		QtGui.QStyledItemDelegate.__init__(self, parent)
		self.DICT = self.__dict__

		if dark is None:
			dark = dark_scheme()

		self._delegatesSharedConfig = delegatesSharedConfig

		self.gridXConfig = locals().copy()
		for k in 'self delegatesSharedConfig'.split(' '):
			del(self.gridXConfig[k])
		self.underCursor = underCursor

		self.gridXConfig.update({
		    'gradiated': True,#not dark,
		    'showColumnBorders': True,
		    'showBottomBorder': True,
		    'showTree': True,
		    'gridPen': QtGui.QPen(Qt.SolidLine)
		})
		#self._delegatesSharedConfig['globalGridConfig']['hoverCells'] = True

		self.editable = editable
		self.hoverImage = QtGui.QPixmap(r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\gui\resources\icons\help.jpg')

		self.minimumHeight = minimumHeight

		self.columnConfig =  kwargs
		self.column = kwargs
		self.alternatingRowColors = alternatingRowColors

##		font_metrics = QtGui.QFontMetrics(QtGui.QApplication.font())
##		self._height = font_metrics.lineSpacing() + 10
##		self._width = font_metrics.averageCharWidth() * 200

		self.setScheme(colors, dark, gradiated)

		#self.destroyed.connect(self.aboutToBeDestroyed)

	#def setGrid(self, on_off):
	#	self.gridXConfig['showGridLines'] = on_off


##	def aboutToBeDestroyed(self):
##		""" Prevent crashes due to "delete loops" """
##		self.gridXConfig['delegate'] = None

	def setScheme(self, colors=None, dark=None, gradiated=None):
		if dark is None:
			dark = dark_scheme()
		self.dark = dark

		colors = colors or COLORS
		self.colors = {}
		for name, color in colors.items():
			self.colors[name] = \
			    isinstance(color, Color2) and color or Color2(color, self.dark)

		self.gridXConfig['gradiated'] = gradiated
		self.gridXConfig['gridPen'].setColor(self.colors['gridLines'].qcolor)


	def drawGradient(self, painter, option, index):
		gradient = QtGui.QLinearGradient()
		gradientStartColor = self.colors['gradient1'].qcolor
		gradientEndColor   = self.colors['gradient2'].qcolor
		gradient.setColorAt(0.0, gradientStartColor)
		gradient.setColorAt(1.0, gradientEndColor)
		gradient.setStart(option.rect.left(), option.rect.top())
		gradient.setFinalStop(option.rect.left(), option.rect.bottom())

		brush = QtGui.QBrush(gradient)
		painter.setPen(Qt.NoPen)
		painter.setBrush(brush)
		painter.drawRect(option.rect)

	def drawGrid(self, painter, option, index):
		""" draw grid lines for this item """
		if not self._delegatesSharedConfig['globalGridConfig']['showGridLines']:
			return
		data = index.model().data(index, Qt.UserRole)
		painter.setBrush(Qt.NoBrush)
		painter.setPen(self.gridXConfig['gridPen'])

		# draw the lines
		lines = []

		# add the column line
		if self.gridXConfig['showColumnBorders']:
			lines.append(QtCore.QLine(option.rect.right(), option.rect.y(), option.rect.right(), option.rect.bottom()))

		# determine if this line should be drawn to the 0 mark
		x = option.rect.x()
		if not ((self.gridXConfig['showTree'] and self.gridXConfig['showColumnBorders']) or index.column()):
			x = 0
		elif not index.column() and x:
			lines.append(QtCore.QLine(x, option.rect.y(), x, option.rect.bottom()))

		# add the bottom line
		if (self.gridXConfig['showBottomBorder']):
			lines.append(QtCore.QLine(x, option.rect.bottom(), option.rect.right(), option.rect.bottom()))
		painter.drawLines(lines)

	def paint(self, painter, option, index): # hmm.. always overridden
		""" draw the delegate and the grid """
		# http://stackoverflow.com/questions/7175333/howto-create-delegate-for-qtreewidget
####		if self.gridXConfig['parentIsGrouped']:
####			data = index.internalPointer()
##			if hasattr(dark_scheme, 'isGroupingRow') and data.isGroupingRow:
##				# Todo: Delegate bug if NEW row; we get TreeItem, probably expected Row
##				QtGui.QItemDelegate.paint(self, painter, option, index)
##				return
		if self.gridXConfig['gradiated']:
			# Draw the gradiant (except of grouping row)
			self.drawGradient(painter, option, index)

		QtGui.QStyledItemDelegate.paint(self, painter, option, index)
		self.drawGrid(painter, option, index)

def _setCommonEditorConfig(editor, horizontalAlign):
	editor.setAlignment(horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)
	font = QtGui.QFont()
	font.setFamily("Segoe UI")
	font.setPointSize(8)
	editor.setFont(font)

class EditDelegate_mixin(object):

	def createEditor(self, parent, option, index):
		"""
		:param option: use an option with version 5 to indicate the widget
		will be put onto a form
		"""
		if not self.editable:
			return
		if index.internalPointer().isGroupingRow:
			return

		editor = self.editor(parent)

		horizontalAlign = QtCore.Qt.AlignLeft
		if self.columnConfig['datatype'] in ('float', 'int') \
		   or self.columnConfig.get('align')=='right':
			horizontalAlign = QtCore.Qt.AlignRight

		editor.setAlignment(horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)

		font = QtGui.QFont()
		font.setFamily("Segoe UI")
		font.setPointSize(9)
		editor.setFont(font)

		#editor.setAutoFillBackground(True) # ?

		#assert editor != None
		#assert isinstance(editor, (QtGui.QWidget,))
		# jj removed
		#if getattr(option, 'version')option.version != 5:
		#	editor.setAutoFillBackground(True)
		editor.editingFinished.connect(self.commitAndCloseEditor) # camelot specific. do we need this?
		return editor

	def commitAndCloseEditor(self):
		# camelot: no changes
		editor = self.sender()
		assert editor != None
		assert isinstance(editor, (QtGui.QWidget,))
		self.commitData.emit(editor)
		# * Closing the editor results in the calculator not working
		# * not closing the editor results in the virtualaddresseditor not
		#   getting closed always
		self.closeEditor.emit(editor, QtGui.QAbstractItemDelegate.NoHint)


	def setEditorData(self, editor, index):
		value = index.model().data(index, QtCore.Qt.EditRole)
		editor.set_value(value)

		#cursor = self._editor.textCursor()
		#cursor.setPosition(0)
		#cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor)

	def setModelData(self, editor, model, index):
		import qshot.qt.qthelpers as qth
		value = qth.getValue(editor)
		model.setData(index, value, QtCore.Qt.EditRole)
		#self.closeEditor.emit(editor, QtGui.QAbstractItemDelegate.NoHint)

	def updateEditorGeometry(self, editor, option, index):
		editor.setGeometry(option.rect)



class BaseDelegate(GridDelegate, EditDelegate_mixin):
	'''
	Base class for implementing custom delegates.

	Based partly on Camelot's CustomDelegate.

	class attribute specifies the editor class that should be used

	'''
	# This class is partly based on Camelot's CustomDelegate.

	editor = qshot.qgrid.editors.TextLineEditor
	_groupRow_textOffset_left = 5
	_groupRow_textOffset_top = 5
	_groupRow_height = 30
	_groupRow_color = (50,50,50)

	def paint(self, painter, option, index, data=None):

##		if self.columnConfig['name']=='hack':
##			return

		if qsconfig.LAZY_DATA_INIT:
			item = index.internalPointer()
			data = item.itemData[index.column()]
			if isinstance(data, tuple):
				#print 'do shit'
				data = item.itemData[index.column()] = data[0](*data[1])
		else:
			data = data or index.internalPointer().itemData[index.column()]

		# so i guess THIS is where the shitfick gets painted?

		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index, data)

		value = index.model().data(index, Qt.DisplayRole)#camelot_util.variant_to_pyobject(index.model().data(index, Qt.DisplayRole))

		fontColor, backgroundColor = self.getColors(painter, option, index, data)

		painter.fillRect(option.rect, backgroundColor)

		if data._columnConfig.code=='qtcolor': # hack, used by demo only
			try:
				value += ' rgb: %s, hsv: %s' % (backgroundColor.getRgb(),backgroundColor.getHsv())
			except: # hack, differnt color returns. stop returning brush or onlyP
				value += ' rgb: %s, hsv: %s' % (backgroundColor.color().getRgb(),backgroundColor.color().getHsv())
		elif data._columnConfig.code=='textColor2': # hack, used by demo only
			#try:
			value += ' ' + str(fontColor.getRgb())
			#except: # hack, differnt color returns. stop returning brush or onlyP
			#	value += ' ' + str(backgroundColor.getHsv())

		self.paintText(painter, option, index, fontColor, data, value)
		self.drawGrid(painter, option, index) # blur

		if self.gridXConfig['gradiated']:
			self.drawGradient(painter, option, index)

	def paintText(self, painter, option, index,
	              fontColor, data, text, margin_left=0, margin_right=0,
	              horizontal_align=None, vertical_align=VERTICAL_ALIGN):
		"""
		Paint unicode text into the cell. Usually called by ``paint()``.

		TODO: Better cell icon config:

		TODO: To draw an icon as part of the cell, either pass ``icon`` with just the path
		to the icon, or an iconConfig list: ::

		  { 'value': 'text',
			'iconConfig': [{
			    'icon': 'left.png',
				'rowHover': False,     # default False - only show when hovering row
				'cellHover': False,    # default False - only show when hovering cell
				'selectedOnly': False, # default False - only show on selected rows
				'align': 'left',       # default
				'offset_top': 1,       # default
				'offset_left': 1,      # default
				'rect_width': None,    # Space taken up by icon, regardless of icon size.
				#                        Use this to get the text aligned when icons have different widths.
				'width': 16,           # default is image's orignal width
				'height': 16,          # default is image's orignal width
			},{'icon': 'middle.png',
			   'align': 'middle'
			},{'icon': 'right.png',
				'align': 'right',
				'hoverOnly': True
			}]


		:arg margin_left: Additional margin to the left, to be used for icons or others. Probably decrepated.
		:arg margin_right: additional margin to the right, to be used for icons or others. Probably decrepated."""

		dark = True
		rect = option.rect
		height = rect.height()

		painter.save()
		try:
			painter.setPen(fontColor.toRgb()) # cache this! # fontColor.toRgb().red(),fontColor.toRgb().green(),fontColor.toRgb().blue()
		except:
			painter.setPen(fontColor)

		'''
		void QPainter::drawText ( const QtCore.QRectF & rectangle, const QString & text,
		                          const QTextOption & option = QTextOption() )

		Draws the given text in the rectangle specified using the option to control
		its positioning and orientation.
		By default, QPainter draws text anti-aliased.
		Note: The y-coordinate of rectangle is used as the top of the font.

		Example: painter->drawText(myOption.rect, Qt::AlignLeft |Qt::AlignVCenter| Qt::TextWordWrap, text);
		'''
		if vertical_align==Qt.AlignVCenter and not (height > 2 * self._height):
			vertical_align = Qt.AlignTop

		# todo what the hell is up with data['align']?

		if self.column['align'] == 'right' and horizontal_align is None:
			horizontal_align = Qt.AlignRight
		elif horizontal_align is None:
			horizontal_align = Qt.AlignLeft

		self._minimumWrapHeight = 28
		if height < self._minimumWrapHeight and text:
			text = text.split('\n')[0]

		if data.get('iconXXX'):
			pixmap = QtGui.QPixmap(data['iconXXX'])

			painter.drawPixmap(option.rect.x()+5,
			                   (height - pixmap.rect().height()) / 2 + option.rect.y(), pixmap)

			margin_left += pixmap.rect().width() + 10

		painter.drawText(rect.x() + 2 + margin_left,
	                     rect.y() + 2,
	                     rect.width() - 4 - (margin_left + margin_right),
	                     height - 4, # not -10, because the row might not be high enough for this
	                     vertical_align | horizontal_align,
	                     text)
		painter.restore()


	def paintBackground(self, painter, option, index, data=None,
	                    alternatingRowColors=True):
		data = data or index.internalPointer().itemData[index.column()]
		fontColor, backgroundColor = self.getColors(painter, option, index, data)
		painter.fillRect(option.rect, backgroundColor)
		self.drawGrid(painter, option, index)
		if self.gridXConfig['gradiated']:
			self.drawGradient(painter, option, index)


	def getColors(self, painter, option, index, data=None):
		'''Get background color and text color.

		Returns the appropiate row colors for alternating, selected and hovered rows automatically.

		Custom colors are specified as instances of ``qgrid.color.Color``. This handles
		alternating row colors and hover colors automatically. Custom colors can be set in two places:

		 * In the column config (``qgrid.columns.Column`` or subclasses), using
		   the ``.backgroundColor`` and ``.textColor`` attributes. This is used
		   when setting defaults for the whole column.

		 * In the data cell (``qgrid.data.Cell`` or subclasses), using
		   the ``.backgroundColor`` and ``.textColor`` attributes. This is used
		   when setting colors on a cell by cell basis.

		TODO: Callables, rules
		'''
		if data.get('textColor_YEAH'):
			# todo: I think this is totally decrepated now
			raise Exception('textColor_YEAH')
		fontColor = QtGui.QColor(*self.colors['text'].rgb)

		self.__colorWhere = 0
		data = data or index.internalPointer().itemData[index.column()]

		if data.foregroundColor:
			return fontColor, data.foregroundColor.qbrush


		self._delegatesSharedConfig['globalGridConfig']['hoverCells'] = False
		hoverCells = self._delegatesSharedConfig['globalGridConfig']['hoverCells']
		if hoverCells and (data is self.underCursor['data']) \
		   and data._columnConfig.datatype!='image' and not self.column['hoverImage']:
			# data for current row is same as what's under cursor (captured by TreeView.mouseMoveEvent)
			backgroundColor =  self.colors['hoverCells'].qcolor
			self.__colorWhere = 1

		# selected
		elif( option.state & QtGui.QStyle.State_Selected):
			#backgroundColor = option.palette.highlight()
			backgroundColor = QtGui.QBrush(QtGui.QColor(*COLORS['rowSelected'][self.dark]))
			self.__colorWhere = 2

		# hover
		elif (option.state & QtGui.QStyle.State_MouseOver):
			# show row hover color. Requires TreeView.setMouseTracking(True) to be set
			backgroundColor = self.colors['rowHover'].qbrush
			self.__colorWhere = 8

		# user specified color
		elif data['backgroundColor']:
			color = data['backgroundColor']
			self.__colorWhere = 4

			if (option.state & QtGui.QStyle.State_MouseOver):
				# mouseover; increase saturation and brightness
				color = color.mouseOver
				self.__colorWhere = 5

			elif index.row()%2==0:
				# odd row; increase brightness
				color = color.alternateRow
				self.__colorWhere = 6

			backgroundColor = color.qbrush

		# standard
		else:
			if self.alternatingRowColors:
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wromng!
					backgroundColor = self.colors['rowDark'].qbrush
					self.__colorWhere = 9
				else:
					backgroundColor = self.colors['rowLight'].qbrush
					self.__colorWhere = 10
			else:
				backgroundColor = self.colors['rowDark'].qbrush
				self.__colorWhere = 11

		return fontColor, backgroundColor


	def paintGroupRow(self, painter, option, index, data):
		""" painter(painter: QPainter, option QStyleOptionViewItem,
		            index: QModelIndex) -> None
		Repaint the top-level item to have a button-look style

		Derrived from http://new-vistrails.googlecode.com/svn/gui/module_palette.py
		GNU GPL v3
		"""
		self._groupRow_textOffset_top = 10
		self._groupRow_height = 35
		self.groupRow_lineColor = (72,100,178)

		model = index.model()
		if model.parent(index).isValid():
			self.paint(self, painter, option, index)
		else:
			x, y, w, h = option.rect.x(), option.rect.y(), \
			    option.rect.width(), option.rect.height()

			darkRect = QtCore.QRect(x, y+10, w, h-10)
			painter.fillRect(darkRect, QtGui.QColor(*self._groupRow_color))

			self._doc = QtGui.QTextDocument() # resuse?
			self._doc.setTextWidth(w)

			self._doc.setDefaultFont(option.font)
			option.displayAlignment = Qt.AlignTop

			text = model.data(index, QtCore.Qt.DisplayRole)
			self._doc.setHtml(text)

			#painter.restore()
			#painter.save()

			pen = QtGui.QPen(QtGui.QColor(*self.groupRow_lineColor)) # light if light theme
			pen.setWidthF(0.6)
			painter.setPen(pen)
			#painter.drawLine(x, h-1, w, h-1)

			lines = []
			lines.append(QtCore.QLine(x, option.rect.bottom(), w, option.rect.bottom()))
			painter.drawLines(lines)

##			text = model.data(index, QtCore.Qt.DisplayRole)
##			title, value = text.split(' <b>')
##			value, count = value.split('</b> ')
##
##
##			font = QtGui.QFont()
##			font.setBold(True)
##			painter.setFont(font)
##			ic_offset = 5
##			painter.drawText( x + ic_offset, y + 6, w, 16,
##			                  Qt.AlignLeft | Qt.AlignTop, text)


			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
			painter.save()


			# set text offset

			topLeft = option.rect.topLeft()
			topLeft = QtCore.QPoint(topLeft.x()+self._groupRow_textOffset_left,
			                        topLeft.y()+self._groupRow_textOffset_top)
			painter.translate(topLeft)#, option.rect.top());
			painter.setClipRect(option.rect.translated(-option.rect.topLeft()))

			dl = self._doc.documentLayout()
			self._doc.documentLayout().draw(painter, ctx)

			painter.restore()


	def sizeHint(self, option, index):
		if index.internalPointer().isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)
		return QtCore.QSize(1, self._delegatesSharedConfig['rowHeight'])


	def sizeHint_groupRow(self, option, index):
		""" sizeHint(option: QStyleOptionViewItem, index: QModelIndex) -> None
		Take into account the size of the top-level button

		"""
		return QtCore.QSize(1, self._groupRow_height)
		#return (QtGui.QItemDelegate.sizeHint(self, option, index) +
		#		QtCore.QSize(2, 2))
		return super(BaseDelegate, self).sizeHint(option, index) + QtCore.QSize(2, 2)



class HtmlDelegate(BaseDelegate):
	'''Handles drawing html *and* word wrapped plain text'''
	_minimumWrapHeight = 28
	def paintText(self, painter, option, index, fontColor, data, text):
		rect = option.rect
		width, height = rect.width(), rect.height()
		if hasattr(self, 'textDocument_class'):
			self._doc = self.textDocument_class()
		else:
			self._doc = QtGui.QTextDocument() # resuse?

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

		cursor = self._editor.textCursor()
		cursor.setPosition(0)
		cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor)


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
		spinBox.setValue(value)

	def setModelData(self, spinBox, model, index):
		spinBox.interpretText()
		value = spinBox.value()
		model.setData(index, value, QtCore.Qt.EditRole)

	def updateEditorGeometry(self, editor, option, index):
		editor.setGeometry(option.rect)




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


class HtmlBoxDelegate(BaseDelegate):
	pixmaps = {}
	cellcolor = '3c3c3c'

	def __init__(self, parent=None, imageWidth=200, imageHeight=None,
	             imageRatio = None,
	             alternatingRowColors=False, **kwargs):
		super(HtmlBoxDelegate, self).__init__(parent, alternatingRowColors=alternatingRowColors,
		                                      **kwargs)

		self.imageRatio = imageRatio or 1.7777777777777 # 16:9
		self.setDimensions(imageWidth)
		self.thumbnailSizes = thumbnail_sizes[:]
		self.thumbnailSizes.reverse()
		self.editable = False

		self.gridXConfig['showColumnBorders'] = True

	def setDimensions(self, imageWidth):
		self.imageWidth = imageWidth

		self.imageHeight= int((imageWidth/self.imageRatio))

		self.totalWidth = self.imageWidth + 10
		self.totalHeight = self.imageHeight + 30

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

			return

		data = item.itemData

		self.paintBackground(painter, option, index)
		rect = option.rect
		rect = QtCore.QRect(rect.left(), rect.top(), 111, 88)

		imageColumns = [c for c in model.COLUMNS if c['datatype']=='image']
		doc = QtGui.QTextDocument(self)

		if imageColumns:
			img = item.get(imageColumns[0]['name'])['value']
			if img and img!='Loading...': # decrepate Loading...
				if '%' in img:
					img = img % self.getThumbnailSize(self.imageWidth)

				if img not in self.pixmaps:
					#pixmap = QPixmap(img)
					pixmap = QtGui.QPixmap(img)
					self.pixmaps[img] = [pixmap, pixmap.width()]#(pixmap, pixmap.width(), pixmap.height())
				#else:
				#	pixmap = self.pixmaps[img]

				#print img, self.pixmaps[img]

				if not self.pixmaps[img][1]:
					self.pixmaps[img][1] = self.pixmaps[img][0].width()

				if not self.pixmaps[img][1]:
					#else:
					##					icon = qicons.ICONS + '/icons/1pix.png'
					##					url = 'file:///' + icon
					##					pixmap = icon.getQPixmap()
					html = item.get('name')['value']
				else:
					if self.imageWidth < 80:
						# todo: refactor this; needs its own delegate
						url = 'file:///'+img
						pixmap = self.pixmaps[img][0]

						doc.addResource(QtGui.QTextDocument.ImageResource,
							            QtCore.QUrl(url), pixmap)
						hex_42 = '2a2a2a'
						hex_60 = '3c3c3c'
						hex_68 = '444444'
						bgcolor = 'BGCOLOR="#%s"' % self.cellcolor
						bgcolor = ''
						html = '<img src="%(url)s" width=%(imageWidth)i>' \
						    % {'url': url,
						       'imageWidth': self.imageWidth-0,
						       'imageHeight': self.imageHeight}

					else:
						# todo: refactor this; needs its own delegate
						url = 'file:///'+img
						pixmap = self.pixmaps[img][0]

						doc.addResource(QtGui.QTextDocument.ImageResource,
							            QtCore.QUrl(url), pixmap)
						hex_42 = '2a2a2a'
						hex_60 = '3c3c3c'
						hex_68 = '444444'
						bgcolor = 'BGCOLOR="#%s"' % self.cellcolor
						bgcolor = ''
						html = '''
						<table border="0" padding=1 cellpadding=6>
							<tr>
							    <td align=center valign=center %(bgcolor)s> <img src="%(url)s" width=%(imageWidth)i> <br>
							    %(text)s
							</tr>
						</table>''' % {'url': url,
							           'imageWidth': self.imageWidth-10,
							           'imageHeight': self.imageHeight,
							           'text': item.get('name')['value'],
						           'bgcolor': bgcolor}
			else:
				html = '''
                <table border="0">
                    <tr>
                        <td align=center valign=center>%(url)s
                        <br>%(text)s
                    </tr>
                </table>''' % {'url': '',
							   'imageWidth': self.imageWidth-10,
							   'imageHeight': self.imageHeight,
							   'text': item.get('name')['value']}

			## TDODOD: FIX TOOLTIP
			#self.setTooltip(item)

			doc.setHtml(html)
			doc.setTextWidth(option.rect.width())
			ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

			painter.save()
			painter.translate(option.rect.topLeft());
			painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
			dl = doc.documentLayout()
			dl.draw(painter, ctx)
			painter.restore()


	def _tip(self, k, v):
		return '<tr><td><b>%s:</b></td><td>%s</td></tr>' % (k, v)

	def setTooltip(self, item):
		values = dict([(d['name'], d['value']) for d in item.itemData])
		data = dict([(d['name'], d) for d in item.itemData])
		name = values['name']

		if 'lighting_camera' in values:# temp entity type hack
			tooltips = [
			    self._tip('Name',     values['name']),
			    self._tip('Animator', values['animator']),
			    self._tip('Camera',   values['lighting_camera']),
			    self._tip('Cam Ass',  values['camera_assistant']),
			    self._tip('Tech',     values['tech']),
			    self._tip('Notes',    values['notes'])]
		else:
			tooltips = [
			    self._tip('Name',       values['name']),
			    self._tip('Cut In/out', '%s-%s' % (values['cut_in'], values['cut_out'])),
			    self._tip('Duration',   '%s frames<br>%s seconds' % (values['cut_duration'], values['seconds'])),
			    ]#self._tip('Maya Scene',  values['scene'])]
			if values.get('scene'):
				tooltips.append(self._tip('Maya Scene',  values['scene']))

		item.itemData[0]['tooltip'] = '<table>%s</table>' % ''.join(tooltips)


	def sizeHint(self, option, index):
		if self.imageWidth < 80:
			self.gridXConfig['showColumnBorders'] = False
			return QtCore.QSize(self.totalWidth-4, self.totalHeight - 24)
		self.gridXConfig['showColumnBorders'] = True
		return QtCore.QSize(self.totalWidth, self.totalHeight)


class ImageDelegate(BaseDelegate):

	def __init__(self, parent, height=666, imageSize=64, sizes=None, **kwargs):
		BaseDelegate.__init__(self, parent, **kwargs)
		self.imageSize = imageSize
		self.sizes = sizes
		self.HEIGHT = height
		self.width = 64
		self.height = height

	def setImageSize(self, size, width):
		self.imageSize = size
		self.columnWidth = width

	def paint(self, painter, option, index, data=None, pth=''):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		data = data or index.internalPointer().itemData[index.column()]

		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index, data)

		pth = pth or data['value']

		if not pth:
			return super(ImageDelegate, self).paint(painter, option, index, data)

		self.paintBackground(painter, option, index)

		if (data is self.underCursor['data']) and self.column['hoverImage']:
			# alternate image to show when mouse is over row
			pth = self.column['hoverImage']

		if data._columnConfig.datatype in ('icon', 'bool'):
			pixmap = QtGui.QPixmap(pth)
			# icons are non-resizable images. Just draw it - TODO: handle rezize

			# align middle
			# painter.drawPixmap((option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x(),
			#                   (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y(), pixmap)

			# align top
			# option.rect.y() is Y position relative to start of visible grid
			if self.column.get('valign')=='top':
				offset = self.column.get('offset_top', 5)
				painter.drawPixmap((option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x(),
					               offset + option.rect.y(), pixmap)
			else:
				# valign center
				painter.drawPixmap((option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x(),
					               (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y(), pixmap)

		else:
			if '%' in pth: # elif sizes
				# Using multiple resolutions. The View will have decided the best
				# one for current column width
				pth = pth % self._delegatesSharedConfig['thumbSize']

			pixmap = QtGui.QPixmap(pth) # shold we store this somewhere or keep redrawing?

			rect = QtCore.QRect(option.rect.left(),
			                    option.rect.top(),
			                    self._delegatesSharedConfig['thumbnailWidth'],
			                    self._delegatesSharedConfig['rowHeight'])

			painter.drawPixmap(rect, pixmap)
			pen = QtGui.QPen(Qt.transparent)
			pen.setWidth(3)
			painter.setPen(pen)
			painter.drawRect(rect)

			# CONFIG.debug['show_thumbnailpath_tooltip']
			if 'jj' in __file__:
				data['tooltip'] = 'rect.left/top: %s/%s - w/h: %i/%i<br>%s' \
				    % (option.rect.left(), option.rect.top(),
				       self._delegatesSharedConfig['thumbnailWidth'],
				       self._delegatesSharedConfig['rowHeight'], pth)


	def sizeHint(self, option, index):
		data = index.internalPointer().itemData[index.column()]
		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		if data._columnConfig.datatype=='icon':
			pixmap = QPixmap(data['value'])
			return QtCore.QSize(pixmap.rect().width() + 5, pixmap.rect().height() + 5)
		return QtCore.QSize(1, self._delegatesSharedConfig['rowHeight'])

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable


class CheckBoxDelegate(ImageDelegate):
	iconOn  = qicons.gui.checkbox_tiny_on
	iconOff = qicons.gui.checkbox_tiny_off

	def paint(self, painter, option, index):
		data = index.internalPointer().itemData[index.column()]
		icon = self.iconOff
		if data['value']:
			icon = self.iconOn
		super(CheckBoxDelegate, self).paint(painter, option, index, data, icon)

	def sizeHint(self, option, index):
		data = index.internalPointer().itemData[index.column()]
		if data['isGroupingRow']: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		return QtCore.QSize(1, 20)


class EntityDelegate(HtmlDelegate):
	def paint(self, painter, option, index):
		model = index.model()
		item = index.internalPointer()
		data = item.itemData[index.column()]
		raw = data['_cell']

		self.paintBackground(painter, option, index)

		if not raw or raw == 'no data':
			return

		rect = option.rect
		rect = QRect(rect.left(), rect.top(), 111, 88)

		doc = QtGui.QTextDocument(self)

		html = []
		for e in raw:
			if 'status_list' in e:
				img = status_icons.get(e['status_list'])
				if img:
					url = 'file:///' + img
					pixmap = QPixmap(img)
					doc.addResource(QtGui.QTextDocument.ImageResource, QUrl(url), pixmap)

					html.append('<img src="%s">%s</img>' % (url, e['name']))
				else:
					html.append(e['name'])
			else:
				html.append(e['name'])


		doc.setHtml(', '.join(html))
		doc.setTextWidth(option.rect.width())
		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		painter.save()
		painter.translate(option.rect.topLeft());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = doc.documentLayout()
		dl.draw(painter, ctx)
		painter.restore()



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
		fontColor, backgroundColor = self.getColors(painter, option, index)
		painter.fillRect(option.rect, backgroundColor)
		painter.restore()

		# minimalist Windows 8 style progressbar
		bar = QProgressBar();

		bar.resize(option.rect.size());
		bar.setMinimum(0);
		bar.setMaximum(100);
		bar.setValue(value);
		bar.font().setBold(False)
		font = QFont()
		font.setBold(False)
		bar.setFont(font)
		bar.text = ''
		bar.setTextVisible(False)


		bg = backgroundColor.color()
		# http://thesmithfam.org/blog/2009/10/13/cool-qprogressbar-stylesheet/
		bar.setStyleSheet('''
	    QProgressBar {
	        border: none;
	        text-align: top;
	        padding: 1px;
	        background: none;
	        width: 15px;
	        background: rgb(%s, %s, %s)
	    }
	    QProgressBar::chunk {
	        background: #87CEFA;
	        border-top-right-radius: 3px;
	        border-bottom-right-radius: 3px;
	        border: None;
	    }
	    ''' % (bg.red(), bg.green(), bg.blue()))

		painter.save();
		painter.translate(option.rect.topLeft());
		bar.render(painter);
		painter.restore()

		self.paintText(painter, option, index, fontColor, data, value,
	                  horizontal_align=Qt.AlignHCenter)

		self.drawGrid(painter, option, index)


class LinkItemDelegate(QtGui.QItemDelegate):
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