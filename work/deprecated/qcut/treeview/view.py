from __future__ import print_function
import os, time
import qshot.lib.helpers as h
from ._import_modules import *
from qshot.qsix import basestring
from qshot.qsix import range2
dk = dictKeys

import qshot
from ._import_modules import _QBrush, _QColor, _QFont, _QModelIndex, _QSize
from . import grid_delegate
from .model import *
from . import data
from . import menus

def log(text):
	#print text
	return time.time()

class GroupingMixin(object):


	def setGrouping(self, columnName=None):
		'''Set grouping to given column. Remove all grouping if columnName is None'''
		self.groupBy = columnName
		self.setRootIsDecorated(True)
		self.updateView(groupBy=columnName)

##		for i, row in enumerate(self.MODEL.rootItem.childItems):
##			if row.isGroupingRow:
##				self.setItemDelegateForColumn(i, BoldDelegate(self))
##				#for u, subRow in row.childItems:


		if not self.groupBy:
			# sorting goes crap when ungrouping. Fix this
			self.MODEL.sort(0, 0)
		self.expandAll()

	def spanAll(self):
		'''Span all top level entries (grouping rows).
		http://nullege.com/codes/show/src%40b%40o%40booggie-HEAD%40projects%40Booggie%40program%40trunk%40src%40gui%40widgets%40edit_attribute_widget.py/661/qshot.qt.QtGui.QTreeView.setFirstColumnSpanned/python
		http://www.booggie.org/
		'''
		row_count = self.MODEL.rowCount(_QModelIndex())
		for row in range2(row_count):
			self.setFirstColumnSpanned(row, _QModelIndex(), True)

	def expandGroups(self, matchText=''):
		rows = self.getRows()
		for row in rows:
			self.expand(row)



##class ImageDelegate(QtGui.QStyledItemDelegate):
##
##	def __init__(self, parent, image=r'S:\pipeline\qScripts\qScripts_jj\resources\rendered_imseq\unittest_7031_1032.jpg'):
##		self.image  = image
##		QtGui.QStyledItemDelegate.__init__(self, parent)
##
##	def paint(self, painter, option, index):
##
##		painter.fillRect(option.rect, QtGui.QColor(191,222,185))
##
##		# path = "path\to\my\image.jpg"
##		#path = "araignee_de_mer.jpg"
##
##		image = QtGui.QImage(str(self.image))
##		pixmap = QtGui.QPixmap.fromImage(image)
##		pixmap.scaled(50, 40, QtCore.Qt.KeepAspectRatio)
##		painter.drawPixmap(option.rect, pixmap)

from  qshot.qt.QtCore import *
from  qshot.qt.QtGui import *



class TreeView(QtGui.QTreeView, GroupingMixin):

##	# create a signal equivalent to "void rowClicked(int, QWidget)"
##	rowClicked = QtCore.pyqtSignal(_QModelIndex)
##
##	# define a slot with the same signature
##	@QtCore.pyqtSlot(int, _QModelIndex)
##	def someSlot(self, index):
##		pass
##
##	# connect the signal to the slot
##	#self.rowClicked.connect(self.someSlot)

	def __init__(self,
		         parent = None,
		         class_model = TreeModel,
	             class_displaydata = data.DisplayData,
		         app = None,
		         data = None,
		         #dataFormat = None,
		         groupBy = None,
		         sortBy=None,
		         iconSize = 72,
		         editable = True,
		         addRemoveRows = True,

		         #columnWidths = None,

		         sortingEnabled = True,
		         alternatingRowColors = False,
		         allColumnsShowFocus = True,
		         indentation = 12,
		         mouseTracking = True,
		         expandsOnDoubleClick = True,
		         uniformRowHeights = True,

	             #fps = 2522,

		         #expandAll = False,
		         **kwargs
		         ):
		super(TreeView, self).__init__(parent)

##		if THUMBNAILS:
##			self.delegates_thumbnail = grid_delegate.ImageDelegate(self)
##			self.delegates_html = grid_delegate.ImageDelegate(self)
##			self.imageDelegate = grid_delegate.HTMLDelegate(self)
##			self.setItemDelegateForColumn(1, self.delegates_thumbnail)
##			self.setItemDelegateForColumn(4, self.delegates_html)

##		# where's my daddy
##		#print '\n'.join(sorted([str(w) for w in qg.QApplication.allWidgets()]))
##		# no no no you silly monkey
##		self._app = filter(lambda w, slef=self: w is self,
##		                   [w for w in QtGui.QApplication.allWidgets()])


		args = locals().copy()
		del(args['self'], args['kwargs'])
		self._initialArgs = {}
		for k in ('parent', 'class_model', 'data', 'editable',
		          'groupBy', 'iconSize'):
			self._initialArgs[k] = args.pop(k)
		#self.fps = fps

		self.class_displaydata = class_displaydata
		self.initData(data, **kwargs)

##		if isinstance(data, Data):
##			self.data = data
##		else:
##			self.data = self.Data(data, **kwargs)

		self.setIconSize(_QSize(360, 620))

		self.appOld = app
		self._dataCurrent = self.data
		self.groupBy = groupBy
		self.sortBy = sortBy
		self.editable = editable
		self.kwargs = kwargs
		self.class_model = class_model
		self._lastClicked = None

		# model
		self.initModel()#TreeModel(data, groupBy, **self.kwargs)#model or self.initModel()
		#self.setModel(self.MODEL)
		self._pending = []

##		# contextMenu
##		self.setContextMenuPolicy(Qt.CustomContextMenu)
##		self.customContextMenuRequested.connect(self.contextMenu)

##		# Default icon size. Passed as single number for width and height, or w/h separately
##		if isinstance(iconSize, int):
##			self.setIconSize(_QSize(iconSize, iconSize))
##		elif isinstance(iconSize, (list, tuple)):
##			self.setIconSize(_QSize(iconSize[0], iconSize[1]))


		self.setDelegates()

		self.setDefaults(**args)

		if groupBy:
			self.spanAll()
			self.expandGroups()
			self.setRootIsDecorated(True)

##		if self.groupBy:
##			self.__expandGroups()

		if sortBy is not None:
			self.sort(sortBy)

		#self.setColumnWidths(columnWidths)

##		# set happy display shit shat. Do we actually do that here in the view
##		# I FOKKIN DONT KNOW
##		font = _QFont()
##		font.setPointSize(26)
##		font.setBold(True)
##
##		rows = self.getRows()
##		for rowIndex in rows:
##			rowData = rowIndex.internalPointer()
##			rowData
##			self.MODEL.setData(rowIndex, font, Qt.FontRole)

##		# if any fuckers are dict, use combo
##		for i, k in enumerate(data[0].keys()):
##			if isinstance(data[0][k], dict):
##				self.setItemDelegateForColumn(i,
##				                delegates.ComboBoxDelegate(['a','b','c','d'], parent=self))

		self.initHeaderMenu()
		self.initSlots()


	def setDelegates(self, wordwrap_list=True):
		# set the treeView delegate, which gives us striped vertical cell borders
		if not dark_scheme(): # doesnt work with dark scheme
			self.delegate = grid_delegate.GridDelegate(self)
			self.setItemDelegate(self.delegate)
		else:
			#self.delegate = grid_delegate.GridDelegate(self)
			#self.setItemDelegate(self.delegate)
			color = 50
			palette = QtGui.QPalette()
			brush = QtGui.QBrush(QtGui.QColor(color,color,color))
			brush.setStyle(QtCore.Qt.SolidPattern)

			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)
			brush = QtGui.QBrush(QtGui.QColor(color,color,color))
			brush.setStyle(QtCore.Qt.SolidPattern)

			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)
			brush = QtGui.QBrush(QtGui.QColor(42, 42, 42))
			brush.setStyle(QtCore.Qt.SolidPattern)

			palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
			self.setPalette(palette)

		# cell delegates

		self.delegates_thumbnail = grid_delegate.ImageDelegate(self)
		self.delegates_html = grid_delegate.GridDelegate(self, richText=True)

		for i, col in enumerate(self.COLUMNS._columnOrder):
			if wordwrap_list:
				dataType = self.COLUMNS.guessType(col)
				if dataType is list:
					self.setItemDelegateForColumn(i, self.delegates_html)



	def _columnHideHack(self, prefs):
		'''Stupid hack: couldn't show columns that are initially hidden, unless
		they're *all* shown first. Deal with later. We could do insertColumns at
		the point where theyre first displayed, but that just gets qway too
		complicate for silly little me.'''
		# Todo: How does this work with saved settings, if user has hidden/shown
		# other columns?
		for col in self.COLUMNS.getHidden():
			try:
				num = self.COLUMNS.getColNum(col)
				super(TreeView, self).hideColumn(num)
			except:
				# couldnt find column. Most likely, it's been removed from the gui,
				# so just pretend nothing happened and hope for the best
				pass

	def sort(self, key):
		if not isinstance(key, int):
			cols = self.COLUMNS.getColumnNames(hidden=True)
			if key in cols:
				key = cols.index(key)
			#sortBy = [i for c in self.COLUMNS.getColumnNames(hidden=True) if c==sortBy]
			#sortBy = sortBy and sortBy[0] or None]
		self.MODEL.sort(key, 0)
		self.sortBy = key


	def initSlots(self):
		#self.connect(self, QtCore.SIGNAL("columResized(int, int, int)"), self.onColumnResized)
		self.connect(self, QtCore.SIGNAL("clicked(QModelIndex)"),
				     self.onClicked)
		self.connect(self, QtCore.SIGNAL("doubleClicked (QModelIndex)"),
				     self.onDoubleClicked)
##		self.connect(self.selectionModel(),
##				     QtCore.SIGNAL('selectionChanged(const QItemSelection&,const QItemSelection&)'),
##				     self.onSelectionChanged)
		self.connect(self.header(), QtCore.SIGNAL("sectionResized(int, int, int)"),
				     self.onColumnResized)


	def initHeaderMenu(self):
		def headerMenu(pos):
			globalPos = self.header().mapToGlobal(pos)
			menu = QtGui.QMenu()
			#menu.addAction("test item")

			self.DADDY_HACK._initDisplayMenuHACK(view=self, columns=self.COLUMNS,
			                                     parentLayout=self, parentMenu=menu)

			selectedItem = menu.exec_(globalPos)
			if selectedItem:
				print("selected: ", selectedItem)

		self.header().setContextMenuPolicy(Qt.CustomContextMenu)
		self.header().customContextMenuRequested.connect(headerMenu)


	def setDefaults(self, **kw):
		# boring stuff
		self.MODEL.initialLoad = True # hack to avoid sort signal, fix this
		self.setSortingEnabled(kw['sortingEnabled'])
		self.MODEL.initialLoad = False

		self.setAlternatingRowColors(kw['alternatingRowColors'])
		self.setAllColumnsShowFocus(kw['allColumnsShowFocus'])
		self.setIndentation(kw['indentation'])
		self.setMouseTracking(kw['mouseTracking'])
		self.header().setSortIndicatorShown(True)
		#if not qshot.qt,_Py:
		self.header().setClickable(True)
		self.setExpandsOnDoubleClick(kw['expandsOnDoubleClick'])
		self.setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		self.setUniformRowHeights(True)
		self.setTextElideMode(Qt.ElideRight)
		self.setMidLineWidth(1)
		self.setEditTriggers(QtGui.QAbstractItemView.EditKeyPressed)
		self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		self.setIndentation(10)
		self.setMouseTracking(True)
		self.setAllColumnsShowFocus(True)
		self.setRootIsDecorated(False)


	def __initProxyModel(self, data=None, groupBy='', force=False):
		'''Instance the model. Pass data and grouping key(s). Data is stored in ``TreeView._data``.'''
		if data:
			self.data = data
		groupBy = groupBy or self.groupBy
		if hasattr(self, '_model') and not force:
			raise Exception('This view already has a model')

		self.proxyModel = QtGui.QSortFilterProxyModel()
		self.proxyModel.setDynamicSortFilter(True)

		self.setModel(self.proxyModel)

		model = TreeModel(self.data, groupBy, **self.kwargs)
		self.proxyModel.setSourceModel(model)
		self.MODEL = model
		self.emit(QtCore.SIGNAL("rowCountChanged(int)"), len(self.data))

##		model.insertRow(0)
##		model.setData(model.index(0, 0), 'a')
##		model.setData(model.index(0, 1), 'b')
##		model.setData(model.index(0, 2), 'c')

		return self.MODEL

	def initData(self, data, **kwargs):
		tm = log('TreeView.initData')
		if not isinstance(data, self.class_displaydata):
			data = self.class_displaydata(data, **kwargs)
		self.data = data
		log('TreeView.initData: %s' % h.sec2str(time.time()-tm))


	def initModel(self, data=None, groupBy='', force=False, **kwargs):
		'''Instance the model. Pass data and grouping key(s). Data is stored in ``TreeView._data``.'''
		TM = time.time()
		if data:
			tm = time.time()
			self.initData(data, **kwargs)
##			if not isinstance(data, Data):
##				data = Data(data, **kwargs)
##			self.data = data

			log('TreeView.initModel > TreeView.initData: %s' % h.sec2str(time.time()-tm))
			if 'timecodes' in self.data.timing:
				log('    %s timecodes' % len(self.data.timing.pop('timecodes')))
			for k in sorted(self.data.timing.keys()):
				log('    %s %s' % (k.ljust(10), round(self.data.timing[k], 5)))

		groupBy = groupBy or self.groupBy
		if hasattr(self, '_model') and not force:
			raise Exception('This view already has a model')

		tm = time.time()
		self.MODEL = self.class_model(self.data, groupBy, app=self.appOld, **self.kwargs)
		tm = log('TreeView.initModel > instance Model: %s' % h.sec2str(time.time()-tm))

		self.MODEL.initialLoad = True
		self.setModel(self.MODEL)
		self.MODEL.initialLoad = False
		#tm = log('TreeView.initModel > setModel: %s' % h.sec2str(time.time()-tm))


		self.emit(QtCore.SIGNAL("rowCountChanged(int)"), len(self.data.COLS))
		#tm = log('TreeView.emit: rowCountChanged: %s' % h.sec2str(time.time()-tm))

		self.COLUMNS = self.MODEL.COLUMNS
		self.DATA = self.MODEL.DATA
		log('TreeView.initModel done: %s' % h.sec2str(time.time()-TM))
		return self.MODEL

	def clear(self):
		self.MODEL.removeRows(0, self.MODEL.rowCount())
		#for row in self.getRows():
		#	self.MODEL.removeRows(self.getRows())
		#self.VIEW._dataCurrent = None # whatever, dude
		#data = dict((k, {})
		#super(TreeView, self).updateView(None)


	def updateView(self, data=None, groupBy=None, sortBy=None, sort=True, **kwargs):
		tm = log('TreeView.updateView...')

		if data:
			self._dataCurrent = data
		else:
			data = self._dataCurrent

		groupBy = groupBy or self.groupBy
		sortBy = sortBy or self.sortBy

		self.initModel(data, groupBy, force=True,  **kwargs)
		self.setModel(self.MODEL)

		if sortBy:
			if isinstance(sortBy, basestring):
				sortBy = self.COLUMNS.getColNum(sortBy)
			self.sortBy = sortBy
			self.MODEL.sort(sortBy,0)# HAAHAHAH!
		else:
			# todo: get current sort key
			pass

		if groupBy:
			self.spanAll()

		# hmmm... This can be dict OR Data (Rows)
		#if isi
		numRows = data and len(data) or 0
		self.emit(QtCore.SIGNAL("rowCountChanged(int)"), numRows)

		log('TreeView.updateView: %s' % h.sec2str(time.time()-tm))

	def disableRows(self, rows):
		for row in rows:
			row['rowData'][0]['value'] = False

	def enableRows(self, rows):
		for row in rows:
			row['rowData'][0]['value'] = True


	def showHideColumn(self, colName):
		if self.COLUMNS.isVisible(colName):
			self.hideColumn(colName)
		else:
			self.showColumn(colName)


	def hideColumn(self, colNumName):
		colNum, colName = self.COLUMNS.get(colNumName)
		if self.COLUMNS.isVisible(colName):
			self.COLUMNS._columnHide.append(colName)
			super(TreeView, self).hideColumn(colNum)


	def showColumn(self, colNumName):
		colNum, colName = self.COLUMNS.get(colNumName)
		if self.COLUMNS.isHidden(colName):
			self.COLUMNS._columnHide.remove(colName) # emit
			super(TreeView, self).showColumn(colNum)


	def getColumnWidths(self, previousSettings=None):
		visibleColumns = {}
		for column in self.COLUMNS.getColumns(hidden=True):
			''' mega refactor
			Ask for columns WITH index and shit on model()
			Get col index by name()
			'''
			num = self.COLUMNS.getColNum(column['name'])
			visibleColumns[column['name']] = self.columnWidth(num)
		if previousSettings:
			# if passed in previously saved, defaults
			previousSettings.update(visibleColumns)
		return visibleColumns


	def setColumnWidths(self, config=None):
		config = config or {}
		#visibleColumns =  what about hidden columns
		for column in self.COLUMNS.getColumns(hidden=True):
			name = column['name']
			colNum = self.COLUMNS.getColNum(name)
			if name in config:
				self.VIEW.setColumnWidth(colNum, config[name])
			else:
				self.VIEW.resizeColumnToContents(colNum)
				if self.VIEW.columnWidth(column) > 300: # config: minimumDefaltWidth
					self.VIEW.setColumnWidth(column, 300)


	def getColumnWidths(self, previousSettings=None):
		visibleColumns = {}
		for column in self.COLUMNS.getColumns(hidden=False):
			''' mega refactor
			Ask for columns WITH index and shit on model()
			Get col index by name()
			'''
			num = self.COLUMNS.getColNum(column['name'])
			visibleColumns[column['name']] = self.columnWidth(num)
		if previousSettings:
			# if passed in previously saved, defaults
			previousSettings.update(visibleColumns)
		return visibleColumns


	def setColumnWidths(self, config=None, resizeTheRest=True):
		config = config or {}
		#visibleColumns =  what about hidden columns
		for column in self.COLUMNS.getColumns(hidden=True):
			name = column['name']
			num = self.COLUMNS.getColNum(name)
			if name in config:
				self.setColumnWidth(num, config[name])
			elif resizeTheRest:
				self.resizeColumnToContents(num)
				if self.columnWidth(num) > 300: # config: minimumDefaltWidth
					self.setColumnWidth(num, 300)


	def onColumnResized(self, old, new):
		#print 'columnResized', old, new # dont print on startup
		pass


	# custom signal - received by window
	rowClicked = QtCore.pyqtSignal(_QModelIndex)
	'''Custom signal - emitted by ``onClicked``; received by window'''

	def onClicked(self, index):
		'''http://doc.qt.nokia.com/latest/qabstractitemview.html#clicked'''
		#self.imageDelegate.createEditor(self, 5, index)
		#self.MODEL.rowh += 10
		#self.MODEL.data(index, 13)
		self.rowClicked.emit(index)


	def onDoubleClicked(self, modelIndex): # doesnt work
		'''http://doc.qt.nokia.com/latest/qabstractitemview.html#doubleClicked'''
		if not self.editable:
			# view is read only, sorry
			return
		try:
			self.imageDelegate.createEditor(self, 5, 2)
		except:
			pass
		row = modelIndex.internalPointer()
		if not row.childItems:
			# If row has children, it's a groupRow, which we dont allow editing of
			# If column is groupColumn... naaah blahhrgh
			#print 'TreeView.onRowDoubleClicked > expand: %s %s' % (index.row(), index.column())
			self.edit(modelIndex)
		print('TreeView.doubleClicked', modelIndex.row(), 'children:', len(row.childItems))


	def dataChanged(self, topLeft, bottomRight):
		'''This slot is signalled by TreeModel.dataChanged when items are changed in
		the model. How does it get here? The changed items are those from topLeft to
		bottomRight inclusive. If just one item is changed topLeft == bottomRight.
		Derrived from QAbstractItemView.'''
		return
		print('TreeView.dataChanged', topLeft.data(), bottomRight.data())
		self._pending.append((topLeft, topLeft.data))


	def getRows(self):
		rows = []
		row_count = self.MODEL.rowCount()

		for row in range2(row_count):
			index = self.MODEL.index(row, 0)
			rows.append(index)
		return rows

	def getSelectedLevel(self):
		'''Returns how deep in the tree hierarchy currently (last?) selected item is.'''
		indexes = self.selectedIndexes()
		if len(indexes) == 0:
			return None
		level = 0
		index = indexes[0]
		while index.parent().isValid():
			index = index.parent()
			level += 1
		return level


	def __currentSelection(self):
		'''Decrepated?'''
		rowIndex = self.selectionModel().currentIndex()
		if not rowIndex.isValid():
			return False
		row = rowIndex.row()
		rowData = rowIndex.internalPointer().itemData
		column = rowIndex.column()
		valid = rowIndex.parent().isValid()

		key, columnData, columnConfig = None, None, None
		if rowIndex.parent().isValid():
			key = self.COLUMNS.getColumnNames(hidden=True)[column]
			columnData = rowData[column]
			columnConfig = self.COLUMNS[key]

		return {
			'index': rowIndex,
			dk['rowNum']: row,
			'rowData': rowData,
			'valid': valid,
			dk['colNum']: column,
			'columnData': columnData,
			GROUP_KEY: key,
			'level': self.getSelectedLevel(),
			'isGroupRow': all([x is None for x in rowData[1:]])
		}


	def getSelectedRows(self):
		'''Returns list of data for selected rows, in order of selection.

		Each entry is dict containing a whole bunch of stuff:

		* ``index`` - The row's ``QModelIndex
		* ``rowData`` - list of dicts for each column in row.
		* ``columnData`` - nada
		* ``key`` - nada
		* ``level`` Row depth (when grouping is on)
		* ``colnum`` - Column number (model or display?)
		* ``valid`` - hmmm
		* ``rownum`` - Row number (in group or global?)
		'''
		rowIndexes = self.selectionModel().selectedRows()
		rows = []
		for rowIndex in rowIndexes:
			row = rowIndex.row()
			rowData = rowIndex.internalPointer().itemData
			column = rowIndex.column()
			valid = rowIndex.parent().isValid()

			key, columnData, columnConfig = None, None, None
			if rowIndex.parent().isValid():
				key = self.COLUMNS.getColumnNames()[column]
				columnData = rowData[column]
				columnConfig = self.COLUMNS[key]

			rows.append({
				'index': rowIndex,
				dk['rowNum']: row,
				'rowData': rowData,
				'valid': valid,
				dk['colNum']: column,
				'columnData': columnData,
				GROUP_KEY: key,
				'level': self.getSelectedLevel()
			})
		return rows
	getSelectedRows



	def getSelectedColumn(self):
		'''Returns name (ie the header text) of the currently selected column.'''
		# Get selected column number. Note that this remains the same when columns are reordered
		# Note: The last selection is returned when in fact nothing is selected
		selection = self.__currentSelection()
		if not selection:
			return None
		selection = selection.copy()
		# ahhhrrrgggg, model columns vs view columns galore
		try:
			selection['name'] = self.COLUMNS._displayOrder[selection[dk['colNum']]]
		except:
			selection['name'] = 'ERROR'
		return  selection#self.COLUMNS._displayOrder[selection[dk['colNum']]]



##	def contextMenu(self, position):
##		'''Builds the right click menu for the view.'''
##		# To override the default menu, call a different menu class
##		return menus.contextMenu(self, position)