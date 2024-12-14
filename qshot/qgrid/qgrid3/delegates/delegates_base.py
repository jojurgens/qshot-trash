from __future__ import print_function, absolute_import

__all__ = ['BaseDelegate']
import time

import qshot
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt import QtCore as qc, QtGui as qg
from qshot.qt.color import Color2
import qshot.icons2 as qicons2
import qshot.qt.style as qtstyle
from qshot import loggers
import qshot.core._timing
from . import editors as qgrid_editors
from .. import config as qgrid_config

if qshot.qt._QT5:
	QLine_F = QtCore.QLineF
else:
	QLine_F = QtCore.QLine

if qshot.core._timing.OPTIONS['tx_delegates']:
	TIMING = qshot.core._timing.MAIN_TIMING['tx_delegates']
else:
	TIMING = False

if qshot.core._timing.OPTIONS['tx_delegates-getColor']:
	TIMING_COLOR = qshot.core._timing.MAIN_TIMING['tx_delegates-getColor']
else:
	TIMING_COLOR = False


if qshot.TYPE_CHECKING:
	from typing import Tuple, Any
	from qshot import qgrid
	from qshot.qt import QtCore as qc, QtGui as qg
	from qshot.qt.QtGui import QStyleOptionViewItem, QPainter
	from qshot.qt.QtCore import QModelIndex

class BaseDelegate(QtGui.QStyledItemDelegate):
	'''
	Provides a simple way to draw grids for trees

	Derived from blurdev.gui.delegates.griddelegate. Setters, getters and editor
	functionality have been removed.
	'''
	_pixmapCache = QtGui.QPixmapCache
	cellValuePlaceholder = 0

	def __init__(
		    self,
		    parent, # type: qshot.qgrid2.view.TreeView
		    globalGridOptions2018 = None, # type: dict
		    columnSingle = None, # type: columns.Column
		    delegateConfig = None, # type: dict
		    editable = True, # type: bool
		    underCursor = None, # type: dict

		    # not sure what these are good for - defined by TagDelegate
		    allow_custom = None, # type: bool
		    listGetter = None, # type: Callable
		    listWidth = None, # type: int
		    whatsThisThing = ''
		):

		""" ::

        BaseSelegate(
            parent = <qshot.qgrid2.view.TreeView>,
            globalGridOptions2018 = {
                'pixmap_thread': True,
                'singleclick_edit': False
            },
            columnSingle = <Column(' ')>,
            delegateConfig = {
                'alternatingRowColors': True, 'cardWidth': 200, 'delegateRowHeight': 20,
                'minimumColumnWidth': 20, 'minimumRowHeight': 20, 'rowHeight': 56,
                'showHorizontalLines': True, 'showTree': True, 'showVerticalLines': True,
                'thumbSize': 128, 'thumbnailRatio': 1.77777777, 'thumbnailWidth': 100,
                ...
            },
            editable = False,
            underCursor = {'column': None, 'data': None, 'index': None, 'rowData': None},
            allow_custom = None,
            listGetter = None,
            listWidth = None,
            whatsThisThing = ''
            )
		"""
		if underCursor != {'column': None, 'data': None, 'index': None, 'rowData': None}:
			qshot.RAISE_HELL('underCursor')
		assert parent is not None
		if TIMING:
			tm = time.time()
			TIMING['BaseDelegate.getColors-total'][0] += 1
			TIMING['BaseDelegate.getColors-total'][1] += time.time()-tm

		QtGui.QStyledItemDelegate.__init__(self, parent)

		self._log = loggers.getLogger('qshot.qgrid.delegates.' + self.__class__.__name__)
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__
		self.CALLS = 0
		self._parent = parent
		assert globalGridOptions2018 is not None
		self._globalGridOptions2018 = globalGridOptions2018
		self._viewport = parent.viewport()
		self._cachedColors = {}
		self._cachedColors2 = {}
		self._hover2020 = None

		self.delegateConfig = delegateConfig
		self.columnSingle = columnSingle
		self.underCursor = underCursor
		self.editable = editable
		self._transparent_png = qicons2.gui.transparent.getQPixmap()
		self.dark = 'dark' in qshot._GUI_STYLE
		self.cachedColors()

		self._gridPen = QtGui.QPen(Qt.SolidLine)
		self._gridPen.setColor(self.cachedColors('cachedColors_gridLines').qcolor)
		self._gridPen.setWidthF(0.8)
		self._gridPen2 = None

		self.closeEditor.connect(self._onCloseEditor) # Prevent crashes due to "delete loops - huh?

		if TIMING:
			TIMING['__init__'][1] += time.time()-tm

	gridColors2016 = {'colors_updated_by_gui': False}
	def cachedColors(self, color=''):
		"""
		Initializes and caches color configurations used throughout the
		delegate. Caching all colors ensures that color computations are performed
		once and reused. This avoids having to constantly create new instances
		of `QColor` and QBr`ush, which greatly affects performance. ::

		- **Row Colors**:
		  - `rowLightRefactor`: The background color for light rows.
		  - `rowDarkRefactor`: The background color for dark rows (used in alternating rows).

		- **Selection Colors**:
		  - `rowSelected`: The background color for selected rows.
		  - `rowSelectedDark`: A darker variant of the selection color.
		  - `rowSelected_hover`: Selection color when the row is also hovered.

		- **Hover Colors**:
		  - `rowHover`: The background color when a row is hovered over.

		- **Text Colors**:
		  - `fontColor`: The default text color.
		  - `textColor`: May refer to a custom text color defined in columns or cells.

		- **Grid Line Colors**:
		  - `gridLines`: The color of grid lines between cells.

		- **Group Row Colors**:
		  - `groupRowBackground`: Background color for group rows.
		  - `groupRowBorder`: Border color for group rows.
		  - `groupRowLine`: Line color for group rows.

		"""
		gridColors = qtstyle.colors.happyGridColors
		if self.columnSingle and 'colorOverrides2019' in self.columnSingle.__dict__.keys():
			gridColors = gridColors.copy()
			gridColors.update(self.columnSingle.colorOverrides2019)

		if not self._cachedColors \
		   or gridColors['colors_updated_by_gui'] not in (False, (False, False, False)):
			self._cachedColors.update({
			    'cachedColors_rowSelected':        Color2(gridColors['gridColors_rowSelected']),
			    'cachedColors_rowHover':           Color2(gridColors['gridColors_rowDark']).hsvChange(200, 0, 10),
				'cachedColors_fontColor':          Color2(gridColors['gridColors_text']).qcolor.toRgb(),
				#'font_QColor':       QtGui.QColor(255,0,255),
				#'textDimmed':        QtGui.QColor(175,175,175),

				'cachedColors_rowLightRefactor':   Color2(gridColors['gridColors_rowLight']),
				'cachedColors_rowDarkRefactor':    Color2(gridColors['gridColors_rowDark']),

				'cachedColors_groupRowBackground': Color2(gridColors['gridColors_groupRowBackground']).qcolor,
				'cachedColors_groupRowBorder':     Color2(gridColors['gridColors_groupRowBorder']).qcolor,
				'cachedColors_groupRowLine':       Color2(gridColors['gridColors_groupRowLine']).qcolor,

				'cachedColors_note:rowLight':      Color2(gridColors['gridColors_rowLight']),
				'cachedColors_note:rowDark':       Color2(gridColors['gridColors_rowDark']),

				'cachedColors_gridLines':        Color2(gridColors['gridColors_gridLines']),
				#'textDimmed':       QtGui.QColor(175,175,175),
				'cachedColors_veryDimmed':       QtGui.QColor(140,140,140),

				'cachedColors_lightBlueQColor': QtGui.QColor('lightblue'),
				'cachedColors_greyQColor': QtGui.QColor('grey'),
				'cachedColors_50_50_50_QColor': QtGui.QColor(50, 50, 50)
			})

			# hard coded hack to use lighter hover and selection colors if light gui
			if gridColors['gridColors_rowDark'][0] > 150 or gridColors['gridColors_rowDark'][0] > 150:
				self._cachedColors['cachedColors_rowHover'] = Color2(gridColors['light:rowHover'])
				self._cachedColors['cachedColors_rowSelected'] = Color2(gridColors['light:rowSelected'])

			x = 'cachedColors_row'
			clrs = self._cachedColors
			clrs[x+'SelectedDark']       = clrs[x+'Selected'].hsvChange(200, 0, 10)
			clrs[x+'Selected_hover']     = clrs[x+'Selected'].hsvChange(0, 10, 23)
			clrs[x+'SelectedDark_hover'] = clrs[x+'SelectedDark'].hsvChange(0, 10, 23)
			clrs[x+'VerticalSelect']     = clrs[x+'Selected'].hsvChange(0, 20, 0)
			clrs[x+'VerticalSelectDark'] = clrs[x+'Selected'].hsvChange(0, 20, 10)

			cached2 = {}
			for k, v in self._cachedColors.items():
				if isinstance(v, Color2):
					cached2[k] = {
						'color': v,
						'rgb': v.rgb,
						'qbrush': v.qbrush,
						'qcolor': v.qcolor
					}
				elif isinstance(v, QtGui.QColor):
					rgb = v.red(), v.green(), v.blue()
					cached2[k] = {
						'color':  Color2(rgb),
						'rgb':    rgb,
						'qbrush': QtGui.QBrush(v),
						'qcolor': v
					}
			self._cachedColors2 = cached2

		if color:
			return self._cachedColors[color]
		else:
			return self._cachedColors


	def drawGrid(self, painter, option, index, colConfigX,
	             drawTopGridLine=False, drawBottomLine=False):
		""" draw grid lines for this item """
		if not self.delegateConfig['showGridLines']:
			return
		if TIMING:
			tm = time.time()

		painter.setBrush(Qt.NoBrush)
		painter.setPen(self._gridPen)

		# draw the lines
		lines = []
		rect = option.rect

		# add the column line
		if self.delegateConfig['showColumnBorders']:
			lines.append(QLine_F(rect.right(), rect.y(),
			                     rect.right(), rect.bottom()))

		# determine if this line should be drawn to the 0 mark
		x = rect.x()
		if not ((self.delegateConfig['showTree'] \
				 and self.delegateConfig['showColumnBorders']) or index.column()):
			x = 0
		elif not index.column() and x:
			lines.append(QLine_F(x, rect.y(), x, rect.bottom()))

		# add the bottom line
		if drawBottomLine:# or getattr(colConfigX, 'step', None):
			lines.append(QLine_F(x, rect.bottom(), rect.right(), rect.bottom()))
		if drawTopGridLine:
			lines.append(QLine_F(x, rect.y(), rect.right(), rect.y()))

		painter.drawLines(lines)

		if self._gridPen2:
			lines2 = []
			if option.state & QtGui.QStyle.State_Selected:
				lines2.append(QtCore.QLine(x, rect.bottom(), rect.right(), rect.bottom()))
			elif option.state & QtGui.QStyle.State_MouseOver:
				lines2.append(QtCore.QLine(x, rect.y(), rect.right(), rect.y()))
				lines2.append(QtCore.QLine(x, rect.bottom(), rect.right(), rect.bottom()))
			if lines2:
				painter.setPen(self._gridPen2)
				painter.drawLines(lines2)
			painter.drawLines(lines2)

		if TIMING:
			TIMING['drawGrid'][0] += 1
			TIMING['drawGrid'][1] += time.time() - tm

	#---------------------------------------------------------------------------

	def __editing(self): pass

	def createEditor(self, parent, option, index):
		self._log.debug('')
		if qshot.LoggedInUser.data['code']=='unknown_user':
			raise Exception('Unknown user')

		item = index.internalPointer()
		if item.isGroupingRow:
			return
		item, colConfigX, rowDataX, cellDataX = item.rowObject.getRowData(index, item)

		if item.trColumnConfig(index).code == 'value' \
		   and rowDataX['entity_type'] == 'Config'\
		   and rowDataX['datatype'] == 'list':
			value = cellDataX['value'].split(',')
			from qshot.qt.widgets.editDataTable import DataTableDialog
			self.editWidget = DataTableDialog(parent, value)
			self.editWidget.show()

			def editFinished(values):
				model = self.parent().model()
				text = u','.join([x.strip() for x in values if x.strip()])
				model.setData(index, text, QtCore.Qt.EditRole)
				model.layoutChanged.emit()
			self.editWidget.finished.connect(editFinished)
			return

		if not self.columnSingle:
			return
		if not any([self.columnSingle.editable, self.columnSingle.copyText]):
			return
		if self.columnSingle.datatype == 'bool':
			return
		if self.columnSingle.showMenuOnDoubleClick:
			return

		if getattr(self.columnSingle, 'copyable', True) is False:
			# huh: not documented; dont allow copying text (when filed is entity hash)
			return

		if self.delegateConfig['delegateRowHeight'] > 35:
			self.eeditor = qgrid_editors.PlainTextEditor(
				parent, self.columnSingle.lineBreaks,
				readOnly = not self.editable
			)
		else:
			self.eeditor = qgrid_editors.TextLineEditor(
				parent, readOnly=not self.editable
			)

		self._setEditorAlignment()
		self.parent().isEditing = True # must be included in all createEditor methods
		return self.eeditor

	def _setEditorAlignment(self):
		if not hasattr(self, 'setAlignment'):
			return
		horizontalAlign = QtCore.Qt.AlignLeft
		if self.columnSingle['datatype'] in ('float', 'int') \
	       or self.columnSingle.get('align')=='right':
			horizontalAlign = QtCore.Qt.AlignRight

		self.eeditor.setAlignment(
	        horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing
		)

	def _onCloseEditor(self, editor, endEditHint):
		self.parent().isEditing = False

	def setEditorData(self, editor, index):
		self._log.debug('')
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		editor.setValue(cellDataX.get('edit', cellDataX['value']))

		##cursor = self._editor.textCursor()
		##cursor.setPosition(0)
		##cursor.setPosition(len(value), QtGui.QTextCursor.KeepAnchor)

	_NULL = qshot.NULL
	def setModelData(self, editor, model, index, value=_NULL):
		self._log.debug('')
		if not self.editable:
			return

		if value is self._NULL:
			value = editor.getValue()

		if not value and self.columnSingle.code == 'code':
			# temp bugfix when<b>delegates.py, line 418:</b>  editorClass = QtGui.QDoubleSpinBox accidentally showing editor on code column
			# todo: have validators and shit
			print('Cannot set code to nada')
			return

		model = model or self.parent().model()
		model.setData(index, value, Qt.EditRole)

	def updateEditorGeometry(self, editor, option, index):
		self._log.debug('')
		editor.setGeometry(option.rect)

	def getCellDataX(self, index):
		# type: (QModelIndex) -> tuple[qgrid.TreeItem, qgrid.Column, dict, dict]
		item = index.internalPointer()
		if not item or item.isGroupingRow:
			return item, None, None, None
		else:
			itemX, colConfigX, rowDataX, cellDataX \
			    = item.rowObject.getRowData(index, item)
			return item, colConfigX, rowDataX, cellDataX

	def paint(self, painter, option, index):
		# type: (QPainter, QtGui.QStyleOptionViewItemV4, QModelIndex) -> None
		"""
		The core function responsible for rendering each cell.

		- **Determines Colors**: Calls `getColors2019` to get the appropriate background and text colors.
		- **Draws Background**: Fills the cell's background with the determined color.
		- **Drqws Text**: Renders the cell's text with the appropriate font color.
		- **Selection Handling**: Adjusts the `option.state` to prevent drawing the default focus rectangle.

		"""
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if colConfigX=='shotcount_text':
			itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		# Hacky test for issue with paint getting hammered constantly. Doesnt
		# seem to be a problem at the moment, so it's disabled
		##print 'paint', colConfigX.code, QtGui.QCursor.pos().x(), '#30939'
		##if colConfigX is not None \
		##   and QtGui.QCursor.pos().x() > 2600:
		##	# Goddamn bug: paint keeps getting called even when it shouldn't.
		##	# Print all calls when cursor is OUTSIDE window - normally there
		##	# shouldnt be any, so if we keep seeing a gazillion prints here,
		##	# it means something fishy is still going on.
		##	print 'PAINT OUTSIDE', colConfigX.code, QtGui.QCursor.pos().x(),\
		##	      (self.parent().topLevelWidget().width()
		##	       - self.parent().topLevelWidget().pos().x(), '#3k092')

		if TIMING:
			tm = time.time()

		# Avoid ugly stipled selection border
		option.state &= ~QtGui.QStyle.State_HasFocus
		if TIMING:
			TIMING['BaseDelegate.paint - option.state'][0] += 1
			TIMING['BaseDelegate.paint - option.state'][1] += time.time()-tm

		if itemX.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index)
		x = self.getColors2019(
			painter, option, index, colConfigX, itemX, colConfigX, rowDataX, cellDataX
		)

		fontColor, backgroundColor = x
		painter.fillRect(option.rect, backgroundColor)

		if TIMING:
			TIMING['BaseDelegate.paint'][0] += 1
			TIMING['BaseDelegate.paint'][1] += time.time()-tm

		self.paintText2019(painter, option, index, colConfigX, rowDataX, cellDataX, fontColor)
		self.drawGrid(painter, option, index, colConfigX)


	def paintText2019(
		    self,
		    painter, # type: qg.QPainter
		    option, # type: qc.QStyleOptionViewItemV4
		    index, # type: qc.QModelIndex
		    colConfigX, # type: columns.Column
		    rowDataX, # type: dict
		    cellDataX, # type: dict
		    fontColor, # type: qg.QColor
		    marginLeft = 3,
		    marginRight = 0,
		    horizontalAlign = None,
		    verticalAlign = Qt.AlignTop
		):
		"""
		Handles rendering the text within the cell.
		- **Font Configuration**: Applies any font settings defined in the column configuration.
		- **Text Alignment**: Adjusts text alignment based on column settings.
		- **Margins**: Adds margins to prevent text from touching cell borders.
		"""
		if cellDataX=='':
			return
		if TIMING:
			tm = time.time()
		##value, value_display = cellDataX, cellDataX['display']
		rect = option.rect
		##height = rect.height()

		painter.save()
		if colConfigX.textColor:
			# this is kinda sucky and should be cleaned up a bit
			painter.setPen(fontColor)
		elif fontColor:
			painter.setPen(fontColor.toRgb())
		else:
			painter.setPen(self.cachedColors('cachedColors_font_QColor'))

		if colConfigX['fontConfig']:
			fontConfig = colConfigX['fontConfig']
			if 'qfont' in fontConfig:
				painter.setFont(fontConfig['qfont'])
			elif fontConfig.get('bold'):
				qfont = painter.font()
				if fontConfig.get('bold'):
					qfont.setBold(True)
				painter.setFont(qfont)
			else:
				raise Exception('unknown font congfig option')

		if colConfigX['align']=='right' and horizontalAlign is None:
			horizontalAlign = Qt.AlignRight
		elif horizontalAlign is None:
			horizontalAlign = Qt.AlignLeft

		# dont paint right into the border
		painter.drawText(
			rect.x() + 2 + marginLeft,
			rect.y() + 2,
			rect.width() - 10 - (marginLeft + marginRight),
			rect.height() - 4, # not -10, because the row might not be high enough for this
			verticalAlign | horizontalAlign,
			cellDataX['display']
		)
		painter.restore()
		if TIMING:
			TIMING['BaseDelegate.paintText'][0] += 1
			TIMING['BaseDelegate.paintText'][1] += time.time()-tm

	def paintBackground(self, painter, option, index, columnConfig, drawTopGridLine=False):
		# type: (qg.QPainter, QStyleOptionViewItem, qc.QModelIndex, qgrid.Column, bool) -> None
		fontColor, backgroundColor = self.getColors2019(
			painter, option, index, columnConfig
		)

		if TIMING:
			tm = time.time()
		painter.fillRect(option.rect, backgroundColor)
		self.drawGrid(painter, option, index, columnConfig)

		if TIMING:
			TIMING['BaseDelegate.paintBackground'][0] += 1
			TIMING['BaseDelegate.paintBackground'][1] += time.time()-tm


	def getColors2019(
		    self,
		    painter, # type: qg.QPainter
		    option, # type: QStyleOptionViewItem
		    index, # type: qc.QModelIndex
		    columnConfig, # type: qgrid.Column
		    itemX = None, # qgrid.TreeItem | None
		    colConfigX = None, # type: qgrid.Column | None
		    rowDataX = None, # type: dict | None
		    cellDataX = None, # type: dict | None
		):
		# type: (...) -> Tuple[qg.QColor, qg.QBrush]
		"""
		Determines the background and text colors for a cell based on various factors:

		- **Cell-specific Colors**:
		    Checks if the cell has custom background or foreground colors.
		- **Column-specific Colors**:
		    Applies colors defined in the column configuration.
		- **Selection State**:
		    Modifies colors if the cell is selected.
		- **Hover State**:
		    Modifies colors if the mouse is hovering over the cell.
		- **Alternating Row Colors**:
		    Applies different colors to even and odd rows.
		- **Cell-specific Colors**: Overrides default colors if the cell defines its own colors.
		- **Selection and Hover States**:
		    Uses different colors when the cell is selected or hovered.
		- **Alternating Row Colors**:
		     Applies alternating colors for better readability.

		Returns the appropiate row colors for alternating, selected and hovered
		rows automatically.

		Custom colors are specified as instances of ``qgrid.color.Color``. This handles
		alternating row colors and hover colors automatically. Custom colors can be set in two places:

		 * In the column config (``qgrid.Column`` or subclasses), using
		   the ``.backgroundColor`` and ``.textColor`` attributes. This is used
		   when setting defaults for the whole column.

		 * In the data cell (``qgrid.Cell`` or subclasses), using
		   the ``.backgroundColor`` and ``.textColor`` attributes. This is used
		   when setting colors on a cell by cell basis.

		TODO: Callables, rules
		"""

		if self.gridColors2016['colors_updated_by_gui']:
			# Some kind of hack that works with the Color Editor.
			# That is currently dead.
			# But leaving this here as a reminder...
			self.cachedColors()
		if not self._cachedColors:
			# the contents of this is lost when running qdebug.refresh()
			self.cachedColors()
		COLORS = self._cachedColors

		cellBgColorConfig = False
		cellFgColorConfig = False
		if cellDataX:
			# 2023: Specifying colors in cell config. Much much cleaner, but needs
			# to work with caching, and the rest of this poop should be deprecated
			if cellDataX.get('backgroundColor'):
				color = cellDataX['backgroundColor']
				COLORS.update({
					'ShitballsOnFire':               True,
					'cachedColors_rowLightRefactor': color,
					'cachedColors_rowDarkRefactor':  color.hsvChange(0, 0, -5),
					'cachedColors_rowHover':         color.hsvChange(0, 15, -10)
				})
				cellBgColorConfig = True

			if cellDataX.get('foregroundColor'):
				fontColor = cellDataX['foregroundColor'].QColor
				cellFgColorConfig = True

		if columnConfig and not cellBgColorConfig:
			self._getColors2019_uglyHackCode(columnConfig, COLORS)

		if not cellFgColorConfig:
			if columnConfig and columnConfig.textColor:
				if 'textColor_qcolor' not in columnConfig:
					columnConfig.textColor_qcolor = columnConfig.textColor.qcolor
				fontColor = columnConfig.textColor_qcolor
			else:
				fontColor = COLORS['cachedColors_fontColor']

		HOVER = self.delegateConfig['hoverRows']\
			and (option.state & QtGui.QStyle.State_MouseOver)
		self._hover2020 = HOVER
		#	and not (isinstance(cell.value, dict) and 'filmstrip' in cell.value)
		SELECTED = option.state & QtGui.QStyle.State_Selected

		if TIMING_COLOR:
			_tm_backgroundColor = time.time()
		if SELECTED and self.delegateConfig['highlightSelectedRow']:
			if index.row() % 2==0:
				backgroundColor = COLORS['cachedColors_rowSelectedDark']
				if HOVER:
					backgroundColor = COLORS['cachedColors_rowSelected_hover']
			else:
				backgroundColor = COLORS['cachedColors_rowSelected']
				if HOVER:
					backgroundColor = COLORS['cachedColors_rowSelected_hover']

		elif HOVER:
			if index.row() % 2==0:
				backgroundColor = COLORS['cachedColors_rowHover']
			else:
				backgroundColor = COLORS['cachedColors_rowHover']
			self.__colorWhere = 8

		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']\
			   and self.__class__.__name__ != 'HtmlBoxDelegate':
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = COLORS['cachedColors_rowDarkRefactor']
					self.__colorWhere = 9
				else:
					# no alternating colors in boxView
					backgroundColor = COLORS['cachedColors_rowLightRefactor']
					self.__colorWhere = 10
				if TIMING_COLOR:
					TIMING_COLOR['default backgroundColor'][1] += time.time()-_tm_backgroundColor
					TIMING_COLOR['default backgroundColor'][0] += 1
			else:
				backgroundColor = COLORS['cachedColors_rowLightRefactor']
				self.__colorWhere = 11

		if qgrid_config.HIGHLIGHT_ACTIVE_CELL:
			if self.delegateConfig.get('activeCell') == 	[index.row(), index.column()]:
				return fontColor, QtGui.QBrush(QtGui.QColor(qgrid_config.HIGHLIGHT_ACTIVE_CELL))

		if qgrid_config.HIGHLIGHT_VERTICAL:
			verticalHighlight = self.delegateConfig.get('verticalHighlight')
			if verticalHighlight and colConfigX and colConfigX.code==verticalHighlight:
				return fontColor, QtGui.QBrush(QtGui.QColor(qgrid_config.HIGHLIGHT_ACTIVE_CELL))

		if cellDataX and cellDataX['display'] == 'col not in rowDataX':
			return fontColor, QtGui.QBrush(QtGui.QColor('pink'))
		return fontColor, backgroundColor.qbrush


	def _getColors2019_uglyHackCode(self, columnConfig, COLORS):
		if TIMING:
			tm = time.time()

		colName = columnConfig.code
		if 'yet_another_color_config' in columnConfig:
			# how many ways is this done now?
			color = columnConfig['yet_another_color_config']
			if color and colName not in COLORS:
				COLORS.update({
					colName: True,
					'cachedColors_rowLightRefactor': color,
					'cachedColors_rowDarkRefactor':  color.hsvChange(0, 0, -5),
					'cachedColors_rowHover':         color.hsvChange(0, 15, -10)
				})
		elif 'Shot>sm_schedule' not in COLORS \
			 and (colName.startswith('sched_')\
				  or colName.startswith('shoot_')\
				  or colName == 'comp_week'\
				  or columnConfig.columnGroup == 'Qshot Cut Data'):
			_solan = Color2((69, 67, 100))
			COLORS.update({
				'Shot>sm_schedule': True,
				'cachedColors_rowLightRefactor': _solan,
				'cachedColors_rowDarkRefactor':  _solan.hsvChange(0, 0, -5),
				'cachedColors_rowHover':        _solan.hsvChange(0, 15, -10)
			})

		elif columnConfig.columnGroup in ('Editorial', 'Reel Cut Data'):
			if 'Shot>editorial' not in COLORS:
				color = Color2((72, 63, 77))
				color = Color2(qtstyle.colors.editSummary.gridBackground)
				COLORS.update({
					'Shot>editorial': True,
					'cachedColors_rowLightRefactor': color,
					'cachedColors_rowDarkRefactor':  color.hsvChange(0, 0, -5),
					'cachedColors_rowHover':        color.hsvChange(0, 15, -10)
				})

		elif 'Shot>Version' not in COLORS \
			 and (columnConfig.columnGroup == 'Version'\
				  or columnConfig.code=='version_latest'):
			if 'Shot>Version' not in COLORS:
				color = Color2(qtstyle.colors.versionSummary.gridBackground)
				COLORS.update({
					'Shot>Version':                 True,
					'cachedColors_rowLightRefactor': color,
					'cachedColors_rowDarkRefactor':  color.hsvChange(0, 0, -5),
					'cachedColors_rowHover':         color.hsvChange(0, 15, -10)
				})

		elif columnConfig.datatype == 'task':
			if 'task' not in COLORS:
				color = Color2(qtstyle.colors.taskSummary.gridBackground)
				COLORS.update({
					'task':      True,
					'cachedColors_rowLightRefactor':  color,
					'cachedColors_rowDarkRefactor':   color.hsvChange(0, 0, -5),
					'cachedColors_rowHover':          color.hsvChange(0, 15, -10)
				})

		if TIMING:
			tm = time.time()-tm
			TIMING['BaseDelegate.getColors-pissHack'][0] += 1
			TIMING['BaseDelegate.getColors-pissHack'][1] += tm


# not in use yet
##	def isHovered(self, option, data):
##		return self.delegateConfig['hoverRows']\
##		     and (option.state & QtGui.QStyle.State_MouseOver)\
##		     and not (isinstance(data.value, dict) and 'filmstrip' in data.value)


	_groupRow_textOffset_left = 5
	_groupRow_textOffset_top = 12
	_groupRow_height = 38

	def paintGroupRow(self, painter, option, index):
		""" painter(painter: QPainter, option QStyleOptionViewItem,
		            index: QModelIndex) -> None
		Repaint the top-level item to have a button-look style

		Derrived from http://new-vistrails.googlecode.com/svn/gui/module_palette.py
		GNU GPL v3
		"""
		model = index.model()

		x, y, w, h = option.rect.x(), option.rect.y(), \
			option.rect.width(), option.rect.height()

		darkRect = QtCore.QRect(x, y+10, w, h-10)
		painter.fillRect(darkRect, self._cachedColors['cachedColors_groupRowBackground'])

		# Group display value may be html, so use QTextDocument
		self._doc = QtGui.QTextDocument(self) # resuse?
		self._doc.setTextWidth(w)

		self._doc.setDefaultFont(option.font)
		option.displayAlignment = Qt.AlignTop

		text = model._modelData(index, QtCore.Qt.DisplayRole)
		self._doc.setHtml(text.replace('<br>', ' - '))

		pen = QtGui.QPen(self.cachedColors('cachedColors_groupRowLine'))
		pen.setWidthF(0.6)
		painter.setPen(pen)

		painter.drawLine(QtCore.QLine(x, option.rect.bottom(), w+102, option.rect.bottom()))
		drawBlueLineLeft = len(self.parent().CONTROLLER.MODEL.modelGroupBy2) #len(self.parent().CONTROLLER.grouping()) > 1
		if drawBlueLineLeft:
			painter.drawLine(QtCore.QLine(x, option.rect.top()+10, x, option.rect.bottom()-1))
		pen = QtGui.QPen(self.cachedColors('cachedColors_groupRowBorder'))
		pen.setWidthF(0.6)
		painter.setPen(pen)
		painter.drawLine(QtCore.QLine(x, option.rect.top()+10, w+102, option.rect.top()+10))
		painter.drawLine(QtCore.QLine(x, option.rect.top()+10, x, option.rect.bottom()-1))
		painter.save()

		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		# set text offset
		topLeft = option.rect.topLeft()
		topLeft = QtCore.QPoint(topLeft.x()+self._groupRow_textOffset_left,
								topLeft.y()+self._groupRow_textOffset_top)
		painter.translate(topLeft)
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))

		self._doc.documentLayout().draw(painter, ctx)

		#-------------------------------------------------------------------
		# groupColSummary
		view = self.parent()
		if hasattr(view, 'header'):
			header = view.header()
			groupColSummary = index.internalPointer().itemData.groupColSummary
			if not groupColSummary:
				painter.restore()
				return

			for col, sumValue in groupColSummary.items():
				if sumValue is None:
					continue
				colNum = view.CONTROLLER.COLUMNS.getColNum(col, errors='ignore')
				if colNum is not None:
					tree = self.parent()
					groupLevels = len(tree.CONTROLLER.gridGrouping())

					leftPos = header.sectionViewportPosition(colNum) # goddamnit
					scroll_x = tree.horizontalScrollBar().value()
					header = tree.header()
					rect = QtCore.QRect(
						scroll_x + leftPos - (tree.indentation() * groupLevels) -10,
						5, header.sectionSize(colNum), 20
					)

					if sumValue==0:
						pen = QtGui.QPen(self._cachedColors['cachedColors_greyQColor'])
					else:
						pen = QtGui.QPen(self._cachedColors['cachedColors_lightBlueQColor'])

					pen.setWidthF(2.6)
					painter.setPen(pen)
					painter.drawText(
						rect, Qt.AlignRight | Qt.AlignTop, str(sumValue)
					)

					pen = QtGui.QPen(self._cachedColors['cachedColors_50_50_50_QColor'])
					painter.setPen(pen)

					painter.drawLine(
						QtCore.QLine(
							rect.topRight().x() + 5, rect.top(),
							rect.right() + 5, rect.bottom(),
						)
					)
		painter.restore()

	def isUnderCursor(self, index):
		return self.underCursor['index'] and\
			   (index.row(), index.column()) ==\
			   (self.underCursor['index'].row(), self.underCursor['index'].column())

	def sizeHint(self, option, index):
		if index.internalPointer().isGroupingRow: # This must be at beginning of all sizeHint methods
			return QtCore.QSize(1, self._groupRow_height)
		return QtCore.QSize(1, self.delegateConfig['delegateRowHeight'])

	def sizeHint_groupRow(self, option, index): # deprecate - use super calls
		return QtCore.QSize(1, self._groupRow_height)

	def _debug_info(self, detailed=True):
		return self.parent()._debug_info()
