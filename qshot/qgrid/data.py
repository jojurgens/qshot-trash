import os, sys, time
from datetime import datetime, timedelta
import pprint
#from qshot import Path # temp until fxed in thumbnail eval

from _import_modules import *
import _import_modules as CONFIG
import qshot.config as qshotConfig
from qshot.lib.dicts import DictMixin
import qshot.lib.helpers as h
#from UserList import UserList
from qshot.qt.color import Color2 # temp backw compatible hack
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

# way too much work at this point
##class Row(DictMixin):
##	def __init__(self):
##		self.__dict__['_lazyColumns'] = {}
##
##	def get(self, key):
##		return self._lazyColumns[key]
##
##	def __setattribute__(self, key, value):
##		key
##	def __init__(self, parent):
##		self._parent = parent
##	def __setitem__(self, key, value):
##		self.__dict__[key] = value
##	def __getitem__(self, key):
##		return self.__dict__[key]
##
##	def __len__(self):
##		return len(self.__dict__)
##
##	def get(self, x, default=-666):
##		if k not in self.__dict__ and default==-666:
##			raise KeyError(x)
##		return self.__dict__.get(x, default)


SPEEDSHITTER = True
DEV = 'qshot-dev' in __file__

#class agagga(object)

class Cell(DictMixin): # TODO: base dict; not sdict
	_lazy = SPEEDSHITTER
	_inherit_from_columnConfig = (
	    'textColor', 'cellContextMenu', 'isGroupingRow')
	#
	_required_keys = ('backgroundColor','foregroundColor')
	pixmaps = {}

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
		self._pixmaps = {}
		self.highlighted = False

		self.value = rowSourceData.get(key,
		                    CONFIG.missing_celldata_placeholder)

		if getattr(self, '_NOT_LAZY') is True:
			self.set_data()

##		# Assert that value for int/float cells isn't string (will sort incorrectly).
##		# We don't assert that it's int or float, because that would just cause
##		# problems with things like NumPy
##		if columnConfig.datatype in ('int', 'float') \
##		   and self.value is not None \
##           and isinstance(self.value, basestring):
##			raise TypeError("row[%i]['%s'] is %s; expected number" \
##	                        % (rowNum, columnConfig.code, str(type(self.value)).split("'")[1]))

##		if not self.isLazy():
##			##			qshotConfig.LOAD_SETTINGS['defer_paint']\
##			##		   and (sourceData and len(sourceData)>500 and key!='code'):
##			##			pass
##			##		elif self.value == 'deferred' or (self._lazy and key!='code'):
##			##			pass
##			##		else:
##			self.set_data()

	def isLazy(self):
		return True
		defer = qshotConfig.LOAD_SETTINGS['defer_paint']
		if not defer:
			return False
		col = self._columnConfig
		if col['datatype'] in ('str','int','float') and not col['wordwrap'] and not col['html']:
			return False
		if (len(self.sourceData) >= defer and self.colName!='code')\
		   or self.value == 'deferred' \
		   or (self._lazy and self.colName != 'code'):
			return True
		return False

	def __repr__(self):
		return "%s('%s')" % (self.__class__.__name__, self._columnConfig['code'])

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
		if key=='value_display':
			self.set_data()
			#if 'value_display' not in self.__dict__:
			#	raise Exception("self.set_data() did not set the 'value_display' attribute")
			self.requestRefreshCallback()
			if 'value_display' in self.__dict__:
				return self.value_display
			else:
				if self.value == 'deferred_load':
					return ''
				return self.value

		if key=='tooltip': # lazy setting
			self.tooltip = self.get_tooltip()
			return self.tooltip


	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		else:
			return getattr(self, key)


	def set_data(self):
		tm = time.time()

		self.value_edit = self.value
		if self._columnConfig.code=='sequences' and self.value: # hnggh, when do we use this?
			values = []
			# VERY TEMP HACK!!! asset page sequence field
			for seq in self.value:
				code = seq['code']
				if code.endswith('.0'):
					seq['name'] = 'q'+str(int(code[1:4]))
				else:
					seq['name'] = 'q'+str(float(code[1:]))

			#names = [q['code'] for q in self.value]

		if isinstance(self.value,basestring):
			self.value_display = self.value
		elif self.value is None:
			# set value display to empty string when value is nada
			self.value_display = ''
		else:
			# any other data types (int, float, list, tuple, date, etc) are displayed as string
			self.value_display = unicode(self.value)

		self._time = time.time()-tm
	setGridDatax = set_data


	def inject(self, value, model=None, highlight=False):
		#self.__debug('')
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

	def highlightCell(self, model, color=None, duration=1000):
		#self.foregroundColor = Color2((71,127,83))
		# self.highlight_color = (99,64,75)
		color = color or self.highlight_color
		self.foregroundColor = Color2(color)
		self.highlighted = True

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
			if len(self.value_display) > 80 \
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
	colors = {}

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
		self.controller = controller
		self.requestRefreshCallback = requestRefreshCallback
		self.gridConfig = gridConfig

		data = data or []
		self.sourceData = data
		self.columns = columns
		self.columnNames = self.columns.getColumnNames()

		self._args = kwargs

##		self._setMissingData(data)
##		self._typeCheck(data, columns)

##		self.__debug('DisplayData > setRowData')
##		if qshotConfig.TASK_TOTAL:
		self.rows = []

		import UserList
		if isinstance(self.sourceData, list):
			sourceData = self.sourceData
		else:
			sourceData = self.sourceData._raw # api.QueryResult - hacky bananaman

		for i, row in enumerate(sourceData):
			if self.DIE:
				return
			self.rows.append(self.setRowData(i, row))

		if qshotConfig.debug['print_query_timing']:
			print 'ADD %i ROWS/%i CELLS in %s seconds' % (self.length,
				                                          self.CELL_COUNT,
				                                          round(self.ROW_TIME,3))
##			self.__debug('DisplayData > setRowData %i' % i)

##		else:
##
##			display_data = []
##			for i, row in enumerate(data):
##				if self.DIE:
##					return
##				display_data.append(self.setRowData(i, row))
##				self.__debug('DisplayData > setRowData %i' % i)
##
##			self.data = display_data
##			self.DATA_ROWS = display_data

##		self.__debug('DisplayData > setRowData DONE')
##		self.___DEBUG__DisplayData__init__ = 398398
##		for r in self.data:
##			r.___DEBUG__DisplayData__init__ = 398398


##		for d in self.sourceData:
##			if not isinstance(d, dict):
##				raise TypeError('sourceData has been changed')

##	def _typeCheck(self, data, columns):
##		"""Assert that value for int/float cells isn't string (will sort
##		incorrectly). We don't assert that it's int or float, because
##		that would just cause problems with things like NumPy"""
##		return
##		# basic type checking
##		for i, row in enumerate(data):
##			for i, (k, v) in enumerate(row.items()):
##				if k in columns \
##			       and columns[k].datatype in ('int', 'float')\
##			       and v is not None \
##			       and isinstance(v, basestring):
##					prinxt TypeError("row[%i]['%s'] is %s; expected number" \
##				                    % (i, k, str(type(v)).split("'")[1]))

##	def _setMissingData(self, data):
##		"""If any rows are incomplete; ie not all expected keys are included,
##		just add them here. Hacky, but why bother"""
##
##		for row in data:
##			for cn in self.columnNames: # blahhhrggh, refactor this, bitch
##				if cn=='hack':
##					row[cn] = ''
##				else:
##					try:
##						if cn not in row:
##							row[cn] = ''#'no data'
##					except:
##						# TODO: bugfix hack when entity is SqlAlchemy object
##						row[cn] = ''
##
##		#self.COLS = data
##		#self.data = data


	#if qshotConfig.TASK_TOTAL:
	@property
	def data(self):
		return self.rows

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
						#cell = row.internalPointer()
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
				self.emitLayoutChanged.emit()
				#if callable(callback):
				#	callback()
			QtCore.QTimer.singleShot(1000, restore_color)

##
##	def highlight(self, settings=None):
##		self.foregroundColor = Color2((71,127,83))
##		def restore_color():
##			self.foregroundColor = None
##			#model.layoutChanged.emit()
##		QtCore.QTimer.singleShot(500, restore_color)


	def append(self, row):#, highlight=True, highlight_callback=None, highlight_settings=None):
		self.__debug('')
		for cn in self.columnNames: # add any missing keys
			if cn not in row:
				row[cn] = None

		#self._data_orig.append(row)
		rowdata = self.setRowData(len(self.data), row)
##		if highlight:
##			for cn in self.columnNames:
##				if isinstance(rowdata[cn], Cell):
##					rowdata[cn].highlight(highlight)
		self.data.append(rowdata)
		return rowdata

	ROW_TIME = 0
	CELL_COUNT = 0

	def setRowData(self, i, rowdata):
		tm = time.time()
		#rowdata = rowdata
		row = rowdata.copy() # is this necessary? 2014-10-30

		for cn in self.columnNames: # blahhhrggh, refactor this, bitch
			# get column config (directly from Column class __dict__,
			# to avoid a *lot* of calls to Columns.__getitems__
			columnConfig = self.columns.__dict__[cn]
			cellClass = columnConfig.cellClass or Cell

			SPEEDY_GONZALES = False
			if columnConfig.hidden and SPEEDY_GONZALES:
				row._lazyColumns[cn] = {'class': cellClass,
				                        'rowNum': i,
				                        'key': cn,
				                        'rowSourceData': rowdata,
				                        '_columnConfig': columnConfig,
				                        'columnConfig': columnConfig,
				                        'requestRefreshCallback': self.requestRefreshCallback,
				                        'gridConfig': self.gridConfig,
				                        'sourceData':  self.sourceData,
				                        'isGroupingRow': False,
				                        'controller': self.controller}
			else:
				row[cn] = cellClass(i, cn, rowdata, columnConfig,
					                gridConfig = self.gridConfig,
					                requestRefreshCallback = self.requestRefreshCallback,
					                sourceData = self.sourceData,
					                controller = self.controller)
				self.CELL_COUNT += 1

##
##		for v in rowdata.values():
##			if isinstance(v, Cell):
##				raise Exception('original source data has been modified')
##		for r in row.values():
##			if isinstance(r, dict):
##				raise TypeError('expected cell, got dict')
		self.ROW_TIME += time.time()-tm
		return row

	# couple of list like methods. Don't overdo it.
	def __len__(self):
		return len(self.data)

	def __iter__(self):
		# keys = [k for k in self.data if k not in ('_ROWNUM','_SOURCE_DATA')]:
		for row in self.data:
			yield row


	def find(self, key, value):
		rows = []
		for row in self.data:
			# TEMP HACKS
			if key == 'code' and not isinstance(row['code'], dict) and 'shotname' in row:
				if row['code']==value:
					rows.append(row)
			elif row[key]['value']==value:
				rows.append(row)
		return rows


	def find_one(self, key, value, errors='strict'):
		rows = self.find(key, value)
		if len(rows) > 1:
			if errors == 'strict':
				raise Exception('Found %i rows matching criteria' % len(rows))
			return None
		if not rows:
			if errors == 'strict':
				raise Exception('Found no rows matching criteria')
			return None

		return rows[0]