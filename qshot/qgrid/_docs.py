class Model(object):

	def getRowCellValue(self, key, eager=False):
		"""
		Gets the value for the current column. This is usually the same as the
		original source data. It is *not* necessarily the same as ``value_display``
		(the value that is shown in the gui) or ``value_sort``."""
		pass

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
		pass
	def sourceData(self): 
		pass
	def columnConfig(self, key=None, caller=''):
		pass
	def _data(self, colNum): # qt unchanged
		pass
	@timing2
	def child(self, row): # qt unchanged
		pass
	def lastChild(self): # new
		pass
	def childCount(self): # qt unchanged
		pass
	def childNumber(self): # qt unchanged  # not touched
		"""Returns the index number of ``self`` in parent item's list of children
		"""
	def columnCount(self): # qt unchanged
		pass
	def insertChildren(self, position, count, columnCount): # qt unchanged
		pass
	def removeChildren(self, position, count): # qt unchanged
		pass
	
class RootItem(TreeItem): # GROUPING
		pass
class GroupItem(TreeItem): # GROUPING
		pass
class TreeModelCore(QtCore.QAbstractItemModel):
	# most data() functionality removed in grouping branch
	@timing2
	def data(self, index, role):
		"""
		Returns the data for the given ``role`` (*Qt.DisplayRole*) for the grid
		``Cell`` referred to by the ``index`` (*QModelIndex*).

		This only implements ``Qt.DisplayRole`` and ``Qt.EditRole``. All other
		functionality (colors, fonts, aligment, etc) that is usually handled by
		this method are implemented in the delegates. """

	def setData(self, index, newValue, role):
		"""
		Sets the role data for the item at index to value.

		:param QModelIndex index:
		:param QVariant newValue:
		:param Qt.EditRole role:
		:return bool:

		# qshot specific - extract
		# Emit the data changed signal, which will be picked up by someone...?
		# todo: wait for ok signal from EntityPage, *then* do the insert?
		# task deprecate
		# TODO: Set value here; Wait for signal when thing is saved for real
		Called after data has been edited (I think)

		Emits ``dataChanged()``. Returns ``bool``."""
		self.__debug('')

	def flags(self, index):
		'''
		Used by other components to obtain information about each item's roles -
		including Qt.ItemIsEnabled and Qt.ItemIsSelectable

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

		# Removed insane amounts of logging from here
		# Was used due to lots of crashing when performing removeRows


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



	def removeRows(self, position, rows, parent=QtCore.QModelIndex()): # qt unchanged
		'''On models that support this, removes ``count`` rows starting with the given
		row under parent parent from the model.

		``( int row, int count, const QModelIndex & parent = QModelIndex() )``.
		Returns ``bool``.

		http://developer.qt.nokia.com/doc/qt-4.8/qabstractitemmodel.html#removeRows
		'''
		pass

	@timing2
	def rowCount(self, parent=None): # qt unchanged
		'''Number of rows. This DOES NOT count expanded rows, gotta fix???

		``( const QModelIndex & parent = QModelIndex() )``.
		Returns ``int``.
		'''
		# Where's this comment from?
		## When implementing a table based model, columnCount() should return 0
		## when the parent is valid.
		pass
	
	
	@timing2
	def columnCount(self, parent=None):
		'''Returns the number of columns for the children of the given parent.'''
		# Where's this comment from?
		## When implementing a table based model, columnCount() should return 0
		tm = time.time() if TIMING else None
	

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
	def _initModel(self, columns, data, caller=''):
		'''Rebuilds the model (self.rootItem and its children) when grouping changes
		and buncha other stuff'''
		pass
	def clear(self, emitLayoutChanged=True):
		pass
	def setGrouping(self, grouping, caller=''):
		pass
	def setupModelData(self, caller=''):#, data, parent):
		"""
		Takes the original data in self.DATA and sets it up with the grouping it
		will be shown with.

		No, thats not quite true. This is called twice when using grouping.
		Or actually model is reset"""
	def setupModelData_addGroupRow(self, groupValue, groupSortValue,
	                               count, columnNames, parents, ROWDATA):
		pass
	def setupModelData_addRow(self, rowData, parent, columnNames,
	                          isGroupingRow, groupSortValue=None):#, key):
		pass
	def setSortConfig(self, key, value):
		pass

	def sort(self, numcol, order=None, _initial_sort=False):
		"""Sort model by given column number."""
		pass
