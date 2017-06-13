import os, sys, time
import datetime as dt
import pprint
import warnings
import qshot.config as qshotConfig
from qshot.lib.dicts import DictMixin
import qshot.lib.helpers as h
from qshot.qt.color import Color2 # temp backw compatible hack

from _import_modules import *
import _import_modules as CONFIG

import qshot.loggers
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Row(DictMixin):
	def __init__(self, data, columns):
		if isinstance(data, dict):
			self.__dict__ = data.copy()
			self._rowSourceData = data # this will be changed, dont use it
		else:
			self.__dict__ = data.__dict__.copy() # if Entity - eg UserEntity
			self._rowSourceData = data

		self._columns = columns
		self._lazyColumns = {}
		self.LAZY = []

	def __setitem__(self, key, value):
		if key == 'tasks':
			raise KeyError('tasks')
		self.__dict__[key] = value

	def __getitem__(self, key):
		return self.__dict__[key]

	def __len__(self):
		return len(self.__dict__)

	def __repr__(self):
		return '<Row object at %s>' % hex(id(self)).upper().replace('X', 'x')

	def get(self, key, x=0):
		raise AttributeError('use rowGet')

	# note: The method names are stupid, I know, but it makes it easier to
	# locate usage of them when searching
	def rowGet(self, key, default=-666):
		if key in ('',' '):
			return PLACEHOLDER
		if key not in self.__dict__ and default==-666:
			raise KeyError(key)
		return self.__dict__.get(key, default)

	def rowGetCell(self, key, eager=False, caller=''):
		if isinstance(key, QtCore.QModelIndex):
			key = key.column()
		if isinstance(key, int):
			key = self._columns._columns_[key].code

		if key=='tasks' and 'tasks' not in self.__dict__:
			print "key=='tasks' and 'tasks' not in self.__dict__"
			return None
		cell = self.__dict__[key]
		if isinstance(cell, PlaceHolderCell):
			if eager:
				cell = self._replacePlaceHolderCell(key, caller+'Row.rowGetCell.')
			else:
				return None
		return cell

	def rowGetCellValue(self, key, eager=False):
		cell = self.rowGetCell(key, eager)
		if not cell:
			return self.LAZY[0]['rowSourceData'][key]
		return cell.value

	def _replacePlaceHolderCell(self, colname, caller=''):
		tm = time.time()
		c = dict((x['key'], x) for x in self.LAZY)[colname]
		#row = self.DATA.rows[rowNum]
		#c = row.LAZY[colNum]
		cellClass = c['class']
		cell = cellClass(c['rowNum'], c['key'], c['rowSourceData'],
                         c['columnConfig'],
                         gridConfig = c['gridConfig'],
                         requestRefreshCallback = c['requestRefreshCallback'],
                         sourceData = c['sourceData'],
                         controller = c['controller'])
		self[c['key']] = cell

##		qshot.loggers.MAIN_TIMING['qgrid.data']['delayed init Cell'] += time.time()-tm
##		qshot.loggers.MAIN_TIMING['qgrid.data']['delayed cellCount'] += 1
		return cell


class GroupingRow(DictMixin):
	def __init__(self, data):
		self.__dict__ = data
		self._rowSourceData = self.__dict__

	def rowGet(self, key):
		return self.__dict__

# /end fastgrid------------------------------------------------------------------

TIMING = qshot.loggers.MAIN_TIMING['qgrid.data']

class Cell(DictMixin):
	__debug = register_logger(_LOGNAME+'.Cell').debug
	_lazySetData = False
	_inherit_from_columnConfig = (
		'textColor', 'cellContextMenu', 'isGroupingRow')

	_required_keys = ('backgroundColor','foregroundColor')
	_pixmaps = {}

	def __init__(self,
		         rowNum,
		         key,
		         rowSourceData,
		         columnConfig,
		         requestRefreshCallback = None,
		         gridConfig = None,
		         sourceData = None,
		         controller = None):
		self.requestRefreshCallback = requestRefreshCallback
		self.gridConfig = gridConfig
		self.controller = controller
		if not controller:
			controller
		self.sourceData = sourceData
		self.colName = key

		for k in self._inherit_from_columnConfig:
			self.__dict__[k] = columnConfig.get(k)

		for k in self._required_keys:
			self.__dict__[k] = None

		self._columnConfig = columnConfig
		self._rownum = rowNum
		self._rowSourceData = rowSourceData
		self.highlighted = False

		self.value = rowSourceData.get(key,
				                       CONFIG.missing_celldata_placeholder)

		if not self._lazySetData or self._setDataForSorting:
			self.set_data()

	def __repr__(self):
		return "<%s('%s') at %s>" % (self.__class__.__name__,
		                           self._columnConfig['code'],
		                           str(hex(id(self)).upper().replace('X', 'x'))[0:-1])

	@property
	def _column(self):
		#prinxt 'desecrated: _column'
		return self._columnConfig

	@property
	def _celldata(self):
		#prinxt 'desecrated: _celldata'
		return self.value

	@property
	def _cell(self):
		#prinxt 'desecrated: _cell'
		return self.value

	@property
	def _row_sourcedata(self):
		#prinxt 'desecrated: _row_sourcedata'
		return self._rowSourceData


	def __getattr__(self, key):
		if key=='value_grouping':
			return self.value_display
		if key=='value_sort':
			self.__dict__['value_sort'] = self.value_display
			return self.value_sort
		if key in ('value', 'value_display'):
			self.setCellData()
			if 'value_display' not in self.__dict__:
				if self.value == 'deferred_load':
					return ''
				self.set_data()
				raise Exception("self.set_data() did not set the 'value_display' attribute")
			if key == 'value_display':
				self.requestRefreshCallback()

			if key == 'value_sort':
				return self.__dict__['value_sort']
			else:
				return self.__dict__['value_display']

		elif key=='tooltip': # lazy setting
			self.tooltip = self.get_tooltip()
			return self.tooltip
		elif key in ('foregroundColor',):
			return None
		else:
			raise KeyError(key)



	def __getitem__(self, key):
		if key =='_column':
			return self._column
		if key =='_celldata':
			return self._celldata
		if key =='_cell':
			return self._cell
		if key =='_row_sourcedata':
			return self._row_sourcedata

		if key == 'tooltip':
			self.tooltip = self.get_tooltip()
			return self.tooltip

		return getattr(self, key) # must use getattr, in case we need to init lazy values


	def set_data(self):
		tm = time.time()
		colConfig = self._columnConfig
		self.value_edit = self.value
		if colConfig.code=='sequences' and self.value: # hnggh, when do we use this?
			values = []
			# VERY TEMP HACK!!! asset page sequence field
			for seq in self.value:
				code = seq['code']
				if code.endswith('.0'):
					seq['name'] = 'q'+str(int(code[1:4]))
				else:
					seq['name'] = 'q'+str(float(code[1:]))

		if self.value in (None,''):
			# set value display to empty string when value is nada
			self.value_display = ''
			self.value_sort = 'zzzzzz'

		elif colConfig.datatype=='bool':
			self.value_display = 'yes' if self.value in (True,1,'1') else 'no'
			self.value_sort = 'a' if self.value in (True,1,'1') else 'b'

		elif colConfig.datatype in ('float','id','int'):
			self.value_display = str(self.value)
			self.value_sort = self.value

		elif isinstance(self.value, basestring):
			self.value_display = self.value
			self.value_sort = self.value.lower()

		elif isinstance(self.value, (dt.date, dt.datetime)):
			if not colConfig.datatype in ('date','datetime'):
				if 'qshot-dev' in __file__:
					warnings.warn('column %s is datetime, has type %s' % (colConfig.code, colConfig.datatype))

			import qshot.entities.prettydate as fucka
			fucka.nicestDateSetterEver(self)

		elif isinstance(self.value, dict):
			if 'code' in self.value:
				self.value_display = self.value['code']
				self.value_sort = self.value_display
			else:
				self.value_display = str(self.value)
				self.value_sort = self.value_display
		else:
			# any other data types are displayed as string
			self.value_display = str(self.value)
			self.value_sort = self.value_display

		self._time = time.time()-tm
	setGridDatax = set_data


	def cellInject(self, value, model, highlight, log_inject):
		if log_inject:
			self.__debug('')
		self.value = value
		try:
			self.set_data(value) # if is task, hack clean up
		except:
			self.set_data()
		if highlight:
			self.highlightCell(model)


##	highlight_color = (91,131,177)
##	highlight_color = (128,159,195)
##	highlight_color = (76,120,171) # blue
##	highlight_color = (113,154,93) # ligh green
	highlight_color = (93,129,75)

	def highlightCell(self, model, color=None,
	                  duration=1000, blockSignals=False):
		#self.foregroundColor = Color2((71,127,83))
		# self.highlight_color = (99,64,75)
		#color = color or (99,64,75)
		color = color or self.highlight_color
		self.foregroundColor = Color2(color)
		self.highlighted = True

		if not blockSignals:
			model.layoutChanged.emit()
		def restore_color():
			self.foregroundColor = None
			self.highlighted = False
			model.layoutChanged.emit()
		QtCore.QTimer.singleShot(duration, restore_color)


	def get_tooltip(self):
		# TODO: font metrics
		if self.__dict__.get('tooltip'):
			return self.__dict__['tooltip']
		if self._columnConfig.showTooltip:
			# gotta improve this - pass tooltip as part of data, and wordwrap and stuff
			if self.value_display \
			   and len(self.value_display) > 80 \
			   and self._columnConfig.get('wrapTooltip') is not False:
				return h.wordwrap(self.value_display, 70)
			return self.value_display
		return ''

	def validate(self, value):
		return True, value, ''


##	def highlight(self, settings=None):
##		self.foregroundColor = Color2((71,127,83))
##		def restore_color():
##			self.foregroundColor = None
##			#model.layoutChanged.emit()
##		QtCore.QTimer.singleShot(500, restore_color)



class DisplayData(QtCore.QObject):
	'''Convert list of keys/values to list of dicts for each entry,
	containing all required formatting info etc.

	We try to handle as much as possible of the formatting in this class, rather
	than in the model's ``data`` method (or the column's delegate).

	``Model.data`` is called tens of thousands of times, so performing lots of
	function calls and data lookups there will slow the things down. For
	example, there is no need to figure out the font or text color of a cell
	every time it is refreshed by ``Model.data``; we might as well set that here
	while parsing the data that will be displayed.
	'''
	__debug = register_logger(_LOGNAME+'.DisplayData').debug
	emitLayoutChanged = QtCore.pyqtSignal() # tells the model to emit layoutChanged

	COLOR2 = False

	_required_keys = ('datatype', 'backgroundColor', 'textColor', 'tooltip')
	_required_keys2 = ('isGroupingRow',)

	# cache all QColor instances, to avoid creating the same colors over and over again
	__colorsXXX = {}

	def __init__(self, data, columns, controller, requestRefreshCallback=None,
		         gridConfig=None, **kwargs):
		super(DisplayData, self).__init__(None)
		self.__debug('DisplayData')
		self.timing = {
			'setText': 0,
			'setAlign': 0,
			'setIcon': 0,
			'checkPath': 0,
			'setTextColor': 0,
			'setbackgroundColor': 0,
			'setTooltip': 0,
			'timecodes': []
		}
		self.DIE = False
		self.DICT = self.__dict__
		self.controller = controller
		self.requestRefreshCallback = requestRefreshCallback
		self.gridConfig = gridConfig

		data = data or []
		self.sourceData = data
		self.columns = columns
		self.columnNames = self.columns.getColumnNames()

		self._args = kwargs
		self.rows = []

		if isinstance(self.sourceData, list):
			sourceData = self.sourceData
		else:
			sourceData = self.sourceData._raw # api.QueryResult - hacky bananaman
		self._dataLength = len(sourceData)

		for i, row in enumerate(sourceData):
			if self.DIE:
				return
			self.rows.append(self.setRowData(i, row))

		if qshotConfig.debug['print_load_time']:
			print 'ADD %i ROWS/%i CELLS in %s seconds' % (self.length,
						                                  self.CELL_COUNT,
						                                  round(self.ROW_TIME,3))

	@property
	def data(self):
		print 'DEPRECTAED: DisplayData.data'
		return self.rows

	def clear(self):
		self.rows = []
		self.sourceData = []

	@property
	def length(self):
		if isinstance(self.sourceData, list):
			return len(self.sourceData)
		else:
			return len(self.sourceData._raw) # query iter

	def highlightRows(self, rows):
		#return
		self.__debug('')
		def setHighlight(onOff):
			highlighted = False
			for row in rows:
				# project creating passes lord knows what
				# note passes indexes
				if isinstance(row, QtCore.QModelIndex) and row.isValid():
					item = row.internalPointer()
					if item: # CRASHED here when doing row.internalPointer().itemData!!!
						if not getattr(item, 'itemData', None):
							print item, 'has no itemData'
							continue
						for cell in item.itemData:
							if isinstance(cell, Cell):
								if onOff:
									highlighted = True
									cell.foregroundColor = Color2((191,110,41))
								else:
									cell.foregroundColor = None
				else:
					# project creating passes lord knows what
					# note passes indexes
					for item in row.values():
						if isinstance(item, Cell):
							if onOff:
								highlighted = True
								item.foregroundColor = Color2((191,110,41))
							else:
								item.foregroundColor = None
			return highlighted
		#try:
		highlighted = setHighlight(True)
		#except:
		#	return
		if highlighted:
			def restore_color():
				setHighlight(False)
				# todo 2015-11-09: should Data class really have signals?
				self.emitLayoutChanged.emit() # sho
				#if callable(callback):
				#	callback()
			QtCore.QTimer.singleShot(1500, restore_color)


	def append(self, row):#, highlight=True, highlight_callback=None, highlight_settings=None):
		self.__debug('')
		for cn in self.columnNames: # add any missing keys
			if cn not in row:
				row[cn] = None

		#self._data_orig.append(row)
		rowdata = self.setRowData(len(self.rows), row)
##		if highlight:
##			for cn in self.columnNames:
##				if isinstance(rowdata[cn], Cell):
##					rowdata[cn].highlight(highlight)
		self.rows.append(rowdata)
		return rowdata

	ROW_TIME = 0
	CELL_COUNT = 0

	def setRowData(self, i, rowdata):
		TM = tm = time.time()
		SPEEDY_GONZALES = (qshotConfig.FASTGRID
		                   and self._dataLength > qshotConfig.FASTGRID_minimum)

		row = rowdata#.copy()
####		row['  copy of orig rowdata'] = (h.address(rowdata), h.address(row))
####		rowdata['  ORIGINAL rowdata'] = (h.address(rowdata), h.address(row))
##		row['  copy of orig rowdata'] = {'rowdata': id(rowdata), 'row': id(row)}
##		rowdata['  ORIGINAL rowdata'] = {'rowdata': id(rowdata), 'row': id(row)}
		#if SPEEDY_GONZALES:
		row = Row(row, self.columns) # fastgrid
		TIMING['rowdata.copy'] += time.time()-tm

		for i, cn in enumerate(self.columnNames): # blahhhrggh, refactor this, bitch
			# get column config (directly from Column class __dict__,
			# to avoid a *lot* of calls to Columns.__getitems__
			tm = time.time()
			columnConfig = self.columns.__dict__[cn]
			cellClass = columnConfig.cellClass or Cell
			if SPEEDY_GONZALES:
# fastgrid----------------------------------------------------------------------
				row.__dict__[cn] = PLACEHOLDER
				row._lazyColumns[cn] = {'class': cellClass,
								        'rowNum': i,
								        'key': cn,

								        'rowSourceData': rowdata, # not a copy
								        '_columnConfig': columnConfig,
								        'columnConfig': columnConfig,
								        'requestRefreshCallback': self.requestRefreshCallback,
								        'gridConfig': self.gridConfig,
								        'sourceData':  self.sourceData,
								        'controller': self.controller}
				row.LAZY.append(row._lazyColumns[cn])
			else:
				row[cn] = cellClass(i, cn, rowdata, columnConfig,
				                    gridConfig = self.gridConfig,
				                    requestRefreshCallback = self.requestRefreshCallback,
				                    sourceData = self.sourceData,
				                    controller = self.controller)

			qshot.loggers.MAIN_TIMING['qgrid.data']['initial init Cell'] += time.time()-tm
			qshot.loggers.MAIN_TIMING['qgrid.data']['initial cellCount'] += 1

		if isinstance(rowdata, dict):
			for v in rowdata.values():
				if isinstance(v, Cell):
					# no idea about this
					raise Exception('original source data has been modified')
		else:
			for v in rowdata.__dict__.values():
				if isinstance(v, Cell):
					# no idea about this
					raise Exception('original source data has been modified')
# / end fastgrid------------------------------------------------------------------

		self.ROW_TIME += time.time()-TM
		TIMING['row total'] += time.time()-TM
		return row

	# couple of list like methods. Don't overdo it.
	def __len__(self):
		return len(self.rows)

	def __iter__(self):
		# keys = [k for k in self.rows if k not in ('_ROWNUM','_SOURCE_DATA')]:
		for row in self.rows:
			yield row


	def find(self, key, value):
		rows = [x for x in self.rows if x._rowSourceData[key] == value] # fastgrid
		return rows


	def find_one(self, key, value):
		rows = self.find(key, value)
		if len(rows) > 1:
			raise Exception('Found %i rows matching criteria' % len(rows)) # fastgrid always raise
		if not rows:
			raise Exception('Found no rows matching criteria') # fastgrid always raise

		return rows[0]

# fastgrid----------------------------------------------------------------------
class PlaceHolderCell(Cell):
	from qshot import sdict
	class ColumnConfig(sdict):
		def __init__(self):
			self.__dict__ = {'yet_another_color_config': None,
			                 'code': 'PLACEHOLDER',
			                 'columnGroup': 'PLACEHOLDER',
                             'draggable': False,
			                 'datatype': 'PLACEHOLDER'}

	def __init__(self):
		self._columnConfig = self.ColumnConfig()

	def setCellData(self, *x):
		self


PLACEHOLDER = PlaceHolderCell()
PLACEHOLDER.__dict__.update({'class': None,
                             'rowNum': 0,
                             'key': 'cn',
                             'rowSourceData': {},
                             '_rowSourceData': {},
                             'requestRefreshCallback': None,
                             'gridConfig': {},
                             'sourceData':  [],
                             'isGroupingRow': False,
                             'controller': None,
                             'value': None,
                             'value_display': '[e413-x2]'})
# /end fastgrid-----------------------------------------------------------------
