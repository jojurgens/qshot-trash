__all__ = ['Controller']

import sys, time
import warnings

from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import Qt

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

import qshot
import qshot._compat as compat
import qshot.config as _qsconfig
import qshot._timing

import config as _qgrid_config
import view as _qgrid_view
import view_manager as _view_manager
import model as _qgrid_model
import data as _qgrid_data
import columns as _qgrid_columns
import menus as _qgrid_menus
import grouping as _qgrid_grouping
import preferences as _qgrid_preferences

_HEADER_STATE = False
DATA_THREAD = False


if DATA_THREAD:
	_base_class = QtCore.QThread
else:
	_base_class = QtCore.QObject

class _DataLoader(_base_class):
	data_inited = QtCore.Signal(object, object)

	def push(self, columns, data_class, data, gridConfig):
		self._columns = columns
		self._data = data
		self._data_class = data_class
		self._gridConfig = gridConfig

	def run(self):
		data = self._data_class(self._data,
		                        columns = self._columns,
		                        gridConfig = self._gridConfig,
		                        requestRefreshCallback = None,
		                        controller = None)
		self.data_inited.emit(data)


class Controller(QtCore.QObject):
	__logname = 'qgrid.Controller'
	__debug   = _loggers.register_logger(_LOGNAME).debug

##	signal_load_called = QtCore.Signal(object, dict)
	signal_reload_no_limit_for_fucks_sake = QtCore.Signal()

	signal_command_view = QtCore.Signal(str, dict)
	'''Any kind of command that may be emitted from a context menu. Use this to
	semnd arbitrary signals from view context _qgrid_menus to any parent gui widget.'''

	signal_dataLoaded = QtCore.Signal(object)
	'''Emitted whenever new data has been loaded into the model'''

	signal_doubleClick = QtCore.Signal(object, object)

	#signal_somethingHappened = QtCore.Signal(object, object)
	SELECTION_CHANGED_SIGNAL = QtCore.Signal(object)

	signal_gridSelectionChanged = QtCore.Signal(dict)
	signal_afterGridSelectionChanged = QtCore.Signal(dict)
	signal_mouseReleased = QtCore.Signal(object, list) # @d939 Subtab change NotePanel etc

##		signal_selectionChanged_DATA              = QtCore.Signal(object, list)
##		signal_afterSelectionChanged_DATA         = QtCore.Signal(object, list)
##		signal_selectionChanged_INDEXES      = QtCore.Signal(object, list)
##		signal_afterSelectionChanged_INDEXES = QtCore.Signal(object, list)
##		signal_selectionChanged_VIEW      = QtCore.Signal(object)
##		signal_afterSelectionChanged_VIEW = QtCore.Signal(object)

	signal_afterSelectionChanged_delayed = QtCore.Signal(object, list)

	signal_viewSelectionChanged = QtCore.Signal(dict)
	signal_afterGridSelectionChanged = QtCore.Signal(dict)

	signal_modelDataEdited = QtCore.Signal(dict)
##	signal_modelSorted = QtCore.Signal(int, int, str)

	signal_injectedColumn  = QtCore.Signal(str, dict)
	signal_delayedLoad     = QtCore.Signal(str, dict)
	signal_groupingChanged = QtCore.Signal(list)

	def __init__(self,
		         parent = None,
		         classes = None,
		         name = '',
	             subtabNameHack = None,
	             APPX = None,
		         data = None,
		         columnConfig = None,
	             config_page = None,

		         # view arguments
		         ##sortBy  = qshot.NULL,
		         ##groupBy = qshot.NULL,

		         # viewManager configs
		         initialView = '',
		         junior = False,

		         # grid config
		         acceptDropXXX = False,
		         enableDragXXX =  False,
	             enableGrouping = True,

	             ##grouping_NEW_CONFIG = None,
		         #grouping2017 = None,# grouping 2017
	             overrideSavedGrouping = False, # grouping branch only
	             defaultGrouping = None,

	             sort2016 = None,
	             defaultSorting = None,

		         alternatingRowColors = _qgrid_config.delegate_defaults['alternatingRowColors'],
		         highlightSelectedRow = _qgrid_config.delegate_defaults['highlightSelectedRow'],
		         hoverCells           = _qgrid_config.delegate_defaults['hoverCells'],
		         hoverRows            = _qgrid_config.delegate_defaults['hoverRows'],
		         minimumColumnWidth   = _qgrid_config.delegate_defaults['minimumColumnWidth'],
		         minimumRowHeight     = _qgrid_config.delegate_defaults['minimumRowHeight'],
		         maximumRowHeight     = None,
		         rowHeight            = None,#_qgrid_config.delegate_defaults['minimumRowHeight'],
		         cardWidth            = _qgrid_config.delegate_defaults['cardWidth'],
	             prettyBlue           = False,
	             #forceRowHeight       = None,

		         # grid delegate
		         showHorizontalLines  = _qgrid_config.delegate_defaults['showHorizontalLines'],
		         showVerticalLines    = _qgrid_config.delegate_defaults['showVerticalLines'],
		         showGridLines        = _qgrid_config.delegate_defaults['showGridLines'],
		         showColumnBorders    = True,
		         showTree             = True,
		         showBottomBorder     = True,

		         colors = None, # not implemented
	             dark = True,
	             focusShit = True,
		         thumbnailRatio = 1,

		         lazy = False,

	             # SWALLOW
	             columnWidth_overrideShitbang = qshot.NULL,
	             #overrides = qshot.NULL,

	             objectName2018 = '',
	             **swallow
		         ):
		self.__debug('')
		self.DICT = self.__dict__
		super(Controller, self).__init__(parent)
		self.objectName2018 = QtGui.setObjectName2018(self, objectName2018)

		for k in ('app', 'app_id', 'app_id_REFACTOR_2015', 'name', 'objectName'):
			if swallow.get(k):
				qshot.RAISE_HELL(k)

		if APPX:
			# self.appGrid is the same as self.app on parent, but we name it
			# like that to make finding it easier
			self.appGrid = qshot.core.connect_to_app2(self, APPX, 'Controller')
		else:
			self.appGrid = None
			qshot.RAISE_HELL('no app passed to grid controller')

		self._globalGridOptions2018 = None
		if self.appGrid and hasattr(self.appGrid, 'global_config'):
			self._globalGridOptions2018 = self.appGrid.global_config.savedQsettings['qgrid']
		if not self._globalGridOptions2018:
			import __init__
			self._globalGridOptions2018 = __init__.GLOBAL_GRID_OPTIONS

		self._initialArguments = locals().copy()
		del(self._initialArguments['self'])

		if not name:
			print ValueError('You must define a unique name for this group of views')

		self._subtabNameHack = subtabNameHack
		self.gridView = None
		self.boxView = None

		self._widgets = {'viewButtons': None,
		                 'toolBar': None}

		self.gridConfig = {
			'acceptDropXXX': acceptDropXXX,
			'enableDragXXX': enableDragXXX,
##			'hasGrid':    True,
			'hasCards':   True,
##			'hasBoxes':   True,
			'enableGrouping':  enableGrouping,
		    ##'grouping_NEW_CONFIG': grouping_NEW_CONFIG,      # NOT grouping branch
		    ##'grouping2': grouping_NEW_CONFIG,                # grouping branch only
		    'overrideSavedGrouping': overrideSavedGrouping,  # grouping branch only

		    #'grouping2016': grouping2016,
		    'defaultGrouping': defaultGrouping,
		    'sort2016': sort2016,
		    'defaultSorting': defaultSorting,

			#'sortable':   False,
			#'editable':   None,
		    'config_page':config_page,
		    'focusShit':  focusShit,

			'delegates':  {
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
				'rowHeight': rowHeight or minimumRowHeight,
				'showGridLines': showGridLines,
				'showColumnBorders': showColumnBorders,
				'showTree': showTree,
				'showBottomBorder': showBottomBorder,
		        'prettyBlue': prettyBlue,
			}
		}
		self.savedSettings = _qgrid_preferences.GridPreferences(self)
		if _qsconfig.GROUP_REFACTOR_2018:
			self.grouping2018 = _qgrid_grouping.Grouping2018(self)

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
		self._classes.update({
			'View':    self._classes.get('View',    self._classes.get('view',    _qgrid_view.TreeView)),
			'Model':   self._classes.get('Model',   self._classes.get('model',   _qgrid_model.TreeModel)),
			'Data':    self._classes.get('Data',    self._classes.get('data',    _qgrid_data.DisplayData)),
			'Columns': self._classes.get('ColumnList', self._classes.get('columnlist', _qgrid_columns.ColumnList)),

			'GridContextMenuX':        self._classes.get('GridContextMenuX',       _qgrid_menus.ViewContextMenu),
			'GridContextMenuX_module': self._classes.get('GridContextMenuX_module',_qgrid_menus) # temp hack
		})
		self.__debug('> Controller._initColumns')
		self._initColumns(columnConfig)
		self.__debug('> Controller._setupData')

		if data:
			raise qshot.ArgumentError('data passed to controller')
		self.DATA = None #self._setupData(data)

		self.__debug('> Controller>._setupModel')
		self.MODEL = self._setupModel()
		self.__debug('> Controller>._setupModel done')

		if not lazy:
			self.build(columnConfig, data)


	def build(self, columnConfig, data):
		self.__debug('')
		tm = time.time()

		self._setupViews(self.parent())

		self.gridView = self.views.gridView
		self.boxView = self.views.boxView
		self.cardView = None

		self.applyPreferences()
		self.__debug('Initialized view controller in %s seconds' % round(time.time()-tm, 3))


	def emitSignal(self, name, signal, *args):
		#print('emit %s)' % name)
		self.__debug('emit %s' % name)
		signal.emit(*args)


	def __model(): pass

	def _initColumns(self, columnConfig):
		self.COLUMNS = self._classes['Columns'](columnConfig, None,
		                                        self.savedSettings.get('columnOrder'),
		                                        secretArgument = 'fuckDolly',
		                                        gridConfig = self.gridConfig)
		isinstance(self.COLUMNS, _qgrid_columns.ColumnList) # wing ide


	def _setupModel(self, sortBy='', groupBy='', caller=''):
		self.__debug('')
		##if sortBy or groupBy:
		##	print DeprecationWarning('sortBy, groupBy')
		caller += 'Cntr._setupModel > '

		model = self._classes['Model'](
			                  controller = self,
		                      data = self.DATA,
		                      columns = self.COLUMNS,
		                      savedSettings = self.savedSettings,
		                      sortConfig = self.getSort(),
		                      darkScheme = True, # fix!
		                      caller = caller,
		                      objectName2018 = self.objectName2018+'/Model-8e9')

		model.modelDataEdited.connect(lambda x: self.signal_modelDataEdited.emit(x))

		model.beforeSort.connect(self.beforeSort)
		model.afterSort.connect(self.afterSort)

##		model.DATA_SORTED.connect(lambda *x: self.signal_modelSorted(*x)) # does nothing
		if _qsconfig.debug2.modelTest:
			import _ModelTest
			_ModelTest.installModelTest(model)
		return model


	def beforeSort(self, numcol, order, initialSort):
		self._rowSelectionBeforeSort = [x.sourcedata['id'] \
		                                for x in self.VIEW.getSelected()]

	def afterSort(self, numcol, order, initialSort):
		self.viewManager.selectRowsById(self._rowSelectionBeforeSort)


	def __selection(): pass

	def _selectNextPrevRow(self, which):
		indexes = self.selectedIndexes() # bah, returns all columns
		indexes = dict((x.row(),x) for x in indexes)
		rows = []
		for r in sorted(indexes.keys()):
			rows.append(indexes[r])
		if not rows:
			return

		if which == 'next':
			newRow = rows[-1].row()+1
			if newRow >= self.model().rowCount():
				newRow = 0 # cycle from top
			newIndex = self.model().index(newRow, 0)
		else:
			newRow = rows[0].row()-1
			if newRow == -1:
				newRow = self.model().rowCount()-1

			newIndex = self.model().index(newRow, 0)

		self.viewManager.currentView.clearSelection(blockSignals=True)
		self.viewManager.selectRows([newIndex])

	def selectNext(self):
		self._selectNextPrevRow('next')

	def selectPrevious(self):
		self._selectNextPrevRow('previous')

	def selectedIndexes(self):
		return self.viewManager.currentView.selectedIndexes()

	def selectedItems(self):
		return self.viewManager.currentView.getSelectedItems()

	def selectedData(self):
		# doesnt work w grouping
		return [x._sourceData_
		        for x in self.viewManager.currentView.getSelectedItems()
		        if not x.isGroupingRow]

	def __views(): pass

	def _setupViews(self, parent):
		whichView = self.savedSettings.get('currentView', self.args['initialView'])

		args = dict(
			parent = parent,
			classes = self._classes,
			controller = self,
			model = self.MODEL,
			sortBy = self.getSort(),
			groupBy = self.savedSettings.grouping2018,
			gridConfig = self.gridConfig, # merge
		    parentName2018 = self.objectName2018,
		    ##APPX = self.appGrid
		)
		if self.savedSettings.get('currentView'):
			args['initialView'] = self.savedSettings['currentView']
		else:
			args['initialView'] = self.args['initialView']

		self.viewManager = _view_manager.ViewManager(**args)
		self.views = self.viewManager
		vm = self.vm = self.viewManager

		for view in self.viewManager.views():
			view.signal_gridSelectionChanged.connect(self.signal_gridSelectionChanged)
			view.signal_afterGridSelectionChanged.connect(self.signal_afterGridSelectionChanged)
			view.signal_mouseReleased.connect(self.signal_mouseReleased) # @d939 Subtab change NotePanel etc

		vm.gridView.restoreDefaults.connect(lambda *x: self.settingsRestore(*x)) # deprecate? - well, some guis may need it?
		vm.gridView.signal_setGrouping.connect(
		    lambda *x: self.setGroupingNEW(caller='gridView.signal', *x))
		vm.gridView.sig_setTaskGrouping.connect(lambda *x: self.setTaskGrouping(*x))
		vm.gridView.sig_showAdvancedGrouping.connect(
		    self.grouping2018.showAdvancedGroupingDialog)

		for view in (vm.gridView, vm.boxView):
			signal = view.doubleClicked
			signal.connect(lambda x, v=view: self.signal_doubleClick.emit(v, x))

		self.mainLayout = self.views.mainLayout

		for view in self.viewManager.views():
			view.signal_command_view.connect(lambda *x: self.signal_command_view.emit(*x))

		# always hide the grouphack column by default - view.SetGrouping will show it
		##if not self.grouping2018.groupConf18:
		vm.gridView.hideColumn(' ')

##	def somethingHappened(self, what, args):
##		# This is stupid. Only used by view.doubleClicked
##		print "Controller.somethingHappened('%s' **%s)" % (what, args)
##		args['coontroller'] = self
##		self.signal_somethingHappened.emit(what, args)


	def onSelectionChanged(self, which, indexes):
		self.__debug('')
		self.views.onSelectionChanged(which, indexes)


	def onCellRequestRefresh(self, *x):
		"""Called from lazy cell classes when display value has been set."""
		# TODO: use dataChanged?
		# TODO: This can cause obscene slowdown if called by thumbnail from Gallery page, and maybe some others
		# called by Cell.__getattr__
		self.MODEL.layoutChanged.emit()

	def __load(): pass

	def load(self, data=None, emit_layout_changed=True,
	         inject=False, caller='', highlight=None, selectRows=False,
	         **DEPRECATE_KWARGS):
		#self.__debug("data, groupBy='%s', sortBy='%s', sort=%s, **%s" % (groupBy, sortBy, sort, kwargs))
		self.__debug('')
		caller += 'Cntr.load > '
		if DEPRECATE_KWARGS:
			raise Exception('Controller.load got kwargs %s' % DEPRECATE_KWARGS)

		#data = self._setupData(data, inject=inject, **DEPRECATE_KWARGS)

##		if inject:
##			raise Exception('emit_layout_changed')
####			new_rows = []
####			for i, row in enumerate(data):
####				new_rows.append(self.DATA.append(row))
####			assert len(data)==len(new_rows)
####			for i, d in enumerate(data):
####				assert d['id']==int(new_rows[i]['id']['value'])
####			self.DATA.highlightRows(new_rows)

		if inject:
			new_rows = self.DATA.insertRows(data)
			self._onDisplayDataBuilt(self.DATA)
			if selectRows:
				self.viewManager.selectRowsById([x['id'] for x in data])
			if highlight:
				self.DATA.highlightRows(new_rows, highlight)
		else:
			if DATA_THREAD:
				def onShitDone(data):
					self.DATA = data
				self.thread = _DataLoader(self)
				self.thread.push(self.COLUMNS, self._classes['Data'],
					             data, self.gridConfig)
				self.thread.data_inited.connect(onShitDone)
				self.thread.start()
			else:
				data_class = self._classes['Data']
				DATA = data_class(data,
					              columns = self.COLUMNS,
					              gridConfig = self.gridConfig,
					              requestRefreshCallback = self.onCellRequestRefresh,
					              controller = None)
				self._onDisplayDataBuilt(DATA)
				if highlight:
					print 'Controller.load() - not implemented: highlight'
				if selectRows:
					self.viewManager.selectRowsById(selectRows)


	# deprecated ---------------------------------------------------------------
##	if 0:
##		if 0:
##			def __setupData(self, data, inject=False):
##				self.__debug2014__ID_DATA__setupData = id(data)
##				self.__debug('')
##				if inject:
##					new_rows = []
##					for i, row in enumerate(data):
##						new_rows.append(self.DATA.append(row))
##					assert len(data)==len(new_rows)
##					for i, d in enumerate(data):
##						assert d['id']==int(new_rows[i]['id']['value'])
##					self.DATA.highlightRows(new_rows)
##				else:
##					data_class = self._classes['Data']
##
##					self.DATA = data_class(data,
##						                   columns = self.COLUMNS,
##						                   gridConfig = self.gridConfig,
##						                   requestRefreshCallback = self.onCellRequestRefresh,
##						                   controller = self)
##				return self.DATA
##
##			def __refreshModel(self, caller=''):
##				caller += 'Cntr.refreshModel > '
##				model = self._setupModel(caller=caller)
##				self.MODEL = model
##
####		if _guiConfig.fancy_tooltip:
####			import _dependencies.areatips as areatips
####			self.MODEL.areaTip = areatips.AreaTip(self.gridView)
####			self.MODEL.VIEW = self.gridView
##
##				return model
	# /deprecated --------------------------------------------------------------


	def _onDisplayDataBuilt(self, data):
		self.DATA = data
		emit_layout_changed = True
		inject = False
		#self.__debug('Controller.updateView > self.refreshModel(**%s)'%DEPRECATE_KWARGS)
		#self.refreshModel(caller=caller, **DEPRECATE_KWARGS)
		#model = self._setupModel(caller=caller)
		self.MODEL = self._setupModel()# caller=caller)

		self.DATA.emitLayoutChanged.connect(lambda: self.MODEL.layoutChanged.emit())

		self.__debug('Controller.updateView > self.views.updateViews(self.MODEL)')
		self.views.updateViews(self.MODEL)#, modelGroupBy)#, groupBy, sortBy, sortBy_default, sort, **kwargs)

##		# This gets calle----------------d after reload following a grouping change, at whicvh
##		# point we obviou----------------sly don't want to call setGrouping again
		if self.gridGrouping():
			self.setGroupingNEW(self.grouping2018.groupConf18,
			                    caller='_onDisplayDataBuilt')
##		else:
##			# SORTING FIXME 2014-10-24
####			modelGroupBy = self.MODEL.modelGroupBy
####			if modelGroupBy:
####				# hacky schmacky: If model/view is grouped already, set grouping through
####				# view AFTER initing model for curent data
####				# This is dirt and should be cleaned up
####				self.gridView.setGrouping(modelGroupBy)
####			else:
##			modelSorting = self.getSort()
##			# only call sort if not grouped; it's already called by
##			# model.setGrouping() if the former is the case
##			self.MODEL.sort(modelSorting['num'],
##		                    modelSorting['direction'],
##		                    _initial_sort=True)


####		self.signal_dataLoaded.emit(data)
# fastgrid disabled
##		if _qsconfig.TASK_TOTAL and 'QueryResult' in str(type(self.sourceData())):
##			self.emitSignal('8972 signal_dataLoaded', self.signal_dataLoaded, self.sourceData()._raw)
##		else:
		self.signal_dataLoaded.emit(self.sourceData())

		if emit_layout_changed:
			self.MODEL.layoutChanged.emit()
			#self.emitSignal('7954 model.layoutChanged()', self.MODEL.layoutChanged)

		if self.viewManager.currentViewType=='gridView' \
		   and data and not self._initialLoadDone:
			if self.savedSettings.get('selected')\
			   and len(self.savedSettings.get('selected')) < 666:
				self.viewManager.selectRowsById(self.savedSettings['selected'])
				self.VIEW._emitSelectionChange('after', caller='Controller._onDisplayDataBuilt')
			self._initialLoadDone = True

##		if inject:
##			self._afterInsertRows(data)

	updateView = load

	def _afterInsertRows(self, rowdata):
		self.__debug('call highlightRows')

		# if we just inserted new rows, select them and scroll to
		new_row_ids = [x['id'] for x in rowdata]
		new_row_indexes = []
		view = self.views.currentView
		view
		for modelIndex in view.getIndexes():
			item = modelIndex.internalPointer()
			#print "   item.get('id')['value']", item.get('id')['value'], item
			if isinstance(item.get('id').get('value'), basestring):
				warnings.warn('id is string')
			itemId = item.get('id')
			#print item.get('id').get('value')
			if item.get('id').get('value') in new_row_ids:
				new_row_indexes.append(modelIndex)

		if new_row_indexes:
			view.selectRows(new_row_indexes)
			view.scrollTo(new_row_indexes[0], QtGui.QAbstractItemView.EnsureVisible)
			self.DATA.highlightRows(new_row_indexes)

	def clear(self):
		self.__debug('')
		if self.DATA:
			self.DATA.clear()
			self.MODEL.clear()


	def clearSelection(self, focusedOnly=False):
		self.__debug('')
		if not focusedOnly or self.viewManager.gridView.hasFocus():
			self.viewManager.gridView.clearSelection()
		if not focusedOnly or self.viewManager.boxView.hasFocus():
			self.viewManager.boxView.clearSelection()

	def __layout(): pass

	def setViewLayout(self, x):
		self.__debug(x)
		self.views.setLayout(x)
		self.MODEL.layoutChanged.emit()


	def _setupViewButtons(self, viewButtonsController):
		self._widgets['viewButtons'] = viewButtonsController
		if not self._widgets['toolBar']:
			self._widgets['toolBar'] = viewButtonsController.parent()

		viewButtonsController.signal_setView.connect(lambda x: self.setViewLayout(x))
		viewButtonsController.signal_setThumbSize.connect(lambda x: self.boxView.setThumbSize(x))
		#if self.config_page['page_type'] in ('Note','Take'):
		#	viewButtonsController.buttons['setView_cards'].hide()
		viewSlider = viewButtonsController.buttonWidget.viewSlider_thumbnails
		viewSlider.setVisible(self.savedSettings.get('currentView') in ('boxView','cardView'))

		def shitfuckBanana():
			view = self.viewManager.currentView
			view._visibleRowsWhenSizeSliderPressed = \
			    [(ix.row(),ix.column()) for ix in view.visibleIndexes()]
		viewButtonsController.signal_viewSliderPressed.connect(shitfuckBanana)


	def __grouping__sorting(): pass

	def gridGrouping(self):
		return self.grouping2018.groupConf18

	def getSort(self):
		if hasattr(self, 'MODEL'):
			return self.MODEL.modelSortConfig

		if 'SORT_FIELD' in self.COLUMNS: # AHCK
			return {'name': 'SORT_FIELD',
			        'num':  self.COLUMNS.get('SORT_FIELD')['num'],
			        'direction':Qt.AscendingOrder}

		if self.savedSettings.sort2016:
			return self.savedSettings.sort2016

##		elif self._initialArguments['sortBy']:
##			raise Exception('sortBy')
##			#return {'name': self._initialArguments['sortBy'],
##			#        'num':  self.COLUMNS.get(self._initialArguments['sortBy'])['num'],
##			#        'direction':Qt.AscendingOrder}
		else:
			for sortKey in ('code', 'name', 'Name'):
				if sortKey in self.COLUMNS.getColumnNames():
					colnum = self.COLUMNS.get(sortKey)['num']
					self.__debug('do initial model sort by %s/%i' % (sortKey,colnum))
					return  {'name': sortKey,
					         'num': self.COLUMNS.get(sortKey)['num'],
					         'direction':Qt.AscendingOrder}
		return {'name':None,
		        'num': 0,
		        'direction':Qt.AscendingOrder}

	"""
	def __grouping(self):
		if not hasattr(self, '_grouping'):
			self._grouping = self.savedSettings.get('group', self.args.get('groupBy'))
		if self._grouping:
			if isinstance(self._grouping, basestring):
				self._grouping = self._groupingConfig(self._grouping)
		return self._grouping

	def __groupingConfig(self, colname):
		# 2.5 - changed grouping config style. list of dicts
		# eg {'column': 'task.anim', 'sort': 'asc', 'key': 'status'}
		if isinstance(colname, basestring):
			return [{'column': colname, 'sort': 'asc'}]
		else:
			return colname
	def _setMultiGrouping(self, level, thing):
		print '_setMultiGrouping', level, thing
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
			self.setGroupingNEW(currentGrouping)

	def __groupColumns(self):
		if self.grouping():
			return self.grouping()['columns']
		else:
			return []
	"""

	def refreshGrouping(self): # 2016-11
		grouping = self.savedSettings.grouping()
		if not grouping:
			return
		self.setGroupingNEW(grouping, 'refreshGrouping')

##	def _set_default_or_saved_grouping(self):
##		self.setGroupingNEW()
##		#"""BUG: data is set in different ways when doing initial construction and
##		#updating later, so silly grouping shit has to happen in two places"""
##		#if self.gridConfig['grouping2'] \
##		#   and (not self.savedSettings['grouping2']
##		#        or self.gridConfig['overrideSavedGrouping']):
##		#	# is this ever reached?
##		#	self.setGroupingNEW(self.gridConfig['grouping2'])
##		#elif self.savedSettings.get('grouping2'):
##		#	self.setGroupingNEW(self.savedSettings['grouping2'])


	def setTaskGrouping(self, step, what):
		self.setGroupingNEW('task:%s/%s'%(step, what), caller='setTaskGrouping')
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

##				newGrouping = []
##				#for i, entry
##				#elif currentThingIndex > level:
##				#	currentGrouping.pop(currentThingIndex)
##				#	currentGrouping[level] = thing
##				#	#level -= 1
##				#elif currentThingIndex < level:
##				#	currentGrouping[level] = thing
##				#	#if level+1 <= len(currentGrouping):
##				#	#currentGrouping.pop(level)
##				#	currentGrouping.pop(currentThingIndex)
##					#level -= 1

##		else:
##			currentGrouping.append(thing)
##			self.setGroupingNEW(currentGrouping)

####		if len(currentGrouping)==level+1:
####			if thing==currentGrouping[-1]['column']:
####				return
####			else:
####				currentGrouping = []
####		if not currentGrouping:
####			self._grouping = []
####		if level==0:
####			currentGrouping = [None]
####		elif level==1 and len(currentGrouping)==1:
####			currentGrouping.append(None)
####		elif level==2 and len(currentGrouping)==2:
####			currentGrouping.append(None)
##
##		#currentGrouping.insert(level, thing)
##		for grp in currentGrouping:
##			print '\t',grp
##		self.setGroupingNEW(currentGrouping)

	def setGroupingNEW(self, grouping2018, caller=''):
		# FixMe: Various bugs when saved column does not exist (eg Task.link)
		if hasattr(self.MODEL, 'GROUPING_2015'):
			qshot.RAISE_HELL('self.MODEL.GROUPING_2015')

		if not self.gridView:
			# This may be called by viewManager while gui is being built, at which point
			# view doesnt exist yet
			return

		if self.viewManager.currentViewType in ('cardView', 'boxView'):
			return
		if grouping2018 in (None, False, 'turnOffMotherFucker'):
			self.grouping2018.clearGrouping()
			self.signal_groupingChanged.emit([])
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
				self.grouping2018.setGrouping2018(cleaned, caller)
				self.signal_groupingChanged.emit(self.grouping2018.groupConf18)
			else:
				self.grouping2018.clearGrouping()

	def getPreferences(self):
		if getattr(self, '_RESTORE_DEFAULTS', False):
			return qshot.C.restore_defaults

		self.savedSettings.update()
		return self.savedSettings.getAll()

	def applyPreferences(self, *x):
		# From 2.7:
		#for i, c in enumerate(self.savedSettings['columnsHidden']):
		#	c = self.COLUMNS.get(c)
		#	if c and getattr(c, 'forceVisible', False):
		#		self.savedSettings['columnsHidden'].pop(i)
		#		self.savedSettings['columnsVisible'].append(c.code)
		self.__debug('')

		self.COLUMNS.setColumnsVisibility(self.savedSettings.columnsHidden,
		                                  self.savedSettings.columnsVisible)
		self.gridView._columnHideHack()

		self.COLUMNS.setColumnsWidth(self.savedSettings.columnsWidth)
		self.gridView.setColumnWidths()

	def restoreDefaults(self):
		#self.savedSettings.setDefaults()
		self._RESTORE_DEFAULTS = True
		self.savedSettings.setDefaults(preserve=['currentView',
		                                         'autoCollapseGroups','selected'])
		#self._initColumns(self.COLUMNS._initialColumnConfig)
		self.updateView(self.DATA.sourceData)
		self.applyPreferences()

		def doIt():
			columnOrder = self.COLUMNS.getColName

			header = self.gridView.header()
			for col in self.COLUMNS:
				header.resizeSection(col.num, col.width)

			for col in self.COLUMNS._initialColumnConfig:
				if col.get('hidden'):
					self.VIEW.hideColumn(col['code'])
				else:
					self.VIEW.showColumn(col['code'])

			for i, col in enumerate(self.COLUMNS._initialColumnConfig):
				logicalIndex = header.logicalIndex(i)
				header.moveSection(logicalIndex,i)

		# This is buggy, but running it several times seems to help. Deal with later
		from qshot.qt import BlockAppSignals
		with BlockAppSignals():
			for i in range(10):
				doIt()

		if self.gridConfig['defaultGrouping']:
			self.setGroupingNEW(self.gridConfig['defaultGrouping'], 'restorePreferences')

	def __misc_qgrid(): pass

##	def VIEWS(self):
##		return self.viewManager
##	@property
##	def views(self):
##		return self.viewManager
	@property
	def VIEW(self):
		return self.gridView

	def viewUnderMouse(self):
		return self.gridView._last_under_mouse[0]

	def sourceData(self):
		if not self.DATA:
			return []
		return self.DATA.sourceData

	def model(self):
		return self.MODEL

	def toolBar(self):
		return self._toolBar

	def _debugarooni(self):
		wtf = {}
		fail = []
		timing = dict((k, [0,0, None])
		              for k in self.DATA.columnNames
		              if not k.startswith('_'))
		for i, row in enumerate(self.DATA.rows):
			for k, cell in row.__dict__.items():
				if isinstance(cell, _qgrid_data.Cell):
					if cell._cellTime is not None:
						timing[cell.colName][0] += cell._cellTime
						timing[cell.colName][1] += 1
						timing[cell.colName][2] = cell.__class__.__name__
				elif not isinstance(cell, (basestring,int,float,bool)):
					wtf.setdefault(k, 0)
					wtf[k] += 1
		timing = sorted([(v, k) for k,v in timing.items() if v])
		timing.reverse()
		for v,k in timing:
			#if v[1] > 0.001:
			print '{0:>20} {1:.2f} {2} - {3}'.format(k,v[0],v[1],v[2])
		#print wtf
		if fail:
			print 'fail:', ' '.join(sorted(set(fail)))


	def copyData(self, visibleOnly=True, selectedOnly=False, setClipboard=False):
		view = self.VIEW
		if selectedOnly:
			sourceData = [x.sourcedata for x in view.getSelected()]
		else:
			sourceData = self.sourceData()
		entity_type = sourceData[0]['entity_type']

		columnList = view.columns()
		if visibleOnly:
			columnConfigs = columnList.getVisible()
		else:
			columnConfigs = columnList.getColumns(hidden=True)

		##for c in columnConfigs:
		##	print c.datatype.ljust(10), c.nicename.ljust(10), c.code
		columns = []
		for c in columnConfigs:
			if c.datatype in ('filmstrip','task')\
		       or c.code in ('version_latest','Summary','Project/Entity','Auth/Date')\
		       or '_html_summary_' in c.code:
				continue
			else:
				columns.append(c)

		headers = [c.nicename for c in columns]
		codes = [c.code for c in columns]


		if entity_type=='Note':
			headers, codes = [], []
			force_columns = [('id','id'),
		                     ('linked_entity_type', 'Ent.Type'),
		                     ('link_code', 'Entity'),
		                     ('author','Author'),
		                     ('created_at', 'Date'),
		                     ('step','Step'),
		                     ('type','Type'),
		                     ('subject','Subject'),
		                     ('content', 'Content'),
		                     ('closed', 'Closed')]
			for c, h in force_columns:
				codes.append(c)
				headers.append(h)

		elif entity_type=='Task':
			headers, codes = [], []
			force_columns = [('id','id'),
		                     #('link_code', 'Entity'),
		                     ('step', 'Step'),
		                     ('code', 'Name'),
		                     ('usernames', 'Artist'),
		                     ('status', 'Status'),
		                     ('bid_days','Default Days'),
		                     #('duration','Estimated Days'),
		                     ('worked', 'Worked Days'),
		                     ('remaining', 'Remaining Days'),
		                     ('start_date', 'Start Date'),
		                     ('due_date', 'Deadline'),
		                     ('projectname', 'Project'),
		                     ('link_type', 'Ent.Type'),]
			for c, h in force_columns:
				codes.append(c)
				headers.append(h)

		elif 'id' not in codes:
			headers = ['id'] + headers
			codes = ['id'] + codes

		rows = []
		for row in sourceData:
			data = []
			for c in codes:
				if c not in row:
					value = '?'
				else:
					value = row[c]

					if value is None:
						value = '""'
					elif value is True:
						value = '"yes"'
					elif value is False:
						value = '"no"'

					elif isinstance(value, list) and isinstance(value[0], dict):
						try:
							value = '"%s"' % ', '.join([x['code'] for x in value])
						except:
							value = '"Error"'

					elif isinstance(value, basestring):
						value = value.replace('"',r'\"')
						try:
							value = u'"%s"' % value
						except:
							from qshot.lib.helpers import unicode_hack
							value = u'"DECODE ERROR %s"' % unicode_hack(value)
						#value = unicode(value, 'utf8', "strict")
					else:
						value = '"%s"' % value
				data.append(value)
			rows.append(data)

	##		import qshot.lib.prettytable
	##		table = qshot.lib.prettytable.PrettyTable(headers)
	##		for row in rows:
	##			table.add_row(row)

		text = ['\t'.join(headers)]
		text.extend(['\t'.join(row) for row in rows])
		text = '\n'.join(text)

		if setClipboard:
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(text)

		return headers, rows, text
