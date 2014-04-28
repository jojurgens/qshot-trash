#!/usr/bin/python
# -*- coding: utf-8-*-
'''
http://www.qtcentre.org/threads/16364-row-height-with-QTreeView-and-delegates

I'm not sure if there is a better way of doing this, but your
MyDelegate::sizeHint() will be leaking memory if you do not delete the editor
after calling its sizeHint(). Usually view takes this responsibility but you
are not returning the editor to the view.
'''

import qshot.config as qsconfig
from qshot.qgrid._import_modules import *

from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.color import Color2
import qshot.qt.icons as qicons
import qshot.qgrid.editors
from qshot.qgrid.config import colors as COLORS


class GridDelegate(QtGui.QStyledItemDelegate):
	'''
	Provides a simple way to draw grids for trees

	Derrived from blurdev.gui.delegates.griddelegate. Setters, getters and editor
	functionality have been removed.
	'''
	_pixmapCache = QtGui.QPixmapCache

	def __init__(self, parent,
	             gridXConfig = None,
	             delegatesSharedConfig = None,
	             #delegatesSharedConfig__dict = None,
	             editable = True,
	             #alternatingRowColors = True,
	             minimumHeight = None,
	             underCursor = None,
	             colors = None,
	             dark = None,
	             gradiated = None,
	             **kwargs):
		QtGui.QStyledItemDelegate.__init__(self, parent)
		self.DICT = self.__dict__
		self.CALLS = 0

		if dark is None:
			dark = dark_scheme()

		self._delegatesSharedConfig = delegatesSharedConfig


		self.GRIDCONFIG = delegatesSharedConfig.copy()#__dict#.copy()
		#if alternatingRowColors is not None:
		#	self.GRIDCONFIG['alternatingRowColors'] = alternatingRowColors
		self.GRIDCONFIG['editable'] = editable
		self.GRIDCONFIG['minimumHeight'] = minimumHeight
		self.GRIDCONFIG['minimumHeight'] = minimumHeight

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
		#self._delegatesSharedConfig['hoverCells'] = True

		self.editable = editable
		self.hoverImage = QtGui.QPixmap(r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\gui\resources\icons\help.jpg')

		self.minimumHeight = minimumHeight

		self.columnConfig =  kwargs
		self.column = kwargs
		#self.alternatingRowColors = alternatingRowColors

##		font_metrics = QtGui.QFontMetrics(QtGui.QApplication.font())
##		self._height = font_metrics.lineSpacing() + 10
##		self._width = font_metrics.averageCharWidth() * 200

		self.setScheme(colors, dark, gradiated)

		#self.destroyed.connect(self.aboutToBeDestroyed)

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


	def drawGrid(self, painter, option, index, drawTopGridLine=False):
		""" draw grid lines for this item """
		# this is ridiculous: refactor  - self._delegatesSharedConfig['showGridLines']
##		if not self._delegatesSharedConfig['showGridLines']:
##			return
		if not self.GRIDCONFIG['showGridLines']:
			return

		data = index.model().data(index, Qt.UserRole)
		painter.setBrush(Qt.NoBrush)
		painter.setPen(self.gridXConfig['gridPen'])

		# draw the lines
		lines = []
		rect = option.rect

		# add the column line
		if self.gridXConfig['showColumnBorders']:
			lines.append(QtCore.QLine(rect.right(), rect.y(), rect.right(), rect.bottom()))

		# determine if this line should be drawn to the 0 mark
		x = rect.x()
		if not ((self.gridXConfig['showTree'] and self.gridXConfig['showColumnBorders']) or index.column()):
			x = 0
		elif not index.column() and x:
			lines.append(QtCore.QLine(x, rect.y(), x, rect.bottom()))

		# add the bottom line
		if (self.gridXConfig['showBottomBorder']):
			lines.append(QtCore.QLine(x, rect.bottom(), rect.right(), rect.bottom()))
		if drawTopGridLine:
			lines.append(QtCore.QLine(x, rect.y(), rect.right(), rect.y()))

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
		self.eeditor = self.editor(parent,
	                               completer=self.column.get('completer'))

		horizontalAlign = QtCore.Qt.AlignLeft
		if self.columnConfig['datatype'] in ('float', 'int') \
		   or self.columnConfig.get('align')=='right':
			horizontalAlign = QtCore.Qt.AlignRight

		self.eeditor.setAlignment(horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)

		font = QtGui.QFont()
		font.setFamily("Segoe UI")
		font.setPointSize(9)
		self.eeditor.setFont(font)

		#self.eeditor.setAutoFillBackground(True) # ?

		#assert self.eeditor != None
		#assert isinstance(self.eeditor, (QtGui.QWidget,))
		# jj removed
		#if getattr(option, 'version')option.version != 5:
		#	self.eeditor.setAutoFillBackground(True)
		self.eeditor.editingFinished.connect(self.commitAndCloseEditor) # camelot specific. do we need this?
		return self.eeditor


	def commitAndCloseEditor(self):
		#camelot: editor = self.sender()
		#camelot: assert editor != None
		#camelot: assert isinstance(editor, (QtGui.QWidget,))
		self.commitData.emit(self.eeditor)
		# * Closing the editor results in the calculator not working
		# * not closing the editor results in the virtualaddresseditor not
		#   getting closed always
		self.closeEditor.emit(self.eeditor, QtGui.QAbstractItemDelegate.NoHint)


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

		item = index.internalPointer()
		if qsconfig.LAZY_DATA_INIT:
			data = item.itemData[index.column()]
			if isinstance(data, tuple):
				#print 'do shit'
				data = item.itemData[index.column()] = data[0](*data[1])
		else:
			data = data or index.internalPointer().itemData[index.column()]

		# so i guess THIS is where the shitfick gets painted?

		if item.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index, data)

		value = index.model().data(index, Qt.DisplayRole)#camelot_util.variant_to_pyobject(index.model().data(index, Qt.DisplayRole))

		fontColor, backgroundColor = self.getColors(painter, option, index, data)

		painter.fillRect(option.rect, backgroundColor)

##		if data._columnConfig.code=='qtcolor': # hack, used by demo only
##			try:
##				value += ' rgb: %s, hsv: %s' % (backgroundColor.getRgb(),backgroundColor.getHsv())
##			except: # hack, differnt color returns. stop returning brush or onlyP
##				value += ' rgb: %s, hsv: %s' % (backgroundColor.color().getRgb(),backgroundColor.color().getHsv())
##		elif data._columnConfig.code=='textColor2': # hack, used by demo only
##			#try:
##			value += ' ' + str(fontColor.getRgb())
##			#except: # hack, differnt color returns. stop returning brush or onlyP
##			#	value += ' ' + str(backgroundColor.getHsv())

		self.paintText(painter, option, index, fontColor, data, value)
		self.drawGrid(painter, option, index) # blur

		if self.gridXConfig['gradiated']:
			self.drawGradient(painter, option, index)


	def paintEmptyCell(self, painter, option, index):
		fontColor, backgroundColor = self.getColors(painter, option, index)
		painter.fillRect(option.rect, backgroundColor)
		self.drawGrid(painter, option, index)


	def paintText(self, painter, option, index,
	              fontColor, data, text, margin_left=0, margin_right=0,
	              horizontal_align=None, vertical_align=Qt.AlignTop):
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
	                    alternatingRowColors=-1, drawTopGridLine=False, hover=True):
		#painter.save()
		data = data or index.internalPointer().itemData[index.column()]
		fontColor, backgroundColor = self.getColors(painter, option, index, data,
		                                            alternatingRowColors, hover)
		painter.fillRect(option.rect, backgroundColor)
		self.drawGrid(painter, option, index, drawTopGridLine)
		if self.gridXConfig['gradiated']:
			self.drawGradient(painter, option, index)
		#painter.restore()


	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		'''Get background color and text color.

		Returns the appropiate row colors for alternating, selected and hovered
		rows automatically.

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
		fontColor = QtGui.QColor(*self.colors['text'].rgb)

		self.__colorWhere = 0
		data = data or index.internalPointer().itemData[index.column()]

		if isinstance(data, dict):
			# version_latest error wtf
			return fontColor, QtGui.QBrush(QtGui.QColor('red'))

		if data.foregroundColor:
			return fontColor, data.foregroundColor.qbrush

##		if self._delegatesSharedConfig['gridDefaults']['hoverCells'] \
##		   and (data is self.underCursor['data']) \
##		   and data._columnConfig.datatype!='image' \
##		   and not self.column['hoverImage']:
##			# data for current row is same as what's under cursor (captured by TreeView.mouseMoveEvent)
##			backgroundColor =  self.colors['hoverCells'].qcolor
##			self.__colorWhere = 1

		# selected
		elif self.GRIDCONFIG['highlightSelectedRow']\
		     and (option.state & QtGui.QStyle.State_Selected):
			#backgroundColor = option.palette.highlight()
			backgroundColor = QtGui.QBrush(QtGui.QColor(*COLORS['rowSelected'][self.dark]))
			if index.row()%2==0:
				backgroundColor = Color2(COLORS['rowSelected'][self.dark]).hsvChange(0, 10, 15)
				backgroundColor = backgroundColor.qbrush
			self.__colorWhere = 2

		# hover
		elif self.GRIDCONFIG['hoverRows']\
			 and hover is not False\
		     and (option.state & QtGui.QStyle.State_MouseOver)\
		     and not (isinstance(data.value, dict) and 'filmstrip' in data.value):
			# show row hover color. Requires TreeView.setMouseTracking(True) to be set
##			#HACK
##			if isinstance(data.value, dict) and 'filmstrip' in data.value:
##				pass
##			else:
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
			if alternatingRowColors==-1:
				alternatingRowColors = self.GRIDCONFIG['alternatingRowColors']
			if alternatingRowColors:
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


	def isUnderCursor(self, index):
		return self.underCursor['index'] and\
			   (index.row(), index.column()) ==\
			   (self.underCursor['index'].row(), self.underCursor['index'].column())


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
		#return super(BaseDelegate, self).sizeHint(option, index) + QtCore.QSize(2, 2)

