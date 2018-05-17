# -*- coding: utf-8-*-
__all__ = ['DisplayData', 'GroupingRow', 'getRowData2017'] # not Row

import time
import warnings

from qshot import sdict
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.dicts import DictMixin
import qshot._timing
from columns import _EmptyCellValues
import qshot.loggers as loggers

_TIMING = None
if qshot._timing.OPTIONS['tx_qgrid.data']:
	_TIMING = qshot._timing.MAIN_TIMING['tx_qgrid.data']
_LOGNAME = loggers.get_logname(__file__)

FUCKFACTOR = True

class Cell(object):
	"""Placeholder for old deprecateed incompetence"""
	def __init__(self, *args, **kwargs):
		self

if 1:
	# Standalone function, also
	def getRowData2017(rowDict, index, item, colConfigX=None):
		# index: Required if colConfigX isnt passed, suxch as from delegate.
		# But is an optional argument at the end

		if _TIMING:
			tt = _TIMING['Row.getRowDataX']
			tm = time.time()
			print_every = qshot._timing.OPTIONS['tx_qgrid.data-print_every']
			if print_every and tt[0] >0 and tt[0] % print_every == 0:
				qshot._timing._print_table('tx_qgrid.data', _TIMING)
		rowDataX = rowDict['_rowSourceData18']

		if index and not item:
			qshot.RAISE_HELL('index and not item')

		if isinstance(colConfigX, basestring):
			colConfigX = rowDict['_rowColumnConfig18'].get(colConfigX)
		elif not colConfigX:
			colConfigX = rowDict['_rowColumnConfig18'].get(index.column())

		if colConfigX.code in rowDict['_rowCachedAttributes18']:
			if _TIMING: tt[0] += 1;  tt[1] += time.time()-tm
			return (item, colConfigX, rowDataX,
			        rowDict['_rowCachedAttributes18'][colConfigX.code])

		if hasattr(colConfigX, 'dataSetter'):
			cellDataX = colConfigX.dataSetter(item, rowDict, colConfigX, rowDataX)
			if isinstance(cellDataX, _EmptyCellValues):
				return (item, colConfigX, rowDataX, cellDataX)
			if cellDataX.get('missingAssets'):
				warnings.warn('missingAssets hack')
			else:
				# If value is 'deferred_load', it means data still hasn't loaded
				# for this column, so don't cache it, and just keep banging
				# until it's loaded.
				if cellDataX['value'] != 'deferred_load':
					rowDict['_rowCachedAttributes18'][colConfigX.code] = cellDataX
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
			value_display = value_sort = value_group = '<sds2>'+unicode(value)

		if colConfigX.code=='version_latest':
			pass
		elif value in ([],{},(),None):
			value_display = ''
			value_sort = 'zzzZZZzzz'

		elif colConfigX.datatype in ('date','datetime'):
			import qshot.entities.prettydate as prettydate
			datestr = prettydate.dataSetter(item, rowDict, colConfigX, rowDataX)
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

		elif colConfigX.datatype in ('int','float', 'id'):
			if colConfigX.hideZero and value in (0,'',None):
				value_display = ''
			else:
				value_display = str(value)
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
		self['_rowSourceData18'] = self.__dict__


class DisplayData(QtCore.QObject):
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
		self.gridRows18 = data
		self.columns = columns
		self.columnNames = self.columns.getColumnNames()

##		self._args = kwargs
##		self.gridRows18 = []
##
##		tm = time.time()
##		self.gridRows18 = []#self.gridRows18
		self.gridRows18 = data

##		from functools import partial

		for row in self.gridRows18:
			# _rowSourceData18 serves not purpose any longer, since we use the
			# original data for each row, but we'll keep it for now, since it
			# makes it easier to locate the points in the code where we are
			# accessing the data
			row['_rowSourceData18'] = row

			# Ugly naming, to make it easier to locate usage in code
			row['_rowColumnConfig18'] = self.columns
			row['_rowCachedAttributes18'] = {}

	def updateRows(self, rows):
		for row in rows:
			oldRow = self.find_one('id', row['id'])
			oldRow.update(row)
			oldRow['_rowCachedAttributes18'] = {}

##	def addRows(self, rows):
##		# This doesn't work!
##		for row in rows:
##			row['_rowSourceData18'] = row
##			row['_rowColumnConfig18'] = self.columns
##			row['_rowCachedAttributes18'] = {}
##			self.gridRows18.append(row)


#print('%s\n%s' % (oldRow['task'],row['task']))
# print oldRow['task']'\n',row['task']

##		row2 = self._makeRow(row)
##		index = [i for i, x in enumerate(self.gridRows18) if x['id']==rowId]
##		if index:
##			oldRow = self.gridRows18[index[0]]
##			#self.gridRows18[index[0]] = row2
##			# Update the old row in place - rather than just replacing it -
##			# since other objects are referencing it
##			replaced = oldRow.__dict__.get('_REPLACED', 0)
##			oldRow.__dict__ = row2.__dict__
##			oldRow._REPLACED = replaced + 1
##		elif insertMissing:
##			self.appendRow(row)
##		else:
##			raise Exception('row not found')

##		for x in self.gridRows18:
##			self.appendRow(x)

##	def appendRow(self, data):
##		if isinstance(data, (list, tuple)):
##			for row in data:
##				self.appendRow(row)
##		else:
##			data2 = self._makeRow(data)
####			data2._qgrid = {'columnConfig':self.columns,
####				            'cache': data2['_rowCachedAttributes18']}
##			self.gridRows18.append(data2)
##
##	def replaceRow(self, row, insertMissing=True):
##		rowId = row['id']
##		row2 = self._makeRow(row)
##		index = [i for i, x in enumerate(self.gridRows18) if x['id']==rowId]
##		if index:
##			oldRow = self.gridRows18[index[0]]
##			#self.gridRows18[index[0]] = row2
##			# Update the old row in place - rather than just replacing it -
##			# since other objects are referencing it
##			replaced = oldRow.__dict__.get('_REPLACED', 0)
##			oldRow.__dict__ = row2.__dict__
##			oldRow._REPLACED = replaced + 1
##		elif insertMissing:
##			self.appendRow(row)
##		else:
##			raise Exception('row not found')
##
##	def _makeRow(self, data):
##		if FUCKFACTOR:
##			data['_rowSourceData18'] = data # data, *not* data2!
##			data['_rowColumnConfig18'] = self.columns
##			#data.DATA = self
##			data['_rowCachedAttributes18'] = {}
##			return data
##		else:
##			try:
##				data2 = sdict(data.copy())
##			except AttributeError:
##				data = data.__dict__
##				data2 = sdict(data.copy())
##			data2['_rowSourceData18'] = data # data, *not* data2!
##			data2['_rowColumnConfig18'] = self.columns
##			data2.DATA = self
##			data2['_rowCachedAttributes18'] = {}
##			data2.__id =  id(data2)
##			data2.__id_rowSourceData =  id(data2['_rowSourceData18'])
##			return data2

	def clear(self):
		self.gridRows18 = []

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

	# couple of list like methods. Don't overdo it.
	def __len__(self):
		return len(self.gridRows18)

	def __iter__(self):
		# keys = [k for k in self.gridRows18 if k not in ('_ROWNUM','_SOURCE_DATA')]:
		for row in self.gridRows18:
			yield row

	def find(self, key, value):
		rows = [x for x in self.gridRows18 if x['_rowSourceData18'][key] == value] # fastgrid
		return rows

	def find_one(self, key, value):
		rows = self.find(key, value)
		if len(rows) > 1:
			raise Exception('Found %i rows matching criteria' % len(rows)) # fastgrid always raise
		if not rows:
			raise Exception('Found no rows matching criteria') # fastgrid always raise

		return rows[0]