from __future__ import print_function, absolute_import
from qshot.qsix import long, unicode, basestring, range2

__all__ = ['Controller']

import sys, time
import warnings

import qshot.qt
from qshot.qt import QtGui, QtCore, Qt

import qshot
import qshot.config as _qsconfig
import qshot._timing
from qshot import constants as c
from qshot import _NAVIGATION_HELPER as _NAV
from . import config as _qgrid_config
from . import config as _qgcnf
from . import view as _qgrid_view
from . import view_manager as _view_manager
from . import model as _qgrid_model
from . import data as _qgrid_data
from . import columns as _qgrid_columns
from . import menus as _qgrid_menus
from . import grouping as _qgrid_grouping
from . import preferences as _qgrid_preferences
from . config import CRASHY
from . import config as _cnf
from . import GLOBAL_GRID_OPTIONS

from qshot import loggers
_LOADLOG = loggers.getLogger('qshot.qgrid_loading')
_LOADLOG.setLevel(_qgrid_config.LOGLEVELS['qshot.qgrid_loading'])

if qshot.TYPE_CHECKING:
	from qshot import qgrid

class Controller(QtCore.QObject):
	# Use __log, not __log as we may want to see log statements from subclasses
	# of this even if qgrid logger is disabled
	__log = loggers.getLogger('qshot.qgrid.Controller')
	__log.setLevel(_qgrid_config.LOGLEVELS['qshot.qgrid.controller'])

	signal_command_view = QtCore.Signal(str, dict)
	'''Any kind of command that may be emitted from a context menu. Use this to
	send arbitrary signals from view context _qgrid_menus to any parent gui widget.'''

	signal_dataLoaded = QtCore.Signal(object)
	'''Emitted whenever new data has been loaded into the model'''

	signal_doubleClick = QtCore.Signal(object, object)
	signal_gridSelectionChanged = QtCore.Signal(dict)
	signal_afterGridSelectionChanged = QtCore.Signal(dict)
	signal_mouseReleased = QtCore.Signal(object, list) # @d939 Subtab change NotePanel etc
	signal_modelDataEdited = QtCore.Signal(dict)
	signal_injectedColumn  = QtCore.Signal(str, dict)
	signal_delayedLoad     = QtCore.Signal(str, dict)
	signal_groupingChanged = QtCore.Signal(list)

	# some hack, used on Task page for loading all tasks. Not implemented in 3.0 yet
	signal_reload_no_limit_for_fucks_sake = QtCore.Signal()

	def __init__(self,
		         parent = None,
		         classes = None,
	             subtabNameHack = None,
	             APPX = None,
		         data = None,
		         columnConfig = None,
	             config_page = None,

		         initialView = '',
		         junior = False,
				 showSwitchWidget = True,

		         # grid config
		         acceptDropXXX = False,
		         enableDragXXX =  False,
				 acceptEntityDrop = None, # What kind of entity types can be dropped into various pages

	             overrideSavedGrouping = False, # grouping branch only
	             defaultGrouping = None,

	             sort2016 = None,
	             defaultSorting = None,

				 showCustomColumns = False,

	             instaLoadThumbnails   = False,
		         alternatingRowColors = _qgrid_config.delegate_defaults['alternatingRowColors'],
		         highlightSelectedRow = _qgrid_config.delegate_defaults['highlightSelectedRow'],
		         hoverCells           = _qgrid_config.delegate_defaults['hoverCells'],
		         hoverRows            = _qgrid_config.delegate_defaults['hoverRows'],
		         minimumColumnWidth   = _qgrid_config.delegate_defaults['minimumColumnWidth'],
		         minimumRowHeight     = _qgrid_config.delegate_defaults['minimumRowHeight'],
		         maximumRowHeight     = None,
		         rowHeight            = None,#_qgrid_config.delegate_defaults['minimumRowHeight'],
		         cardWidth            = _qgrid_config.delegate_defaults['cardWidth'],

		         # grid delegate
		         showHorizontalLines  = _qgrid_config.delegate_defaults['showHorizontalLines'],
		         showVerticalLines    = _qgrid_config.delegate_defaults['showVerticalLines'],
		         showGridLines        = _qgrid_config.delegate_defaults['showGridLines'],
		         showColumnBorders    = True,
		         showTree             = True,
		         showBottomBorder     = True,
		         qsettingsRefactorHack2024 = None,

		         colors = None, # not implemented
##	             dark = True,
##	             focusShit = True,
		         thumbnailRatio = 1,
	             htmlHeaders = None,

		         lazy = False,
	             objectName2018 = '',
	             logName = '',
	             **additionalGridConfigOptionsOhMyGodWhatAmess
		         ):

		self.__log.debug('Init Grid controller (%s)' % objectName2018)
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		super(Controller, self).__init__(parent)
		qshot.qt.setStrictObjectName(self, objectName2018)
		self._logName = logName or objectName2018
		for k in ('app', 'app_id', 'app_id_REFACTOR_2015', 'name',
		          'objectName', 'columnWidth_overrideShitbang'):
			if additionalGridConfigOptionsOhMyGodWhatAmess.get(k):
				qshot.RAISE_HELL(k)

		if APPX:
			# self.appGrid is the same as self.app on parent, but we name it
			# like that to make finding it easier
			self.appGrid = qshot.core.connect_to_app2(self, APPX, 'Controller')
		else:
			self.appGrid = None
			qshot.RAISE_HELL('no app passed to grid controller')

		self._globalGridOptions2018 = GLOBAL_GRID_OPTIONS.copy()
		if self.appGrid and hasattr(self.appGrid, 'global_config'):
			self._globalGridOptions2018.update(
				self.appGrid.global_config.savedQsettings['qgrid']
				)
			# Restore threading - in case it was disabled by user in previous session.
			# The threads must be started when instancing filmstrip delegate,
			# so can't be off by default
			self._globalGridOptions2018['pixmap_thread'] = True

		self._initialArguments = locals().copy()
		del(self._initialArguments['self'])

		if not objectName2018:
			self.__log.warn('You must define a unique name for this group of views')

		self._subtabNameHack = subtabNameHack
		self.gridView = None # type: _qgrid_view.TreeView
		self.boxView = None # type: _qgrid_view.TreeView
		#self.MODEL = None # type: _qgrid_model.TreeModel


		self._widgets = {'viewButtons': None,
		                 'toolBar': None,
		                 'copyDataDialog': []}

		self.gridConfig = {
			'acceptDropXXX': acceptDropXXX,
			'enableDragXXX': enableDragXXX,
			'acceptEntityDrop': acceptEntityDrop or [],
			'htmlHeaders': htmlHeaders or {},
			'showSwitchWidget': showSwitchWidget,

		    #'grouping2016': grouping2016,
		    'defaultGrouping': defaultGrouping,
		    'overrideSavedGrouping': overrideSavedGrouping,
		    'sort2016': sort2016,
		    'defaultSorting': defaultSorting,

		    'config_page':config_page,
##		    'focusShit':  focusShit,
		    c.CUSTOM_COLUMS_ENABLED: showCustomColumns,

			'delegates':  {
		        'instaLoadThumbnails': instaLoadThumbnails,
				'cardWidth': cardWidth,
				'thumbnailRatio': thumbnailRatio,
				'alternatingRowColors': alternatingRowColors,
				'highlightSelectedRow': highlightSelectedRow,
				'hoverCells': hoverCells,
				'hoverRows': hoverRows,
				'showHorizontalLines': showHorizontalLines,
				'showVerticalLines': showVerticalLines,
				'minimumColumnWidth': minimumColumnWidth,
				'minimumRowHeight': minimumRowHeight,
				'maximumRowHeight': maximumRowHeight,
				'delegateRowHeight': rowHeight or minimumRowHeight,
				'showGridLines': showGridLines,
				'showColumnBorders': showColumnBorders,
				'showTree': showTree,
				'showBottomBorder': showBottomBorder,
			}
		}
		# What a mess this is...
		#if additionalGridConfigOptionsOhMyGodWhatAmess:
		#	qshot.RAISE_HELL('additionalGridConfigOptionsOhMyGodWhatAmess')
		self.gridConfig.update(additionalGridConfigOptionsOhMyGodWhatAmess)

		self.savedSettings = _qgrid_preferences.GridPreferences(
			self, qsettingsRefactorHack2024
		)

		self._initialLoadDone = False

		self.args = {
			##'sortBy': sortBy,
			##'groupBy': groupBy,
			'initialView': initialView,
			'junior': junior
		}

		self.DIE = False
		tm = time.time()

		self._classes = classes and classes or {}

		# fix uppercase stupidity
		if any([x in self._classes for x in ('view', 'model', 'data', 'columnlist')]):
			qshot.RAISE_HELL('classes lowercase')
		self._classes.update({
			c.QGRID_VIEW:       self._classes.get(c.QGRID_VIEW,       self._classes.get('view',    _qgrid_view.TreeView)),
			c.QGRID_MODEL:      self._classes.get(c.QGRID_MODEL,      self._classes.get('model',   _qgrid_model.TreeModel)),
			c.QGRID_DATA:       self._classes.get(c.QGRID_DATA,       self._classes.get('data',    _qgrid_data.DisplayData)),
			c.QGRID_COLUMNLIST: self._classes.get(c.QGRID_COLUMNLIST, self._classes.get('columnlist', _qgrid_columns.ColumnList)),
			c.QGRID_MENU:       self._classes.get(c.QGRID_MENU,       _qgrid_menus.ViewContextMenu),
		})
		if _cnf.COLUMNS_RESTORE_DEFAULTS:
			self._columnsConfig = columnConfig
			self.COLUMNS = self._classes[c.QGRID_COLUMNLIST](
				columnConfig,
				gridConfig = self.gridConfig
			)
			isinstance(self.COLUMNS, _qgrid_columns.ColumnList)
		else:
			self._initColumns(columnConfig)

		self.DATA = None #self._setupData(data)
		self.MODEL = self._setupModel()
		self.grouping2018 = _qgrid_grouping.Grouping2018(self)

		if not lazy:
			self._buildGrid()

			if data:
				self._loadGrid(data)

	def build(self):
		self.__log.debug('%s - Build' % self._logName)
		tm = time.time()

		self._setupViews(self.parent())

		self.gridView = self.viewManager.gridView
		self.boxView = self.viewManager.boxView
		self.cardView = None

		self.applyPreferences()
		self.__log.debug('Initialized view controller in %s seconds' % round(time.time()-tm, 3))
	_buildGrid = build

	if not _cnf.COLUMNS_RESTORE_DEFAULTS:
		def _initColumns(self, columnConfig):
			cls = self._classes[c.QGRID_COLUMNLIST]
			self.__log.debug('%s - Create columns (%s)' % (self._logName, cls))
			self.COLUMNS = cls(
				columns = columnConfig,
				columnOrder = self.savedSettings.get('columnOrder'),
				gridConfig = self.gridConfig
			) # type: qgrid.ColumnList

	def _setupModel(self, caller=''):
		_LOADLOG.debug('%s - Create model (%s)' % (self._logName, self._classes['Model']))
		caller += 'Cntr._setupModel > '
		model = self._classes['Model'](
			controller = self,
			data = self.DATA,
			columns = self.COLUMNS,
			savedSettings = self.savedSettings,
			sortConfig = self.getSort(),
			storeClass = self._classes.get(c.QGRID_STORE)
		)  # type: _qgrid_model.TreeModel
		isinstance(model, _qgrid_model.TreeModel)

		model.rebuildModel.connect(lambda: self._onDisplayDataBuilt(self.DATA))
		model.modelDataEdited.connect(lambda x: self.signal_modelDataEdited.emit(x))
		model.beforeSort.connect(self.beforeSort)
		model.afterSort.connect(self.afterSort)
		_LOADLOG.debug('Controller - Create model done')
		return model

	def beforeSort(self, numcol, order, initialSort):
		self._rowSelectionBeforeSort = [x.sourcedata['id'] \
		                                for x in self.VIEW.getSelected()]

	def afterSort(self, numcol, order, initialSort):
		self.viewManager.selectRowsById(self._rowSelectionBeforeSort)

	if _NAV:
		def _SELECTION_______________________________(x): pass

	def _selectNextPrevRow(self, which):
		selectedRowNumbers = [idx.row() for idx in self.selectedIndexes()]
		selectedRowNumbers = sorted(set(selectedRowNumbers))
		if not selectedRowNumbers:
			newIndex = self.model().index(0, 0)
		else:
			if which == 'next':
				newRow = selectedRowNumbers[-1] + 1
				if newRow >= self.model().rowCount():
					newRow = 0 # cycle from top
				newIndex = self.model().index(newRow, 0)
			else:
				newRow = selectedRowNumbers[0] + 1
				if newRow == -1:
					newRow = self.model().rowCount()-1
				newIndex = self.model().index(newRow, 0)

		self.viewManager.currentView.clearSelection()
		self.viewManager.selectRows([newIndex])

	def selectNext(self):
		self._selectNextPrevRow('next')

	def selectPrevious(self):
		self._selectNextPrevRow('previous')

	def selectedIndexes(self):
		return self.viewManager.currentView.selectedIndexes()

	def selectedItems(self):
		return self.viewManager.currentView.getSelectedItems()

	def _slectRowsById(self, *args, **kwargs):
		self.viewManager.selectRowsById(*args, **kwargs)

	def selectedData(self):
		# doesnt work w grouping
		return [x.itemRowSourceData
		        for x in self.viewManager.currentView.getSelectedItems()
		        if not x.isGroupingRow]

	if _NAV:
		def __VIEWS___________________________________(x): pass

	def _setupViews(self, parent):
		self.__log.debug('%s - Setup views' % self._logName)
		args = dict(
			parent = parent,
			classes = self._classes,
			controller = self,
			model = self.MODEL,
			sortBy = self.getSort(),
			groupBy = self.savedSettings.grouping2018,
			gridConfig = self.gridConfig, # merge
		    parentName2018 = self.objectName(),
		    ##APPX = self.appGrid
		)
		if self.savedSettings.get('currentView'):
			args['initialView'] = self.savedSettings['currentView']
		else:
			args['initialView'] = self.args['initialView']

		vm = self.viewManager = _view_manager.ViewManager(**args)

		for view in self.viewManager.views():
			view.signal_gridSelectionChanged__view\
				.connect(self.signal_gridSelectionChanged)
			view.signal_afterGridSelectionChanged__view\
				.connect(self.signal_afterGridSelectionChanged)
			view.signal_mouseReleased__view\
				.connect(self.signal_mouseReleased) # @d939 Subtab change NotePanel etc

		vm.gridView.restoreDefaults.connect(lambda *x: self.__settingsRestore(*x))
		vm.gridView.signal_setGrouping.connect(
		    lambda *x: self.setGroupingNEW(caller='gridView.signal', *x))
		vm.gridView.sig_setTaskGrouping.connect(lambda *x: self.setTaskGrouping(*x))
		vm.gridView.sig_showAdvancedGrouping.connect(
		    self.grouping2018.showAdvancedGroupingDialog)

		for view in (vm.gridView, vm.boxView):
			signal = view.doubleClicked
			signal.connect(lambda x, v=view: self.signal_doubleClick.emit(v, x))

		self.mainLayout = self.viewManager.mainLayout

		for view in self.viewManager.views():
			view.signal_command_view.connect(lambda *x: self.signal_command_view.emit(*x))

		if _qgcnf.firstColAutoHide:
			# always hide the grouphack column by default - view.SetGrouping will show it
			vm.gridView.hideColumn(_qgcnf.firstColName)
		else:
			vm.gridView.setColumnWidth(0, 0)

	def onSelectionChanged(self, which, indexes):
		self.__log.debug('')
		self.viewManager.onSelectionChanged(which, indexes)

	def onCellRequestRefresh(self, *x):
		"""Called from lazy cell classes when display value has been set."""
		# TODO: use dataChanged?
		# TODO: This can cause obscene slowdown if called by thumbnail from Gallery page, and maybe some others
		# called by Cell.__getattr__
		self.__log.debug('%s - Model requested refresh' % self._logName)
		self.MODEL.layoutChanged.emit()

	@property
	def views(self):
		qshot.RAISE_HELL('Controller.views')
		return self.viewManager

	if _NAV:
		def _LOAD____________________________________(x): pass

	def load(self, data=None, emit_layout_changed=True,
	         inject=False, highlight=None, slectRows=False, scrollTo=True,
			 secret=''):
		# FixMe: When loading grid, this gets called twice.
		#        First when clearing grid, then when populating. Stupid
		if not secret:
			qshot.RAISE_HELL('Controller.load')
		_LOADLOG.debug('%s - Load' % self._logName)

		if inject:
			qshot.RAISE_HELL('Controller.load inject')
			new_rows = self.DATA.addRows(data) # reloadRefactor
			self._onDisplayDataBuilt(self.DATA)
			#if slectRows:
			#	self.viewManager.selectRowsById([x['id'] for x in data])
			#if highlight:
			#	self.DATA.highlightRows(new_rows, highlight)
		else:
			data_class = self._classes['Data']
			assert _qgrid_data.DisplayData # navigation helper
			DATA = data_class(data,
							  columns = self.COLUMNS,
							  gridConfig = self.gridConfig,
							  requestRefreshCallback = (self.onCellRequestRefresh
														if CRASHY.setOnData_requestRefreshCallback
														else None),
							  controller = None
							  ) # type: _qgrid_data.DisplayData

			self._onDisplayDataBuilt(DATA)

		if highlight:
			self.__log.warn('Controller.load() - not implemented: highlight')
		if slectRows:
			self.viewManager.selectRowsById(slectRows, scrollTo=scrollTo)
	_loadGrid = lambda slf, *x, **xx: slf.load(secret='3e12er2r', *x, **xx)

	def clear(self, secret=''):
		if not secret:
			qshot.RAISE_HELL('Controller.clear secret')
		if self.DATA:
			if CRASHY.fixClearMethod:
				# Set new model with no data, then delete the old one Tis is stupid, but
				# gonna crash otherwise
				self._loadGrid(data=[], emit_layout_changed=False)
			else:
				# probably gonna crash
				self.DATA.clear()
				self.MODEL._modelClear()
	_clearGrid = lambda slf, *x, **xx: slf.clear(secret='q2qr2', *x, **xx)

	def _onDisplayDataBuilt(self, data):
		# FixMe: When loading grid, this gets called twice.
		#        First when clearing grid, then when populating. Stupid
		previousModel = self.MODEL
		previousData = self.DATA

		self.DATA = data # type: _qgrid_data.Data
		self.MODEL = self._setupModel() # type: _qgrid_model.TreeModel
		##if CRASHY.fixClearMethod:
		##	self.clear(previousModel, previousData, destroy=True)
		##else:
		if CRASHY.clearItems: # True
			for item in previousModel.store.allItems:
				item.__dict__ = {}
				if CRASHY.trackItems:
					allItems = _qgrid_model._ALL_FUCKING_ITEMS
					if item in allItems:
						allItems.pop(allItems.index(item))
			# [x  for x in _ALL_FUCKING_ITEMS if not x.__dict__]
			# del _ALL_FUCKING_ITEMS[:]
			# len(previousModel.store.allItems)

		if CRASHY.clearStore: # Empty previous TreeModel.store - True
			previousModel.store.__dict__.clear()
			previousModel.DESTROYED = self.objectName()
			# sys.getrefcount(previousModel.store)
			# gc.get_referrers(previousModel)

		assert _cnf._CRASHING_IS_BAD
		if CRASHY.clearModel: # Empty previous TreeModel - True
			"""
			Empty previous model and delete the objects when replacing the model
			on views. By then aborting any call to model.index() and model parent() on
			the previous model instance, we can probably avoid a problem that's been
			causing crashes and errors for several years - where various model methods
			continue being called on the previous model even though it has been deleted."""
			previousModel.__dict__.clear()
			previousModel.DESTROYED = self.objectName()

		if CRASHY.clearData and previousData is not None: # False
			previousData.__dict__.clear() # Empty previous DisplayData - very bad idea
			previousData.DESTROYED = self.objectName()

		if CRASHY.buildModel_deleteLater: # False
			previousModel.deleteLater()

		if CRASHY.buildData_deleteLater and previousData is not None: # no no no - False
			previousData.deleteLater()

		if CRASHY.dataEmitLayoutChanged: # false
			self.DATA.emitLayoutChanged.connect(lambda: self.MODEL.layoutChanged.emit())

		self.__log.debug('%s - Call views.updateViews()' % self._logName)
		self.viewManager.updateViews(self.MODEL)

		if len(data) and self.viewManager.currentViewType=='gridView':
			# if length is 0, we're just clearing the grid
			grouping2021 = self.gridGrouping()
			if grouping2021:
				self.MODEL._modelSetGrouping(grouping2021,
											 caller='Ctrl._onDisplayDataBuilt')
				self.gridView._viewSetGrouping(grouping2021)
				if self.grouping2018.autoCollapseGroups:
					self.VIEW.collapseAll()

		self.signal_dataLoaded.emit(self.sourceData())

		if CRASHY.buildModel_emitLayoutChanged:
			self.MODEL.layoutChanged.emit()

		if self.viewManager.currentViewType=='gridView' \
		   and data and not self._initialLoadDone:
			if self.savedSettings.get('selected')\
			   and len(self.savedSettings.get('selected')) < 666:
				self.viewManager.selectRowsById(self.savedSettings['selected'])
				self.VIEW._emitSelectionChange('after', caller='Controller._onDisplayDataBuilt')
			self._initialLoadDone = True

		if _qgrid_config.VERY_BIG_TOOLTIP:
			self.viewManager._setDebugToolTip()

	_gridUpdateRows = lambda slf, *x, **xx: slf.updateRows(secret=xx.pop('secret', 'skdjkdj'), *x, **xx)

	def updateRows(self, rowData, # type: list[dict]
				   insertNew=False,
				   selectNewRows=True, scrollToNewRows=True,
				   highlight=False, emitSelectionChanged=None, caller='', secret=None):
		"""
		Applies values from list of row data to corresponding grid rows.
		Rows that aren't already displayed are inserted if ``insertNew` is True.
		Only columns specified in each ``rowData`` entry are modified - the rest
		are left untouched.

		When just updating columns, it is sufficient to pass just row id and
		the changed data.::

		   [{'comment': u'nissebolle', 'id': 94139},
		    {'comment': u'nissebolle', 'id': 94140}]

		If the goal is to insert new rows, the whole shebang should be passed
		"""
		if not secret:
			qshot.RAISE_HELL('Dont call Rowdata.update directly')
		if emitSelectionChanged is not None:
			qshot.RAISE_HELL('pkay this is used')

		if _NAV:
			# navigation helpers...
			from .data import RowDataX, DisplayData # nav helper
			Controller.updateRows, Controller._gridUpdateRows # nav helper
			RowDataX.update, RowDataX._rowDataUpdate # nav helper
			DisplayData.updateRows, DisplayData._dataUpdateRows # nav helper
		# ..................................................

		##print('reloadRefactor updateRows')
		# The row data passed here must be the complete data, so in order to
		# fetch data from the database and add the results to an already
		# populated grid, use GridLoader.load17(), which will do the actual
		# database query and then pass the results to here
		# FixMe: Clear cache -- FixMeMeMe - does it really have to be the complete data?
		self.__log.debug('updateRows (%i entities), caller: %s' % (len(rowData), caller))

		if emitSelectionChanged is not None:
			qshot.RAISE_HELL('okay this is used')

		if not isinstance(rowData, (list, tuple)) and 'entitylist' not in str(type(rowData)):
			rowData = [rowData]

		if not self.DATA:
			# Hmm... DisplayData isn't set when grid is empty - like when
			# no filters matched - which causes problems when we add new rows
			if not insertNew:
				raise qshot.exc.ArgumentError('Found no matching rows to update'
											  '- try passing `insertNew=True`')
			else:
				self.load(rowData)
				return

		# DO IT.........................................................................
		newRows, existingRows = self.DATA._dataUpdateRows(rowData, insertNew=insertNew)
		# ........................................................................DID IT

		if newRows and CRASHY.refreshModelAfterUpdate: # True
			# Force a reload of the grid model. We kind'a don't need to do this,
			# but might get issues with sorting and grouping otherwise
			self._onDisplayDataBuilt(self.DATA)
		elif not qshot._PY3:
			# I'm not sure, but this MAY be the cause for a lot of problems
			# with columns grouping/auto-resizing
			self.MODEL.layoutChanged.emit()

		if newRows:
			ids = [x['id'] for x in newRows]
			if selectNewRows:
				self.viewManager.selectRowsById(ids, emitSelectionChanged) # highlight, highlightColor
			if scrollToNewRows:
				self.viewManager.scrollToById(ids)
		#if not newRows

	assert qshot.constants.QGRID_UPDATEROWS

	''' # deprecate24
	def _updateRowsOnControllerDEPRECATED(self, rows, insertNew=False, refreshModel=True):
		"""Not much used - pretty much only when adding thumbnails"""
		if CRASHY.deprecateInjectGrid:
			if 'dev' in __file__:
				raise ArithmeticError('FUCK THIS FUUUUUUUUUCK')
		currentSelection = [x['id'] for x in self.selectedData()]
		if not self.DATA:
			# Hmm... DisplayData isn't set when grid is empty - eg no filters
			# matched - which causes problems when we add new rows
			if not insertNew:
				raise qshot.exc.ArgumentError('Found no matching rows to update'
				                          '- try passing `insertNew=True`')
			else:
				self._loadGrid(rows)
				return
		new, updated = self.DATA._dataUpdateRows(rows, insertNew)
		# For rows that exist in grid, inject passed data into each row's source data.
		# For missing rows, add them to sourceData if `insertNew` is True, or
		#raise an exception. Matching is done on the id column
		if refreshModel:
			# Force a reload of the grid model. We kind'a don't need to do this,
			# but might get issues with sorting and grouping otherwise
			self._onDisplayDataBuilt(self.DATA)
			selectRows = [x['id'] for x in new] if new else currentSelection
			self.viewManager.selectRowsById(selectRows, emitSelectionChanged=len(new)>0,
											highlight=1, highlightColor=None)
		else:
			self.MODEL.layoutChanged.emit()
	'''

	def clearSelection(self, focusedOnly=False, secret=''):
		if not secret: qshot.RAISE_HELL('Controller.clearSelection')
		self.__log.debug('%s - clear selection' % self._logName)
		if not focusedOnly or self.viewManager.gridView.hasFocus():
			self.viewManager.gridView.clearSelection()
		if not focusedOnly or self.viewManager.boxView.hasFocus():
			self.viewManager.boxView.clearSelection()
	_qg_clearSelection = lambda slf, *x, **xx: slf.clearSelection(secret='d1dd', *x, **xx)

	if _NAV:
		def _LAYOUT__________________________________(x): pass

	def setViewLayout(self, x):
		self.__log.debug(x)
		self.viewManager._vm_setLayout(x)
		self.MODEL.layoutChanged.emit()

	def _setupViewButtons(self, viewButtonsController):
		self.__log.nag('%s - Setup view buttons (%s)' % (self._logName, viewButtonsController))
		self._widgets['viewButtons'] = viewButtonsController
		if not self._widgets['toolBar']:
			self._widgets['toolBar'] = viewButtonsController.parent()

		viewButtonsController.signal_setView.connect(lambda x: self.setViewLayout(x))
		viewButtonsController.signal_setThumbSize.connect(lambda x: self.boxView.setThumbSize(x))
		viewSlider = viewButtonsController.buttonWidget.viewSlider_thumbnails
		viewSlider.setVisible(self.savedSettings.get('currentView') in ('boxView','cardView'))

		def _storeVisibleRows():
			view = self.viewManager.currentView
			view._visibleRowsWhenSizeSliderPressed = \
			    [(ix.row(),ix.column()) for ix in view.visibleIndexes()]
		viewButtonsController.signal_viewSliderPressed.connect(_storeVisibleRows)

	if _NAV:
		def _GROUPING_SORTING________________________(x): pass

	def getSort(self):
		self.__log.nag('%s - Get sort' % self._logName)
		if hasattr(self, 'MODEL'):
			self.__log.nag('%s - Get sort 1' % self._logName)
			return self.MODEL.modelSortConfig

		if 'SORT_FIELD' in self.COLUMNS: # AHCK
			self.__log.nag('%s - Get sort 2' % self._logName)
			return {
				'name': 'SORT_FIELD',
				'num': self.COLUMNS.get('SORT_FIELD')['num'],
				'direction': Qt.AscendingOrder
			}

		if self.savedSettings.sort2016:
			self.__log.nag('%s - Get sort 3' % self._logName)
			if 'direction' not in self.savedSettings.sort2016: # PySide2 issue
				self.__log.warn('direction missing from saved sortConfig')
				self.savedSettings.sort2016['direction'] = Qt.AscendingOrder
			return self.savedSettings.sort2016
		else:
			for sortKey in ('code', 'name', 'Name'):
				if sortKey in self.COLUMNS.getColumnNames():
					colnum = self.COLUMNS.get(sortKey)['num']
					self.__log.debug('do initial model sort by %s/%i' % (sortKey,colnum))
					return  {
						'name': sortKey,
						'num': self.COLUMNS.get(sortKey)['num'],
						'direction':Qt.AscendingOrder
					}
		self.__log.nag('%s - Get sort 4' % self._logName)
		return {
			'name':None,
			'num': 0,
			'direction': Qt.AscendingOrder
		}

	def gridGrouping(self):
		return self.grouping2018.groupConf18

	# The QGrid grouping system is a disgustig mess, but we are leaving it
	# untouched for a while, until we're 100% certain it's completely stable
	# (it used to crash a lot up until July 2021). Once we feel it's safe, we'll
	# refactor this whole thing big time"""
	# 2024 - yeah, it works fine, but haven't refactored it yet...

	def _setMultiGrouping(self, level, thing):
		self.__log.debug('%s - Set multi grouping (%s, %s)' % (self._logName, level, thing))
		currentGrouping = self.gridGrouping() or []
		if isinstance(thing, basestring):
			thing = {'column': thing, 'groupSort': [],
			         'rowSort': [], 'collapse': False}

		if not currentGrouping:
			currentGrouping.append(thing)
			self.setGroupingNEW(currentGrouping)

		elif thing not in currentGrouping:
			if level+1 > len(currentGrouping):
				currentGrouping.append(thing)
			else:
				currentGrouping[level] = thing
			self.setGroupingNEW(currentGrouping, caller='_setMultiGrouping')

		else:
			newGroupConfig = []

			currentThingIndex = currentGrouping.index(thing)
			if currentThingIndex == level:
				return
			if level+1 > len(currentGrouping):
				currentGrouping.append(thing)
				level = len(currentGrouping)-1
			else:
				currentGrouping[level] = thing

			for i, entry in enumerate(currentGrouping):
				if i==level:
					newGroupConfig.append(entry)
				elif entry != thing:
					newGroupConfig.append(entry)
			self.setGroupingNEW(newGroupConfig)

	def setGroupingNEW(self, grouping2018, caller=''):
		# FixMe: Various bugs when saved column does not exist (eg Task.link)
		self.__log.debug('%s - Set multi grouping (%s)' % (self._logName, grouping2018))
		if hasattr(self.MODEL, 'GROUPING_2015'):
			qshot.RAISE_HELL('self.MODEL.GROUPING_2015')

		if not self.gridView:
			# This may be called by viewManager while gui is being built, at which point
			# view doesnt exist yet
			return

		if self.viewManager.currentViewType in ('cardView', 'boxView'):
			return
		if grouping2018 in (None, False, 'turnOffMotherFucker'):
			self.grouping2018.clearGrouping() # emits signal_groupingChanged
			self.gridView.setGroupingOff()
		else:
			if isinstance(grouping2018, basestring):
				grouping2018 = [grouping2018]

			cleaned = []
			for entry in grouping2018:
				if isinstance(entry, basestring) and entry in self.COLUMNS:
					cleaned.append(entry)
				elif isinstance(entry, dict) and entry['column'] in self.COLUMNS:
					cleaned.append(entry)

			if cleaned:
				self.grouping2018.setGrouping2018(cleaned, caller)  # emits signal_groupingChanged
			else:
				self.grouping2018.clearGrouping()
				self.gridView.setGroupingOff()

	if _NAV:
		def _SETTINGS________________________________(x): pass

	def getPreferences_grid(self):
		self.__log.nag2('%s - Get preferences' % self._logName)
		if getattr(self, '_RESTORE_DEFAULTS', False):
			return qshot.constants.restore_defaults

		self.savedSettings.update()
		return self.savedSettings.getAll()

	def applyPreferences(self, *x):
		self.__log.debug('%s - Apply preferences' % self._logName)
		if not _cnf.COLUMNS_RESTORE_DEFAULTS:
			self.COLUMNS.setColumnsVisibility(
				self.savedSettings.columnsHidden,
				self.savedSettings.columnsVisible
			)
			self.gridView._columnHideHack()

			self.COLUMNS.setColumnsWidth(self.savedSettings.columnsWidth)
			self.gridView.setColumnWidths()
			return
		else:
			# Restoring defaults. Domn\t think this is enabled yet
			currentColumnVersion = getattr(self.COLUMNS, '_columnsVersion', None)
			savedColumnVersion = self.savedSettings.get('columnsVersion', None)
			if currentColumnVersion and currentColumnVersion != savedColumnVersion:
				restoreWhat = getattr(self.COLUMNS, '_restorePrefs', {}) #  {'order': True, 'visible': True, 'hidden': True, 'widths': False}
				restoreAll = restoreWhat.get('all')
				if restoreAll or restoreWhat.get('order'):
					self.savedSettings.columnOrder = []
				if restoreAll or restoreWhat.get('visible'):
					self.savedSettings.columnsVisible = []
				if restoreAll or restoreWhat.get('hidden'):
					self.savedSettings.columnsHidden = []
				if restoreAll or restoreWhat.get('widths'):
					self.savedSettings.columnsWidth = {}

			if 1:#self.savedSettings.columnsVisible or self.savedSettings.columnsHidden:
				self.COLUMNS.setColumnsVisibility(
					self.savedSettings.columnsHidden,
					self.savedSettings.columnsVisible
				)
				self.gridView._columnHideHack()

			if self.savedSettings.columnOrder:
				self.COLUMNS.setColumnOrder(self.savedSettings.columnOrder)

			if self.savedSettings.columnOrder:
				self.COLUMNS.setColumnsWidth(self.savedSettings.columnsWidth)
			self.gridView.setColumnWidths(
				self.savedSettings.columnsWidth or self.COLUMNS.getColumnWidths()
			)

	if _NAV:
		def _STUFF___________________________________(x): pass


	@property
	def VIEW(self):
		return self.gridView

	def viewUnderMouse(self):
		return self.gridView._last_under_mouse[0]

	def sourceData(self):
		if not self.DATA:
			return []
		return self.DATA.gridRows18

	def model(self):
		return self.MODEL

	def toolBar(self):
		return self._toolBar

	def exportGridData(self, visibleOnly=False, selectedOnly=False, setClipboard=True):
		import weakref
		from . stuff import copy_data
		dialog = copy_data.exportGridData(self, copyColumns=None, visibleOnly=False,
		                                  selectedOnly=False, setClipboard=True,
		                                  selectColumns=True, deleteLater=True)
		self._widgets['copyDataDialog'].append(weakref.proxy(dialog))
		return dialog
