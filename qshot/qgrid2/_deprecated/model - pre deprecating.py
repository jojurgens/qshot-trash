# OH BUT FUCK THIS, MAN


	"""
	def index(self, row, column, parent=QtCore.QModelIndex()):
		#print '   index', row
##		if not qsconfig.GROUPING3:
##		if parent.isValid() and parent.column() != 0:
##			print 'Model.index() - invalid 1'
##			return QtCore.QModelIndex() # breakpoint
##
##		if row < 0 or column < 0: # ModelTest
##			# Return empty index when called with negative row and column numbers.
##			# Negative numbers mean one thing in Python, another in Qt.
##			if not self._running_modelTest:
##				print 'Called Model.index() with negative numbers(%i/%i)' % (row, column)
##			return QtCore.QModelIndex() # breakpoint

##		if not qsconfig.GROUPING3:
##			##------------------------------------------------------------------
		# The following duplicates the functionaliy of self.getItem(parent)
		# This is to avoid thousands of calls to Model.getItem
##			if not parent.isValid():
##				return QtCore.QModelIndex()

		parentItem = parent.internalPointer() # parentItem is self.rootItem

		if not parentItem:
			parentItem = self.rootItem
		else:
			parentItem = parent.internalPointer()
			if not parentItem:
				parentItem = self.rootItem
		assert parentItem == self.getItem(parent)

##		if parentItem.ROOT:
##			print 'index(%s, %s)>parentItem root' % (row, column)
##		elif isinstance(parentItem, GroupItem):
##			print 'index(%s, %s)>parentItem group %s' % (row, column, parentItem.value)
##		else:
##			print 'index(%s, %s)>parentItem item %s' % (row, column, parentItem.code)


		#-----------------------------------------------------------------------

		# The following duplicates the functionaliy of TreeItem.child
		# This is to avoid thousands of calls to parentItem.child(row)
		if parentItem.childItems:
##			if not qsconfig.GROUPING3:
##				if row >= len(parentItem.childItems):  # ModelTest
##					if not self._running_modelTest:
##						print 'Called Model.index() with too high row number (%i/%i)' \
##						      % (row, len(parentItem.childItems))
##					return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint

			#if row >= len(parentItem.childItems):
			#	return QtCore.QModelIndex()
			if row >= len(parentItem.childItems):
				return QtCore.QModelIndex()
			childItem = parentItem.childItems[row]
			print '   index(%i) > childItem[%s]' % (row, childItem.ID)
			return self.createIndex(row, column, childItem)

##			if not qsconfig.GROUPING3 and childItem:
##				index = self.createIndex(row, column, childItem)
##				return index
##			else:
##				index = self.createIndex(row, column, childItem)
##				return index
##
##		if not qsconfig.GROUPING3 and parentItem.childItems:
##			index = QtCore.QModelIndex() # breakpoint
##		else:
##			index = QtCore.QModelIndex()
		return QtCore.QModelIndex()


	def parent(self, index):
##		if not qsconfig.GROUPING3:
##			if not index.isValid():
##				return QtCore.QModelIndex()

		# ----------------------------------------------------------------------
		# avoid calls to self.getItem(index)
		childItem = index.internalPointer()
		if not childItem:
			childItem = self.rootItem
		else:
			childItem

##		if not qsconfig.GROUPING3:
##			if not isinstance(childItem, TreeItem):
##				print 'WTF - childItem type: %s %s %s' \
##					% (type(childItem), id(childItem), childItem)
##				return QtCore.QModelIndex()
##			# ----------------------------------------------------------------------
##
##			# avoid calls to TreeItem.parent, ie childItem.parent()
##			try:
##				parentItem = childItem.parentItem
##			except Exception as err:
##				print 'childItem:', childItem
##				print 'rootItem:', self.rootItem
##				print 'itemData:', childItem.itemData
##				print 'childItem.parentItem error:', err
##				return QtCore.QModelIndex()
##
##			if parentItem is self.rootItem:
##				return QtCore.QModelIndex()
##		else:
		parentItem = self.getItem(index).parentItem
		assert parentItem is self.getItem(index).parentItem

##		if not qsconfig.GROUPING3:
##			if not parentItem:
##				if not self._running_modelTest:
##					print 'TreeModelCore.parent() - invalid parentItem'
##				return QtCore.QModelIndex()

		# ----------------------------------------------------------------------
		if not parentItem: # 2.4 hack
			return QtCore.QModelIndex()
		if parentItem.parentItem != None: # reduces shitload of calls
			childNumber = parentItem.parentItem.childItems.index(parentItem)
		else:
			childNumber = 0
##		assert parentItem.childNumber() == childNumber

		parentIndex = self.createIndex(childNumber, 0, parentItem)
##		print '      child: %i, childNumber: %i - parent: %i' \
##		      % (index.row(), childNumber, parentIndex.row())
		return parentIndex


	def getItem(self, index):
		if index.isValid():
			item = index.internalPointer()
			if item:
				return item
		return self.rootItem



	def rowCount(self, parent=None):
		#parent = parent or QtCore.QModelIndex()
		COUNT = -1
		if not parent:
			parentItem = None
			COUNT = len(self.rootItem.childItems)
		else:
			parentItem = parent.internalPointer()
			CounTIteM = parentItem

			if parentItem:
				if parentItem.isGroupingRow:
					COUNT = len(parentItem.childItems)
				else:
					COUNT = 0
			else:
				COUNT = len(self.rootItem.childItems)
		if parentItem:
			print parentItem.ID, '-',COUNT
		return COUNT
##			count = parentItem.childCount()
##			if parentItem.ROOT:
##				print 'rowCount A',
##			elif isinstance(parentItem, GroupItem):
##				print 'rowCount B',
##			else:
##				print 'rowCount C',
##		else:
##			#print 'rowCount D',
##			count = self.rootItem.childCount()
##			CounTIteM = self.rootItem
##		print count, CounTIteM is self.rootItem, isinstance(parentItem, GroupItem)
##		return count
"""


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
if TIMING:
	def _timing(what, tm):
		def print_line(timing, count, what):
			print what.ljust(20, '.') + str(count).rjust(6),'/', round(timing, 4)

		if TIMING:
			TIMING['count'] += 1
			TIMING[what][0] += 1
			TIMING[what][1] += time.time()-tm

			if TIMING['count'] % 50000 == 0:
				TIMING['count'] = 0
				print '-'*80
				prints = [(v[1],v[0],k) for k,v in TIMING.items() if k!='count' and v[1]]
				for timing, count, what in sorted(prints):
					print_line(timing, count, what)
				print TIMING['index1'],TIMING['index2'],TIMING['index3'],TIMING['index5'],'\n'
		return time.time()

class TreeItem(object):
	def __init__(self, data=None, parent=None, root=False,
	             columnNames=None, isGroupingRow=False):
		if not qsconfig.GROUPING2:
			if not data:
				raise TypeError('data not specified') # not touched
			if not parent and not root:
				raise TypeError('parent not specified') # not touched

			self.parentItem = parent
			self.itemData = data
			self.childItems = []

			self._asDict_ = {}
			self._sourceData_ = {}
			if root:
				self.ROOT = True

		else: # NEW STYLE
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
				self._sourceData = None if isGroupingRow else cellData._rowSourceData
			else:
				self._sourceData = None
			self.isGroupingRow = isGroupingRow
			self.itemDataDict = data


	def get(self, colname):
		'''Get the :class:`~qshot.qgrid.data.Cell` for given column name.'''
		#print 'TreeItem.get() is deprecated; use TreeItem.getCell()'
		entry = [e for e in self.itemData if e._columnConfig.code == colname]
		return entry and entry[0] or {}

	def getCell(self, column):
		'''Get the :class:`~qshot.qgrid.data.Cell` for given column name.'''
		if isinstance(column, QtCore.QModelIndex):
			return self.itemData[column.column()]
			#column = self.COLUMNS.getColName(index.column())
		elif isinstance(column, int):
			#column = self.COLUMNS.getColName(column)
			return self.itemData[column]

		# hmmm - bug 2014-10-29
		# what exactly should we do when this is called on a groupingRow?
		# it fails anyway, so whatever
		entry = [e for e in self.itemData \
		        if not e['isGroupingRow'] and e._columnConfig.code == column]
		return entry and entry[0] or {}

	def getValue(self, key):
		'''Gets the value for the current column. This is usually the same as the
		original source data, and equivalent to calling ``self.get(key)['value']``.

		Note that the value is not necessarily the same as ``value_display``
		(whatever is shown in the gui) or ``value_sort``. Use ``getDisplayValue()``
		and ``getSortlayValue()`` for those.

		This does not work with sourcedata keys that are not defined as a column.'''
		return self.get(key).get('value')

	def getDisplayValue(self, key, default=qshot.NO_VALUE):
		'''Get the text that is displayed in the gui.'''
		if key not in self.toDict():
			if default != qshot.NO_VALUE:
				return default
			else:
				raise KeyError(key)
		return self.get(key).get('value_display')

	def getSortValue(self, key, default=qshot.NO_VALUE):
		'''Get the text that is used when sorting the column.'''
		if key not in self.toDict():
			if default != qshot.NO_VALUE:
				return default
			else:
				raise KeyError(key)
		return self.get(key).get('value_sort')

	def cell(self, what):
		if isinstance(what, QtCore.QModelIndex):
			return what.internalPointer().itemData[what.column()]
		elif isinstance(what, int):
			return self.itemData[what]
		elif isinstance(what, basestring):
			return self.toDict()[what]
		else:
			raise TypeError('Argument must be QModelIndex, column number or column code')

	@_assertModelIndex
	def columnConfig(self, what):
		if self.isGroupingRow:
			return None
		return self.cell(what)._columnConfig

	def value(self, modelIndex):
		raise Exception('deprecated?')
#		return self.itemData[modelIndex.column()].value

	def toDict(self): # not touched
		'''Returns dict of cells keyed by column name'''
		return dict([(cell._column['name'],cell) for cell in self.itemData])


	def sourceData(self):
		return self.itemData[0]._rowSourceData

	def sourceData_JUST_ONE(self):
		return self.itemData[0]._rowSourceData

	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------

	def data(self, column): # qt unchanged
		# self.log3(loc=locals())
		return self.itemData[column]

	def child(self, row): # qt unchanged
		assert isinstance(row, int), 'Argument must be int'
		if row < 0: # ModelTest
			# Return empty index when called with negative numbers.
			# Negative numbers mean one thing in Python, another in Qt.
			return QtCore.QModelIndex()

		# self.counter_child += 1
		# self.log3(a="row='%s'"%row, message='calls: %i'%# self.counter_child)
		return self.childItems[row]

	def lastChild(self): # new
		# self.log3()
		return self.child(self.childCount()-1)

	def childCount(self): # qt unchanged
		# self.log3()
		return len(self.childItems)

	def childNumber(self): # qt unchanged  # not touched
		self.__debug('')
		if self.parentItem != None:
			return self.parentItem.childItems.index(self)
		return 0

	def columnCount(self): # qt unchanged
		# self.log3()
		return len(self.itemData)

	if qsconfig.GROUPING2:
		def insertChildren(self, item, parent=None, position=None):
			if position is None:
				position = parent.childCount()
			if position < 0 or position > len(self.childItems):
				return False

			#for row in range(count):
			self.childItems.insert(position, item)
			if parent:
				item.parentItem = parent
			return item
	else:
		def insertChildren(self, position, count, columnCount): # qt unchanged
			#self.log2(loc=locals())
			if position < 0 or position > len(self.childItems):
				return False

			for row in range(count):
				data = [None for v in range(columnCount)]
				item = TreeItem(data, self)
				self.childItems.insert(position, item)

			return True


	def insertColumns(self, position, columns): # qt unchanged
		#self.log2(loc=locals())
		if position < 0 or position > len(self.itemData):
			return False

		for column in range(columns):
			self.itemData.insert(position, None)

		for child in self.childItems:
			child.insertColumns(position, columns)

		return True

	def parent(self): # qt unchanged
		# self.log3()
		return self.parentItem

	def removeChildren(self, position, count): # qt unchanged
		#self.__debug('')
		if position < 0 or position + count > len(self.childItems):
			return False

		for row in range(count):
			self.childItems.pop(position)

		return True

	def removeColumns(self, position, columns): # qt unchanged
		#self.__debug('')
		if position < 0 or position + columns > len(self.itemData):
			return False

		for column in range(columns):
			self.itemData.pop(position)

		for child in self.childItems:
			child.removeColumns(position, columns)

		return True

	def setData(self, column, value): # qt unchanged
		# self.log3(loc=locals())
		if column < 0 or column >= len(self.itemData):
			return False

		self.itemData[column] = value
		if isinstance(value, dict):
			value

		# grouping trouble #4934
		if value['isGroupingRow']:
			self._sourceData = None
		else:
			self._sourceData_ = value._rowSourceData

		return True


class GroupItem(TreeItem):

	def __init__(self, *args, **kwargs):
		super(GroupItem, self).__init__(*args, **kwargs)
		self.value = self.itemData[0]['value']
		self._GROUP = self.value

class TreeModelCore(QtCore.QAbstractItemModel):

	__logname = 'qgrid.TreeModel'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	DATA_EDITED = QtCore.pyqtSignal(object, dict, object, int)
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
		tm = time.time() if TIMING else None

		if qshot.loggers.annoying_logging['Model.data']:
			self.__nag(self._call_counter['data'])
			self._call_counter['data'] += 1

		if not index.isValid():
			_timing('data', tm) if TIMING else None
			return None

		colNum = index.column()

		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.ToolTipRole,
				        Qt.DecorationRole):
			_timing('data', tm) if TIMING else None
			return None

		dark = self.dark

		#-----------------------------------------------------------------------
		# avoid thousands of calls to self.getItem
		## item = self.getItem(index) # qt
		if index.isValid():
			item = index.internalPointer()
			if not item:
				item = self.rootItem
		else:
			item = self.rootItem
		#-----------------------------------------------------------------------

		data = item.data(colNum)

		if not data:
			if role == Qt.DisplayRole:
				_timing('data', tm) if TIMING else None
				return '...'
			if role == Qt.EditRole:
				_timing('data', tm) if TIMING else None
				return ''
			_timing('data', tm) if TIMING else None
			return None

		# tooltip
		if role == Qt.ToolTipRole:
			if guiConfig.fancy_tooltip2:
				self.areaTip.showItemTip(self.VIEW, index)
			elif guiConfig.fancy_tooltip2:
				if data['_columnConfig']['showTooltip']:
					_timing('data', tm) if TIMING else None
					return data['tooltip']
			elif data['tooltip']:
				_timing('data', tm) if TIMING else None
				return data['tooltip']
			else:
				_timing('data', tm) if TIMING else None
				return ''

		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			_timing('data', tm) if TIMING else None
			return data['value_display']

		if role == Qt.EditRole:
			# The data to show when editing the field
			value = data.get('value_edit', data.get('value'))
			_timing('data', tm) if TIMING else None
			return value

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

		if role == Qt.FontRole: # why? probably bullshit
			font = QtGui.QFont()
			font.setPointSize(26)
			font.setBold(True)
			return font

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index) # TreeItem
		cell = treeItem.getCell(index)
		cellData = self.getItem(index).itemData[index.column()]

		newValue = cell.validate(newValue)

		if cellData['value_edit'] == newValue:
			return False

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by someone...?
		self.__signal('emit DATA_EDITED')
		self.DATA_EDITED.emit(cellData._columnConfig,  cellData._rowSourceData,
				              newValue, int(time.time()))

		# todo: wait for ok signal from EntityPage, *then* do the insert?

		# todo: Somehow pass this to Data so it can construct the value_display
		# properly? nah, just reload whole page? That sucks too, man.

		# task deprecate
		# TODO: Set value here; Wait for signal when thing is saved for real
		if cellData._columnConfig.datatype not in ('task', 'task2'):
			# todo: Need setValue method on cell that can take value as argument
			cell.value = newValue
			cell.set_data()
			self.dataChanged.emit(index, index)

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
		* 7: 'TextAlignmentRole'	  The alignment of the text for items rendered with the default delegate. (Qt::AlignmentFlag)
		* 8: 'BackgroundRole'	      The background brush used for items rendered with the default delegate. (QBrush)
		* 9: 'ForegroundRole'	      The foreground brush (text color, typically) used for items rendered with the default delegate. (QBrush)
		* 10: 'CheckStateRole'	  This role is used to obtain the checked state of an item. (Qt::CheckState)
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

			if name in ('Cleanup', 'Comp', 'FX', 'comments', 'comments_cleanup', 'take_notes'):
				if name=='Cleanup':
					return QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\tasks\cleanup_12")

				elif name=='Comp':
					return QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\tasks\comp_12.png")

				elif name=='FX':
					return QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\tasks\fx_12.png")

				else:
					return QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\view\comments.png")

		if role in (Qt.ToolTipRole, Qt.ToolTipRole):
			return self.COLUMNS._columns_[section]['tooltip']



	def index(self, row, column, parent=QtCore.QModelIndex()): # qt unchanged
		'''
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
		'''
		tm = time.time() if TIMING else None

		if not qsconfig.GROUPING3:
			if qshot.loggers.annoying_logging['Model.index']:
				#self.__nag('%i - index(%i, %i, %s)' % (self._call_counter['index'],row, column, parent))
				self._call_counter['index'] += 1

			if parent.isValid() and parent.column() != 0:
				if qshot.loggers.annoying_logging['Model.index']:
					self.__nag('invalid index')
				_timing('index1', tm) if TIMING else None
				print 'invalid 1'
				return QtCore.QModelIndex() # breakpoint

			if row < 0 or column < 0: # ModelTest
				# Return empty index when called with negative row and column numbers.
				# Negative numbers mean one thing in Python, another in Qt.
				if not self._running_modelTest:
					print 'Called Model.index() with negative numbers(%i/%i)' % (row, column)
				if qshot.loggers.annoying_logging['Model.index']:
					self.__nag('index() negative row and column numbers')
				_timing('index2', tm) if TIMING else None
				return QtCore.QModelIndex() # breakpoint

			tm = _timing('index4', tm) if TIMING else None


		if not qsconfig.GROUPING3:
			##-----------------------------------------------------------------------
			## The following duplicates the functionaliy of self.getItem(parent)
			## This is to avoid thousands of calls to Model.getItem
			parentItem = parent.internalPointer()
			if parentItem is not None: # parent.isValid()
				parentItem = parent.internalPointer()
				if not parentItem:
					parentItem = self.rootItem
			else:
				parentItem = self.rootItem
			tm = _timing('index>parentItem', tm) if TIMING else None
		else:
			parentItem = self.getItem(parent)

		#-----------------------------------------------------------------------

		# The following duplicates the functionaliy of TreeItem.child
		# This is to avoid thousands of calls to parentItem.child(row)
		if parentItem.childItems:
			if not qsconfig.GROUPING3:
				if row >= len(parentItem.childItems):  # ModelTest
					if not self._running_modelTest:
						print 'Called Model.index() with too high row number (%i/%i)' \
						      % (row, len(parentItem.childItems))
						self.__nag('Called Model.index() with too high row number (%i/%i)' \
						      % (row, len(parentItem.childItems)))
					_timing('index3', tm) if TIMING else None
					return QtCore.QModelIndex() # this shouldnt happen, but avoid IndexError - breakpoint

			childItem = parentItem.childItems[row]
			tm = _timing('index>childItem', tm) if TIMING else None

			if not qsconfig.GROUPING3 and childItem:
				if qshot.loggers.annoying_logging['Model.index']:
					self.__nag('index() return self.createIndex(%i, %i, %s)'%(row, column, childItem))
				index = self.createIndex(row, column, childItem)
				_timing('index>createIndex', tm) if TIMING else None
				return index

		if qshot.loggers.annoying_logging['Model.index']:
			self.__nag('index() return QtCore.QModelIndex()')
		index = QtCore.QModelIndex()# breakpoint
		if qshot.loggers.annoying_logging['Model.index']:
			self.__nag('index() done')
		_timing('index5', tm) if TIMING else None
		return index


	def insertColumns(self, colnum, count, parent=QtCore.QModelIndex()): # qt unchanged
		'''Inserts ``count`` new columns into the model before the given ``colnum`` number.
		The items in each new column will be children of the item represented by the
		parent model index.

		:param int colnum:
		:param int count:
		:param QModelIndex parent:

		Returns ``bool``

		http://qt-project.org/doc/qt-4.8/qabstractitemmodel.html#insertColumns
		'''
		self.__debug('')

		self.beginInsertColumns(parent, colnum, colnum + count - 1)
		success = self.rootItem.insertColumns(colnum, count)
		self.endInsertColumns()
		return success


	def insertRows(self, position, rows, parent=QtCore.QModelIndex()): # qt unchanged
		'''
		Insert ``count`` rows into the model before the given row. Items in the new row
		will be children of the item represented by the parent model index.

		``( int row, int count, const QModelIndex & parent = QModelIndex() )``. Returns ``bool``.

		http://qt-project.org/doc/qt-4.8/qabstractitemmodel.html#insertRows
		'''
		self.__debug('')

		parentItem = self.getItem(parent)
		self.beginInsertRows(parent, position, position + rows - 1)
		item = parentItem.insertChildren(position, rows,
				                            self.rootItem.columnCount())
		self.endInsertRows()
		return item is not None


	def parent(self, index): # qt unchanged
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
		logging = qshot.loggers.annoying_logging['Model.parent']
		if not qsconfig.GROUPING3:
			tm = time.time() if TIMING else None
			if logging:
				# insane amount of logging due to lots of crashing when performing removeRows
				nag = self.__nag
				self._call_counter['parent'] += 1
				count = self._call_counter['parent']
				nag('%i %s' % (count, index))

			valid = False
			try:
				valid = index.isValid()
			except:
				nag('faen i svarte helvete')
				_timing('parent', tm) if TIMING else None
				return QtCore.QModelIndex()

		# ----------------------------------------------------------------------
		# avoid calls to self.getItem(index)
		childItem = index.internalPointer()
		if not childItem:
			childItem = self.rootItem
		else:
			childItem

		if not qsconfig.GROUPING3:
			if not isinstance(childItem, TreeItem):
				message = 'WTF - childItem type: %s %s %s' \
					% (type(childItem), id(childItem), childItem)
				self.__critical(message)
				print 'TreeModelCore.parent', message
				_timing('parent', tm) if TIMING else None
				return QtCore.QModelIndex()
			# ----------------------------------------------------------------------

			# avoid calls to TreeItem.parent, ie childItem.parent()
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

			if parentItem == self.rootItem:
				if logging:
					nag('%i c - parentItem==rootItem' % count)
				_timing('parent', tm) if TIMING else None
				return QtCore.QModelIndex()
		else:
			item = self.getItem(index)
			parentItem = item.parentItem

		if not qsconfig.GROUPING3:
			if not parentItem:
				if qsconfig.IS_DEV and not self._running_modelTest:
					print 'TreeModelCore.parent() - invalid parentItem'
				if logging:
					nag('%i d - invalid parentItem' % count)
				_timing('parent', tm) if TIMING else None
				return QtCore.QModelIndex()

		# ----------------------------------------------------------------------

		if parentItem.parentItem != None: # reduces shitload of calls
			childNumber = parentItem.parentItem.childItems.index(parentItem)
			if logging:
				nag('childNumber a: %i'%count)
		else:
			childNumber = 0
			if logging:
				nag('childNumber b: 0')
##		assert parentItem.childNumber() == childNumber

		if logging: nag('%i e1 - create index'%count)

		tmx = time.time() if TIMING else None
		index = self.createIndex(childNumber, 0, parentItem)
		_timing('parent>createIndex', tmx) if TIMING else None

		if logging: nag('%i e2 - created index'%count)

		_timing('parent', tm) if TIMING else None
		return index


	def getItem(self, index):
		tm = time.time() if TIMING else None
		if not qsconfig.GROUPING3:
			logging = qshot.loggers.annoying_logging['Model.getItem']
			if logging:
				# insane amount of logging due to lots of crashing when performing removeRows
				self._call_counter['getItem'] += 1
				count = self._call_counter['getItem']
				self.__nag(count)

		if index.isValid():
			if logging:
				self.__nag('%i a - index.internalPointer()' % count)

			item = index.internalPointer()

			if logging:
				self.__nag('%i a- item: %s' % (count, item))

			if item:
				if logging:
					self.__nag('%i - index>item' % count)
				return item

		if logging:
			self.__nag('%i - rootItem' % count)

		_timing('getItem', tm) if TIMING else None
		return self.rootItem


	def removeColumns(self, position, count, parent=QtCore.QModelIndex()): # qt unchanged - todo: Wrong arg names?
		'''
		On models that support this, removes *count* columns starting with the given
		*column* under *parent* from the model.

		``( int row, int count, const QModelIndex & parent = QModelIndex() )``.
		Returns ``bool``.

		:param int position:
		:param int columns:
		:param QModelIndex parent:
		:return bool:

		Returns true if the columns were successfully removed; otherwise returns false.

		http://developer.qt.nokia.com/doc/qt-4.8/qabstractitemmodel.html#removeColumns
		'''
		self.__debug('')

		self.beginRemoveColumns(parent, position, position + count - 1)
		success = self.rootItem.removeColumns(position, count)
		self.endRemoveColumns()

		if self.rootItem.columnCount() == 0:
			self.removeRows(0, self.rowCount())

		return success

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


	def rowCount(self, parent=None): # qt unchanged
		'''Number of rows. This DOES NOT count expanded rows, gotta fix???

		``( const QModelIndex & parent = QModelIndex() )``.
		Returns ``int``.
		'''
		if not qsconfig.GROUPING3:
			# Where's this comment from?>
			# When implementing a table based model, columnCount() should return 0
			# when the parent is valid.
			tm = time.time() if TIMING else None
			if qshot.loggers.annoying_logging['Model.rowCount']:
				self.__nag(self._call_counter['rowCount'])
				self._call_counter['rowCount'] += 1

		parent = parent or QtCore.QModelIndex()
		parentItem = parent.internalPointer()#self.getItem(parent)
		if parentItem:
			count = parentItem.childCount()
		else:
			count = self.rootItem.childCount()

		_timing('rowCount', tm) if TIMING else None
		return count


	def columnCount(self, parent=None):
		'''Returns the number of columns for the children of the given parent.

		``( const QModelIndex & parent = QModelIndex() )``.
		Returns ``int``.'''
		#self.log2(c='TreeModelCore', a='parent=%s' % parent)
		#When implementing a table based model, columnCount() should return 0 when the parent is valid.
		tm = time.time() if TIMING else None
		if qshot.loggers.annoying_logging['Model.columnCount']:
			self.__nag(self._call_counter['columnCount'])
			self._call_counter['columnCount'] += 1

		parent = parent or QtCore.QModelIndex()
		_timing('columnCount', tm) if TIMING else None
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
		self._running_modelTest = False
		self.GROUPING_2015 = GROUPING_2015
		self.ORIG_ROWS_NO_GROUP = None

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
		self.rows = sdict()

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		self.rootItem = TreeItem(headers, root=True)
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
		self.modelGroupBy2 = grouping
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

		if self.modelGroupBy2:
			# this sorts the groups themselves, not the rows.
			groupChildrenSorted = {}
			childItems = sorted(self.rootItem.childItems, key=lambda x:x.groupSortValue)
			self.rootItem.childItems = childItems
			for x in self.rootItem.childItems:
				print x.groupSortValue, x.itemData[0]['value']



	def setupModelData_addGroupRow(self, groupValue, groupSortValue,
	                               count, columnNames, parents, childItems):
		if qsconfig.debug['reload_model_sort']: reload(model_sort)
		return model_sort.setupModelData_addGroupRow(self, groupValue, groupSortValue,
		                                             count, columnNames, parents,
		                                             childItems=childItems)


	def setupModelData_addRow(self, rowData, parent, columnNames,
	                          isGroupingRow, groupSortValue=None):#, key):
		import qshot.qgrid.model_sort as model_sort
		if qsconfig.debug['reload_model_sort']: reload(model_sort)
		return model_sort.setupModelData_addRow(self, rowData, parent, columnNames,
		                                        isGroupingRow, groupSortValue)


	def setSortConfig(self, key, value):
		self.modelSortConfig[key] = value


	def sort(self, numcol, order=None, _initial_sort=False):
		"""Sort model by given column number."""
		#key = key and str(key) or None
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

		if self.modelGroupBy2:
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
		qshot.qgrid.model_sort._doSort(self, parent, numcol, direction, is_summary_column)

##	def findRows(self, key, value):
##		# this is shit; won't find collapsed rows
##		indexes = []
##		for i in range(self.rowCount()):
##			index = self.index(i, 0)
##			data = index.internalPointer().sourceData()
##			if data.get(key) == value:
##				indexes.append(index)
##		return indexes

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
	from qshot.qgrid.controller import Controller
	DATA = [{'a': 'Char', 'b': 'Larry',    'c': 'Final'},
	        {'a': 'Char', 'b': 'Bunny',    'c': 'In Progress'},
	        {'a': 'Char', 'b': 'Benny',    'c': 'Not Started'},
	        {'a': 'Char', 'b': 'Bobby',    'c': 'In Progress'},
	        {'a': 'Char', 'b': 'Billy',    'c': 'Final'},
	        {'a': 'Prop', 'b': 'House',    'c': 'Final'},
	        {'a': 'Prop', 'b': 'AnalPlug', 'c': 'Not Started'},
	        {'a': 'Prop', 'b': 'Thing',    'c': 'Not Started'},
	        {'a': 'Prop', 'b': 'Stuff',    'c': 'In Progress'},
	        {'a': 'Set',  'b': 'House',    'c': 'In Progress'},
	        {'a': 'Set',  'b': 'Car',      'c': 'In Progress'},
	        {'a': 'Set',  'b': 'Boat',     'c': 'Final'}]
	for i, row in enumerate(DATA):
		row['SORT_FIELD'] = i
		row['id'] = i

	grid = Controller(None,
		              lazy = False,
		              name = 'asdfasf',
	                  #grouping_NEW_CONFIG = 'a',
		              app_id_REFACTOR_2015 = ['asdsddasd', 'dsaas'],
		              columnConfig = [{'code': 'id', 'private':True},
	                                  {'code': 'a', 'nicename':'Type'},
	                                  {'code': 'b', 'nicename':'Name'},
	                                  {'code': 'c', 'nicename':'Status'}],
		              data = DATA)
	import qshot.qgrid._ModelTest as m
	# ModelTest doesnt work w grouping
	#m.ModelTest(grid.model())
	grid.gridView.move(1000,100)
	grid.gridView.resize(250,380)
	grid.gridView.show()
	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(grid.gridView)

	grid.VIEW.closeEvent = lambda x: grid.settingsSave()
	app.exec_()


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


