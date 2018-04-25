__all__ = ['GroupItem', 'RootItem', 'TreeItem', 'TreeModel']

"""
The ``secret`` argument is just a hack that helps us quickly search for
occurrences of a method call, and to make sure we don't have calls coming from
places we don't know ahbout"""

import time
import datetime as dt
import warnings

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as qsconfig
import qshot.configg.gui as guiConfig
import qshot.config_tasks as config_tasks
from qshot.lib.helpers import str_plural
from qshot.lib.dicts import sdict
import qshot.qt.tank.debug as qtdb
import qshot.loggers as loggers

import config as qgrid_config
import data as qgrid_data

_DEFAULT_COLNUM = 1
_CACHE_ITEMS = True
_SIGNALS = True
_PRINT_CHILDNUMBER_ERROR = False

if qsconfig.debug2.PYSIDE_CRASH:
	_KEEP_ALIVE_HACK = []

def _assertModelIndex(func):
	def wrapper(slef, index):
		if not isinstance(index, QtCore.QModelIndex):
			raise TypeError('Argument must be instance of QModelIndex')
		return func(slef, index)
	return wrapper

ii = {'i': 0, 'getItem': 666} # grouping

# ------------------------------------------------------------------------------
# TIMING DECORATORS
# jadda jadda, refactor again - using decorator
TIMING2 = {
    'count': 0,
	'print': False,
    'RootItem.child': [0,0],
    'RootItem.parent': [0,0],
    'TreeItem.child': [0,0],
    'TreeItem.parent': [0,0],
    'GroupItem.child': [0,0],
    'GroupItem.parent': [0,0],
    'TreeModel.data': [0,0],
    'TreeModel.getItem': [0,0],
    'TreeModel.index': [0,0],
    'TreeModel.parent': [0,0],
    'TreeModel.rowCount': [0,0],
    'TreeModel.columnCount': [0,0],
    'TreeModel.setupModelData': [0,0],
}

def _timing2(func):
	def print_line(timing, count, what):
		print what.ljust(20, '.') + str(count).rjust(6),'/', round(timing, 4)
	def do_print():
		if TIMING2['print'] and TIMING2['count'] % 5000 == 0:
			TIMING2['count'] = 0
			print '-'*80
			print 'TIMING2:'
			prints = [(v[1],v[0],k) for k,v in TIMING2.items() if k!='count' and v[1]]
			for timing, count, what in sorted(prints):
				print_line(timing, count, what)

	def wrapper(*args, **kw):
		name = args[0].__class__.__name__ + '.' + func.func_name
		tm = time.time()
		# execute the method/function
		res = func(*args, **kw)

		# add timing data
		TIMING2['count'] += 1
		TIMING2[name][0] += 1
		TIMING2[name][1] += time.time()-tm

		# maybe print timing
		if TIMING2['count'] % 5000 == 0:
			do_print()

		return res

	return wrapper
# ------------------------------------------------------------------------------

class TreeItem(object):
	def __init__(self, rowObject, parent=None, root=False, displayData=None,
	             isGroupingRow=False, caller=''):
		if caller not in ('TreeModel.setupModelData',
		                  'TreeModel._initModel',
		                  'RowStore.createItems',
		                  'GroupingStore._doCreateGroupItem'):
			raise Exception('caller')
		self.parentItem = parent
		self.sourceData = rowObject

		self.DATA = displayData # deprecate?
		self.rowObject = rowObject # deprecate
		self.itemData = rowObject # deprecate
		#isinstance(self.rowObject, qgrid_data.Row)
		self.isGroupingRow = isGroupingRow

		self._store = None

	def rowInfo(self, returnWhat='',
	            colConfigX=None,
	            colName='',
	            index2017=None):
		# FIXME: Perhaps need a better name for this method. But it should be as unique as possible
		# `index` is required if colConfigX isnt passed;
		itemX, colConfigX, rowDataX, cellDataX = \
		    qgrid_data.getRowData2017(self.rowObject, index2017, self, colConfigX)
		assert itemX == self
		if returnWhat=='dict':
			return {'item': self,
			        'columns': colConfigX,
			        'row': rowDataX,
			        'cell': cellDataX}
		elif returnWhat:
			if isinstance(returnWhat, basestring):
				returnWhat = [returnWhat]
			result = []
			for thing in returnWhat:
				if thing=='item':
					result.append(itemX)
				elif thing.startswith('col'):
					result.append(colConfigX)
				elif thing.lower().startswith('row'):
					result.append(rowDataX)
				elif thing.lower().startswith('cell'):
					result.append(cellDataX)
				elif thing in ('value','display','edit','group','icon'):
					result.append(cellDataX[thing])
			if len(returnWhat)==1:
				return result[0]
			else:
				return result
		else:
			# Cheap hack to help us identify items while debugging
			try:
				self.ID = dict((k, rowDataX.get(k)) for k in ('id','code','entity_type'))
			except:
				pass
			return colConfigX, rowDataX, cellDataX

	@property
	def childItems(self):
		if self._store:
			return self._store.items
		return []

	def appendChild(self, item):
		if not item:
			item
		self.childItems.append(item)

	def setStore(self, store):
		self._store = store
		for item in store.items:
			item.parentItem = self

	def store(self):
		return self._store

	def setData(self, column, value):
		# self.log3(loc=locals())
		if column < 0 or column >= len(self.itemData):
			raise Exception('column < 0 or column >= len(self.itemData)')

		self.itemData[column] = value
		return True # does original Qt method do this?

	def __sourceData(self):
		assert self.itemRowSourceData is self.rowObject._rowSourceData
		return self.itemRowSourceData


	def columnConfig(self, key=None, caller=''):
		if self.isGroupingRow:
			return None
		return self.DATA.columns.get(key)


	def _data(self, colNum):
		if colNum < 0: # grouping branch
			# Qt -1 is not the same as Python -1
			# is this ever reached?
			if not qgrid_config.MODELTEST:
				print 'TreeItem.data() got colNum',colNum
			return None
		return self.itemData[colNum]

	#@_timing2
	def child(self, row): # qt unchanged
		assert isinstance(row, int), 'Argument must be int'
		if row < 0: # ModelTest
			# Return empty index when called with negative numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			return QtCore.QModelIndex()

		if row >= len(self.childItems):
			raise Exception('row >= len(self.childItems)')
		return self.childItems[row]


	def lastChild(self): # new
		return self.child(self.childCount()-1)


	def childCount(self): # qt unchanged
		return len(self.childItems)

	def childNumber(self): # qt unchanged  # not touched
		"""
		Returns the index number of current item (``self``) in parent item's list of children.

		There's a has a big bad bug here with GroupItems
		"""
		if self.parentItem != None:
			try:
				return self.parentItem.childItems.index(self)
			except ValueError:
				if _PRINT_CHILDNUMBER_ERROR:
					print """
  model.childNumber() # BUG 3873874
  parent: %s
  parent.children: %s
  self: %s""" % (self.parentItem, self.parentItem.childItems, self)
				return 0
		return 0


	def columnCount(self): # qt unchanged
		return len(self.itemData)

	#@_timing2
	def parent(self):
		return self.parentItem


	def setParent(self, item): # grouping?
		if not item:
			item
		self.parentItem = item


	def removeChildren(self, position, count): # qt unchanged
		if position < 0 or position + count > len(self.childItems):
			return False

		for row in range(count):
			self.childItems.pop(position)

		return True


class RootItem(TreeItem):
	def __init__(self, *args, **kwargs):
		super(RootItem, self).__init__(*args, **kwargs)
		self.ROOT = True
		self.ID = 'root'

class GroupItem(TreeItem):
	def __init__(self, rowObject, groupLevel, groupSortValue, groupDefinition, groupKey, caller=''):
		self.groupLevel = groupLevel
		self.groupDefinition = groupDefinition
		self.groupSortValue = groupSortValue
		self.groupKey = groupKey
		super(GroupItem, self).__init__(rowObject, parent=None, root=False,
		                                displayData=None, isGroupingRow=True, caller=caller)
		self.ROOT = False


class _TreeModelCore(QtCore.QAbstractItemModel):

	__logname = 'qgrid.TreeModel'
	__debug   = loggers.register_logger(__logname).debug

	modelDataEdited = QtCore.pyqtSignal(dict)
	DATA_SORTED = QtCore.pyqtSignal(int, int, str) # does nothing

	beforeSort = QtCore.pyqtSignal(int, int, bool)
	afterSort = QtCore.pyqtSignal(int, int, bool)

	def data(self, index, role, secretArgument=''):
		# Most data() functionality is unused. This is never called with DisplayRole
		# or EditRole - only tooltip role. We're changing this to use
		#``item.rowInfo``, and should probably allow using this
		# for getting display, edit and real value (UserRole)
		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.ToolTipRole):
			return None

##		if role == Qt.DisplayRole:
##			if secretArgument != 'DisplayRole':
##				qshot.RAISE_HELL('wrong role')
##		elif role != Qt.ToolTipRole:
##			qshot.RAISE_HELL('wrong role')

		if not index.isValid():
			return None

		if not index.isValid():
			return None

		colNum = index.column()
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# Is this ever reached?
			if not qgrid_config.MODELTEST:
				print 'TreeItem.data() got colNum',colNum
			return None

		#-----------------------------------------------------------------------
		# avoid thousands of calls to self.getItem
		##item = self.getItem(index) # qt
		if index.isValid():
			item = index.internalPointer()
			if not item:
				item = self.rootItem
		else:
			item = self.rootItem
		#-----------------------------------------------------------------------

		if item.isGroupingRow:
			try:
				return item.rowObject.value
			except:
				# fastgrid whatev
				return item.rowObject['code']['value']
		colConfigX, rowDataX, cellDataX = item.rowInfo(index2017=index)

		if role == Qt.DisplayRole:
			return cellDataX['display']

		elif role == Qt.EditRole:
			return cellDataX['edit']

		elif role == Qt.ToolTipRole:
			if 'tooltip' in colConfigX.setters:
				qshot.RAISE_HELL("'tooltip' in colConfigX.setters")
			elif colConfigX.setters.get('toolTipSetter2019'):
				return colConfigX.setters['toolTipSetter2019'](item, colConfigX, rowDataX, cellDataX)
			elif hasattr(colConfigX, 'toolTipSetter2019'):
				return colConfigX.toolTipSetter2019(item, colConfigX, rowDataX, cellDataX)
			else:
				return ''
		return None


	def setData(self, index, newValue, role):
		self.__debug('')

		item = index.internalPointer()
		if item.isGroupingRow:
			raise RuntimeError('Cant set data on no group')

		rowObjectX = item.rowObject
		rowDataX = rowObjectX._rowSourceData
		colConfigX = self.COLUMNS.get(index.column())
		# The model is NOT updated here, as would be the usual Qt workflow.
		# Instead, the model.modelDataEdited signal is picked up by
		# entity_grid.Grid._onDataChanged(), which calls App.set_column_value().
		# The result is passed on to GridInject.updateChangedColumn().
		#
		# In the future we should reimplement normal updating of the model here,
		# to make it work outside Qshot

		# args: colName, rows, value, caller
		self.modelDataEdited.emit({'column': colConfigX.code,
		                           'rows':   [rowDataX],
		                           'value':  newValue,
		                           'caller': 'Model.setData'})

	def __setData_2_7(self, index, newValue, role):
		# The version of this in 2.7 has a lot more functionality
		# Investigate later
		self.__debug('')

		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 1'
# fastgrid removed
##		if role == Qt.FontRole: # why? probably bullshit
##			font = QtGui.QFont()
##			font.setPointSize(26)
##			font.setBold(True)
##			return font

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index) # TreeItem
		cell = treeItem.getRowCell(index)
		#cellData = self.getItem(index).itemData[index.column()]
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 2'

		valid, newValue, message = cell.validate(newValue)
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 3'

		if not valid:
			# We must change the value to show in the cell while the dialog is
			# showing, or it will show the *old* value until dialog closes,
			# which is a bit confusing
			currentValue = cell.value_display
			cell.value_display = ''
			#self.dataChanged.emit(index, index) # force a repaint before showing dialog
			message += '\nDo you still want to use this name?'
			reply = QtGui.QMessageBox.question(self.controller.VIEW,
			                                   'Validation Error', message,
			                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
			if reply == QtGui.QMessageBox.No:
				cell.value_display = currentValue
				return
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 4'

		if cell.value_edit == newValue:
			return False
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 5'

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by someone...?
		self.__signal('emit DATA_EDITED')
		self.DATA_EDITED.emit(cell._columnConfig,  cell._rowSourceData,
				              newValue, int(time.time()))
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 6'

		# todo: wait for ok signal from EntityPage, *then* do the insert?
		# task deprecate
		# TODO: Set value here; Wait for signal when thing is saved for real
		if cell._columnConfig.datatype not in ('task', 'task2'):
			# todo: Need setValue method on cell that can take value as argument
			cell.value = newValue
			cell.setCellData()
			self.dataChanged.emit(index, index)
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 7'

		return True

	what_flag_returned  = None # debug
	def flags(self, index):
		if not index.isValid():
			self.__class__.what_flag_returned = 0
			return 0
		self.__class__.what_flag_returned = 1
		return  Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
		         Qt.ItemIsSelectable | Qt.ToolTip


	def headerData(self, section, orientation, role = Qt.DisplayRole):
		columnConfig = self.COLUMNS._columns_[section]
		name = columnConfig['name']

		if role==Qt.DisplayRole:
			if 'headerName' in columnConfig:
				return columnConfig['headerName']
			return columnConfig['nicename']

		if role==Qt.TextAlignmentRole:
			return Qt.AlignLeft

		if role==Qt.DecorationRole:
			if columnConfig.get('headerIcon'):
				return columnConfig['headerIcon']

		if role in (Qt.ToolTipRole, Qt.ToolTipRole):
			return self.COLUMNS._columns_[section]['headerToolTip']

	def __THA_SHIT(): pass

	#@_timing2
	def index(self, row, colNum, parent=QtCore.QModelIndex()):
		if parent.isValid() and parent.column() != 0:
			raise Exception('invalid 1') #return QtCore.QModelIndex()

		if row < 0 or colNum < 0: # ModelTest
			# Return empty index when called with negative row and column numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			# Qt -1 is not the same as Python -1
			if not qgrid_config.MODELTEST:
				print 'Called Model.index() with negative numbers(%i/%i)' % (row, column)
			return QtCore.QModelIndex() # breakpoint

##-		if parent.isValid() and parent.column() != 0:
##-			return QtCore.QModelIndex()
		#-----------------------------------------------------------------------
		# The following duplicates the functionaliy of self.getItem(parent)
		# This is to avoid thousands of calls to Model.getItem
		if parent.isValid():
			parentItem = parent.internalPointer()
			if not parentItem:
				parentItem = self.rootItem
		else:
			parentItem = self.rootItem
		#-----------------------------------------------------------------------

		childItem = None
		# The following duplicates the functionaliy of TreeItem.child
		# This is to avoid thousands of calls to parentItem.child(row)
		if parentItem.childItems:
			if row >= len(parentItem.childItems):  # ModelTest
				if not qgrid_config.MODELTEST:
					print 'Called Model.index() with too high row number (%i/%i)' \
				          % (row, len(parentItem.childItems))
				return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint

			childItem = parentItem.childItems[row]

		if childItem:
			index = self.createIndex(row, colNum, childItem)
			return index
		else:
			return QtCore.QModelIndex()


	#@_timing2
	def parent(self, index):
		if not index.isValid():
			return QtCore.QModelIndex()

		childItem = self.getItem(index, 'parent')

		if childItem.__class__.__name__ not in ('TreeItem','RootItem','GroupItem'):
			raise TypeError('childItem isnt instance of TreeItem')

		parentItem = childItem.parent()
		if parentItem == self.rootItem:
			# make sure that a top level index has a parent that is an invalid
			# QModelIndex (or did I mean *valid*?)
			return QtCore.QModelIndex()

		if not parentItem:
			if qsconfig.debug2.printInvalidParentItem and not qgrid_config.MODELTEST:
				print '_TreeModelCore.parent() - invalid parentItem'

		return self.createIndex(parentItem.childNumber(), 0, parentItem)

	PREVIOUS_GOT_ITEMS = [0 for x in range(1000)] # ooooh, is this the crash fix?

	#@_timing2
	def getItem(self, index, caller=''):
		SHITTING = True # crashes less when storing first few items, but still crashes
		ii['getItem'] += 1
		if ii['getItem'] == 7:
			ii
		#if SHITTING and ii['getItem'] == 1:
		#	self.__class__.PREVIOUS_GOT_ITEMS = []
		# FUCKPRINT('\ngetItem (caller %s)' % caller)
		if index.isValid():
			# FUCKPRINT('%i: getItem 2 > index.internalPointer %i %s' % (ii['getItem'], index.row(),index.column()))
			if ii['getItem'] == 7:
				ii
			item = index.internalPointer()
##			refcount = sys.getrefcount(item)
			if not isinstance(item, TreeItem):
				print 'eerror: getItem',index.row(),index.column()
				item = index.internalPointer()
##-			if isinstance(item, GroupItem):
##-				FUCKPRINT('%i refs - %i: getItem 3 - got Group item - key: %s' % (refcount, ii['getItem'], item.groupKey))
##-			elif isinstance(item, TreeItem):
##-				FUCKPRINT('%i refs - %i: getItem 3 - got Tree item: %s' % (refcount, ii['getItem'], item.itemData[index.column()]))
##-			else:
##-				FUCKPRINT('%i refs - %i: getItem 3 - got Root item' % refcount, ii['getItem'], )

			if _CACHE_ITEMS and item not in self.PREVIOUS_GOT_ITEMS2:
				self.PREVIOUS_GOT_ITEMS2.append(item)
			if item:
				return item
		## FUCKPRINT('getItem 4 end')
		return self.rootItem


	def rowCount(self, parent=QtCore.QModelIndex()):
		parentItem = self.getItem(parent, 'rowCount')
		return parentItem.childCount()


	#@_timing2
	def columnCount(self, parent=None):
		return self.rootItem.columnCount()




class TreeModel(_TreeModelCore):
	__logname = 'qgrid.Model'
	__debug   = loggers.register_logger(__logname).debug

	def __init__(self,
		         controller,
		         data,
		         columns,
	             savedSettings = None,
		         groupConfig='',
		         sortConfig='',
		         parent=None,
		         darkScheme = False,
	             caller = '',
	             objectName2018 = ''):
		if qsconfig.debug2.PYSIDE_CRASH:
			_KEEP_ALIVE_HACK.append(self)
		self.DICT = self.__dict__

		# Primitive way of avoiding crashes: preserves indexes
		self.PREVIOUS_GOT_ITEMS2 = []

		self.__debug('')
		super(TreeModel, self).__init__(parent)

		#self.modelSortTaskBy = sortTasks
		self.DICT = self.__dict__
		self._initial_sort_done = False
		self._running_modelTest = False
		self.savedSettings = savedSettings

		self.objectName2018 = QtGui.setObjectName2018(self, objectName2018)
		qtdb.monitor_qobject_lifetime(self)

		self.modelGroupBy2 = None
		self.modelSortConfig = sortConfig
		self.dark = darkScheme
		caller += 'Mod.__init__ > '

		self._initModel(columns, data, caller)


	def _initModel(self, columns, data, caller=''):
		'''Rebuilds the model (self.rootItem and its children) when the grouping changes'''
		self.__debug('')
		caller += 'Mod._initModel > '

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		self.PREVIOUS_GOT_ITEMS2 = []
		self.rootItem = RootItem(headers, root=True,
		                         caller='TreeModel._initModel') # move down to store
		self.setupModelData(caller)


	def clear(self, emitLayoutChanged=True):
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
		if self.rootItem._store:
			self.rootItem._store.clear()

		if emitLayoutChanged and _SIGNALS:
			self.layoutChanged.emit()


	def setGrouping(self, grouping, caller=''):
		caller += 'Mod.setGrouping > '
		# clear all existing data from model before grouping (stupid)
		self.clear(emitLayoutChanged=False)

		self.modelGroupBy2 = grouping
##		if self.savedSettings.grouping() and grouping:
##			assert self.savedSettings.grouping() == grouping
		self.setupModelData()
# DONT SORT
##- 		sort = self.modelSortConfig
##- 		try:
##- 			self.sort(sort['num'], sort['direction'])
##- 		except:
##- 			print 'Model.setGrouping() - sort error'


	#@_timing2
	def setupModelData(self, caller=''):
		self.__debug('')
		caller += 'Mod.setupModelData > '
		##headers = self.COLUMNS.getColumnNames()
		##self.rootItem = RootItem(headers, root=True, caller='TreeModel.setupModelData') # move down to store?

		import store2 # avoid circular
		self.store = store2.GroupingStore(self.DATA, self.rootItem,
		                                  self.modelGroupBy2, self.COLUMNS,
		                                  self.savedSettings)

		if self.modelSortConfig:
			try:
				self.sort(numcol=self.modelSortConfig['num'],
				          order=self.modelSortConfig['direction'],
				          _initial_sort=True)
			except TypeError:
				print ('initial groupesd sort fail')

	def setSortConfig(self, key, value):
		self.modelSortConfig[key] = value


	def sort(self, numcol, order=None, _initial_sort=False):
##		if numcol != self.modelSortConfig['num']:
##			print("numcol != self.modelSortConfig['num'] (%i/%i)" % (numcol,self.modelSortConfig['num']))
##		if order != self.modelSortConfig['direction']:
##			warnings.warn("numcol != self.modelSortConfig['direction']")
		if not self.store.mainStore:
			# model not ready yet
			return
		if _initial_sort and self._initial_sort_done:
			#raise Exception('_initial_sort or self._initial_sort_done')
			raise Exception('Can only call model.sort() with _initial_sort=True once')

		self.__debug('TreeModel.sort - %s, %s' % (numcol, order))

		if hasattr(self, 'setting_sortingEnabled'):
			return
		if hasattr(self, 'settingModel'):
			return

		self.layoutAboutToBeChanged.emit()
		if not _initial_sort:
			# saves grid selection etc
			self.beforeSort.emit(numcol, order, _initial_sort)

		if len(self.COLUMNS) <= numcol:
			raise Exception('Cannot sort by column %i; column count is %s'\
			                % (numcol, len(self.COLUMNS)))
			numcol = 0

		column = self.COLUMNS.get(numcol)

		is_summary_column = column['datatype'] in('task','task2')

##		if self.modelGroupBy2:
##			# self.rows is only filled if grouping. May wanna clean that up
##			# self rows deprecated 9383983
##			for k, group in self.rows.iteritems():
##				if not group.childItems:
##					continue
####-				for item in group.childItems:
##				self._doSort(group, numcol, order, is_summary_column)
##		else:
		# DO IT
		self.store.sort(self.rootItem, numcol, order, is_summary_column,
		                sortConfigRefactoring=self.modelSortConfig)

		if not _initial_sort:
			# saves grid selection etc
			try:
				self.dataChanged.emit() # probably not working; takes index, index
			except Exception as err:
				warnings.warn(repr(err))
			self.layoutChanged.emit()

		self.modelSortConfig.update({
			'name': column['name'],
			'num': column['num'],
			'direction':order
		})
		self.modelSortConfig['id'] = id(self.modelSortConfig)
		if not _initial_sort:
			# restores grid selection etc
			self.afterSort.emit(numcol, order, _initial_sort)

		# does nothing:
		if not _initial_sort:
			self.DATA_SORTED.emit(numcol, order, '')


	def getIndexes(self, colNum=_DEFAULT_COLNUM):
		'''Returns list of ``QModelIndex``. Not sure what's the difference between
		``getIndexes`` and ``getAllIndexes``.

		This probably just returns first level when sorting.'''
		indexes = []
		for row in range(self.rowCount()):
			index = self.index(row, colNum)
			indexes.append(index)
		return indexes


	def getAllIndexes(self): # todo: this only gets first level?
		'''Returns list of ``TreeItems``. Not sure what's the difference between
		``getIndexes`` and ``getAllIndexes``.

		This probably just returns first level when sorting.'''
		rows = []
		for rowNum in range(self.rowCount()):
			indexes = []
			for colNum in range(self.columnCount()):
				indexes.append(self.index(rowNum, colNum))
			rows.append(indexes)
		return rows


	def getItems(self, colNum=1):
		return [x.internalPointer() for x in self.getIndexes(colNum)]
