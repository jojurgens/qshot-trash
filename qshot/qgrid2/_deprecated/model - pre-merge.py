import time
import datetime as dt
from _import_modules import *
import _import_modules as QGRID_CONFIG
import qshot
import qshot.config as qsconfig
import qshot.qgrid.config as QGRID_CONFIG2
import qshot.configg.gui as guiConfig
import qshot.config_tasks as config_tasks
from qshot.lib.helpers import str_plural
from columns import *
from qshot.lib.dicts import sdict
import qshot.loggers
import qshot.qgrid.model_sort as model_sort
CACHE_ITEMS = True
SIGNALS = True
if qsconfig.FASTGRID:
	import qshot.qgrid.data

DEFAULT_COLNUM = 1

def _assertModelIndex(func):
	def wrapper(slef, index):
		if not isinstance(index, QtCore.QModelIndex):
			raise TypeError('Argument must be instance of QModelIndex')
		return func(slef, index)
	return wrapper

TIMING = {
    'count': 0,
    'data': [0,0],
    'flags': [0,0],
    'headerData': [0,0],
    'index1': [0,0],'index2': [0,0],'index3': [0,0],'index4': [0,0],'index5': [0,0],
    'index>parentItem': [0,0],
    'index>childItem': [0,0],
    'parent': [0,0],
    'getItem': [0,0],
    'rowCount': [0,0],
    'columnCount': [0,0],
    'index>createIndex': [0,0],
    'parent>createIndex': [0,0],

}
TIMING = None
ii = {'i': 0, 'getItem': 666}

def FUCKPRINT(text):
	if ii['i'] < 100:
		print ii['i'],text
		ii['i'] = ii['i']+1

if TIMING:
	def _timing(what, tm):
		def print_line(timing, count, what):
			print what.ljust(20, '.') + str(count).rjust(6),'/', round(timing, 4)

		if TIMING:
			TIMING['count'] += 1
			TIMING[what][0] += 1
			TIMING[what][1] += time.time()-tm

			if TIMING['count'] % 1000 == 0:
				TIMING['count'] = 0
				print '-'*80
				print 'TIMING:'
				prints = [(v[1],v[0],k) for k,v in TIMING.items() if k!='count' and v[1]]
				for timing, count, what in sorted(prints):
					print_line(timing, count, what)
				#print TIMING['index1'],TIMING['index2'],TIMING['index3'],TIMING['index5'],'\n'
		return time.time()


class TreeItem(object):
	def __init__(self, data=None, parent=None, root=False,
	             columnNames=None, isGroupingRow=False):
		self.childItems = []
		self.parentItem = parent
		self._asDict_ = {}
		if root:
			self.itemData = data
		else:
			self.itemData = []
			for num, key in enumerate(columnNames):# include hidden
				# Set data on the child that was just added
				# ie self.rootItems[0].childData = [Data, Data]
				# 2015: why are we doing this here?
				cellData = data.get(key) # qgrid.data.Row
				self.itemData.append(cellData)
##				self.setData(-666, cellData) # qgrid.data.Cell

		if not root:
			self._sourceData_ = None if isGroupingRow else cellData._rowSourceData
		else:
			self._sourceData_ = None
		self.isGroupingRow = isGroupingRow
		self.itemDataDict = data

		self.ROOT = False
		# self.value = '' # crash? let's just try to disable it
		if self.ROOT:
			self.value = 'ROOT'
			self.ID = 'root'


	def get(self, colname):
		'''Get the :class:`~qshot.qgrid.data.Cell` for given column name.'''
		print 'TreeItem.get() is deprecated; use TreeItem.getCell()'
		if self.isGroupingRow:
			return {}
		entry = [e for e in self.itemData if e._columnConfig.code == colname]
		return entry and entry[0] or {}

	def getCell(self, column):
		'''Get the :class:`~qshot.qgrid.data.Cell` for given column name.'''
		if isinstance(column, QtCore.QModelIndex):
			return self.itemData[column.column()]
##			column = self.COLUMNS.getColName(index.column())
		elif isinstance(column, int):
##			column = self.COLUMNS.getColName(column)
			return self.itemData[column]

		# hmmm - bug 2014-10-29
		# what exactly should we do when this is called on a groupingRow?
		# it fails anyway, so whatever
		entry = [e for e in self.itemData \
		        if not e['isGroupingRow'] and e._columnConfig.code == column]
		return entry and entry[0] or {}


	def getValue(self, key):
		return self.get(key).get('value')

	def getDisplayValue(self, key, default=qshot.NO_VALUE):
		'''Get the text that is displayed in the gui.'''
		if key not in self.toDict():
			if default != qshot.NO_VALUE:
				return default
			else:
				raise KeyError('Model.getDisplayValue(%s)' % key)
		return self.get(key).get('value_display')

	def getSortValue(self, key, default=qshot.NO_VALUE):
		'''Get the text that is used when sorting the column.'''
		if key not in self.toDict():
			# just in case requested sort key doesnt actually exist on item
			if default != qshot.NO_VALUE:
				return default
			else:
				raise KeyError('Model.getSortValue(%s)' % key)
		cell = self.getCell(key)
		return cell.get('value_sort', cell.value) or cell.value

	def cell(self, what):
		if isinstance(what, QtCore.QModelIndex):
			return what.internalPointer().itemData[what.column()]
		elif isinstance(what, int):
			return self.itemData[what]
		elif isinstance(what, basestring):
			return self.toDict()[what]
		else:
			raise TypeError('Argument must be QModelIndex, column number or column code')

	def columnConfig(self, what):
		if self.isGroupingRow:
			return None
		return self.cell(what)._columnConfig

	def value(self, modelIndex):
		#raise Exception('deprecated?')
		return self.itemData[modelIndex.column()].value

	def toDict(self): # not touched
		'''Returns dict of cells keyed by column name'''
		return dict([(cell._column['name'],cell) for cell in self.itemData])

	def sourceData(self):
		return self.itemData[0]._rowSourceData

	def sourceData_JUST_ONE(self): # make sure everyone calls this BEFORE deciding on name of method
		return self.itemData[0]._rowSourceData

	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------

	def data(self, colNum): # qt unchanged
		# self.log3(loc=locals())
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# is this ever reached?
			if not QGRID_CONFIG2.MODELTEST:
				print 'TreeItem.data() got colNum',colNum
			return None
		return self.itemData[colNum]

	def child(self, row): # qt unchanged
		assert isinstance(row, int), 'Argument must be int'
		if row < 0: # ModelTest
			# Return empty index when called with negative numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			return QtCore.QModelIndex()
		if row >= len(self.childItems):
			return	None
		return self.childItems[row]

	def lastChild(self):
		return self.child(self.childCount()-1)

	def childCount(self):
		return len(self.childItems)

	def childNumber(self):
		"""Returns the index number of ``self`` in parent item's list of children"""
		#self.__debug('')
		if self.parentItem != None:
			parentChildren = self.parentItem.childItems
			if parentChildren:
				"""for  c in parentChildren:
    print c.groupKey
print 'self:',self.groupKey"""
				return parentChildren.index(self)

		return 0

	def columnCount(self):
		return len(self.itemData)

	def insertChildren(self, item, parent=None, position=None):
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

	def setParent(self, item):
		if not item:
			item
		self.parentItem = item

	def parent(self):
		return self.parentItem

	def setData(self, column, value):
		if column < 0 or column >= len(self.itemData):
			return False

		self.itemData[column] = value
		if isinstance(value, dict):
			value

		# grouping trouble #4934
		if value['isGroupingRow']:
			self._sourceData_ = None
		else:
			self._sourceData_ = value._rowSourceData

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
		self.value = self.itemData[0]['value']
		self._GROUP = self.value
		self.ROOT = False
		self.ID = 'group "%s"' % self.value


class TreeModelCore(QtCore.QAbstractItemModel):

	__logname = 'qgrid.TreeModel'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	DATA_EDITED = QtCore.pyqtSignal(object, object, object, int)
	DATA_SORTED = QtCore.pyqtSignal(int, int, str) # does nothing

	beforeSort = QtCore.pyqtSignal(int, int, bool)
	afterSort = QtCore.pyqtSignal(int, int, bool)

	def data(self, index, role):
		'''Returns the data for the given ``role`` (*Qt.DisplayRole*) for the grid
		``Cell`` referred to by the ``index`` (*QModelIndex*).

		This only implements ``Qt.DisplayRole`` and ``Qt.EditRole``. All other
		functionality (colors, fonts, aligment, etc) that is usually handled by
		this method are implemented in the delegates.
		'''
		# FUCKPRINT('data %i'%role)
		colNum = index.column()
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# Is this ever reached?
			if not QGRID_CONFIG2.MODELTEST:
				print 'TreeItem.data() got colNum',colNum
			return None

		if not index.isValid():
			return None

		data = index.internalPointer().data(colNum)
		if qsconfig.FASTGRID and isinstance(data, qshot.qgrid.data.PlaceHolderCell):
			data = item.replacePlaceHolderCell(index.row(), index.column())


		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			if QGRID_CONFIG2.MODELTEST:
				if isinstance(data, basestring):
					return data
			return data['value_display']

		elif role == Qt.EditRole:
			# The data to show when editing the field
			return data.get('value_edit', data.get('value'))

		elif role == Qt.ToolTipRole:
##			# tooltip - this is done in too many ways
##			if guiConfig.fancy_tooltip2:
##				self.areaTip.showItemTip(self.VIEW, index)
##			elif guiConfig.fancy_tooltip2:
##			if data['_columnConfig']['showTooltip']:
##				return data['tooltip']
			if data['tooltip']:
				return data['tooltip']
			else:
				return ''

		return None



	def setData(self, index, newValue, role):
		# FUCKPRINT('data %s'%newValue)
		self.__debug('')

		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 1'

		if role == Qt.FontRole: # why? probably bullshit
			font = QtGui.QFont()
			font.setPointSize(26)
			font.setBold(True)
			return font

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index, 'setData') # TreeItem
		cell = treeItem.getCell(index)
		cellData = self.getItem(index).itemData[index.column()]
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

		if cellData['value_edit'] == newValue:
			return False
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 5'

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by someone...?
		self.__signal('emit DATA_EDITED')
		self.DATA_EDITED.emit(cellData._columnConfig,  cellData._rowSourceData,
				              newValue, int(time.time()))
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 6'

		# todo: wait for ok signal from EntityPage, *then* do the insert?
		# task deprecate
		# TODO: Set value here; Wait for signal when thing is saved for real
		if cellData._columnConfig.datatype not in ('task', 'task2'):
			# todo: Need setValue method on cell that can take value as argument
			cell.value = newValue
			cell.setCellData()
			self.dataChanged.emit(index, index)
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 7'

		return True


	def flags(self, index):
		## FUCKPRINT('flags')
		if not index.isValid():
			return 0
		return  Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
		        Qt.ItemIsSelectable | Qt.ToolTip


	def headerData(self, section, orientation, role = Qt.DisplayRole):
		## FUCKPRINT('headerData')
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


	def index(self, row, colNum, parent=QtCore.QModelIndex()):
		""" Original Qt: ::

			def index(self, row, column, parent=QtCore.QModelIndex()):
				if parent.isValid() and parent.column() != 0:
					return QtCore.QModelIndex()

				parentItem = self.getItem(parent)
				childItem = parentItem.child(row)
				if childItem:
					return self.createIndex(row, column, childItem)
				else:
					return QtCore.QModelIndex()
		"""
		# FUCKPRINT('        index(%i, %i, %s)' % (row, colNum, parent))
		if row < 0 or colNum < 0:
			# Qt -1 is not the same as Python -1
			if not QGRID_CONFIG2.MODELTEST:
				print 'TreeItem.data() got colNum',colNum
			return QtCore.QModelIndex()

##		if parent.isValid() and parent.column() != 0:
##			return QtCore.QModelIndex()

		parentItem = self.getItem(parent, 'index')
		childItem = parentItem.child(row)
		if childItem:
			return self.createIndex(row, colNum, childItem)
		else:
			return QtCore.QModelIndex()


	def parent(self, index):
		""" Original Qt: ::

		    def parent(self, index):
			    if not index.isValid():
				    return QtCore.QModelIndex()

			    childItem = self.getItem(index)
				parentItem = childItem.parent()

				if parentItem == self.rootItem:
					return QtCore.QModelIndex()

				return self.createIndex(parentItem.childNumber(), 0, parentItem)
		"""
		## FUCKPRINT('parent')
		if not index.isValid():
			return QtCore.QModelIndex()

		## FUCKPRINT('parent > getItem')
		childItem = self.getItem(index, 'parent')

		if not isinstance(childItem, TreeItem):
			print 'fuck fuck fuck'
			return QtCore.QModelIndex()
##			index.row(), index.column()
##			internalPointer = index.internalPointer()
##			self.getItem(index) # breakpoint
##			index.data()

		parentItem = childItem.parent()

		if parentItem == self.rootItem:
			# make sure that a top level index has a parent that is an invalid QModelIndex.
			return QtCore.QModelIndex()

		if not parentItem:
			if qsconfig.debugging.printInvalidParentItem and not self._running_modelTest:
				print 'TreeModelCore.parent() - invalid parentItem'
			if logging:
				nag('%i d - invalid parentItem' % count)
			_timing('parent', tm) if TIMING else None


		return self.createIndex(parentItem.childNumber(), 0, parentItem)

	PREVIOUS_GOT_ITEMS = [0 for x in range(1000)]
	def getItem(self, index, caller=''):
		""" Original Qt: ::

		    def getItem(self, index):
		        if index.isValid():
				   item = index.internalPointer()
				   if item:
				       return item
				return self.rootItem
		"""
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
##			if isinstance(item, GroupItem):
##				FUCKPRINT('%i refs - %i: getItem 3 - got Group item - key: %s' % (refcount, ii['getItem'], item.groupKey))
##			elif isinstance(item, TreeItem):
##				FUCKPRINT('%i refs - %i: getItem 3 - got Tree item: %s' % (refcount, ii['getItem'], item.itemData[index.column()]))
##			else:
##				FUCKPRINT('%i refs - %i: getItem 3 - got Root item' % refcount, ii['getItem'], )

			if CACHE_ITEMS and item not in self.PREVIOUS_GOT_ITEMS2:
				self.PREVIOUS_GOT_ITEMS2.append(item)
			if item:
				return item
		## FUCKPRINT('getItem 4 end')
		return self.rootItem


	def rowCount(self, parent=QtCore.QModelIndex()):
		parentItem = self.getItem(parent, 'rowCount')
		return parentItem.childCount()

	def columnCount(self, parent=None):
		return self.rootItem.columnCount()



class TreeModel(TreeModelCore):

	__logname = 'qgrid.Model'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn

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
	             caller = ''):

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
##		self.rows = sdict()

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		self.PREVIOUS_GOT_ITEMS2 = []
		self.rootItem = RootItem(headers, root=True)
		self.setupModelData(caller)


	def clear(self, emitLayoutChanged=True):
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
# self rows deprecated 9383983 NO ITS NOT
		self.rows = {}
		self.rootItem.childItems = []

		if emitLayoutChanged and SIGNALS:
			self.layoutChanged.emit()


	def setGrouping(self, grouping, caller=''):
		caller += 'Mod.setGrouping > '
		# clear all existing data from model before grouping (stupid)
		self.clear(emitLayoutChanged=False)
		self.rows = {}

		self.modelGroupBy2 = grouping
		# Create row(TreeItems)
		self.setupModelData()
# DONT SORT
##		sort = self.modelSortConfig
##		try:
##			self.sort(sort['num'], sort['direction'])
##		except:
##			print 'Model.setGrouping() - sort error'


	def setupModelData(self, caller=''):#, data, parent):
		"""
		Takes the original data in self.DATA and sets it up with the grouping it
		will be shown with.

		No, thats not quite true. This is called twice when using grouping.
		Or actually model is reset"""
		self.__debug('')
		caller += 'Mod.setupModelData > '
		if qsconfig.debug['reload_model_sort']: reload(model_sort)

		model_sort.setupModelData(self, caller)

		if self.modelSortConfig:
			self.sort(numcol=self.modelSortConfig['num'],
			          order=self.modelSortConfig['direction'],
			          _initial_sort=True)

		if self.modelGroupBy2:
			# this sorts the groups themselves, not the rows.
			groupChildrenSorted = {}
			childItems = sorted(self.rootItem.childItems, key=lambda x:x.groupSortValue)
			self.rootItem.childItems = childItems
##			for x in self.rootItem.childItems:
##				print x.groupSortValue, x.itemData[0]['value']


	def setSortConfig(self, key, value):
		self.modelSortConfig[key] = value


	def sort(self, numcol, order=None, _initial_sort=False):
		"""Sort model by given column number."""
		return
####		key = key and str(key) or None
##		self.__debug('TreeModel.sort - %s, %s' % (numcol, order))
##
##		if hasattr(self, 'setting_sortingEnabled'):
##			return
##		if hasattr(self, 'settingModel'):
##			return
##
##		if _initial_sort and self._initial_sort_done:
##			raise Exception('Can only call model.sort() with _initial_sort=True once')
##
##		self.layoutAboutToBeChanged.emit()
##		if not _initial_sort:
##			# saves grid selection etc
##			self.beforeSort.emit(numcol, order, _initial_sort)
##
##		if len(self.COLUMNS) <= numcol:
##			print 'Cannot sort by column %i; column count is %s' % (numcol, len(self.COLUMNS))
##			numcol = 0
##
##		column = self.COLUMNS.get(numcol, 0)
##
##		is_summary_column = column['datatype'] in('task','task2')
##
##		if self.modelGroupBy2:
##			# self.rows is only filled if grouping. May wanna clean that up
##			# self rows deprecated 9383983
##			for k, group in self.rows.iteritems():
##				if not group.childItems:
##					continue
##				#for item in group.childItems:
##				self._doSort(group, numcol, order, is_summary_column)
##		else:
##			self._doSort(self.rootItem, numcol, order, is_summary_column)
##
##		if not _initial_sort:
##			# saves grid selection etc
##			self.emit(QtCore.SIGNAL("dataChanged()")) # probably not working; takes index, index
##			self.layoutChanged.emit()
##
##		self.modelSortConfig.update({
##			'name': column['name'],
##			'num': column['num'],
##			'direction':order
##		})
##		self.modelSortConfig['id'] = id(self.modelSortConfig)
##		if not _initial_sort:
##			# restores grid selection etc
##			self.afterSort.emit(numcol, order, _initial_sort)
##
##		# does nothing:
##		if not _initial_sort:
##			self.DATA_SORTED.emit(numcol, order, '')#('',key)[isinstance(key,basestring)])
####		self.DATA_EDITED.emit()
####		self.modelSortBy = (numcol, order, key)
##
##
##	def _doSort(self, parent, numcol, direction, is_summary_column=False):
##		try:
##			if qsconfig.debug['reload_model_sort']: reload(model_sort)
##			qshot.qgrid.model_sort._doSort(self, parent, numcol, direction, is_summary_column)
##		except Exception as err:
##			print 'SORT FAIL', repr(err)
####	def findRows(self, key, value):
####		# this is shit; won't find collapsed rows
####		indexes = []
####		for i in range(self.rowCount()):
####			index = self.index(i, 0)
####			data = index.internalPointer().sourceData()
####			if data.get(key) == value:
####				indexes.append(index)
####		return indexes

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



##if __name__=='__main__':
##	#app = QtGui.QApplication([])
##	from qshot.qgrid.controller import Controller
####	grid = Controller(None,
####		              lazy = False,
####		              name = 'asdfasf',
####		              app_id = ['sadasd', 'asdasd'],
####		              columnConfig = [{'SORT_FIELD':,  'code': 'code', 'niceName':'Name'},
####	                                  {'SORT_FIELD':,  'code': 'xxx', 'nicename':'B'}],
####		              data = [{'SORT_FIELD':,  'code': 'a1', 'b': 'b1'},
####		                      {'SORT_FIELD':,  'code': 'a2', 'b': 'b2'},
####		                      {'SORT_FIELD':,  'code': 'a3', 'b': 'b3'},
####		                      {'SORT_FIELD':,  'code': 'a1', 'b': 'b1'}])
##	def test_item_getters():
##		model = grid.model()
##
##		item = model.getItems()[0]
##		item.get('code')
##		cell = item.get('code')
##		assert '.Cell' in str(type(cell))
##		assert item.getValue('code') == cell.value == 'a1'
##		assert item.getDisplayValue('code') == cell.value_display == 'a1'
##		assert item.getSortValue('code') == cell.value_sort == None
##
##	def testBang(grid):
##		isinstance(model, TreeModel)
##		indexes = model.getIndexes(0)
##		indexesAll = model.getAllIndexes()
##		index = indexes[0]
##		item = index.internalPointer()
##
##		cell_from_index = item.cell(index)
##		cell_from_colnum= item.cell(0)
##		cell_from_code  = item.cell('code')
##
##		assert cell_from_index is cell_from_colnum is cell_from_code
##
##		get = item.get('code')
##		cell = item.cell(index)
##		getValue = item.getValue('code')
##		getDisplayValue = item.getDisplayValue('code')
##		sourceData = item.sourceData()
##		#item.value()
##
##	test_item_getters(grid)
##	testBang(grid)
##	app.exec_()

##	# extract data from the grid
##	data = [row['code'] for row in grid.DATA.sourceData]
##	combo = QtGui.QComboBox(
##	#for i, row in enumerate(grid.DATA.sourceData):
##	#	data
##
##	AD = grid.DATA
##	gridCopy = Controller(None,
##		              lazy = False,
##		              name = 'asdfasf',
##		              app_id = ['asdfasd', 'asdfasdf'],
##		              columnConfig = grid._initialArguments['columnConfig'],
##		              data = grid.DATA.sourceData)
##	def onSelectionChanged(*x):
##		prinxt 'onSelectionChanged', x
##	gridCopy.signal_selectionChanged.connect(onSelectionChanged)
##
##	combo = QtGui.QComboBox()
##	combo.setView(gridCopy.VIEW)
##	combo.setModel(gridCopy.MODEL)
##	combo.view().setMinimumWidth(200)
##	combo.view().header().hide()
##	combo.show()
##	app.exec_()


def _demo(standalone=False):
	if not standalone:
		app = QtGui.QApplication([])
	#import qshot.configg.gui
	#qshot.configg.gui.SCHEME = 'light'
	from qshot.qgrid.controller import Controller
	ty,co,sta,nm,ar,ste,et = 'type', 'code', 'status', 'name', 'artist', 'step', 'entity_type'
	DATA = [
	    {ty: 'Set',  co: 'Kitchen',       ar: 'Bobby', sta: 'Final'   , ste: 'design'},
	    {ty: 'Set',  co: 'Bedroom',       ar: 'Billy', sta: 'Final'   , ste: 'fitte'},
	    {ty: 'Set',  co: 'Office',        ar: 'Billy', sta: 'Final'   , ste: 'fitte'},
	    {ty: 'Set',  co: 'PoliceStation', ar: 'Billy', sta: 'Final'   , ste: 'fitte'},
	    {ty: 'Set',  co: 'Street',        ar: 'Bobby', sta: 'InProgress'   , ste: 'model'},
	    {ty: 'Set',  co: 'FireStation',   ar: 'Bobby', sta: 'InProgress'   , ste: 'model'},
	    {ty: 'Set',  co: 'City',          ar: 'Billy', sta: 'Final'   , ste: 'rig'},
	    {ty: 'Set',  co: 'House',         ar: 'Billy', sta: 'Approved', ste: ''},
	    {ty: 'Set',  co: 'CarPark',       ar: 'Bobby', sta: 'Approved', ste: ''},

	    {ty: 'Char', co: 'Bunny', ar: 'Bobby', sta: 'Approved', ste: ''},
	    {ty: 'Char', co: 'Dog',   ar: 'Bobby', sta: 'Approved', ste: ''},
	    {ty: 'Char', co: 'Horse', ar: 'Billy', sta: 'Approved', ste: ''},
	    {ty: 'Char', co: 'Flamingo', ar: 'Billy', sta: 'Approved', ste: ''},
	    {ty: 'Char', co: 'Crow', ar: 'Billy', sta: 'Approved', ste: ''},
	    {ty: 'Char', co: 'Cat',   ar: 'Billy', sta: 'Final'   , ste: ''},
	    {ty: 'Char', co: 'Owl',   ar: 'Billy', sta: 'Final'   , ste: ''},
	    {ty: 'Char', co: 'Bird',  ar: 'Billy', sta: 'Final'   , ste: ''}
	]
	for i, row in enumerate(DATA):
		#row['SORT_FIELD'] = i
		row['id'] = i
		row['entity_type'] = 'Drit'

	grid = Controller(None,
		              lazy = False,
		              name = 'gsgsdhw',
	                  #grouping_NEW_CONFIG = 'a',
		              app_id_REFACTOR_2015 = ['gsgsdhw', 'gsgsdhw'],
		              columnConfig = [{'code': ' ',  'nicename':' '},
	                                  {'code': 'id', 'nicename':'ID', 'psrivate':True},
	                                  {'code': ty,   'nicename':'Type'},
	                                  {'code': et,   'nicename':'Entity Type'},
	                                  {'code': co,   'nicename':'Name'},
	                                  {'code': sta,  'nicename':'Status'},
	                                  {'code': ar,   'nicename':'Artist'},
	                                  {'code': ste,  'nicename':'Step'}],
		              data = DATA)
	import qshot.qgrid._ModelTest as m
	# ModelTest doesnt work w grouping
	#m.ModelTest(grid.model())
	grid.gridView.move(1000,100)
	grid.gridView.resize(400,600)
	grid.gridView.show()
	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(grid.gridView)

	grid.VIEW.closeEvent = lambda x: grid.settingsSave()
	if not standalone:
		app.exec_()




if __name__=='__main__':
	_demo()
