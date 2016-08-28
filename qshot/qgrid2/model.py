__all__ = ['GroupItem', 'RootItem', 'TreeItem', 'TreeModel']

"""
The ``secret`` argument is just a hack that helps us quickly search for
occurrences of a method call, and to make sure we don't have calls coming from
places we don't know ahbout"""

import time
import datetime as dt
import warnings

from _import_modules import *
import _import_modules as QGRID_CONFIG
import qshot
import qshot.config as qsconfig
import qshot.configg.gui as guiConfig
import qshot.config_tasks as config_tasks
from qshot.lib.helpers import str_plural
from qshot.lib.dicts import sdict

import qshot.loggers
import qshot.qt.tank.debug as qtdb

import config as qgrid_config
import data as qgrid_data

DEFAULT_COLNUM = 1
CACHE_ITEMS = True
SIGNALS = True
OLD_GROUPING = False
FASTGRID = True
FASTGRID_WINS = True
if qshot._PYSIDE_CRASH:
	_____________________KEEP_ALIVE__XxX__FUCK_YOU___________ = []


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
	             isGroupingRow=False, secret=''):
		if secret!='93jdk':
			raise Exception('secret')
		self.parentItem = parent
		self.itemData = rowObject
		self.DATA = displayData
		self.rowObject = rowObject
		isinstance(self.rowObject, qgrid_data.Row)
		self.isGroupingRow = isGroupingRow

		if qshot.STORE_REFACTOR:
			self._store = None
		else:
			self.childItems = []


	if qshot.STORE_REFACTOR:
		@property
		def childItems(self):
			if self._store:
				return self._store.items
			return []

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


	def getRowCellValue(self, key, eager=False):
		"""
		Gets the value for the current column. This is usually the same as the
		original source data. It is *not* necessarily the same as ``value_display``
		(the value that is shown in the gui) or ``value_sort``.
		"""
		return self.rowObject.rowGetCellValue(key, eager=eager)


	def getRowCell(self, key, eager=False, caller=''):
		"""
		Gets the cell from the Row instance. This automatically replaces
		PlaceHolder cells with real cells.
		"""
		return self.rowObject.rowGetCell(key, eager=eager, caller=caller+'TreeItem.getRowCell>')


	def sourceData(self):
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
		Returns the index number of ``self`` in parent item's list of children"""
		if self.parentItem != None:
			if 0:#FASTGRID:
				return self.parentItem.childItems.index(self)
			else:
				parentChildren = self.parentItem.childItems
				if parentChildren:
					"""
					for  c in parentChildren:
						print c.groupKey
						print 'self:',self.groupKey"""
					return parentChildren.index(self)
		return 0


	def columnCount(self): # qt unchanged
		return len(self.itemData)

	if not qshot.STORE_REFACTOR:
		# 2016 - FastGrid branch has insertChildren method here
		def insertItem(self, item, parent=None, position=None):
			# 2016-01-02 - we DONT use standard TreeItem.insertChildren method
			if position is None:
				position = parent.childCount()
			if position < 0 or position > len(self.childItems):
				return False

			self.childItems.insert(position, item)
			if parent:
				item.parentItem = parent
			return item


	def appendChild(self, item):
		if not item:
			item
		self.childItems.append(item)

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
	def __init__(self, *args, **kwargs):
		self.groupLevel = kwargs.pop('groupLevel')
		super(GroupItem, self).__init__(*args, **kwargs)
		self.ROOT = False


class _TreeModelCore(QtCore.QAbstractItemModel):

	__logname = 'qgrid.TreeModel'
	__debug   = qshot.loggers.register_logger(__logname).debug

	DATA_EDITED = QtCore.pyqtSignal(object, object, object, int)
	DATA_SORTED = QtCore.pyqtSignal(int, int, str) # does nothing

	beforeSort = QtCore.pyqtSignal(int, int, bool)
	afterSort = QtCore.pyqtSignal(int, int, bool)

	# most data() functionality removed in grouping branch
	#@_timing2
	def data(self, index, role):
		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.ToolTipRole,
				        Qt.DecorationRole):
			return None

		if FASTGRID:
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

		if FASTGRID:
			dark = self.dark
			#-----------------------------------------------------------------------
			# avoid thousands of calls to self.getItem
##-			item = self.getItem(index) # qt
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

			cell = item.getRowCell(index.column(), eager=True, caller='Model.data>')
		else:
			# fastgrid - is this ever reached?
			cell = index.internalPointer().cell(colNum)

		if not cell:
			# fastgrid - is this ever reached?
			if role == Qt.DisplayRole:
				return 'fuck whaaaaaat'
			if role == Qt.EditRole:
				return 'fuck whaaaaaat'
			return None


		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			if qgrid_config.MODELTEST:
				if isinstance(cell, basestring):
					return cell
			return cell.value_display

		elif role == Qt.EditRole:
			# The data to show when editing the field
			return cell.get('value_edit', cell.get('value'))

		elif role == Qt.ToolTipRole:
##-			# tooltip - this is done in too many ways
##-			if guiConfig.fancy_tooltip2:
##-				self.areaTip.showItemTip(self.VIEW, index)
##-			elif guiConfig.fancy_tooltip2:
##-			if cell['_columnConfig']['showTooltip']:
##-				return cell['tooltip']
			if cell['tooltip']:
				return cell['tooltip']
			else:
				return ''
		return None


	def setData(self, index, newValue, role):
		self.__debug('')

		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 1'
		# fastgrid removed
		"""
##-		if role == Qt.FontRole: # why? probably bullshit
##-			font = QtGui.QFont()
##-			font.setPointSize(26)
##-			font.setBold(True)
##-			return font"""

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index, 'setData') # TreeItem
		cell = treeItem.getRowCell(index)
		#cellData = self.getItem(index).itemData[index.column()]
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 2'

		valid, newValue, message = cell.validate(newValue)
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 3'
		if not valid:
			QtGui.QMessageBox.warning(self.controller.VIEW, 'Validation Error',
			                          message, QtGui.QMessageBox.Ok)
			return
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 4'

		if cell.value_edit == newValue:
			return False
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 5'

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by someone...?
		self.__debug('emit DATA_EDITED')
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
			return self.COLUMNS._columns_[section]['tooltip']

	def __THA_SHIT(): pass

	#@_timing2
	def index(self, row, colNum, parent=QtCore.QModelIndex()):
		if parent.isValid() and parent.column() != 0:
			raise exception('invalid 1') #return QtCore.QModelIndex()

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
		if FASTGRID:
			# The following duplicates the functionaliy of self.getItem(parent)
			# This is to avoid thousands of calls to Model.getItem
			if parent.isValid():
				parentItem = parent.internalPointer()
				if not parentItem:
					parentItem = self.rootItem
			else:
				parentItem = self.rootItem
		else:
			parentItem = self.getItem(parent, 'index')
		#-----------------------------------------------------------------------

		childItem = None
		if FASTGRID:
			#-----------------------------------------------------------------------
			# The following duplicates the functionaliy of TreeItem.child
			# This is to avoid thousands of calls to parentItem.child(row)
			if parentItem.childItems:
				if row >= len(parentItem.childItems):  # ModelTest
					if not qgrid_config.MODELTEST:
						print 'Called Model.index() with too high row number (%i/%i)' \
						      % (row, len(parentItem.childItems))
					return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint

				childItem = parentItem.childItems[row]
		else:
			childItem = parentItem.child(row)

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

		if not isinstance(childItem, TreeItem):
			raise Exception('fuck fuck fuck')
			return QtCore.QModelIndex()

		parentItem = childItem.parent()
		if qshot.STORE_REFACTOR and not parentItem:
			parentItem # store refactor
		if parentItem == self.rootItem:
			# make sure that a top level index has a parent that is an invalid
			# QModelIndex (or did I mean *valid*?)
			return QtCore.QModelIndex()

		if not parentItem:
			if qsconfig.debugging.printInvalidParentItem and not qgrid_config.MODELTEST:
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
			refcount = sys.getrefcount(item)
			if not isinstance(item, TreeItem):
				print 'eerror: getItem',index.row(),index.column()
				item = index.internalPointer()
##-			if isinstance(item, GroupItem):
##-				FUCKPRINT('%i refs - %i: getItem 3 - got Group item - key: %s' % (refcount, ii['getItem'], item.groupKey))
##-			elif isinstance(item, TreeItem):
##-				FUCKPRINT('%i refs - %i: getItem 3 - got Tree item: %s' % (refcount, ii['getItem'], item.itemData[index.column()]))
##-			else:
##-				FUCKPRINT('%i refs - %i: getItem 3 - got Root item' % refcount, ii['getItem'], )

			if CACHE_ITEMS and item not in self.PREVIOUS_GOT_ITEMS2:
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
	__debug   = qshot.loggers.register_logger(__logname).debug

	def __init__(self,
		         controller,
		         data,
		         columns,
		         groupConfig='',
		         sortConfig='',
	             GROUPING_2015 = None,
		         modelGroupByFORFUCKSSAKE = '',
		         parent=None,
		         darkScheme = False,
	             caller = '',
	             objectName = ''):
		if qshot._PYSIDE_CRASH:
			_____________________KEEP_ALIVE__XxX__FUCK_YOU___________.append(self)

		# Primitive way of avoiding crashes: preserves indexes
		self.PREVIOUS_GOT_ITEMS2 = []

		self.__debug('')
		super(TreeModel, self).__init__(parent)

		#self.modelSortTaskBy = sortTasks
		self.DICT = self.__dict__
		self._initial_sort_done = False
		self._running_modelTest = False
		self.GROUPING_2015 = GROUPING_2015
		self.ORIG_ROWS_NO_GROUP = None

		self.setObjectName(objectName+'-Model' or str(self))
		qtdb.monitor_qobject_lifetime(self, self.objectName())

		self.modelGroupBy2 = modelGroupByFORFUCKSSAKE
		self.modelSortConfig = sortConfig
		self.dark = darkScheme
		caller += 'Mod.__init__ > '

		self._initModel(columns, data, caller)


	def _initModel(self, columns, data, caller=''):
		'''Rebuilds the model (self.rootItem and its children) when grouping changes
		and buncha other stuff'''
		self.__debug('')
		caller += 'Mod._initModel > '
# self rows deprecated 9383983
##-		self.rows = sdict()

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		self.PREVIOUS_GOT_ITEMS2 = []
		self.rootItem = RootItem(headers, root=True, secret='93jdk') # move down to store
		self.setupModelData(caller)


	def clear(self, emitLayoutChanged=True):
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
		if qshot.STORE_REFACTOR:
			if self.rootItem._store:
				self.rootItem._store.clear()
		else:
			self.rootItem.childItems = []

		if emitLayoutChanged and SIGNALS:
			self.layoutChanged.emit()


	def setGrouping(self, grouping, caller=''):
		caller += 'Mod.setGrouping > '
		# clear all existing data from model before grouping (stupid)
		self.clear(emitLayoutChanged=False)

		self.modelGroupBy2 = grouping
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
		if qshot.STORE_REFACTOR:
			import store2 as store
		else:
			import store

		reload(store)
		self.store = store.GroupingStore(self.DATA, self.rootItem,
	                                     self.modelGroupBy2, self.COLUMNS)

		if self.modelSortConfig:
			self.sort(numcol=self.modelSortConfig['num'],
			          order=self.modelSortConfig['direction'],
			          _initial_sort=True)

		if self.modelGroupBy2:
			try:
				# this sorts the groups themselves, not the rows.
				groupChildrenSorted = {}
				childItems = sorted(self.rootItem.childItems, key=lambda x:x.groupSortValue)
				self.rootItem.childItems = childItems
##-				for x in self.rootItem.childItems:
##-					print x.groupSortValue, x.itemData[0]['value']
			except:
				print 'skjdkjdksdjskdj SORT FAIL'



	def setSortConfig(self, key, value):
		self.modelSortConfig[key] = value


	def sort(self, numcol, order=None, _initial_sort=False):
		if numcol != self.modelSortConfig['num']:
			warnings.warn("numcol != self.modelSortConfig['num']")
		if order != self.modelSortConfig['direction']:
			warnings.warn("numcol != self.modelSortConfig['direction']")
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
			raise Exception('Cannot sort by column %i; column count is %s' % (numcol, len(self.COLUMNS)))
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
		self.store.sort(self.rootItem, numcol, order, is_summary_column,
		                sortConfigRefactoring=self.modelSortConfig)

		if not _initial_sort:
			# saves grid selection etc
			self.emit(QtCore.SIGNAL("dataChanged()")) # probably not working; takes index, index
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


	def getIndexes(self, colNum=DEFAULT_COLNUM):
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


##def _demo(standalone=False):
##	if not standalone:
##		qapp = QtGui.QApplication([])
##	#import qshot.configg.gui
##	#qshot.configg.gui.SCHEME = 'light'
##	from controller import Controller
##	from qshot.gui.datatypes.thumbnail import FilmStripColumn
##	ty,co,sta,nm,ar,ste,et = 'type', 'code', 'status', 'name', 'artist', 'step', 'entity_type'
##	DATA = [
##	    {ty: 'Set',  co: 'Kitchen',       ar: 'Bobby',  sta: 'Final',      ste: 'Design'},
##	    {ty: 'set',  co: 'bedroom',       ar: 'billy',  sta: 'final',      ste: 'fitte'},
##	    {ty: 'Set',  co: 'Office',        ar: 'Billy',  sta: 'Final',      ste: 'Fitte'},
##	    {ty: 'Set',  co: 'PoliceStation', ar: 'Billy',  sta: 'Final',      ste: 'Fitte'},
##	    {ty: 'Set',  co: 'Street',        ar: 'Bobby',  sta: 'InProgress', ste: 'Model'},
##	    {ty: 'Set',  co: 'FireStation',   ar: 'Bobby',  sta: 'InProgress', ste: 'Model'},
##	    {ty: 'set',  co: 'city',          ar: 'billy',  sta: 'Final',      ste: 'Rig'},
##	    {ty: 'Set',  co: 'House',         ar: 'Billy',  sta: 'approved',   ste: ''},
##	    {ty: 'Set',  co: 'CarPark',       ar: 'Bobby',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Bunny',         ar: 'Bobby',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Dog',           ar: 'Bobby',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Horse',         ar: 'Billy',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Flamingo',      ar: 'Billy',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Crow',          ar: 'Billy',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Cat',           ar: 'Billy',  sta: 'Final'   ,   ste: ''},
##	    {ty: 'Char', co: 'Owl',           ar: 'Billy',  sta: 'Final'   ,   ste: ''},
##	    {ty: 'Char', co: 'Bird',          ar: 'Billy',  sta: 'Final'   ,   ste: ''}
##	]
##	for i, row in enumerate(DATA):
##		#row['SORT_FIELD'] = i
##		row['id'] = i
##		row['entity_type'] = 'Drit'
##		row['thumbnail'] = ''
##
##
##	grid = Controller(None,
##		              lazy = False,
##		              name = 'gs2gsdhw',
##	                  #grouping_NEW_CONFIG = 'a',
##		              app_id_REFACTOR_2015 = ['gsgsdhw', 'gs2gsdhw'],
##		              columnConfig = [{'code': ' ',  'nicename':'...'},
##	                                  FilmStripColumn(width=20),
##	                                  {'code': 'id', 'nicename':'ID', 'psrivate':True},
##	                                  {'code': ty,   'nicename':'Type'},
##	                                  {'code': et,   'nicename':'Entity Type'},
##	                                  {'code': co,   'nicename':'Name'},
##	                                  {'code': sta,  'nicename':'Status'},
##	                                  {'code': ar,   'nicename':'Artist'},
##	                                  {'code': ste,  'nicename':'Step'}])
##	grid.load(DATA)
##	#grid.setViewLayout('cardView')
##	grid.VIEW.closeEvent = lambda x: grid.settingsSave()
##
##	dialog = QtGui.QDialog(None)
##	l = QtGui.QVBoxLayout(dialog)
##	dialog.setLayout(l)
##
##	butt = QtGui.QPushButton('Reload')
##	butt.clicked.connect(lambda: grid.load(DATA))
##
##	import _ModelTest as m
##	# ModelTest doesnt work w grouping
##	m.ModelTest(grid.model())
##
##	l.addLayout(grid.mainLayout)
##	l.addWidget(butt)
##
##	import qshot.qt.darkscheme
##	qshot.qt.darkscheme.applyScheme(grid.gridView)
##
##
##	dialog.move(1000,100)
##	dialog.resize(700,600)
##	dialog.show()
##	if not standalone:
##		qapp.exec_()
##
##	"""
##
##	grid.VIEW.closeEvent = lambda x: grid.settingsSave()
##
##	widget = QtGui.QWidget(None)
##	lay = QtGui.QVBoxLayout(widget)
##	lay.addWidget(grid.gridView)
##
##	butt = QtGui.QPushButton('Add Shit')
##	lay.addWidget(butt)
##	import scratch
##
##	def injectRow(*x):
##		reload(scratch)
##		scratch.injectRow(grid)
##	butt.clicked.connect(injectRow)
##
##	import qshot.qt.darkscheme
##	qshot.qt.darkscheme.applyScheme(widget)
##	widget.resize(400, 600)
##	widget.show()
##	"""
##
##if __name__=='__main__':
##	_demo()


def _demo(standalone=False):
	dtm = dt.datetime
	if not standalone:
		qapp = QtGui.QApplication([])
	#import qshot.configg.gui
	#qshot.configg.gui.SCHEME = 'light'
	from controller import Controller
	from qshot.gui.datatypes.thumbnail import ImageColumn

	x = None
	DATA = [
	    {'group': 'a',  'number':  1,    'date': dtm(2001,1,1), 'text': 'e'},
	    {'group': 'a',  'number':  5,    'date': dtm(2012,2,2), 'text': 'b'},
	    {'group': 'a',  'number':  1,    'date': dtm(2013,3,3), 'text': 'f'},
	    {'group': 'a',  'number':  7,    'date': dtm(2001,1,1), 'text': 'j'},
	    {'group': 'b',  'number':  2,    'date': dtm(2012,2,2), 'text': 'g'},
	    {'group': 'b',  'number':  8,    'date': dtm(2013,3,3), 'text': 'q'},
	    {'group': 'b',  'number':  8,    'date': dtm(2014,4,4), 'text': 'i'},
	    {'group': 'b',  'number':  4,    'date': dtm(2001,1,1), 'text': 'd'},
	    {'group': 'c',  'number':  3,    'date': dtm(2012,2,2), 'text': 'h'},
	    {'group': 'c',  'number':  9,    'date': dtm(2013,3,3), 'text': 'c'},
	    {'group': None, 'number':  None, 'date': None,          'text': None},
	]
	for i, row in enumerate(DATA):
		row['thumbnail'] = r"C:\qvisten_pipeline\qshot-dev\icons\BigBuckBunny_640-1x1.png"
		row['id'] = i

	grid = Controller(None,
		              lazy = False,
		              name = 'gs2gsdhw',
	                  #grouping_NEW_CONFIG = 'a',
		              app_id_REFACTOR_2015 = ['gsgsdhw', 'gs2gsdhw'],
		              columnConfig = [{'code': ' ',  'nicename':'...','width':20},
	                                  ImageColumn(width=20),
	                                  {'code': 'id',     'nicename':'ID', 'width':30},
	                                  {'code': 'group',  'nicename':'Group', 'width':30},
	                                  {'code': 'number', 'nicename':'Number', 'width':30},
	                                  {'code': 'text',   'nicename':'Text'},
	                                  {'code': 'date',   'nicename':'Date'}])
	grid.load(DATA)
	#grid.setViewLayout('cardView')
	grid.VIEW.closeEvent = lambda x: grid.settingsSave()

	dialog = QtGui.QDialog(None)
	l = QtGui.QVBoxLayout(dialog)
	dialog.setLayout(l)

	butt = QtGui.QPushButton('Reload')
	butt.clicked.connect(lambda: grid.load(DATA))

##	import _ModelTest as m
##	# ModelTest doesnt work w grouping
##	m.ModelTest(grid.model())

	# Set grouping AFTER installing ModelTest
	#grid.setGroupingNEW('group')

	l.addLayout(grid.mainLayout)
	l.addWidget(butt)

	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(grid.gridView)


	dialog.move(1000,100)
	dialog.resize(700,600)
	dialog.show()
	if not standalone:
		qapp.exec_()

	"""

	grid.VIEW.closeEvent = lambda x: grid.settingsSave()

	widget = QtGui.QWidget(None)
	lay = QtGui.QVBoxLayout(widget)
	lay.addWidget(grid.gridView)

	butt = QtGui.QPushButton('Add Shit')
	lay.addWidget(butt)
	import scratch

	def injectRow(*x):
		reload(scratch)
		scratch.injectRow(grid)
	butt.clicked.connect(injectRow)

	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(widget)
	widget.resize(400, 600)
	widget.show()
	"""

if __name__=='__main__':
	_demo()