import time
import datetime as dt
from _import_modules import *
import _import_modules as QGRID_CONFIG
import qshot
import qshot.config as qsconfig
import qgrid.config as QGRID_CONFIG2
QGRID_CONFIG2.MODELTEST = False
import qshot.configg.gui as guiConfig
import qshot.config_tasks as config_tasks
from qshot.lib.helpers import str_plural
from columns import *
from qshot.lib.dicts import sdict
import qshot.loggers
import qgrid.model_sort as model_sort

if qsconfig.FASTGRID:
	import qgrid.data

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
ii = {'i': 0, 'getItem': 666} # grouping

def FUCKPRINT(text): # grouping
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

			if TIMING['count'] % 5000 == 0:
				TIMING['count'] = 0
				print '-'*80
				print 'TIMING:'
				prints = [(v[1],v[0],k) for k,v in TIMING.items() if k!='count' and v[1]]
				for timing, count, what in sorted(prints):
					print_line(timing, count, what)
				#print TIMING['index1'],TIMING['index2'],TIMING['index3'],TIMING['index5'],'\n'
		return time.time()

GROUPING = False
FASTGRID = True
FASTGRID_WINS = True
AVOID_DOUBLE_CALLS = False

class TreeItem(object):
	def __init__(self, rowObject, parent=None, root=False, displayData=None):
		#self.log2(loc=locals())

		self.parentItem = parent
		self.itemData = rowObject
		self.childItems = []
		self.DATA = displayData
		self.rowObject = None

		import data
		isinstance(self.rowObject, data.Row)

	def setData(self, column, value):
		# self.log3(loc=locals())
		if column < 0 or column >= len(self.itemData):
			raise Exception('column < 0 or column >= len(self.itemData)')

		self.itemData[column] = value
		return True # does original Qt method do this?

	def getRowCellValue(self, key, eager=False):
		'''Gets the value for the current column. This is usually the same as the
		original source data. It is *not* necessarily the same as ``value_display``
		(the value that is shown in the gui) or ``value_sort``.'''
		return self.rowObject.rowGetCellValue(key, eager=eager)

	def getRowCell(self, key, eager=False, caller=''):
		"""
		Gets the cell from the Row instance. This automatically replaces
		PlaceHolder cells with real cells. It is called by:

		* HtmlBoxDelegate.paint
		* FilmStripDelegate._getData
		* FilmStripDelegate_paintFilmStrip
		* FilmStripDelegate.thumbBox_paintText
		oh, and a lot more by now
		"""
		return self.rowObject.rowGetCell(key, eager=eager, caller=caller+'TreeItem.getRowCell>')

	def sourceData(self):
		assert self.itemRowSourceData is self.rowObject._rowSourceData
		return self.itemRowSourceData

	def columnConfig(self, key=None, caller=''):
		if self.isGroupingRow:
			return None
		return self.DATA.columns.get(key)

# /end fastgrid------------------------------------------------------------------

	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------

	def _data(self, colNum):
		# self.log3(loc=locals())
		if GROUPING:
			if colNum < 0: # grouping branch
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

		if GROUPING and row >= len(self.childItems):
			return	None
		return self.childItems[row]

	def lastChild(self): # new
		# self.log3()
		return self.child(self.childCount()-1)

	def childCount(self): # qt unchanged
		# self.log3()
		return len(self.childItems)

	def childNumber(self): # qt unchanged  # not touched
		"""Returns the index number of ``self`` in parent item's list of children"""
		return self.parentItem.childItems.index(self)
##		if self.parentItem != None:
##			if FASTGRID:
##				return self.parentItem.childItems.index(self)
##			else:
##				parentChildren = self.parentItem.childItems
##				if parentChildren:
##					"""
##					for  c in parentChildren:
##						print c.groupKey
##						print 'self:',self.groupKey"""
##					return parentChildren.index(self)
		return 0

	def columnCount(self): # qt unchanged
		# self.log3()
		return len(self.itemData)

	def insertChildren(self, position, count, columnCount): # qt unchanged
		#self.log2(loc=locals())
		if position < 0 or position > len(self.childItems):
			return False

		for row in range(count):
			data = [None for v in range(columnCount)]
			item = TreeItem(data, self, displayData=self.DATA)# fastgrid - added displayData arg
			self.childItems.insert(position, item)

	def parent(self): # qt unchanged
		# self.log3()
		return self.parentItem

	def setParent(self, item): # grouping?
		if not item:
			item
		self.parentItem = item
	def removeChildren(self, position, count): # qt unchanged
		#self.__debug('')
		if position < 0 or position + count > len(self.childItems):
			return False

		for row in range(count):
			self.childItems.pop(position)

		return True


class RootItem(TreeItem): # GROUPING
	def __init__(self, *args, **kwargs):
		super(RootItem, self).__init__(*args, **kwargs)
		self.ROOT = True
		self.ID = 'root'

class GroupItem(TreeItem): # GROUPING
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

	# most data() functionality removed in grouping branch
	def data(self, index, role):
		'''Returns the data for the given ``role`` (*Qt.DisplayRole*) for the grid
		``Cell`` referred to by the ``index`` (*QModelIndex*).

		This only implements ``Qt.DisplayRole`` and ``Qt.EditRole``. All other
		functionality (colors, fonts, aligment, etc) that is usually handled by
		this method are implemented in the delegates.
		'''
		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.ToolTipRole,
				        Qt.DecorationRole):
			return None

		if not index.isValid():
			return None

		if not index.isValid():
			return None

		colNum = index.column()
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# Is this ever reached?
			if not QGRID_CONFIG2.MODELTEST:
				print 'TreeItem.data() got colNum',colNum
			return None

##		if AVOID_DOUBLE_CALLS:
##			if index.isValid():
##				item = index.internalPointer()
##				if not item:
##					item = self.rootItem
##			else:
##				item = self.rootItem
##		else:
		item = self.getItem(index)

		if item.isGroupingRow:
			return item.rowObject.value

		cell = item.getRowCell(index.column(), eager=True, caller='Model.data>')
		if not cell:
			# fastgrid - is this ever reached?
			if role == Qt.DisplayRole:
				return 'fuck whaaaaaat'
			if role == Qt.EditRole:
				return 'fuck whaaaaaat'
			return None


		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			if QGRID_CONFIG2.MODELTEST:
				if isinstance(cell, basestring):
					return cell
			return cell.value_display

		elif role == Qt.EditRole:
			# The data to show when editing the field
			return cell.get('value_edit', cell.get('value'))

		elif role == Qt.ToolTipRole:
##			# tooltip - this is done in too many ways
##			if guiConfig.fancy_tooltip2:
##				self.areaTip.showItemTip(self.VIEW, index)
##			elif guiConfig.fancy_tooltip2:
##			if cell['_columnConfig']['showTooltip']:
##				_timing('data', tm) if TIMING else None
##				return cell['tooltip']
			if cell['tooltip']:
				_timing('data', tm) if TIMING else None
				return cell['tooltip']
			else:
				_timing('data', tm) if TIMING else None
				return ''
		_timing('data', tm) if TIMING else None
		return None


	def setData(self, index, newValue, role):
		'''
		Sets the role data for the item at index to value.

		:param QModelIndex index:
		:param QVariant newValue:
		:param Qt.EditRole role:
		:return bool:

		Called after data has been edited (I think)

		Emits ``dataChanged()``. Returns ``bool``.
		'''
		self.__debug('')

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index, 'setData') # TreeItem
		cell = treeItem.getRowCell(index)

		valid, newValue, message = cell.validate(newValue)
		if not valid:
			QtGui.QMessageBox.warning(self.controller.VIEW, 'Validation Error',
						              message, QtGui.QMessageBox.Ok)
			return

		if cell.value_edit == newValue:
			return False

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by someone...?
		self.__signal('emit DATA_EDITED')
		self.DATA_EDITED.emit(cell._columnConfig,  cell._rowSourceData,
				              newValue, int(time.time()))

		# todo: wait for ok signal from EntityPage, *then* do the insert?
		# task deprecate
		# TODO: Set value here; Wait for signal when thing is saved for real
		if cell._columnConfig.datatype not in ('task', 'task2'):
			# todo: Need setValue method on cell that can take value as argument
			cell.value = newValue
			cell.setCellData()
			self.dataChanged.emit(index, index)

		return True


	def flags(self, index):
		if not index.isValid():
			return 0
		return  Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
				Qt.ItemIsSelectable | Qt.ToolTip


	def headerData(self, section, orientation, role = Qt.DisplayRole):
		"""
		Public method to get the header data.

		:param int section:
		   Number of section (column) to get data for.
		:param Qt.Orientation orientation:
		   Header orientation (int)
		:param Qt.ItemDataRole role:
		   Role of data (int; see ``flags`` for list of main roles)
		:return QVariant: requested header data.

		This adds the header icons if ``headerIcon`` is set in the columns config.

		TODO: Header line breaks.
		"""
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
		# Original Qt:
		# def index(self, row, column, parent=QtCore.QModelIndex()):
		# 	if parent.isValid() and parent.column() != 0:
		# 		return QtCore.QModelIndex()
		#
		# 	parentItem = self.getItem(parent)
		# 	childItem = parentItem.child(row)
		# 	if childItem:
		# 		return self.createIndex(row, column, childItem)
		# 	else:
		# 		return QtCore.QModelIndex()
		if parent.isValid() and parent.column() != 0:
			raise exception('invalid 1')

		if row < 0 or colNum < 0: # ModelTest
			# Return empty index when called with negative row and column numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			# Qt -1 is not the same as Python -1
			if not QGRID_CONFIG2.MODELTEST:
				print 'Called Model.index() with negative numbers(%i/%i)' % (row, column)
			return QtCore.QModelIndex() # breakpoint

##		if parent.isValid() and parent.column() != 0:
##			return QtCore.QModelIndex()

		if AVOID_DOUBLE_CALLS:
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

##		if AVOID_DOUBLE_CALLS:
##			#-----------------------------------------------------------------------
##			# The following duplicates the functionaliy of TreeItem.child
##			# This is to avoid thousands of calls to parentItem.child(row)
##			if parentItem.childItems:
##				if row >= len(parentItem.childItems):  # ModelTest
##					if not QGRID_CONFIG2.MODELTEST:
##						print 'Called Model.index() with too high row number (%i/%i)' \
##						      % (row, len(parentItem.childItems))
##						self.__nag('Called Model.index() with too high row number (%i/%i)' \
##						      % (row, len(parentItem.childItems)))
##					_timing('index3', tm) if TIMING else None
##					return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint
##
##				childItem = parentItem.childItems[row]
##				tm = _timing('index>childItem', tm) if TIMING else None
##		else:
		childItem = parentItem.child(row)

		if childItem:
			index = self.createIndex(row, colNum, childItem)
			return index
		else:
			return QtCore.QModelIndex()


	def parent(self, index):
		# Original Qt:
		#def parent(self, index):
		#	if not index.isValid():
		#		return QtCore.QModelIndex()
		#
		#	childItem = self.getItem(index)
		#	parentItem = childItem.parent()
		#
		#	if parentItem == self.rootItem:
		#		return QtCore.QModelIndex()
		#
		#	return self.createIndex(parentItem.childNumber(), 0, parentItem)

		# Removed insane amounts of logging from here
		# Was used due to lots of crashing when performing removeRows

		if not index.isValid():
			return QtCore.QModelIndex()

		if AVOID_DOUBLE_CALLS:
			# avoid calls to self.getItem(index)
			childItem = index.internalPointer()
			if not childItem:
				childItem = self.rootItem
		else:
			childItem = self.getItem(index, 'parent')

		if not isinstance(childItem, TreeItem):
			#raise Exception('fuck fuck fuck')
			return QtCore.QModelIndex()

		parentItem = childItem.parent()

		if parentItem == self.rootItem:
			# make sure that a top level index has a parent that is an invalid
			# QModelIndex (or did I mean *valid*?)
			return QtCore.QModelIndex()

		if not parentItem:
			if qsconfig.debugging.printInvalidParentItem and not QGRID_CONFIG2.MODELTEST:
				print 'TreeModelCore.parent() - invalid parentItem'

		return self.createIndex(parentItem.childNumber(), 0, parentItem)

	PREVIOUS_GOT_ITEMS = [0 for x in range(1000)] # ooooh, is this the crash fix?


	def getItem(self, index, caller=''):
		""" Original Qt: ::

		    def getItem(self, index):
		        if index.isValid():
				   item = index.internalPointer()
				   if item:
				       return item
				return self.rootItem
		"""
		if index.isValid():
			item = index.internalPointer()
			if item:
				return item
		return self.rootItem


	def rowCount(self, parent=None): # qt unchanged
		'''Number of rows. This DOES NOT count expanded rows, gotta fix???'''
		# Where's this comment from?
		## When implementing a table based model, columnCount() should return 0
		## when the parent is valid.
		parent = parent or QtCore.QModelIndex()
		parentItem = self.getItem(parent)
		count = parentItem.childCount()
		return count


	def columnCount(self, parent=None):
		'''Returns the number of columns for the children of the given parent.'''
		# Where's this comment from?
		## When implementing a table based model, columnCount() should return 0
		## when the parent is valid.
		#parent = parent or QtCore.QModelIndex()
		return self.rootItem.columnCount()



class TreeModel(TreeModelCore):
	"""
	The qGrid model is divided into two classes:

	* ``TreeModelCore`` - inherits ``QAbstractItemModel`` and implements standard
	  methods such as ``data, setData, flags, index, rowCount`` etc.
	* ``TreeModel`` - inherits ``TreeModelCore`` and implements methods that
	   are custom to qgrid; including methods for setting, sorting and grouping
	   the data.

	http://doc.qt.digia.com/qt/qabstractitemmodel.html
	"""

	__logname = 'qgrid.Model'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn

	counter_getItem = 0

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

		self.__debug('')
		#self.modelSortTaskBy = sortTasks
		self.DICT = self.__dict__
		self._initial_sort_done = False
		self.GROUPING_2015 = GROUPING_2015
		self.controller = controller

		super(TreeModel, self).__init__(parent)

##		self.__critical("data<len: %s>, groupBy='%s', sortBy='%s', parent=%s, **kwargs" % (data and len(data) or 0, groupBy, sortBy, parent))

		self.config = {
			'rowCheckBox': True,
##			'doubleHeader': doubleHeader
		}

		self._call_counter = {
			'data': 0,
			'flags': 0,
			'headerData': 0,
			'index': 0,
			'parent': 0,
			'getItem': 0,
			'rowCount': 0,
			'columnCount': 0,
			'setupModelData_addRow': 0
		}

##		self.groupable = True
		self.modelGroupBy = modelGroupByFORFUCKSSAKE

		self.modelSortConfig = sortConfig
		self.dark = darkScheme
		caller += 'Mod.__init__ > '

		self._initModel(columns, data, caller)


	def _initModel(self, columns, data, caller=''):
		'''Rebuilds the model (self.rootItem and its children) when grouping changes
		and buncha other stuff'''
		self.__debug('')
		caller += 'Mod._initModel > '
		self.rows = sdict()

##		if groupBy:
##			self.modelGroupBy = groupBy
##		self.modelGroupBy = None
##		self.headers =

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		self.rootItem = TreeItem(headers, root=True, displayData=data)# fastgrid - added displayData arg
		self.setupModelData(caller)


	def clear(self, emitLayoutChanged=True):
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
		self.rows = sdict()
		self.rootItem.childItems = []

		if emitLayoutChanged:
			self.layoutChanged.emit()


	def setGrouping(self, grouping, caller=''):
		caller += 'Mod.setGrouping > '
		self.clear(emitLayoutChanged=False)
		self.modelGroupBy = grouping
		self.setupModelData()

		sort = self.modelSortConfig
		try:
			self.sort(sort['num'], sort['direction'])
		except:
			print 'Model.setGrouping() - sort error'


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

		if self.modelGroupBy:
			# this sorts the groups themself, not the rows.
			groupChildrenSorted = {}
			childItems = sorted(self.rootItem.childItems, key=lambda x:x.groupSortValue)
			self.rootItem.childItems = childItems
##			for x in self.rootItem.childItems:
##				print x.groupSortValue, x.itemData[0]['value']



	def setupModelData_addGroupRow(self, groupValue, groupSortValue,
		                           count, columnNames, parents, ROWDATA):
		if qsconfig.debug['reload_model_sort']: reload(model_sort)
		return model_sort.setupModelData_addGroupRow(self, groupValue, groupSortValue,
				                                     count, columnNames, parents,
				                                     ROWDATA=ROWDATA)


	def setupModelData_addRow(self, rowData, parent, columnNames,
		                      isGroupingRow, groupSortValue=None):#, key):
		import qgrid.model_sort as model_sort
		if qsconfig.debug['reload_model_sort']: reload(model_sort)
		return model_sort.setupModelData_addRow(self, rowData, parent, columnNames,
				                                isGroupingRow, groupSortValue)


	def setSortConfig(self, key, value):
		self.modelSortConfig[key] = value


	def sort(self, numcol, order=None, _initial_sort=False):
		"""Sort model by given column number."""
##		key = key and str(key) or None
		self.__debug('TreeModel.sort - %s, %s' % (numcol, order))

		if hasattr(self, 'setting_sortingEnabled'):
			return
		if hasattr(self, 'settingModel'):
			return

		if _initial_sort and self._initial_sort_done:
			raise Exception('Can only call model.sort() with _initial_sort=True once')

		self.layoutAboutToBeChanged.emit()
		if not _initial_sort:
			# saves grid selection etc
			self.beforeSort.emit(numcol, order, _initial_sort)

		if len(self.COLUMNS) <= numcol:
			print 'Cannot sort by column %i; column count is %s' % (numcol, len(self.COLUMNS))
			numcol = 0

		column = self.COLUMNS.get(numcol)

		is_summary_column = column['datatype'] in('task','task2')

		if self.modelGroupBy:
			# self.rows is only filled if grouping. May wanna clean that up
			for k, group in self.rows.iteritems():
				if not group.childItems:
					continue
				#for item in group.childItems:
				self._doSort(group, numcol, order, is_summary_column)
		else:
			self._doSort(self.rootItem, numcol, order, is_summary_column)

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
			self.DATA_SORTED.emit(numcol, order, '')#('',key)[isinstance(key,basestring)])
##		self.DATA_EDITED.emit()
##		self.modelSortBy = (numcol, order, key)


	def _doSort(self, parent, numcol, direction, is_summary_column=False):
		if qsconfig.debug['reload_model_sort']: reload(model_sort)
		qgrid.model_sort._doSort(self, parent, numcol, direction, is_summary_column)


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



if __name__=='__main__':
	app = QtGui.QApplication([])
	import qshot.configg.gui
	qshot.configg.gui.SCHEME = 'light'
	from qgrid.controller import Controller
	t,e,c,s = 'type', 'entity_type', 'code', 'status'
	DATA = [
		{t: 'Set',  e:'Ass', c: 'Boat',     s: 'Final'},
		{t: 'Char', e:'Ass', c: 'Bunny',    s: 'Approved'},
		{t: 'Char', e:'Ass', c: 'Benny',    s: 'Approved'},
		{t: 'Char', e:'Ass', c: 'Bobby',    s: 'Approved'},
		{t: 'Char', e:'Ass', c: 'Larry',    s: 'Final'},
		{t: 'Char', e:'Ass', c: 'Billy',    s: 'Final'},
		{t: 'Prop', e:'Ass', c: 'House',    s: 'Final'},
		{t: 'Prop', e:'Ass', c: 'Thing',    s: 'Final'},
		{t: 'Prop', e:'Ass', c: 'Stuff',    s: 'Approved'},
		{t: 'Set',  e:'Ass', c: 'House',    s: 'Approved'},
		{t: 'Set',  e:'Ass', c: 'Car',      s: 'Approved'},
	]

	DATAXx = [{t: 'Char', e:'Ass', c: 'Larry0',  s: 'Final'},
		      {t: 'Char', e:'Ass', c: 'Larry1',    s: 'Final'},
		      {t: 'Char', e:'Ass', c: 'Larry2',    s: 'Final'},
		      {t: 'Char', e:'Ass', c: 'Larry3',    s: 'Final'},
		      {t: 'Char', e:'Ass', c: 'Benny0',    s: 'Approved'},
		      {t: 'Char', e:'Ass', c: 'Benny1',    s: 'Approved'},
		      {t: 'Char', e:'Ass', c: 'Bobby2',    s: 'Approved'},
		      {t: 'Prop', e:'Ass', c: 'House',     s: 'Final'},
		      {t: 'Prop', e:'Ass', c: 'Thing',     s: 'Final'},
		      {t: 'Prop', e:'Ass', c: 'Stuff',     s: 'Approved'},
		      {t: 'Set',  e:'Ass', c: 'Car0',      s: 'Approved'},
		      {t: 'Set',  e:'Ass', c: 'Car1',      s: 'Approved'},
		      {t: 'Set',  e:'Ass', c: 'Car2',      s: 'Approved'},
		      {t: 'Set',  e:'Ass', c: 'Car3',      s: 'Approved'},
		      {t: 'Set',  e:'Ass', c: 'Car4',      s: 'Approved'},
		      {t: 'Set',  e:'Ass', c: 'Boat0',     s: 'Final'},
		      {t: 'Set',  e:'Ass', c: 'Boat1',     s: 'Final'},
		      {t: 'Set',  e:'Ass', c: 'Boat2',     s: 'Final'},
		      {t: 'Set',  e:'Ass', c: 'Boat3',     s: 'Final'},
		      {t: 'Set',  e:'Ass', c: 'Boat4',     s: 'Final'},
		      {t: 'Set',  e:'Ass', c: 'Boat5',     s: 'Final'}
		      ]
	DAsTA = [{t: 'a', e:'Ass', c: 'a0',    s: 'X'},
		     {t: 'a', e:'Ass', c: 'b1',    s: 'Y'},
		     {t: 'a', e:'Ass', c: 'b2',    s: 'Y'},
		     {t: 'a', e:'Ass', c: 'c1',    s: 'Z'},
		     {t: 'a', e:'Ass', c: 'c2',    s: 'Z'},
		     {t: 'a', e:'Ass', c: 'c3',    s: 'Z'}]
	for i, row in enumerate(DATA):
		#row['SORT_FIELD'] = i
		row['id'] = i

	grid = Controller(None,
		              lazy = False,
		              name = 'asdfasf',
		              #grouping_NEW_CONFIG = 'a',
		              app_id_REFACTOR_2015 = ['asdsdda2sd', 'dsaas'],
		              columnConfig = [{'code': 'id', 'private':True},
		                              {'code': 'type', 'nicename':'Type'},
		                              {'code': 'code', 'nicename':'Name'},
		                              {'code': 'status', 'nicename':'Status'}],
		              data = DATA)
	import qgrid._ModelTest as m
	# ModelTest doesnt work w grouping
	#m.ModelTest(grid.model())
	grid.gridView.move(1000,100)
	grid.gridView.resize(400,600)
	grid.gridView.show()
	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(grid.gridView)

	grid.VIEW.closeEvent = lambda x: grid.settingsSave()
	app.exec_()