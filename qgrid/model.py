import time
import datetime as dt
from _import_modules import *
import _import_modules as QGRID_CONFIG
import qshot.config as qsconfig
import qshot.qgrid.config as QGRID_CONFIG2
import qshot.config_tasks as config_tasks
from qshot.lib.helpers import str_plural
from columns import *
from qshot.lib.dicts import sdict
import qshot.loggers
import qshot.qgrid.model_sort as model_sort

RELOAD_SORT = False

DEFAULT_COLNUM = 1

def _assertModelIndex(func):
	def wrapper(slef, index):
		if not isinstance(index, QtCore.QModelIndex):
			raise TypeError('Argument must be instance of QModelIndex')
		return func(slef, index)
	return wrapper

##def assert_type(*expected):
##	def real_decorator(function):
##		def wrapper(*args, **kwargs):
##			funny_stuff()
##			something_with_argument(argument)
##			function(*args, **kwargs)
##			more_funny_stuff()
##		return wrapper
##	return real_decorator


class TreeItem(object):
	def __init__(self, data, parent=None, root=False):
		#self.log2(loc=locals())
		if not data:
			raise TypeError('data not specified') # not touched
		if not parent and not root:
			raise TypeError('parent not specified') # not touched

		self.parentItem = parent
		self.itemData = data
		self.childItems = []

		self._asDict_ = {}
		self._sourceData_ = {}


	def get(self, colname):
		'''Get the :class:`~qshot.qgrid.data.Cell` for given column name.'''
		#print 'TreeItem.get() is decrepated; use TreeItem.getCell()'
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
		entry = [e for e in self.itemData if e._columnConfig.code == column]
		return entry and entry[0] or {}

	def getValue(self, key):
		'''Gets the value for the current column. This is usually the same as the
		original source data, and equivalent to calling ``self.get(key)['value']``.

		Note that the value is not necessarily the same as ``value_display``
		(whatever is shown in the gui) or ``value_sort``. Use ``getDisplayValue()``
		and ``getSortlayValue()`` for those.

		This does not work with sourcedata keys that are not defined as a column.'''
		return self.get(key).get('value')

	def getDisplayValue(self, key, default=-666):
		'''Get the text that is displayed in the gui.'''
		if key not in self.toDict():
			if default != -666:
				return default
			else:
				raise KeyError(key)
		return self.get(key).get('value_display')

	def getSortValue(self, key, default=-666):
		'''Get the text that is used when sorting the column.'''
		if key not in self.toDict():
			if default != -666:
				return default
			else:
				raise KeyError(key)
		return self.get(key).get('value_sort')
		#return self.get(key)['value_display']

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
##		if isinstance(what, QtCore.QModelIndex):
##			return self.cell(modelIndex)._columnConfig
##		elif isinstance(what, int):
##			return self.itemData[what]._column

	#@_assertModelIndex
	def value(self, modelIndex):
		raise Exception('decrepated?')
#		return self.itemData[modelIndex.column()].value

	def toDict(self): # not touched
		'''Returns dict of cells keyed by column name'''
		return dict([(cell._column['name'],cell) for cell in self.itemData])

	#def rowSourceData(self):
	def sourceData(self):
		return self.itemData[0]._rowSourceData

	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------
	# --------------------------------------------------------------------------

	def data(self, column): # qt unchanged
		# self.log3(loc=locals())
		return self.itemData[column]

	def child(self, row): # qt unchanged
		assert isinstance(row, int), 'Argument must be int'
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

		self._asDict_[value._columnConfig.code] = value
		self._sourceData_ = value._rowSourceData

		return True


##import inspect
##members = inspect.getmembers(TreeItem, predicate=inspect.ismethod)
##for name, method in members:
##	doc = method.__doc__
##	if doc:
##		print name, method, method.__doc__



class TreeModelCore(QtCore.QAbstractItemModel):

	__logname = 'qgrid.TreeModel'
	#__info    = qshot.loggers.register_logger(__logname).info
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	DATA_EDITED = QtCore.pyqtSignal(object, dict, object, int)
	DATA_SORTED = QtCore.pyqtSignal(int, int, str)

	def data(self, index, role):
		'''Returns the data for the given ``role`` (*Qt.DisplayRole*) for the grid
		``Cell`` referred to by the ``index`` (*QModelIndex*).

		This only implements ``Qt.DisplayRole`` and ``Qt.EditRole``. All other
		functionality (colors, fonts, aligment, etc) that is usually handled by
		this method are implemented in the delegates.
		'''
		if qshot.loggers.annoying_logging['Model.data']:
			self.__nag(self._call_counter['data'])
			self._call_counter['data'] += 1

		if not index.isValid(): # qt
			return None

		colNum = index.column()


##		if role not in (Qt.DisplayRole,
##				        Qt.EditRole,
##				        Qt.FontRole,
##				        Qt.TextAlignmentRole,
##				        Qt.BackgroundRole,
##				        Qt.ForegroundRole,
##				        Qt.ToolTipRole,
##				        Qt.DecorationRole,
##				        Qt.SizeHintRole,
##				        Qt.CheckStateRole):
		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.ToolTipRole,
				        Qt.DecorationRole):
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

		if not data or data=='[No data]': # probably new row
			if role == Qt.DisplayRole:
				return '...'
			if role == Qt.EditRole:
				return ''
			return None

		# font
##		if role == Qt.FontRole:
##			return data['font']

		"""
		if role == Qt.TextAlignmentRole:
			return data['align']

		if role == Qt.DecorationRole:# and data['icon']:
			# Load image. Note that this is never reached (model.data is never
			# called with DecorationRole) if there's an image delegate for the
			# column in question
			return data['icon']

		# thumbnail size
		if role==Qt.SizeHintRole:
			return QtCore.QSize(60, 20)
		"""


		"""
		# Disable rows - VERY temp hack: if enableRow checkBox is off, disable row
		# maybe: checkBox ALWAYS in first column
		# use enableRow flag - maybe have list of rows, but prolly gotta update on sorting
		rowEnabled = True
		if role in (Qt.BackgroundRole, Qt.ForegroundRole):
			if self.config['rowCheckBox'] and colNum != 0 \
			   and index.internalPointer().itemData[0][TEXTKEY] is False:
				rowEnabled = False
			# do not disable enable checkbox column or thumbnail column
		"""


##		# text color
##		if role == Qt.ForegroundRole:
##			#if not rowEnabled:
##			#	return (QGRID_CONFIG.namedColors['lightGray'],QGRID_CONFIG.namedColors['darkGray'])[dark]
##
##			if data['textColor']:
##				return data['textColor'][dark]
##			else:
##				return None


##		# cell color
##		if role == Qt.BackgroundRole:
##			# if standard theme, Qt figures out the colors on its own
##			# If dark theme, return alternating dark and darker colors
##			rowNum = index.row()
##			if data['backgroundColor']:
##				if rowNum%2==0:
##					return data['backgroundColor'][0][dark]#return QtGui.QBrush(QtGui.QColor(*data['backgroundColor'][0][dark]))
##				else:
##					return data['backgroundColor'][1][dark]#return QtGui.QBrush(QtGui.QColor(*data['backgroundColor'][1][dark]))
##
##			elif dark:
##				if rowNum%2==0:
##					return QGRID_CONFIG2.colors['rowDark']
##				else:
##					return QGRID_CONFIG2.colors['rowLight']

		# tooltip
		if role == Qt.ToolTipRole:
			#self.underCursor

			if QGRID_CONFIG2.fancy_tooltip:
				self.areaTip.showItemTip(self.VIEW, index)
			elif QGRID_CONFIG2.fancy_tooltip2:
				if data['_columnConfig']['showTooltip']:
					return data['tooltip']
			else:
				return data['tooltip']
##			if callable(data['tooltip']):
##				# For time consuming operations, Data may simply set a fields's
##				# config to a function, so that we delay it until it is actually
##				# requested. This speeds up the initial load.
##				value = data['tooltip'](data['value'])
##				# The result of the function call is used from this point on,
##				# until Data is refreshed.
##				data['tooltip'] = value
##			return data['tooltip']

		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			return data['value_display']

		if role == Qt.EditRole:
			# The data to show when editing the field
			#return QtCore.QVariant(data['value_edit'])
			return data.get('value_edit')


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

##		colName = self.COLUMNS.getColName(index.column())
##		#if colName == 'create':
##		if role == Qt.CheckStateRole:
##			# toggle True/False on original data; set checkBox state to corresponding
##			data = index.internalPointer().itemData[index.column()]
##			data[TEXTKEY] = (True, False)[data[TEXTKEY]]
##			value = _QVariant(Qt.Checked) \
##				if index.data(Qt.EditRole).toBool() \
##				else _QVariant(Qt.Unchecked)
##			self.dataChanged.emit(index, index)
##			return True # darnit, alwasy return True!

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index) # TreeItem
		cell = treeItem.getCell(index)
		cellData = self.getItem(index).itemData[index.column()]

		newValue = cell.validate(newValue)

		if cellData['value_edit'] == newValue:
			return False

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by
		# EntityPage._on_data_changed.
		self.__signal('emit DATA_EDITED')
		self.DATA_EDITED.emit(cellData._columnConfig,  cellData._rowSourceData,
				              newValue, int(time.time()))

		# todo: wait for ok signal from EntityPage, *then* do the insert?

		# todo: Somehow pass this to Data so it can construct the value_display
		# properly? nah, just reload whole page? That sucks too, man.

		# task decrepate
		# TODO: Set value here; Wait for signal when thing is saved for real
		if cellData._columnConfig.datatype not in ('task', 'task2'):
			# todo: Need setValue method on cell that can take value as argument
			cell.value = newValue
			cell.set_data()
##			cellData.update({
##				'value': newValue,
##				'value_display': unicode(newValue), # setter!
##				'value_edit': newValue,
##				'value_sort': newValue
##			})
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

		if qshot.loggers.annoying_logging['Model.flags']:
			self.__nag(self._call_counter['flags'])
			self._call_counter['flags'] += 1

		if not index.isValid():
			#prinxt '0 - invalid index'
			return 0

		data = index.internalPointer().itemData[0]
# todo: fix or remove row checkbox
##			if self.config['rowCheckBox']\
##			   and index.column() != 0\
##			   and data and data[TEXTKEY] is False: # create
##				rowDisabled = True
##
##			if rowDisabled:
##				return Qt.ItemIsUserCheckable | Qt.ItemIsSelectable | Qt.ToolTip | Qt.ItemIsEditable

##		# VERY temp hack: if enableRow checkBox is off, disable row
##		# use enableRow flag - maybe have list of rows, but prolly gotta update on sorting
##		if self.config['rowCheckBox'] and index.column()!=0 \
##		   and index.internalPointer().itemData[0][TEXTKEY] is False:
##			return Qt.ItemIsUserCheckable | Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ToolTip

		#return Qt.ItemIsUserCheckable
		value = Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
			Qt.ItemIsSelectable | Qt.ToolTip
		#prinxt value
		return value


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
		if qshot.loggers.annoying_logging['Model.headerData']:
			self.__nag(self._call_counter['headerData'])
			self._call_counter['headerData'] += 1

		columnConfig = self.COLUMNS._columns_[section]
		name = columnConfig['name']

		if role==Qt.DisplayRole:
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
		if qshot.loggers.annoying_logging['Model.index']:
			self.__nag(self._call_counter['index'])
			self._call_counter['index'] += 1

		if parent.isValid() and parent.column() != 0:
			return QtCore.QModelIndex()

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

		# The following duplicates the functionaliy of TreeItem.child
		# This is to avoid thousands of calls to parentItem.child(row)
		childItem = parentItem.childItems[row]
		if childItem:
			return self.createIndex(row, column, childItem)
		else:
			return QtCore.QModelIndex()



	def insertColumns(self, colnum, count, parent=QtCore.QModelIndex()): # qt unchanged
		'''Inserts ``count`` new columns into the model before the given ``column``.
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
		success = parentItem.insertChildren(position, rows,
				                            self.rootItem.columnCount())
		self.endInsertRows()
		return success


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
			return QtCore.QModelIndex()

		# ----------------------------------------------------------------------
		# avoid calls to self.getItem(index)
		childItem = index.internalPointer()
		if not childItem:
			childItem = self.rootItem

		if not isinstance(childItem, TreeItem):
			message = 'WTF - childItem type: %s %s %s' \
				% (type(childItem), id(childItem), childItem)
			self.__critical(message)
			print 'TreeModelCore.parent', message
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
			return QtCore.QModelIndex()

		if parentItem == self.rootItem:
			if logging:
				nag('%i c - parentItem==rootItem' % count)
			return QtCore.QModelIndex()

		if not parentItem:
			print 'TreeModelCore.parent() - invalid parentItem'
			if logging:
				nag('%i d - invalid parentItem' % count)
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
		#assert parentItem.childNumber() == childNumber

		if logging: nag('%i e1 - create index'%count)
		index = self.createIndex(childNumber, 0, parentItem)
		if logging: nag('%i e2 - created index'%count)
		return index


	def getItem(self, index):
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


##	if qsconfig.PERSIST_MODEL:
##		def removeRows(self, position, rows, parent=QtCore.QModelIndex()): # qt unchanged
##			'''On models that support this, removes ``count`` rows starting with the given
##			row under parent parent from the model.
##
##			``( int row, int count, const QModelIndex & parent = QModelIndex() )``.
##			Returns ``bool``.
##
##			http://developer.qt.nokia.com/doc/qt-4.8/qabstractitemmodel.html#removeRows
##			'''
##			self.__debug('')
##			self.layoutAboutToBeChanged.emit()
##
##			try:
##				self.__debug('beginRemoveRows %s, %i, %i' \
##							 % (parent, position, position + rows - 1))
##				self.beginRemoveRows(parent, position, position + rows - 1)
##			except Exception as err:
##				print 'ERROR: Model.removeRows - ',err, position, rows, position + rows
##
##			parentItem = self.getItem(parent)
##			self.__debug('parentItem.removeChildren - position: %i, %i rows'\
##						 % (position, rows))
##			success = parentItem.removeChildren(position, rows)
##
##			self.__debug('endRemoveRows')
##			self.endRemoveRows()
##
##			return success
##	else:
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
		# Wheres this comment from?>
		# When implementing a table based model, columnCount() should return 0
		# when the parent is valid.

		if qshot.loggers.annoying_logging['Model.rowCount']:
			self.__nag(self._call_counter['rowCount'])
			self._call_counter['rowCount'] += 1

		parent = parent or QtCore.QModelIndex()
		parentItem = self.getItem(parent)
		count = parentItem.childCount()
		#prinxt 'rowCount', count
		return count


	def columnCount(self, parent=None):
		'''Returns the number of columns for the children of the given parent.

		``( const QModelIndex & parent = QModelIndex() )``.
		Returns ``int``.'''
		#self.log2(c='TreeModelCore', a='parent=%s' % parent)
		#When implementing a table based model, columnCount() should return 0 when the parent is valid.
		if qshot.loggers.annoying_logging['Model.columnCount']:
			self.__nag(self._call_counter['columnCount'])
			self._call_counter['columnCount'] += 1

		parent = parent or QtCore.QModelIndex()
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
	#show_tooltip = QtCore.

	def __init__(self,
		         controller,
		         data,
		         columns,
		         groupConfig='',
		         sortConfig='',
		         modelGroupByFORFUCKSSAKE = '',
		         parent=None,
		         darkScheme = False):

		#self.modelSortTaskBy = sortTasks
		self._initial_sort_done = False
		#self.VIEW = controller.VIEW

##		if not sortBy:
##			sortColumn = columns.get('name', columns.get('code', columns.get(0)))
##			sortBy = sortColumn['num'], Qt.AscendingOrder, None

		super(TreeModel, self).__init__(parent)

##		self.__critical("data<len: %s>, groupBy='%s', sortBy='%s', parent=%s, **kwargs" % (data and len(data) or 0, groupBy, sortBy, parent))

		self.config = {
			'rowCheckBox': True,
			#'doubleHeader': doubleHeader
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

		#self.thumbnails = {}
		self.groupable = True
		self.modelGroupBy = modelGroupByFORFUCKSSAKE
		#@self.modelSortBy = sortBy# or sortBy_default
		self.modelSortConfig = sortConfig#self.setSorting(columns=columns,
		#sortConfig=sortConfig)# or sortBy_default
		self.dark = darkScheme
		self.underCursor = None

		self._initModel(columns, data)


	def _initModel(self, columns, data):
		'''Rebuilds the model (self.rootItem and its children) when grouping changes
		and buncha other stuff'''
		self.__debug('')
		self.rows = sdict()

		#if groupBy:
		#	self.modelGroupBy = groupBy
		#self.modelGroupBy = None
		#self.headers =

		self.DATA = data
		self.COLUMNS = columns

		headers = self.COLUMNS.getColumnNames()
		self.rootItem = TreeItem(headers, root=True)
		self.setupModelData()


	def clear(self, emitLayoutChanged=True):
		# this probably doesnt solve the crash problem
		self.removeRows(0, self.rowCount())
		self.rows = sdict()
		self.rootItem.childItems = []

		if emitLayoutChanged:
			self.layoutChanged.emit()


	def setGrouping(self, colname):
		self.clear(emitLayoutChanged=False)
		self.modelGroupBy = colname
		self.setupModelData()

		sort = self.modelSortConfig
		self.sort(sort['num'], sort['direction'])


	def setupModelData(self):#, data, parent):
		'''Takes the original data in self.DATA and sets it up with the grouping it
		will be shown with.'''
		self.__debug('')
		import qshot.qgrid.model_sort as model_sort
		if RELOAD_SORT: reload(model_sort)
		model_sort.setupModelData(self)




##		self.beginInsertRows(self.index(0, 0), 0, 0)
##		self.endInsertRows()


	def setupModelData_addGroupRow(self, groupValue, count, columnNames, parents):
		if RELOAD_SORT: reload(model_sort)
		return model_sort.setupModelData_addGroupRow(self, groupValue, count, columnNames, parents)



	def setupModelData_addRow(self, rowData, parent, columnNames, isGroupingRow):#, key):
		import qshot.qgrid.model_sort as model_sort
		if RELOAD_SORT: reload(model_sort)
		return model_sort.setupModelData_addRow(self, rowData, parent, columnNames, isGroupingRow)



##	def setSorting(self, colname=None,
##	               direction=Qt.AscendingOrder,
##	               summarycol_key=None,
##	               columns=None,
##	               sortConfig=None):
##
##		if not columns:
##			columns = self.COLUMNS
##
##		if sortConfig:
##			sortColumn = columns.get(sortConfig['name'])
##			if sortColumn:
##				self.modelSortConfig = sortConfig
##				return sortConfig
##
##		if isinstance(colname, (list, tuple)):
##			colname, direction, summarycol_key = colname
##
##		column = columns.get(colname, 0)
##		self.modelSortConfig = {
##		    'name': column['name'],
##		    'num': column['num'],
##		    'direction': direction,
##		    'taskSort': summarycol_key
##		}
##		prinxt 'SORT', self.modelSortConfig
##		return self.modelSortConfig



	def setSortConfig(self, key, value):
		self.modelSortConfig[key] = value

	def sort(self, numcol, order=None, _initial_sort=False):
		"""Sort model by given column number."""
		#key = key and str(key) or None
		self.__debug('TreeModel.sort - %s, %s' % (numcol, order))

		if hasattr(self, 'setting_sortingEnabled'):
			return
		if hasattr(self, 'setting_sortIndicator'):
			return
		if hasattr(self, 'settingModel'):
			return

		if _initial_sort and self._initial_sort_done:
			raise Exception('Can only call model.sort() with _initial_sort=True once')

		#self.setSorting(numcol, order, key)

##		self.modelSortConfig = {
##		    'name': column['name'],
##		    'num': column['num'],
##		    'direction': direction,
##		    'taskSort': summarycol_key
##		}
		#if self.initial_sort:
		#numcol, order = self.modelSortConfig['num'], self.modelSortConfig['order']

##		# if this is first sort, should be asc
##		if self.modelSortBy is None or numcol != self.modelSortBy[0]:
##			order = Qt.AscendingOrder

		self.layoutAboutToBeChanged.emit()
		#if self.headers()[numcol] == GROUP_BY:
		#	# we never sort by the grouping column, so up by 1
		#	# gottado: test that it aint the last column
		#	numcol = numcol + 1

		#is_summary_column = False
		if len(self.COLUMNS) <= numcol:
			print 'Cannot sort by column %i; column count is %s' % (numcol, len(self.COLUMNS))
			numcol = 0

		column = self.COLUMNS.get(numcol)

		is_summary_column = column['datatype'] in('task','task2')


		#if is_summary_column:
		#	key =
##			is_summary_column = True
##			# if task sorting already set, sort key has been stored. Use that unless
##			# new one specified
##			if self.modelSortConfig[ and not key:
##				key = self.modelSortTaskBy
##			self.modelSortTaskBy = key

		if self.modelGroupBy:
			# self.rows is only filled if grouping. May wanna clean that up
			for k, group in self.rows.iteritems():
				if not group.childItems:
					continue
				#for item in group.childItems:
				self._doSort(group, numcol, order, is_summary_column)
		else:
			self._doSort(self.rootItem, numcol, order, is_summary_column)

		self.emit(QtCore.SIGNAL("dataChanged()")) # probably not working; takes index, index
		self.layoutChanged.emit()
		#self.dataChanged.emit()
		self.DATA_SORTED.emit(numcol, order, '')#('',key)[isinstance(key,basestring)])
		#self.DATA_EDITED.emit()
		#self.modelSortBy = (numcol, order, key)

		self.modelSortConfig.update({
			'name': column['name'],
			'num': column['num'],
			'direction':Qt.AscendingOrder
		})


	def _doSort(self, parent, numcol, direction, is_summary_column=False):
		if RELOAD_SORT: reload(model_sort)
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
	from qshot.qgrid.controller import Controller
	grid = Controller(None,
		              lazy = False,
		              name = 'asdfasf',
		              app_id = ['asdfasd', 'asdfasdf'],
		              columnConfig = [{'code': 'a'}, {'code': 'b'}],
		              data = [{'a': 'a1', 'b': 'b1'},
		                      {'a': 'a2', 'b': 'b2'},
		                      {'a': 'a3', 'b': 'b3'},
		                      {'a': 'a1', 'b': 'b1'}])
	def test_item_getters():
		model = grid.model()

		item = model.getItems()[0]
		item.get('a')
		cell = item.get('a')
		assert '.Cell' in str(type(cell))
		assert item.getValue('a') == cell.value == 'a1'
		assert item.getDisplayValue('a') == cell.value_display == 'a1'
		assert item.getSortValue('a') == cell.value_sort == None

	def testBang(grid):
		isinstance(model, TreeModel)
		indexes = model.getIndexes(0)
		indexesAll = model.getAllIndexes()
		index = indexes[0]
		item = index.internalPointer()

		cell_from_index = item.cell(index)
		cell_from_colnum= item.cell(0)
		cell_from_code  = item.cell('a')

		assert cell_from_index is cell_from_colnum is cell_from_code

		get = item.get('a')
		cell = item.cell(index)
		getValue = item.getValue('a')
		getDisplayValue = item.getDisplayValue('a')
		sourceData = item.sourceData()
		#item.value()

	test_item_getters(grid)
	testBang(grid)
	app.exec_()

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


