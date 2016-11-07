import sys, time
from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import Qt

import qshot.config as QCONFIG
import qshot.configg.gui as guiConfig
import config as qgrid_config
import qshot.lib.helpers as h
import view as _view
import view_manager
import model as _model
import data as _data
import columns as _columns
import menus

from _import_modules import dark_scheme
import qshot.loggers

HEADER_STATE = False

class Controller(QtCore.QObject):
	__logname = 'qgrid.Controller'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__warn   = qshot.loggers.register_logger(__logname).warn
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug
	__error   = qshot.loggers.register_logger(__logname).error


##	__debug  = lambda *x: x
##	__warn   = lambda *x: x
##	__signal = lambda *x: x
##	__error  = lambda *x: x

	signal_load_called = QtCore.pyqtSignal(object, dict)
	signal_reload_no_limit_for_fucks_sake = QtCore.pyqtSignal()

	signal_command = QtCore.pyqtSignal(str, dict)
	'''Any kind of command that may be emitted from a context menu. Use this to
	semnd arbitrary signals from view context menus to any parent gui widget.'''

	signal_dataLoaded = QtCore.pyqtSignal(list)
	'''Emitted whenever new data has been loaded into the model'''

	signal_doubleClick = QtCore.pyqtSignal(object, object)
	'''Emits view instance and row data after double click'''

	if QCONFIG.EMIT_DATA:
		signal_selectionChanged_DATA              = QtCore.pyqtSignal(object, list)
		'''Emits view instance and data for seected rows. During drag operations, this is emitted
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

	signal_modelDataEdited = QtCore.pyqtSignal(object, dict, object, int)
	signal_modelSorted = QtCore.pyqtSignal(int, int, str)

	signal_injectedColumn = QtCore.pyqtSignal(str, dict)
	signal_delayedLoad    = QtCore.pyqtSignal(str, dict)

	def __init__(self,
		         parent=None,
		         classes = None,
		         name='',
	             subtabNameHack = None,
		         app_id = None,

	             MEGA = None,
		         data = None,
		         columnConfig = None,

		         # view arguments
		         sortBy = '',
		         groupBy = '',

		         # viewManager configs
		         initialView = '',
		         junior = False,

		         # grid config
		         acceptDropXXX = False,
		         enableDragXXX =  False,
	             enableGrouping = QCONFIG.VIEW_GROUPING,
	             grouping_NEW_CONFIG = None,
	             defaultGrouping = None,
		         thumbnailRatio = 1,

		         alternatingRowColors = qgrid_config.delegate_defaults['alternatingRowColors'],
		         highlightSelectedRow = qgrid_config.delegate_defaults['highlightSelectedRow'],
		         hoverCells           = qgrid_config.delegate_defaults['hoverCells'],
		         hoverRows            = qgrid_config.delegate_defaults['hoverRows'],
		         minimumColumnWidth   = qgrid_config.delegate_defaults['minimumColumnWidth'],
		         minimumRowHeight     = qgrid_config.delegate_defaults['minimumRowHeight'],
		         maximumRowHeight     = None,
		         rowHeight            = None,#qgrid_config.delegate_defaults['minimumRowHeight'],
		         cardWidth            = qgrid_config.delegate_defaults['cardWidth'],
	             prettyBlue           = False,
	             #forceRowHeight       = None,

		         # grid delegate
		         showHorizontalLines  = qgrid_config.delegate_defaults['showHorizontalLines'],
		         showVerticalLines    = qgrid_config.delegate_defaults['showVerticalLines'],
		         showGridLines        = qgrid_config.delegate_defaults['showGridLines'],
		         showColumnBorders    = True,
		         showTree             = True,
		         showBottomBorder     = True,

		         colors = None, # not implemented
	             dark = True,

		         lazy = False,

	             # SWALLOW
	             columnWidth_overrideShitbang = qshot.NO_VALUE,
	             alwaysHideColumns = qshot.NO_VALUE,
		         fiskeFett = qshot.NO_VALUE,

	             # compat
	             focusShit = False
		         ):
		"""
		:param dict columnWidth_overrideShitbang: Override default column widths.
		:param list alwaysHideColumns: Override column visibility.
		                               This takes precedence over saved settings.

		"""
		self.__debug('')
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

		if not app_id:
			raise ValueError('app_id')
		if not name:
			print ValueError('You must define a unique name for this group of views')

		self._app_id = app_id
		self._name = name
		self._subtabNameHack = subtabNameHack
		self.gridView = None
		self.boxView = None

		self.gridConfig = {
			'acceptDropXXX': acceptDropXXX,
			'enableDragXXX': enableDragXXX,
			'hasGrid':    True,
			'hasCards':   True,
			'hasBoxes':   True,
			'enableGrouping':  enableGrouping,
		    'grouping_NEW_CONFIG': grouping_NEW_CONFIG,
	        'defaultGrouping': defaultGrouping,
			'sortable':   False,
			'editable':   None,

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
		self.savedSettings = self.getSavedSettings()
		self._initialLoadDone = False

		self.args = {
			'sortBy': sortBy,
			'groupBy': groupBy,
			'initialView': initialView,
			'junior': junior
		}

		self.DIE = False
		tm = time.time()

		self._classes = classes and classes or {}

		# fix uppercase stupidity
		self._classes.update({
			'View':    self._classes.get('View',    self._classes.get('view',    _view.TreeView)),
			'Model':   self._classes.get('Model',   self._classes.get('model',   _model.TreeModel)),
			'Data':    self._classes.get('Data',    self._classes.get('data',    _data.DisplayData)),
			'Columns': self._classes.get('ColumnList', self._classes.get('columnlist', _columns.ColumnList)),

			'GridContextMenuX':        self._classes.get('GridContextMenuX',       menus.ViewContextMenu),
			'GridContextMenuX_module': self._classes.get('GridContextMenuX_module',menus) # temp hack
		})
		self.__debug('> Controller._initColumns')
		self._initColumns(columnConfig)
		self.__debug('> Controller._setupData')
		self.DATA = self._setupData(data)
		self.__debug('> Controller>._setupModel')
		self.MODEL = self._setupModel()
		self.__debug('> Controller>._setupModel done')

		if not lazy:
			self.build(columnConfig, data)


	def build(self, columnConfig, data):
		self.__debug('')
		tm = time.time()

		self.gridView = None
		self.boxView = None
		self.cardView = None

		self._setupViews(self.parent())

		self.gridView = self.views.gridView
		self.boxView = self.views.boxView

		if guiConfig.fancy_tooltip:
			import _dependencies.areatips as areatips
			self.MODEL.areaTip = areatips.AreaTip(self.gridView)
			self.MODEL.VIEW = self.gridView

##		# todo: data is set in different ways when doing initial construction and
##		# updating later, so silly grouping shit has to happen in tow places
##		if QCONFIG.VIEW_GROUPING:
##			grouping = self.grouping()
##			if grouping:
##				self.setGroupingNEW(grouping)

		# Apply column widths, order etc from saved settings (resorts to defaults if not saved)
		# Todo: move to Columns?
		self.settingsApply()
		self.__warn('Initialized view controller in %s seconds' % round(time.time()-tm, 3))


	def emitSignal(self, name, signal, *args):
		#print('emit %s)' % name)
		self.__signal('Controller emit %s' % name)
		signal.emit(*args)


	def __model(): pass

	def _initColumns(self, columnConfig):
		self.COLUMNS = self._classes['Columns'](columnConfig, None,
		                                        self.savedSettings.get('columnOrder'),
		                                        gridConfig = self.gridConfig)
		isinstance(self.COLUMNS, _columns.ColumnList) # wing ide


	def _setupData(self, data, inject=False, highlightRows=True):
		self.__debug('')
		if inject:
			new_rows = []
			for i, row in enumerate(data):
				new_rows.append(self.DATA.append(row))
			assert len(data)==len(new_rows)
			for i, d in enumerate(data):
				assert d['id']==int(new_rows[i]['id']['value'])

			self.__debug('call highlightRows')
			if highlightRows:
				self.DATA.highlightRows(new_rows)

		else:
			data_class = self._classes['Data']

			self.DATA = data_class(data,
			                       columns = self.COLUMNS,
			                       gridConfig = self.gridConfig,
			                       requestRefreshCallback = self.onCellRequestRefresh,
			                       controller = self)
		return self.DATA

	def _setupModel(self, sortBy='', groupBy='', caller=''):
		self.__debug('')
		if sortBy or groupBy:
			print DeprecationWarning('sortBy, groupBy')
		caller += 'Cntr._setupModel > '

		model = self._classes['Model'](
			controller = self,
			data = self.DATA,
			columns = self.COLUMNS,
			sortConfig = self.getSort(),
			darkScheme = True, # fix!
		    caller = caller,
		    GROUPING_2015 = self.grouping()
		)

		model.DATA_EDITED.connect(lambda *x:
		                          self.emitSignal('Model.DATA_EDITED > Controller.signal_modelDataEdited',
		                                          self.signal_modelDataEdited, *x))

		model.beforeSort.connect(self.beforeSort)
		model.afterSort.connect(self.afterSort)

		model.DATA_SORTED.connect(lambda *x:
		                          self.emitSignal('model.DATA_SORTED > Controller.signal_modelSorted',
		                                          self.signal_modelSorted, *x)) # does nothing
##		if QCONFIG.IS_DEV:
##			print 'Install ModelTest'
##			tm = time.time()
##			import _ModelTest as m
##			model._running_modelTest = True
##			m.ModelTest(model)
##			model._running_modelTest = False
##			print 'Ran Modeltest in %s sec' % round(time.time()-tm, 3)
		return model


	def refreshModel(self, caller=''):
		caller += 'Cntr.refreshModel > '
		model = self._setupModel(caller=caller)
		self.MODEL = model

##		if guiConfig.fancy_tooltip:
##			import _dependencies.areatips as areatips
##			self.MODEL.areaTip = areatips.AreaTip(self.gridView)
##			self.MODEL.VIEW = self.gridView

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

		#for x in rows:
		#	print x.row(), x.column(), x.internalPointer().getCell('code')['value']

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
			groupBy = self.grouping(),
			gridConfig = self.gridConfig, # merge
		)
		if self.savedSettings.get('currentView'):
			args['initialView'] = self.savedSettings['currentView']
		else:
			args['initialView'] = self.args['initialView']

		self.viewManager = view_manager.ViewManager(**args)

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

		for view in self.viewManager.views():
			view.signal_command.connect(self.signal_command)

		if not self.grouping():
			vm.gridView.hideColumn(' ')


	def onSelectionChanged(self, which, indexes):
		self.__debug('')
		self.views.onSelectionChanged(which, indexes)


	def onCellRequestRefresh(self, *x):
		'''Called from lazy cell classes when display value has been set.
		TODO: use indexChanged or whatever'''
		self.MODEL.layoutChanged.emit()


	def load(self, data=None, emit_layout_changed=True, inject=False, caller='', **DEPRECATE_KWARGS):
		#self.__debug("data, groupBy='%s', sortBy='%s', sort=%s, **%s" % (groupBy, sortBy, sort, kwargs))
		self.__debug('')
		caller += 'Cntr.load > '
		if DEPRECATE_KWARGS:
			print 'Controller.load got kwargs', DEPRECATE_KWARGS

		self.DATA = self._setupData(data, inject=inject, **DEPRECATE_KWARGS)

##		if data is not self.DATA.sourceData:
##			print 'WARNING 9856: Controller data mismatch'

		self.__debug('Controller.updateView > self.refreshModel(**%s)'%DEPRECATE_KWARGS)
		self.refreshModel(caller=caller, **DEPRECATE_KWARGS)

		self.DATA.emitLayoutChanged.connect(lambda: self.MODEL.layoutChanged.emit())

		self.__debug('Controller.updateView > self.views.updateViews(self.MODEL)')
		self.views.updateViews(self.MODEL)#, modelGroupBy)#, groupBy, sortBy, sortBy_default, sort, **kwargs)

		if QCONFIG.VIEW_GROUPING:
			grouping = self.grouping()
			if grouping:
				self.setGroupingNEW(grouping)
		else:
##			modelGroupBy = self.MODEL.modelGroupBy
##			if modelGroupBy:
##				# hacky schmacky: If model/view is grouped already, set grouping through
##				# view AFTER initing model for curent data
##				# This is dirt and should be cleaned up
##				self.gridView.setGrouping(modelGroupBy)
##			else:
			modelSorting = self.getSort()
			# only call sort if not grouped; it's already called by
			# model.setGrouping() if the former is the case
			self.MODEL.sort(modelSorting['num'],
		                    modelSorting['direction'],
		                    _initial_sort=True)


##		self.signal_dataLoaded.emit(data)
		if QCONFIG.TASK_TOTAL and 'QueryResult' in str(type(self.sourceData())):
			self.emitSignal('8972 signal_dataLoaded', self.signal_dataLoaded, self.sourceData().data)
		else:
			self.emitSignal('8972 signal_dataLoaded', self.signal_dataLoaded, self.sourceData())

		if emit_layout_changed:
			self.emitSignal('7954 model.layoutChanged()', self.MODEL.layoutChanged)

		if self.viewManager.currentViewType=='gridView' \
		   and data and not self._initialLoadDone:
			#if self.viewManager.currentView==
			if self.savedSettings.get('selected'):
				self.viewManager.selectRowsById(self.savedSettings['selected'])
				self.VIEW._emit_AFTER_selectionChanged()
			self._initialLoadDone = True
	updateView = load


	def clear(self):
		self.__debug('')
		self.DATA.ROWS = []
		self.DATA.sourceData = []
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


	def setupViewButtons(self, parent,
	                     button_grid = None,
	                     button_thumbnails = None,
	                     button_cards = None,
	                     button_visibility = None,
	                     button_grouping = None,
	                     thumbSlider = None,
	                     cardSlider=None):
		self.__debug('')

		if button_grid:
			button_grid.clicked[bool].connect(lambda: self.setViewLayout('gridView'))

		if button_thumbnails:
			button_thumbnails.clicked[bool].connect(lambda: self.setViewLayout('boxView'))

		if button_cards:
			button_cards.clicked[bool].connect(lambda: self.setViewLayout('cardView'))

		if button_visibility:
			menu = menus.ColumnsMenu(parent, self.COLUMNS)
			def gagag(X):
				self.gridView.showHideColumn(X)
			menu.sig_showHideColumn.connect(lambda x: self.gridView.showHideColumn(x))
			menu.sig_showHideMultipleColumns.connect(
			    lambda *x: self.gridView.showHideColumns(*x))
			button_visibility.setMenu(menu)

		if button_grouping:
			menu = menus.GroupingMenu(parent, self.COLUMNS, '', self.gridView)
			menu.sig_setGrouping.connect(   lambda *x: self.setGroupingNEW())
			menu.sig_setGroupingOff.connect(lambda *x: self.gridView.setGroupingOff(*x))
			menu.sig_expandGroups.connect(  lambda *x: self.gridView.expandGroups(*x))
			menu.sig_collapseGroups.connect(lambda *x: self.gridView.collapseGroups(*x))

			button_grouping.setMenu(menu)

		if thumbSlider:
			if self.views.currentViewType != 'boxView':
				thumbSlider.hide()
			thumbSlider.valueChanged.connect(lambda *x: self.boxView.setThumbSize(*x))
			self.boxView.signal_requestResize.connect(lambda *x: thumbSlider.setValue(*x))


	def setupViewButtons2(self, viewButtonsController):
		viewButtonsController.signal_setView.connect(lambda x: self.setViewLayout(x))
		viewButtonsController.signal_setThumbSize.connect(lambda x: self.boxView.setThumbSize(x))


	def __grouping__sorting(): pass

	def getSort(self):
		if 'SORT_FIELD' in self.COLUMNS:
			self
		if hasattr(self, 'MODEL'):
			return self.MODEL.modelSortConfig

		if 'SORT_FIELD' in self.COLUMNS: # AHCK
			return {'name': 'SORT_FIELD',
			        'num':  self.COLUMNS.get('SORT_FIELD')['num'],
			        'direction':Qt.AscendingOrder}

		if self.savedSettings.get('sort'):
			return self.savedSettings['sort']

		elif self._initialArguments['sortBy']:
			return {'name': self._initialArguments['sortBy'],
			        'num':  self.COLUMNS.get(self._initialArguments['sortBy'])['num'],
			        'direction':Qt.AscendingOrder}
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
		# 2014-08-16 grouping
		if not hasattr(self, '_grouping'):
			self._grouping = self.savedSettings.get('group', self.args.get('groupBy'))
			if self._grouping:
				print 'SAVED GROUPING', self.name, self._grouping
		grouping = self._grouping
		if grouping:
			if isinstance(grouping, basestring):
				grouping = {
				    'columns': [grouping],
				    'sortGroups': [['a','asc']],
				    'sortRows': [['a','asc'], ['b','desc']]
				}
			self._grouping = grouping
		return self._grouping


##	def doGroupingShit(self):
##		if self.gridConfig['grouping_NEW_CONFIG']:
##			self.setGroupingNEW(self.gridConfig['grouping_NEW_CONFIG'])
##		elif self.savedSettings.get('grouping_NEW_CONFIG'):
##			self.setGroupingNEW(self.savedSettings['grouping_NEW_CONFIG'])


	def setTaskGrouping(self, step, what):
		self.setGroupingNEW('task:%s/%s'%(step, what))


	def refreshGrouping(self): # 2016-11
		if not self.gridConfig['grouping_NEW_CONFIG']:
			return
		self.setGroupingNEW(self.gridConfig['grouping_NEW_CONFIG'],
		                    'refreshGrouping')


	def setGroupingNEW(self, grouping_NEW_CONFIG, caller=''):
		self.__debug(str(grouping_NEW_CONFIG))
		caller += 'Ctr.setGroupingNEW > '
		if not self.gridView:
			return
##		if not self.gridView:
##			# 2014-08-16 grouping: This may be called by viewManager during build,
##			# at which point view doesnt exist yet
##			return
		if self.viewManager.currentViewType in ('cardView', 'boxView'):
			return

		if grouping_NEW_CONFIG == 'turnOffMotherFucker':
			self.gridConfig['grouping_NEW_CONFIG'] = None
			self.savedSettings['grouping_NEW_CONFIG'] = None
			# stupid twat storing this in way too many ways
			if 'group' in self.savedSettings:
				self.savedSettings['group'] = ''
			if 'groupBy' in self.args:
				self.args['groupBy'] = ''
			self._grouping = None
			self.model().setGrouping(None)
			self.gridView.setGroupingOff2(secretArgument=2383823)
			self.updateView(self.sourceData(), emit_layout_changed=False)

		elif not grouping_NEW_CONFIG and self.model().modelGroupBy: # huh
			self.gridConfig['grouping_NEW_CONFIG'] = grouping_NEW_CONFIG

			self.model().setGrouping(None)
			self.gridView.setGroupingOff2(secretArgument=2383823)
			self.updateView(self.sourceData(), emit_layout_changed=False)

		elif grouping_NEW_CONFIG:
			if isinstance(grouping_NEW_CONFIG, basestring):
				grouping_NEW_CONFIG = {
				    'columns': [grouping_NEW_CONFIG],
				    'sortGroups': [['a','asc']],
				    'sortRows': [['a','asc'], ['b','desc']]
				}
				self.gridConfig['grouping_NEW_CONFIG'] = grouping_NEW_CONFIG

			self.model().setGrouping(grouping_NEW_CONFIG['columns'][0], caller='')
			self.gridView.setGrouping(grouping_NEW_CONFIG['columns'][0], secretArgument=2383823)
			self._grouping = grouping_NEW_CONFIG


	def __settings(self):pass

	@property
	def name(self):
		name = 'views:'+self._name
		if self._subtabNameHack:
			name += '-subtab'
		return name

	def _qsettings(self):
		settings = QtCore.QSettings(*qshot.__id__)
		settings.beginGroup(self.name)
		return settings


	def getSavedSettings(self):
		tm = time.time()
		if self._name=='TaskNotes/bolla': # incompatibility w 2.4
			settings = {}
		else:
			qsettings = self._qsettings()
			settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())
			if self._name in ('HACK SHIT-Note/HACK SHIT','hakkebakke-Version/hakkebakke')\
			   and '2.6.3 hack' not in settings:
				settings = {}
			if '-Cut/' in self._name and '2.6.3 hack' not in settings:
				settings = {}
		# set defaults if first load

		settings['columnsHidden']   = h.list_unique(settings.get('columnsHidden', []))
		settings['columnsVisible']  = h.list_unique(settings.get('columnsVisible', []))

		if self.APP.page().projectname=='solan3' \
		   and not settings.get('2.6.3 hide columns hack'):
			for c in ('dialogue','dialogue_english', 'sched_unit', 'sched_date',
			          'task:xsheet','play_out','play_in'):
				if c in settings['columnsVisible']:
					settings['columnsVisible'].pop(settings['columnsVisible'].index(c))
					settings['columnsHidden'].append(c)
		#if self._name=='elias-Shot/elias'

		settings['columnsWidth']    = settings.get('columnsWidth', {})
		settings['grouping_NEW_CONFIG'] = settings.get('grouping_NEW_CONFIG')
		if not settings['grouping_NEW_CONFIG'] \
		   and self.gridConfig['defaultGrouping'] \
		   and not settings.get('grouping_applied_default'):
			settings['grouping_NEW_CONFIG'] = self.gridConfig['defaultGrouping']
			settings['group']               = self.gridConfig['defaultGrouping']

		self.__warn('Read settings in %s seconds' % round(time.time()-tm, 3))
		return settings


	def settingsApply(self, *x): # not sure if and when this is used
		self.__debug('')

		self.COLUMNS.setColumnsVisibility(self.savedSettings['columnsHidden'],
		                                  self.savedSettings['columnsVisible'])
		self.gridView._columnHideHack()

		self.COLUMNS.setColumnsWidth(self.savedSettings['columnsWidth'])
		self.gridView.setColumnWidths()


	def settingsSave(self): # move to qtlib_window
		self.__debug('write settings to views:'+self.name)

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults, so don't write the
			# current settings over again.
			self.__debug('Cancel settingsSave')
			return

		qsettings = self._qsettings()

		if HEADER_STATE:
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
			qsettings.setValue('group',          self.MODEL.modelGroupBy)

			if not self.MODEL.modelGroupBy and self.gridConfig['grouping_NEW_CONFIG']:
				print 'CUNT CUCKOO'
			elif self.MODEL.modelGroupBy:
				print 'SAVE GROUP',self.name, self.MODEL.modelGroupBy
			try:
				slected = [x.sourcedata['id'] for x in self.VIEW.getSelected()]
				if all([isinstance(x, (int,long)) for x in slected]):
					slected = map(int, slected)
					qsettings.setValue('selected',       slected)
			except Exception as err:
				print 'Saving grid selection failed:', repr(err)

		qsettings.setValue('grouping_NEW_CONFIG', self.gridConfig['grouping_NEW_CONFIG'])
		qsettings.setValue('grouping_applied_default', 1)
		if self._name=='HACK SHIT-Note/HACK SHIT':
			qsettings.setValue('2.6.2 hack', 'fuck you')

		if self._name in ('HACK SHIT-Note/HACK SHIT','hakkebakke-Version/hakkebakke')\
		   or '-Cut/' in self._name:
			qsettings.setValue('2.6.3 hack', 'fuck you')
		qsettings.endGroup()


	def settingsRestore(self): #  # deprecate? - well, some guis may need it?
		'''Triggered by menus.MenuView.restoreDefaults'''
		self.__debug('')
##		print 'settings keys:', map(str, self._qsettings().allKeys())
		self._qsettings().clear()
		self._RESTORED_DEFAULTS = True

		QtGui.QMessageBox.information(self.views.centralwidget,
		                              'Restored grid defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)
##		if hasattr(self, 'MODEL'):
##			return self.MODEL.modelGroupBy
##		return self.savedSettings.get('group', self.args.get('groupBy'))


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

	def getSourceData(self):
		return self.DATA.sourceData # breakpoint 2014-10-02

	def data(self):
		return self.DATA.sourceData # breakpoint 2014-10-02

	def sourceData(self):
		return self.DATA.sourceData

	def model(self):
		return self.MODEL

	def _debugarooni(self):
		data = self.DATA.data
		timing = dict((k, 0) for k in data[0].keys() if not k.startswith('_'))
		for row in data:
			for k, cell in row.items():
				try:
					timing[cell.colName] += cell._time
				except:
					pass
		timing = sorted([(v, k) for k,v in timing.items() if v])
		for v,k in timing:
			print k.ljust(15),round(v,5)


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

					elif isinstance(value, list) and value and isinstance(value[0], dict):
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