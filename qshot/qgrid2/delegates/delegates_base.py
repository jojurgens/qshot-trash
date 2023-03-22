from __future__ import print_function, absolute_import

__all__ = ['BaseDelegate']
import time
import datetime as dt
import warnings

import qshot
import qshot.config as qsconfig
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.color import Color2
import qshot.icons2 as qicons2
import qshot.qt.style as qtstyle
import qshot.qt.style.colors as qtstylecolors


from . import editors as qgrid_editors
from .. import config as qgridconfig
from .. import constants as qgconst

from qshot import loggers
import qshot._timing



if qshot._timing.OPTIONS['tx_delegates']:
	TIMING = qshot._timing.MAIN_TIMING['tx_delegates']
else:
	TIMING = False

if qshot._timing.OPTIONS['tx_delegates-getColor']:
	TIMING_COLOR = qshot._timing.MAIN_TIMING['tx_delegates-getColor']
else:
	TIMING_COLOR = False

class BaseDelegate(QtGui.QStyledItemDelegate):
	'''
	Provides a simple way to draw grids for trees

	Derived from blurdev.gui.delegates.griddelegate. Setters, getters and editor
	functionality have been removed.
	'''
	_pixmapCache = QtGui.QPixmapCache
	cellValuePlaceholder = 0

	def __init__(self, parent,
	             globalGridOptions2018 = None,
		         columnSingle = None,
		         delegateConfig = None,
		         editable = True,
		         underCursor = None,

	             # not sure what these are good for - defined by TagDelegate
	             allow_custom = None,
	             listGetter = None,
	             listWidth = None,
	             whatsThisThing = ''):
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
		self.hoverImage = QtGui.QPixmap(r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\gui\resources\icons\help.jpg')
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
				'cachedColors_veryDimmed':       QtGui.QColor(140,140,140)

			})
##			self._cachedColors.pop('rowLight')
##			self._cachedColors.pop('rowDark')

			# hard coded hack to use lighter hover and selection colors if light gui
			if gridColors['gridColors_rowDark'][0] > 150 or gridColors['gridColors_rowDark'][0] > 150:
				self._cachedColors['cachedColors_rowHover'] = Color2(gridColors['light:rowHover'])
				self._cachedColors['cachedColors_rowSelected'] = Color2(gridColors['light:rowSelected'])

			self._cachedColors['cachedColors_rowSelectedDark']       = self._cachedColors['cachedColors_rowSelected'].hsvChange(200, 0, 10)
			self._cachedColors['cachedColors_rowSelected_hover']     = self._cachedColors['cachedColors_rowSelected'].hsvChange(0, 10, 23)
			self._cachedColors['cachedColors_rowSelectedDark_hover'] = self._cachedColors['cachedColors_rowSelectedDark'].hsvChange(0, 10, 23)
			self._cachedColors['cachedColors_rowVerticalSelect']     = self._cachedColors['cachedColors_rowSelected'].hsvChange(0, 20, 0)
			self._cachedColors['cachedColors_rowVerticalSelectDark'] = self._cachedColors['cachedColors_rowSelected'].hsvChange(0, 20, 10)

			cached2 = {}
			for k, v in self._cachedColors.items():
				if isinstance(v, Color2):
					cached2[k] = {
						'color': v,
						'rgb': v.rgb,
						'qbrush': v.qbrush,
						'qcolor': v.qcolor}
				elif isinstance(v, QtGui.QColor):
					rgb = v.red(), v.green(), v.blue()
					cached2[k] = {
						'color':  Color2(rgb),
						'rgb':    rgb,
						'qbrush': QtGui.QBrush(v),
						'qcolor': v}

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


		if qshot.qt._QT5:
			QLine_F = QtCore.QLineF
		else:
			QLine_F = QtCore.QLine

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
			TIMING['drawGrid'][1] += time.time()-tm

	#---------------------------------------------------------------------------

	def __editing(self): pass

	def createEditor(self, parent, option, index):
		self._log.debug('')
		tm = time.time()
		item = index.internalPointer()
		if item.isGroupingRow:
			return
		item, colConfigX, rowDataX, cellDataX = item.rowObject.getRowData(index, item)

		if item.columnConfig(index).code == 'value' \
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
		##if self.columnSingle.datatype in ('filmstrip','thumbnail'):
		##	raise Exception('copyText=False')
		if self.columnSingle.datatype == 'bool':
			return
		if self.columnSingle.showMenuOnDoubleClick:
			return
		##if not self.editable and self.columnSingle.datatype == 'bool':
		##	return

		##if item.isGroupingRow:
		##	return

		if getattr(self.columnSingle, 'copyable', True) is False:
			# huh:
			# not documented; dont allow copying text (when filed is entity hash)
			return

		if self.delegateConfig['delegateRowHeight'] > 35:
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
		if not hasattr(self, 'setAlignment'):
			return
		horizontalAlign = QtCore.Qt.AlignLeft
		if self.columnSingle['datatype'] in ('float', 'int') \
	       or self.columnSingle.get('align')=='right':
			horizontalAlign = QtCore.Qt.AlignRight

		self.eeditor.setAlignment(
	        horizontalAlign|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)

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
		item = index.internalPointer()
		if not item or item.isGroupingRow:
			return item, None, None, None
		else:
			itemX, colConfigX, rowDataX, cellDataX \
			    = item.rowObject.getRowData(index, item, caller='delegate')
			return item, colConfigX, rowDataX, cellDataX


	def paint(self, painter, option, index):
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
		x = self.getColors2019(painter, option, index, colConfigX,
	                           itemX, colConfigX, rowDataX, cellDataX)

		fontColor, backgroundColor = x
		painter.fillRect(option.rect, backgroundColor)

		if TIMING:
			TIMING['BaseDelegate.paint'][0] += 1
			TIMING['BaseDelegate.paint'][1] += time.time()-tm

		self.paintText2019(painter, option, index, colConfigX, rowDataX, cellDataX, fontColor)
		self.drawGrid(painter, option, index, colConfigX)


	def paintText2019(self, painter, option, index, colConfigX, rowDataX, cellDataX,
	                  fontColor, marginLeft=0, marginRight=0,
	                  horizontalAlign=None, verticalAlign=Qt.AlignTop):
		"""Paint unicode text into the cell. Usually called by ``paint()``."""
		if TIMING:
			tm = time.time()
		if cellDataX=='':
			if qshot.DEV2022:
				qshot.RAISE_HELL('paintText2019>cellDataX == "" ')
			else:
				return
		value, value_display = cellDataX, cellDataX['display']
		dark = True
		rect = option.rect
		height = rect.height()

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

		##if verticalAlign==Qt.AlignVCenter and not (height > 2 * self._height):
		##	verticalAlign = Qt.AlignTop

		if colConfigX['align']=='right' and horizontalAlign is None:
			horizontalAlign = Qt.AlignRight
		elif horizontalAlign is None:
			horizontalAlign = Qt.AlignLeft

		# dont paint right into the border
		# painter.setClipRect(rect.x(), rect.y(), rect.width()-2, height)
		painter.drawText(rect.x() + 2 + marginLeft,
				         rect.y() + 2,
				         rect.width() - 10 - (marginLeft + marginRight),
				         height - 4, # not -10, because the row might not be high enough for this
				         verticalAlign | horizontalAlign,
				         value_display)
		painter.restore()
		if TIMING:
			TIMING['BaseDelegate.paintText'][0] += 1
			TIMING['BaseDelegate.paintText'][1] += time.time()-tm


	def paintBackground(self, painter, option, index, columnConfig, drawTopGridLine=False):
		fontColor, backgroundColor = self.getColors2019(painter, option, index, columnConfig)

		if TIMING:
			tm = time.time()
		painter.fillRect(option.rect, backgroundColor)
		self.drawGrid(painter, option, index, columnConfig)

		if TIMING:
			TIMING['BaseDelegate.paintBackground'][0] += 1
			TIMING['BaseDelegate.paintBackground'][1] += time.time()-tm


	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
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
		if TIMING:
			tm_total = time.time()
		if self.gridColors2016['colors_updated_by_gui']: # Some kind of hack that works with the Color Editor. That is currently dead. But leavbing this here as a reminder...
			self.cachedColors()
		if not self._cachedColors:
			# the contents of this is lost when running qdebug.refresh()
			self.cachedColors()
		COLORS = self._cachedColors
		##COLORS2 = self._cachedColors2 - dict with color names, but dom't think it's used much

		self.__colorWhere = 0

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
		# moved entity_type specific things to qgrid\_deprecated\deprecated_2018_delegates.py

# Well, this was a surprise: Checking hover and selected is actually a bit heavy.
# 200 000 calls: 2.3 seconds
# But checking if mouse is over grid is even more expensive. We could cache
# mousePos and viewPort rect on View, I guess
##		tm1 = time.time()
##		viewRect = self._viewport.rect()
##		mousePos = self._parent.mapFromGlobal(QtGui.QCursor().pos())
##		mouseHovering = viewRect.contains(mousePos)
##		TIMING_COLOR['mouseHovering'][1] += time.time()-tm1
##		TIMING_COLOR['mouseHovering'][0] += 1
##		tm1 = time.time()

		if TIMING or TIMING_COLOR:
			tm1 = time.time()
		HOVER = self.delegateConfig['hoverRows']\
			and (option.state & QtGui.QStyle.State_MouseOver)
		self._hover2020 = HOVER
		#	and not (isinstance(cell.value, dict) and 'filmstrip' in cell.value)
		SELECTED = option.state & QtGui.QStyle.State_Selected
		if TIMING_COLOR:
			TIMING_COLOR['option.state'][1] += time.time()-tm1
			TIMING_COLOR['option.state'][0] += 1
			tm1 = time.time()

		if SELECTED and self.delegateConfig['highlightSelectedRow']:
			if index.row() % 2==0:
				backgroundColor = COLORS['cachedColors_rowSelectedDark']
				if HOVER:
					backgroundColor = COLORS['cachedColors_rowSelected_hover']
			else:
				backgroundColor = COLORS['cachedColors_rowSelected']
				if HOVER:
					backgroundColor = COLORS['cachedColors_rowSelected_hover']

			self.__colorWhere = 2
			if TIMING_COLOR:
				TIMING_COLOR['highlightSelectedRow'][0] += 1
				TIMING_COLOR['highlightSelectedRow'][1] += time.time()-tm1


		elif HOVER:
			if index.row() % 2==0:
				backgroundColor = COLORS['cachedColors_rowHover']
			else:
				backgroundColor = COLORS['cachedColors_rowHover']
			self.__colorWhere = 8

			if TIMING_COLOR:
				TIMING_COLOR['hover'][1] += time.time()-tm1
				TIMING_COLOR['hover'][0] += 1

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
					TIMING_COLOR['default backgroundColor'][1] += time.time()-tm1
					TIMING_COLOR['default backgroundColor'][0] += 1
			else:
				backgroundColor = COLORS['cachedColors_rowLightRefactor']
				self.__colorWhere = 11

		if TIMING:
			TIMING['BaseDelegate.getColors'][0] += 1
			TIMING['BaseDelegate.getColors'][1] += time.time()-tm1
			TIMING['BaseDelegate.getColors-total'][1] += time.time()-tm_total
			TIMING['BaseDelegate.getColors-total'][0] += 1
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
				color = Color2(qtstylecolors.editSummary.gridBackground)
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
				color = Color2(qtstylecolors.versionSummary.gridBackground)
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
##		if model.parent(index).isValid():
##			self.paint(painter, option, index)
##		else:
		if 1:
			x, y, w, h = option.rect.x(), option.rect.y(), \
				option.rect.width(), option.rect.height()

			darkRect = QtCore.QRect(x, y+10, w, h-10)
			painter.fillRect(darkRect, self._cachedColors['cachedColors_groupRowBackground'])

			# why are we using a QTextDocument for something this basic?
			self._doc = QtGui.QTextDocument(self) # resuse?
			self._doc.setTextWidth(w)

			self._doc.setDefaultFont(option.font)
			option.displayAlignment = Qt.AlignTop

			text = model._modelData(index, QtCore.Qt.DisplayRole)
			self._doc.setHtml(text)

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
			# groupColSummary
			view = self.parent()
			if hasattr(view, 'header'):
				header = view.header()
				groupColSummary = index.internalPointer().itemData.groupColSummary
				if groupColSummary:
					for col, sumValue in groupColSummary.items():
						colNum = view.CONTROLLER.COLUMNS.getColNum(col, errors='ignore')
						if colNum is not None:
							rect = QtCore.QRect(header.sectionViewportPosition(colNum)-30, 5,
								                header.sectionSize(colNum), 20)

							pen = QtGui.QPen(QtGui.QColor('lightblue')) # light if light theme
							pen.setWidthF(0.6)
							painter.setPen(pen)
							painter.drawText(rect, Qt.AlignRight | Qt.AlignTop, str(sumValue)) # col[0] + '.' +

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