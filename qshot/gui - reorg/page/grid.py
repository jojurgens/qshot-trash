import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
if qshot.QGRID1:
	import qshot.qgrid.controller as qgrid_controller
else:
	import qshot.qgrid2.controller as qgrid_controller
import entity_grid_load

# in herits from qgrid_controller.Controller, which serves NO purpose at the
# moment. Just considering whether to combine the two
class PageGrid(qgrid_controller.Controller):
	__debug = loggers.register_logger(_LOGNAME+'.PageGrid').debug
	__info = loggers.register_logger(_LOGNAME+'.PageGrid').info
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

	def __init__(self, APPX, DADDY,
	             page_type = '',
	             project = None,
	             projectname = '',
	             name = '',
	             parent_widget = None,
	             modules = None,
	             gridConfig = None,
	             subtabNameHack = None,
	             columnConfig = None):
		import qshot.api
		assert isinstance(page_type, basestring)
		assert isinstance(projectname, basestring)
		assert isinstance(name, basestring)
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
		self._name = name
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
			parentName = getattr(self._DADDY, '_NAME', str(self._DADDY))

		super(PageGrid, self).__init__(
		    #self.CONTROLLER = qgrid_controller.Controller(
		    name = '%s/%s' % (self._name, self.projectname),
		    APPX = self.appx,
		    parent = self._parent_widget,
		    classes = self.modules,
		    columnConfig = columnConfig.columns,
		    #subtabNameHack = self._subtabNameHack,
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

	def _onDataChanged(self, column, rows, value, caller='', highlight=False):
		"""
		Usually signalled by Controller.signal_modelDataEdited - as well as Page
		'save_multiple', 'save_multiple_sep2014', 'save_multiple_jan2017'.
		This calls APP.set_value(), then passes the result on to updateChangedColumn().
		"""
		if caller not in ('Model.setData',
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
		result = self.appx.set_value(entity_type = rows[0]['entity_type'],
		                            ids = [d['id'] for d in rows],
		                            key = column,
		                            value = value)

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
			id = item.getRowCellValue('id')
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
		rows_by_id     = dict((int(e.rowGetCellValue('id')),e) for e in self.GRID.data())

		for ID, key, value in changed:
			data = entities_by_id[ID['id']]
			data[key] = value
			if key=='path_thumbnail':
				key = 'thumbnail'
			row  = rows_by_id[int(ID['id'])]
			cell = row.rowGet(key)
			if cell:
				cell.cellInject(value, self.GRID.model(), False, False)


	def insertGridRows(self, rows, scrollTo=True, highlight=0, selectRows=True):#, selectRows=False, highlight=0):
		# This really belongs to Controller, but various issues with grid having to
		# have loaded first and so on
		# Only used by ConfigPage, ProjectPage at this point
		import qshot.api.entitylist as entitylist # lazy import
		self.__log.debug('')

		#import copy
		#rows = copy.deepcopy(rows) # seriously? NO, NIGGAH

		if not isinstance(rows, (list,tuple)):
			raise TypeError('39238: Expected list')

		if not all([type(x) is type(rows[0]) for x in rows]):
			raise TypeError('Elements of rows have different types')

		if any([isinstance(x, dict) for x in rows]):
			# hmmm... not sure at all here we should cast to Entity, but do it here for now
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
				entity_tasks = e['tasks']
				if e['tasks']!='deferred_load':
					raise Exception('not deferred_load')
				#if entity_tasks!='deferred_load':
				#	print "entity.tasks=='deferred_load'" # breakpoint 2016-06-15
				entity_tasks = e.get('_tasks')
				if entity_tasks:
					# update the tasks that already exist on entity
					for t in entity_tasks:
						if t['id'] in saved_tasks:
							if key=='artist':
								t['usernames'] = saved_tasks[t['id']]['usernames']
							else:
								t[key] = value
							row = self.GRID.data().find_one('id', e['id'])
							if 'task:'+step in row._cachedAttributes: # id(row.rowGet-Cell('task:'+step))
								old_entry_debug = row._cachedAttributes.pop('task:'+step)

							cell = row.rowGetCell_DEPRECATED('task:'+step)
							assert id(e) == id(row._rowSourceData) \
							       == id(cell._rowSourceData) == id(cell._row_sourcedata)

##							# deprecating cell:
##							if cell:
##								#raise RuntimeError('this was supposed to be deprecated')
##								if cell.__class__.__name__ == 'PlaceHolderCell': # fastgrid
##									raise TypeError('PlaceHolderCell')
##
##								# Inject the updated task into grid, and highlight if
##								# more than one is being updated
##								cell.cellInject(t, self.GRID.model(),
##									            highlight=len(saved_tasks)>1,
##									            log_inject=log_inject)
							del(saved_tasks[t['id']])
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
						if 'task:'+step in row._cachedAttributes: # id(row.rowGet-Cell('task:'+step))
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


	def __inject_update_records(self, colname, records, update_others=True, highlight=False):
		"""
		Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		Used by
		  save_multiple_sep2014
		  right click solan shot menus
		  inject_task
		"""
		# TODO: Merge entity_grid._onDataChanged / entity_grid.inject_update_records
		# TODO: Move to Controller
		self.__log.debug('inject_update_records: %s %s' % (colname, len(records)))
		sourceData = self.GRID.CONTROLLER.sourceData()
		if self.GRID.ENTITY_LIST2 and self.GRID.ENTITY_LIST2 is not sourceData:
			_debug = self.GRID.ENTITY_LIST2, sourceData
			raise RuntimeError('WARNING 8751: Controller data mismatch', dev=True)
			self.__log.warn('8751: Controller data mismatch')

		log_inject = True
		for record in records:
			if isinstance(sourceData, list):
				entity = [e for e in sourceData if e['id']==record['id']][0]
			else:
				# 2.4 refactor - sourceData is QueryResult
				entity = [e for e in sourceData._raw if e['id']==record['id']][0]

			# find row with matching id. In pivotGrid, this may actually be multiple rows
			rows = self.GRID.data().find('id', record['id'])
			for row in rows:
				# Inject the actual cell that was changed
				entity[colname] = record[colname]
				cell = row.rowGet(colname)
				if cell:
					cell.cellInject(record[colname], self.GRID.model(),
					                highlight, log_inject)
					log_inject = False

				if update_others:
					# Look for any other cells that may have changed and update those.
					# This may happen if the record has changed in the database since
					# it was loaded in current grid, or with auto calculated fields (eg
					# cut_in/out>cut_length)
					# Note that we're only highlighting the cell that was explictely
					# altered; not those that may be updated automatically.
					if colname=='sec_per_day':
						if row.get('anim_days'):
							row.get('anim_days').clear()

					for c in self.GRID.columns().getColumnNames():
						if c in entity and c in record\
						   and entity[c] != record[c]:
							cell = row.rowGet(c)
							if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
								continue
							cell.cellInject(record[c], self.GRID.model(), highlight, log_inject)
							entity[c] = record[c]

		if not highlight: # 2.6.5
			self.GRID.model().layoutChanged.emit()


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

			# Stupid: We should have som way of knowing how the data should be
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


import time
import pprint
import warnings

import qshot
import qshot.application
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.lib.helpers as h
from _qshot_bootstrap import SPLASHSCREEN

import qshot.loggers as loggers
import qshot._timing as _timing
_LOGNAME = loggers.get_logname(__file__)

if _timing.OPTIONS['time_entity_grid_load']:
	_TIMING = True
	_PRINT_TIMING = _timing.OPTIONS['print_entity_grid_load']
	_TIMING = _timing._EntityPage_load_TM
	PRTIME = _timing.print_timing
else:
	_TIMING = None
	_PRINT_TIMING = False
	del(_timing)

SEPARATE_THUMBNAIL_LOAD = True
SEPARATE_THUMBNAIL_DEBUG = False

class GridLoader(object):
	"""Handles all communication between grid and api"""
	_log = loggers.register_logger(_LOGNAME+'.LoadGrid')
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

	def __init__(self, grid, APPX, project):
		self.parent = grid
		import entity_grid
		isinstance(grid, entity_grid.PageGrid)

		self.appx = qshot.core.connect_to_app2(self, APPX, 'GridLoader', False) # make restartable?
		self.project = project
		isinstance(self.appx, qshot.application.QshotApp)

		self.instaBitch = False

	def load17(self,
	           filters = None,
	           clear = False,
	           force = False,
	           maintain_selection = True,
	           clear_subtabs = True,
	           caller = '',
	           select_rows = None,
	           emit_selection_changed = False,
	           load_secret = '',
	           limit = None,
	           loadObject=None, **kwargs):
		self._loadlog("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		#print("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'PageGrid.load >' # deprecate
		if SPLASHSCREEN.VISIBLE:
			SPLASHSCREEN.showMessage('Loading data', True)

		# get filters ----------------------------------------------------------
		if filters in (None, qshot.NO_VALUE, qshot.NULL):
			filters = {}
			if self.DADDY.isSubTab() and self.DADDY.page_type=='Take':
				# PageGrid reload BUG: `_current_filters` may not be set on page if it's a subtab.
				# It is also set on GridLoader. This caused Take subtab to load ALL takes ever created!
				raise Exception('Take subtab filter hack')

		if filters == self._current_filters and not force:
			# todo: make sure we're passing `force` when doing reload from gui
			self._loadlog('filters havent changed- abort load')
			return # breakpoint 2015-05-31
		else:
			self._current_filters = filters

		# Deprecating ugly old stuff -------------------------------------------
		_stupid_load_debug(load_secret, loadObject, kwargs, filters)

		# ======================================================================

		# Save current row selection and clear grid and subtabs
		self._beforeLoad(clear=clear,
		                 maintain_selection = maintain_selection,
		                 clear_subtabs = clear_subtabs,
		                 select_rows = select_rows)
		CONFIG.debug['load_time_total'] = time.time()

		if self.pageType in ('Asset', 'Shot', 'Sequence'): # , 'Sequence'
			if self.pageType in ('Asset', 'Shot')\
			   and (not filters\
			        or (sorted(filters.keys()) == ['text_search', 'uid'] and not filters['text_search'])\
			        or filters.keys() == ['uid']):
				# No filters, so clear grid and subtabs. Sequence page doesnt
				# currently have filters, so only if page is Asset/Shot
				self.DADDY.clear()
				return

			self._loadProgressively(self.pageType, filters,
			                        emit_selection_changed = emit_selection_changed,
			                        caller = caller,
			                        load_secret = load_secret,
			                        loadObject = loadObject)
		else:
			if _TIMING:
				TITS = _TIMING()
			else:
				TITS = None
			entity_list = self.GET_FUCKSHIT(filters,
			                                limit = limit,
			                                loadObject = loadObject,
			                                load_secret = load_secret,
			                                query_name = 'q::GridLoader.load %s' % self.pageType)

			if entity_list == 'FUCK OFF': # take hack
				warnings.warn("breakpoint 2015-07-06 - entity_list2 == 'FUCK OFF'")
				return
			else:
				entity_list2 = extract_entitylist(entity_list)

			if loadObject:
				# This does absolutely nothing - just some aborted refactor atttempt.
				# Leaving it here so I don't forget to get rid of it
				loadObject.grid_got_thing('gridLoader.load',
				                          gridLoader=self, entity_list2=entity_list2)

			_print_timing_9281(self, TITS, entity_list2)

			# Load results in grid
			self.fillGrid(entity_list2,
			              caller='PageGrid.load',
			              emit_selection_changed=emit_selection_changed)

			_print_timing_3145(entity_list2, self, TITS)


	def _loadProgressively(self, entity_type, filters, emit_selection_changed=False,
	                       caller='', loadObject=None, load_secret=''):
		self._log.debug("LOAD PROGRESSIVE")
		if _PRINT_TIMING:
			print("\n_loadProgressively('%s', filters)" % entity_type)
		TITS = _TIMING() if _TIMING else None

		import qshot.reader2 as read # lazy import - but why?

		# delay extracting thumbs if more thumbs than given value (?)
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0
		tm = time.time()
		entity_list_obj = self.GET_FUCKSHIT(filters,
		                                    caller = caller + 'PageGrid._loadProgressively > ',
		                                    load_secret =  load_secret,
		                                    query_name = ('q::GridLoader._loadProgressively %s'\
		                                                  % self.pageType),
		                                    reader_call_balooba = 'loadprog %s ' % entity_type)
		entity_list = extract_entitylist(entity_list_obj)

		_print_timing_3838(entity_list_obj, entity_type, self, entity_list, TITS, tm)

		if not entity_list:
			self.DADDY.clear()
			return
		#-----------------------------------------------------------------------

		# INSTA-LOAD VERSIONS
		# InstaLoad versions number of entities are less than whatever (default 100).
		# If it's more, we'll load the main entity data into the
		# grid first
		if self._instantLoadRelations('Version', entity_list):
			if SEPARATE_THUMBNAIL_LOAD:
				self._loadVersions(strategy='all', entity_list=entity_list, TITS=TITS)
			else:
				self._loadVersionsOLD(instantLoad=True, entity_list=entity_list, TITS=TITS)
			if _TIMING:
				TITS.tm = time.time()

		#-----------------------------------------------------------------------
		if self._instantLoadRelations('Task', entity_list):
			self._loadTasks(instantLoad=True, TITS=TITS, entity_list=entity_list,
			                read=read, entity_type=entity_type)
		else:
			for e in entity_list:
				# reader_new.find_shots() adds tasks = 'deferred_load'
				# This does not happen on assets. Maybe fix some day
				if 'tasks' in e:
					if e['tasks'] != 'deferred_load':
						raise qshot.FUCK_THIS_SHIT('entity has tasks')
					else:
						e['tasks'] = 'deferred_load'

		#-----------------------------------------------------------------------
		# main data loaded - fill grid
		if not _PRINT_TIMING:
			tm = time.time()

		if not self._instantLoadRelations('Version', entity_list):
			# Don't show default shot thumbnails, since it will often be different
			# from the Version thumbnail, so we get annoying 'flashing' in the gui
			for e in entity_list:
				e['_thumbnail'] = ''

		self.fillGrid(entity_list, caller='PageGrid._loadProgressively',
		              emit_selection_changed=emit_selection_changed)
		_print_timing_9134(entity_list, tm)
		self.repaint()

		if _PRINT_TIMING:
			TITS.prnt('bgLoad build', self.pageType,
			          '*build %i rows #6598' % len(entity_list), time_build=True)
			self._loadlog(TITS.message)

		#-----------------------------------------------------------------------
		# Delayed loading versions/tasks
		tm = time.time()
		if entity_type=='Shot' and not self._instantLoadRelations('Version', entity_list):
			if SEPARATE_THUMBNAIL_LOAD:
				self._loadVersions(strategy='thumbnails', entity_list=entity_list,  TITS=TITS)
				self.repaint()
				self._loadVersions(strategy='rest_of_shit', entity_list=entity_list,  TITS=TITS)
			else:
				self._loadVersionsOLD(instantLoad=False, entity_list=entity_list,  TITS=TITS)
			self.repaint()

		if _TIMING:
			TITS.tm = time.time()

		if not self._instantLoadRelations('Task', entity_list):
			self._loadTasks(instantLoad=False, entity_list=entity_list,
			                read=read, entity_type=entity_type,
			                caller=caller, TITS=TITS)

		_print_timing_5621(TITS, entity_type)

		if entity_type=='Shot' and self.projectname != 'knutsen': # dbconfig
			assets = read.shot_fetch_assets(entity_list, self.injectAssets_callback)

		if entity_type=='Asset' \
		   and self.projectname in ('elias','solan','solan1','solan2','solan3','knutsen','odd'):
			assets = read.asset_fetch_shotcount(self.projectname, entity_list,
			                                    self._injectShotCount_callback)


	def _instantLoadRelations(self, what, entity_list):
		"""
		Decide whether to load versions or tasks right away, rather than in a
		separate thread. When showing a small amount of shots, this is generally a
		lot faster, but for hundreds of shots, delayed loading is better because
		the actual shots will appear faster.

		When sorting by any task/version columns, we'll need to fetch the tasks at the
		same time as shots or the sorting will be wrong.
		"""
		if what=='Task':
			#grouping, sorting = self.parent.CONTROLLER.grouping(), "parent.CONTROLLER.sorting()"
			# seq_has_tasks = self.appx.dbconfig.get_projects_with('sequence_has_tasks', True)
			import qshot.configg.step_status_config as cnf
			if self.projectname in cnf.NO_TASKS:
				return None

			grouping = self.parent.CONTROLLER.grouping()
			#sorting = self.parent.CONTROLLER.sorting()
			if grouping:
				if isinstance(grouping, basestring):
					return grouping.startswith('task')
				else:
					return any([c['column'].startswith('task') for c in grouping])
			return False
		elif what=='Version':
			if (self.pageType=='Shot' and CONFIG.FANCY_FASTLOAD_VERSIONS \
			    and len(entity_list) <= CONFIG.FANCY_FASTLOAD_VERSIONS):
				return True
			return False
		raise NotImplementedError('adkjasdkjfkdjf')


	def _loadTasks(self, instantLoad, entity_list, read, entity_type, caller, TITS):
		if instantLoad:
			if _TIMING:
				TITS.tm = time.time()

			self._log.debug('fetch tasks right away; sorting by '+\
			                self.parent.model().modelSortConfig['name'].split(':')[-1])

			tasks = read._fetch_linked_tasks(entity_type, entity_list,
			                                 caller='_loadTasks2')
			for e in entity_list:
				if qshot.QGRID_ENTITY:
					e.set_relationship_attr('tasks', tasks.get(e['id']), [])
				else:
					e['tasks'] = tasks.get(e['id'], [])

				_print_timing_8371(entity_list, self, TITS)

		else:
			tasks = read._fetch_linked_tasks(entity_type, entity_list, # fastgrid dont copy entity_list
			                                 caller='PageGrid._loadTasks')

			_print_timing_0931(tasks, self, caller, TITS)

			# inject tasks
			self.parent.gridUpdater.injectColumn2017('tasks', tasks['tasks_by_entity'],
			                                         caller = 'GridLoader._loadTasks')
			self.DADDY.CONTROLLER.refreshGrouping()
			self.repaint()

			_print_timing_1267(self, tasks, TITS)


	def _loadVersions(self, strategy, entity_list, TITS):
		import qshot.entities.version.summary as summary
		import qshot.api.cache as api_cache
		import qshot.api.version as api_version
		parent = self.parent
		self._loadlog('')
		import qshot.reader_new as read3 # lazy import

		tm1 = time.time()
		if strategy=='rest_of_shit':
			tm = time.time()
			columns = ['id',  'code',  'status', 'oldest', 'missing_frameranges',
			           'size', 'length', 'path_root', 'path_base', '_filetypes',
			           'source_in', 'source_out', 'project_id']
			from qshot.api import execute
			loaded_versions = dict((v['id'],v) for v in self.__last_version_fetch.values())
			del(self.__last_version_fetch)

			ids = map(str, loaded_versions.keys())
			query = 'SELECT %s FROM Version WHERE id IN (%s)' % (','.join(columns), ','.join(ids))
			versiondata = execute(query)

			for v in versiondata:
				loaded_versions[v['id']].update(v)

			versions = dict((v['shot_id'],v) for v in loaded_versions.values())

			if SEPARATE_THUMBNAIL_DEBUG:
				print 'VERSION DATA      ', round(time.time()-tm, 3)
				tm = time.time()

				# load the data again, the old way
				columns = read3.LOAD_COLUMNS['Version']['main']
				versions = read3.add_master_version_to_shot(entity_list, self.DADDY.step,
				                                            inject = False,
				                                            inject_thumbnail = False,
				                                            columns = columns,
				                                            caller = '_loadVersions')
				print 'VERSION OLD STYLE ', round(time.time()-tm, 3)
				print '-'*50

		else:
			if strategy=='thumbnails':
				tm = time.time()
				import qshot.sql.model as m
				V = m.Version
				columns = [V.id, V.shot_id, V.step, V.newest, V._thumbnail]
			else:
				columns = read3.LOAD_COLUMNS['Version']['main']

			versions = read3.add_master_version_to_shot(entity_list, self.DADDY.step,
			                                            inject = False,
			                                            inject_thumbnail = False,
			                                            columns = columns,
			                                            caller = '_loadVersions')

			if strategy=='thumbnails' and SEPARATE_THUMBNAIL_DEBUG:
				print 'VERSION THUMBNAILS', round(time.time()-tm, 3)

		if not versions:
			return

		# Add project and path info
		tm = time.time()
		if strategy != 'thumbnails':
			for v in versions.values():
				# Add project
				v['project'] = api_cache.ProjectCache.get(v['project_id'])
				v['projectname'] = v['project']['code']
				# Add paths to the version
				v['path_proxy'] = api_version.get_path(v, fullres=False)
				v['path_fullres'] = api_version.get_path(v, fullres=True)

		_print_timing_9312(versions, self, TITS)

		if strategy=='thumbnails':
			self.__last_version_fetch = versions
			thumbnails = {}
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails[shot_id] = v['_thumbnail']
			parent.gridUpdater.injectColumn2017('_thumbnail', thumbnails,
			                                    'GridLoader._loadVersions>thumbnail')

		elif strategy=='rest_of_shit':
			parent.gridUpdater.injectColumn2017('version_latest', versions,
			                                    'GridLoader._loadVersions>version')

		elif strategy=='all':
			# Merge versions imediately into shots, when not doing delayed,
			# separate versions loading.
			shots_by_id = dict((e['id'],e) for e in entity_list)
			for shot_id, version in versions.items():
				shots_by_id[shot_id]['version_latest'] = version

				if CONFIG.VERSIONS_IN_SHOTLIST:
					if qshot.QGRID_ENTITY:
						for c in version._KoLuMnS:
							shots_by_id[shot_id]['Version>'+c] = version[c]
						else:
							for c in version.keys():
								shots_by_id[shot_id]['Version>'+c] = version[c]
				if version:
					shots_by_id[shot_id]['_thumbnail'] = version['_thumbnail']
				else:
					shots_by_id[shot_id]['_thumbnail'] = ''

		if _PRINT_TIMING:
			TITS.prnt('bgLoad versions (inject = %s)' % inject, self.pageType,
			          'inject %i versions'  % len(versions), time_build=True)
			self._loadlog(TITS.message)




	def _loadVersionsOLD(self, instantLoad, entity_list, TITS):
		parent = self.parent
		self._loadlog('')
		tm = time.time()
		import qshot.reader_new as read3 # lazy import

		tm1 = time.time()
		columns = read3.LOAD_COLUMNS['Version']['main']
		versions = read3.add_master_version_to_shot(entity_list, self.DADDY.step,
		                                            inject = False,
		                                            inject_thumbnail = False,
		                                            columns = columns,
		                                            caller = '_loadVersions')
		tm1 = time.time()-tm1
		if not versions:
			return

		_print_timing_9312(versions, self, TITS)

		if instantLoad:
			# Merge versions imediately into shots, when not doing delayed,
			# separate versions loading.
			shots_by_id = dict((e['id'],e) for e in entity_list)
			for shot_id, version in versions.items():
				shots_by_id[shot_id]['version_latest'] = version

				if CONFIG.VERSIONS_IN_SHOTLIST:
					if qshot.QGRID_ENTITY:
						for c in version._KoLuMnS:
							shots_by_id[shot_id]['Version>'+c] = version[c]
						else:
							for c in version.keys():
								shots_by_id[shot_id]['Version>'+c] = version[c]

				if version:
					if version['_thumbnail']:
						shots_by_id[shot_id]['_thumbnail'] = version['_thumbnail']
					else:
						shots_by_id[shot_id]['_thumbnail'] = 'no thumbnail on version'
				else:
					shots_by_id[shot_id]['_thumbnail'] = 'no damn version'
		else:
			thumbnails = {}
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails[shot_id] = v['_thumbnail']

			parent.gridUpdater.injectColumn2017('_thumbnail', thumbnails,
			                                    'GridLoader._loadVersions>thumbnail')

			parent.gridUpdater.injectColumn2017('version_latest', versions,
			                                    'GridLoader._loadVersions>version')

		if _PRINT_TIMING:
			TITS.prnt('bgLoad versions (inject = %s)' % inject, self.pageType,
			          'inject %i versions'  % len(versions), time_build=True)
			self._loadlog(TITS.message)

	def injectAssets_callback(self, data):
		self._loadlog('')
		inject = {}

		locations = {}
		puppets = dict((x,{}) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for id, shotassets in data.items():
			inject[id] = {'id':id,
			              qshot.RELX+'assets': shotassets}

			sets = [x for x in shotassets if x['type'].lower()=='set']
			if sets:
				inject[id]['set'] = sets[0]['code']
				locations[id] = sets[0]['code']

			if self.projectname.startswith('solan'):
				shortnames = [x['shortname'] for x in shotassets if x['shortname']]
				for sn in CONFIG.SOLAN3_PUPPET_COUNT:
					inject[id][sn] = sn in shortnames
					puppets[sn][id] = sn in shortnames

		if self.projectname.startswith('solan'):
			for sn, values in puppets.items():
				self.parent.gridUpdater.injectColumn2017(sn, values,
				                                         'GridLoader.injectAssets_callback')

		self.parent.gridUpdater.updateChangedColumn(inject.values())
		self.parent.CONTROLLER.refreshGrouping()
		self.parent.CONTROLLER.signal_delayedLoad.emit('assets', data)


	def _injectShotCount_callback(self, data):
		self._loadlog('')
		for col, values in data.items():
			if col in self.parent.CONTROLLER.COLUMNS.getColumnNames():
				self.parent.gridUpdater.injectColumn2017(col, data[col],
				                                         'GridLoader._injectShotCount_callback')
		# eh...
		self.parent.CONTROLLER.refreshGrouping()
		self.parent.CONTROLLER.signal_delayedLoad.emit('shot_count', data)


	def GET_FUCKSHIT(self, filters, limit=CONFIG.TASK_TOTAL, query_name = '',
	                 caller='', reader_call_balooba='', loadObject=None, load_secret=''):
		"""margle!-banana-2003-@(!"""
		self._loadlog('')
		grid = self.parent
		import qshot.reader2
		import qshot.reader_compat as reader_compat

		if self.pageType=='Take':
			# totally lame, but load_takes() needs `self`, fix later
			reader_compat.load_takes(self, self.projectname, filters,
			                         step = grid.__dict__.get('STEPSTEPSTEP'),
			                         load_id = None)
			return 'FUCK OFF'

		return qshot.reader2.GET_FUCKSHIT(self.pageType,
		                                  self.projectname,
		                                  filters,
		                                  query_name = query_name,
		                                  load_secret = load_secret,
		                                  step = grid.__dict__.get('STEPSTEPSTEP'),
		                                  limit = limit,
		                                  caller = caller,
		                                  reader_call_balooba = reader_call_balooba,
		                                  loadObject = None)


	"""Dont make new load_id when just reloading""" # ???
	def reload17(self, caller='',
	             clear = False,
	             filters = None,
	             force_load = None, # decrepating
	             include_ids = None,
	             select_rows = None,
	             busyCursor = True,
	             emit_selection_changed = False,
	             load_secret = '',
	             limit = CONFIG.TASK_TOTAL):
		"""
		:param bool clear:         Clear grid before reloading. Default ``False``.
		:param list filters:       Usually none, then we use ``self._current_filters``.
		:param list force_load:    Decrepating. List of ids for shit that MUST be loaded. Useful if change excludes filters haha
		:param list include_ids:   List of ids for entities that *must* be loaded,
								   regardless of what other entities are returned by the query.
		                           Useful if change excludes filters, haha
		:param bool select_rows:   Specify what to select. Defailt ``None``, in which case already selected rows will be reselected
		:param bool emit_selection_changed: Force updating subtabs and such
		"""
		self._loadlog('')
		grid = self.parent

		if not load_secret:
			load_secret # breakpoint 2016-07-17
		if busyCursor:
			grid.view2().setCursor(Qt.BusyCursor)
		caller = ('reload', 'reload called by '+caller)[caller!='']
		filters = filters or self._current_filters
		if filters==qshot.NO_VALUE:
			filters
		# _current_filters isnt set on Note page

		if not filters or filters==qshot.NO_VALUE and self.entityList:
			# just reload ids. Maybe this should be a specific argument and raise hell if filters is none
			ids = [e['id'] for e in self.entityList]
			if force_load:
				ids.extend(force_load)
				ids = list(set(ids))
			filters = {'conditions': {'operator': 'and',
			                          'conditions': [['id', 'is', ids]]}}
		elif include_ids:
			filters['include_ids'] = include_ids

		self.load17(filters, caller=caller, force=True, clear=clear,
		            clear_subtabs=False, select_rows=select_rows,
		            emit_selection_changed = emit_selection_changed,
		            limit = limit,
		            load_secret = load_secret)
		if busyCursor:
			grid.view2().setCursor(Qt.ArrowCursor)


	def _beforeLoad(self, clear=True, maintain_selection=False,
	                select_rows=None, clear_subtabs=True):
		"""Save current row selection and clear grid and subtabs"""
		self._log.debug('')
		grid = self.parent
		if hasattr(self.DADDY, 'disable_toolbar'):
			self.DADDY.disable_toolbar()

		if select_rows:
			grid._selected_rows = select_rows
		elif maintain_selection:
			grid._selected_rows = []

			# The following is incredibly clucnky, but has to be this way until
			# qgrid.data refactor is done
			slected = grid.view().getSelected()
			for x in slected:
				# refactor_compareDisplayValue
				oldstyle = [x.treeItemx.getRowCellValue('id', QDATA_REFACTOR='ignore')\
				            for x in grid.view().getSelected()\
				            if not x.treeItemx.isGroupingRow]

				selectedIndex, selectedItem = (x['getSelected_REFACTORING_index'], x.treeItemx)
				if not selectedItem.isGroupingRow:
					itemX, colConfigX, rowDataX, cellDataX = \
					    x.treeItemx.rowObject.getRowDataX(selectedIndex, selectedItem)
					grid._selected_rows.append(rowDataX['id'])
				assert sorted(oldstyle) == sorted(grid._selected_rows)

		else:
			grid._selected_rows = []

		if clear:
			# clear grids. If loading incrementallly in the future, this may not
			# be desired
			self.DADDY.clear()
			grid.view2().setCursor(Qt.ArrowCursor)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			self.DADDY.clearSubtabs()


	def fillGrid(self, entitylist=None, inject=False,
	             LOAD_ID_deprecated=None,
	             emit_selection_changed=False, caller='?',
	             selectRows=None,
	             highlight=0, highlightColor=None):
		grid = self.parent

		nonetype = type(None)
		from qshot.api import EntityList
		assert isinstance(entitylist, (list, nonetype)) \
		       or 'api.note.NoteList' in str(entitylist.__class__) \
		       or 'api.entitylist' in str(entitylist.__class__)
		assert isinstance(inject, bool)
		assert LOAD_ID_deprecated is None
		assert isinstance(emit_selection_changed, bool)
		assert isinstance(caller, str)
		assert isinstance(selectRows, (nonetype,list,tuple))
		assert isinstance(highlight, int)

		message =  ('%s.fillGrid() - %s entities; called from %s' \
		            % (self.__class__.__name__, len(entitylist), caller))
		self._loadlog(message)
##		if inject:
##			raise Exception('inject')
##		""" Temp hack while we decide whether to use api.Entity or just dicts for data"""
##		entitylist = extract_entitylist(entitylist)

		if not entitylist:
			if inject:
				raise Exception('CHECK THIS: inject no data; clear controller/sourcedata')

			if not hasattr(self.DADDY, 'page_type'):
				print 'filthy monkey bug'
			elif self.DADDY.page_type=='Take'\
			     and hasattr(self.DADDY, 'HACKSHIT_EntityTab'):
				# Fix Knut's load Qtake bug - entity_lists not cleared in all places
				# This must be implemented everywhere, but only Take subtab in 2.2.3
				#
				# We want to have the SAME entitylist everywhere. Lots of TODO
				id_grid = id(self.entityList)
				id_page = id(self.DADDY.ENTITY_LIST2)
				id_cont = id(grid.CONTROLLER.DATA.sourceData)

				grid.CONTROLLER.clear()

				del(self.entityList[:])
				id_grid2 = id(self.entityList)
				id_page2 = id(self.DADDY.ENTITY_LIST2)
				id_cont2 = id(grid.CONTROLLER.DATA.sourceData)
				if not (x is id_grid for x in [id_page,id_cont,id_grid2,id_page2,id_cont2]):
					print 'data mismatch after clear'
			else:
				grid.CONTROLLER.clear()
				#2.6.6# 2016 this so goddamn buggy. poor coding from 2014
				# self.DADDY.ENTITY_LIST2 is property method
				##self.ENTITY_LIST2 = grid.CONTROLLER.DATA.sourceData
			return

		tm = time.time()
		if inject and self.entityList: # huh wtf, extend?
			self.entityList.extend(entitylist)
		else:
			grid.ENTITY_LIST2 = entitylist
		_printtime_0292(self, tm)

		# ======================================================================
		# UPDATE VIEW data

		self._loadlog('PageGrid.fillGrid > call CONTROLLER.updateView')
##		self._log.debug2014__ID_DATA___afterLoad = id(entitylist)

		h = grid.CONTROLLER.VIEW.header()
		h.setStyleSheet('')
		grid.CONTROLLER.load(entitylist,
		                     emit_layout_changed = True,
		                     inject = inject)
		self._loadlog('PageGrid.fillGrid > CONTROLLER.updateView DONE')

		if self.entityList is not grid.CONTROLLER.sourceData():
			qshot.PRINT('WARNING 9856: Controller data mismatch', dev=True)
			self.__log.warn('9856: Controller data mismatch')

##		tm, xx = grid._PRTIME('2 - PageGrid.fillGrid - called controller.updateView', tm)

		# ======================================================================

##		# this doesnt work on Page, UserPage
##		if hasattr(self.DADDY, 'widget'):
##			self.DADDY.widget.signal_data_loaded.emit(self.entityList)
####		#tm, xx = grid._PRTIME('3 - PageGrid.fillGrid - called controller.updateView', tm)

		if selectRows or (grid._selected_rows and not inject):
			selectRows = selectRows or grid._selected_rows
			grid.select_rows_by_id(selectRows, emit_selection_changed,
			                       highlight, highlightColor)
			grid._selected_rows = None
			message = _printtime_2415(self, tm)

		grid.view2().setCursor(Qt.ArrowCursor)

		_printtime_3832(self, entitylist, tm)

		if SPLASHSCREEN.VISIBLE:
			SPLASHSCREEN.showMessage('Loaded data', True)
		#parent.CONTROLLER.signal_dataLoaded.emit(entitylist)

	@property
	def entityList(self):
		return self.parent.ENTITY_LIST2

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}

	def repaint(self):
		self.parent.view2().repaint()


	def _printTiming(self, text, tm, bugfix='', time_build=None, time_load=None):
		if bugfix:
			bugfix
		time_passed = round(time.time()-tm,3)
		if time_build is not None:
			time_build += time_passed
		if time_load is not None:
			time_load += time_passed

		timed1 = '{0:>5}'.format(round(time.time()-tm,3))
		timed2 = '{0:>5}'.format(round(time.time() - CONFIG.debug['load_time_total'],3))
		#self._log.info('%s / %s - %s' % (timed1, timed2, text))
		message = self.pageType+' load - time this/total:  %s / %s - %s' % (timed1, timed2, text)
		if _PRINT_TIMING:
			print message
		loggers.TIMING_LOAD.append(message)

		if time_build:
			return time.time(), time_build, message
		elif time_load:
			return time.time(), time_load, message
		else:
			return time.time(), 0, message


# ==============================================================================

def _stupid_load_debug(load_secret, loadObject, kwargs, filters):
	if not load_secret:
		load_secret # 3.0 only - deprecate
	if not loadObject:
		loadObject # 3.0 only - deprecate
	if 'inject' in kwargs:
		kwargs # still passed to here, but not further
	if 'MEGALOAD' in kwargs:
		kwargs
	if 'LOAD_ID' in kwargs:
		kwargs

	if filters in (None, qshot.NO_VALUE, qshot.NULL):
		warnings.warn('load: filters=qshot.NO_VALUE')
		raise qshot.FilterError('load: filters=qshot.NO_VALUE')

	if filters and filters == {'custom_search_filter': False,
	                           'text_search': u''}:
		raise qshot.FilterError('custom_search_filter, text_search')

	if isinstance(filters, dict) and sorted(filters.keys()) == ['text_search', 'uid'] :
		raise qshot.FilterError('text_search, uid')





def _printtime_0292(self, tm):
	if _TIMING:
		tm, xx, message = PRTIME('update entList', self.pageType,
		                         'PageGrid.fillGrid - update entity_list', tm)
		self._loadlog(message)

def _printtime_2415(self, tm):
	if _TIMING:
		tm,xx,message = PRTIME('select rows', self.pageType,
		                       '4 - PageGrid.fillGrid - select_rows_by_id', tm)
		self._loadlog(message)


def _printtime_3832(self, entitylist, tm):
	if _TIMING:
		tm,x,x = PRTIME('afterLoad', self.pageType,
		                '5A - PageGrid.fillGrid - LOADED %s %s'\
		                %(len(entitylist), self.pageType.lower()), tm)

		tm,xx,message = PRTIME('afterLoad', self.pageType,
		                       '5B - PageGrid.fillGrid - process'+'Events', tm)
		self._loadlog(message)


def _print_timing_9281(self, TITS, entity_list2):
	if _TIMING:
		msg = TITS.prnt('load 1', self.pageType, 'PageGrid.load: fetched %i %ss'\
		                % (len(entity_list2), self.pageType.lower()), time_load=True)
		self._loadlog(msg)


def _print_timing_3838(entity_list_obj, entity_type, self, entity_list, TITS, tm):
	if _PRINT_TIMING:
		print 'EntityList - execute: {0:.2f}, init ents: {1:.2f}'\
		      .format(entity_list_obj._timing['execute']['execute'],
		              entity_list_obj._timing['init entities'])
		TITS.prnt('bgLoad 1', self.pageType,
		          '*_loadProgressively-1: %i %sss' % (len(entity_list),entity_type.lower()),
		          time_load=True)
		self._loadlog(TITS.message)
	elif time.time()-tm > 0.5:
		print '[TIMING]: _loadProgressively db request: %s #393hr9' % round(time.time()-tm, 3)


def _print_timing_3145(entity_list2, self, TITS):
	if _TIMING:
		msg = TITS.prnt('load 2', self.pageType, 'PageGrid.load: loaded %i %ss'
		                % (len(entity_list2), self.pageType.lower()))
		self._loadlog(msg)


def _print_timing_8371(entity_list, self, TITS):
	if _PRINT_TIMING:
		TITS.prnt('bgLoad instaTasks', self.pageType,
		          '*_loadProgressively-2: %i tasks' % len(entity_list), time_load=True)
		self._loadlog(TITS.message)

def _print_timing_0931(tasks, self, caller, TITS):
	if _PRINT_TIMING:
		TITS.prnt('bgLoad lazyTasks (%s)'%caller, self.pageType,
		          'TASKS: find %i tasks' % tasks['count'],
		          time_load=True)

def _print_timing_9134(entity_list, tm):
	if _PRINT_TIMING:
		_timing._print_table('qgrid.data: %s #93493483', _timing.MAIN_TIMING['qgrid.data'])
	else:
		print '[TIMING]: init %i rows: %s #28938-c'\
		      % (len(entity_list), round(time.time()-tm, 3))

def _print_timing_1267(self, tasks, TITS):
	if _PRINT_TIMING:
		TITS.prnt('bgLoad injected tasks', self.pageType,
		          'TASKS: inject %i tasks' % tasks['count'], time_build=True)
		self._loadlog(TITS.message)

def _print_timing_5621(TITS, entity_type):
	if _PRINT_TIMING:
		print '      load {0:.2f}'.format(TITS.load)
		print '     build {0:.2f}'.format(TITS.build)
		print 'thumbnails', round(CONFIG.LOAD_SETTINGS['extract_thumbs'], 3)
		print entity_type+' TOTAL {0:.2f}'.format(time.time()-TITS.total)
				##import pprint
				##pprint.pprint(loggers.MAIN_TIMING['qgrid.data'])
		print ('-'*80) + '# 8788','\n'

def _print_timing_9312(versions, self, TITS):
	if _PRINT_TIMING:
		TITS.prnt('bgLoad versions', self.pageType, 'fetch %i versions' \
		          % len(versions), time_load=True)
		self._loadlog(TITS.message)



def extract_entitylist(entitylist):
	from qshot import api
	qshot.QGRID_ENTITY
	#if qshot.QGRID_ENTITY: # fastgrid
	assert isinstance(entitylist, api.EntityList)
	# Dont test this, as
	for x in entitylist:
		if qshot.QGRID_ENTITY:
			assert isinstance(x, api.Entity)
		else:
			assert isinstance(x, dict)
	return entitylist
##	if isinstance(entitylist[0], dict):
##		return entitylist
##	if 'entitylist' in str(type(entitylist)):
##		extract = []
##		for i, x in enumerate(entitylist):
##			extract.append(x.__dict__)
##		return extract
##	return entitylist