import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.loggers as loggers
import entity_grid_load

_LOGNAME = loggers.get_logname(__file__)
if qshot.QGRID1:
	import qshot.qgrid.controller as qgrid_controller
else:
	import qshot.qgrid2.controller as qgrid_controller

C = qshot.constants

class PageGrid(qgrid_controller.Controller):
	# Class inherits from qgrid_controller.Controller, which serves NO purpose
	# at the moment. Just considering whether to combine the two
	__debug = loggers.register_logger(_LOGNAME+'.PageGrid').debug
	__info = loggers.register_logger(_LOGNAME+'.PageGrid').info
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

	def __init__(self, APPX, DADDY,
	             page_type = '',
	             project = None,
	             projectname = '',
	             parent_widget = None,
	             modules = None,
	             gridConfig = None,
	             subtabNameHack = None,
	             columnConfig = None,
	             objectName2018  = None,
	             **swallow):
		import qshot.api
		assert isinstance(page_type, basestring)
		assert isinstance(projectname, basestring)
		assert isinstance(parent_widget, QtGui.QWidget)
		assert gridConfig is None or isinstance(gridConfig, dict)
		assert modules is None or isinstance(modules, dict)

		import qshot.core.application
		assert isinstance(APPX, qshot.core.application.Application)
		##assert isinstance(project, dict) or 'CachedEntity' in str(project)

		self.appx = qshot.core.connect_to_app2(self, APPX, 'PageGrid')
		assert self in self.appx.registry.connected_widgets['PageGrid']

		self._DADDY = DADDY # never accessed?

		# The methods in GridInject really belong to the main PageGrid class, but we
		# keep them in a separate class for the time being
		self.gridUpdater = GridInject(self)
		self._pageGui = DADDY
		if hasattr(DADDY, 'DADDY'):
			self._parentPage = DADDY.DADDY
		else:
			self._parentPage = 'UUUUUNKNOOOOOOOOOOWN'
		self.gridConfig = gridConfig
		self.page_type = page_type
		self.projectname = project
		self.projectname = projectname
		self._parent_widget = parent_widget
		self.modules = modules or {}
		self.ENTITY_LIST2 = []
		self.RECEIVED = []
		self._selected_rows = []
		self._subtabNameHack = subtabNameHack

		self.LOADER = entity_grid_load.GridLoader(self, self.appx, project)
		self.LOADER.parent = self
		self.LOADER.pageType = self.page_type
		self.LOADER.projectname = self.projectname
		self.LOADER._current_filters = qshot.NO_VALUE
		self.LOADER.DADDY = DADDY

##	def _buildGrid(self, columnConfig=None):
##		tm = time.time()
##		self.__debug('Start adding Qgrid to %s' % getattr(self._DADDY, '_NAME', str(self._DADDY)))

		if not columnConfig:
			if 'columns' in self.modules and callable(self.modules['columns']):
				columnClass = self.modules['columns']
			else:
				module = qshot._get_page_module(self.page_type, self.projectname,
					                            'columns', modules=self.modules)
				columnClass = module.ColumnConfig
			# this shit, man - classes is passing the module, not the class. Need to refactor
			columnConfig = columnClass(projectname=self.projectname,
			                           gridConfig = self.gridConfig)
			#parentName = getattr(self._DADDY, '_NAME', str(self._DADDY))

		qgrid_controller.Controller.__init__(self, # super
		                                     APPX = self.appx,
		                                     parent = self._parent_widget,
		                                     classes = self.modules,
		                                     columnConfig = columnConfig.columns,
		                        			 columnConfigVersion = getattr(columnConfig, 'COLUMNCONFIG_VERSION', None),
		                                     #subtabNameHack = self._subtabNameHack,
		                                     objectName2018 = objectName2018,
		                                     **self.gridConfig)
		self.CONTROLLER = self
		self.CONTROLLER.signal_modelDataEdited.connect(lambda x: self._onDataChanged(**x))
		self._views = self.CONTROLLER.viewManager
		self.select_rows_by_id = self.CONTROLLER.viewManager.selectRowsById
##		for x in dir(self.CONTROLLER):
##			if not x.startswith('__'):
##				if hasattr(self, x):
##					print x

##	@property
##	def gridSourceData(self):
##		"""Deprecate - only used once"""
##		id_grid = id(self.ENTITY_LIST2)
##		id_page = id(self.DADDY.ENTITY_LIST2)
##		id_cont = id(self.CONTROLLER.DATA.sourceData)
##		if not id_grid == id_page and id_page is id_cont:
##			print 'sourcedata mismatch'
##		return self.ENTITY_LIST2


	# big bug: This query is goddamn slow if the sequences have no tasks! 2014-05-02
	def __save(): pass

	def _onDataChanged(self, column, rows, value, caller='', highlight=False, hello=''):
		"""
		Usually signalled by Controller.signal_modelDataEdited - as well as Page
		'save_multiple', 'save_multiple_sep2014', 'save_multiple_jan2017'.
		This calls APP.set_column_value(), then passes the result on to updateChangedColumn().
		"""
		if CONFIG.debugging.grid_save_refactor:
			import entity_grid_save_refactor as save
			return save.GRID_onDataChanged(self, column, rows, value,
			                               caller, highlight, hello)

		if caller not in ('Model.setData', 'save_multiple_jan2017',
		                  '_command_delegator>save_multiple_sep2014'):
			raise qshot.FUCK_THIS_SHIT("_onDataChanged caller='%s'" % caller)
		assert isinstance(column, basestring),  TypeError("'column' must be string")
		assert isinstance(rows, (list, tuple)), TypeError("'rows' must be list")
		assert isinstance(caller, basestring),  TypeError("'caller' must be string")
		assert isinstance(highlight, (bool, type(None))),       TypeError("'highlight' must be bool")
		assert isinstance(value, (basestring,int,float,bool)), TypeError("value")

		self.appx.window.setCursor(Qt.BusyCursor)

		if rows[0]['entity_type'] == 'Take'\
	       and (column=='status'\
	            or isinstance(column, dict) and column.get('code')=='status'):
			#228b status
			import qshot.programs.dragon.commands as take_commands
			changed = False
			for row in rows:
				changed_shot, changed_status = \
			        take_commands.set_take_status(row, value, widget=self.view2())
				if changed_shot or changed_status:
					changed = True
			if not changed:
				return

		# fix later:
		# Always call App.validator when setting values, although its only used on Asset.code now.
		##if not not all([self.appx.gui.validate(self.page_type, column, value, rows):
		##	# Just reload whole grid, so updated value is removed.
		##	# Of course this should be done in a  better way
		##	self.reload()
		##	return

		# Look for valdator method on the ColumnConfig. It might be better if App
		# handles that, but deal with later. Just want it to work RIGHT NOW.
		# Actuallly, there should be one place for both app/gui and model validators
		colConfig = self.CONTROLLER.columns().get(column)
		if colConfig and hasattr(colConfig, 'validate'):
			if len(rows) != 1:
				raise qshot.FUCK_THIS_SHIT('sdlsdoojdojsd')
			success, value, message = colConfig.validate(value, rows[0])
			if not success:
				self.appx.gui.show_error(message)
				self.LOADER.reload17(caller='validation failed')
				return
		result = self.appx.set_column_value(entity_type = rows[0]['entity_type'],
		                                    ids = [d['id'] for d in rows],
		                                    key = column,
		                                    value = value,
		                                    return_type='dict')

		# Move this to app: Returning only the changed columns AS WELL AS any
		# other affected columns - eg frames/seconds when changing cut_in/out
		changed = []
		for x in result:
			changed.append({'entity_type': x['entity_type'], 'id': x['id'],
			                column: x[column]})

		# Update the source data and delete any cached attributes on each row.
		# Todo: highligh cells
		self.gridUpdater.updateChangedColumn(changed, highlight=len(changed)>1)

		self.appx.window.setCursor(Qt.ArrowCursor)
		#self._emit_layoutChanged()


	def __qgrid(): pass

	def _emit_layoutChanged(self):
		self.__debug('')
		self.CONTROLLER.model().layoutChanged.emit()


	def views(self):
		return self.CONTROLLER.views
	def view(self):
		return self.CONTROLLER.VIEW
	def data(self):
		return self.CONTROLLER.DATA
	def model(self):
		return self.CONTROLLER.MODEL
	def columns(self):
		return self.CONTROLLER.COLUMNS

	def view2(self):
		return self.CONTROLLER.views.currentView

	#def select_rows_by_id(self, ids,
	#                      emit_selection_changed=False,
	#                      highlight=0, highlightColor=None):
	#	self.CONTROLLER.viewManager.selectRowsById(ids,
	#	                                           emit_selection_changed=emit_selection_changed,
	#	                                           highlight=highlight,
	#	                                           highlightColor=highlightColor)

	def scrollToById(self, ids):
		if isinstance(ids, (int, long)):
			ids = [ids]
		scrollToIndex = None
		# todo: try to do this on first AND last row
		# todo: Have a Controller.ensureVisible() method
		for index in self.view2().getIndexes(): # index = self.view2().getIndexes()[0]
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			id = item.getRowCellValue('id') # deprecated method, fix later
			if id==ids[0]:
				scrollToIndex = index
				break
		if scrollToIndex:
			self.view2().scrollTo(scrollToIndex, QtGui.QAbstractItemView.EnsureVisible)


	def __misc(): pass

	def _debug_info(self):
		errlog = {'ERRLOG:current_filters': self._current_filters,
		          'ERRLOG:entitylist': [x.get('ID') for x in self.ENTITY_LIST2],
		          'ERRLOG:selected': [x.treeItemx.get('id')['value']\
		                              for x in self.view2().getSelected()\
		                              if not x.treeItemx.isGroupingRow],
		          'ERRLOG:daddy': self.DADDY._debug_info(detailed=False),
		          'ERRLOG:view': self.view2()}
		return errlog


	# -*- coding: utf-8-*-

import time
import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.loggers import get_logname, register_logger
import qshot.config as CONFIG

import qshot.qgrid2.data as qgrid_data


class GridInject(object):
	__log = register_logger(get_logname(__file__)+'.GridInject')
	def __init__(self, grid):
		self.GRID = grid

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		"""
		[({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'code', u'CODE'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'agency', u'AGENCY'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'client', u'PRODUCT'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'name', u'NAME')]
		"""
		self.__log.debug('INJECT_PROJECT_CHANGES_LALALA; %i rows' % len(changed))
		entities_by_id = dict((int(e['id']),e) for e in self.GRID.ENTITY_LIST2)
		rows_by_id     = dict((int(e.rowGetCellValue__just_sooo_deprecated_man('id')),e) for e in self.GRID.data())

		for ID, key, value in changed:
			data = entities_by_id[ID['id']]
			data[key] = value
			if key=='path_thumbnail':
				key = 'thumbnail'
			row  = rows_by_id[int(ID['id'])]
			cell = row.rowGet(key)
			if cell:
				cell.cellInject(value, self.GRID.model(), False, False)



	# notebranch
	def injectRows(self, rows):
		"""Updates whole rows."""
		# todo:  When a row isnt found in loaded data, it is added
		# Stupid ugliness needed to inject on already existing rows
		# Theres probably a better way, but let's wait until Qshot 3.0
		if not isinstance(rows, list):
			rows = [rows]
		existing_rows = dict((int(ent['id']['value']), ent) for ent in self.GRID.data())
		update_rows = []
		new_rows = []

		# Find already existing rows
		for row in rows:
			if row['id'] in existing_rows:
				update_rows.append(row)
			else:
				new_rows.append(row)

		update_columns = dict((k,{}) for k in rows[0].keys())
		for row in update_rows:
			for k, v in row.items():
				update_columns[k][row['id']] = v

		for k, values in update_columns.items():
			self.injectColumn2017(k, values, 'GridInject.injectRows')

	def insertGridRows(self, rows, scrollTo=True, highlight=0, selectRows=True):#, selectRows=False, highlight=0):
		# This really belongs to Controller, but various issues with grid having to
		# have loaded first and so on
		# Only used by ConfigPage, ProjectPage at this point
		self.__log.debug('')

		if not isinstance(rows, (list,tuple)):
			raise TypeError('39238: Expected list')

		if not all([type(x) is type(rows[0]) for x in rows]):
			raise TypeError('Elements of rows have different types')

		if any([isinstance(x, dict) for x in rows]):
			if qshot.QGRID_ENTITY:
				# by default, row data is just list of dicts. But we support
				# EntityList as well
				import qshot.api.entitylist as entitylist # lazy import
				rows = [entitylist.dict_to_entity(x['entity_type'], x) for x in rows]

		ids = [x['id'] for x in rows]
		if selectRows is True:
			selectRows = ids
		self.GRID.LOADER.fillGrid(rows, inject=True, caller='PageGrid.insertGridRows',
		                          emit_selection_changed=True, highlight=highlight,
		                          selectRows=selectRows)

		if scrollTo:
			self.GRID.scrollToById(ids[0])

		self.GRID._emit_layoutChanged()


	# TODO: Shouldnt need to eager load task cells when new tasks have been created
	def _injectTasksAfterSave(self, saved_tasks, step, key, value):
		"""Updates task summary cells (in Asset, Sequence, Shot pages)
		after saving tasks.

		:param list saved_tasks: list of ``TaskEnity`` objects. Tasks are saved by
		``api_task.create_or_update()``, which returns ``TaskEntity`` objects for
		all tasks being updated, including those that have the same value already.

		:param str step: The step decides which task column we will inject into.

		:param str key: Usually *status* or *username*

		:param mixed value: The value for given ``key``. All corresponding\
		cells/tasks will be set to this.

		""" # todo: Merge w inset_column
		self.__log.debug('_injectTasksAfterSave; %s %s %s (%s)' % (step, key, value, len(saved_tasks)))
		if any([isinstance(t, dict) for t in saved_tasks]):
			raise TypeError('Expected TaskEntity')

		if self.GRID.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		# Make dict TaskEnity's, keyed by id
		saved_tasks = dict((t['id'], t) for t in saved_tasks)

		# ----------------------------------------------------------------------
		import datetime as dt
		def update_existing_tasks():
			log_inject = True
			for e in self.GRID.ENTITY_LIST2:
				entity_tasks = e[C._+'tasks'] or []
				# update the tasks that already exist on entity
				for t in entity_tasks:
					if t['id'] in saved_tasks:
						# Overwrite the value on the task we already have with
						# the value from the saved task.
						# FIXME: Why arent't we just replacing the task? Maybe that's
						#        just a leftover from when we were using entities,
						#        not dicts. Can't remember
						if key=='artist':
							self.__log.nag('Replace username on task')
							t['usernames'] = saved_tasks[t['id']]['usernames']
						else:
							self.__log.nag('Replace %s on task' % key)
							t[key] = value
						row = self.GRID.data().find_one('id', e['id'])

						if 'task:'+step in row._cachedAttributes:
							# Delete the previously cached data for this task
							row._cachedAttributes.pop('task:'+step)

						# Delete the task from dict of `saved_tasks`, so that only new ones
						# will remain when we pass `saved_tasks` to `inject_new_tasks()`
						del saved_tasks[t['id']]
						log_inject = False

		# ----------------------------------------------------------------------

		def inject_new_tasks():
			log_inject = True

			tasks_by_entity = {}
			entities_by_id = dict((x['id'],x) for x in self.GRID.ENTITY_LIST2)
			for t in saved_tasks.values():
				# saved_tasks entries are complete TaskEntity instances,
				# not just the reader data
				# todo: treat same way as tasks fetched by reader
				link_column = t['link_type'].lower()+'_id'
				parent_id = t[link_column]
				tasks_by_entity.setdefault(parent_id, [])
				##tasks_by_entity[parent_id].append({'task': t,
				##                                   'entity': entities_by_id[parent_id]})
				tasks_by_entity[parent_id].append(t)

			log_inject = True
			for parent_id, tasks in tasks_by_entity.items():
				parent = entities_by_id[parent_id]
				if parent:
					#if '_tasks' in parent:
					parent_tasks = dict((t['id'],t) for t in parent.get('_tasks',[]))
					for t in tasks:
						#parent_tasks[t['id']] = t
						#parent['_tasks'] = parent_tasks
						#else:
						#parent['_tasks'] = tasks
						row = self.GRID.data().find_one('id', parent['id'])
						assert id(row._rowSourceData) == id(entities_by_id[parent_id])
						if 'task:'+step in row._cachedAttributes:
							row._cachedAttributes.pop('task:'+step)
##						cell = row.rowGet-Cell('task:'+step, eager=True)
##						cell.cellInject(t, self.GRID.model(),
##							            highlight=len(saved_tasks)>1,
##							            log_inject=log_inject)
##						log_inject = False
####						#parent_tasks = dict((t['id'],t) for t in parent['_tasks'])
####						#pare
##
####			for t in saved_tasks.values():
####				primary_key = t['link_type'].lower()+'_id'
####				entity = [e for e in self.GRID.ENTITY_LIST2 if e['id'] == t[primary_key]]
####				if entity:
####					entity[0]['tasks'].append(t)
####					row = self.GRID.data().find_one('id', entity[0]['id'])
####
####					# Get cells eagerly - which shouldnt be necessary, but
####					# too much hassle otherwise
####					cell = row.rowGet-Cell('task:'+step, eager=True)
####					cell.cellInject(t, self.GRID.model(), highlight=highlight,
####					                log_inject=log_inject)
####					log_inject = False

		update_existing_tasks()
		inject_new_tasks()

		# hakke hack - also update date column - don't remember why
		if key.startswith('str'):
			self.GRID.gridUpdater.inject_update_records('datetime'+key[-1], saved_tasks)


##	def __inject_update_records(self, colname, records, update_others=True, highlight=False):
##		"""
##		Applies updated data from list of records to corresponding rows.
##		Records that aren't already displayed are ignored.
##
##		Used by
##		  save_multiple_sep2014
##		  right click solan shot menus
##		  inject_task
##		"""
##		# TODO: Merge entity_grid._onDataChanged / entity_grid.inject_update_records
##		# TODO: Move to Controller
##		self.__log.debug('inject_update_records: %s %s' % (colname, len(records)))
##		sourceData = self.GRID.CONTROLLER.sourceData()
##		if self.GRID.ENTITY_LIST2 and self.GRID.ENTITY_LIST2 is not sourceData:
##			_debug = self.GRID.ENTITY_LIST2, sourceData
##			raise RuntimeError('WARNING 8751: Controller data mismatch', dev=True)
##			self.__log.warn('8751: Controller data mismatch')
##
##		log_inject = True
##		for record in records:
##			if isinstance(sourceData, list):
##				entity = [e for e in sourceData if e['id']==record['id']][0]
##			else:
##				# 2.4 refactor - sourceData is QueryResult
##				entity = [e for e in sourceData._raw if e['id']==record['id']][0]
##
##			# find row with matching id. In pivotGrid, this may actually be multiple rows
##			rows = self.GRID.data().find('id', record['id'])
##			for row in rows:
##				# Inject the actual cell that was changed
##				entity[colname] = record[colname]
##				cell = row.rowGet(colname)
##				if cell:
##					cell.cellInject(record[colname], self.GRID.model(),
##					                highlight, log_inject)
##					log_inject = False
##
##				if update_others:
##					# Look for any other cells that may have changed and update those.
##					# This may happen if the record has changed in the database since
##					# it was loaded in current grid, or with auto calculated fields (eg
##					# cut_in/out>cut_length)
##					# Note that we're only highlighting the cell that was explictely
##					# altered; not those that may be updated automatically.
##					if colname=='sec_per_day':
##						if row.get('anim_days'):
##							row.get('anim_days').clear()
##
##					for c in self.GRID.columns().getColumnNames():
##						if c in entity and c in record\
##						   and entity[c] != record[c]:
##							cell = row.rowGet(c)
##							if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
##								continue
##							cell.cellInject(record[c], self.GRID.model(), highlight, log_inject)
##							entity[c] = record[c]
##
##		if not highlight: # 2.6.5
##			self.GRID.model().layoutChanged.emit()


	def updateChangedColumn(self, updatedEntities, highlight=False):
		"""
		Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		[{'entity_type': 'Shot', 'id': 28272, 'title': u'titties'},
		 {'entity_type': 'Shot', 'id': 28277, 'title': u'titties'}]
		 """
		#self.__log.debug('inject_update_records: %s %s' % (colname, len(entities)))
		sourceData = self.GRID.CONTROLLER.sourceData()
		if self.GRID.ENTITY_LIST2 is not sourceData:
			raise RuntimeError('Controller data mismatch')

		log_inject = True
		for entry in updatedEntities:
			entity = [e for e in sourceData if e['id']==entry['id']][0]

			# doc here
			for colName, value in entry.items():
				if colName not in ('id','entity_type'):
					entity[colName] = value

			# find grid row with matching id. In pivotGrid, this may
			# actually be multiple rows
			gridRows = self.GRID.data().find('id', entity['id'])

			for row in gridRows:
				for k,v in entry.items():
					if k in row._cachedAttributes:
						row._cachedAttributes.pop(k)
##				if update_others:
##					# Look for any other cells that may have changed and update those.
##					# This may happen if the record has changed in the database since
##					# it was loaded in current grid, or with auto calculated fields (eg
##					# cut_in/out>cut_length)
##					# Note that we're only highlighting the cell that was explictely
##					# altered; not those that may be updated automatically.
##					if colname=='sec_per_day':
##						if row.get('anim_days'):
##							row.get('anim_days').clear()
##
##					for c in self.GRID.columns().getColumnNames():
##						if c in entity and c in record\
##						   and entity[c] != record[c]:
##							cell = row.rowGet(c)
##							if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
##								continue
##							cell.cellInject(record[c], self.GRID.model(), highlight, log_inject)
##							entity[c] = record[c]


		if not highlight: # 2.6.5
			self.GRID.model().layoutChanged.emit()


	def injectColumn2017(self, key, new_data, caller, highlight=NotImplemented):#, load_id=None, highlight=False):
		"""
		Applies updated data on cells in one specific column, for example
		task or version columns in shotlist.

		``key`` is name of column to be updated. ``data`` is dict ordered by
		entity id,  with values to inject.
		For example: ``key = 'shot_count';  data = {5087: 4, 5089: 0, 5106: 10}``

		key = 'version_latest'
		data = {25773: <VersionEntity q001.0_s001.0_comp_v002 (odd/46021)>,
                25774: <VersionEntity q001.0_s002.0_comp_v002 (odd/46024)>,
				25776: <VersionEntity q001.0_s004.0_comp_v003 (odd/46279)>,
				25905: <VersionEntity q001.0_s001.5_comp_v001 (odd/45953)>,
				26293: <VersionEntity q001.0_s005.0_comp_v001 (odd/47069)>}

		key = 'assets'
		data = {28277: [{'code': 'Ludvig', 'entity_type': 'Asset', 'hello': 'w30ejke309', 'id': 6557L, 'shortname': 'L','type': 'Char'},
		                 {'code': 'House Ext.', 'entity_type': 'Asset', ...

		key = 'Lu'
		data = {28272: False, 28277: False}
		"""
		# Debug: make it possible to set breakpoint on all types of calls to this method
		if caller == 'GridInject.injectRows':
			caller
		if caller == 'GridLoader._loadTasks':
			caller
		elif caller == 'GridLoader._loadVersions>version':
			caller
		elif caller == 'GridLoader._loadVersions>thumbnail':
			caller
		elif caller == 'GridLoader._injectShotCount_callback':
			caller
		elif caller == 'NotePage._onNoteOpenClose':
			caller
		elif caller == 'ChangePathsAction.apply':
			caller
		elif caller == 'titseditor.clear':
			caller
		elif caller == 'showScheduleWindow.shotUpdated':
			caller
		elif caller == 'GridLoader.injectAssets_callback':
			caller
		elif caller == 'reader.load_takes':
			caller
		elif caller == 'set_task_value':
			caller
		else:
			raise qshot.FUCK_THIS_SHIT('injectColumn2017: %s' % caller)

		DATA = {}

		loaded_rows = dict((x['id'],x) for x in self.GRID.ENTITY_LIST2)

		for row in self.GRID.CONTROLLER.DATA.rows:
			if row._cachedAttributes:
				# If any of the columns being injected are already stored as
				# cached attributes (on task columns, for example), remove them
				# so that they are set again with the new data
				cache = row._cachedAttributes
				if key=='tasks':
					[cache.pop(k) for k in cache.keys() if k.startswith('task:')]
				else:
					cache.pop(key, None) # 'assets' or '_assets'?

		for id, inject_data in new_data.items():
			rowdata = loaded_rows.get(id)

			if not rowdata:
				# The row we're supposed to inject can't be found.
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				##warnings.warn(u"Nothing to inject for '%s' on %s %s/%s"
				##              % (key, rowdata['entity_type'], rowdata['id'], rowdata['code']))
				continue

			# Stupid: We should have some way of knowing how the data should be
			# injected - probably set that in the grid's column config.

			if key=='tasks':
				# 2.6.8:
				# for name in ['task:'+step, 'task:%s.status_changed'%step,
				# 'task:%s.status_changed_by'%step]:
				#for entry in inject_data:
				if qshot.QGRID_ENTITY:
					rowdata.set_relationship_attr(key, inject_data, use_list=False)
				else:
					rowdata[qshot.RELX+key] = inject_data

			elif key=='assets':
				# Cheap hack. We used to have separate html colors for this
				# but that has to wait
				inject_data = '#'.join([x['code'] for x in inject_data])
				if qshot.QGRID_ENTITY:
					rowdata.set_relationship_attr(key, inject_data, use_list=False)
				else:
					rowdata[qshot.RELX+key] = inject_data
				continue

			else:
				rowdata[key] = inject_data

		# Not implemented: various stuff from 2.6.6 for ipdating seconday grid
		##detailsTabGrid = None
		##if hasattr(self.GRID._pageGui, 'tab_details') \
		##   and hasattr(self.GRID._pageGui.tab_details, 'GRID'):
		##	# goddamn cheap bugfix for loading thumbnails in secondary grid
		##	grids.append(self.GRID._pageGui.tab_details.GRID)
		##	detailsTabGrid = grids[-1]
		##...
		### goddamn cheap bugfix for loading thumbnails in secondary grid
		##detailsTabGrid.setThumbnail(None)


	def _emit_layoutChanged(self):
		self.GRID.__debug('')
		self.GRID.CONTROLLER.model().layoutChanged.emit()


	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}

