import os, time

from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import QSettings, QObject, SIGNAL
from qshot.qt.QtGui import QMessageBox, QVBoxLayout, QListView, QItemSelectionModel
import qshot.qgrid.view
import qshot.loggers
import qshot.config as qsconfig
import qshot.qgrid.config as qgrid_config

_icons = os.path.dirname(__file__) + '/ui/icons/'
SYNC_SELECTION = False
class ViewManager(object):

	__logname = 'qgrid.ViewManager'
	__info    = qshot.loggers.register_logger(__logname).info
	__debug   = qshot.loggers.register_logger(__logname).debug
	__nag     = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug

	#doubleClicked = QtCore.pyqtSignal(QtCore.QModelIndex)

	def __init__(self,
	             parent = None,
	             classes=None,
	             controller = None,
	             model = None,
	             #rowHeight=None,
	             sortBy = '',
	             groupBy = '',
		         decoration = None,
	             gridConfig = None,
	             globalGridConfig = None,
	             setupLayout = True,
	             initialView = 'gridView',
	             **kwargs):
		self.__debug('')
		if kwargs:
			self.__debug('ViewManager kwargs:' + unicode(kwargs))
		self._parent = parent
		self.classes = classes
		self.controller = controller

		self.gridConfig = gridConfig # columns visibility, etc

		if 'Config' in str(type(globalGridConfig)):
			# HACK - fix this! Somethimes Config is passed, sometimes Config.gridConfig
			self.globalGridConfig = globalGridConfig.gridDefaults
		else:
			self.globalGridConfig = globalGridConfig

		# make sure that all expected values are present in gridConfig
		for k, v in qgrid_config.grid_defaults.items():
			if k not in self.globalGridConfig:
				self.globalGridConfig[k] = v


##		elif 'initial_project' in :
##			# HACK - fix this! Somethimes Config ios passed, sometimes Config.gridConfig
##			self.globalGridConfig = self.globalGridConfig.gridDefaults

		#self.rowHeight = rowHeight
		self.decoration = decoration
		self.args = {
		    'sortBy': sortBy,
		    'groupBy': groupBy
		}
		self.model = model
		self.which = ''
		self.GROUPINGCOCK = None
		self.currentView = None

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
##			print 'ViewManager.currentView dunno'
##			return self.gridView

	def setupTreeViews(self, **kwargs):
		self.__debug('')
		self.gridView = self.classes['View'](
			parent = self._parent,
			controller = self.controller,
			classes = self.classes,
			model = self.model,
		    gridConfig = self.gridConfig,
		    globalGridConfig = self.globalGridConfig,
			decoration = self.decoration,
		    thumbnailRatio = kwargs['thumbnailRatio'])
		#self.gridView.setFrameShape(QtGui.QFrame.NoFrame)

		self.model.initialLoad = False
		self.gridView._updateThumbnailSize()

		#self.model().setHeaderData(1, Qt.Vertical, "Summe", Qt.DisplayRole)
		#self.gridView.header().setModel(self.model) # not in use, i think
		#self.gridView.setColumnWidths(self.columns().getColumnWidths(), resizeTheRest=True)

		self.boxView = qshot.qgrid.view.ListView(parent=self._parent,
		                                         controller = self.controller,
		                                         classes = self.classes,
		                                         gridConfig = self.gridConfig,
		                                         globalGridConfig = self.globalGridConfig,
		                                         thumbnailRatio = kwargs.get('thumbnailRatio'))
		self.boxView.setModel(self.model)
##		#self.boxView.setFrameShape(QtGui.QFrame.NoFrame)
##		#self.model.DATA_SORTED.connect(self.gridView._onDataSorted)
##		#self.model.DATA_SORTED.connect(self.boxView._onDataSorted)
##
##		if SYNC_SELECTION:
##			self.boxView.selectionChanged_indexes.connect(
##			    lambda indexes: self.onSelectionChanged('listView', indexes))
##
##			self.gridView.selectionChanged_indexes.connect(
##				lambda indexes: self.onSelectionChanged('treeView', indexes))
##
##
##			#self.gridView.selectionChangedSignal.connect(
##			#	lambda indexes: self.onSelectionChanged('treeView', indexes))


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


		self.gridView.emit(QtCore.SIGNAL("rowCountChanged(int)"),
		                   len(self.controller.DATA)) # decrepate?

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


	if qsconfig.PERSIST_MODEL:
		def clear(self, clear_model=False):
			self.__debug('')
			#if clear_model:
			self.controller.clear()
			##		else:
			##			# clear each view. This preserves the model data. Not sure why we would
			##			# want that but hey. Maybe we shouldn't clear the model at all.
			##			# Test that later
			##			self.gridView.clear()
			##			self.boxView.clear()
	else:
		def clear(self, clear_model=False):
			self.__debug('')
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

		return self.mainLayout


	def setLayout(self, which):
		self.__debug('')
		which = which or 'gridView'

		if which==self.which:
			return

		self.which = which
		self.currentViewType = which

		if which=='gridView':
			self.model.groupable = True
			self.gridView.show()
			self.boxView.hide()
			self.currentView = self.gridView

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(True)
				self.toolbar.groupingButton.setEnabled(True)

			if self.model.modelGroupBy and qsconfig.VIEW_GROUPING:
				#self.model.clear(emitLayoutChanged=False)
				#self.model.setupModelData()
				self.gridView.setGrouping(self.model.modelGroupBy)

		elif which in ('boxView', 'cardView'):
			self.model.groupable = False

			self.gridView.hide()
			self.boxView.show()
			self.currentView = self.boxView

			self.boxView.delegate.FISKEFEST = which=='cardView'

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(False)
				self.toolbar.groupingButton.setEnabled(False)

			if qsconfig.VIEW_GROUPING:
				# TODO: update view totally, don't crash with persistsne model pain?
				if self.model.modelGroupBy:
					self.model.clear(emitLayoutChanged=False)
					self.model.setupModelData()
		else:
			raise ValueError("Must be 'gridView' or 'boxView'")

		#if self.model.modelGroupBy:
		#	self.model.layoutChanged.emit()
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

	def setAcceptDrops(self, *x):
		[v.setAcceptDrops(*x) for v in self.views()]

	def getSelected(self):
		return self.currentView.getSelected()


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
##		button.clicked.connect(lambda x: self.onSetLayout('treeView'))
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
##		button.clicked.connect(lambda x: self.onSetLayout('listView'))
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
##			button.clicked.connect(slot)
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