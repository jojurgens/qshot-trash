import os, sys, time
from datetime import datetime, timedelta
import pprint
import warnings

import qshot.config as qshotConfig
from qshot.lib.dicts import DictMixin, sdict
import qshot.lib.helpers as h
import qshot.icons2 as qicons
from qshot.qt.color import Color2 # temp backw compatible hack

from _import_modules import *
import _import_modules as CONFIG

import qshot.loggers as loggers
from qshot.loggers import get_logname, register_logger
import qshot._timing

##if qshot._timing.OPTIONS['qgrid.data']:
##	_TIMING = qshot._timing.MAIN_TIMING['qgrid.data']
##else:
_TIMING = None
_LOGNAME = get_logname(__file__)

TOTALLY_FUCKING_REFACTOR = True
LAZY_TUPLES = False
print_all = False
# fastgrid----------------------------------------------------------------------
class Row_DEPRECATED(object):
	#LAZY_TUPLES = LAZY_TUPLES
	#TOTALLY_FUCKING_REFACTOR = TOTALLY_FUCKING_REFACTOR

	def get(self, key, x=0):
		raise AttributeError('use rowGet')

	# note: The method names are stupid, I know, but it makes it easier to
	# locate usage of them when searching
	def rowGet(self, key, default=-666):
		"""Deprecate this - only used by entgridInject INJECT_PROJECT_CHANGES_LALALA,
		__inject_update_records, store.createItems"""
		#raise DeprecationWarning('use getRowDataX')
		if print_all: print 'rowGet', key
		if key in ('',' '):
			return PLACEHOLDER
		if key not in self.__dict__ and default==-666:
			if TOTALLY_FUCKING_REFACTOR:
				return None
			raise KeyError(key)
		return self.__dict__.get(key, default)

	def rowGetCell_DEPRECATED(self, *args, **kwargs):
		"""
		Use this method instead of rowGetCell when only asserting that the
		result is the same as what is returned by getRowDataX"""
		kwargs.pop('QDATA_REFACTOR','')
		return self.rowGetCell(QDATA_REFACTOR='ignore', *args, **kwargs)

	def rowGetCell(self, key, eager=False, caller='',
		           _thisShouldntHaveToBeEager=False, QDATA_REFACTOR=False):
		# _thisShouldntHaveToBeEager is a hack to help us find the uses of this
		# method that will be refactored when we dont want to eager load cells when
		# injecting lazily loaded data
		if print_all: print 'rowGetCell', key
		if QDATA_REFACTOR is True:
			qshot.FUCK_THIS_SHIT('use rowGetCell_DEPRECATED')
		elif QDATA_REFACTOR == 'ignore':
			QDATA_REFACTOR
		else:
			QDATA_REFACTOR

		if _TIMING:
			tm = time.time()
		if isinstance(self, GroupingRow):
			raise TypeError('GroupingRow') # bug 392021
		elif isinstance(key, QtCore.QModelIndex):
			key = key.column()
		if isinstance(key, int):
			key = self._columns._columns_[key].code

		if key=='tasks' and 'tasks' not in self.__dict__:
			#print "key=='tasks' and 'tasks' not in self.__dict__"
			return None

		if self.TOTALLY_FUCKING_REFACTOR:
			cell = self.__dict__.get(key)
			if key!=' ' or isinstance(cell, PlaceHolderCell) or (cell is None or not isinstance(cell, Cell)):
				#cell.__class__.__name__=='PlaceHolderCell':
				cell = self._replacePlaceHolderCell(key, caller+'Row.rowGet-Cell.',
				                                    QDATA_REFACTOR=QDATA_REFACTOR)
		else:
			cell = self.__dict__[key]
			if key!=' ' and cell.__class__.__name__=='PlaceHolderCell':
				if eager:
					cell = self._replacePlaceHolderCell(key, caller+'Row.rowGet-Cell.')
				else:
					cell = None

		if _TIMING:
			_TIMING['Row.rowGet-Cell'][0] += 1
			_TIMING['Row.rowGet-Cell'][1] += time.time()-tm

		return cell

	def rowGetCellValue_DEPRECATED(self, key, eager=False):
		"""
		Use this method instead of rowGetCell when only asserting that the
		result is the same as what is returned by getRowDataX"""
		return self.rowGetCellValue(key, eager, QDATA_REFACTOR='ignore')

	def rowGetCellValue(self, key, eager=False, QDATA_REFACTOR=False):
		if print_all: print '_replacePlaceHolderCell',colname
		if QDATA_REFACTOR is True:
			qshot.FUCK_THIS_SHIT('use rowGetCellValue_'+'DEPRECATED')
		elif QDATA_REFACTOR == 'ignore':
			QDATA_REFACTOR
		else:
			QDATA_REFACTOR

		cell = self.rowGetCell(key, eager, QDATA_REFACTOR=QDATA_REFACTOR)
		if not cell:
			return self.LAZY[0]['rowSourceData'][key]
		return cell.value

##	def rowSetStillLazyValueHack(self, key, eager=False):
##		cell = self.rowGetCell(key, eager)
##		if not cell:
##			return self.LAZY[0]['rowSourceData'][key]
##		return cell.value

	_hackColumnWarning = False
	def _replacePlaceHolderCell(self, colname, caller='', QDATA_REFACTOR=None):
		"""This is where the cell is inited"""
		#print "_replacePlaceHolderCell '%s'" % colname
		if print_all: print '_replacePlaceHolderCell',colname
		if _TIMING:
			tm = time.time()
		if QDATA_REFACTOR!='ignore':
			QDATA_REFACTOR
		#row = self.DATA.rows[rowNum]
		#c = row.LAZY[colNum]
		if self.TOTALLY_FUCKING_REFACTOR:
			columnConfig = self.DATA.columns[colname]
			cellClass = columnConfig.cellClass or Cell
			cell = cellClass(rowNum = self.ROWNUMBER,
		                     key = colname,
		                     rowSourceData = self.DATA.sourceData[self.ROWNUMBER],
		                     columnConfig = columnConfig,
		                     gridConfig = self.DATA.gridConfig,
		                     requestRefreshCallback = self.DATA.requestRefreshCallback,
		                     sourceData = self.DATA.sourceData,
		                     controller = self.DATA.controller,
			                 QDATA_REFACTOR = QDATA_REFACTOR)

		else:
			if self.LAZY_TUPLES:
				#colNumX = self.COLUMN_NAMES.index(colname)
				colConfigX = self.DATA.columns.__dict__[colname]

				cellClass = colConfigX.cellClass or Cell
				cell = cellClass(rowNum = self.ROWNUMBER,
					             key = colname,
					             rowSourceData = self.DATA.sourceData[self.ROWNUMBER],
					             columnConfig = colConfigX,
					             requestRefreshCallback = self.DATA.requestRefreshCallback,
					             gridConfig = self.DATA.gridConfig,
					             sourceData = self.DATA.sourceData,
					             controller = self.DATA.controller,)
			else:
				c = dict((x['key'], x) for x in self.LAZY)[colname]
				assert colname == c['key']
				cellClass = c['class']
				cell = cellClass(rowNum = c['rowNum'],
					             key = c['key'],
					             rowSourceData = c['rowSourceData'],
					             columnConfig = c['columnConfig'],
					             gridConfig = c['gridConfig'],
					             requestRefreshCallback = c['requestRefreshCallback'],
					             sourceData = c['sourceData'],
					             controller = c['controller'])

				assert c['rowNum'] == self.ROWNUMBER
				assert c['key'] == colname
				assert c['rowSourceData']['id'] == self.DATA.sourceData[self.ROWNUMBER]['id']
				assert c['columnConfig'] is self.DATA.columns[colname]
				assert c['gridConfig'] is self.DATA.gridConfig
				assert c['requestRefreshCallback'] is self.DATA.requestRefreshCallback
				assert c['sourceData'] is self.DATA.sourceData
				assert c['controller'] is self.DATA.controller

		self[colname] = cell
		if _TIMING:
			_TIMING['replacePlaceHolderCell'][0] += 1
			_TIMING['replacePlaceHolderCell'][1] += time.time()-tm
##			if _TIMING['replacePlaceHolderCell'][0] % 1000 == 0:
##				print 'replacePlaceHolderCell: %s/%s, %i/%s' % (_TIMING['replacePlaceHolderCell'][0],
##				                                                round(_TIMING['replacePlaceHolderCell'][1], 4),
##				                                                _TIMING['replacePlaceHolderCell calls'][0],
##				                                                round(_TIMING['replacePlaceHolderCell calls'][1], 4))


		# 2016-09-23 this failed, and doesnt seem to serve any purpose
##		if not cell.num:
##			if not self._hackColumnWarning:
##				warnings.warn('some bug with the hackcolumn not being set properly')
##				self.__class__._hackColumnWarning = True
##		else:
##			if str(self.__dict__[cell.num]) is None:
##				raise Exception('already set to None')
##			self[cell.num] = None

		# what the fuck, man
		##if not cell._columnConfig.num:
		##	warnings.warn('some bug with the hackcolumn not being set properly')
		##	self[cell._columnConfig.num] = None
		return cell

CELL_COUNT = 0
class Cell(DictMixin):
	_lazySetData = True
	_inherit_from_columnConfig = (
	    'textColor', 'cellContextMenu', 'isGroupingRow')

	_required_keys = ('backgroundColor','foregroundColor')
	_pixmaps = {}
	__debug = register_logger(_LOGNAME+'.Cell').debug

	def __init__(self,
	             rowNum,
	             key,
	             rowSourceData,
	             columnConfig,
	             requestRefreshCallback = None,
	             gridConfig = None,
	             sourceData = None,
	             controller = None,
	             secretArgument = None,
	             QDATA_REFACTOR = None):
		global CELL_COUNT
		if QDATA_REFACTOR != 'ignore':
			print ' CELL',CELL_COUNT, key
		CELL_COUNT += 1

		if _TIMING:
			_TIMING['all cells init'].setdefault(columnConfig.code, [0,0])
			tm = time.time()
		self.requestRefreshCallback = requestRefreshCallback
		self.gridConfig = gridConfig
		self._secret = 383829
##		self.controller = controller
##		if not controller:
##			controller
		self.sourceData = sourceData
		self.colName = key

		for k in self._inherit_from_columnConfig:
			self.__dict__[k] = columnConfig.__dict__.get(key)

		for k in self._required_keys:
			self.__dict__[k] = None

		self._columnConfig = columnConfig
		self._rownum = rowNum
		self._rowSourceData = rowSourceData
		self.highlighted = False

		self.value = rowSourceData.get(key,
		                               CONFIG.missing_celldata_placeholder)

		if _TIMING:
			tm = time.time()-tm
			_TIMING['init Cell'][0] += 1
			_TIMING['init Cell'][1] += tm
			_TIMING['all cells init'][columnConfig.code][0] += 1
			_TIMING['all cells init'][columnConfig.code][1] += tm

		if not self._lazySetData or self._setDataForSorting:
			self.setCellData()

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
		assert '_secret' in self.__dict__

		if key == 'cockValue':
			faenihelvete = self.setCellData()
			if faenihelvete:
				self.requestRefreshCallback()
			return faenihelvete
			if 'value_display' in self.__dict__:
				return self.value_display
			else:
				if self.value == 'deferred_load':
					return ''
				return self.value
		elif key == 'value_display':
			#tm = time.time()
			self.setCellData()
			self.requestRefreshCallback()
			if 'value_display' in self.__dict__:
				#self.value_display = '%s|%s' % (round(time.time()-tm, 3),
				#                                self.value_display)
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


	def setCellData(self):
		if _TIMING:
			tm = time.time()
		self.value_edit = self.value

		if isinstance(self.value,basestring):
			self.value_display = self.value
		elif self.value is None:
			# set value display to empty string when value is nada
			self.value_display = ''
		else:
			# any other data types (int, float, list, tuple, date, etc) are displayed as string
			self.value_display = unicode(self.value)

		if _TIMING:
			self._cellTime = time.time()-tm
			_TIMING['Cell.setCellData'][1] += self._cellTime
			_TIMING['Cell.setCellData'][0] += 1


	def cachedPixmap(self, image):
		if str(image) not in self._pixmaps:
			self._pixmaps[str(image)] = image.getQPixmap()
		return self._pixmaps[str(image)]

	def __placeHolderThumbnail(self):
		rowData = self._rowSourceData
		if rowData.get('entity_type') == 'ProjectFile':
			thumbnail = {'date': '2016-04-26 17:12:24',
			             'fit': '16:9',
			             'origin': 'bofaa_boffa.png',
			             'path': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
			             'sizes': [(320, 180)],
			             'source': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_1680.png',
			             'source_date': '2016-04-26 17:12:19',
			             'source_dimensions': (1679, 944),
			             'source_filesize': 126.8}

			if not rowData['dev_exists'] and not rowData['pub_exists']:
				thumbnail = {'imageHeight': 135,
				             'path': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/x.png',
				             'sizes': [64, 128, 240, 320, 512, 720]}
		else:
			thumbnail = {'imageHeight': 135,
			             'path': qicons.gui.transparent,
			             'sizes': [64, 128, 240, 320, 512, 720]}
		return thumbnail


	def cellInject(self, value, model, highlight, log_inject):
		warnings.warn('Deprecating Cell.cellInject')
		if log_inject:
			self.__debug('')
		self.value = value
		try:
			self.setCellData(value) # if is task, hack clean up
		except:
			self.setCellData()
		if highlight:
			#duration = highlight if isinstance(highlight, (int,float)) else 1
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
		if self._columnConfig.showCellTooltip:
			# gotta improve this - pass tooltip as part of data, and wordwrap and stuff
			if len(self.value_display) > 80 \
			   and self._columnConfig.get('wrapTooltip') is not False:
				return h.wordwrap(self.value_display, 70)
			return self.value_display
		return ''

	def validate(self, value):
		return True, value, ''



# /end fastgrid------------------------------------------------------------------


"""
qgrid.data
|               row total |  0.84 |   1011 | 0.001 |
|               row total | 0.813 |   1011 |  0.001 |
|               row total | 0.787 |   1011 |  0.001 |
|               row total |   0.8 |   1011 |  0.001 |

"""

class DisplayData_DEPRECATED:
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

	def __init__(self, data, columns, controller, requestRefreshCallback=None,
		         gridConfig=None, **kwargs):
		if qshot._QT5:
			super(DisplayData, self).__init__('orphan qobject')
		else:
			super(DisplayData, self).__init__()

		if _TIMING:
			self._timing = _TIMING
			# reset timing. Bad idea - the filter box grids override the main grids
			##self._timing.update({
			##	'Row init': [0,0],
			##	'init Ce ll': [0,0],
			##	'Data.setRowData TUPLE': [-1,0],
			##	'Data.setRowData TUPLE 2': [-1,0],
			##	'Data.setRowData': [0,0],
			##	'Data.setRowData STUPID': [-1,0],
			##	'row lazy cell count': [0, 0],
			##	'initial cellCount': [0,0],
			##	'delayed cellCount': [0,0],
			##	'row total': [0,0],
			##	'setCellData': [0,0],
			##	'replacePlaceHolderCell': [0,0],
			##})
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

##		if isinstance(self.sourceData, list):
##			sourceData = self.sourceData
##		else:
##			sourceData = self.sourceData._raw # api.QueryResult - hacky bananaman
##		self._dataLength = len(sourceData)

		self.CELLTIME = 0
		self.TUPLETIME = 0

		for i, row in enumerate(self.sourceData):
			self.rows.append(self.setRowData(i, row))
##		if _TIMING:
##			qshot._timing._print_table('qgrid Displaydata', _TIMING)
##			#if LAZY_TUPLES:
##			#	print 'MEMORY:   ', sum([sys.getsizeof(x._lazyColumns) for x in self.rows])
##			#	print 'ROW TIME  ', _TIMING['Row init']
##			#	print 'CELL TIME ', self.CELLTIME
##			#	print 'TUPLE TIME', self.TUPLETIME
##			#	print 'UGLY WAY  ', self.ROWTIME + self.CELLTIME
##			#	print 'NEW WAY   ', self.ROWTIME + _TIMING['Data.setRowData TUPLE 2'][1]
##			qshot._timing._print_table('qgrid init cells', _TIMING['all cells init'])

		if qshotConfig.debug['print_load_time'] and self.length>300:
			print '$     ADD %i ROWS in %s seconds' % (self.length, round(self.ROW_TIME,3))

	def setRowData__LOTS_OF_TIMING(self, rowNum, rowdata):
		TIMING_DEBUG_SUCKERS = False

		row = rowdata#.copy()
####		row['  copy of orig rowdata'] = (h.address(rowdata), h.address(row))
####		rowdata['  ORIGINAL rowdata'] = (h.address(rowdata), h.address(row))
##		row['  copy of orig rowdata'] = {'rowdata': id(rowdata), 'row': id(row)}
##		rowdata['  ORIGINAL rowdata'] = {'rowdata': id(rowdata), 'row': id(row)}
		#if SPEEDY_GONZALES:
		if _TIMING:
			TM = tm = time.time()
		row = Row(row, self.columns)
		row.DATA = self
		#row.ROWDATA = rowdata
		row.ROWNUMBER = rowNum
		if _TIMING and TOTALLY_FUCKING_REFACTOR:
			_TIMING['Data.setRowData'][0] += 1
			_TIMING['Data.setRowData'][1] += time.time()-tm
			return row

		#row.COLUMN_NAMES = self.columnNames

		if _TIMING:
			_TIMING['Row init'][1] += time.time()-tm
			_TIMING['Row init'][0] += 1
			tm = time.time()

##		FASTER_SET_SHIT = {'rowSourceData': rowdata,
##				           'requestRefreshCallback': self.requestRefreshCallback,
##				           'gridConfig': self.gridConfig,
##				           'sourceData':  self.sourceData,
##				           'controller': self.controller
##				           }


		if TIMING_DEBUG_SUCKERS:
			row._lazyColumnsTuple3 = dict((cn,None) for cn in self.columnNames)
			row._lazyColumnsTuple4 = [None for x in self.columnNames]
			row._lazyColumnsTuple5 = []

		if LAZY_TUPLES:
			for i, cn in enumerate(self.columnNames):
				row.__dict__[cn] = data_deprecating.PLACEHOLDER
				if cn==' ':
					row._lazyColumns[cn] = data_deprecating.PLACEHOLDER
				else:
					if cn=='hack' and 'hack' not in row.COLUMN_NAMES:
						cn = ' '
					row._lazyColumns[cn] = (i, self.columns.__dict__[cn], rowdata[cn])
				row.LAZY.append(row._lazyColumns[cn])
			return row

		for i, cn in enumerate(self.columnNames): # blahhhrggh, refactor this, bitch
			# get column config (directly from Column class __dict__,
			# to avoid a *lot* of calls to Columns.__getitems__
			columnConfig = self.columns.__dict__[cn]
			cellClass = columnConfig.cellClass or data_deprecating.Cell

			row.__dict__[cn] = data_deprecating.PLACEHOLDER
			row._lazyColumns[cn] = {'class': cellClass,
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
			row.LAZY.append(row._lazyColumns[cn])

		if TIMING_DEBUG_SUCKERS:
			tmtup = time.time()
			row._lazyColumnsTuple1[cn] = (cellClass, i, cn, rowdata, columnConfig,
			                              columnConfig, self.requestRefreshCallback,
			                         self.gridConfig, self.sourceData, self.controller)
			_TIMING['Data.setRowData TUPLE'][1] += time.time()-tmtup

			tmtup = time.time()
			row._lazyColumnsTuple2[cn] = (i, columnConfig, rowdata)
			_TIMING['Data.setRowData TUPLE 2'][1] += time.time()-tmtup

			tmtup = time.time()
			row._lazyColumnsTuple3[cn] = (i, columnConfig, rowdata)
			_TIMING['Data.setRowData TUPLE 3'][1] += time.time()-tmtup


			tmtup = time.time()
			row._lazyColumnsTuple4[i] = (i, columnConfig, rowdata)
			_TIMING['Data.setRowData TUPLE 4'][1] += time.time()-tmtup

			tmtup = time.time()
			row._lazyColumnsTuple5.append((i, columnConfig, rowdata))
			_TIMING['Data.setRowData TUPLE 5'][1] += time.time()-tmtup

		if _TIMING:
			_TIMING['Data.setRowData'][0] += 1
			_TIMING['Data.setRowData'][1] += time.time()-tm

			self.ROW_TIME += time.time()-TM
			_TIMING['row total'][0] += 1
			_TIMING['row total'][1] += time.time()-TM
		return row



	def append(self, row):#, highlight=True, highlight_callback=None, highlight_settings=None):
		self.__debug('')
##		for cn in self.columnNames: # add any missing keys NONONONONO THIS CHANGES ENTITY
##			if cn not in row:
##				row[cn] = None

		#self._data_orig.append(row)
		rowdata = self.setRowData(len(self.rows), row)
##		if highlight:
##			for cn in self.columnNames:
##				if isinstance(rowdata[cn], Ce ll):
##					rowdata[cn].highlight(highlight)
		self.rows.append(rowdata)
		return rowdata


# fastgrid----------------------------------------------------------------------
class PlaceHolderCell(Cell):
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
                             '_secret': 383829,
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

def refactor_compareDisplayValue(colConfigX, a,b): # DEPRECATE CELL
	if a==b:
		return
	if (a, b) in [('MISSING DATA PLACEHOLDER', ''),
	              ('MISSING DATA PLACEHOLDER', 'col not in rowDataX'),
	              (None, '')]:
		return

	if colConfigX.code in ('Link',):
		return
	if colConfigX.code in ('status','thumbnail'):
		if isinstance(a, basestring) and isinstance(b, dict):
			assert a == b['code']


	elif colConfigX.code.startswith('task:'):
		#assert a == 'MISSING DATA PLACEHOLDER'
		#assert b == '' or isinstance(b, dict)
		pass
	elif a=='MISSING DATA PLACEHOLDER':
		pass
	elif (a, b) not in [('MISSING DATA PLACEHOLDER', ''),
                        ('MISSING DATA PLACEHOLDER', 'col not in rowDataX'),
                        (None, '')]:
		raise qshot.FUCK_THIS_SHIT('getRowCell')