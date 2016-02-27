__all__ = [ 'Column' , 'ColumnConfig' , 'ColumnError' , 'ColumnList' , 'DataError' ,
            'DictMixin' , 'GuiError' , 'ModelError' , 'TreeItem' , 'TreeModel' ,
            'TreeModelCore' , 'ViewError' ]

import time
import datetime as dt
from _import_modules import *
import _import_modules as QGRID_CONFIG
import qshot
import qshot.config as qsconfig
import qshot.configg.gui as guiConfig
import qshot.config_tasks as config_tasks
from qshot.lib.helpers import str_plural
#from columns import *
from qshot.lib.dicts import sdict
import qshot.loggers
import qshot.qt.tank.debug as qtdb

import config as qgrid_config
qgrid_config.MODELTEST = False
import model_sort

##if qsconfig.FASTGRID:
##	import qshot.qgrid.data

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

# jadda jadda, refactor again - using decorator
TIMING2 = {
    'count': 0,
    'print': False,
    'TreeItem.child': [0,0],
    'TreeItem.parent': [0,0],
    'TreeModel.data': [0,0],
    'TreeModel.getItem': [0,0],
    'TreeModel.index': [0,0],
    'TreeModel.parent': [0,0],
    'TreeModel.rowCount': [0,0],
    'TreeModel.columnCount': [0,0],
    'TreeModel.setupModelData': [0,0],
}

def timing2(func):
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

# If REDUCE_METHOD_CALLS is True, we duplicate the functionaliy of getItem(),
# parent() etc, rather than calling these methods. This reduces the number of
# function calls a lot, and makes it easier to time each method.
REDUCE_METHOD_CALLS = True
REDUCE_METHOD_CALLS_assertions = False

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
# /end fastgrid-----------------------------------------------------------------

	def _data(self, colNum): # qt unchanged
		# self.log3(loc=locals())
		if GROUPING:
			if colNum < 0: # grouping branch
				# Qt -1 is not the same as Python -1
				# is this ever reached?
				if not qgrid_config.MODELTEST:
					print 'TreeItem.data() got colNum',colNum
				return None
		return self.itemData[colNum]

	@timing2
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
		#self.__debug('')
		if self.parentItem != None:
			if FASTGRID:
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


	@timing2
	def parent(self):
		return self.parentItem

	def setParent(self, item):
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
	__nag     = lambda *x: x #qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	DATA_EDITED = QtCore.pyqtSignal(object, object, object, int)
	DATA_SORTED = QtCore.pyqtSignal(int, int, str) # does nothing

	beforeSort = QtCore.pyqtSignal(int, int, bool)
	afterSort = QtCore.pyqtSignal(int, int, bool)

	# most data() functionality removed in grouping branch
	@timing2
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

		if FASTGRID:
			tm = time.time() if TIMING else None

			if not index.isValid():
				_timing('data', tm) if TIMING else None
				return None

		if not index.isValid():
			return None

		if qshot.loggers.annoying_logging['Model.data']:
			self.__nag(self._call_counter['data'])
			self._call_counter['data'] += 1

		colNum = index.column()
		if colNum < 0:
			# Qt -1 is not the same as Python -1
			# Is this ever reached?
			if not qgrid_config.MODELTEST:
				print 'TreeItem.data() got colNum',colNum
			return None

		if REDUCE_METHOD_CALLS:
			if index.isValid():
				item = index.internalPointer()
				if not item:
					item = self.rootItem
			else:
				item = self.rootItem
			if REDUCE_METHOD_CALLS_assertions:
				assert item is self.getItem(index)
		else:
			item = self.getItem(index)

		if item.isGroupingRow:
			return item.rowObject.value

		cell = item.getRowCell(index.column(), eager=True, caller='Model.data>')
		if not cell:
			# fastgrid - is this ever reached?
			if role == Qt.DisplayRole:
				_timing('data', tm) if TIMING else None
				return 'fuck whaaaaaat'
			if role == Qt.EditRole:
				_timing('data', tm) if TIMING else None
				return 'fuck whaaaaaat'
			_timing('data', tm) if TIMING else None
			return None

		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			if qgrid_config.MODELTEST:
				if isinstance(cell, basestring):
					return cell
			_timing('data', tm) if TIMING else None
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


	def flags(self, index):
		'''
		Used by other components to obtain information about each item provided by the model. In many models, the
		 combination of flags should include Qt.ItemIsEnabled and Qt.ItemIsSelectable.

		Returns the item flags for the given index.

		* 0: 'DisplayRole'          The key data to be rendered in the form of text. (QString)
		* 1: 'DecorationRole'       The data to be rendered as a decoration in the form of an icon. (QColor, QIcon or QPixmap)
		* 13: 'sizeHintRole'        The size hint for the item that will be supplied to views. (QSize)

		Appearance/metadata roles:

		* 6: 'FontRole'             The font used for items rendered with the default delegate. (QFont)
		* 7: 'TextAlignmentRole'	The alignment of the text for items rendered with the default delegate. (Qt::AlignmentFlag)
		* 8: 'BackgroundRole'	    The background brush used for items rendered with the default delegate. (QBrush)
		* 9: 'ForegroundRole'	    The foreground brush (text color, typically) used for items rendered with the default delegate. (QBrush)
		* 10: 'CheckStateRole'	    This role is used to obtain the checked state of an item. (Qt::CheckState)
		* 14: 'InitialSortOrderRole' 4.8 - Obtain the initial sort order of a header view section. (Qt::SortOrder).
		'''
		# self.log4(c='TreeModelCore', a='index=%s' % index)
		#tm = time.time() if TIMING else None

		if qshot.loggers.annoying_logging['Model.flags']:
			self.__nag(self._call_counter['flags'])
			self._call_counter['flags'] += 1

		if not index.isValid():
			return 0

		return  Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
		        Qt.ItemIsSelectable | Qt.ToolTip
# fastgrid - was removed in grouping
##		if not index.isValid():
##			result = 0
##		else:
##			result = Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
##			          Qt.ItemIsSelectable | Qt.ToolTip
##		_timing('flags', tm) if TIMING else None
##		return result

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
		if TIMING:
			TIMING['headerData'][0] += 1

		if qshot.loggers.annoying_logging['Model.headerData']:
			self.__nag(self._call_counter['headerData'])
			self._call_counter['headerData'] += 1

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


	@timing2
	def index(self, row, colNum, parent=QtCore.QModelIndex()):
		"""
		Returns the index of the item in the model specified by the given row ,
		column and parent index.

		:param int row: The row number
		:param int column: The column number
		:param QModelIndex parent: The parent row's modelIndex (usually root)
		:return: QModelIndex:

		Models must implement an index() function to provide indexes for views and
		delegates to use when accessing data. Indexes are created for other components
		when they are referenced by their row and column numbers, and their parent
		model index. If an invalid model index is specified as the parent, it is up to
		the model to return an index that corresponds to a top-level item in the
		model.
		http://www.mail-archive.com/pyqt@riverbankcomputing.com/msg19400.html

		When reimplementing this function in a subclass, call
		``QtCore.QAbstractItemModel.createIndex()`` to generate model indexes
		that other components can use to refer to items in your model.
		"""
		tm = time.time() if TIMING else None

		if qshot.loggers.annoying_logging['Model.index']:
			#self.__nag('%i - index(%i, %i, %s)' % (self._call_counter['index'],row, column, parent))
			self._call_counter['index'] += 1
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
			if qshot.loggers.annoying_logging['Model.index']:
				self.__nag('invalid index')
			_timing('index1', tm) if TIMING else None
			raise exception('invalid 1')
			return QtCore.QModelIndex() # breakpoint
		# FUCKPRINT('        index(%i, %i, %s)' % (row, colNum, parent))

		if row < 0 or colNum < 0: # ModelTest
			# Return empty index when called with negative row and column numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			# Qt -1 is not the same as Python -1
			if not qgrid_config.MODELTEST:
				print 'Called Model.index() with negative numbers(%i/%i)' % (row, column)
			if qshot.loggers.annoying_logging['Model.index']:
				self.__nag('index() negative row and column numbers')
			_timing('index2', tm) if TIMING else None
			return QtCore.QModelIndex() # breakpoint

		tm = _timing('index4', tm) if TIMING else None
##		if parent.isValid() and parent.column() != 0:
##			return QtCore.QModelIndex()
		#-----------------------------------------------------------------------
		if REDUCE_METHOD_CALLS:
			# The following duplicates the functionaliy of self.getItem(parent)
			# This is to avoid thousands of calls to Model.getItem
			if parent.isValid():
				parentItem = parent.internalPointer()
				if not parentItem:
					parentItem = self.rootItem
			else:
				parentItem = self.rootItem
			tm = _timing('index>parentItem', tm) if TIMING else None
			if REDUCE_METHOD_CALLS_assertions:
				assert parentItem is self.getItem(parent, 'index')
				tm = time.time()
		else:
			parentItem = self.getItem(parent, 'index')
		#-----------------------------------------------------------------------

		childItem = None
		if REDUCE_METHOD_CALLS:
			#-----------------------------------------------------------------------
			# The following duplicates the functionaliy of TreeItem.child
			# This is to avoid thousands of calls to parentItem.child(row)
			if parentItem.childItems:
				if row >= len(parentItem.childItems):  # ModelTest
					if not qgrid_config.MODELTEST:
						print 'Called Model.index() with too high row number (%i/%i)' \
						      % (row, len(parentItem.childItems))
					_timing('index3', tm) if TIMING else None
					return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint

				childItem = parentItem.childItems[row]
				tm = _timing('index>childItem', tm) if TIMING else None
				if REDUCE_METHOD_CALLS_assertions:
					assert childItem is parentItem.child(row)
					tm = time.time()
		else:
			childItem = parentItem.child(row)

		if childItem:
			if qshot.loggers.annoying_logging['Model.index']:
				self.__nag('index() return self.createIndex(%i, %i, %s)'%(row, colNum, childItem))
			index = self.createIndex(row, colNum, childItem)
			_timing('index>createIndex', tm) if TIMING else None
			return index

		if qshot.loggers.annoying_logging['Model.index']:
			self.__nag('index() return QtCore.QModelIndex()')
		index = QtCore.QModelIndex()# breakpoint
		if qshot.loggers.annoying_logging['Model.index']:
			self.__nag('index() done')
		_timing('index5', tm) if TIMING else None
		return index

	@timing2
	def parent(self, index):
		'''
		Returns the parent of the model item with the given index. If the item has
		no parent, an invalid ``QModelIndex`` is returned.

		``( const QModelIndex & index ) const``. Returns ``QModelIndex``.

		A common convention used in models that expose tree data structures is that
		only items in the first column have children. For that case, when
		reimplementing this function in a subclass the column of the returned
		``QModelIndex`` would be 0.

		When reimplementing this function in a subclass, be careful to avoid
		calling ``QModelIndex`` member functions, such as ``QModelIndex.parent()``,
		since indexes belonging to your model will simply call your implementation,
		leading to infinite recursion.

		http://qt-project.org/doc/qt-4.8/qabstractitemmodel.html#parent'''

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

		__logging = qshot.loggers.annoying_logging['Model.parent']
		tm = time.time() if TIMING else None
		if __logging:
			# insane amount of __logging due to lots of crashing when
			# performing removeRows
			nag = self.__nag
			self._call_counter['parent'] += 1
			count = self._call_counter['parent']
			nag('%i %s' % (count, index))
		# -------------------------------------------

		valid = False
		try:
			valid = index.isValid()
		except:
			nag('faen i svarte helvete')
			_timing('parent', tm) if TIMING else None
			return QtCore.QModelIndex()

		# ----------------------------------------------------------------------
		# avoid calls to self.getItem(index)
		if REDUCE_METHOD_CALLS:
			childItem = index.internalPointer()
			if not childItem:
				childItem = self.rootItem

			if not isinstance(childItem, TreeItem):
				message = 'WTF - childItem type: %s %s %s' \
					% (type(childItem), id(childItem), childItem)
				self.__critical(message)
				print 'TreeModelCore.parent', message
				_timing('parent', tm) if TIMING else None
				return QtCore.QModelIndex()
			if REDUCE_METHOD_CALLS_assertions:
				assert childItem is self.getItem(index)
		else:
			childItem is self.getItem(index)
		# ----------------------------------------------------------------------

		# avoid calls to TreeItem.parent, ie childItem.parent()
		if REDUCE_METHOD_CALLS:
			try:
				parentItem = childItem.parentItem
			except Exception as err:
				print 'childItem:', childItem
				print 'rootItem:', self.rootItem
				print 'itemData:', childItem.itemData
				print 'childItem.parentItem error:', err
				nag('%i b - fuck me' % count)
				_timing('parent', tm) if TIMING else None
				return QtCore.QModelIndex()
			if REDUCE_METHOD_CALLS_assertions:
				assert parentItem is childItem.parent()
		else:
			parentItem = childItem.parent()

		if parentItem == self.rootItem:
			if __logging: nag('%i c - parentItem==rootItem' % count)
			_timing('parent', tm) if TIMING else None
			return QtCore.QModelIndex()

		if not parentItem:
			if qsconfig.debugging.printInvalidParentItem and not qgrid_config.MODELTEST:
				print 'TreeModelCore.parent() - invalid parentItem'
			if __logging: nag('%i d - invalid parentItem' % count)
			_timing('parent', tm) if TIMING else None
			return QtCore.QModelIndex()

		# ----------------------------------------------------------------------

		if parentItem.parentItem != None: # reduces shitload of calls
			childNumber = parentItem.parentItem.childItems.index(parentItem)
			if __logging: nag('childNumber a: %i'%count)
		else:
			childNumber = 0
			if __logging: nag('childNumber b: 0')
##		assert parentItem.childNumber() == childNumber

		if __logging: nag('%i e1 - create index'%count)

		tmx = time.time() if TIMING else None
		index = self.createIndex(childNumber, 0, parentItem)
		_timing('parent>createIndex', tmx) if TIMING else None

		if __logging: nag('%i e2 - created index'%count)

		_timing('parent', tm) if TIMING else None
		return index

	PREVIOUS_GOT_ITEMS = [0 for x in range(1000)] # ooooh, is this the crash fix?

	@timing2
	def getItem(self, index, caller=''):
		""" Original Qt: ::

		    def getItem(self, index):
		        if index.isValid():
				   item = index.internalPointer()
				   if item:
				       return item
				return self.rootItem
		"""
##		# insane amount of logging due to lots of crashing when performing removeRows
##		logging = qshot.loggers.annoying_logging['Model.getItem']
##		if logging: self.__nag('Model.getItem()')

		if index and index.isValid():
			##if logging: self.__nag('Model.getItem() > index.internalPointer()')

			item = index.internalPointer()

			##if logging: self.__nag('%i a- item: %s' % (count, item))

			if item:
				##if logging: self.__nag('%i - index>item' % count)
				return item

		##if logging: self.__nag('%i - rootItem' % count)
		return self.rootItem



	def removeRows(self, position, rows, parent=QtCore.QModelIndex()): # qt unchanged
		'''On models that support this, removes ``count`` rows starting with the given
		row under parent parent from the model.

		``( int row, int count, const QModelIndex & parent = QModelIndex() )``.
		Returns ``bool``.

		http://developer.qt.nokia.com/doc/qt-4.8/qabstractitemmodel.html#removeRows
		'''
		self.__debug('')

		parentItem = self.getItem(parent)
		try:
			self.beginRemoveRows(parent, position, position + rows - 1)
		except Exception as err:
			print 'ERROR: Model.removeRows - ',err
		success = parentItem.removeChildren(position, rows)
		self.endRemoveRows()
		return success

	@timing2
	def rowCount(self, parent=None): # qt unchanged
		'''Number of rows. This DOES NOT count expanded rows, gotta fix???

		``( const QModelIndex & parent = QModelIndex() )``.
		Returns ``int``.
		'''
		# Where's this comment from?
		## When implementing a table based model, columnCount() should return 0
		## when the parent is valid.
##		tm = time.time() if TIMING else None
##		if qshot.loggers.annoying_logging['Model.rowCount']:
##			self.__nag(self._call_counter['rowCount'])
##			self._call_counter['rowCount'] += 1
##
##		parent = parent or QtCore.QModelIndex()
##		parentItem = self.getItem(parent)
##		count = parentItem.childCount()

		#-----------------------------------------------------------------------
		if REDUCE_METHOD_CALLS:
			# The following duplicates the functionaliy of self.getItem(parent)
			# This is to avoid thousands of calls to Model.getItem
			if parent and parent.isValid():
				parentItem = parent.internalPointer()
				if not parentItem:
					parentItem = self.rootItem
			else:
				parentItem = self.rootItem
			##tm = _timing('index>parentItem', tm) if TIMING else None
			if REDUCE_METHOD_CALLS_assertions:
				assert parentItem is self.getItem(parent, 'rowCount')
				tm = time.time()
		else:
			parentItem = self.getItem(parent, 'index')
		#-----------------------------------------------------------------------
		count = parentItem.childCount()

##		_timing('rowCount', tm) if TIMING else None
		return count


	@timing2
	def columnCount(self, parent=None):
		'''Returns the number of columns for the children of the given parent.'''
		# Where's this comment from?
		## When implementing a table based model, columnCount() should return 0
		tm = time.time() if TIMING else None
		if qshot.loggers.annoying_logging['Model.columnCount']:
			self.__nag(self._call_counter['columnCount'])
			self._call_counter['columnCount'] += 1

		parent = parent or QtCore.QModelIndex()
		_timing('columnCount', tm) if TIMING else None
		return self.rootItem.columnCount()

if qshot.PYSIDE_CRASH:
	_____________________KEEP_ALIVE__XxX__FUCK_YOU___________ = []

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
	             caller = '',
	             objectName = ''):
		if qshot.PYSIDE_CRASH:
			_____________________KEEP_ALIVE__XxX__FUCK_YOU___________.append(self)

		self.__debug('')
		#self.modelSortTaskBy = sortTasks
		self.DICT = self.__dict__
		self._initial_sort_done = False
		self.GROUPING_2015 = GROUPING_2015
		self.controller = controller

		super(TreeModel, self).__init__(parent)

		self.setObjectName(objectName+'-Model' or str(self))
		qtdb.monitor_qobject_lifetime(self, self.objectName())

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


	@timing2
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
		model_sort._doSort(self, parent, numcol, direction, is_summary_column)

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
	from controller import Controller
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
	import _ModelTest as m
	# ModelTest doesnt work w grouping
	#m.ModelTest(grid.model())
	grid.VIEW.closeEvent = lambda x: grid.settingsSave()

	widget = QtGui.QWidget()
	lay = QtGui.QVBoxLayout(widget)
	lay.addWidget(grid.gridView)

	butt = QtGui.QPushButton('Add Shit')
	lay.addWidget(butt)
	import qshot.qgrid.scratch as scratch

	def injectRow(*x):
		reload(scratch)
		scratch.injectRow(grid)
	butt.clicked.connect(injectRow)

	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(widget)
	widget.resize(400, 600)
	widget.show()
	app.exec_()
