# -*- coding: utf-8-*-
import os, sys, time
from datetime import datetime, timedelta
import pprint
import warnings

import qshot.config as qshotConfig
from qshot.lib.dicts import DictMixin
import qshot.lib.helpers as h
import qshot.icons2 as qicons
from qshot.qt.color import Color2 # temp backw compatible hack

from _import_modules import *
import _import_modules as CONFIG
from columns import _EmptyCellValues

import qshot.loggers as loggers
from qshot.loggers import get_logname, register_logger
import qshot._timing

_TIMING = None
if qshot._timing.OPTIONS['tx_qgrid.data']:
	_TIMING = qshot._timing.MAIN_TIMING['tx_qgrid.data']

_LOGNAME = get_logname(__file__)

TOTALLY_FUCKING_REFACTOR = True
LAZY_TUPLES = False

import data_deprecating
from data_deprecating import Cell

class Row(DictMixin):
	LAZY_TUPLES = LAZY_TUPLES
	TOTALLY_FUCKING_REFACTOR = TOTALLY_FUCKING_REFACTOR

	def __init__(self, data, columns):
		if TOTALLY_FUCKING_REFACTOR:
			self._rowSourceData = data
		else:
			if isinstance(data, dict):
				self.__dict__ = data.copy()
				self._rowSourceData = data # this will be changed, dont use it
			else:
				self.__dict__ = data.__dict__.copy() # if Entity - eg UserEntity
				self._rowSourceData = data

		self._columns = columns
		self._lazyColumns = {}
		self._lazyColumns_oldStyle = {}
		self._lazyColumnsTuple1 = {}
		self._lazyColumnsTuple2 = {}
		self._cachedAttributes = {}
		self.LAZY = []

	def __setitem__(self, key, value):
		if key == 'tasks':
			raise KeyError('tasks')
		self.__dict__[key] = value

	def __getitem__(self, key):
		dingdangdong = self.__dict__[key]
		if key in ('titfuckers',):
			return dingdangdong
		if isinstance(key, (long,int)) \
	       and 'PlaceHolderCell' not in str(dingdangdong):
			raise Exception('Suddenly this isnt PlaceHolderCell')
		raise Exception('dont do this')

	def __len__(self):
		return len(self.__dict__)

	def __repr__(self):
		return '<Row object at %s>' % hex(id(self)).upper().replace('X', 'x')

	def getRowDataDeprecated(self, *args, **kwargs):
		return getRowData2017(self, *args, **kwargs)

if 1:
	def getRowData2017(self, index, item, colConfigX=None):
		# index: Required if colConfigX isnt passed, suxch as from delegate.
		# But is an optional argument at the end

		if _TIMING:
			tt = _TIMING['Row.getRowDataX']
			tm = time.time()
			print_every = qshot._timing.OPTIONS['tx_qgrid.data-print_every']
			if print_every and tt[0] >0 and tt[0] % print_every == 0:
				qshot._timing._print_table('tx_qgrid.data', _TIMING)
		rowDataX = self._rowSourceData

		if index and not item:
			raise qshot.FUCK_THIS_SHIT('index and not item')

		if isinstance(colConfigX, basestring):
			if qshot.QGRID_ROWS:
				colConfigX = self['_qgrid']['columnConfig'].get(colConfigX)
			else:
				colConfigX = self.DATA.columns.get(colConfigX)
		elif not colConfigX:
			if qshot.QGRID_ROWS:
				colConfigX = self['_qgrid']['columnConfig'].get(index.column())
			else:
				colConfigX = self.DATA.columns[index.column()]

		if colConfigX.code in self._cachedAttributes:
			if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
			return (item, colConfigX, rowDataX,
			        self._cachedAttributes[colConfigX.code])

		if hasattr(colConfigX, 'dataSetter'):
			cellDataX = colConfigX.dataSetter(item, self, colConfigX, rowDataX)
			if isinstance(cellDataX, _EmptyCellValues):
			  return (item, colConfigX, rowDataX, cellDataX)
			if cellDataX.get('missingAssets'):
				warnings.warn('missingAssets hack')
			else:
				# If value is 'deferred_load', it means data still hasn't loaded
				# for this column, so don't cache it, and just keep banging
				# until it's loaded.
				if cellDataX['value'] != 'deferred_load':
					self._cachedAttributes[colConfigX.code] = cellDataX
			if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
			return (item, colConfigX, rowDataX, cellDataX)

		elif colConfigX.code in rowDataX:
			value = rowDataX[colConfigX.code]
		elif colConfigX.code in (' ','HACK'):
			value = ''
		else:
			value = 'col not in rowDataX'

		value_display = value_edit = value_sort = value_group = value

		# So far, we've expected datatype to be set correctly by the reader,
		# but that's a lot of extra hassle. Having to do type checking here isn't
		# ideal, since it will run every time until we do some caching system, but
		# the cost is very low (0.3 sec for 1 million calls to isinstance and
		# casting to str)
		# This may fail if value is list or dict with weird unicode characters
		if not isinstance(value, basestring):
			value_display = value_sort = value_group = unicode(value)

		# NEW SORT
		if colConfigX.code=='version_latest':
			pass
		elif value in ([],{},(),None):
			value_display = ''
			value_sort = 'zzzZZZzzz'

		elif colConfigX.datatype in ('date','datetime'):
			import qshot.entities.prettydate as prettydate
			datestr = prettydate.dataSetter(item, self, colConfigX, rowDataX)
			cellDataX = {'value':   value,
				         'edit':    value,
				         'display': datestr,
			             'cellData-hello':   'adf4231f',
				         'group':   value,
				         'sort':    datestr,
				         'pixmap':  None}
			if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
			return item, colConfigX, rowDataX, cellDataX

		elif colConfigX.datatype == 'str':
			value_sort = value.lower()

		elif colConfigX.datatype in ('int','float',):
			if colConfigX.hideZero and value in (0,'',None):
				value_display = ''
			else:
				value_display = str(value)
				value_sort = value

		else:
			value_display = str(value)
		# /NEW SORT

		cellDataX = {'value':   value,
		             'edit':    value_edit or value,
		             'display': value_display,
		             'cellData-hello':   'asdf2f',
		             'group':   value_group or value_display,
				     'sort':    value_sort or value, # this wont actually be used if column has a sortSetter
		             'pixmap':  None}

		if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
		return item, colConfigX, rowDataX, cellDataX


class GroupingRow(DictMixin):
	def __init__(self, data):
		self.__dict__ = data
		self._rowSourceData = self.__dict__


class DisplayData(QtCore.QObject):
	__debug = register_logger(_LOGNAME+'.DisplayData').debug
	emitLayoutChanged = QtCore.pyqtSignal() # tells the model to emit layoutChanged

	COLOR2 = False

	def __init__(self, data, columns, controller, requestRefreshCallback=None,
		         gridConfig=None, **kwargs):
		if qshot._QT5:
			super(DisplayData, self).__init__('orphan qobject')
		else:
			super(DisplayData, self).__init__()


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

		tm = time.time()
		if qshot.QGRID_ROWS:
			self.rows = []#self.sourceData
			from qshot import sdict
			from functools import partial
			for x in self.sourceData:
				xx = sdict(x.copy())
				xx._rowSourceData = x
				xx.DATA = self
				xx._cachedAttributes = {}
				xx._qgrid = {'columnConfig':self.columns,
				             'cache': xx._cachedAttributes}
				self.rows.append(xx)
		else:
			for i, row in enumerate(self.sourceData):
				self.rows.append(self.setRowData(i, row))

			if _TIMING and self.sourceData:
				_TIMING['Data.setRowData'][0] += i
				_TIMING['Data.setRowData'][1] += time.time()-tm

				tm = time.time()
				for i, row in enumerate(self.sourceData):
					self.setRowData(i, row, testSpeed_tupleOnly=True)
				_TIMING['Data.setRowData-tupleOnly'][0] += i
				_TIMING['Data.setRowData-tupleOnly'][1] += time.time()-tm

				tm = time.time()
				for i, row in enumerate(self.sourceData):
					self.setRowData(i, row, testSpeed_dictOnly=True)
				_TIMING['Data.setRowData-dictOnly'][0] += i
				_TIMING['Data.setRowData-dictOnly'][1] += time.time()-tm

				tm = time.time()
				for i, row in enumerate(self.sourceData):
					self.setRowData(i, row, testSpeed_miniDict=True)
				_TIMING['Data.setRowData-miniDict'][0] += i
				_TIMING['Data.setRowData-miniDict'][1] += time.time()-tm

	def clear(self):
		self.rows = []
		self.sourceData = []

	if not qshot.QGRID_ROWS:
		@property
		def length(self):
			if isinstance(self.sourceData, list)\
			   or 'api.note.NoteList' in str(type(self.sourceData)):
				return len(self.sourceData)
			else:
				return len(self.sourceData._raw) # query iter

		def insertRows(self, entries):
			new_rows = []
			for entry in entries:
				new_rows.append(self.insertRow(entry))
			return new_rows

		def insertRow(self, entry):
			self.sourceData.append(entry)
			row = self.setRowData(len(self.sourceData), entry)
			self.rows.append(row)
			return row


##	def __highlightRows(self, rows, milliseconds=1500):
##		self.__debug('')
##		def setHighlight(onOff):
##			highlighted = False
##			for row in rows:
##				# project creating passes lord knows what
##				# note passes indexes
##				if isinstance(row, QtCore.QModelIndex) and row.isValid():
##					raise Exception("item = row.internalPointer()")
####					if item: # CRASHED here when doing row.internalPointer().itemData!!!
####						if not getattr(item, 'itemData', None):
####							print item, 'has no itemData'
####							continue
####						for cell in item.itemData:
####							if isinstance(cell, Ce ll):
####								if onOff:
####									highlighted = True
####									cell.foregroundColor = Color2((191,110,41))
####								else:
####									cell.foregroundColor = None
##				else:
##					# project creating passes lord knows what
##					# note passes indexes
##					for k in row._KoLuMnS.keys():
##						cell = row.rowGetCell(k, eager=True)
##						if isinstance(cell, data_deprecating.Cell):
##							if onOff:
##								highlighted = True
##								cell.foregroundColor = Color2((191,110,41))
##							else:
##								cell.foregroundColor = None
##			return highlighted

##		highlighted = setHighlight(True)
##		if highlighted:
##			def restore_color():
##				setHighlight(False)
##				# todo 2015-11-09: should Data class really have signals?
##				self.emitLayoutChanged.emit()
##			QtCore.QTimer.singleShot(milliseconds, restore_color)

	if not qshot.QGRID_ROWS:
		def setRowData(self, rowNum, rowdata, testSpeed_tupleOnly=False, testSpeed_dictOnly=False, testSpeed_miniDict=False):
			# Moved sickening amount of timing code to data_deprecating.setRowData__LOTS_OF_TIMING()
			if testSpeed_tupleOnly:
				rowObject = []
			elif testSpeed_dictOnly or testSpeed_miniDict:
				rowObject = {}
			else:
				rowObject = Row(rowdata, self.columns)
				rowObject.DATA = self
				rowObject.ROWNUMBER = rowNum

			for i, cn in enumerate(self.columnNames): # blahhhrggh, refactor this, bitch
				# get column config (directly from Column class __dict__,
				# to avoid a *lot* of calls to Columns.__getitems__
				columnConfig = self.columns.__dict__[cn]
				##cellClass = columnConfig.cellClass or data_deprecating.Cell

				if testSpeed_tupleOnly:
					rowObject.append((rowNum, i, rowdata))
				elif testSpeed_dictOnly:
					rowObject[cn] = {#'_deprecated_cellClass': cellClass,
						             'rowNum': rowNum,
						             'key': cn,
						             'rowSourceData': rowdata, # not a copy
						             #'_columnConfig': columnConfig,
						             'columnConfig': columnConfig,
						             'requestRefreshCallback': self.requestRefreshCallback,
						             'gridConfig': self.gridConfig,
						             'sourceData':  self.sourceData,
						             'controller': self.controller
						       }
				elif testSpeed_miniDict:
					rowObject[cn] = {'rowNum': rowNum,
						             'key': cn,
						             'rowSourceData': rowdata,
						             'columnConfig': columnConfig,
						       }
				else:
					rowObject.__dict__[cn] = data_deprecating.PLACEHOLDER
					rowObject._lazyColumns[cn] = {#'_deprecated_cellClass': cellClass,
						                          'rowNum': rowNum,
						                          'key': cn,
						                          'rowSourceData': rowdata, # not a copy
						                          #'_columnConfig': columnConfig,
						                          'columnConfig': columnConfig,
						                          'requestRefreshCallback': self.requestRefreshCallback,
						                          'gridConfig': self.gridConfig,
						                          'sourceData':  self.sourceData,
						                          'controller': self.controller
						                    }
					rowObject.LAZY.append(rowObject._lazyColumns[cn])

			return rowObject

		def _testSpeed_rowDataTuple(self, rownum, rowdata):
			self._boooo = tuple()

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

data_deprecating.GroupingRow = GroupingRow