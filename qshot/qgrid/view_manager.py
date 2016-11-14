import os, time

from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import QSettings, QObject, SIGNAL
from qshot.qt.QtGui import QMessageBox, QVBoxLayout, QListView
import qshot.loggers
import qshot.config as qsconfig
import config as qgrid_config
import view as qgrid_view

_icons = os.path.dirname(__file__) + '/ui/icons/'
SYNC_SELECTION = False
class ViewManager(object):

	__logname = 'qgrid.ViewManager'
	__info    = qshot.loggers.register_logger(__logname).info
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	#doubleClicked = QtCore.pyqtSignal(QtCore.QModelIndex)

##	signal_command = QtCore.pyqtSignal(str, dict)
##	'''Any kind of command that may be emitted from a context menu. Use this to
##	semnd arbitrary signals from view contect menus to any parent gui widget.'''

	def __init__(self,
	             parent = None,
	             classes=None,
	             controller = None,
	             model = None,
	             #rowHeight=None,
	             sortBy = '',
	             groupBy = '',
	             gridConfig = None,
	             setupLayout = True,
	             initialView = 'gridView',
	             objectName = '',
	             **kwargs):
		self.__debug('')
		if kwargs:
			self.__debug('ViewManager kwargs:' + unicode(kwargs))
		self._parent = parent
		self.classes = classes
		self.controller = controller

		self.gridConfig = gridConfig

##		self.controller.MODEL = model
		self.which = ''
		self.GROUPINGCOCK = None
		self.currentView = None
		self._objectName = objectName

		self.setupTreeViews(**kwargs)

		if setupLayout:
			self.setupLayout(parent)
		self.setLayout(initialView)

	def views(self):
		self.__debug('')
		return self.gridView, self.boxView

##	def currentView(self):
##		if self.boxView.isVisible():
##			return self.boxView
##		elif self.gridView.isVisible():
##			return self.gridView
##		else:
##			prinxt 'ViewManager.currentView dunno'
##			return self.gridView

	def setupTreeViews(self, **kwargs):
		self.__debug('')
		args = {
			'parent': self._parent,
			'controller': self.controller,
			'viewManager': self,
			'classes': self.classes,
			'model': self.controller.MODEL,
		    'gridConfig': self.gridConfig,
		    'objectName': self._objectName
			}
		self.gridView = self.classes['View'](**args)

		self.controller.MODEL.initialLoad = False
		self.gridView._updateThumbnailSize()

##		self.controller.MODEL.setHeaderData(1, Qt.Vertical, "Summe", Qt.DisplayRole)
##		self.gridView.header().setModel(self.controller.MODEL) # not in use, i think
##		self.gridView.setColumnWidths(self.columns().getColumnWidths(), resizeTheRest=True)

		self.boxView = qgrid_view.ListView(parent = self._parent,
		                                   controller = self.controller,
		                                   classes = self.classes,
		                                   gridConfig = self.gridConfig,
		                                   objectName = self._objectName)
		self.boxView.setModel(self.controller.MODEL)

##		self.gridView.signal_command.connect(lambda *x: self.signal_command.emit(*x))
##		self.boxView.signal_command.connect(lambda *x: self.signal_command.emit(*x))


	def parent(self):
		return self._parent

	def updateViews(self, model, groupBy='', sortBy='', sort=True, **kwargs):
		self.__debug('')

		model.settingModel = True
		self.gridView.setModel(model)
		self.boxView.setModel(model)
		del(model.settingModel)

		columns = self.columns()
		colnames = columns.getColumnNames()
		#initial_sort = self.sett
##		for sortKey in ('code', 'name', 'Name'):
##			if sortKey in colnames:
##				colnum = columns.get(sortKey)['num']
##				self.__debug('do initial model sort by %s/%i' % (sortKey,colnum))

# removed for qt5
##		self.gridView.rowCountChanged.emit(len(self.controller.DATA))
##		(QtCore.SIGNAL("rowCountChanged(int)"),
##		                   len(self.controller.DATA)) # deprecate?

##		if groupBy:
##			self.gridView.setRootIsDecorated(True)
##			self.gridView.setUniformRowHeights(False)
##			self.gridView.spanAll()
##			self.gridView.expandAll()
##		else:
##			self.gridView.setRootIsDecorated(True)
##			self.gridView.setUniformRowHeights(False)

##		if sortBy: # do we really do this here, naah?
##			if isinstance(sortBy, basestring):
##				sortBy = self.columns().getColNum(sortBy)
##			self.sortBy = sortBy
##			# todo: don't sort if default; data is already sorted
##			model.sort(sortBy,0)# HAAHAHAH!


##	if qsconfig.PERSIST_MODEL:
##		def clear(self, clear_model=False):
##			self.__debug('')
##			#if clear_model:
##			self.controller.clear()
##			##		else:
##			##			# clear each view. This preserves the model data. Not sure why we would
##			##			# want that but hey. Maybe we shouldn't clear the model at all.
##			##			# Test that later
##			##			self.gridView.clear()
##			##			self.boxView.clear()
##	else:
	def clear(self, clear_model=False):
		self.__debug('')
		#print DeprecationWarning('ViewManager.clear()')
		if clear_model:
			self.controller.clear()
		else:
			# clear each view. This preserves the model data. Not sure why we would
			# want that but hey. Maybe we shouldn't clear the model at all.
			# Test that later
			self.gridView.clear()
			self.boxView.clear()


	def setupLayout(self, parent):
		self.__debug('')

		# goddamn: QLayout: Attempting to add QLayout "" to EntityPage_mainWidget "", which already has a layout
		#self.mainLayout = parent.layout()

		self.mainLayout = QtGui.QVBoxLayout()
		self.mainLayout.setContentsMargins(0, 0, 0, 0) # left top right bottom
		self.mainLayout.setSpacing(6)

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setContentsMargins(0, 0, 0, 0)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.addWidget(self.gridView)
		self.verticalLayout.addWidget(self.boxView)
		self.mainLayout.addLayout(self.verticalLayout)

		# bottom limit warning label
		self.bottomBar = QtGui.QWidget()#self)
		self.bottomBar.setMaximumHeight(25)

		l = QtGui.QHBoxLayout(self.bottomBar)
		l.setMargin(0)

		l.addItem(QtGui.QSpacerItem(1, 2, QtGui.QSizePolicy.Expanding,
		                            QtGui.QSizePolicy.Minimum))

		self.bottomLabel = QtGui.QLabel('satan pupp')
		self.bottomLabel.setOpenExternalLinks(False)
		self.bottomLabel.setStyleSheet('color: rgb(180,180,180);')
		l.addWidget(self.bottomLabel)
		self.bottomBar.setContentsMargins(0, 5, 20, 0)

		def SATAN_I_HELVETE(*x):
			self.controller.signal_reload_no_limit_for_fucks_sake.emit()
		self.bottomLabel.linkActivated.connect(SATAN_I_HELVETE)

		self.verticalLayout.addWidget(self.bottomBar)
		self.bottomBar.hide()

		return self.mainLayout


	def setLayout(self, which):
		self.__debug('')
		which = which or 'gridView'

		if which==self.which:
			if which=='gridView':#and self.currentView!=self.gridView:
				# bug: this isnt always set - at least not in shot details.set_values
				# NOOOOO i dont  think it was a bug anyway, jsut me being stupid. test later
				self.currentView = self.gridView
			elif which in ('boxView', 'cardView'):# and self.currentView!=self.boxView:
				self.currentView = self.boxView
			return

		self.which = which
		self.currentViewType = which

		if which=='gridView':
			self.controller.MODEL.groupable = True
			self.gridView.show()
			self.boxView.hide()
			self.currentView = self.gridView

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(True)
				self.toolbar.groupingButton.setEnabled(True)

			grouping = self.controller.savedSettings.grouping()
			if grouping:
				self.controller.setGroupingNEW(grouping, 'ViewManager.setLayout')
##				self.controller.MODEL.setGrouping(self.controller.grouping())
##				self.controller.MODEL.clear(emitLayoutChanged=False)
##				self.controller.MODEL.modelGroupBy = self.controller.grouping()
##				self.controller.MODEL.setupModelData()
####				self.controller.MODEL.clear(emitLayoutChanged=False)
####				self.controller.MODEL.setupModelData()
####				self.gridView.setGrouping(self.controller.MODEL.modelGroupBy)

		elif which in ('boxView', 'cardView'):
			self.controller.MODEL.groupable = False

			self.gridView.hide()
			self.boxView.show()
			self.currentView = self.boxView

			self.boxView.delegate.FISKEFEST = which=='cardView'

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(False)
				self.toolbar.groupingButton.setEnabled(False)

			# TODO: update view totally, don't crash with persistsne model pain?
			if self.controller.grouping():
				self.controller.MODEL.clear(emitLayoutChanged=False)
				self.controller.MODEL.modelGroupBy = ''
				self.controller.MODEL.setupModelData()
		#self.switchViews.emit(which)

##	def onSwitchView(self, which):
##		if which=='treeView':
##			self.toolbar.groupingButton.setEnabled(True)
##		else:
##			self.toolbar.groupingButton.setEnabled(False)

	def view(self): return self.controller.VIEW
	def data(self): return self.controller.DATA
	def model(self): return self.controller.MODEL
	def columns(self): return self.controller.COLUMNS

	def setThumbSize(self, size):
		self.__debug('')
		self.boxView.setThumbSize(size)
		#self.toolbar.horizontalSlider.setToolTip(str(size))

	"""
	if SYNC_SELECTION:
		_onSelectionChangedTimer = 0
		def onSelectionChanged(self, which, indexes):
			tm = time.time()
	##		#self.__debug('')
	##		# this is called fired by view.selectuionChanged2 signal, which passes dicts of selection data
	##		# we only need the indexes here
	##		#indexes = [x['index'] for x in items]

			#selectionModel_treeView = self.VIEW.selectionModel()
			#selectionModel_listView = self.boxView.selectionModel()
			#selectionModel_treeView.clear()
			#selectionModel_listView.clear()

			self.gridView.blockSignals(True)
			self.boxView.blockSignals(True)

			if which=='listView':
				selectionModel =  self.gridView.selectionModel()
			else:
				selectionModel =  self.boxView.selectionModel()

			if not indexes:
				self.__debug('onSelectionChanged - clear %s %s' % (which, len(indexes)))
				selectionModel.clear()
			else:
				self.__debug('onSelectionChanged - set %s %s' % (which, len(indexes)))

				selectionModel.select(indexes[0], QItemSelectionModel.ClearAndSelect|QItemSelectionModel.Rows)
				if len(indexes)>1:
					for index in indexes[1:]:
						selectionModel.select(index, QItemSelectionModel.Select|QItemSelectionModel.Rows)

			self.gridView.blockSignals(False)
			self.boxView.blockSignals(False)
			self.controller.MODEL.layoutChanged.emit()
			self._onSelectionChangedTimer += time.time()-tm
			self.__debug(self._onSelectionChangedTimer)
	"""

	def connect(self, signalName, callback):
		self.__debug('')
		for view in self.views():
			if hasattr(view, signalName):
				getattr(view, signalName).connect(callback)


	def __view_commands():pass

	def getSelected(self):
		return self.currentView.getSelected()

	def getIndexes(self):
		return self.currentView.getIndexes()

	def getSelectedIndexes(self):
		return self.currentView.getSelectedIndexes()

	def setAcceptDrops(self, *x):
		[v.setAcceptDrops(*x) for v in self.views()]

	def setSelectionMode(self, mode):
		[v.setSelectionMode(mode) for v in self.views()]

	def selectRows(self, *args, **kwargs):
		"""Select rows by index or row number"""
		self.currentView.selectRows(*args, **kwargs)

	@qshot.catch_errors
	def selectRowsById(self, ids, emit_selection_changed=False,
	                   highlight=0, highlightColor=None, limit=666):
		self.selectRowsByKey('id', ids, emit_selection_changed,
		                     highlight, highlightColor)

	def selectRowsByKey(self, key, values, blockSignals=False,
	                   highlight=0, highlightColor=None):
		"""Select rows by index or row number"""
		self.__debug('selectRowsByKey %s, %s' % (key, values[:10]))
		view = self.currentView
		if not values:
			view.clearSelection(blockSignals=blockSignals)
			return
		if not isinstance(values, (list, tuple)):
			raise TypeError('values must be list')
		if any([x is None for x in values]):
			# We cant reselect rows if id isnt set on all rows
			return

		indexes, items = [], []
		for index in view.getRows(indexes=True):
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			rowValue = item.getRowCellValue(key)
			if rowValue in values:
				indexes.append(index)
				items.append(item)

		# OFF FOR NOW
		if highlight:
			for it in items:
				for cell in it.itemData:
					cell.highlightCell(self.model(), color=highlightColor,
					                   duration=highlight, blockSignals=True)

		view.clearSelection(blockSignals=True)
		if limit is None or len(indexes) <= limit:
			view.selectRows(indexes, blockSignals=blockSignals)


	def selectAll(self):
		self.currentView.selectAll()

	def clearSelection(self):
		if not focusedOnly or self.currentView.hasFocus():
			self.currentView.clearSelection()



##import menus
##class ViewToolbar(QtGui.QFrame):
##	setLayout = QtCore.pyqtSignal(str)
##	restoreDefaults = QtCore.pyqtSignal()
##	showHideColumns = QtCore.pyqtSignal(str)
####	setGroupBy = QtCore.pyqtSignal(str)
####	setGroupingOff = QtCore.pyqtSignal()
####	expandAll = QtCore.pyqtSignal()
####	collapseAll = QtCore.pyqtSignal()
##
##	def __init__(self, parent, controller, columns, treeView, direction='vertical'):
##		super(ViewToolbar, self).__init__(parent)
##		self.controller = controller
##		self.columns = columns
##		self.gridView = treeView
##
##		color = 55
##		self.setStyleSheet("background-color: rgb(%i,%i,%i);" % (color,color,color))
##
##		self.setFrameShape(QtGui.QFrame.NoFrame)
##		self.setFrameShadow(QtGui.QFrame.Raised)
##		self.setLineWidth(0)
##
##		self.horizontalLayout = QtGui.QVBoxLayout(self)
##		self.horizontalLayout.setContentsMargins(5, 0, 0, 0) # left top right bottpom
##
####		if direction=='vertical'
####		spacerItem = QtGui.QSpacerItem(40, 8, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
####		self.horizontalLayout.addItem(spacerItem)
##
##
####		self.horizontalSlider = QtGui.QSlider(self)
####		self.horizontalSlider.setOrientation(QtCore.Qt.Horizontal)
####		self.horizontalSlider.setMaximumSize(QtCore.QSize(100, 15))
####
####		self.horizontalSlider.setMinimum(32)
####		self.horizontalSlider.setMaximum(720)
####		self.horizontalSlider.setValue(240)
####		self.horizontalSlider.hide()
####
####		self.horizontalLayout.addWidget(self.horizontalSlider)
##
##
##		self.addShowTreeViewButton()
##		self.addShowListViewButton()
##
##		#label = QtGui.QLabel(' ')
##		#self.horizontalLayout.addWidget(label)
##
##		self.addColumnVisButton()
##		self.addGroupingButton()
##
##		label = QtGui.QLabel(' ')
##		self.horizontalLayout.addWidget(label)
##
##		#spacerItem = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
##		#self.horizontalLayout.addItem(spacerItem)
##
##	def addShowTreeViewButton(self):
##		button = self.showTreeButton = \
##		    makeButton(self, self.horizontalLayout, '',
##		               (_icons+"columns-dark.png"), tooltip = 'Show grid view',
##		               iconWidth=10, iconHeight=10, width=10, height=10)
##		button.clicked[bool].connect(lambda x: self.onSetLayout('treeView'))
##		self.showTreeButton.setCheckable(True)
##		self.showTreeButton.setChecked(True)
##
##
##	def addShowListViewButton(self):
##		button = self.showThumbnailsButton = \
##		    makeButton(self, self.horizontalLayout, '',
##		               (_icons+"thumbnails-dark.png"),
##		               tooltip = 'Show thumbnail view',
##		               iconWidth=10, iconHeight=10, width=10, height=10)
##		button.clicked[bool].connect(lambda x: self.onSetLayout('listView'))
##		self.showThumbnailsButton.setCheckable(True)
##
##	def addColumnVisButton(self):
##		# https://bugreports.qt-project.org/browse/QTBUG-2036 - arrow on button
##
##		self.columnVisButton = makeButton(self, self.horizontalLayout, '',
##				                        _icons+"columnsHide-dark.png",
##		                                tooltip = 'Show grid view',
##		                                iconWidth=10, iconHeight=10, width=10, height=10)
##
##		self.columnsMenu = menus.ColumnsMenu(self, self.columns)
##		self.columnVisButton.setMenu(self.columnsMenu)
##		self.columnVisButton.setStyleSheet("background-color: rgb(%i,%i,%i);" % (111,111,111))
##
##		self.columnsMenu.changed.connect(lambda x: self.showHideColumns.emit(x))
##		self.columnsMenu.restoreDefaults.connect(lambda: self.restoreDefaults.emit())
##
####		self.groupingMenu.expandAll.connect(self.expandAll)
####		self.groupingMenu.collapseAll.connect(self.collapseAll)
####		self.groupingMenu.setGroupBy.connect(self.setGroupBy)
####		self.groupingMenu.setGroupingOff.connect(self.setGroupingOff)
##
##
##	def addGroupingButton(self):
##		button = self.groupingButton = \
##		    makeButton(self, self.horizontalLayout, '',
##		               (_icons+"grouping-dark.png"), tooltip='Show thumbnail view',
##		               iconWidth=10, iconHeight=10, width=10, height=10)
##		self.groupingMenu = menus.GroupingMenu(self, self.columns, '', self.gridView)
##		button.setMenu(self.groupingMenu)
##		button.setStyleSheet("background-color: rgb(%i,%i,%i);" % (111,111,111))
##
##		self.groupingMenu.restoreDefaults.connect(lambda: self.restoreDefaults.emit())
##
##
##
##
##	def onSetLayout(self, which):
##		if which=='treeView':
##			#self.horizontalSlider.hide()
##			self.showTreeButton.setChecked(True)
##			self.showThumbnailsButton.setChecked(False)
##		else:
##			#self.horizontalSlider.show()
##			self.showTreeButton.setChecked(False)
##			self.showThumbnailsButton.setChecked(True)
##		self.setLayout.emit(which)


# button context menu YEAH
##		self.showColumnsButton.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
##		self.connect(self.showColumnsButton,
##				     QtCore.SIGNAL('customContextMenuRequested(const QPoint&)'),
##				     lambda point: self.columnsMenu.exec_(
##				             self.showColumnsButton.mapToGlobal(point))
##				     )

##        # create context menu
##        self.popMenu = QtGui.QMenu(self)
##        self.popMenu.addAction(QtGui.QAction('test0', self))
##        self.popMenu.addAction(QtGui.QAction('test1', self))
##        self.popMenu.addSeparator()
##        self.popMenu.addAction(QtGui.QAction('test2', self))
##
##    def on_context_menu(self, point):
##        # show context menu
##        self.popMenu.exec_(self.button.mapToGlobal(point))

##def makeButton(parent, layout, text, iconPath, slot=None, width=None, height=None,
##               flat=True, iconWidth=16, iconHeight=16, enabled=True, tooltip=''):
##	from _dependencies.context import PushButton
##	with PushButton(parent, layout) as button:
##		button.setText(text)
##		if iconPath:
##			button.setIcon(QtGui.QIcon(iconPath))
##			button.setIconSize(QtCore.QSize(iconWidth, iconHeight))
##			button.setFlat(flat)
##
##		if slot:
##			button.clicked[bool].connect(slot)
##		if not enabled:
##			button.setDisabled(True)
##
##		if tooltip:
##			button.setToolTip(tooltip)
##			button.setStatusTip(tooltip)
##
##		if width:
##			border = 8
##			button.setMinimumSize(QtCore.QSize(width+border, height+border))
##			button.setMaximumSize(QtCore.QSize(width+border, height+border))
##
##		# stylesheet to show gradient on checked pushbuttons, and hide menu arrow
##		hex_42 = '2a2a2a'
##		hex_60 = '3c3c3c'
##		hex_68 = '444444'
##		hex_red = 'ff0000'
##		'''
##		button.setStyleSheet('
##
##		    QPushButton:pressed {
##		        background-color: #3c3c3c;
##		    }
##		    QPushButton:checked {
##		        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
##                                           stop: 0 #%(hex_60)s, stop: 1 #%(hex_68)s);
##		    }
##		'''
##
##		button.setStyleSheet('''
##
##		    QPushButton:pressed {
##		        background-color: #3c3c3c;
##		    }
##
##		    QPushButton:checked {
##		        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
##                                           stop: 0 #%(hex_42)s, stop: 1 #%(hex_60)s););
##		    }
##
##		    QPushButton:default {
##		        border-color: navy; /* make the default button prominent */
##		    }
##
##		    QPushButton::menu-indicator {
##		        image: url(iconarchive-Aqua-Ball-Green-icon.png);
##		        subcontrol-origin: padding;
##		        subcontrol-position: bottom right;
##		    }
##
##		    QPushButton::menu-indicator:pressed, QPushButton::menu-indicator:open {
##		        position: relative;
##		        top: 12px; left: 12px; /* shift the arrow by 2 px */
##		    }
##		''')
##
##	#layout.addWidget(button)
##
##	return button
##
##
##
##
##
###import ui.view_sideBar_ui
##
##class SideBar(QtGui.QFrame):
##	def __init__(self, parent=None):
##		super(SideBar, self).__init__(parent)
##		ui.view_sideBar_ui.Ui_Frame().setupUi(self)