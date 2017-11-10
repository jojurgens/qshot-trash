#!/usr/bin/python
# -*- coding: utf-8-*-
'''
http://www.qtcentre.org/threads/16364-row-height-with-QTreeView-and-delegates

I'm not sure if there is a better way of doing this, but your
MyDelegate::sizeHint() will be leaking memory if you do not delete the editor
after calling its sizeHint(). Usually view takes this responsibility but you
are not returning the editor to the view.
'''
import datetime as dt
import time

import qshot
import qshot.config as qsconfig
import qshot.configg.gui as qshot_guiconfig
import qshot._compat as compat

from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.color import Color2
import qshot.icons2 as qicons

from _import_modules import *
import editors as qgrid_editors

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)



TIMING = {
    '__init__': [0, 0],
    'drawGrid': [0, 0],
    'BaseDelegate.paint': [0, 0],
    'BaseDelegate.paintText': [0, 0],
    'BaseDelegate.paintBackground': [0, 0],
    'BaseDelegate.getColors-refactor': [0, 0],
    'BaseDelegate.getColors': [0, 0]
}

class GridDelegate(QtGui.QStyledItemDelegate):
	'''
	Provides a simple way to draw grids for trees

	Derived from blurdev.gui.delegates.griddelegate. Setters, getters and editor
	functionality have been removed.
	'''
	__debug = register_logger(_LOGNAME+'GridDelegate').debug
	_pixmapCache = QtGui.QPixmapCache
	def __init__(self, parent,
		         columnSingle = None,
		         delegateConfig = None,
		         editable = True,
		         minimumHeight = None,
		         underCursor = None,
		         colors = None,
		         dark = None,
		         **swallow):
		if TIMING:
			tm = time.time()
		if TIMING:
			TIMING['BaseDelegate.getColors-refactor'][0] += 1
			TIMING['BaseDelegate.getColors-refactor'][1] += time.time()-tm

		QtGui.QStyledItemDelegate.__init__(self, parent)
		self.DICT = self.__dict__
		self.CALLS = 0

		self.delegateConfig = delegateConfig
		self.columnSingle = columnSingle
		self.underCursor = underCursor
		self.editable = editable
		self.hoverImage = QtGui.QPixmap(r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\gui\resources\icons\help.jpg')
		self._transparent_png = qicons.gui.transparent.getQPixmap()

		self.setScheme(colors, dark)

		self._gridPen = QtGui.QPen(Qt.SolidLine)
		self._gridPen.setColor(self._CACHED_COLORS['gridLines'].qcolor)

		self.destroyed.connect(self.aboutToBeDestroyed)
		self.closeEditor.connect(self._onCloseEditor) # Prevent crashes due to "delete loops - huh?

		self._gridPen = QtGui.QPen(Qt.SolidLine)

		if TIMING:
			TIMING['__init__'][1] += time.time()-tm

	def aboutToBeDestroyed(self):
		""" Prevent crashes due to "delete loops" """ # huh?
		raise Exception('breakpoint')
		try:
			self.gridXConfig['delegate'] = None
		except Exception as err:
			print 'GridDelegate.aboutToBeDestroyed() -', err

	def setScheme(self, colors=None, dark=None):
		self.dark = 'dark' in qshot._color_scheme()
		gridColors = qshot_guiconfig.look['colors']['grid']

		self._CACHED_COLORS = {
			'rowVerticalSelect': Color2(gridColors['rowSelected']).hsvChange(0, 20, 0),
			'rowVerticalSelectDark': Color2(gridColors['rowSelected']).hsvChange(0, 20, 10),
			'rowSelected':     Color2(gridColors['rowSelected']),
			'rowSelectedDark': Color2(gridColors['rowSelected']).hsvChange(200, 0, 10),
			'rowHover':        Color2(gridColors['rowHover']),
			'fontColor':       Color2(gridColors['text']).qcolor.toRgb(),
			'fontQColor':      Color2(gridColors['text']).qcolor,
			'textDimmed':      QtGui.QColor(175,175,175),

			'rowLightRefactor': Color2(gridColors['rowLight']),
			'rowDarkRefactor':  Color2(gridColors['rowDark']),
			'gridLines':        Color2(gridColors['gridLines']),
			'textDimmed':       QtGui.QColor(175,175,175),
			'veryDimmed':       QtGui.QColor(140,140,140)
		}
		self._CACHED_COLORS['rowSelected_hover']     = self._CACHED_COLORS['rowSelected'].hsvChange(0, 10, 23)
		self._CACHED_COLORS['rowSelectedDark_hover'] = self._CACHED_COLORS['rowSelectedDark'].hsvChange(0, 10, 23)


	def cachedColors(self, color=''):
		if color=='font_QColor':
			return QtGui.QColor(222,222,222)
		try:
			if color:
				return self._CACHED_COLORS[color]
			else:
				return self._CACHED_COLORS
		except:
			return


	def drawGrid(self, painter, option, index, drawTopGridLine=False):
		""" draw grid lines for this item """
		if QtGui.qt5:
			return
		if not self.delegateConfig['showGridLines']:
			return
		if TIMING:
			tm = time.time()

		painter.setBrush(Qt.NoBrush)

		pen = QtGui.QPen(self._CACHED_COLORS['gridLines'].qcolor)
		painter.setPen(pen)
		#painter.setPen(self._gridPen)

		# draw the lines
		lines = []
		rect = option.rect

		SOLAN = False
		if SOLAN:
			rect = QtCore.QRect(rect.x(), rect.y()+2,
						        rect.width()-2, rect.height()-4)
		# add the column line
		if self.delegateConfig['showColumnBorders']:
			lines.append(QtCore.QLine(rect.right(), rect.y(), rect.right(), rect.bottom()))

		# determine if this line should be drawn to the 0 mark
		x = rect.x()
		if not ((self.delegateConfig['showTree'] \
				 and self.delegateConfig['showColumnBorders']) or index.column()):
			x = 0
		elif not index.column() and x:
			lines.append(QtCore.QLine(x, rect.y(), x, rect.bottom()))

		# add the bottom line
		self.delegateConfig['showBottomBorder'] = SOLAN
		if (self.delegateConfig['showBottomBorder']):
			lines.append(QtCore.QLine(x, rect.bottom(), rect.right(), rect.bottom()))
		if drawTopGridLine or SOLAN:
			lines.append(QtCore.QLine(x, rect.y(), rect.right(), rect.y()))

		painter.drawLines(lines)
		if TIMING:
			TIMING['drawGrid'][0] += 1
			TIMING['drawGrid'][1] += time.time()-tm


	def paint(self, painter, option, index): # hmm.. always overridden
		""" draw the delegate and the grid """
		# http://stackoverflow.com/questions/7175333/howto-create-delegate-for-qtreewidget
####		if self.gridXConfig['parentIsGrouped']:
####			data = index.internalPointer()
##			if hasattr(dark_scheme, 'isGroupingRow') and data.isGroupingRow:
##				# Todo: Delegate bug if NEW row; we get TreeItem, probably expected Row
##				QtGui.QItemDelegate.paint(self, painter, option, index)
##				return

		QtGui.QStyledItemDelegate.paint(self, painter, option, index)
		self.drawGrid(painter, option, index)

	#---------------------------------------------------------------------------

	def __editing(self): pass

	def createEditor(self, parent, option, index):
		self.__debug('')
		item = index.internalPointer()

		if item.columnConfig(index).code == 'value' \
		   and item._sourceData_['entity_type'] == 'Config'\
		   and item._sourceData_['datatype'] == 'list':
			value = item.getRowCellValue(index).split(',')
			from qshot.qt.widgets.editDataTable import DataTableDialog
			self.editWidget = DataTableDialog(parent, value)
			self.editWidget.show()

			def whenDOne(x):
				self.parent().model().setData(index, u','.join(x), QtCore.Qt.EditRole)
			self.editWidget.finished.connect(whenDOne)
			return

		if not self.columnSingle:
			return
		if self.columnSingle.datatype in ('filmstrip','thumbnail', 'bool'):
			return
		if self.columnSingle.showMenuOnDoubleClick:
			return
		if not self.editable and self.columnSingle.datatype == 'bool':
			return
		if item.isGroupingRow:
			return

		if getattr(self.columnSingle, 'copyable', True) is False:
			# huh:
			# not documented; dont allow copting text (when filed is entity hash)
			return

		if self.delegateConfig['rowHeight'] > 35:
			self.eeditor = qgrid_editors.PlainTextEditor(parent,
						                                 self.columnSingle.lineBreaks,
						                                 readOnly = not self.editable)
		else:
			self.eeditor = qgrid_editors.TextLineEditor(parent,
						                                readOnly = not self.editable)
			self._setEditorAlignment()
		self.parent().isEditing = True # must be included in all createEditor methods
		return self.eeditor

	def _setEditorAlignment(self):
		horizontalAlign = QtCore.Qt.AlignLeft
		if self.columnSingle['datatype'] in ('float', 'int'):
			# pointless, we use SpinBoxDelegate for this - no wait, not for floats yet!
			horizontalAlign = QtCore.Qt.AlignRight
		elif self.columnSingle.get('align')=='right':
			horizontalAlign = QtCore.Qt.AlignRight

		self.eeditor.setAlignment(
			horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)


	"""
		#if getattr(option, 'version')option.version != 5:
		#	self.eeditor.setAutoFillBackground(True)
		#self.eeditor.editingFinished.connect(self.commitAndCloseEditor) # camelot specific. do we need this?
		return self.eeditor


	def commitAndCloseEditor(self):
		#camelot: editor = self.sender()
		#camelot: assert editor != None
		#camelot: assert isinstance(editor, (QtGui.QWidget,))
		self.__debug('')
		print 'commitAndCloseEditor > commitData', self.eeditor
		self.commitData.emit(self.eeditor)
		# * Closing the editor results in the calculator not working
		# * not closing the editor results in the virtualaddresseditor not
		#   getting closed always
		# jj: jan2014 - EditDelegateMixin raises OR CRASHES on commitAndCloseEditor()
		# if editor is unexpected type
		try:
			print 'closeEditor',self.eeditor, type(self.eeditor)
			self.closeEditor.emit(self.eeditor, QtGui.QAbstractItemDelegate.NoHint)
		except Exception as err:
			print 'EditDelegateMixin ERROR: ', err
	"""

	def _onCloseEditor(self, editor, endEditHint):
		self.parent().isEditing = False

	def setEditorData(self, editor, index):
		self.__debug('')
		value = index.model().data(index, QtCore.Qt.EditRole)
		if not value and not self.editable:
			value = index.model().data(index, QtCore.Qt.DisplayRole)
		if self.eeditor._editing:
			return

		if value is None: # original db field is NULL
			value = ''

		editor.setValue(value)

##		cursor = self._editor.textCursor()
##		cursor.setPosition(0)
##		cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor)

	def setModelData(self, editor, model, index):
		self.__debug('')
		if qsconfig.PRINT_SETTING_DATA:
			print '\n$edit: setModelData'

		if not self.editable:
			return
		value = self.eeditor.getValue()
		if not value and self.columnSingle.code == 'code':
			# temp bugfix when accidentally showing edtor on code column
			# todo: have validators and shit
			print 'Cannot set code to nada'
			return
		model = model or self.parent().model()
		model.setData(index, value, QtCore.Qt.EditRole)
		if hasattr(self.eeditor, 'afterSetModelData'):
			self.eeditor.afterSetModelData(index, value)

##		self.closeEditor.emit(editor, QtGui.QAbstractItemDelegate.NoHint)


	def updateEditorGeometry(self, editor, option, index):
		self.__debug('')
		editor.setGeometry(option.rect)

class EditDelegate_mixin(object):
	pass

class BaseDelegate(GridDelegate, EditDelegate_mixin):

	def _debug_info(self, detailed=True):
		return self.parent()._debug_info()
		
	def getData(self, index, cellOnly=False):
# fastgrid----------------------------------------------------------------------
		"""Equivalent to
		``data = data or index.internalPointer().itemData[index.column()]``,
		but also replaces placeHolder cells."""
		item = index.internalPointer()

		if item.isGroupingRow:
			return item, None

		cell = item.getRowCell(index.column(), eager=True)
		if cellOnly:
			return cell
		else:
			return item, cell
# /end fastgrid-----------------------------------------------------------------

	def paint(self, painter, option, index):
		if TIMING:
			tm = time.time()
		# Avoid ugly stipled selection border
		option.state &= ~QtGui.QStyle.State_HasFocus

		item, cell = self.getData(index)
##		if not cell:
##			painter.drawText(option.rect, Qt.AlignLeft | Qt.AlignTop,
##			                        'Fuck you 389378')
		if not data['isGroupingRow']:
			_debug_id = data._rowSourceData.get('ID')
		else:
			_debug_id =  'isGroupingRow'
##			return

		if item.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index, cell)

		fontColor, backgroundColor = self.getColors(painter, option, index, cell)
		painter.fillRect(option.rect, backgroundColor)

		self.paintText(painter, option, index, cell, fontColor, cell.value_display)
		self.drawGrid(painter, option, index) # blur
		#option.state &= ~QtGui.QStyle.State_HasFocus # fuck you, qt
		if TIMING:
			TIMING['BaseDelegate.paint'][0] += 1
			TIMING['BaseDelegate.paint'][1] += time.time()-tm


	'''

##		option.state &= ~QtGui.QStyle.State_HasFocus
##		style = QtGui.QApplication.style()
##		style.drawControl( QtGui.QStyle.CE_ItemViewItem, option, painter)
	# https://github.com/hlamer/qutepart/blob/master/qutepart/htmldelegate.py
	def paint(self, painter, option, index):
		"""QStyledItemDelegate.paint implementation
		"""
		QStyle = QtGui.QStyle
		option.state &= ~QStyle.State_HasFocus  # never draw focus rect

		options = QtGui.QStyleOptionViewItemV4(option)
		self.initStyleOption(options,index)

		style = QtGui.QApplication.style() if options.widget is None else options.widget.style()

		doc = QtGui.QTextDocument(self)
		doc.setDocumentMargin(1)
		doc.setHtml(options.text)
		if options.widget is not None:
			doc.setDefaultFont(options.widget.font())
		#  bad long (multiline) strings processing doc.setTextWidth(options.rect.width())

		options.text = ""
		style.drawControl(QtGui.QStyle.CE_ItemViewItem, options, painter);

		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		# Highlighting text if item is selected
		if option.state & QtGui.QStyle.State_Selected:
			ctx.palette.setColor(QtGui.QPalette.Text,
			                     option.palette.color(QtGui.QPalette.Active, QtGui.QPalette.HighlightedText))

		textRect = style.subElementRect(QtGui.QStyle.SE_ItemViewItemText, options)
		painter.save()
		painter.translate(textRect.topLeft())
		"""Original example contained line
			painter.setClipRect(textRect.translated(-textRect.topLeft()))
		but text is drawn clipped with it on kubuntu 12.04
		"""
		doc.documentLayout().draw(painter, ctx)

		painter.restore()
	'''
	def paintEmptyCell(self, painter, option, index, cell):
		fontColor, backgroundColor = self.getColors(painter, option, index, cell)
		painter.fillRect(option.rect, backgroundColor)
# fastgrid removed self.drawGrid
##		except
##		import qshot.lib.helpers as h
##		self.drawGrid(painter, option, index)
##		painter.setPen(QtGui.QColor(111,111,111).toRgb())
##		painter.drawText(r.x() + 5,
##                         r.y() + 2,
##                         r.width(),
##                         r.height(),
##                         Qt.AlignLeft | Qt.AlignTop,
##                         h.address(cell))


	def paintText(self, painter, option, index, cell, fontColor, text,
		          margin_left=0, margin_right=0,
		          horizontal_align=None, vertical_align=Qt.AlignTop):
		"""Paint unicode text into the cell. Usually called by ``paint()``."""
		if TIMING:
			tm = time.time()

		dark = True
		rect = option.rect
		height = rect.height()

		painter.save()
		painter.setPen(self._CACHED_COLORS['fontQColor'])

		#if cell._rowSourceData.get('entity_type')=='Note'\
		#   and cell._columnConfig['code']=='subject':
		if self.columnSingle['font']:
			font = self.columnSingle['font']
			qfont = painter.font()
			if font.get('bold'):
				qfont.setBold(True)
			painter.setFont(qfont)

		if vertical_align==Qt.AlignVCenter and not (height > 2 * self._height):
			vertical_align = Qt.AlignTop

		# todo what the hell is up with cell['align']?

		if self.columnSingle['align']=='right' and horizontal_align is None:
			horizontal_align = Qt.AlignRight
		elif horizontal_align is None:
			horizontal_align = Qt.AlignLeft

		self._minimumWrapHeight = 28
		if height < self._minimumWrapHeight and text:
			text = text.split('\n')[0]

##		if cell.get('iconXXX'):
##			pixmap = QtGui.QPixmap(cell['iconXXX'])
##
##			painter.drawPixmap(option.rect.x()+5,
##			                   (height - pixmap.rect().height()) / 2 + option.rect.y(), pixmap)
##
##			margin_left += pixmap.rect().width() + 10

		paintRect = QtCore.QRect(rect.x() + 2 + margin_left,
		                         rect.y() + 2,
		                         rect.width() - 4 - (margin_left + margin_right),
		                         height - 4)
		painter.setClipRect(paintRect) # do we need this? We do on TaskSummary
		painter.drawText(paintRect, vertical_align | horizontal_align, text)

		painter.restore()
		if TIMING:
			TIMING['BaseDelegate.paintText'][0] += 1
			TIMING['BaseDelegate.paintText'][1] += time.time()-tm


	def paintBackground(self, painter, option, index, cell, drawTopGridLine=False):
		#painter.save()
		if TIMING:
			tm = time.time()
		fontColor, backgroundColor = self.getColors(painter, option, index, cell)

		painter.fillRect(option.rect, backgroundColor)
		self.drawGrid(painter, option, index, drawTopGridLine)

	def getColors(self, painter, option, index, cell):
		alternatingRowColors = qshot.NO_VALUE_WHY,
		"""
		Get background color and text color.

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
		"""
		if TIMING:
			tm = time.time()

		self.__colorWhere = 0
		columnCode = cell._columnConfig['code']


		self._getColorsPissHack(cell, columnCode)

		# notebranch 3
		#elif 'customGridColors' in data._columnConfig:
		#	if data._columnConfig['customGridColors']['id'] not in self._CACHED_COLORS:
		#		self._CACHED_COLORS.update(data._columnConfig['customGridColors'])
		if columnCode in ('xsheet_created','audio_created')\
		   and cell.value and cell.value > dt.date(2015, 3, 1):
			fontColor = QtGui.QColor(246,255,0) # temp hack 2015-04-30
		elif cell.get('textColor'):
			fontColor = cell['textColor'].qcolor
		elif 'Shot>' in cell._columnConfig.code:
			fontColor = self._CACHED_COLORS['textDimmed']
		else:
			fontColor = self._CACHED_COLORS['fontColor']

		if cell._rowSourceData.get('entity_type')=='Note'\
		   and 'new_value' not in cell._rowSourceData: # EventLog
			if cell._rowSourceData['closed']:
				# closed notes textColor hack
				fontColor = QtGui.QColor(133,133,133)
			elif cell._columnConfig['code']=='subject':
				fontColor = QtGui.QColor(240,240,240)

		if isinstance(cell, dict):
			# version_latest error wtf
			return fontColor, QtGui.QBrush(QtGui.QColor('red'))

		HOVER = self.delegateConfig['hoverRows']\
			and (option.state & QtGui.QStyle.State_MouseOver)\
			and not (isinstance(cell.value, dict) and 'filmstrip' in cell.value)

		if cell.foregroundColor:
			return fontColor, cell.foregroundColor.qbrush

		# selected
		elif self.delegateConfig.get('verticalHighlight') == columnCode:
			backgroundColor = self._CACHED_COLORS['rowVerticalSelect']#.qbrush

			if index.row()%2==0:
				backgroundColor = self._CACHED_COLORS['rowVerticalSelectDark']
			self.__colorWhere = 1

		elif self.delegateConfig['highlightSelectedRow']\
			 and (option.state & QtGui.QStyle.State_Selected):
			if index.row() % 2==0:
				backgroundColor = self._CACHED_COLORS['rowSelectedDark']
				if HOVER:
					backgroundColor = self._CACHED_COLORS['rowSelectedDark_hover']
			else:
				backgroundColor = self._CACHED_COLORS['rowSelected']
				if HOVER:
					backgroundColor = self._CACHED_COLORS['rowSelected_hover']

			self.__colorWhere = 2

		elif HOVER:
			# hover
			# todo: id HtmlBoxDelegate
			if 'HtmlBoxDelegate' in str(self):
				backgroundColor = QtGui.QBrush(QtGui.QColor(60, 60, 60))
				return fontColor, backgroundColor
			else:
				if index.row() % 2==0:
					backgroundColor = self._CACHED_COLORS['rowHover']
				else:
					backgroundColor = self._CACHED_COLORS['rowHover']
			self.__colorWhere = 8

		elif cell['backgroundColor']:
			# user specified color
			color = cell['backgroundColor']
			self.__colorWhere = 4

			if (option.state & QtGui.QStyle.State_MouseOver):
				# mouseover; increase saturation and brightness
				color = color.mouseOver
				self.__colorWhere = 5

			elif index.row()%2==0:
				# odd row; increase brightness
				color = color.alternateRow
				self.__colorWhere = 6

		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']:
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = self._CACHED_COLORS['rowDarkRefactor']
					self.__colorWhere = 9
				else:
					backgroundColor = self._CACHED_COLORS['rowLightRefactor']
					self.__colorWhere = 10
			else:
				backgroundColor = self._CACHED_COLORS['rowLightRefactor']
				self.__colorWhere = 11

		if TIMING:
			TIMING['BaseDelegate.getColors-refactor'][0] += 1
			TIMING['BaseDelegate.getColors-refactor'][1] += time.time()-tm

		if qsconfig.ASSTOOL_TEST:
			view = self.parent()
			if hasattr(view, 'ACTIVE_ITEM'):
				HIHIHIJHIHIHI = self.parent().ACTIVE_ITEM == [index.row(), index.column()]

				if HIHIHIJHIHIHI:
					if columnCode.startswith('task:'):
						backgroundColor = QtGui.QBrush(QtGui.QColor(28, 130, 123))
						return fontColor, backgroundColor

		return fontColor, backgroundColor.qbrush

	def _getColorsPissHack(self, cell, columnCode):
		# This code makes absolutely no fucking sense
		if 'yet_another_color_config' in cell._columnConfig:
			# how many ways is this done now?
			color = cell._columnConfig['yet_another_color_config']
			if color and columnCode not in self._CACHED_COLORS:
				self._CACHED_COLORS.update({
					columnCode: True,
					'rowLightRefactor':        color,
					'rowDarkRefactor':         color.hsvChange(0, 0, -5),
##			        'rowSelected':     self._CACHED_COLORS['rowSelected'].hsvChange(10, 0, 0),
##			        'rowSelectedDark': self._CACHED_COLORS['rowSelectedDark'].hsvChange(-10, 0, 0),
'rowHover':        color.hsvChange(0, 15, -10)
				})
		elif cell._columnConfig.columnGroup == 'Schedule Estimate':
			#if 'Shot>sm_schedule' not in self._CACHED_COLORS:
			color = Color2((68, 59, 54))
			self._CACHED_COLORS.update({
				'Shot>Schedule Estimate': True,
				'rowLight':        color,
				'rowDark':         color.hsvChange(0, 0, -5),
				'rowHover':        color.hsvChange(0, 15, -10)
			})
##		elif cell._columnConfig.columnGroup in ('Puppets','Sequences'):
##			color = Color2((68, 59, 54))
##			self._CACHED_COLORS.update({
##				    'Shot>Puppets': True,
##					'rowLight':        color,
##					'rowDark':         color.hsvChange(0, 0, -5),
##					'rowHover':        color.hsvChange(0, 15, -10)
##				})

		elif columnCode.startswith('sched_')\
			 or columnCode.startswith('shoot_')\
			 or cell._columnConfig.columnGroup == 'Qshot Cut Data':
			_solan = Color2((69, 67, 100))
			#or columnCode == 'comp_week'\
			if 'Shot>sm_schedule' not in self._CACHED_COLORS:
				self._CACHED_COLORS.update({
					'Shot>sm_schedule': True,
					'rowLight':        _solan,
					'rowDark':         _solan.hsvChange(0, 0, -5),
##			        'rowSelected':     self._CACHED_COLORS['rowSelected'].hsvChange(10, 0, 0),
##			        'rowSelectedDark': self._CACHED_COLORS['rowSelectedDark'].hsvChange(-10, 0, 0),
'rowHover':        _solan.hsvChange(0, 15, -10)
				})

		elif cell._columnConfig.columnGroup in ('Editorial', 'Reel Cut Data'):
			if 'Shot>editorial' not in self._CACHED_COLORS:
				color = Color2((72,63,77))
				self._CACHED_COLORS.update({
					'Shot>editorial': True,
					'rowLight':        color,
##			        'rowSelected':     color.hsvChange(0, 15, 0),
##			        'rowSelectedDark': color.hsvChange(0, 15, 10),
'rowDark':         color.hsvChange(0, 0, -5),
'rowHover':        color.hsvChange(0, 15, -10)
				})

		elif cell._columnConfig.columnGroup == 'Version'\
			 or cell._columnConfig.code=='version_latest'\
			 and qsconfig.VERSIONS_IN_SHOTLIST:
			if 'Shot>Version' not in self._CACHED_COLORS:
				color = Color2((48,64,63))
				color = Color2((56,64,63))
				color = Color2((54,62,67))
				self._CACHED_COLORS.update({
					'Shot>editorial': True,
					'rowLight':        color,
##			        'rowSelected':     color.hsvChange(0, 15, 0),
##			        'rowSelectedDark': color.hsvChange(0, 15, 10),
'rowDark':         color.hsvChange(0, 0, -5),
'rowHover':        color.hsvChange(0, 15, -10)
				})

		elif cell._columnConfig.datatype == 'task':
			if 'task' not in self._CACHED_COLORS:
				import qshot.configg.gui
				colorConfig = qshot.configg.gui.look['colors']['taskSummary']['gridBackground']

##				color = Color2((69,92,67))
##				color = Color2((54,64,53))
				color = Color2(colorConfig)

				self._CACHED_COLORS.update({
					'rowLight':        color,
					'rowDark':         color.hsvChange(0, 0, -5),
					'rowDark':         color.hsvChange(0, 0, -5),
					'rowHover':        color.hsvChange(0, 15, -10)
##			        'rowSelected':     color.hsvChange(0, 15, 0),
##	##		        'rowSelectedDark': color.hsvChange(0, 15, 10),
##			        'rowHover':        color.hsvChange(0, 15, -10),
				})

# not in use yet
##	def isHovered(self, option, data):
##		return self.delegateConfig['hoverRows']\
##		     and (option.state & QtGui.QStyle.State_MouseOver)\
##		     and not (isinstance(data.value, dict) and 'filmstrip' in data.value)


	_groupRow_textOffset_left = 5
	_groupRow_textOffset_top = 10
	_groupRow_height = 35

	if qshot.SCHEME == 'light':
		_groupRow_color = (200,200,200)
		_groupRow_lineColor = (172,200,178)
	else:
		_groupRow_color = (45,45,45)
		_groupRow_lineColor = (72,100,178)

	def paintGroupRow(self, painter, option, index, cell):
		""" painter(painter: QPainter, option QStyleOptionViewItem,
		            index: QModelIndex) -> None
		Repaint the top-level item to have a button-look style

		Derrived from http://new-vistrails.googlecode.com/svn/gui/module_palette.py
		GNU GPL v3
		"""
		model = index.model()
		if model.parent(index).isValid():
			self.paint(self, painter, option, index)
		else:
			x, y, w, h = option.rect.x(), option.rect.y(), \
				option.rect.width(), option.rect.height()

			darkRect = QtCore.QRect(x, y+10, w, h-10)
			painter.fillRect(darkRect, QtGui.QColor(*self._groupRow_color))

			self._doc = QtGui.QTextDocument(self) # resuse?
			self._doc.setTextWidth(w)

			self._doc.setDefaultFont(option.font)
			option.displayAlignment = Qt.AlignTop

			text = model.data(index, QtCore.Qt.DisplayRole)
			self._doc.setHtml(text)

			pen = QtGui.QPen(QtGui.QColor(*self._groupRow_lineColor)) # light if light theme
			pen.setWidthF(0.6)
			painter.setPen(pen)
			#painter.drawLine(x, h-1, w, h-1)

			#lines = []
			#lines.append(QtCore.QLine(x, option.rect.bottom(), w, option.rect.bottom()))
			painter.drawLine(QtCore.QLine(x, option.rect.bottom(), w+102, option.rect.bottom()))

			pen = QtGui.QPen(QtGui.QColor(44,44,44)) # light if light theme
			pen.setWidthF(0.6)
			painter.setPen(pen)
			painter.drawLine(QtCore.QLine(x, option.rect.top()+10, w+102, option.rect.top()+10))
			painter.drawLine(QtCore.QLine(x, option.rect.top()+10, x, option.rect.bottom()-1))

##			text = model.data(index, QtCore.Qt.DisplayRole)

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

			#-------------------------------------------------------------------
			compat.delegate_paintGroupSummary(self, index, painter)
			#-------------------------------------------------------------------

			painter.restore()


	def isUnderCursor(self, index):
		return self.underCursor['index'] and\
			   (index.row(), index.column()) ==\
			   (self.underCursor['index'].row(), self.underCursor['index'].column())


	def sizeHint(self, option, index):
		if index.internalPointer().isGroupingRow: # This must be at beginning of all sizeHint methods
##			print 'sizeHint_groupRow', self._groupRow_height
			return QtCore.QSize(1, self._groupRow_height)
		return QtCore.QSize(1, self.delegateConfig['rowHeight'])


	def sizeHint_groupRow(self, option, index): # deprecate - use super calls
##		print 'sizeHint_groupRow', self._groupRow_height
		return QtCore.QSize(1, self._groupRow_height)

	def _debug_info(self, detailed=True):
		errlog = self.parent()._debug_info()
		return errlog