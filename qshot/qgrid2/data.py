from __future__ import print_function, absolute_import
from qshot.qsix import basestring
from qshot.qsix import unicode

__all__ = ['DisplayData', 'GroupingRow', 'Cell'] # not Row

import time
import datetime as dt
import logging
import qshot
from qshot import sdict, loggers, _timing as qtm
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.dicts import DictMixin
from . import columns
from . import formatters
from . config import CRASHY
from . import config as qgconf

_TIMING = None
if qtm.OPTIONS[qtm.QGRID_DATA]:
	_TIMING = qtm.MAIN_TIMING[qtm.QGRID_DATA]

MEMORY_LEAK_FIX = True # true since May 2018
_LOADLOG = loggers.getLogger('qshot.qgrid_loading')

class Cell(object):
	"""Placeholder for old deprecateed incompetence"""
	def __init__(self, *args, **kwargs):
		self

class RowDataX(sdict):
	def __init__(self,
				 data,  # type: dict
				 columnConfig, # type: columns.Column
				 preserveSourceDataType = False
				 ):
		if preserveSourceDataType:
			self._rowSourceData18 = data
			self.id = data['id']
		else:
			try:
				self.__dict__ = data.copy()
				self._rowSourceData18 = data
			except:
				self.__dict__ = data.__dict__.copy()
				self._rowSourceData18 = data.__dict__
		self._rowColumnConfig18 = columnConfig
		self._rowCachedAttributes18 = {}
		self._preserveSourceDataType = preserveSourceDataType

	def __repr__(self):
		try:
			text = ("<RowData {entity_type} {code}/{id} at {address}>"
					.format(address=hex(id(self)), **self._rowSourceData18))
			return text
		except:
			return super(RowDataX, self).__repr__()

	def update(self, data, updateSourceData=True, secret=None):
		if not secret:
			qshot.RAISE_HELL('Dont call Rowdata.update directly')

		if self._preserveSourceDataType:
			self._rowSourceData18.update(data)
		else:
			self.__dict__.update(data)

		# Cells that have data methods etc will have stored their values on
		# _rowCachedAttributes18. Delete this so that all display values for the
		# row are re-calculated
		self._rowCachedAttributes18.clear()

		if updateSourceData:
			# also uodate the original source data. This is kind'a hacky to have
			# it happen this deep down, but whatev
			self._rowSourceData18.update(data)
		else:
			qshot.RAISE_HELL('Okay, so this IS called with updateSourceData=True')

	_rowDataUpdate = lambda slf, *x, **xx: slf.update(secret='skdjkdj', *x, **xx)

	def getRowData(self,
				   index, # type: QtCore.QModelIndex
				   item, # type: qshot.qgrid2.TreeItem
				   colConfigX=None, # type: columns.Column | None
				   caller=''
				   ):
		""""
		Get the data that the grid and its delegates needs for each cell.
		Execute any dataGetter methods where necessary. Save result to cache and
		use that thereafter for faster data access.

		You must either pass index or columnConfig. Usually, we pass the index,
		but delegates, for example, pass columnConfig.
		"""
		# NOTE: This method is pretty big and does a lot of things. It gets called
		# hundreds of thousands of times during a Qshot session, so optimizing it by
		# reducing the number of funtion calls makes sense
		# Or... actually - it's the dataGetter functions that are expensive.
		# Need to do some premature optimization on that
		if _TIMING:
			tt = _TIMING['Row.getRowDataX']
			tm = time.time()
		rowDataX = self._rowSourceData18
		if caller not in ('delegate', 'View._mouseMoveEvent', 'Store.sort', 'Model.data',
		                  'Store.getGroupValue', 'Grid._beforeLoad', '_mouseReleaseEvent',
		                  '_ViewBase._mouseReleaseEvent', '_ViewBase.cellUnderMouse',
		                  'editAssetDescription', '_DragDropMixin._dropEvent'):
			caller # breakpoint

		if index and not item:
			qshot.RAISE_HELL('index and not item')
		if not index and not colConfigX:
			qshot.RAISE_HELL('not index and not columnConfig')

		if isinstance(colConfigX, basestring):
			colConfigX = self._rowColumnConfig18.get(colConfigX)
		elif not colConfigX:
			colConfigX = self._rowColumnConfig18.get(index.column())

		if colConfigX.code in self._rowCachedAttributes18:
			if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
			return (item, colConfigX, rowDataX,
			        self._rowCachedAttributes18[colConfigX.code])

		if hasattr(colConfigX, 'dataSetter'):
			# Call the dataSetter method for current row/column
			cellDataX = colConfigX.dataSetter(item, rowDataX, colConfigX, rowDataX)
			if _TIMING:
				_TIMING['Row.dataGetter'][0] += 1
				_TIMING['Row.dataGetter'][1] += time.time()-tm

			if isinstance(cellDataX, columns._EmptyCellValues):
				# Result was nothing - return nada
				if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
				return (item, colConfigX, rowDataX, cellDataX)
			elif cellDataX is None:
				# Damnit, the function returned None. It should have returned
				# a placeholder, but never mind
				return (item, colConfigX, rowDataX, columns.EMPTY_CELL)

			if cellDataX.get('missingAssets'):
				qshot.RAISE_HELL('missingAssets hack')
				pass # forgot what this is for
			else:
				# Cache the result of the dataSetter method, so that it's only
				# called once for each row/column. If value is 'deferred_load',
				# it means data still hasn't loaded for this column, so don't
				# cache it, and just keep banging this method until it's loaded.
				if cellDataX['value'] != 'deferred_load':
					self._rowCachedAttributes18[colConfigX.code] = cellDataX
			if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
			return (item, colConfigX, rowDataX, cellDataX)

		elif colConfigX.code in rowDataX:
			value = rowDataX[colConfigX.code]
		elif colConfigX.code in qgconf.firstColName:
			value = ''
		else:
			value = '' # ^%#^(#%@*_!`0#

		value_display = value_edit = value_sort = value_group = value

		# So far, we've expected datatype to be set correctly by the reader,
		# but that's a lot of extra hassle. Having to do type checking here isn't
		# ideal, since it will run every time until we do some caching system, but
		# the cost is very low (0.3 sec for 1 million calls to isinstance and
		# casting to str)
		# This may fail if value is list or dict with weird unicode characters
		if not isinstance(value, basestring):
			value_display = value_sort = value_group = unicode(value)

		if colConfigX.code!='version_latest' and value in ([],{},(),None):
			value_display = ''
			value_sort = 'zzzZZZzzz'

		elif colConfigX.datatype in ('date','datetime'):
			if value is None:
				value = dt.datetime(1900, 1, 1, 0, 0, 0)
			cellDataX = formatters.date_dataSetter(item, rowDataX, colConfigX, rowDataX)
			if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
			return item, colConfigX, rowDataX, cellDataX

		elif colConfigX.datatype == 'str':
			value_sort = value.lower()

		elif colConfigX.datatype in ('int','float', 'id'):
			if colConfigX.hideZero and value in (0, '', None):
				value_display = ''
			else:
				if colConfigX.datatype=='float':
					# Display floats with comma, to help people remember to write
					# it with comma as well - as '.' won't work with Norwegian
					# keyboard layouts. How can this still be a problem in 2021?
					value_display = str(value).replace('.', ',')
				else:
					value_display = unicode(value)
				value_sort = value

		else:
			value_display = unicode(value)

		cellDataX = {'value':   value,
		             'edit':    value_edit or value,
		             'display': value_display,
		             'cellData-hello':   'asdf2f',
		             'group':   value_group or value_display,
				     'sort':    value_sort or value, # this wont actually be used if column has a sortSetter
		             'pixmap':  None}

		if cellDataX['edit'] is None and colConfigX.datatype == 'str':
			cellDataX['edit'] = ''

		if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
		return item, colConfigX, rowDataX, cellDataX


class GroupingRow(DictMixin):
	def __init__(self, data):
		self.__dict__ = data
		self._rowSourceData18 = self.__dict__

if CRASHY.dataIsQObject: # False
	_dataClass = QtCore.QObject
else:
	_dataClass = object

class DisplayData(_dataClass):
	if CRASHY.dataEmitLayoutChanged:# False
		emitLayoutChanged = QtCore.pyqtSignal() # tells the model to emit layoutChanged
	_log = loggers.getLogger('qshot.gui.LOAD.DisplayData')

	def __init__(self,
				 sourceData, # type: list[dict] # type: ignore
				 columns,  # type: dict[str, columns.Column]
				 controller, # deprecated
				 requestRefreshCallback=None, # type: callable
		         gridConfig = None, # type: dict
				 rowDataClass = None, # type: RowDataX | None
				 **kwargs
				 ):
		super(DisplayData, self).__init__()
		_LOADLOG.debug('Create %s' % self.__class__.__name__)

		self.DICT = self.__dict__
		self.DESTROYED = False



		if controller:
			qshot.RAISE_HELL('controller')

		if requestRefreshCallback:
			qshot.RAISE_HELL('requestRefreshCallback')

		self.columns = columns
		self.columnNames = self.columns.getColumnNames()
		self.gridConfig = gridConfig

		if MEMORY_LEAK_FIX: # true
			self.gridRows18 = []
		else:
			self.gridRows18 = sourceData

		if MEMORY_LEAK_FIX: # true
			tm = time.time()
			self.addRows(sourceData)

			msg = ('Inited {0} rows in {1:.2f} sec'
			       .format(len(self.gridRows18), time.time()-tm))
			if qshot.debug.PRINTING.qgrid_data_inited_rows:
				print(msg)
			self._log.nag(msg)
		else:
			for row in self.gridRows18:
				# _rowSourceData18 serves not purpose any longer, since we use the
				# original data for each row, but we'll keep it for now, since it
				# makes it easier to locate the points in the code where we are
				# accessing the data
				row['_rowS ourceData18'] = row

				# Ugly nam ing, to make it easier to locate usage in code
				row['_rowC olumnConfig18'] = self.columns
				row['_rowC achedAttributes18'] = {}

	def updateRows(self, rows, insertNew=False, updateSourceData=True, secret=None):
		"""
		For rows that exist in grid, inject passed data into each row's source data.
		For missing rows, add them to sourceData if `insertNew` is True, or
		raise ``qshot.exc.ArgumentError``. Matching is done on the id column'
		"""
		##if not secret:
		##	qshot.RAISE_HELL('Dont call Rowdata.update directly')
		if 0:
			from .controller import Controller # nav helper
			Controller.updateRows, Controller._gridUpdateRows # nav helper
			RowDataX.update, RowDataX._rowDataUpdate # nav helper
			DisplayData.updateRows, DisplayData._dataUpdateRows # nav helper
		# ..................................................

		self._log.debug('Update %i rows' % len(rows))
		if isinstance(rows, dict):
			qshot.RAISE_HELL('Expected list of dicts')
			rows = [rows]

		existingRows, newRows = [], []
		for row in rows:
			# Match on id to find rows that already exist in grid.
			existingRow = self._find_row('id', row['id'])
			if existingRow:
				# Insert new rows. We'll assume that they contain all the data
				# that is required by the schema - we won't do any validation here
				existingRows.append((existingRow[0], row))
			elif insertNew:
				newRows.append(row)
			else:
				raise qshot.exc.ArgumentError('Found no matching rows to update - try passing'
				                              ' `insertNew=True` if you intend to do that')
		for existingRow, newData in existingRows:
			# why in heaven's name only updating sourcedata when MEMORY_LEAK_FIX=True?
			existingRow._rowDataUpdate(newData,
			                           updateSourceData=MEMORY_LEAK_FIX)
			#else:existingRow._rowDataUpdate(newData)

		if newRows: # [x['code'] for x in newRows]
			self.addRows(newRows)
		if CRASHY.dataEmitLayoutChanged:# False
			self.emitLayoutChanged.emit()
		return newRows, existingRows

	_dataUpdateRows = lambda slf, *x, **xx: slf.updateRows(secret='skdjkdj', *x, **xx)

	def addRows(self, sourceData):
		self._log.nag('Add %i rows' % len(sourceData))
		for rowData in sourceData:
			row = RowDataX(rowData, self.columns,
						   self.gridConfig.get('preserveSourceDataType'))
			self.gridRows18.append(row)
		"""
		for row in sourceData:
			row['_rowSo urceData18'] = row
			row['_rowCo lumnConfig18'] = self.columns
			row._rowCachedAttributes18 = {}
		if not self.gridRows18:
			self.gridRows18 = rows
		else:
			for row in sourceData:
				self.gridRows18.append(row)
		"""

	def clear(self):
		qshot.RAISE_HELL('Data.clear')
		self.gridRows18 = []

	# couple of list like methods. Don't overdo it.
	def __len__(self):
		if self.DESTROYED:
			return 0
		return len(self.gridRows18)

	def __iter__(self):
		# keys = [k for k in self.gridRows18 if k not in ('_ROWNUM','_SOURCE_DATA')]:
		for row in self.gridRows18:
			yield row

	def find(self, key, value):
		rows = [x for x in self.gridRows18 if x._rowSourceData18[key] == value] # fastgrid
		return rows
	_find_row = lambda slf, k, v: slf.find(k, v)

	def find_one(self, key, value):
		rows = self.find(key, value)
		if len(rows) > 1:
			raise Exception('Found %i rows matching criteria' % len(rows)) # fastgrid always raise
		if not rows:
			raise Exception('Found no rows matching criteria') # fastgrid always raise
		return rows[0]
	_find_one_row = lambda slf, k, v: slf.find_one(k, v)
