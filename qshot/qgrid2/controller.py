import sys, time
import warnings

from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import Qt

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

import qshot
import qshot._compat as compat
import qshot.config as QCONFIG
import qshot.configg.gui as _guiConfig

import config as _qgrid_config
import view as _qgrid_view
import view_manager as _view_manager
import model as _qgrid_model
import data as _qgrid_data
import columns as _qgrid_columns
import menus as _qgrid_menus

_HEADER_STATE = False
DATA_THREAD = False

if DATA_THREAD:
	_base_class = QtCore.QThread
else:
	_base_class = QtCore.QObject

class DataLoader(_base_class):
	data_inited = QtCore.Signal(object, object)

##	def __init__(self, parent, app):
##		self._app = app
##		self._running = False
##		self._calls = []
##		super(DataLoader, self).__init__(parent)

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
	__version__ = 2
	__logname = 'qgrid.Controller'
	__debug   = _loggers.register_logger(_LOGNAME).debug

##	signal_load_called = QtCore.pyqtSignal(object, dict)
	signal_reload_no_limit_for_fucks_sake = QtCore.pyqtSignal()

	if qshot.SIGCMD_FROM_VIEW:
		signal_command_view = QtCore.pyqtSignal(str, dict)
		'''Any kind of command that may be emitted from a context menu. Use this to
		semnd arbitrary signals from view context _qgrid_menus to any parent gui widget.'''

	signal_dataLoaded = QtCore.pyqtSignal(object)
	'''Emitted whenever new data has been loaded into the model'''

	signal_doubleClick = QtCore.pyqtSignal(object, object)
	'''Emits view instance and row data after double click'''

	if QCONFIG.EMIT_DATA:
		signal_selectionChanged_DATA              = QtCore.pyqtSignal(object, list)
		'''Emits view instance and data for selected rows. During drag operations, this is emitted
		for every row that is selected, while the mouse is til down.'''

		signal_afterSelectionChanged_DATA         = QtCore.pyqtSignal(object, list)
		'''Emits view instance and row data *after* selection has changed (when
		mouse is released). During drag operations, this is only emitted once..'''


	if QCONFIG.EMIT_INDEXES:
		signal_selectionChanged_INDEXES      = QtCore.pyqtSignal(object, list)
		'''Emits view instance and row data when selection changes. During drag
		operations, this is emitted for every row that is selected, while the mouse
		is til down.'''

		signal_afterSelectionChanged_INDEXES = QtCore.pyqtSignal(object, list)
		'''Emits view instance and selected row indexes *after* selection has changed (when
		mouse is released). During drag operations, this is only emitted once..'''


	if QCONFIG.EMIT_VIEW:
		signal_selectionChanged_VIEW      = QtCore.pyqtSignal(object)
		'''Emits view instance ONLY when selection changes. During drag
		operations, this is emitted for every row that is selected, while the mouse
		is til down.'''

		signal_afterSelectionChanged_VIEW = QtCore.pyqtSignal(object)
		'''Emits view instance ONLY *after* selection has changed (when
		mouse is released). During drag operations, this is only emitted once..'''


	signal_afterSelectionChanged_delayed = QtCore.pyqtSignal(object, list)

	signal_modelDataEdited = QtCore.pyqtSignal(object, object, object, int)
	signal_modelSorted = QtCore.pyqtSignal(int, int, str)

	signal_injectedColumn = QtCore.pyqtSignal(str, dict)
	signal_delayedLoad    = QtCore.pyqtSignal(str, dict)

	def __init__(self,
		         parent = None,
		         classes = None,
		         name = '',
	             subtabNameHack = None,
		         app_id = None,
	             app_id_REFACTOR_2015 = None,
	             MEGA = None,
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
	             alwaysHideColumns = qshot.NULL,
	             overrides = qshot.NULL,
		         fiskeFett = qshot.NULL,


	             **swallow
		         ):
		self.__debug('')
##		#if app_id            not in ('', None, qshot.NULL): raise qshot.ArgumentError('app_id')
##		if sortBy            not in ('SORT_FIELD', '', None, qshot.None): raise qshot.ArgumentError('sortBy')
##		if groupBy           not in ('', None, qshot.NO_VALUE): raise qshot.ArgumentError('groupBy')
##		if alwaysHideColumns not in ('', None, qshot.NO_VALUE): raise qshot.ArgumentError('alwaysHideColumns')
##		if columnWidth_overrideShitbang not in (None, qshot.NULL): raise qshot.ArgumentError('columnWidth_overrideShitbang')

		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		if qshot.MEGA:
			if MEGA:
				self.APP = MEGA
			else:
				self.APP = qshot._get_app_from_parent(parent)
			if not self.APP:
				print 'No App instance'
		else:
			assert not MEGA
			self.APP = 0.0
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-

		super(Controller, self).__init__(parent)
		del(fiskeFett)

		self.DICT = self.__dict__
		self._initialArguments = locals().copy()
		del(self._initialArguments['self'])

		if not name:
			print ValueError('You must define a unique name for this group of views')
		if not app_id_REFACTOR_2015:
			app_id_REFACTOR_2015
		self._app_id_REFACTOR_2015 = app_id_REFACTOR_2015
		self._name = name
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
		self.savedSettings = compat.SavedSettings(self)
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

		# BUG: data is set in different ways when doing initial construction and
		# updating later, so silly grouping shit has to happen in two places





		self.setGroupingNEW()




		# Apply column widths, order etc from saved settings (resorts to defaults if not saved)
		# Todo: move to Columns?
		self.settingsApply()
		self.__debug('Initialized view controller in %s seconds' % round(time.time()-tm, 3))


	def emitSignal(self, name, signal, *args):
		#print('emit %s)' % name)
		self.__debug('emit %s' % name)
		signal.emit(*args)


	def __model(): pass

	def _initColumns(self, columnConfig):
		self.COLUMNS = self._classes['Columns'](columnConfig, None,
		                                        self.savedSettings.get('columnOrder'),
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
		                      GROUPING_2015 = self.grouping(),
		                      objectName = self._name
		)

		model.DATA_EDITED.connect(lambda *x:
		                          self.emitSignal('Model.DATA_EDITED > Controller.signal_modelDataEdited',
		                                          self.signal_modelDataEdited, *x))

		model.beforeSort.connect(self.beforeSort)
		model.afterSort.connect(self.afterSort)

		model.DATA_SORTED.connect(lambda *x:
		                          self.emitSignal('model.DATA_SORTED > Controller.signal_modelSorted',
		                                          self.signal_modelSorted, *x)) # does nothing
		if QCONFIG.debugging.modelTest:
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
		return [x._sourceData_
		        for x in self.viewManager.currentView.getSelectedItems()]

	def __views(): pass

	def _setupViews(self, parent):
		whichView = self.savedSettings.get('currentView', self.args['initialView'])

		args = dict(
			parent = parent,
			classes = self._classes,
			controller = self,
			model = self.MODEL,
			sortBy = self.getSort(),
			groupBy = self.savedSettings.grouping(),
			gridConfig = self.gridConfig, # merge
		    objectName = self._name,
		    MEGA = self.APP
		)
		if self.savedSettings.get('currentView'):
			args['initialView'] = self.savedSettings['currentView']
		else:
			args['initialView'] = self.args['initialView']

		self.viewManager = _view_manager.ViewManager(**args)

		for view in self.viewManager.views():
			if QCONFIG.EMIT_DATA:
				view.signal_selectionChanged_DATA.connect(
				    lambda *x: self.emitSignal('1250 selectionChanged',
				                               self.signal_selectionChanged_DATA, *x))
				view.signal_afterSelectionChanged_DATA.connect(
				    lambda *x: self.emitSignal('1251 afterSelectionChanged',
				                               self.signal_afterSelectionChanged_DATA, *x))
			if QCONFIG.EMIT_INDEXES:
				view.signal_selectionChanged_INDEXES.connect(
				    lambda *x: self.emitSignal('1252 selectionChanged_INDEXES',
				                               self.signal_selectionChanged_INDEXES, *x))
				view.signal_afterSelectionChanged_INDEXES.connect(
				    lambda *x: self.emitSignal('1253 afterSelectionChanged_INDEXES',
				                               self.signal_selectionChanged_INDEXES, *x))
			if QCONFIG.EMIT_VIEW:
				view.signal_selectionChanged_VIEW.connect(
				    lambda *x: self.emitSignal('1254 selectionChanged_VIEW',
				                               self.signal_selectionChanged_VIEW, *x))
				view.signal_afterSelectionChanged_VIEW.connect(
				    lambda *x: self.emitSignal('1255 afterSelectionChanged_VIEW',
				                               self.signal_selectionChanged_VIEW, *x))

			view.signal_afterSelectionChanged_delayed.connect(
			    lambda *x: self.emitSignal('1256 afterSelectionChanged_delayed',
			                               self.signal_afterSelectionChanged_delayed, *x))

		vm = self.viewManager
		vm.gridView.restoreDefaults.connect(lambda *x: self.settingsRestore(*x)) # deprecate? - well, some guis may need it?
		vm.gridView.signal_setGrouping.connect(
		    lambda *x: self.setGroupingNEW(caller='gridView.signal', *x))
		vm.gridView.sig_setTaskGrouping.connect(lambda *x: self.setTaskGrouping(*x))
		vm.gridView.doubleClicked.connect(
		    lambda x: self.emitSignal('0225 doubleClicked',
		                              self.signal_doubleClick, vm.gridView, x))
		vm.boxView.doubleClicked.connect(
		    lambda x: self.emitSignal('0226 doubleClicked',
		                              self.signal_doubleClick, vm.boxView, x))

		self.mainLayout = self.views.mainLayout

		if qshot.SIGCMD_FROM_VIEW:
			for view in self.viewManager.views():
				view.signal_command_view.connect(lambda *x: self.signal_command_view.emit(*x))

		if not self.savedSettings.grouping():
			vm.gridView.hideColumn(' ')


	def onSelectionChanged(self, which, indexes):
		self.__debug('')
		self.views.onSelectionChanged(which, indexes)


	def onCellRequestRefresh(self, *x):
		"""Called from lazy cell classes when display value has been set."""
		# TODO: use dataChanged?
		# TODO: This can cause obscene slowdown if called by thumbnail from Gallery page, and maybe some others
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
			self.onDisplayDataBuilt(self.DATA)
			if selectRows:
				self.viewManager.selectRowsById([x['id'] for x in data])
			if highlight:
				self.DATA.highlightRows(new_rows, highlight)
		else:
			if DATA_THREAD:
				def onShitDone(data):
					self.DATA = data
				self.thread = DataLoader(self)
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
				self.onDisplayDataBuilt(DATA)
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


	def onDisplayDataBuilt(self, data):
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

		# dev branch: self.doGroupingShit()
		self.setGroupingNEW()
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
##		if QCONFIG.TASK_TOTAL and 'QueryResult' in str(type(self.sourceData())):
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
				self.VIEW._emit_ALL_selectionChanged()
				#self.VIEW._emit_AFTER_selectionChanged()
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

	def grouping(self):
		return self.savedSettings.grouping()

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

	def __groupColumns(self):
		if self.grouping():
			return self.grouping()['columns']
		else:
			return []
	"""

	def refreshGrouping(self): # 2016-11
		grouping = self.savedSettings.grouping()
		if not grouping:
			if self.MODEL.GROUPING_2015:# grouping 2017
				raise Exception('GROUPING_2015')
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
		self.setGroupingNEW('task:%s/%s'%(step, what))

	def _setMultiGrouping(self, level, thing):
		currentGrouping = self._grouping
		if not self._grouping:
			self._grouping = []
		if level==0:
			self._grouping = [None]
		elif level==1 and len(self._grouping)==1:
			self._grouping.append(None)
		elif level==2 and len(self._grouping)==2:
			self._grouping.append(None)

		self._grouping[level] = {'column': thing}
		self.setGroupingNEW(self._grouping)


	def setGroupingNEW(self, grouping2017=None, caller=''):# grouping 2017
		if not grouping2017:
			grouping2017 = self.savedSettings.grouping()
		return compat.setGroupingNEW(self, grouping2017, caller)


	def __setGrouping____deprecated(self, grouping=None, caller=''):
		self.__debug(str(grouping))
		caller += 'Ctr.setGroupingNEW > '

		if not hasattr(self, 'gridView'):
			# 2014-08-16 grouping: This may be called by viewManager during build,
			# at which point view doesnt exist yet
			return
		if hasattr(self, 'viewManager'):
			if self.viewManager.currentViewType in ('cardView', 'boxView'):
				raise Exception('booga booger')

		if grouping == 'turnOffMotherFucker':
			self.gridConfig['grouping2'] = None
			self.savedSettings['grouping2'] = None
			self._grouping = None
			self.model().setGrouping(None)
			self.gridView.setGroupingOff2(secretArgument=2383823)
			self.updateView(self.sourceData(), emit_layout_changed=False)
			return

		sourcedata = self.sourceData()
		if sourcedata:
			# todo:
			{u'column': 'type',
			 'sortGroups': 'anotherType',
			 'sortGroupsDirection': 'asc',
			 'sortRows': 'thirdType',
			 'sortRowsDirection': 'desc'}

			# Apply multi grouping preset hack for testing
##			etype = sourcedata[0]['entity_type']
##			if etype=='Asset': # HACK multi grouping of shit
##				grouping = [{u'column': 'type'},
##					                  {u'column': 'subtype'}]
##			elif etype == 'Project':
##				grouping = [{u'column': 'project_type'},
##				                      {u'column': 'technique'},
##				                      {u'column': 'status'}]
##			elif etype=='Shot':
##				grouping = [{'column': u'seqname'},
##				                      {'column': u'task:comp/status'},
##				                      {'column': u'task:comp/artist'}]
##			elif etype=='Version':
##				grouping = [{'column': u'shotname'},
##				                      {'column': u'step'},
##				                      {'column': u'layer'}]
##			elif etype == 'Drit':
##				grouping = [{u'column': 'type'},
##				                      {u'column': 'artist',   'sort': 'asc'},
##				                      {u'column': 'status',   'sort': 'asc'}]
##			elif etype == 'Take':
##				grouping = [{u'column': 'Shot>seqname'},
##				                      {u'column': 'animator'},
##				                      {u'column': 'layer'}]
##			elif isinstance(grouping, basestring):
			grouping = self._groupingConfig(grouping)


		self.model().setGrouping(grouping, caller='')
		self.gridView.setGrouping(grouping, secretArgument=2383823)
		self.gridConfig['grouping2'] = grouping
		self._grouping = grouping


	def __settings(self):pass


	def __qsettings(self):
		if self._app_id_REFACTOR_2015:
			settings = QtCore.QSettings(*self._app_id_REFACTOR_2015) #qshot.__id__: ('qshot', '2.3.1b')
		else:
			print '_app_id_REFACTOR_2015 missing'
			settings = QtCore.QSettings(*qshot.__id__)# eg ('qshot', '2.3.1b')
		settings.beginGroup('views:'+self._name)
		return settings


	def __getSavedSettings(self):
		tm = time.time()
		if self._name=='TaskNotes/bolla': # incompatibility w 2.4
			settings = {}
		else:
			qsettings = self._qsettings()
			settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())

		# set defaults if first load
		settings['columnsHidden']   = settings.get('columnsHidden', [])
		settings['columnsVisible']  = settings.get('columnsVisible', [])
		settings['columnsWidth']    = settings.get('columnsWidth', {})
		settings['grouping2']       = settings.get('grouping2')

##		if settings['grouping2']:
##			try:
##				# bugfix hack - grouping saved wrong
##				settings['grouping2']['columns'][0]['column']
##				settings['grouping2'] = None
##			except:
##				# probably okay
##				pass

		self.__debug('Read settings in %s seconds' % round(time.time()-tm, 3))
		return settings




	def __settingsRestore(self): #  # deprecate? - well, some guis may need it?
		'''Triggered by _qgrid_menus.MenuView.restoreDefaults'''
		self.__debug('')
##		print 'settings keys:', map(str, self._qsettings().allKeys())
		self._qsettings().clear()
		self._RESTORED_DEFAULTS = True

		QtGui.QMessageBox.information(self.views.centralwidget,
		                              'Restored grid defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)


	def settingsApply(self, *x): # not sure if and when this is used
		self.__debug('')

		self.COLUMNS.setColumnsVisibility(self.savedSettings['columnsHidden'],
		                                  self.savedSettings['columnsVisible'])
		self.gridView._columnHideHack()

		self.COLUMNS.setColumnsWidth(self.savedSettings['columnsWidth'])
		self.gridView.setColumnWidths()


	def __settingsSave(self): # move to qtlib_window
		self.__debug('write settings to views:'+self._name)

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults, so don't write the
			# current settings over again.
			self.__debug('Cancel settingsSave')
			return

		qsettings = self._qsettings()

		if _HEADER_STATE:
			qsettings.setValue('headerState', self.gridView.header().saveState())
		else:
			columnsWidth_current = self.gridView.getColumnWidths().items()
			columnsWidth_current = dict((k,v) for k,v in columnsWidth_current if v>0)
			columnsWidth_saved = self.savedSettings.get('columnsWidth', {})
			columnsWidth_saved.update(columnsWidth_current)

			for col in self.COLUMNS:
				if col.saveWidthMinimum \
				   and columnsWidth_saved.get(col.code, 9999)<col.saveWidthMinimum:
					columnsWidth_saved[col.code] = col.saveWidthMinimum
				if not col.saveWidth:
					columnsWidth_saved.pop(col.code,None)

			qsettings.setValue('currentView',    self.viewManager.currentViewType),
			qsettings.setValue('columnsWidth',   columnsWidth_saved)
			qsettings.setValue('columnsHidden',  [c['name'] for c in self.COLUMNS.getHidden()])
			qsettings.setValue('columnsVisible', [c['name'] for c in self.COLUMNS.getVisible()])
			qsettings.setValue('columnOrder',    [c['name'] for c in self.gridView.getColumnOrder()])
			qsettings.setValue('sort',           self.MODEL.modelSortConfig)
			qsettings.setValue('grouping2',      self.gridConfig['grouping2'])
			try:
				slected = map(int, [x.sourcedata['id'] \
				                    for x in self.VIEW.getSelected()])
				qsettings.setValue('selected',       slected)
			except Exception as err:
				print 'Saving grid selection failed:', repr(err)
		#qsettings.setValue('grouping_NEW_CONFIG', self.gridConfig['grouping_NEW_CONFIG'])
		qsettings.endGroup()


	def __misc_qgrid(): pass

	def VIEWS(self):
		return self.viewManager
	@property
	def views(self):
		return self.viewManager
	@property
	def VIEW(self):
		return self.gridView

	def viewUnderMouse(self):
		return self.gridView._last_under_mouse[0]

	def __getSourceData(self):
		raise DeprecationWarning('getSourceData')
		return self.DATA.sourceData

	def __data(self):
		raise DeprecationWarning('data')
		return self.DATA.sourceData

	def sourceData(self):
		if not self.DATA:
			return []
		return self.DATA.sourceData

	def model(self):
		return self.MODEL

	def toolBar(self):
		return self._toolBar

	def _debugarooni(self):
		data = self.DATA.data
		wtf = {}
		fail = []
		timing = dict((k, [0,0])
		              for k in self.DATA.data[0].keys()
		              if not k.startswith('_'))
		for row in data:
			row
			for k, cell in row.items():
				if isinstance(cell, qgrid_data.Cell):
					if hasattr(cell, '_cellTime') and cell._cellTime:
						try:
							timing[cell.colName][0] += cell._cellTime
							timing[cell.colName][1] += 1
						except:
							fail.append(cell.colName)
				elif not isinstance(cell, (basestring,int,float,bool)):
					wtf.setdefault(k, 0)
					wtf[k] += 1
		timing = sorted([(v, k) for k,v in timing.items() if v])
		timing.reverse()
		for v,k in timing:
			if v[1] > 0.001:
				print '{0:>20} {1:.2f} {2}'.format(k,v[0],v[1]), v[0]
		#print wtf
		if fail:
			print 'fail:', ' '.join(sorted(set(fail)))

		import qshot.gui.datatypes.thumbnail as thm
		print 'THUMBNAIL:'
		for k, v in _loggers.TIMING['FilmStripCell'].items():
			print k.ljust(12,'.')+str(v)
		print '\nRows:'
		print 'rowdata.copy',         _loggers.TIMING['qgrid.data']['rowdata.copy']
		print 'initial init Cell   ', _loggers.TIMING['qgrid.data']['initial init Cell']
		print 'delayed init Cell   ', _loggers.TIMING['qgrid.data']['delayed init Cell']

		print 'initial cellCount   ', _loggers.TIMING['qgrid.data']['initial cellCount']
		print 'delayed cellCount   ', _loggers.TIMING['qgrid.data']['delayed cellCount']
		print 'row total   ',         _loggers.TIMING['qgrid.data']['row total']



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
