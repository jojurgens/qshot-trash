from __future__ import print_function, absolute_import
from qshot.qsix import basestring
from qshot.qsix import range2

__all__ = ['GroupItem', 'RootItem', 'TreeItem', 'TreeModel']

import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as qsconfig
import qshot.core.support
#import qshot.qt.tank.debug as qtdb
from qshot import loggers
from . import config as qgrid_config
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
	pass

_DIE_ON_EXCEPTIONS = qshot.USERNAME=='jo.jurgens'
_DIE_ON_RAISE_HELL = qshot.USERNAME=='jo.jurgens'
if CRASHY.trackItems:
	_ALL_FUCKING_ITEMS = []

def _cast(cls, obj):
	# type: (...) -> TreeItem
	return obj


if qshot._NAVIGATION_HELPER:
	# This class, as well as RootItem and GroupItem, is inited by...
	qgrid.model.TreeModel.__init__
	qgrid.store.RowStore.createItems
	# Called by TreeModel._initModel() when creating RootItem
	#           GroupingStoreManager._doCreateGroupItem() when creating group rows
	#           RowStore.createItems() when creating normal boring rows

class TreeItem(object):
	_COUNT_CALLS = True

	def __init__(
		self,
			rowObject, # type: list
			parent=None, # type: RootItem | GroupItem | None # None if this is RootItem, or is that a lie?
			root=False, displayData=None, isGroupingRow=False,
			caller=''
		):
		if parent:
			qshot.RAISE_HELL('this has daddy issues')
		self.parentItem = parent
		# rowObject is passed here as a dict, and stored on multiple attributes,
		# but then at some point it's turned into RowData. Huh, da fok?
		self.sourceData = rowObject # type: dict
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
			index2017 = None, # type: qt.QModelIndex | None
			caller = ''
		):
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
	def trChildItems(self):
		# Only accessed by this and GroupingStoreManager
		##if self._COUNT_CALLS: self._countCalls('trChildItems')
		if hasattr(self, 'subChildren'):
			return self.subChildren # type: list[TreeItem] # type: ignore
		if self._store:
			return self._store.items
		return []

	def trAppendChild(self, item):
		# Only accessed by this and GroupingStoreManager
		##if self._COUNT_CALLS: self._countCalls('trAppendChild')
		self.trChildItems.append(item)

	def trSetStore(self, store):
		# Only accessed by Model and GroupingStoreManager
		self._store = store
		for item in store.items:
			item.parentItem = self
	"""
	def store(self):
		# Not used?
		return self._store
	# 2016
	def setData(self, column, value): # NOt used?
		##if self._COUNT_CALLS: self._countCalls('trSetData')
		if column < 0 or column >= len(self.itemData):
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail('column < 0 or column >= len(self.itemData)')
			else:
				print("ModelFuckFail: column < 0 or column >= len(self.itemData")

		self.itemData[column] = value
		return True # does original Qt method do this?
	"""

	def trColumnConfig(self, key=None, caller=''):
		##if self._COUNT_CALLS: self._countCalls('trColumnConfig')
		if self.isGroupingRow:
			return None
		return self.DATA.columns.get(key)

	"""
	# 2016
	def _data(self, colNum):
		qshot.RAISE_HELL('Hey, im getting called')
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# is this ever reached?
			if not qgrid_config.MODELTEST:
				print('TreeItem.data() got colNum %i - should only get 0?' % colNum)
			return None
		return self.itemData[colNum]"""

	##@_timing.model_timing
	def trChild(self, row):
		# Used by GridLoader._selectRowsAfterLoad
		##if self._COUNT_CALLS: self._countCalls('trChild')
		assert isinstance(row, int), 'Argument must be int'
		if row < 0: # ModelTest
			# Return empty index when called with negative numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			qshot.RAISE_HELL('Negative number')
			return QtCore.QModelIndex()

		if row >= len(self.trChildItems):
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail('row >= len(self.trChildItems)')
			else:
				print("ModelFuckFail: row >= len(self.trChildItems)")
				return QtCore.QModelIndex()
		return self.trChildItems[row]
	child = trChild

	##def lastChild(self): # 2016
	##	return self.child(self.trChildCount()-1)

	def trChildCount(self):
		# used once by model and once by view
		##if self._COUNT_CALLS: self._countCalls('trChildCount')
		return len(self.trChildItems)

	def trChildNumber(self):
		"""
		Returns the index number of current item (``self``) in parent item's list of children.

		There's a big bad bug here with GroupItems
		"""
		# Used once by model
		##if self._COUNT_CALLS: self._countCalls('trChildNumber')
		if self.parentItem != None:
			try:
				return self.parentItem.trChildItems.index(self)
			except ValueError as err:
				# --------------------------------------------------------------
				##if qshot.DEV:
				##	try:
				##		self.parentItem.trChildItems.index(self)
				##	except:
				##		pass
				if qgrid_config.PRINT_MODEL_ERRORS:
					print("""
# model.trChildNumber() # BUG 3873874
#     parent: %s, parent.children: %s, self: %s
#     %s""" % (self.parentItem, self.parentItem.trChildItems, self, err))
				return 0

	def trColumnCount(self):
		# Used once by model
		##if self._COUNT_CALLS: self._countCalls('trColumnCount')
		return len(self.itemData)

	def trParent(self):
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

	def trSetParent(self, item):
		# Used by store
		##if self._COUNT_CALLS: self._countCalls('trSetParent')
		if not item:
			qshot.RAISE_HELL('item')
		self.parentItem = item
	"""
	def removeChildren(self, position, _COUNTDATA):
		if position < 0 or position + _COUNTDATA > len(self.trChildItems):
			return False
		for row in range2(_COUNTDATA):
			self.trChildItems.pop(position)
		return True
	"""
	_COUNTDATA = {}
	def _countCalls(self, name):
		if self._COUNT_CALLS:
			name = name[2].lower() + name[3:]
			if name not in self._COUNTDATA:
				self._COUNTDATA[name] = 0
			self._COUNTDATA[name] += 1
			if self._COUNTDATA[name] % 1000 == 0:
				print('TreeItem.%s: %i' % (name, self._COUNTDATA[name]))



class RootItem(TreeItem):
	def __init__(self, *args, **kwargs):
		super(RootItem, self).__init__(*args, **kwargs)
		if not REFACTOR_2024.deprecate_item_ROOT_attribute:
			self.ROOT = True
		if not REFACTOR_2024.deprecate_ID_attribute:
			self.ID = 'root'

	def childRows(self):
		"""Returns all rows (not child groups) under this group. """
		# used once by deadjob_model

		rowList = []
		def recurseChildren(group, rowList=None):
			children = group.childItems
			if isinstance(children[0], GroupItem):
				for childGroup in children:
					recurseChildren(childGroup, rowList)
			else:
				for treeItem in children:
					rowList.append(treeItem)
			return rowList
		return recurseChildren(self, rowList)


class GroupItem(RootItem):
	def __init__(
		self,
		rowObject, # type: dict | qgrid.GroupingRow
		grItem_groupLevel, # type: int
		grItem_groupSortValue, # type: str
		grItem_groupDefinition, # type: GroupDefinition
		grItem_groupKey, # type: str
		caller=''
		):
		from .data import GroupingRow
		if not isinstance(rowObject, GroupingRow):
			qshot.RAISE_HELL('GroupingRow')
		self.grItem_groupLevel      = grItem_groupLevel
		self.grItem_groupDefinition = grItem_groupDefinition
		self.grItem_groupSortValue  = grItem_groupSortValue
		self.grItem_groupKey        = grItem_groupKey
		super(GroupItem, self).__init__(rowObject, isGroupingRow=True)
		if not REFACTOR_2024.deprecate_item_ROOT_attribute:
			self.ROOT = False

	def __repr__(self):
		return ("<GroupItem '%s' at %s>'"
		        % (self.grItem_groupKey, hex(id(self)).upper().replace('X', 'x')))

	def childRows(self):
		"""Returns all rows (not child groups) under this group. """
		# used once by deadjob_model
		rowList = []
		def recurseChildren(group, rowList=None):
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
		if REFACTOR_2024.use_item_getRowData:
			colConfigX2, rowDataX2, cellDataX2 = item.rowInfo(index2017=index, caller='_getRowDataStupidDebug')
			assert colConfigX is colConfigX2
			assert rowDataX is rowDataX2
			assert cellDataX == cellDataX2 # not assert is!

	def setData(self, index, newValue, role):
		self._log.debug('')

		if qgrid_config.MODELTEST:
			return
		if self.DESTROYED:
			qshot.RAISE_HELL('object is destroyed')

		item = index.internalPointer()  # type: qgrid.TreeItem
		if not item.__dict__:
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail("Item dict is empty") # 2023-05-30 85712a5320786902817b3674e9827ec1dc2e980e

		if item.isGroupingRow:
			if _DIE_ON_EXCEPTIONS:
				raise ModelFuckFail("Can't set data on group rows")
			else:
				print("ModelFuckFail - Can't set data on group rows")
				return

		rowObjectX = item.rowObject
		rowDataX = rowObjectX._rowSourceData18
		colConfigX = self.COLUMNS.get(index.column())

		if qshot._RUNNING_QCLOCK:
			if 'qr_days' in rowDataX:
				self._log.debug('Hours edited')
				if not newValue:
					newValue = 0

				currentValue = rowDataX.qr_days[colConfigX.code].tw_hours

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
			parentItem = parent.internalPointer()
			if not parentItem:
				parentItem = self.rootItem
		else:
			parentItem = self.rootItem
		#-----------------------------------------------------------------------

		childItem = None
		# The following duplicates the functionaliy of TreeItem.child
		# This is to avoid thousands of calls to parentItem.child(row)
		if parentItem.trChildItems:
			parentChildCount = len(parentItem.trChildItems)
			#if not qgrid_config.MODELTEST \
			#	   and qgrid_config.PRINT_MODEL_ERRORS:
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

			childItem = parentItem.trChildItems[row]

		if childItem:
			index = self.createIndex(row, colNum, childItem)
			return index
		else:
			return QtCore.QModelIndex()

	def parent(self, index, caller=''):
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

		parentItem = childItem.trParent()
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
				parentItem = childItem.trParent()
				print('ModelFail - '+msg)
			return QtCore.QModelIndex()
		return self.createIndex(parentItem.trChildNumber(), 0, parentItem)

	def getItem(self, index, caller=''):
		# type: (QtCore.QModelIndex, str) -> TreeItem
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
		if self.DESTROYED:
			# This happened again Sep 2024
			print('rowCount: object is destroyed')
##			return 0
		parentItem = self.getItem(parent, 'rowCount')
		return parentItem.trChildCount()

	def columnCount(self, parent=None):
		if self.DESTROYED:
			print('rowCount: object is destroyed')
		return self.rootItem.trColumnCount()


class TreeModel(_TreeModelCore):
	def __init__(self,
		         controller, # type: qgrid.Controller
		         data,
		         columns, # type: qgrid.ColumnList
		         savedSettings = None, # qgrid.preferences.GridPreferences
		         #groupConfig='',
		         sortConfig='', # type: dict
		         parent=None,
		         #caller = '',
		         #objectName2018 = '',
		         #secret = '',
		         storeClass = None,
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
			self.PREVIOUS_GOT_ITEMS2 = []

		self._log.nag('')
		super(TreeModel, self).__init__(parent)

		#self.modelSortTaskBy = sortTasks
		self.DICT = self.__dict__
		self._initial_sort_done = False
		self._running_modelTest = False
		self.savedSettings = savedSettings
		self._controller = controller
		self._storeClass = storeClass

		# We ought to be able to set grouping right here during init, but Qgrid
		# just loads nothing then. Refactor next year (2023)
		self.modelGroupBy2 = None # savedSettings.grouping2018
		self.modelSortConfig = sortConfig

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		if _UGLY_OLD_GETITEM_METHOD:
			self.PREVIOUS_GOT_ITEMS2 = []
		self.rootItem = RootItem(headers, root=True) # move this down to store
		self.setupModelData(caller='Mod.__init__')

	def clear(self, secret=''):
		if not secret: qshot.RAISE_HELL('Model.clear')
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
		if self.rootItem._store:
			self.rootItem._store._rowStoreClear()
		self._emitLayoutChanged()
	_modelClear = lambda slf, *x, **xx: slf.clear(secret='skdjkdj', *x, **xx)

	def setGrouping(self, grouping, caller='', secret=''):
		if not secret: qshot.RAISE_HELL('Model.setGrouping')
		# clear all existing data from model before grouping (stupid)
		self._modelClear()
		self.modelGroupBy2 = grouping
##		if self.savedSettings.grouping() and grouping: assert self.savedSettings.grouping() == grouping
		self.setupModelData(caller+'Mod.setGrouping > ')
	_modelSetGrouping = lambda slf, *x, **xx: slf.setGrouping(secret='skdjkdj', *x, **xx)

	##@_timing.model_timing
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
			self.rootItem.trSetStore(self.store)
		else:
			if self._storeClass:
				cls = self._storeClass
			else:
				cls = store2.GroupingStoreManager
			_LOADLOG.nag('Model - Create GroupingStoreManager (%s)' % cls)

			self.store = cls(self.DATA, self.rootItem,
							 self.modelGroupBy2, self.COLUMNS,
							 self.savedSettings)
			isinstance(self.store, store2.GroupingStoreManager)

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

		"""
		if len(self.COLUMNS) <= numcol:
			# Prefs were probably saved by another Qshot version with larger number of columns
			raise ModelFuckFail('Cannot sort by column %i; column _COUNTDATA is %s'\
			                % (numcol, len(self.COLUMNS)))
		"""
		is_summary_column = column['datatype'] in('task','task2')
		if CRASHY.separateFlatAndGroupStore and not self.modelGroupBy2:
			##self.store.noGroupStoreSort(self.rootItem, numcol, order, is_summary_column,
			self.store._rowStoreSort(self.rootItem, numcol, order, is_summary_column,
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
