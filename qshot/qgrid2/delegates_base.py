#!/usr/bin/python
# -*- coding: utf-8-*-
'''
http://www.qtcentre.org/threads/16364-row-height-with-QTreeView-and-delegates

I'm not sure if there is a better way of doing this, but your
MyDelegate::sizeHint() will be leaking memory if you do not delete the editor
after calling its sizeHint(). Usually view takes this responsibility but you
are not returning the editor to the view.
'''
import time
import datetime as dt
import warnings

import qshot
import qshot.config as qsconfig
import qshot.configg.gui as guiConfig
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.color import Color2
import qshot.icons2 as qicons2

from _import_modules import *
import editors as qgrid_editors
from config import DELEGATE_DRAW_GRID

import qshot.loggers as loggers
import qshot._timing
_LOGNAME = loggers.get_logname(__file__)

import qshot.configg.gui as config_gui
import qshot.config2.gui as confgui

DISABLE_SHIT = False
TIMING = {#'getColorPissPerColumn': {},
          '__init__': [0, 0],
          'drawGrid': [0, 0],
          'view.paintEvent': [0, 0],
          'BaseDelegate.paint': [0, 0],
          'BaseDelegate.paint - option.state': [0,0],
          'BaseDelegate.drawGrid': [0, 0],
          'BaseDelegate.getData': [0, 0],
          'BaseDelegate.paintText': [0, 0],
          'BaseDelegate.paintBackground': [0, 0],
          'BaseDelegate.getColors-total': [0, 0],
          'BaseDelegate.getColors': [0, 0],
          'BaseDelegate.getColors-pissHack': [0, 0],
          'checkBoxDelegatePaint': [0,0],
          'paintIcon': [0,0],

          'getColors': {
			'highlightSelectedRow': [0,0],
			'HtmlBoxDelegate-QColor-hover': [0,0],
			'HtmlBoxDelegate-QColor-default': [0,0],
			'hover': [0,0],
			'backgroundColor': [0,0],
			'default backgroundColor': [0,0],
			'option.state': [0,0],
		    'ASSTOOL_TEST': [0,0],
		    'mouseHovering': [0,0]
		}}

if qshot._timing.OPTIONS['time_qgrid_delegates']:
	TIMING = qshot._timing.TIMING_DELEGATES['delegates']
else:
	TIMING = False

class GridDelegate(QtGui.QStyledItemDelegate):
	'''
	Provides a simple way to draw grids for trees

	Derived from blurdev.gui.delegates.griddelegate. Setters, getters and editor
	functionality have been removed.
	'''
	__debug = loggers.register_logger(_LOGNAME+'GridDelegate').debug
	_pixmapCache = QtGui.QPixmapCache
	_DELEGATE_DRAW_GRID = DELEGATE_DRAW_GRID

	def __init__(self, parent,
		         columnSingle = None,
		         delegateConfig = None,
		         editable = True,
		         minimumHeight = None,
		         underCursor = None,
		         colors = None,
		         dark = None,
		         **swallow):
		assert parent is not None
		assert colors is None
		if TIMING:
			tm = time.time()
		if TIMING:
			TIMING['BaseDelegate.getColors-total'][0] += 1
			TIMING['BaseDelegate.getColors-total'][1] += time.time()-tm

		QtGui.QStyledItemDelegate.__init__(self, parent)
		self.DICT = self.__dict__
		self.CALLS = 0
		self._parent = parent
		self._viewport = parent.viewport()
		self._cachedColors = {}
		self._cachedColors2 = {}

		self.delegateConfig = delegateConfig
		self.columnSingle = columnSingle
		self.underCursor = underCursor
		self.editable = editable
		self.hoverImage = QtGui.QPixmap(r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\gui\resources\icons\help.jpg')
		self._transparent_png = qicons2.gui.transparent.getQPixmap()
		self.dark = 'dark' in qshot._color_scheme()
		self.cachedColors()

		if self._DELEGATE_DRAW_GRID:
			self._gridPen = QtGui.QPen(Qt.SolidLine)
			self._gridPen.setColor(self.cachedColors('gridLines').qcolor)

		#self.destroyed.connect(self.aboutToBeDestroyed)
		self.closeEditor.connect(self._onCloseEditor) # Prevent crashes due to "delete loops - huh?

		if TIMING:
			TIMING['__init__'][1] += time.time()-tm

	def aboutToBeDestroyed(self):
		""" Prevent crashes due to "delete loops" """ # huh?
		raise Exception('breakpoint')
		try:
			self.gridXConfig['delegate'] = None
		except Exception as err:
			print 'GridDelegate.aboutToBeDestroyed() -', err

##	# man, i dont understand this at all. Are we taking delegate colors from here or from config
##	gridColors2016 = {'colors_updated_by_gui': False,
##		              'gridLines': (47, 47, 47),
##		              'groupRowBackground': (33, 33, 33),
##		              'groupRowLine': (72, 100, 178),
##		              'hoverCells': (62, 76, 52),
##		              'light:rowHover': (255, 251, 209),
##		              'light:rowSelected': (218, 234, 254),
##		              'note:rowDark': (218, 234, 254),
##		              'note:rowLight': (255, 251, 209),
##		              'rowDark':  (47, 47, 47),
##		              'rowLight': (53, 53, 53),
##		              'rowHover': (36, 50, 87),
##		              'rowSelected': '#394a68',
##		              'rowSelectedBlue': (1, 1, 1),
##		              'text': (220, 220, 220)}

	gridColors2016 = {'colors_updated_by_gui': False}
	def cachedColors(self, color=''):

		gridColors = confgui.colors.grid
		if self.columnSingle and 'colorOverrides2019' in self.columnSingle.__dict__.keys():
			gridColors = gridColors.copy()
			gridColors.update(self.columnSingle.colorOverrides2019)

		if not self._cachedColors or gridColors['colors_updated_by_gui']:
			#reload(config_gui)
			self._cachedColors.update({
				'rowSelected':        Color2(gridColors['rowSelected']),
				#'rowHover':          Color2(gridColors['rowHover']),
				'rowHover':           Color2(gridColors['rowDark']).hsvChange(200, 0, 10),
				'fontColor':          Color2(gridColors['text']).qcolor.toRgb(),
				#'font_QColor':       QtGui.QColor(255,0,255),
				#'textDimmed':        QtGui.QColor(175,175,175),

				'rowLightRefactor':   Color2(gridColors['rowLight']),
				'rowDarkRefactor':    Color2(gridColors['rowDark']),

				'groupRowBackground': Color2(gridColors['groupRowBackground']).qcolor,
				'groupRowLine':       Color2(gridColors['groupRowLine']).qcolor,


				'note:rowLight':      Color2(gridColors['rowLight']),
				'note:rowDark':       Color2(gridColors['rowDark']),

				'gridLines':        Color2(gridColors['gridLines']),
				#'textDimmed':       QtGui.QColor(175,175,175),
				'veryDimmed':       QtGui.QColor(140,140,140)

			})
			# hard coded hack to use lighter hover and selection colors if light gui
			if gridColors['rowDark'][0] > 150 or gridColors['rowDark'][0] > 150:
				self._cachedColors['rowHover'] = Color2(gridColors['light:rowHover'])
				self._cachedColors['rowSelected'] = Color2(gridColors['light:rowSelected'])

			self._cachedColors['rowSelectedDark']       = self._cachedColors['rowSelected'].hsvChange(200, 0, 10)
			self._cachedColors['rowSelected_hover']     = self._cachedColors['rowSelected'].hsvChange(0, 10, 23)
			self._cachedColors['rowSelectedDark_hover'] = self._cachedColors['rowSelectedDark'].hsvChange(0, 10, 23)
			self._cachedColors['rowVerticalSelect']     = self._cachedColors['rowSelected'].hsvChange(0, 20, 0)
			self._cachedColors['rowVerticalSelectDark'] = self._cachedColors['rowSelected'].hsvChange(0, 20, 10)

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


	def drawGrid(self, painter, option, index, colConfigX=None,
	             drawTopGridLine=False, drawBottomLine=False):
		""" draw grid lines for this item """
		if not DELEGATE_DRAW_GRID:
			return
		#if not self._parent.CONTROLLER.grouping():
		#	return
		if 'Column' not in str(colConfigX):
			raise RuntimeError('colConfigX')
		if DISABLE_SHIT or QtGui.qt5 or not self.delegateConfig['showGridLines']:
			return
		if TIMING:
			tm = time.time()

		painter.setBrush(Qt.NoBrush)
		##if getattr(colConfigX, 'step', None):
		##	pen = QtGui.QPen(QtGui.QColor(55,55,55))

		##pen = QtGui.QPen(self.cachedColors('gridLines').qcolor)
		##pen.setWidthF(0.8)
		painter.setPen(self._gridPen)

		# draw the lines
		lines = []
		rect = option.rect

		# add the column line
		if self.delegateConfig['showColumnBorders']:
			lines.append(QtCore.QLine(rect.right(), rect.y(),
						              rect.right(), rect.bottom()))

		# determine if this line should be drawn to the 0 mark
		x = rect.x()
		if not ((self.delegateConfig['showTree'] \
				 and self.delegateConfig['showColumnBorders']) or index.column()):
			x = 0
		elif not index.column() and x:
			lines.append(QtCore.QLine(x, rect.y(), x, rect.bottom()))

		# add the bottom line
		if drawBottomLine:# or getattr(colConfigX, 'step', None):
			lines.append(QtCore.QLine(x, rect.bottom(), rect.right(), rect.bottom()))
		if drawTopGridLine:
			lines.append(QtCore.QLine(x, rect.y(), rect.right(), rect.y()))

		painter.drawLines(lines)
		if TIMING:
			TIMING['drawGrid'][0] += 1
			TIMING['drawGrid'][1] += time.time()-tm

	#---------------------------------------------------------------------------

	def __editing(self): pass

	def createEditor(self, parent, option, index):
		self.__debug('')
		tm = time.time()
		item = index.internalPointer()
		if item.isGroupingRow:
			return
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
		print 'EDIT:',round(time.time()-tm, 3)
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

		if not self.editable:
			return
		value = self.eeditor.getValue()

		if qsconfig.PRINT_SETTING_DATA:
			item = index.internalPointer()
			print "\n$edit: setModelData %s='%s'" %\
			      (item.columnConfig(index.column()).code, value)

		if not value and self.columnSingle.code == 'code':
			# temp bugfix when accidentally showing editor on code column
			# todo: have validators and shit
			# crashy: raise RuntimeError('Cannot set code to nada')
			print 'Cannot set code to nada'
			return

		model = model or self.parent().model()
		model.setData(index, value, Qt.EditRole)
##		if hasattr(self.eeditor, 'afterSetModelData'):
##			self.eeditor.afterSetModelData(index, value)

##		self.closeEditor.emit(editor, QtGui.QAbstractItemDelegate.NoHint)


	def updateEditorGeometry(self, editor, option, index):
		self.__debug('')
		editor.setGeometry(option.rect)


class BaseDelegate(GridDelegate):
	cellValuePlaceholder = 0

	def getCellDataX(self, index):
##		tm = time.time()
		item = index.internalPointer()
		if item.isGroupingRow:
			return item, None, None, None

		rowObjectX = item.rowObject
		rowDataX = rowObjectX._rowSourceData
		if rowObjectX.LAZY_TUPLES:
			colConfigX = rowObjectX.LAZY[index.column()][1]
		else:
			if rowObjectX.TOTALLY_FUCKING_REFACTOR:
				colConfigX = rowObjectX.DATA.columns[index.column()]
			else:
				colConfigX = rowObjectX.LAZY[index.column()]['columnConfig']

		if colConfigX.code in rowObjectX._cachedAttributes:
			cachedAttribute = rowObjectX._cachedAttributes[colConfigX.code]
			##if cachedAttribute.get('cellValuePlaceholder'):
			##	self.__class__.cellValuePlaceholder += 1
			##	#print 'cellValuePlaceholder', self.cellValuePlaceholder
			##	self # breakpoint
			##else:
			return (item, colConfigX, rowDataX,
		            rowObjectX._cachedAttributes[colConfigX.code])

		if getattr(colConfigX, 'dataSetter', None):
			cellDataX = colConfigX.dataSetter(item, rowObjectX, colConfigX, rowDataX)
			if cellDataX.get('missingAssets'):
				warnings.warn('missingAssets hack')
			else:
				rowObjectX._cachedAttributes[colConfigX.code] = cellDataX
			return (item, colConfigX, rowDataX, cellDataX)

		elif colConfigX.code in rowDataX:
			value = rowDataX[colConfigX.code]

		else:
			value = 'col not in rowDataX'

		if value is None:
			value_display = ''
		elif colConfigX.datatype != 'str':
			value_display = str(value)
		else:
			value_display = value

		cellDataX = {'value': value,
		             'display': value_display}

##		tm = time.time()-tm
##		if TIMING:
##			TIMING['BaseDelegate.getData'][0] += 1
##			TIMING['BaseDelegate.getData'][1] += tm

##		t = qshot._timing.MAIN_TIMING['qgrid.data.setData']
##		t[0] += 1
##		t[1] += tm
##		if t[0] % 1000 == 0:
##			print 'getData', t[0], round(t[1], 3)
		return item, colConfigX, rowDataX, cellDataX


	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		# Hacky test for issue with paint getting hammered constantly. Doesnt
		# seem to be a problem at the moment, so it's disabled
		#print 'paint', colConfigX.code, QtGui.QCursor.pos().x()
		##if colConfigX is not None \
		##   and QtGui.QCursor.pos().x() > 2600:
		##	# Goddamn bug: paint keeps getting called even when it shouldnt.
		##	# Print all calls when cursor is OUTSIDE window - normally there
		##	# shouldnt be any, so if we keep seeing a gazillion prints here,
		##	# it means something fishy is still going on.
		##	print 'paint', colConfigX.code, QtGui.QCursor.pos().x(),\
		##	      (self.parent().topLevelWidget().width()
		##	       - self.parent().topLevelWidget().pos().x())

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		if TIMING:
			tm = time.time()

		# Avoid ugly stipled selection border
		option.state &= ~QtGui.QStyle.State_HasFocus
		if TIMING:
			TIMING['BaseDelegate.paint - option.state'][0] += 1
			TIMING['BaseDelegate.paint - option.state'][1] += time.time()-tm

		if itemX.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index)

		fontColor, backgroundColor = self.getColors2019(painter, option, index, colConfigX)
		painter.fillRect(option.rect, backgroundColor)

		if TIMING:
			TIMING['BaseDelegate.paint'][0] += 1
			TIMING['BaseDelegate.paint'][1] += time.time()-tm

		self.paintText2019(painter, option, index, colConfigX, rowDataX, cellDataX, fontColor)
		self.drawGrid(painter, option, index)

##	def paintEmptyCell(self, painter, option, index, cell):
##		fontColor, backgroundColor = self.getColors(painter, option, index, cell)
##		painter.fillRect(option.rect, backgroundColor)
### fastgrid removed self.drawGrid
####		except
####		import qshot.lib.helpers as h
####		self.drawGrid(painter, option, index)
####		painter.setPen(QtGui.QColor(111,111,111).toRgb())
####		painter.drawText(r.x() + 5,
####                         r.y() + 2,
####                         r.width(),
####                         r.height(),
####                         Qt.AlignLeft | Qt.AlignTop,
####                         h.address(cell))


	def paintText2019(self, painter, option, index, colConfigX, rowDataX, cellDataX,
	                  fontColor, marginLeft=0, marginRight=0,
	                  horizontalAlign=None, verticalAlign=Qt.AlignTop):
		"""Paint unicode text into the cell. Usually called by ``paint()``."""
		#print 'p'
		if TIMING:
			tm = time.time()
		value, value_display = cellDataX, cellDataX['display']
		dark = True
		rect = option.rect
		height = rect.height()

		DONT_SET_FONT = False # temp disable font seting for timing purposes
		if not DONT_SET_FONT:
			painter.save()
			if colConfigX.textColor:
				# this is kinda sucky and should be cleaned up a bit
				painter.setPen(fontColor)
			elif fontColor:
				painter.setPen(fontColor.toRgb())
			else:
				painter.setPen(self.cachedColors('font_QColor'))

			#if cell._rowSourceData.get('entity_type')=='Note'\
			#   and cell._columnConfig['code']=='subject':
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

		if verticalAlign==Qt.AlignVCenter and not (height > 2 * self._height):
			verticalAlign = Qt.AlignTop

		if colConfigX['align']=='right' and horizontalAlign is None:
			horizontalAlign = Qt.AlignRight
		elif horizontalAlign is None:
			horizontalAlign = Qt.AlignLeft

		painter.drawText(rect.x() + 2 + marginLeft,
				         rect.y() + 2,
				         rect.width() - 4 - (marginLeft + marginRight),
				         height - 4, # not -10, because the row might not be high enough for this
				         verticalAlign | horizontalAlign,
				         value_display)
		if not DONT_SET_FONT:
			painter.restore()
		if TIMING:
			TIMING['BaseDelegate.paintText'][0] += 1
			TIMING['BaseDelegate.paintText'][1] += time.time()-tm


	def paintBackground(self, painter, option, index, columnConfig, drawTopGridLine=False):
		fontColor, backgroundColor = self.getColors2019(painter, option, index, columnConfig)
##		print 'paintBackground:',backgroundColor.color().red(),backgroundColor.color().green(),backgroundColor.color().blue()

		if TIMING:
			tm = time.time()
		painter.fillRect(option.rect, backgroundColor)
		self.drawGrid(painter, option, index, columnConfig)

		if TIMING:
			TIMING['BaseDelegate.paintBackground'][0] += 1
			TIMING['BaseDelegate.paintBackground'][1] += time.time()-tm


	def getColors2019(self, painter, option, index, columnConfig):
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
		if self.gridColors2016['colors_updated_by_gui']:
			self.cachedColors()
		if not self._cachedColors:
			# the contents of this is lost when running qshot.lib.refresh
			self.cachedColors()
		COLORS = self._cachedColors
		COLORS2 = self._cachedColors2

		if DISABLE_SHIT:
			return COLORS['fontColor'], COLORS['rowLightRefactor'].qbrush

		self.__colorWhere = 0

		self._getColors2019_uglyHackCode(columnConfig, COLORS)


		if columnConfig.textColor:
			if 'textColor_qcolor' not in columnConfig:
				columnConfig.textColor_qcolor = columnConfig.textColor.qcolor
			fontColor = columnConfig.textColor_qcolor
		else:
			fontColor = COLORS['fontColor']
		#fontColor = COLORS['fontColor']
		#DISABLE_FUCKERS
		#if columnConfig.code in ('xsheet_created','audio_created')\
	#   and cell.value and cell.value > dt.date(2015, 3, 1):
		#	fontColor = QtGui.QColor(246,255,0) # temp hack 2015-04-30
		#elif cell.get('textColor'):
		#	fontColor = cell['textColor'].qcolor
		#elif 'Shot>' in columnConfig.code:
		#	fontColor = COLORS['textDimmed']
		#else:
		#	fontColor = COLORS['fontColor']

		#DISABLE_FUCKERS:
		#if cell._rowSourceData.get('entity_type')=='Note'\
		#   and 'new_value' not in cell._rowSourceData: # EventLog
		#	if cell._rowSourceData['closed']:
		#		# closed notes textColor hack
		#		fontColor = QtGui.QColor(133,133,133)
		#	elif columnConfig['code']=='subject':
		#		fontColor = QtGui.QColor(240,240,240)
	#
		#if isinstance(cell, dict):
		#	# version_latest error wtf
		#	return fontColor, QtGui.QBrush(QtGui.QColor('red'))


# Well, this was a surprise: Checking hover and selected is actually a bit heavy.
# 200 000 calls: 2.3 seconds
# But checking if mouse is over grid is even more expensive. We could cache
# mousePos and viewPort rect on View, I guess
##		tm1 = time.time()
##		viewRect = self._viewport.rect()
##		mousePos = self._parent.mapFromGlobal(QtGui.QCursor().pos())
##		mouseHovering = viewRect.contains(mousePos)
##		TIMING['getColors']['mouseHovering'][1] += time.time()-tm1
##		TIMING['getColors']['mouseHovering'][0] += 1
##		tm1 = time.time()

		if TIMING:
			tm1 = time.time()
		HOVER = self.delegateConfig['hoverRows']\
			and (option.state & QtGui.QStyle.State_MouseOver)
		#	and not (isinstance(cell.value, dict) and 'filmstrip' in cell.value)
		SELECTED = option.state & QtGui.QStyle.State_Selected
		if TIMING:
			TIMING['getColors']['option.state'][1] += time.time()-tm1
			TIMING['getColors']['option.state'][0] += 1
			tm1 = time.time()

		#if cell.foregroundColor:
		#	raise Exception("return fontColor, cell.foregroundColor.qbrush")

		# selected
		#elif self.delegateConfig.get('verticalHighlight') == columnConfig.code:
		#	backgroundColor = COLORS['rowVerticalSelect']#.qbrush
	#
		#	if index.row()%2==0:
		#		backgroundColor = COLORS['rowVerticalSelectDark']
		#	self.__colorWhere = 1

		if SELECTED and self.delegateConfig['highlightSelectedRow']:
			if index.row() % 2==0:
				backgroundColor = COLORS['rowSelectedDark']
				if HOVER:
					backgroundColor = COLORS['rowSelectedDark_hover']
			else:
				backgroundColor = COLORS['rowSelected']
				if HOVER:
					backgroundColor = COLORS['rowSelected_hover']

			self.__colorWhere = 2
			if TIMING:
				TIMING['getColors']['highlightSelectedRow'][0] += 1
				TIMING['getColors']['highlightSelectedRow'][1] += time.time()-tm1


		elif HOVER:
			# todo: id HtmlBoxDelegate
##			if 1:#'HtmlBoxDelegate' in str(self):
##				backgroundColor = COLORS['rowHover']
##				if TIMING:
##					TIMING['getColors']['HtmlBoxDelegate-QColor-hover'][1] += time.time()-tm1
##					TIMING['getColors']['HtmlBoxDelegate-QColor-hover'][0] += 1
##				return fontColor, backgroundColor
##			else:
			if index.row() % 2==0:
				backgroundColor = COLORS['rowHover']
			else:
				backgroundColor = COLORS['rowHover']
			self.__colorWhere = 8
			if TIMING:
				TIMING['getColors']['hover'][1] += time.time()-tm1
				TIMING['getColors']['hover'][0] += 1

		#elif cell['backgroundColor']:
		#	# user specified color
		#	color = cell['backgroundColor']
		#	self.__colorWhere = 4
		#
		#	if (option.state & QtGui.QStyle.State_MouseOver):
		#		# mouseover; increase saturation and brightness
		#		color = color.mouseOver
		#		self.__colorWhere = 5
		#
		#	elif index.row()%2==0:
		#		# odd row; increase brightness
		#		color = color.alternateRow
		#		self.__colorWhere = 6
		#	TIMING['getColors']['cell.backgroundColor'][0] += 1
		#	TIMING['getColors']['cell.backgroundColor'][1] += time.time()-tm1

		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']\
			   and self.__class__.__name__ != 'HtmlBoxDelegate':
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = COLORS['rowDarkRefactor']
					self.__colorWhere = 9
				else:
					# no alternating colors in boxView
					backgroundColor = COLORS['rowLightRefactor']
					self.__colorWhere = 10
				if TIMING:
					TIMING['getColors']['default backgroundColor'][1] += time.time()-tm1
					TIMING['getColors']['default backgroundColor'][0] += 1
			else:
				backgroundColor = COLORS['rowLightRefactor']
				self.__colorWhere = 11

		if TIMING:
			TIMING['BaseDelegate.getColors'][0] += 1
			TIMING['BaseDelegate.getColors'][1] += time.time()-tm1
			TIMING['BaseDelegate.getColors-total'][1] += time.time()-tm_total
			TIMING['BaseDelegate.getColors-total'][0] += 1

##		if qsconfig.ASSTOOL_TEST:
##			tm1 = time.time()
##			#view = self.parent()
##			#if hasattr(view, 'ACTIVE_ITEM'):
##			#	HIHIHIJHIHIHI = self.parent().ACTIVE_ITEM == [index.row(), index.column()]
##	#
##			#	if HIHIHIJHIHIHI:
##			#		if columnConfig.code.startswith('task:'):
##			#			backgroundColor = QtGui.QBrush(QtGui.QColor(28, 130, 123))
##			#			return fontColor, backgroundColor
##			self.__class__.__name__ != 'HtmlBoxDelegate'
##			TIMING['getColors']['ASSTOOL_TEST'][1] += time.time()-tm1
##			TIMING['getColors']['ASSTOOL_TEST'][0] += 1

		#print backgroundColor.rgb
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
					'rowLightRefactor':        color,
					'rowDarkRefactor':         color.hsvChange(0, 0, -5),
					'rowHover':        color.hsvChange(0, 15, -10)
				})
		elif 'Shot>sm_schedule' not in COLORS \
			 and (colName.startswith('sched_')\
				  or colName.startswith('shoot_')\
				  or colName == 'comp_week'\
				  or columnConfig.columnGroup == 'Qshot Cut Data'):
			_solan = Color2((69, 67, 100))
			COLORS.update({
				'Shot>sm_schedule': True,
				'rowLightRefactor': _solan,
				'rowDarkRefactor':  _solan.hsvChange(0, 0, -5),
				'rowHover':        _solan.hsvChange(0, 15, -10)
			})

		elif columnConfig.columnGroup in ('Editorial', 'Reel Cut Data'):
			if 'Shot>editorial' not in COLORS:
				color = Color2((72,63,77))
				COLORS.update({
					'Shot>editorial': True,
					'rowLightRefactor': color,
					'rowDarkRefactor':  color.hsvChange(0, 0, -5),
					'rowHover':        color.hsvChange(0, 15, -10)
				})

		elif 'Shot>Version' not in COLORS \
			 and (columnConfig.columnGroup == 'Version'\
				  or columnConfig.code=='version_latest'\
				  and qsconfig.VERSIONS_IN_SHOTLIST):
			if 'Shot>Version' not in COLORS:
##				color = Color2((48,64,63))
##				color = Color2((56,64,63))
				color = Color2((54,62,67))
				COLORS.update({
					'Shot>Version': True,
					'rowLightRefactor': color,
					'rowDarkRefactor':  color.hsvChange(0, 0, -5),
					'rowHover':     color.hsvChange(0, 15, -10)
				})

		elif columnConfig.datatype == 'task':
			if 'task' not in COLORS:
				import qshot.configg.gui
				colorConfig = qshot.configg.gui.look['colors']['taskSummary']['gridBackground']
	##			color = Color2((69,92,67))
				color = Color2((54,64,53))
				#color = Color2(colorConfig)
				COLORS.update({
					'task':      True,
					'rowLightRefactor':  color,
					'rowDarkRefactor':   color.hsvChange(0, 0, -5),
					'rowHover':  color.hsvChange(0, 15, -10)
				})
			##c = COLORS
			##print '\n'.join([
			##    ('\nrowLightRefactor: %s' % str(c['rowLightRefactor'].rgb)),
			##    ('rowDarkRefactor: %s'  % str(c['rowDarkRefactor'].rgb)),
			##    ('rowHover: %s' % str(c['rowHover'].rgb))])


		if TIMING:
			tm = time.time()-tm
##			TIMING['getColorPissPerColumn'].setdefault(colName, [0,0])
##			TIMING['getColorPissPerColumn'][colName][0] += 1
##			TIMING['getColorPissPerColumn'][colName][1] += tm

			TIMING['BaseDelegate.getColors-pissHack'][0] += 1
			TIMING['BaseDelegate.getColors-pissHack'][1] += tm
# not in use yet
##	def isHovered(self, option, data):
##		return self.delegateConfig['hoverRows']\
##		     and (option.state & QtGui.QStyle.State_MouseOver)\
##		     and not (isinstance(data.value, dict) and 'filmstrip' in data.value)


	_groupRow_textOffset_left = 5
	_groupRow_textOffset_top = 10
	_groupRow_height = 35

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
			painter.fillRect(darkRect, self.cachedColors('groupRowBackground'))

			# why are we using a QTextDocument for something this basic?
			self._doc = QtGui.QTextDocument(self) # resuse?
			self._doc.setTextWidth(w)

			self._doc.setDefaultFont(option.font)
			option.displayAlignment = Qt.AlignTop

			text = model.data(index, QtCore.Qt.DisplayRole)
			text += ': ' + str(index.internalPointer()).split(' ')[-1][:-1]
			self._doc.setHtml(text)

			pen = QtGui.QPen(self.cachedColors('groupRowLine')) # light if light theme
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
##			print 'sav-x1'
			painter.save()
##			print 'sav-x1'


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
			header = view.header()
			groupColSummary = index.internalPointer().itemData.groupColSummary
			if groupColSummary:
				for col, sumValue in groupColSummary.items():
					colNum = view.CONTROLLER.COLUMNS.getColNum(col, errors='ignore')
					if colNum is not None:
						rect = QtCore.QRect(header.sectionViewportPosition(colNum)-16, 5,
							                header.sectionSize(colNum), 20)

						pen = QtGui.QPen(QtGui.QColor('grey')) # light if light theme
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
##			print 'sizeHint_groupRow', self._groupRow_height
			return QtCore.QSize(1, self._groupRow_height)
		return QtCore.QSize(1, self.delegateConfig['rowHeight'])


	def sizeHint_groupRow(self, option, index): # deprecate - use super calls
##		print 'sizeHint_groupRow', self._groupRow_height
		return QtCore.QSize(1, self._groupRow_height)

	def _debug_info(self, detailed=True):
		errlog = self.parent()._debug_info()
		return errlog

