import time
from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import Qt

import qshot.config as qshotConfig
import view as _view
import view_manager
import model as _model
import data as _data
import columns as _columns
import menus

from _import_modules import dark_scheme
import qshot.loggers

HEADER_STATE = False

class Controller(object):
	__logname = 'qgrid.Controller'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').debug
	__error   = qshot.loggers.register_logger(__logname+'.signals').debug

	def __init__(self,
	             parent=None,
	             classes = None,
	             data = None,
		         columnConfig = None,
	             globalGridConfig = None,
		         sortBy = '',
		         groupBy = '',
	             decoration = 'delegates:grid:colors', # decrepated, i think
	             name='',
	             app_id=None,
	             **kwargs):
		self.DIE = False
		tm = time.time()
		'''Instance the model. Pass data and grouping key(s). Data is stored in ``TreeView._data``.'''
		if 'window' in kwargs:
			self.__error('window argument is decrepated')
		if not app_id:
			raise ValueError('app_id')
		if not name:
			print ValueError('You must define a unique name for this group of views')

		self._app_id = app_id
		self._name = name
		self.globalGridConfig = globalGridConfig# or {'showGridLines': True}
		self.settings = self.getSettings()

		self.args = {
		    'sortBy': sortBy,
		    'groupBy': groupBy
		}

		self.__debug('')
		self._classes = classes and classes or {}

		# fix uppercase stupidity
		self._classes.update({
			'View':    self._classes.get('View',    self._classes.get('view',    _view.TreeView)),
			'Model':   self._classes.get('Model',   self._classes.get('model',   _model.TreeModel)),
			'Data':    self._classes.get('Data',    self._classes.get('data',    _data.DisplayData)),
			'Columns': self._classes.get('ColumnList', self._classes.get('columnlist', _columns.ColumnList)),

			'ViewContextMenu':        self._classes.get('ViewContextMenu',       menus.ViewContextMenu),
			'ViewContextMenu_module': self._classes.get('ViewContextMenu_module',menus) # temp hack
		})

		self.parent = parent

		# ----------------------------------------------------------------------

		# set config stuff
		self.config = {
			'darkScheme': dark_scheme(),
		    'rowHeight': 50,
		}

		if decoration in (True, None):
			self.config['decoration'] = {
				'delegates': True, 'colors': True, 'grid': True}
		else:
			decoration = str(decoration)
			self.config['decoration'] = {
				'delegates': 'delegates' in decoration or decoration=='True',
				'colors': 'colors' in decoration,
				'grid': 'grid' in decoration}

		self.config['rowHeight'] = 50

		# ----------------------------------------------------------------------
		# set columns
		if self.DIE:
			return
		self._initColumns(columnConfig, kwargs)

		# set data:
		if self.DIE:
			return
		self.DATA = self.setData(data, **kwargs)

		# set model
		if self.DIE:
			return
		self.MODEL = self._initModel(**kwargs)

		# ----------------------------------------------------------------------
		# create views

		if self.DIE:
			return
		self._init_views(parent, kwargs)

		self.gridView = self.views.gridView
		self.boxView = self.views.boxView
		self.cardView = None

		#self.gridView.controller = self # view shouldn't know about controller
		#self.COLUMNS = self.MODEL.COLUMNS

		# Apply column widths, order etc from saved settings (resorts to defaults if not saved)
		# Todo: move to Columns?
		self.settingsApply()

		print 'Initialized view controller in %s seconds' % round(time.time()-tm, 3)

	def VIEWS(self):
		return self.viewManager
	@property
	def views(self):
		return self.viewManager
	@property
	def VIEW(self):
		return self.gridView

##	def model(self):
##		return self.MODEL
##	def data(self):
##		return self.DATA
##	def columns(self):
##		return self.COLUMNS
##
##	gui.viewController
##	gui.views = controller
##	gui.gridView
##	gui.th
##
##	gui.views.gridView
##	gui.views.boxView
##	gui.view.


	def _initColumns(self, columnConfig, kwargs):
		if not columnConfig:
			raise ValueError('columnConfig')

		if not columnConfig \
	    or not (isinstance(columnConfig, list) \
	            and columnConfig\
	            and all([(isinstance(c, dict) or hasattr(c, '_IS_COLUMN_CLASS'))\
		                  for c in columnConfig])):
			raise TypeError('ColumnConfig')

		self.COLUMNS = self._classes['Columns'](columnConfig, None,
		                                        self.settings.get('columnOrder'))
		isinstance(self.COLUMNS, _columns.ColumnList) # wing ide

	def _initModel(self, sortBy='', groupBy='', **kwargs):
		if sortBy or groupBy:
			print DeprecationWarning('sortBy, groupBy')

		model = self._classes['Model'](
			controller = self,
			data = self.DATA,
			columns = self.COLUMNS,
		    sortConfig = self.getSort(),
			darkScheme = self.config['darkScheme'],
		)
		return model

	def refreshModel(self, **kwargs):
		groupBy = self.MODEL.modelGroupBy
		model = self._initModel(
		    #groupBy = self.MODEL.modelGroupBy,
		    sortConfig = self.getSort(),
		    **kwargs)
		self.MODEL = model
		return model


	def _init_views(self, parent, kwargs):
		if not QtCore.PYSIDE:
			rowHeight = self._qsettings().value('rowHeight',
			                                    self.config['rowHeight'])#.toInt()[0] PYSIDE
		else:
			rowHeight = 50

		self.viewManager = view_manager.ViewManager(
		                            parent = parent,
		                            classes = self._classes,
		                            controller = self,
		                            model = self.MODEL,
		                            gridConfig = self.settings,
		                            globalGridConfig = self.globalGridConfig,
		                            decoration = self.config['decoration'],
		                            sortBy = self.getSort(),
		                            groupBy = self.getGrouping(),
		                            showAll = False,
		                            showWhich = self.settings.get('currentView'),
		                            **kwargs)

		#showWhich = self.settings.get('currentView')
		self.__signal('connect view.restoreDefaults > Controller.restoreDefaults')
		self.views.gridView.restoreDefaults.connect(self.settingsRestore)
		self.mainLayout = self.views.mainLayout


	def onSelectionChanged(self, which, indexes):
		self.__debug('')
		self.views.onSelectionChanged(which, indexes)
		self.MODEL.layoutChanged.emit()


	def setData(self, data, inject=False, **kwargs):
		self.__debug('')
		if not data and hasattr(self, 'DATA'):
			data = self.DATA

		if inject:
			new_rows = []
			for i, row in enumerate(data):
				new_rows.append(self.DATA.append(row))
			#print [r['id']['value'] for r in new_rows]
			assert len(data)==len(new_rows)
			for i, d in enumerate(data):
				assert d['id']==int(new_rows[i]['id']['value'])

			self.DATA.highlightRows(new_rows)

		else:
			data_class = self._classes['Data']
			if isinstance(data, data_class):
				raise TypeError('9393: already data instance')
			#	# init data class
			self.DATA = data_class(data, columns = self.COLUMNS)
##			#			           decoration = self.config['decoration'], **kwargs)
##		else:
##			self.DATA = data

		#self._dataCurrent = self.DATA
		return self.DATA


	def updateView(self, data=None, emit_layout_changed=True, inject=False, **kwargs):
		#self.__debug("data, groupBy='%s', sortBy='%s', sort=%s, **%s" % (groupBy, sortBy, sort, kwargs))
		self.__debug('')
		modelGroupBy = self.MODEL.modelGroupBy
		modelSorting = self.getSort()

		self.DATA = self.setData(data, inject=inject, **kwargs)

		self.__debug('Controller.updateView > self.refreshModel(**%s)'%kwargs)
		self.refreshModel(**kwargs)

		self.DATA.emitLayoutChanged.connect(lambda: self.MODEL.layoutChanged.emit())

		self.__debug('Controller.updateView > self.views.updateViews(self.MODEL)')
		self.views.updateViews(self.MODEL)#, modelGroupBy)#, groupBy, sortBy, sortBy_default, sort, **kwargs)


##		if modelGroupBy:
##			self.__debug(('model previously grouped; call '
##			              "self.gridView.setGrouping('%s', refreshModel=False)" \
##			              % modelGroupBy))
##			# hack hacky hacky
##			self.__debug('GROUPING HACK')
##			self.gridView.setGroupingOff(groupingHACK=True)
##			self.gridView.setGrouping(modelGroupBy, refreshModel=False)
##			self.__debug('grouping done')

##		self.MODEL.sort(modelSorting['num'],
##		                modelSorting['direction'],
##		                _initial_sort=True)

		if modelGroupBy:
			# hacky schmacky: If model/view is grouped already, set grouping through
			# view AFTER initing model for curent data
			# This is dirt and should be cleaned up
			self.gridView.setGrouping(modelGroupBy)
		else:
			# only call sort5 if not grouped; it's already called by
			# model.setGrouping() if the former is the case
			self.MODEL.sort(modelSorting['num'],
				        modelSorting['direction'],
				        _initial_sort=True)

##		if qshotConfig.UPDATEVIEW_MODEL_SORT__probably_decrepated:
##			# if model.sort() has been called, what to sort by is stored on model.modelSortBy,
##			# so sort current data by the same
##			# if model has not been sorted in this session, we'll just display the data
##			# in the order it's been passed to us
##			# todo: how to set sortIndicator correctly - maybe always sort or share default sort between database scripts and view/model
##			# todo: sort by colname, not colnum (in case columns are added)
##			# update: I don't know, sorting seems to work anyhow. We probably don't need this any longer
##			if self.MODEL.modelSortBy:
##				self.__debug('sort model: call self.MODEL.sort(%s, %s, %s)'\
##				              % self.MODEL.modelSortBy)
##				self.MODEL.sort(*self.MODEL.modelSortBy)
##				self.__debug('sort model done')

		if emit_layout_changed:
			self.MODEL.layoutChanged.emit()

##		if model.modelSortBy:
##			self.__debug('sort model: call self.MODEL.sort(%s, %s, %s)'\
##			             % self.MODEL.modelSortBy)
##			model.sort(*model.modelSortBy)


		##		self.MODEL = self._classes['Model'](
##			controller = self,
##			data = self.DATA,
##			columns = self.COLUMNS,
##		    sortBy_default = sortBy_default,
##		    #sortBy = sortBy_default,
##			groupBy = groupBy,
##			#rowHeight = self.config['rowHeight'],
##			darkScheme = self.config['darkScheme'],
##			**kwargs)




	def clear(self):
		self.__debug('')
		self.DATA.ROWS = []
		self.MODEL.clear()




	def setupViewButtons(self, parent,
	               button_grid = None,
	               button_thumbnails = None,
	               button_visibility = None,
	               button_grouping = None,
	               thumbSlider = None):

		if button_grid:
			button_grid.clicked.connect(lambda: self.views.setLayout('kuk_gridView'))
		if button_thumbnails:
			button_thumbnails.clicked.connect(lambda: self.views.setLayout('kuk_boxView'))

		if button_visibility:
			menu = menus.ColumnsMenu(parent, self.COLUMNS)
			def gagag(X):
				self.gridView.showHideColumn(X)
			menu.sig_showHideColumn.connect(gagag)
			button_visibility.setMenu(menu)

		if button_grouping:
			menu = menus.GroupingMenu(parent, self.COLUMNS, '', self.gridView)

			menu.sig_setGrouping.connect(self.gridView.setGrouping)
			#menu.setTaskGrouping.connect(self.gridView.setTaskGrouping)
			#menu.sortTaskColumn.connect(self.gridView.sortTaskColumn)
			menu.sig_setGroupingOff.connect(self.gridView.setGroupingOff)
			menu.sig_expandGroups.connect(self.gridView.expandGroups)
			menu.sig_collapseGroups.connect(self.gridView.collapseGroups)

			button_grouping.setMenu(menu)

		if thumbSlider:
			if self.views.currentViewType != 'kuk_boxView':
				thumbSlider.hide()
			thumbSlider.valueChanged.connect(self.boxView.setThumbSize)



	def __settings():pass


	def _qsettings(self):
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup('views:'+self._name)
		return settings


	def getSettings(self):
		tm = time.time()
		qsettings = self._qsettings()
		settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())

		# set defaults if first load
		settings['columnsHidden'] = settings.get('columnsHidden', [])
		settings['columnsVisible'] = settings.get('columnsVisible', [])
		settings['columnsWidth'] = settings.get('columnsWidth', {})

		print 'Read settings in %s seconds' % round(time.time()-tm, 3)
		return settings


	def settingsApply(self, *x): # not sure if and when this is used
		self.__debug('')

		self.COLUMNS.setColumnsVisibility(self.settings['columnsHidden'],
		                                  self.settings['columnsVisible'])
		self.gridView._columnHideHack()

		self.COLUMNS.setColumnsWidth(self.settings['columnsWidth'])
		self.gridView.setColumnWidths()


	def settingsSave(self): # move to qtlib_window
		self.__debug('write settings to views:'+self._name)
		tm = time.time()

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if thats the case,
			# so as not to write the current setting over again.
			self.__debug('Cancel settingsSave')
			return

		qsettings = self._qsettings()

		if HEADER_STATE:
			settings.setValue('headerState', self.gridView.header().saveState())
			settings.endGroup()
		else:
			columnsWidth_current = dict((k,v) for k,v in self.gridView.getColumnWidths().items() if v>0)
			columnsWidth_saved = self.settings.get('columnsWidth', {})
			columnsWidth_saved.update(columnsWidth_current)

			qsettings.setValue('currentView',    self.viewManager.currentViewType),
			qsettings.setValue('columnsWidth',   columnsWidth_saved)
			qsettings.setValue('columnsHidden',  [c['name'] for c in self.COLUMNS.getHidden()])
			qsettings.setValue('columnsVisible', [c['name'] for c in self.COLUMNS.getVisible()])
			qsettings.setValue('columnOrder',    [c['name'] for c in self.gridView.getColumnOrder()])
			qsettings.setValue('sort',           self.MODEL.modelSortConfig)
			#'sortTasks': self.MODEL.modelSortTaskBy,
			#'group': self.MODEL.modelGroupBy
			#}
			#print 'CONTROLLER SETTINGS:',settings
			#qsettings.setValue('config', str(settings))
			qsettings.endGroup()

		print 'Saved settings in %s seconds' % round(time.time()-tm, 3)


	def settingsRestore(self): # move to qtlib_window
		'''Triggered by menus.MenuView.restoreDefaults'''
		self.__debug('')
		print 'settings keys:', map(str, self._qsettings().allKeys())
		self._qsettings().clear()
		self._RESTORED_DEFAULTS = True
		# decrepated stuff from here

		QtGui.QMessageBox.information(self.views.centralwidget,
				                'Restored grid defaults',
				                'Restart qShot to see changes',
				                QtGui.QMessageBox.Ok)

	def getSort(self):
		if hasattr(self, 'MODEL'):
			return self.MODEL.modelSortConfig
		if self.args['sortBy']:
			return {'name': self.args['sortBy'],
			        'num': self.COLUMNS.get(self.args['sortBy']),
			        'direction':Qt.AscendingOrder}
		elif self.settings.get('sort'):
			return self.settings['sort']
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


	def getGrouping(self):
		return ''
		if self.args['groupBy']:
			return self.args['groupBy']
		elif self.settings['group']:
			return self.settings['group']

