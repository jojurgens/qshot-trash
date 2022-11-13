from __future__ import print_function, absolute_import
from qshot.qsix import basestring, range2

__all__ = ['GroupItem', 'RootItem', 'TreeItem', 'TreeModel']

import time
import logging
import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as qsconfig
from qshot import _timing
import qshot.core.support
from qshot import loggers
from . import config as qgrid_config
from . import data as qgrid_data
from . config import CRASHY
_LOADLOG = loggers.getLogger('qshot.qgrid_loading')


_LESS_CALLS_CHILDCOUNT = True
_LESS_CALLS_INDEX      = True
_LESS_CALLS_ASSERTS    = False
_COUNT_CALLS           = False

_COUNTER= {
	'item.dontCallChildItems': 0, 'item.childItems': 0, 'item.parent': 0,
	'item.columnCount': 0, 'item.setParent': 0, 'item.childCount': 0,
	'item.child': 0, 'item.columnConfig': 0, 'item.appendChild': 0, 'item.rowInfo': 0,
	'item.childItems (noGroupStoreSort)': 0, 'item.childItems (appendChild)': 0,
	'item.childItems-total': 0
}


MODEL_TIMING = {
    'count': 0,
	'print': True,
	'print_simple': True,
	'print_every_n': 10000
}

def _model_timing(func):
	"""Decoraror used by qgrid.model (may be disabled)"""                      # EVIL SPEED DEBUG
	# Gonna delete this, soooo Old'n Uglye (tm)                                #
	def print_line(timing, count, what):                                       #
		print(what.ljust(23, '.') + str(count).rjust(8) +' / ' \
			  + str(round(timing, 4)))                                         #
	def do_print():                                                            #
		if MODEL_TIMING['print'] and MODEL_TIMING['count'] % 5000 == 0:        #
			MODEL_TIMING['count'] = 0                                          #
			if not MODEL_TIMING['print_simple']:                               #
				print('-'*80)                                                  #
				print('MODEL_TIMING:')                                         #
			prints = [(v[1], v[0], k) for k, v in MODEL_TIMING.items()         #
			          if k not in ('count', 'print', 'print_every_n',          #
								   'print_simple') and v[1]]                   #
			for timing, count, what in sorted(prints):                         #
				print_line(timing, count, what)                                #
                                                                               #
	def wrapper(*args, **kw):                                                  #
		className = args[0].__class__.__name__.replace('TreeItem', 'Item') \
			.replace('GroupItem', 'Item',).replace('RootItem', 'Item')         #
		name = className + '.' + func.__name__                                 #
		tm = time.time()                                                       #
		# execute the method/function                                          #
		res = func(*args, **kw)                                                #
                                                                               #
		# add timing data                                                      #
		MODEL_TIMING['count'] += 1                                             #
		if name not in MODEL_TIMING:                                           #
			MODEL_TIMING[name] = [0, 0]                                        #
		MODEL_TIMING[name][0] += 1                                             #
		MODEL_TIMING[name][1] += time.time()-tm                                #
                                                                               #
		# maybe print timing                                                   #
		if MODEL_TIMING['count'] % MODEL_TIMING['print_every_n'] == 0:         #
			do_print()                                                         #
                                                                               #
		return res                                                             #
                                                                               #
	return wrapper                                                             #

class TreeItem(object):
	def __init__(self, rowObject, parent=None, root=False, displayData=None,
	             isGroupingRow=False, caller=''):
		self.parentItem = parent
		self.sourceData = rowObject

		self.DATA = displayData # deprecate?
		self.rowObject = rowObject # deprecate
		self.itemData = rowObject # deprecate
		self.isGroupingRow = isGroupingRow

		self._store = None
		isinstance(rowObject, qgrid_data.RowDataX) # Not actually true, but this helps us with navigation in WingIde
		isinstance(displayData, qgrid_data.DisplayData)

	def rowInfo(self, returnWhat='',
	            colConfigX=None,
	            colName='',
	            index2017=None,
	            caller=''):
		if _COUNT_CALLS: self._countCalls('item.rowInfo')                      # evil speed debug
		# FIXME: Perhaps need a better name for this method. But it should be as unique as possible
		# `index` is required if colConfigX isnt passed;

		# FIXME: This is very similar to getRowData
		#        getRowData() is in RowData() and also returns item
		#        rowInfo() is on TreeItem, so it just passes the item
		_rowObject = {k: v for k, v in self.rowObject.__dict__.items()
					   if not k.startswith('_')} # keep local reference for debug
		_isGroupingRow = self.isGroupingRow

		itemX, colConfigX, rowDataX, cellDataX = \
		    self.rowObject.getRowData(index2017, self, colConfigX, caller=caller)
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
					result.append(self)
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

	#@_model_timing
	def childItems(self, caller=''):
		if _COUNT_CALLS and caller!='nocount':                                 # evil speed debug
			if caller:                                                         #
				self._countCalls('item.childItems (%s)' % caller)              #
			else:                                                              #
				self._countCalls('item.childItems')                            #
		if self._store:
			return self._store.items                                           # evil speed fix
		return []

	def appendChild(self, item):
		if _COUNT_CALLS: self._countCalls('item.appendChild')                  # evil speed debug
		self.childItems('item.appendChild').append(item)

	def setStore(self, store):
		self._store = store
		for item in store.items:
			item.parentItem = self

	def store(self):
		return self._store

	def setData(self, column, value):
		if _COUNT_CALLS: self._countCalls('setData')                           # evil speed debug
		self.itemData[column] = value
		return True # does original Qt method do this?

	def __sourceData(self):
		assert self.itemRowSourceData is self.rowObject._rowSourceData18
		return self.itemRowSourceData

	def columnConfig(self, key=None, caller=''):
		if _COUNT_CALLS: self._countCalls('item.columnConfig')                 # evil speed debug
		if self.isGroupingRow:
			return None
		return self.DATA.columns.get(key)

	def _data(self, colNum):
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# is this ever reached?
			if not qgrid_config.MODELTEST:
				print('TreeItem.data() got colNum %i - should only get 0?' % colNum)
			return None
		return self.itemData[colNum]

	#@_model_timing
	def child(self, row):
		if _COUNT_CALLS: self._countCalls('item.child')                        # evil speed debug
		assert isinstance(row, int), 'Argument must be int'
		if row < 0: # ModelTest
			# Return empty index when called with negative numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			return QtCore.QModelIndex()
		return self.childItems('child')[row]

	def lastChild(self): # new
		return self.child(self.childCount()-1)

	def childCount(self):                                                      # evil speed fix
		if _LESS_CALLS_CHILDCOUNT:                                             #
			if _COUNT_CALLS:                                                   #
				self._countCalls('item.dontCallChildItems')                    #
			if self._store:                                                    #
				return len(self._store.items)                                  #
			else:                                                              #
				return 0                                                       #
		else:                                                                  #
			return len(self.childItems('childCount'))                          #

	def childNumber(self):
		"""
		Returns the index number of current item (``self``) in parent item's list of children.

		There's a big bad bug here with GroupItems
		"""
		if _COUNT_CALLS: self._countCalls('childNumber')
		if self.parentItem != None:
			try:
				#return self.parentItem.childItems.index(self)                 # evil speed fix
				if _COUNT_CALLS:                                               #
					self._countCalls('item.dontCallChildItems')                #
				return self.parentItem._store.items.index(self)                #

			except ValueError as err:
				if qgrid_config.PRINT_MODEL_ERRORS:                            # evil model debug
					print("""                                                  #
# model.childNumber() # BUG 3873874                                            #
#     parent: %s, parent.children: %s, self: %s                                #
#     %s""" % (self.parentItem, self.parentItem.childItems, self, err))        #
				return 0                                                       #

	def columnCount(self):
		if _COUNT_CALLS: self._countCalls('item.columnCount')                  # evil speed debug
		return len(self.itemData)

	#@_model_timing
	def parent(self):
		if _COUNT_CALLS: self._countCalls('item.parent')                       # evil speed debug
		return self.parentItem

	def setParent(self, item):
		if _COUNT_CALLS: self._countCalls('item.setParent')                    # evil speed debug
		self.parentItem = item

	def removeChildren(self, position, count):
		if position < 0 or position + count > len(self.childItems('removeChildren')):
			return False
		for row in range2(count):
			self.childItems('removeChildren').pop(position)
		return True

	if _COUNT_CALLS:                                                           # evil speed debug
		def _countCalls(self, name):                                           #
			if _COUNT_CALLS:                                                   #
				if name not in _COUNTER:                                       #
					_COUNTER[name] = 0                                         #
				_COUNTER[name] += 1                                            #
				if name.startswith('item.childItems ('):                       #
					_COUNTER['item.childItems-total'] += 1                     #
				elif name=='item.childItems':                                  #
					name                                                       #
                                                                               #
				if name in ('item.childItems', 'item.childItems-total',        #
							'item.parent', 'item.dontCallChildItems') \
				   or name.startswith('item.childItems'):                      #
					if _COUNTER[name] % 10000 == 0:                            #
						print('{}: {:,}'.format(name, _COUNTER[name]))         #
				elif _COUNTER[name] % 1000 == 0:                               #
					print('{}: {:,}'.format(name, _COUNTER[name]))             #
                                                                               #

class RootItem(TreeItem):
	def __init__(self, *args, **kwargs):
		super(RootItem, self).__init__(*args, **kwargs)
		self.ROOT = True
		self.ID = 'root'

	def childRows(self):
		"""Returns all rows (not child groups) under this group. """
		rowList = []
		def recurseChildren(group, rowList=None):
			children = group.childItems('childRows')
			if isinstance(children[0], GroupItem):
				for childGroup in children:
					recurseChildren(childGroup, rowList)
			else:
				for treeItem in children:
					rowList.append(treeItem)
			return rowList
		return recurseChildren(self, rowList)


class GroupItem(RootItem):
	def __init__(self, rowObject, groupLevel, groupSortValue, groupDefinition, groupKey, caller=''):
		self.groupLevel = groupLevel
		self.groupDefinition = groupDefinition
		self.groupSortValue = groupSortValue
		self.groupKey = groupKey
		super(GroupItem, self).__init__(rowObject, parent=None, root=False,
		                                displayData=None, isGroupingRow=True, caller=caller)
		self.ROOT = False

	def __repr__(self):
		return ("<GroupItem '%s' at %s>'"
		        % (self.groupKey, hex(id(self)).upper().replace('X', 'x')))

	def childRows(self):
		"""Returns all rows (not child groups) under this group. """
		rowList = []
		def recurseChildren(group, rowList=None):
			children = group.childItems('childRows')
			if isinstance(children[0], GroupItem):
				for childGroup in children:
					recurseChildren(childGroup, rowList)
			else:
				for treeItem in children:
					rowList.append(treeItem)
			return rowList
		return recurseChildren(self, rowList)


class _TreeModelCore(QtCore.QAbstractItemModel):
	_log = loggers.getLogger('qshot.qgrid.model')
	_log.setLevel(qgrid_config.LOGLEVELS['qshot.qgrid.model'])

	modelDataEdited = QtCore.pyqtSignal(dict)
	DATA_SORTED = QtCore.pyqtSignal(int, int, str) # does nothing

	beforeSort = QtCore.pyqtSignal(int, int, bool)
	afterSort = QtCore.pyqtSignal(int, int, bool)
	rebuildModel = QtCore.Signal()

	def data(self, index, role):
		# Most data() functionality is unused. This is never called with DisplayRole
		# or EditRole - only tooltip role. We're changing this to use
		#``item.rowInfo``, and should probably allow using this
		# for getting display, edit and real value (UserRole)
		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.ToolTipRole):
			return None

		if not index.isValid():
			return None

		colNum = index.column()
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# Is this ever reached?
			if not qgrid_config.MODELTEST:
				qshot.RAISE_HELL('TreeItem.data() got colNum %i' % colNum)
			return None

		#----------------------------------------------------------------------# evil speed fix
		# Avoid thousands of calls to self.getItem                             #
		##if index.isValid():                                                  #
		##	item = index.internalPointer()                                     #
		##	if not item:                                                       #
		##		item = self.rootItem                                           #
		##else:                                                                #
		##	item = self.rootItem                                               #
		item = self.getItem(index, 'Model.data')                               #
		#----------------------------------------------------------------------#

		if item.isGroupingRow:
			try:
				return item.rowObject.value
			except:
				return item.rowObject['code']['value']
		colConfigX, rowDataX, cellDataX = item.rowInfo(index2017=index, caller='Model.data')

		if role == Qt.DisplayRole:
			return cellDataX['display']

		elif role == Qt.EditRole:
			return cellDataX['edit']

		elif role == Qt.ToolTipRole:
			if colConfigX.showCellTooltip:
				return cellDataX.get('tooltip', cellDataX['display'])
			elif 'tooltip' in colConfigX.setters:
				qshot.RAISE_HELL("'tooltip' in colConfigX.setters")
			elif colConfigX.setters.get('toolTipSetter2019'):
				return colConfigX.setters['toolTipSetter2019'](item, colConfigX, rowDataX, cellDataX)
			elif hasattr(colConfigX, 'toolTipSetter2019'):
				return colConfigX.toolTipSetter2019(item, colConfigX, rowDataX, cellDataX)
			else:
				return ''
		return None
	_modelData = data

	def setData(self, index, newValue, role):
		self._log.debug('')

		if qgrid_config.MODELTEST:
			return
		if self.DESTROYED:
			qshot.RAISE_HELL('object is destroyed')

		item = index.internalPointer()

		rowObjectX = item.rowObject
		rowDataX = rowObjectX._rowSourceData18
		colConfigX = self.COLUMNS.get(index.column())

		if qshot._RUNNING_QCLOCK2 and 'days' in rowDataX:
			if not newValue:
				newValue = 0
			if rowDataX['days'][colConfigX.code].get('hours') != float(newValue):
				self.modelDataEdited.emit({'column': colConfigX.code,
										   'rows':   [rowDataX],
										   'value':  newValue,
										   'caller': 'Model.setData'})
			return

		if rowDataX[colConfigX.code] == newValue:
			self._log.debug('Data not changed. Abort setting model data')
			return

		if hasattr(colConfigX, 'validateColumn'):
			success, newValue, msg = colConfigX.validateColumn(self._controller.parent(),
			                                                   rowDataX, newValue)
			if not success:
				self._log.debug('Column validation failed')
				return

		"""
		The model is NOT updated here, as would be the usual Qt workflow.
		Instead, the model.modelDataEdited signal is picked up by
		entity_grid.Grid._onDataChanged(), which calls App.set_column_value().
		The result is passed on to GridUpdater.updateChangedColumn().

		In the future we should reimplement normal updating of the model here,
		to make it work outside Qshot

		FixMe: At what point is layoutChanged emitted?
		"""
		self.modelDataEdited.emit({'column': colConfigX.code,
		                           'rows':   [rowDataX],
		                           'value':  newValue,
		                           'caller': 'Model.setData'})

	what_flag_returned  = None # debug
	def flags(self, index):
		if not index.isValid():
			self.__class__.what_flag_returned = 0
			return Qt.NoItemFlags
		self.__class__.what_flag_returned = 1
		return  Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
		         Qt.ItemIsSelectable | Qt.ToolTip

	def headerData(self, section, orientation, role = Qt.DisplayRole):
		columnConfig = self.COLUMNS._columns_[section]

		if role==Qt.DisplayRole:
			if 'headerName' in columnConfig:
				return columnConfig['headerName']
			return columnConfig['nicename']

		if role==Qt.TextAlignmentRole:
			return Qt.AlignLeft

		if role==Qt.DecorationRole:
			if columnConfig.get('headerIconPath'):
				return columnConfig['headerIconPath']
			elif columnConfig.get('headerIcon'):
				return columnConfig['headerIcon']
			elif columnConfig.get('icon'):
				return columnConfig['icon'].QIcon

		if role in (Qt.ToolTipRole, Qt.ToolTipRole):
			return self.COLUMNS._columns_[section]['headerToolTip']

	###@_model_timing
	def index(self, row, colNum, parent=QtCore.QModelIndex(), caller=''):
		if self.DESTROYED:
			return QtCore.QModelIndex()
		if parent.isValid():                                                   # evil model debug
			if parent.column() != 0 and qgrid_config.PRINT_MODEL_ERRORS:       #
				if parent.internalPointer().isGroupingRow:                     #
					if qgrid_config.PRINT_MODEL_ERRORS > 1:                    #
						# Really not sure about this                           #
						print("model error: groupRow child index called with"  #
							  " invalid parent column (%i)" % colNum)          #
						#return QtCore.QModelIndex()                           #
				else:                                                          #
					parent.column()                                            #
					print("model error: index called with invalid"             #
						  " parent column (%i)" % colNum)                      #
					#return QtCore.QModelIndex()

		if row < 0 or colNum < 0:
			# Return empty index when called with negative row and column numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			# Qt -1 is not the same as Python -1
			if not qgrid_config.MODELTEST and qgrid_config.PRINT_MODEL_ERRORS: # evil model debug
				print("model error: Called Model.index() with negative"        #
				      " numbers(%i/%i)"                                        #
				      " - caller:'%s'" % (row, colNum, caller))                #
			return QtCore.QModelIndex() # breakpoint                           #

		#----------------------------------------------------------------------# Evil speed fix
		# The following duplicates the functionaliy of self.getItem(parent)
		# This is to avoid thousands of calls to Model.getItem
		if parent.isValid():
			parentItem = parent.internalPointer()
			if not parentItem:
				parentItem = self.rootItem
		else:
			parentItem = self.rootItem
		#----------------------------------------------------------------------#  Evil speed fix
                                                                               #
		childItem = None                                                       #
		# The following duplicates the functionaliy of TreeItem.child() and    #
		# TreeItem.childItems() This is to avoid thousands or hundreds of      #
		# thousands of calls to those methods                                  #
		# Sorry about this crazy code - it will be removed once we know        #
		#         things are stable 2022-11-13                                 #
		if _LESS_CALLS_INDEX:                                                  #
			parentItemChildren = parentItem._store.items                       #
			if _LESS_CALLS_ASSERTS:                                            #
				assert parentItemChildren==parentItem.childItems('nocount')    #
			if _COUNT_CALLS:                                                   #
				parentItem._countCalls('item.dontCallChildItems')              #
		else:                                                                  #
			parentItemChildren = parentItem.childItems('index')                # /

		if parentItemChildren:
			parentChildCount = len(parentItemChildren)
			if row >= parentChildCount:  # ModelTest
				if not qgrid_config.MODELTEST \
				   and qgrid_config.PRINT_MODEL_ERRORS:                        # Evil model debug
					if parentItem.isGroupingRow:                               #
						print('model error - groupRow child:'                  #
						      ' Called Model.index()'                          #
							  ' with too high row number (%i/%i) - caller: %s' #
							  % (row, parentChildCount, caller))               #
					else:                                                      #
						print('model error - Called Model.index() with too'    #
							  ' high row number (%i/%i) - caller: %s' \
							  % (row, parentChildCount, caller))               #
				return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint

			if _LESS_CALLS_INDEX:                                              # Evil speed fix
				childItem = parentItemChildren[row]                            #
				if _COUNT_CALLS:                                               #
					parentItem._countCalls('item.dontCallChildItems')          #
			else:                                                              #
				childItem = parentItem.childItems('index')[row]                #

		if childItem:
			index = self.createIndex(row, colNum, childItem)
			return index
		else:
			return QtCore.QModelIndex()

	def parent(self, index, caller=''):
		if not index.isValid():
			return QtCore.QModelIndex()
		if self.DESTROYED:
			return QtCore.QModelIndex()

		childItem = self.getItem(index, 'model.parent')
		parentItem = childItem.parent()
		if parentItem == self.rootItem:
			# make sure that a top level index has a parent that is an invalid
			# QModelIndex (or did I mean *valid*?)
			return QtCore.QModelIndex()

		if parentItem is None:
			return QtCore.QModelIndex()
		return self.createIndex(parentItem.childNumber(), 0, parentItem)

	def getItem(self, index, caller=''):
		# Deleted old Model.getItem() debug code - PySide crashes in 2016 (072282f69e1320dc1a69ab45f2f6c149a58071a7)
		if self.DESTROYED:
			print('getItem: object is destroyed')
		item = index.internalPointer()
		if item is None:
			return self.rootItem
		else:
			return item

	def rowCount(self, parent=QtCore.QModelIndex()):
		if self.DESTROYED:
			print('rowCount: object is destroyed')
		parentItem = self.getItem(parent, 'rowCount')
		return parentItem.childCount()

	def columnCount(self, parent=None):
		if self.DESTROYED:
			print('rowCount: object is destroyed')
		return self.rootItem.columnCount()


class TreeModel(_TreeModelCore):
	def __init__(self,
		         controller,
		         data,
		         columns,
		         savedSettings = None,
		         #groupConfig='',
		         sortConfig='',
		         parent=None,
		         darkScheme = False,
		         caller = '',
		         objectName2018 = '',
		         secret = '',
		         storeClass = None
		         ):
		self.DICT = self.__dict__
		if secret!='o2wi020e2i0ei':
			qshot.RAISE_HELL('JULEBRUS PARTY')

		"""
		self.DESTROYED/abortWhenModelDestroyed:

		The controller will empty previous model and delete the objects when
		replacing the model on views. By then aborting any call to model.index()
		and model parent() on the previous model instance, we can probably avoid
		a problem that's been causing crashes and errors for several years - where
		various model methods continue being called on the previous model even
		though it has been deleted.
		"""
		self.DESTROYED = False
		self._log.nag('')
		super(TreeModel, self).__init__(parent)

		#self.modelSortTaskBy = sortTasks
		self.DICT = self.__dict__
		self._initial_sort_done = False
		self._running_modelTest = False
		self.savedSettings = savedSettings
		self._controller = controller
		self._storeClass = storeClass

		#self.setObjectName(objectName2018)

		# We ought to be able to set grouping right here during init, but Qgrid
		# just loads nothing then. Refactor next year (2023)
		self.modelGroupBy2 = None # savedSettings.grouping2018
		self.modelSortConfig = sortConfig
		##self.dark = darkScheme

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		self.rootItem = RootItem(headers, root=True,
		                         caller='Mod.__init__') # move this down to store
		self.setupModelData(caller='Mod.__init__')

	def clear(self, secret=''):
		if not secret: qshot.RAISE_HELL('Model.clear')
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
		if self.rootItem._store:
			self.rootItem._store.clear()
		self.layoutChanged.emit()
	_modelClear = lambda slf, *x, **xx: slf.clear(secret='skdjkdj', *x, **xx)

	def setGrouping(self, grouping, caller='', secret=''):
		if not secret: qshot.RAISE_HELL('Model.setGrouping')
		# clear all existing data from model before grouping (stupid)
		self._modelClear()
		self.modelGroupBy2 = grouping
##		if self.savedSettings.grouping() and grouping: assert self.savedSettings.grouping() == grouping
		self.setupModelData(caller+'Mod.setGrouping > ')
	_modelSetGrouping = lambda slf, *x, **xx: slf.setGrouping(secret='skdjkdj', *x, **xx)

	###@_model_timing
	def setupModelData(self, caller):
		groupingEnabled = self.modelGroupBy2 is not None
		msg = ('Model.setupModelData called by %s - grouping: %s'
			   % (caller, groupingEnabled))
		_LOADLOG.info(msg)
		from . import store2 # avoid circular

		if CRASHY.separateFlatAndGroupStore and not self.modelGroupBy2:
			_LOADLOG.nag('    Create NoGroupingStore')
			self.store = store2.NoGroupingStore(items=None, displayData=self.DATA,
												columns=self.COLUMNS,
												savedSettings=self.savedSettings)
			self.rootItem.setStore(self.store)
		else:
			if self._storeClass:
				cls = self._storeClass
			else:
				cls = store2.GroupingStore
			_LOADLOG.nag('Model - Create GroupingStore (%s)' % cls)

			self.store = cls(self.DATA, self.rootItem,
							 self.modelGroupBy2, self.COLUMNS,
							 self.savedSettings)
			isinstance(self.store, store2.GroupingStore)

		if self.modelSortConfig:
			_LOADLOG.nag('    Model.setupModelData() > Call Model.sort()')
			self._modelSort(numcol=self.modelSortConfig['num'],
			                order=self.modelSortConfig['direction'],
		                   _initial_sort=True)

		elif qgrid_config.MODELTEST:
			self._runModelTest()

	def setSortConfig(self, key, value):
		self.modelSortConfig[key] = value

	def _checkThingsBeforeSort(self, numcol, order, _initial_sort):

		if not self.store.mainStore:
			return False

		if hasattr(self, 'setting_sortingEnabled'):
			# Somehow, self.sort() gets called when calling self.setSortingEnabled(True)
			return False

		if hasattr(self, 'settingModel'):
			return False

		if len(self.COLUMNS) <= numcol:
			# Prefs were probably saved by another Qshot version with larger number of columns
			##raise model error('Cannot sort by column %i; column count is %s'\
			##                % (numcol, len(self.COLUMNS)))
			return False
		return True

	_modelSort = lambda slf, *x, **xx: slf.sort(*x, **xx)
	def sort(self, numcol, order, _initial_sort=False, secret='', check=True):
		if check and self._checkThingsBeforeSort(numcol, order, _initial_sort) is False:
			return
		column = self.COLUMNS.get(numcol)
		if self.modelGroupBy2 and any([x['column']=='Batch' for x in self.modelGroupBy2]):
			if order != self.modelSortConfig['direction'] \
			   or column['name'] != self.modelSortConfig['name']:
				# Groups are simply sorted alphabetically and that's it. We might
				# want to do various improvements there, but the really important
				# thing is getting Deadline Batch grouping to sort properly.

				# Ran into a lot of priblems with just sortibg groups on the store.
				# It seems that the only way that works at the moment is storing
				# the sort config and then rebuilding the entire model. Oh well...
				self.modelSortConfig.update({
					'name': column['name'],
					'num': column['num'],
					'direction':order
				})
				#self._controller._onDisplayDataBuilt(self.DATA)
				self.rebuildModel.emit()
				return

		self._log.debug('TreeModel.sort - %s, %s' % (numcol, order))

		self.layoutAboutToBeChanged.emit()
		if not _initial_sort:
			# saves grid selection etc
			self.beforeSort.emit(numcol, order, _initial_sort)

		is_summary_column = column['datatype'] in('task','task2')
		if CRASHY.separateFlatAndGroupStore and not self.modelGroupBy2:
			self.store.noGroupStoreSort(self.rootItem, numcol, order, is_summary_column,
										sortConfigRefactoring=self.modelSortConfig)
		else:
			self.store.groupStoreSort(self.rootItem, numcol, order, is_summary_column,
									  sortConfigRefactoring=self.modelSortConfig)

		if not _initial_sort:
			# Saves grid selection etc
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

		if qgrid_config.MODELTEST:
			self._runModelTest()

	"""
	def modelGetIndexes(self, colNum=1):
		'''Returns list of ``QModelIndex``. Not sure what's the difference between
		``getIndexes`` and ``getAllIndexes``.

		This probably just returns first level when sorting.'''
		indexes = []
		for row in range(self.rowCount()):
			index = self.index(row, colNum, caller='Model.getIndexes')
			indexes.append(index)
		return indexes

	def modelGetAllIndexes(self): # todo: this only gets first level?
		'''Returns list of ``TreeItems``. Not sure what's the difference between
		``getIndexes`` and ``getAllIndexes``.

		This probably just returns first level when sorting.'''
		rows = []
		for rowNum in range(self.rowCount()):
			indexes = []
			for colNum in range(self.columnCount()):
				indexes.append(self.index(rowNum, colNum, caller='Model.getAllIndexes'))
			rows.append(indexes)
		return rows

	def modelGetItems(self, colNum=1):
		return [x.internalPointer() for x in self.getIndexes(colNum)]
	"""
	def _runModelTest(self):
		import _ModelTest
		_ModelTest.installModelTest(self)
