from __future__ import print_function
import time
from ._import_modules import *
from ._import_modules import _QBrush, _QColor, _QFont, _QModelIndex, _QSize
from . import _import_modules as CONFIG
from .columns import *
from qshot.qsix import range2

def log(text):
	print(text)
	return time.time()

class TreeItem(object):
	def __init__(self, data, parent=None, root=False):
		if not data:
			raise TypeError('data not specified')
		if not parent and not root:
			raise TypeError('parent not specified')
		self.parentItem = parent
		self.itemData = data
		self.childItems = []

	def child(self, row): # qt unchanged
		return self.childItems[row]

	def lastChild(self): # new
		return self.child(self.childCount()-1)

	def childCount(self): # qt unchanged
		return len(self.childItems)

	def childNumber(self): # qt unchanged
		if self.parentItem != None:
			return self.parentItem.childItems.index(self)
		return 0

	def columnCount(self): # qt unchanged
		return len(self.itemData)

	def data(self, column): # qt unchanged
		return self.itemData[column]

	def insertChildren(self, position, count, columnCount): # qt unchanged
		if position < 0 or position > len(self.childItems):
			return False

		for row in range2(count):
			data = [None for v in range2(columnCount)]
			item = TreeItem(data, self)
			self.childItems.insert(position, item)

		return True

	def insertColumns(self, position, columns): # qt unchanged
		if position < 0 or position > len(self.itemData):
			return False

		for column in range2(columns):
			self.itemData.insert(position, None)

		for child in self.childItems:
			child.insertColumns(position, columns)

		return True

	def parent(self): # qt unchanged
		return self.parentItem

	def removeChildren(self, position, count): # qt unchanged
		if position < 0 or position + count > len(self.childItems):
			return False

		for row in range2(count):
			self.childItems.pop(position)

		return True

	def removeColumns(self, position, columns): # qt unchanged
		if position < 0 or position + columns > len(self.itemData):
			return False

		for column in range2(columns):
			self.itemData.pop(position)

		for child in self.childItems:
			child.removeColumns(position, columns)

		return True

	def setData(self, column, value): # qt unchanged
		if column < 0 or column >= len(self.itemData):
			return False

		self.itemData[column] = value

		return True


class TreeModelCore(QtCore.QAbstractItemModel):
#class TreeModel(QtGui.QSortFilterProxyModel):
	'''The first tree model class. This overrides standard Qt methods, whereas
	child class ``TreeModel`` implements custom methods.'''

	def data(self, index, role):
		'''Returns the data stored under the given role for the item referred to
		by the ``QModelIndex``.

		:param QModelIndex index:
		:param Qt.DisplayRole role:

		Returns ``QVariant`` or ``None``.

		Roles: http://doc.qt.nokia.com/4.8/qt.html#ItemDataRole-enum
		Using Roles: http://doc.qt.nokia.com/stable/modelview.html#2-2-extending-the-read-only-example-with-roles
		'''
		#self.calls += 1
		#print self.calls

		if not index.isValid(): # qt
			return None

		colNum = index.column()
		colName = self.COLUMNS.getColName(colNum)

		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.FontRole,
				        Qt.TextAlignmentRole,
				        Qt.BackgroundRole,
				        Qt.ForegroundRole,
				        Qt.ToolTipRole,
				        Qt.DecorationRole,
				        Qt.SizeHintRole,
				        Qt.CheckStateRole): # qt
			return None

		dark = self.dark
		item = self.getItem(index) # qt
		data = item.data(colNum)


		if not data or data=='[No data]': # probably new row
			if role == Qt.DisplayRole:
				return '...'
			if role == Qt.EditRole:
				return ''
			return None

		# font
		if role == Qt.FontRole:
			#rowData = index.internalPointer()
			#if (rowData.isGroupingRow or data['font']):# why missing   - TODO: move
			#	font = _QFont()
			if data['font']:#['bold']:# GROUPING or index.internalPointer().isGroupingRow:
				return data['font']
			else:
				return None

		if role == Qt.TextAlignmentRole:
			return data['align']

		if role == Qt.DecorationRole and data['image']:
			return data['image']

		# thumbnail size
		if role==Qt.SizeHintRole:# and data['image']:
			#if data['image']:
			#	# ugly temp hack: need better way to know this is grouped.
			#	return _QSize(60, 35)
			#else:
			# This sets the default height (20) for all rows when thumbs arent showing.
			# Not sure if its the best way. If thumbs show, this is overridden
			# Todo: Reset height when hiding thunbs
			# Todo: Change height with thumbnail woidth
			# Todo: only need to set this the first time
##			return _QSize(60, 40)#self.rowHeight)
			return _QSize(60, 25)#self.rowHeight)


		# Disable rows
		# refactor this!
		# VERY temp hack: if enableRow checkBox is off, disable row
		# todo: checkBox ALWAYS in first column
		# use enableRow flag - maybe have list of rows, but prolly gotta update on sorting
		rowEnabled = True
		if role in (Qt.BackgroundRole, Qt.ForegroundRole):
			if self.config['rowCheckBox'] and colNum != 0 \
			   and index.internalPointer().itemData[0][TEXTKEY] is False:
				rowEnabled = False


		# text color
		if role == Qt.ForegroundRole:
			if not rowEnabled:
				return (CONFIG.qtColors['lightGray'],CONFIG.qtColors['darkGray'])[dark]

			if data['textColor']:
				return data['textColor'][dark]
			else:
				return None


		# cell color
		if role == Qt.BackgroundRole:
			# if standard theme, Qt figures out the colors on its own
			# If dark theme, return alternating dark and darker colors
			rowNum = index.row()
			if data['backgroundColor']:
				if rowNum%2==0:
					return data['backgroundColor'][0][dark]#return _QBrush(_QColor(*data['backgroundColor'][0][dark]))
				else:
					return data['backgroundColor'][1][dark]#return _QBrush(_QColor(*data['backgroundColor'][1][dark]))

			elif dark:
				if rowNum%2==0:
					return CONFIG.colors['dark_treeRow_dark']
				else:
					return CONFIG.colors['dark_treeRow_light']


		# checkBox
		if role == Qt.CheckStateRole:
			if colName=='create':
				# Return checked/unchecked depending on data's value This is set
				# initially on original data, then the data is changed by
				# TreModel.setdata when user clicks a checkBox
				try:
					return [0, 1][data[TEXTKEY]]
				except:
					return None # fixthis: fails when grouped


		# tooltip
		if role == Qt.ToolTipRole:
			if callable(data['tooltip']):
				# For time consuming operations, Data may simply set a fields's
				# config to a function, so that we delay it until it is actually
				# requested. This speeds up the initial load.
				value = data['tooltip'](data['value'])
				# The result of the function call is used from this point on,
				# until Data is refreshed.
				data['tooltip'] = value
			return data['tooltip']


		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			return data['value_display']


		if role == Qt.EditRole:
			# The data to show when editing the field
			return data['value_edit']

		return None


	def setData(self, index, newValue, role=Qt.EditRole):
		'''
		Sets the role data for the item at index to value.

		:param QModelIndex index:
		:param QVariant newValue:
		:param Qt.EditRole role:
		:return bool:

		Called after data has been edited (I think)

		Emits ``dataChanged()``. Returns ``bool`.
		'''
##		print 'TreeModel.setData(%s/%s, %s, %s (font:%s, edit:%s)' \
##		      % (index.row(), index.column(), newValue, role,
##		         role == Qt.FontRole, role==Qt.EditRole)

		if role == Qt.FontRole:
			font = _QFont()
			font.setPointSize(26)
			font.setBold(True)
			return font

		colName = self.COLUMNS.getColName(index.column())
		#if colName == 'create':
		if role == Qt.CheckStateRole:
			# toggle True/False on original data; set checkBox state to corresponding
			data = index.internalPointer().itemData[index.column()]
			data[TEXTKEY] = (True, False)[data[TEXTKEY]]
			value = Qt.Checked \
				if index.data(Qt.EditRole) \
				else Qt.Unchecked
			# todo: Handle pending shit below here
			self.dataChanged.emit(index, index)
			return True # darnit, alwasy return True!

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index) # TreeItem
		currentValue = treeItem.itemData[index.column()]

		if currentValue == newValue:
			return False

		# set the new value on treeItem
		#assert treeItem.itemData in self.DATA
		result = treeItem.setData(index.column(), newValue)

		# Add to model's pending. This is being done by silly slot on TreeView
		# Or is TreeView supposed to receive the shit YEAH!>
		# Well, we need t o o n ow the column position etc, which only treeView knows.
		# So i guess it flies

		if result:
			self.dataChanged.emit(index, index)

		#rowNum = index.row()
		#self.index(rowNum, 0, _QModelIndex())

		return result

	def flags(self, index):
		'''
		Returns the item flags for the given index.

		See http://qt-project.org/doc/qt-4.8/qt.html#ItemFlag-enum for list of
		available flags.'''

		if not index.isValid():
			return 0

		data = index.internalPointer().itemData[0]

		if data != '[No data]':

			rowDisabled = False

			if self.config['rowCheckBox']\
			   and index.column() != 0\
			   and data and data[TEXTKEY] is False: # create
				rowDisabled = True

			if rowDisabled:
				return Qt.ItemIsUserCheckable | Qt.ItemIsSelectable | Qt.ToolTip

##		# VERY temp hack: if enableRow checkBox is off, disable row
##		# todo: checkBox ALWAYS in first column
##		# use enableRow flag - maybe have list of rows, but prolly gotta update on sorting
##		if self.config['rowCheckBox'] and index.column()!=0 \
##		   and index.internalPointer().itemData[0][TEXTKEY] is False:
##			return Qt.ItemIsUserCheckable | Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ToolTip

		#return Qt.ItemIsUserCheckable
		return Qt.ItemIsUserCheckable | Qt.ItemIsEditable | Qt.ItemIsEnabled | \
			   Qt.ItemIsSelectable | Qt.ToolTip


	def headerData(self, section, orientation, role = Qt.DisplayRole):
		"""
		Public method to get the header data.

		:param int section:
		   Number of section to get data for (integer)
		:param Qt.Orientation orientation:
		   Header orientation ()
		:param Qt.ItemDataRole role:
		   Role of data (Qt.ItemDataRole)
		:return: requested header data (QVariant)
		"""
		if orientation == Qt.Horizontal and role == Qt.DisplayRole:
			if section >= self.rootItem.columnCount():
				return ''
			else:
				colname = self.rootItem.itemData[section]
				if colname == 'sg_status_list':
					return 'Status'
				if colname == 'imseq':
					return 'Image Sequence'
				if colname in ('id','sg'):
					return colname
				else:
					colname = colname.replace('sg_','').replace('_', ' ').capitalize()
					if colname=='Name orig':
						colname = 'Clip Name'
					return colname
				return

		return None

	def index(self, row, column, parent=_QModelIndex()): # qt unchanged
		'''
		Returns the index of the item in the model specified by the given row ,
		column and parent index.

		When reimplementing this function in a subclass, call
		``QtCore.QAbstractItemModel.createIndex()`` to generate model indexes
		that other components can use to refer to items in your model.

		* **row** - ``int``
		* **column** - ``int``
		* **parent** - ``QtCore.QModelIndex``

		Returns ``QtCore.QModelIndex``

		'''
		if parent.isValid() and parent.column() != 0:
			return _QModelIndex()

		parentItem = self.getItem(parent)
		childItem = parentItem.child(row)
		if childItem:
			return self.createIndex(row, column, childItem)
		else:
			return _QModelIndex()


	def insertColumns(self, colnum, count, parent=_QModelIndex()): # qt unchanged
		'''Inserts ``count`` new columns into the model before the given column.
		The items in each new column will be children of the item represented by the
		parent model index.

		:param int colnum:
		:param int count:
		:param QModelIndex parent:

		Returns ``bool``

		http://qt-project.org/doc/qt-4.8/qabstractitemmodel.html#insertColumns
		'''
		self.beginInsertColumns(parent, colnum, colnum + count - 1)
		success = self.rootItem.insertColumns(colnum, count)
		self.endInsertColumns()
		return success


	def insertRows(self, position, rows, parent=_QModelIndex()): # qt unchanged
		'''
		On models that support this, inserts ``count`` rows into the model before the
		given row. Items in the new row will be children of the item represented by
		the parent model index.

		``( int row, int count, const QModelIndex & parent = QModelIndex() )``. Returns ``bool``.

		http://qt-project.org/doc/qt-4.8/qabstractitemmodel.html#insertRows
		'''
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
		if not index.isValid():
			return _QModelIndex()

		childItem = self.getItem(index)
		parentItem = childItem.parent()

		if parentItem == self.rootItem:
			return _QModelIndex()

		return self.createIndex(parentItem.childNumber(), 0, parentItem)


	def removeColumns(self, position, columns, parent=_QModelIndex()): # qt unchanged - todo: Wrong arg names?
		'''
		On models that support this, removes ``count`` columns starting with the given
		*column* under parent ``parent`` from the model.

		``( int row, int count, const QModelIndex & parent = QModelIndex() )``.
		Returns ``bool``.

		Returns true if the columns were successfully removed; otherwise returns false.

		http://developer.qt.nokia.com/doc/qt-4.8/qabstractitemmodel.html#removeColumns
		'''
		self.beginRemoveColumns(parent, position, position + columns - 1)
		success = self.rootItem.removeColumns(position, columns)
		self.endRemoveColumns()

		if self.rootItem.columnCount() == 0:
			self.removeRows(0, self.rowCount())

		return success


	def removeRows(self, position, rows, parent=_QModelIndex()): # qt unchanged
		'''On models that support this, removes ``count`` rows starting with the given
		row under parent parent from the model.

		``( int row, int count, const QModelIndex & parent = QModelIndex() )``.
		Returns ``bool``.

		http://developer.qt.nokia.com/doc/qt-4.8/qabstractitemmodel.html#removeRows
		'''
		parentItem = self.getItem(parent)
		self.beginRemoveRows(parent, position, position + rows - 1)
		success = parentItem.removeChildren(position, rows)
		self.endRemoveRows()
		return success


	def rowCount(self, parent=None): # qt unchanged
		'''Number of rows. This DOES NOT count expanded rows, gotta fix???

		``( const QModelIndex & parent = QModelIndex() )``.
		Returns ``int``.
		'''
		# When implementing a table based model, columnCount() should return 0 when the parent is valid.
		parent = parent or _QModelIndex()
		parentItem = self.getItem(parent)
		return parentItem.childCount()

	def columnCount(self, parent=None):
		'''Returns the number of columns for the children of the given parent.

		``( const QModelIndex & parent = QModelIndex() )``.
		Returns ``int``.'''
		#When implementing a table based model, columnCount() should return 0 when the parent is valid.
		parent = parent or _QModelIndex()
		return self.rootItem.columnCount()


##	def setHeaderData(self, section, orientation, value, role=Qt.EditRole): # qt unchanged
##		'''Sets the data for the given role and section in the header with the
##		specified orientation to the value supplied.
##
##		Returns true if the header's data was updated; otherwise returns false.
##
##		Emits ``headerDataChanged()``'''
##		if role != Qt.EditRole or orientation != Qt.Horizontal:
##			return False
##
##		result = self.rootItem.setData(section, value)
##		if result:
##			self.headerDataChanged.emit(orientation, section, section)
##
##		return result

class TreeModel(TreeModelCore):
	'''The second tree model class. This implements unique methods, whereas
	parent class ``TreeModelCore`` overrides standard Qt methods.'''
	def __init__(self,
	             data,
	             groupBy=None,
	             sortBy=None,
	             parent=None, **kwargs):
		self.config = {
			'rowCheckBox': True,
		}
		#self.rowh = 35

		self.thumbnails = {}
		self.initialLoad = True
		super(TreeModel, self).__init__(parent)
		self.DATA = data

		self.groupBy = groupBy

		#self.rows = {}
		self.COLUMNS = Columns(data=data, **kwargs)
		self._initModel()
		self.initialLoad = False

		self.dark = dark_scheme()

		self.rowHeight = 20#[35self.COLUMNS.isHidden('thumbnail') and 45 o

		self.calls = 0


	_roles = {
		# general roles
		0: 'DisplayRole',         # The key data to be rendered in the form of text. (QString)
		1: 'DecorationRole',      # The data to be rendered as a decoration in the form of an icon. (QColor, QIcon or QPixmap)
		13: 'sizeHintRole',       # The size hint for the item that will be supplied to views. (QSize)
		# appearance/metadata roles
		6: 'FontRole',            # The font used for items rendered with the default delegate. (QFont)
		7: 'TextAlignmentRole',	  # The alignment of the text for items rendered with the default delegate. (Qt::AlignmentFlag)
		8: 'BackgroundRole',	  # The background brush used for items rendered with the default delegate. (QBrush)
		9: 'ForegroundRole',	  # The foreground brush (text color, typically) used for items rendered with the default delegate. (QBrush)
		10: 'CheckStateRole',	  # This role is used to obtain the checked state of an item. (Qt::CheckState)
		14: 'InitialSortOrderRole', # 4.8 - Obtain the initial sort order of a header view section. (Qt::SortOrder).
	}


	def getItem(self, index): # qt unchanged
		if index.isValid():
			item = index.internalPointer()
			if item:
				return item
		return self.rootItem


	def _initModel(self, groupBy=''):
		'''Rebuilds the model (self.rootItem and its children) when grouping changes
		and buncha other stuff'''
		self.rows = {}

		if groupBy:
			self.groupBy = groupBy
		#self.groupBy = None
		#self.headers =
		headers = self.COLUMNS.getColumnNames(hidden=True)
		self.rootItem = TreeItem(headers, root=True)
		self.setupModelData()

	refreshModel = _initModel

	def setupModelData(self):#, data, parent):
		'''Takes the original data in self.DATA and sets it up with the grouping it
		will be shown with.'''
		data, parent =  self.DATA, self.rootItem
		parents = [self.rootItem]
		columnNames = self.COLUMNS.getColumnNames(hidden=True)

		# abort if we're tryin to group by illegal datatype
		# move this to view.setGrouping
##		if isinstance(data[0][self.groupBy], (dict, list, tuple)):
##			print 'Cannot group by %s (%s)' % (self.groupBy, type(data[0][self.groupBy]))
##			return

		count = {}
		# count the members of each group, for displaying count in group title
		if self.groupBy:
			for row in data.ROWS:
				groupFieldValue = row[self.groupBy]['value_display']
				count.setdefault(groupFieldValue, 0)
				count[groupFieldValue] += 1

		for entry in data.ROWS:
			# GROUPING
			if self.groupBy:
				groupFieldValue = entry[self.groupBy]['value_display']
				if groupFieldValue not in self.rows:
					# create top level node (ie project, when showing project/seq/shot
					groupText = '%s: %s (%s items)' % (self.groupBy, groupFieldValue,
										               count[entry[self.groupBy]['value_display']])

					# add the row
					groupCellData = {
					        'isGroupingRow': True,
					        'name': groupText,
					        TEXTKEY: groupText,
					        'value_display': groupText,
					        'value_edit': groupText,
					        'editable': False,
					        'font': {'bold': TreeItem},
					        'image': r'S:\pipeline\qScripts\qScripts_jj\qscripts\packages\gui\resources\icons\stuff\stuff2\tango_resultset_next.png',
					        'tooltip': groupText,
					        'backgroundColor': [(_QBrush(CONFIG.qtColors['lightGray']),_QBrush(CONFIG.qtColors['darkGray'])),
					                            (_QBrush(CONFIG.qtColors['lightGray']),_QBrush(CONFIG.qtColors['darkGray']))],
					        'textColor': None,
					        'align': None# _QVariant(Qt.AlignLeft | Qt.AlignVCenter)
					}
					rowData = {}

					for col in columnNames:
						rowData[col] = groupCellData

					row = self.setupModelData_addRow(rowData = rowData,
					                                 parent = parents[-1],
					                                 columnNames = columnNames,
					                                 isGroupingRow=True)

					self.rows[entry[self.groupBy]['value_display']] = row

				# Make the grouping row the parent of subsequent rows
				parent = self.rows[entry[self.groupBy]['value_display']]

			# Add a standard, none grouping row
			self.setupModelData_addRow(
					    rowData = entry,
					    parent = parent,
					    columnNames = columnNames,
					    isGroupingRow=False)


	def setupModelData_addRow(self, rowData, parent, columnNames, isGroupingRow):#, key):
		'''Called by setupModelData. Called with data dict for row and parent
		TreeNode. Data may be string (if grouping row) or dict.'''
		colConfig = None
		#if key:
		#	colConfig = self.COLUMNS[key]
		parent.insertChildren(position = parent.childCount(),
				              count = 1,
				              columnCount = self.rootItem.columnCount())
		child = parent.lastChild()

		for num, key in enumerate(columnNames):# include hidden, nigger
			# Set data on the child that was just added
			# ie self.rootItems[0].childData = [Data, Data]
			data = rowData.get(key)
			child.setData(num, data)

		child.isGroupingRow = isGroupingRow
		return child


	def sort(self, numcol, order):
		"""Sort model by given column number."""
		#print 'TreeModel.sort(%s, %s)' % (numcol, order),
		if self.initialLoad:
			# dont double dip
			#print 'initialLoad; skip model sort'
			return

		self.emit(QtCore.SIGNAL("layoutAboutToBeChanged()"))
		#if self.headers()[numcol] == GROUP_BY:
		#	# we never sort by the grouping column, so up by 1
		#	# todo: test that it aint the last column
		#	numcol = numcol + 1

		if self.groupBy:
			# self.rows is only filled if grouping. May wanna clean that up
			for k, group in self.rows.iteritems():
				if not group.childItems:
					continue
				#for item in group.childItems:
				self._doSort(group, numcol, order)
		else:
			self._doSort(self.rootItem, numcol, order)

		self.emit(QtCore.SIGNAL("layoutChanged()"))
		self.emit(QtCore.SIGNAL("dataChanged()"))

	def _doSort(self, group, numcol, order):
		'''Sort a group.

		Todo: What if sort key value is None
		Todo: Recursive
		'''
		items = group.childItems # recurse here

		sortKey = self.COLUMNS.getColumnNames(hidden=True)[numcol]
		#assert self.keyNum(sortKey) == numcol

		sortedItems = {}

		for i, item in enumerate(items):
			data = item.itemData
			k = data[numcol]['value']
			#k = isinstance(k, basestring) and k.lower() or k
			sortedItems[k, i] = item

		keys = sorted(sortedItems.keys())

		if order == Qt.DescendingOrder:
			keys.reverse()
		sortedList = []
		for k in keys:
			sortedList.append(sortedItems[k])

		# Overwrite the group's existing childItems with the sorted list
		group.childItems = sortedList

	def keyNum(self, key):
		for i, col in enumerate(self.COLUMNS.getColumns(hidden=False)):
			if col['name']==key:
				return i