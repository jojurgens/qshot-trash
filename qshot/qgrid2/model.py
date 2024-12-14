from __future__ import print_function, absolute_import
from qshot.qsix import basestring
from qshot.qsix import range2

__all__ = ['GroupItem', 'RootItem', 'TreeItem', 'TreeModel']

import logging
import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtCore import QModelIndex

import qshot.config as qsconfig
import qshot.core.support
#import qshot.qt.tank.debug as qtdb
from qshot import loggers
from . import config as qgrid_config
from . import data as qgrid_data
from . config import CRASHY, REFACTOR_2024
_LOADLOG = loggers.getLogger('qshot.qgrid_loading')

if qshot.TYPE_CHECKING:
	from qshot import qgrid
	from qshot.qt import all as qt


# Some shitty old debug hacks - mostly for PyQt5 and Python2
_UGLY_OLD_GETITEM_METHOD = False
_CACHE_ITEMS = False
if qsconfig.debug2.PYSIDE_CRASH:
	_KEEP_ALIVE_HACK = []

##ii = {'i': 0, 'getItem': 666} # grouping - old hack used by TreeView._super_mousePressEvent

class ModelFuckFail(Exception):
	"""Exception raised for model-related failures - mostly related to an evil PySIde bug we haven\t seen for a few years"""
	pass


_DIE_ON_EXCEPTIONS = qshot.USERNAME=='jo.jurgens'
_DIE_ON_RAISE_HELL = qshot.USERNAME=='jo.jurgens'
if CRASHY.trackItems:
	_ALL_FUCKING_ITEMS = []



def _cast(cls, obj):
	# type: (Type[Any], Any) -> TreeModel
	return obj

if qshot._NAVIGATION_HELPER:
	# This class, as well as RootItem and GroupItem, is inited by...
	qgrid.model.TreeModel.__init__
	qgrid.store.RowStore.createItems
	# Called by TreeModel._initModel() when creating RootItem
	#           GroupingStoreManager._doCreateGroupItem() when creating group rows
	#           RowStore.createItems() when creating normal boring rows

class TreeItem(object):
	if qshot._NAVIGATION_HELPER:
		# This class, as well as RootItem and GroupItem, is inited by...
		qgrid.model.TreeModel.__init__
		qgrid.store.RowStore.createItems

	_COUNT_CALLS = False

	def __init__(
		    self,
		    rowObject, # type: dict
		    parent=None, # type: RootItem | GroupItem | None # None if this is RootItem, or is that a lie?
		    root=False,
		    displayData=None,
		    isGroupingRow=False,
		    caller=''
		):
		if parent:
			qshot.RAISE_HELL('this has daddy issues')
		self.parentItem = parent  # type: Union[RootItem, GroupItem, None]
		# rowObject is passed here as a dict, and stored on multiple attributes,
		# but then at some point it's turned into RowData. Huh, da fok?
		self.sourceData = rowObject  # type: dict
		self.rowObject = rowObject  # type: qgrid.RowData # duplicate
		self.itemData = rowObject   # type: qgrid.RowData # duplicate

		if CRASHY.trackItems:
			_ALL_FUCKING_ITEMS.append(self)

		self.DATA = displayData # type: qgrid.DisplayData # deprecate?
		self.itemRowSourceData = None # type: dict # type: ignore
		self.isGroupingRow = isGroupingRow # type: bool

		#if not REFACTOR_2024.betaSchmeta:
		self._store = None

	def rowInfo(
			self,
			returnWhat = '', # type: str | list[str] | tuple[str]
			colConfigX = None, # type: qgrid.ColumnConfig
			colName = '',
			index2017 = None, # type: QModelIndex | None
			caller = ''
		):
		"""Retrieves row information based on specified parameters."""
		# REDUNDANT and barely used
		if caller!='_getRowDataStupidDebug':
			caller
		##if self._COUNT_CALLS: self._countCalls('rowInfo')
		# FIXME: Perhaps need a better name for this method. But it should be as unique as possible
		# `index` is required if colConfigX isnt passed;

		# FIXME: This is very similar to getRowData
		#        getRowData() is in RowData() and also returns item
		#        rowInfo() is on TreeItem, so it just passes the item
		_rowObject = {
			k: v for k, v in self.rowObject.__dict__.items()
			if not k.startswith('_')
		} # type: ignore # keep local reference for debug

		if self.isGroupingRow:
			raise RuntimeError('Cannot get row data for Grouping rows')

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
			if not REFACTOR_2024.deprecate_ID_attribute:
				# Cheap hack to help us identify items while debugging
				try:
					self.ID = dict((k, rowDataX.get(k)) for k in ('id','code','entity_type'))
				except:
					pass
			return colConfigX, rowDataX, cellDataX

	@property
	def childItems(self):
		# type: () -> list[TreeItem]
		"""List of child items."""
		# Only accessed by this and GroupingStoreManager
		##if self._COUNT_CALLS: self._countCalls('trChildItems')
		if hasattr(self, 'subChildren'):
			return self.subChildren
		if self._store:
			return self._store.items
		return []

	def appendChild(self, item):
		# type: (TreeItem) -> None
		"""Appends a child item to the current item."""
		# Only accessed by this and GroupingStoreManager
		##if self._COUNT_CALLS: self._countCalls('trAppendChild')
		if not item:
			item
		self.childItems.append(item)

	def setStore(self, store):
		# type: (Any) -> Store
		# Only accessed by Model and GroupingStoreManager
		self._store = store
		for item in store.items:
			item.parentItem = self

	def store(self):
		# type: () -> Store
		return self._store

	def setData(self, column, value):
		# type: (int, Any) -> bool
		"""Updates the data at the specified column. Possibly deprecate"""
		if self._COUNT_CALLS: self._countCalls('setData')
		if column < 0 or column >= len(self.itemData):
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail('column < 0 or column >= len(self.itemData)')
			else:
				print("ModelFuckFail: column < 0 or column >= len(self.itemData")

		self.itemData[column] = value
		return True # does original Qt method do this?

	def __sourceData(self):
		# type: () -> dict
		assert self.itemRowSourceData is self.rowObject._rowSourceData18
		return self.itemRowSourceData

	def columnConfig(self, key=None, caller=''):
		# type: (Optional[str], str) -> Optional[qgrid.ColumnConfig]
		"""Retrieves `qgrid.ColumnConfig`"""
		##if self._COUNT_CALLS: self._countCalls('trColumnConfig')
		if self.isGroupingRow:
			return None
		return self.DATA.columns.get(key)

	def _data(self, colNum):
		# type: (int) -> adsfasdf
		"""Handles internal data retrieval. Possibly deprecate"""
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# is this ever reached?
			if not qgrid_config.MODELTEST:
				print('TreeItem.data() got colNum %i - should only get 0?' % colNum)
			return None
		return self.itemData[colNum]

	##@_timing.model_timing
	def child(self, row):
		# type: (int) -> Union[TreeItem, QModelIndex]
		"""Retrieves the child item at the specified row."""
		# Used by GridLoader._selectRowsAfterLoad
		##if self._COUNT_CALLS: self._countCalls('trChild')
		assert isinstance(row, int), 'Argument must be int'
		if row < 0: # ModelTest
			# Return empty index when called with negative numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			return QtCore.QModelIndex()

		if row >= len(self.childItems):
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail('row >= len(self.childItems)')
			else:
				print("ModelFuckFail: row >= len(self.childItems)")
				return QtCore.QModelIndex()
		return self.childItems[row]

	def lastChild(self): # new
		# type: () -> TreeItem
		return self.child(self.childCount()-1)

	def childCount(self):
		# type: () -> int
		# used once by model and once by view
		##if self._COUNT_CALLS: self._countCalls('trChildCount')
		return len(self.childItems)

	def childNumber(self):
		# type: () -> int
		"""
		Returns the index number of current item (``self``) in parent item's list of children.

		There's a big bad bug here with GroupItems
		"""
		# Used once by model
		##if self._COUNT_CALLS: self._countCalls('trChildNumber')
		if self.parentItem != None:
			try:
				return self.parentItem.childItems.index(self)
			except ValueError as err:
				# --------------------------------------------------------------
				##if qshot.DEV:
				##	try:
				##		self.parentItem.childItems.index(self)
				##	except:
				##		pass
				if qgrid_config.PRINT_MODEL_ERRORS:
					print("""
# model.childNumber() # BUG 3873874
#     parent: %s, parent.children: %s, self: %s
#     %s""" % (self.parentItem, self.parentItem.childItems, self, err))
				return 0

	def columnCount(self):
		# type: () -> int
		"""Returns the number of columns."""
		# Used once by model
		##if self._COUNT_CALLS: self._countCalls('trColumnCount')
		return len(self.itemData)

	def parent(self):
		# type: () -> Union[TreeItem, None]
		"""Returns the parent item."""
		# Used twice by model
		##if self._COUNT_CALLS: self._countCalls('trParent')
		if not hasattr(self, 'parentItem'):
			"""
			Fatal Python error: GC object already tracked

			This application has requested the Runtime to terminate it in an unusual way.
			Please contact the application's support team for more information.

			"""
			msg = 'TreeItem has no parent'
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail(msg)
			else:
				print('ModelFuckFail -' + msg)
				return None
		return self.parentItem

	def setParent(self, item):
		# type: (TreeItem) -> None
		"""Sets the parent item."""
		# Used by store
		##if self._COUNT_CALLS: self._countCalls('trSetParent')
		if not item:
			item
		self.parentItem = item

	def removeChildren(self, position, count):
		# type: (int, int) -> bool
		if position < 0 or position + count > len(self.childItems):
			return False
		for row in range2(count):
			self.childItems.pop(position)
		return True

	_COUNTDATA = {}
	def _countCalls(self, name):
		# type: (str) -> None
		"""Counts method calls for debugging purposes."""
		if self._COUNT_CALLS:
			if name not in self._COUNTDATA:
				self._COUNTDATA[name] = 0
			self._COUNTDATA[name] += 1
			if self._COUNTDATA[name] % 1000 == 0:
				print('TreeItem.%s: %i' % (name, self._COUNTDATA[name]))

class RootItem(TreeItem):
	"""Represents the root item of the tree."""

	def __init__(self, *args, **kwargs):
		super(RootItem, self).__init__(*args, **kwargs)
		if not REFACTOR_2024.deprecate_item_ROOT_attribute:
			self.ROOT = True
		if not REFACTOR_2024.deprecate_ID_attribute:
			self.ID = 'root'

	def childRows(self):
		# type: () -> list[TreeItem]
		"""Returns all rows (not child groups) under this group. """
		# used once by deadjob_model
		rowList = []  # type: list[TreeItem]

		def recurseChildren(group, rowList=None):
			# type: (TreeItem, Optional[list[TreeItem]]) -> list[TreeItem]
			children = group.childItems
			if isinstance(children[0], GroupItem):
				for childGroup in children:
					recurseChildren(childGroup, rowList)
			else:
				for treeItem in children:
					rowList.append(treeItem)
			return rowList
		return recurseChildren(self, rowList)


class GroupItem(TreeItem):
	"""Represents a grouped item in the tree."""
	def __init__(
			self,
			rowObject,  # type: dict | qgrid.GroupingRow
			groupLevel,  # type: int
			groupSortValue,  # type: str
			groupDefinition,  # type: GroupDefinition
			groupKey,  # type: str
			caller=''
		):
		from .data import GroupingRow
		if not isinstance(rowObject, GroupingRow):
			qshot.RAISE_HELL('GroupingRow')
		self.groupLevel = groupLevel
		self.groupDefinition = groupDefinition
		self.groupSortValue = groupSortValue
		self.groupKey = groupKey
		super(GroupItem, self).__init__(rowObject, isGroupingRow=True)
		if not REFACTOR_2024.deprecate_item_ROOT_attribute:
			self.ROOT = False

	def __repr__(self):
		return ("<GroupItem '%s' at %s>'"
		        % (self.groupKey, hex(id(self)).upper().replace('X', 'x')))

	def childRows(self):
		# type: () -> list[TreeItem]
		"""Returns all rows (not child groups) under this group. """
		# used once by deadjob_model
		rowList = []  # type: list[TreeItem]
		def recurseChildren(group, rowList=None):
			# type: (GroupItem, Optional[list[TreeItem]]) -> list[TreeItem]
			children = group.childItems
			if isinstance(children[0], GroupItem):
				for childGroup in children:
					recurseChildren(childGroup, rowList)
			else:
				for treeItem in children:
					rowList.append(treeItem)
			return rowList
		return recurseChildren(self, rowList)

if qshot.debug.DEBUGGERI.qgrid_subrow_test:
	class SubItemTest(TreeItem):
		pass

class _TreeModelCore(QtCore.QAbstractItemModel):


	def _emitLayoutChanged(self):
		self.layoutChanged.emit()

	_log = loggers.getLogger('qshot.qgrid.model')
	_log.setLevel(qgrid_config.LOGLEVELS['qshot.qgrid.model'])

	modelDataEdited = QtCore.pyqtSignal(dict)
	DATA_SORTED = QtCore.pyqtSignal(int, int, str) # does nothing

	beforeSort = QtCore.pyqtSignal(int, int, bool)
	afterSort = QtCore.pyqtSignal(int, int, bool)
	rebuildModel = QtCore.Signal()

	def data(self, index, role):
		# type: (QModelIndex, int) -> Any
		"""Retrieves data for the given index and role.
		Note that this is the standard Qt way of doing it, but QGrid primarily uses Ro.data something
		"""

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
				qshot.RAISE_HELL('TreeItem.data() got colNum %i' % colNum,
				                 _DIE_ON_EXCEPTIONS, ModelFuckFail)
			return None

		#-----------------------------------------------------------------------
		# Avoid thousands of calls to self.getItem
		##if index.isValid():
		##	item = index.internalPointer()
		##	if not item:
		##		item = self.rootItem
		##else:
		##	item = self.rootItem
		item = self.getItem(index, 'Model.data')
		#-----------------------------------------------------------------------

		if item.isGroupingRow:
			try:
				return item.rowObject.value
			except:
				return item.rowObject['code']['value']

		if REFACTOR_2024.use_item_getRowData:
			item2, colConfigX, rowDataX, cellDataX = item.rowObject.getRowData(index)
			assert item2 is item
			self._getRowDataStupidDebug(index, item, colConfigX, rowDataX, cellDataX)
		else:
			colConfigX, rowDataX, cellDataX = item.rowInfo(index2017=index, caller='Model.data') # deprecating, or at least not use internally

		if role == Qt.DisplayRole:
			return cellDataX['display']

		elif role == Qt.EditRole:
			return cellDataX['edit']

		elif role == Qt.ToolTipRole:
			if colConfigX.showCellTooltip:
				return cellDataX.get('tooltip', cellDataX['display'])
			elif 'tooltip' in colConfigX.setters:
				qshot.RAISE_HELL("'tooltip' in colConfigX.setters",
				                 _DIE_ON_RAISE_HELL, ModelFuckFail, True)
			elif colConfigX.setters.get('toolTipSetter2019'):
				return colConfigX.setters['toolTipSetter2019'](item, colConfigX, rowDataX, cellDataX)
			elif hasattr(colConfigX, 'toolTipSetter2019'):
				return colConfigX.toolTipSetter2019(item, colConfigX, rowDataX, cellDataX)
			else:
				return ''
		return None
	_modelData = data

	def _getRowDataStupidDebug(self, index, item, colConfigX, rowDataX, cellDataX):
		# type: (QModelIndex, TreeItem, qgrid.ColumnConfig, qgrid.RowData, dict) -> None
		"""Refactor poop stupidity."""
		if REFACTOR_2024.use_item_getRowData:
			colConfigX2, rowDataX2, cellDataX2 = item.rowInfo(index2017=index, caller='_getRowDataStupidDebug')
			assert colConfigX is colConfigX2
			assert rowDataX is rowDataX2
			assert cellDataX == cellDataX2 # not assert is!

	def setData(self, index, newValue, role):
		# type: (QModelIndex, Any, int) -> None
		"""Updates the data at the given index."""
		self._log.debug('')

		if qgrid_config.MODELTEST:
			return
		if self.DESTROYED:
			qshot.RAISE_HELL('object is destroyed')

		item = index.internalPointer()  # type: TreeItem
		if not item.__dict__:
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail("Item dict is empty") # 2023-05-30 85712a5320786902817b3674e9827ec1dc2e980e

		if item.isGroupingRow:
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail("Can't set data on group rows")
			else:
				print("ModelFuckFail - Can't set data on group rows")
				return

		rowObjectX = item.rowObject  # type: qgrid.RowData
		rowDataX = rowObjectX._rowSourceData18  # type: Any
		colConfigX = self.COLUMNS.get(index.column())  # type: qgrid.ColumnConfig

		if qshot._RUNNING_QCLOCK:
			if 'qr_days' in rowDataX:
				self._log.debug('Hours edited')
				if not newValue:
					newValue = 0

				currentValue = rowDataX.qr_days[colConfigX.code].tw_hours  # type: float

				if currentValue != float(newValue):
					self.modelDataEdited.emit(
						{'column': colConfigX.code,
						 'rows':   [rowDataX],
						 'value':  newValue,
						 'caller': 'Model.setData'}
					)
				return

		if rowDataX[colConfigX.code] == newValue:
			self._log.debug('Data not changed. Abort setting model data')
			return

		if hasattr(colConfigX, 'validateColumn'):
			success, newValue, msg = colConfigX.validateColumn(self._controller.parent(),
															   rowDataX, newValue)  # type: Tuple[bool, Any, str]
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

	what_flag_returned  = None  # type: Optional[int] # debug
	def flags(self, index):
		# type: (QModelIndex) -> Qt.ItemFlags
		"""Returns the item flags for the given index."""
		if not index.isValid():
			self.__class__.what_flag_returned = 0
			return Qt.NoItemFlags
		self.__class__.what_flag_returned = 1
		return  Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
		         Qt.ItemIsSelectable | Qt.ToolTip

	def headerData(self, section, orientation, role = Qt.DisplayRole):
		# type: (int, Qt.Orientation, int) -> Any
		"""Provides header data for the given section and role."""
		columnConfig = self.COLUMNS._columns_[section]  # type: qgrid.ColumnConfig
		if role=='columnConfig':
			# Hack, ho hey
			return columnConfig

		if role==Qt.DisplayRole:
			if 'headerName' in columnConfig:
				return columnConfig['headerName']
			return columnConfig['nicename']

		if role==Qt.TextAlignmentRole:
			return Qt.AlignLeft

##		if role==Qt.ForegroundRole:
##			return QtGui.QColor('yellow')
##
##		if role==Qt.BackgroundColorRole:
##			return QtGui.QColor('pink')

		if role==Qt.DecorationRole:
			if columnConfig.get('headerIconPath'):
				return columnConfig['headerIconPath']
			elif columnConfig.get('headerIcon'):
				return columnConfig['headerIcon']
			elif columnConfig.get('icon'):
				return columnConfig['icon']#.QIcon

		if role in (Qt.ToolTipRole, Qt.ToolTipRole):
			return self.COLUMNS._columns_[section]['headerToolTip']

	##@_timing.model_timing
	def index(self, row, colNum, parent=QtCore.QModelIndex(), caller=''):
		# type: (int, int, QModelIndex, str) -> QModelIndex
		"""Creates an index for the given row and column under the specified parent."""
		if self.DESTROYED:
			if qgrid_config.CRASHY.abortWhenModelDestroyed:
				##print('parent: DEATH MURDER KILL', self.DESTROYED)
				return QtCore.QModelIndex()
		if parent.isValid():
			if parent.column() != 0 and qgrid_config.PRINT_MODEL_ERRORS:
				if parent.internalPointer().isGroupingRow:
					if qgrid_config.PRINT_MODEL_ERRORS > 1:
						# Really not sure about this
						print("model error: groupRow child index called with"
							  " invalid parent column (%i)" % colNum)
						#return QtCore.QModelIndex()
				else:
					parent.column()
					print("model error: index called with invalid"
						  " parent column (%i)" % colNum)
					#return QtCore.QModelIndex()

		if row < 0 or colNum < 0:
			# Return empty index when called with negative row and column numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			# Qt -1 is not the same as Python -1
			if not qgrid_config.MODELTEST and qgrid_config.PRINT_MODEL_ERRORS:
				print("model error: Called Model.index() with negative numbers(%i/%i)"
								 " - caller:'%s'" % (row, colNum, caller))
			return QtCore.QModelIndex() # breakpoint

		#-----------------------------------------------------------------------
		# The following duplicates the functionaliy of self.getItem(parent)
		# This is to avoid thousands of calls to Model.getItem
		if parent.isValid():
			parentItem = parent.internalPointer()  # type: TreeItem
			if not parentItem:
				parentItem = self.rootItem
		else:
			parentItem = self.rootItem
		#-----------------------------------------------------------------------

		childItem = None  # type: Optional[TreeItem]
		# The following duplicates the functionaliy of TreeItem.child
		# This is to avoid thousands of calls to parentItem.child(row)
		if parentItem.childItems:
			parentChildCount = len(parentItem.childItems)  # type: int
			if row >= parentChildCount:  # ModelTest
				if not qgrid_config.MODELTEST \
				   and qgrid_config.PRINT_MODEL_ERRORS:
					if parentItem.isGroupingRow:
						print('model error - groupRow child:'' Called Model.index()'
							  ' with too high row number (%i/%i) - caller: %s'
							  % (row, parentChildCount, caller))
					else:
						print('model error - Called Model.index() with too'
							  ' high row number (%i/%i) - caller: %s' \
							  % (row, parentChildCount, caller))
				return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint

			childItem = parentItem.childItems[row]

		if childItem:
			index = self.createIndex(row, colNum, childItem)
			return index
		else:
			return QtCore.QModelIndex()

	def parent(self, index, caller=''):
		# type: (QModelIndex, str) -> QModelIndex
		"""Returns the parent index of the given index."""
		if not index.isValid():
			return QtCore.QModelIndex()
		if self.DESTROYED:
			if qgrid_config.CRASHY.abortWhenModelDestroyed:
				##print('parent: DEATH MURDER KILL', self.DESTROYED)
				return QtCore.QModelIndex()

		childItem = self.getItem(index, 'parent')

		if childItem.__class__.__name__ not in ('TreeItem','RootItem','GroupItem','SubItemTest'):
			"""
			Maya fail - https://github.com/qvistenanimation/qshot/issues/93

			2019-03-10:
			TypeError: childItem is <type 'dict'> - not instance of TreeItem
			           {'_cache': {'QBrush': None, 'QColor': None},
			           'alternateRow': <qshot.qt.color.Color2 object at 0x0000000012B739E8>,
			           'dark': True,
			           'hsv': [218, 115, 104],
			           'hsv_dark': [218, 115, 104]...

			2019-04-19:
			TypeError: childItem is <class 'sqlalchemy.event.base.DDLEventsDispatch'> - not instance of TreeItem

			2019-05-13 (beta 48):
			childItem is <class 'PyQt4.QtGui.QColor'> - not instance of TreeItem
			"""
			msg = ("QtGrid fail (%s): childItem is %s" % (qshot.EXECUTABLE, type(childItem)))
			if _DIE_ON_EXCEPTIONS:
				#childItem = self.getItem(index, 'parent')
				raise ModelFuckFail(msg)
			else:
				#childItem = self.getItem(index, 'parent')
				print('ModelFuckFail - '+msg)
				return QtCore.QModelIndex()
		# ----------------------------------------------------------------------

		if 'rootItem' not in self.__dict__:
			# 2019-07-04 - First seen: 36 days ago Last seen: 4 hours ago Occurrences: 898
			msg = ("QtGrid fail (%s): 'TreeModel' object"
			       " has no attribute 'rootItem'" % qshot.EXECUTABLE)
			if _DIE_ON_EXCEPTIONS:
				#self.getItem(index, 'parent')
				raise ModelFuckFail(msg)
			else:
				#childItem = self.getItem(index, 'parent')
				print('ModelFuckFail - '+msg)
				return QtCore.QModelIndex()
		# ----------------------------------------------------------------------

		parentItem = childItem.parent()
		if parentItem == self.rootItem:
			# make sure that a top level index has a parent that is an invalid
			# QModelIndex (or did I mean *valid*?)
			return QtCore.QModelIndex()

		if parentItem is None:
			##	if qsconfig.debug2.printInvalidParentItem and not qgrid_config.MODELTEST:
			##		qshot.RAISE_HELL('_TreeModelCore.parent() - invalid parentItem', _DIE_ON_RAISE_HELL, ModelFuckFail, True)
			# Maya fail - https://github.com/qvistenanimation/qshot/issues/93
			msg = 'parent() > parentItem is None'
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail(msg)
			else:
				parentItem = childItem.parent()
				print('ModelFail - '+msg)
			return QtCore.QModelIndex()
		return self.createIndex(parentItem.childNumber(), 0, parentItem)

	def getItem(self, index, caller=''):
		# type: (QModelIndex, str) -> TreeItem
		"""Retrieves the TreeItem associated with the given index."""

		# Deleted old Model.getItem() debug code - PySide crashes in 2016 (072282f69e1320dc1a69ab45f2f6c149a58071a7)
		if self.DESTROYED:
			# This happened again Sep 2024
			print('getItem: object is destroyed')
##			return None
		item = index.internalPointer()  # type: qgrid.TreeItem
		if item is None:
			return self.rootItem
		else:
			if item.__class__.__name__ not in ('TreeItem','RootItem','GroupItem','SubItemTest'):
				"""
				FUCK - got...
				2019-07-07: <class 'sqlalchemy.sql.annotation.AnnotatedSelect'>
				"""
				msg = ("item is %s (%s)" % (type(item), qshot.EXECUTABLE))
				if _DIE_ON_EXCEPTIONS:
					raise ModelFuckFail(msg)
				else:
					print(msg)
			return item

			# This happened again Sep 2024

	def rowCount(self, parent=QtCore.QModelIndex()):
		# type: (QModelIndex) -> int
		"""Returns the number of rows under the given parent."""

		if self.DESTROYED:
			# This happened again Sep 2024
			print('rowCount: object is destroyed')
##			return 0
		parentItem = self.getItem(parent, 'rowCount')
		return parentItem.childCount()

	def columnCount(self, parent=None):
		# type: (Optional[QModelIndex]) -> int
		"""Returns the number of columns."""

		if self.DESTROYED:
			print('rowCount: object is destroyed')
		return self.rootItem.columnCount()


class TreeModel(_TreeModelCore):
	def __init__(
			self,
			controller, # type: qgrid.Controller
			data,  # type: Any
			columns, # type: qgrid.ColumnList
			savedSettings = None, # qgrid.preferences.GridPreferences
			#groupConfig='',
			sortConfig='', # type: dict
			parent=None,  # type: Optional[QtCore.QObject]
			#caller = '',
			#objectName2018 = '',
			#secret = '',
			storeClass=None,  # type: Optional[Type[Any]]
			**swallow
		):
		if qsconfig.debug2.PYSIDE_CRASH:
			_KEEP_ALIVE_HACK.append(self)
		if swallow:
			qshot.RAISE_HELL('JULEBRUS PARTY %s' % swallow)
		self.DICT = self.__dict__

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

		# Primitive way of avoiding crashes: preserves indexes
		if _UGLY_OLD_GETITEM_METHOD:
			self.PREVIOUS_GOT_ITEMS2 = []  # type: list[Any]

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
		self.modelGroupBy2 = None  # type: Optional[list[dict[str, Any]]] # savedSettings.grouping2018
		self.modelSortConfig = sortConfig  # type: dict

		self.DATA = data  # type: Any
		self.COLUMNS = columns  # type: qgrid.ColumnList

		headers = self.COLUMNS.getColumnNames()  # type: list[str]
		if _UGLY_OLD_GETITEM_METHOD:
			self.PREVIOUS_GOT_ITEMS2 = []  # type: list[Any]
		self.rootItem = RootItem(headers, root=True) # move this down to store
		self.setupModelData(caller='Mod.__init__')

	def clear(self, secret=''):
		"""Clears all data from the model. Emits `layoutChanged`"""
		if not secret: qshot.RAISE_HELL('Model.clear')
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
		if self.rootItem._store:
			self.rootItem._store.clear()
		self._emitLayoutChanged()
	_modelClear = lambda slf, *x, **xx: slf.clear(secret='skdjkdj', *x, **xx)

	def setGrouping(self, grouping, caller='', secret=''):
		# type: (list[dict[str, Any]], str, str) -> None
		"""Sets the grouping configuration for the model."""
		if not secret: qshot.RAISE_HELL('Model.setGrouping')
		# clear all existing data from model before grouping (stupid)
		self._modelClear()
		self.modelGroupBy2 = grouping
##		if self.savedSettings.grouping() and grouping: assert self.savedSettings.grouping() == grouping
		self.setupModelData(caller+'Mod.setGrouping > ')
	_modelSetGrouping = lambda slf, *x, **xx: slf.setGrouping(secret='skdjkdj', *x, **xx)

	##@_timing.model_timing
	def setupModelData(self, caller):
		# type: (str) -> None
		"""Main method for initializes the model data."""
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
		# type: (str, Any) -> None
		self.modelSortConfig[key] = value

	def _checkThingsBeforeSort(self, numcol, order, _initial_sort):
		# type: (int, int, bool) -> bool
		if not self.store.mainStore:
			return False

		if _initial_sort and self._initial_sort_done:
			qshot.RAISE_HELL('Can only call model.sort() with _initial_sort=True once',
			                 _DIE_ON_RAISE_HELL, ModelFuckFail, True)
			return False

		if hasattr(self, 'setting_sortingEnabled'):
			# Somehow, self.sort() gets called when calling self.setSortingEnabled(True)
			return False

		if hasattr(self, 'settingModel'):
			return False

		if len(self.COLUMNS) <= numcol:
			# Prefs were probably saved by another Qshot version with larger number of columns
			##raise ModelFuckFail('Cannot sort by column %i; column count is %s'\
			##                % (numcol, len(self.COLUMNS)))
			return False
		return True

	_modelSort = lambda slf, *x, **xx: slf.sort(*x, **xx)
	def sort(self, numcol, order, _initial_sort=False, secret='', check=True):
		# type: (int, int, bool, str, bool) -> None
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

		is_summary_column = column['datatype'] in ('task', 'task2')  # type: bool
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
		"""
		>>> >>> locals()
		{'_initial_sort': True,
		 'check': True,
		 'column': <ActivityColumn('code') at 0x2283BDB74C>,
		 'is_summary_column': False,
		 'numcol': 13,
		 'order': PySide2.QtCore.Qt.SortOrder.DescendingOrder,
		 'secret': '',
		 'self': <qshot.qgrid2.model.TreeModel object at 0x000002283BDDB0C8>}

		 """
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
