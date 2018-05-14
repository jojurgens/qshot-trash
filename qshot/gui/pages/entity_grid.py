import time
import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.loggers as loggers
import qshot.qgrid2.controller as qgrid_controller
import entity_grid_load

_LOGNAME = loggers.get_logname(__file__)

C = qshot.constants

class PageGrid(qgrid_controller.Controller):
	# Class inherits from qgrid_controller.Controller, which serves NO purpose
	# at the moment. Just considering whether to combine the two
	_log = loggers.register_logger(_LOGNAME+'.PageGrid')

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
	             logName = '',
	             **swallow):
		import qshot.api
		assert isinstance(page_type, basestring)
		assert isinstance(projectname, basestring)
		assert isinstance(parent_widget, QtGui.QWidget)
		assert gridConfig is None or isinstance(gridConfig, dict)
		assert modules is None or isinstance(modules, dict)

		import qshot.core.application
		assert (isinstance(APPX, qshot.core.application.Application)
		        or any([x in str(APPX) for x in ('PublishApp', 'QcutApp', 'QshotApp')]))
		##assert isinstance(project, dict) or 'CachedEntity' in str(project)

		# no, don't register this class. Parent class Controller already does that
		#self.appx = qshot.core.connect_to_app2(self, APPX, 'PageGrid')
		#assert self in self.appx.registry.connected_dict['PageGrid']

##		#self._DADDY = DADDY # never accessed?
##		self.CONTROLLER = self # Needed for backwards compatibility

		# The methods in GridInject really belong to the main PageGrid class, but we
		# keep them in a separate class for the time being
		self.gridUpdater = GridInject(self)
##		self._pageGui = DADDY
##		if hasattr(DADDY, 'DADDY'):
##			self._parentPage = DADDY.DADDY
##		else:
##			self._parentPage = 'UUUUUNKNOOOOOOOOOOWN'
		self.gridConfig = gridConfig
		self.page_type = page_type
		self.projectname = projectname
		self._parent_widget = parent_widget
		self.modules = modules or {}
		self.ENTITY_LIST2 = []
##		self.RECEIVED = []
		self._selected_rows = []
		self._subtabNameHack = subtabNameHack
		self._logName = logName

		self.LOADER = entity_grid_load.GridLoader(self, APPX, project)
		self.LOADER.parent = self
		self.LOADER.pageType = self.page_type
		self.LOADER.projectname = self.projectname
		self.LOADER._current_filters = qshot.NO_VALUE
		self.LOADER.DADDY = DADDY

##	def _buildGrid(self, columnConfig=None):
##		tm = time.time()
##		self._log.debug('Start adding Qgrid to %s' % getattr(self._DADDY, '_NAME', str(self._DADDY)))

		if not columnConfig:
			if 'columns' in self.modules and callable(self.modules['columns']):
				columnClass = self.modules['columns']
			else:
				module = qshot.core.get_page_module(self.page_type, self.projectname,
					                            'columns', modules=self.modules)
				columnClass = module.ColumnConfig
			# this shit, man - classes is passing the module, not the class. Need to refactor
			columnConfig = columnClass(projectname=self.projectname,
			                           gridConfig = self.gridConfig)

		qgrid_controller.Controller.__init__(self, # super
		                                     APPX = APPX,
		                                     parent = self._parent_widget,
		                                     classes = self.modules,
		                                     columnConfig = columnConfig.columns,
		                        			 columnConfigVersion = getattr(columnConfig, 'COLUMNCONFIG_VERSION', None),
		                                     #subtabNameHack = self._subtabNameHack,
		                                     objectName2018 = objectName2018,
		                                     logName = logName,
		                                     **self.gridConfig)
		self.signal_modelDataEdited.connect(lambda x: self._onDataChanged(**x))
		self._views = self.viewManager
		self.select_rows_by_id = self.viewManager.selectRowsById

	# big bug: This query is goddamn slow if the sequences have no tasks! 2014-05-02
	def __save(): pass

	def _onDataChanged(self, column, rows, value, caller='', highlight=False, hello=''):
		"""
		Usually signalled by Controller.signal_modelDataEdited - as well as Page
		'save _multiple`', 'save _multiple_sep2014', 'save _multiple_jan2017'.
		This calls APP.set_column_value(), then passes the result on to updateRows().
		"""
		self._log.debug('%s - Data changed (%s)' % (self._logName, column))
		if CONFIG.debugging.grid_save_refactor:
			import entity_grid_save_refactor as save
			return save.GRID_onDataChanged(self, column, rows, value,
			                               caller, highlight, hello)

		if caller not in ('Model.setData', 'save'+'_multiple_jan2017',
		                  '_command_delegator>save'+'_multiple_sep2014'):
			qshot.RAISE_HELL("_onDataChanged caller='%s'" % caller)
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
		self.gridUpdater.updateRows(changed, highlight=len(changed)>1, caller='PageGrid.onDataChanged')

		self.appx.window.setCursor(Qt.ArrowCursor)
		#self._emit_layoutChanged()

	def _emit_layoutChanged(self):
		self._log.debug('')
		self.model().layoutChanged.emit()

	def data(self):
		return self.DATA
	# The view/view2 method should be deprecated, but needed for backwards compatibility
	def view(self):
		return self.views.currentView

	def view2(self):
		return self.views.currentView

	# replacing with this, just so we can find the usages more easily
	def view3(self):
		return self.views.currentView

	def scrollToById(self, ids):
		self._log.debug('%s - Scroll to id %s' % (self._logName, ids))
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


	def _debug_info(self):
		errlog = {'ERRLOG:current_filters': self._current_filters,
		          'ERRLOG:entitylist': [x.get('ID') for x in self.ENTITY_LIST2],
		          'ERRLOG:selected': [x.treeItemx.get('id')['value']\
		                              for x in self.view2().getSelected()\
		                              if not x.treeItemx.isGroupingRow],
		          'ERRLOG:daddy': self.DADDY._debug_info(detailed=False),
		          'ERRLOG:view': self.view2()}
		return errlog


class GridInject(object):
	_log = loggers.register_logger(_LOGNAME+'.GridInject')
	def __init__(self, grid):
		self.daddyGrid = grid

	# deprecated __inject_update_records()

	def __injectRows(self, rows):
		"""Updates whole rows."""
		# todo:  When a row isnt found in loaded data, it is added
		# Stupid hack needed to inject on already existing rows
		# Theres probably a better way, but let's wait until Qshot 3.0
		# ... oh no, this IS QShot 3! (2018-04-25)
		if not isinstance(rows, list):
			rows = [rows]
		qshot.RAISE_HELL('yeah, okay')
		daddyData = self.daddyGrid.data()
		existing_rows = dict((int(ent['id']['value']), ent) for ent in self.daddyGrid.data())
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
		self._log.notice('')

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
		self.daddyGrid.LOADER.fillGrid(rows, inject=True, caller='PageGrid.insertGridRows',
		                          emit_selection_changed=True, highlight=highlight,
		                          selectRows=selectRows)

		if scrollTo:
			self.daddyGrid.scrollToById(ids[0])

		self.daddyGrid._emit_layoutChanged()

	def _injectTasksAfterSave(self, tasks, step, column, value):
		"""
		Updates task summary cells (in Asset, Sequence, Shot pages)
		after saving tasks.

		:param list tasks: list of ``TaskEnity`` objects. Tasks are saved by
		``api_task.create_or_update()``, which returns ``TaskEntity`` objects for
		all tasks being updated, including those that have the same value already.

		:param str step: The step decides which task column we will inject into.

		:param str column: Usually *status* or *username*

		:param mixed value: The value for given ``column``. All corresponding\
		cells/tasks will be set to this.

		"""
		# todo: Merge w insert_column
		# TODO: Shouldn't need to eager load task cells when new tasks have been created
		self._log.debug('_injectTasksAfterSave; step/column %s/%s = %s (%s tasks)' % (step, column, value, len(tasks)))
		if any([isinstance(t, dict) for t in tasks]):
			raise TypeError('Expected TaskEntity')

		if self.daddyGrid.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		self._afterSaveTask_updateExisting(tasks, step)
		self._afterSaveTask_injectNew(tasks, step)

		# hakke hack - also update date column - don't remember why
		if column.startswith('str'):
			self.daddyGrid.gridUpdater.inject_update_records('datetime'+column[-1], tasks)

	def _afterSaveTask_updateExisting(self, tasks, step):
		self._log.nag('_afterSaveTask_updateExisting  (%i %s tasks) ' % (len(tasks), step))
		for e in self.daddyGrid.ENTITY_LIST2:
			entity_tasks = e[C._+'tasks'] or []
			# update the tasks that already exist on entity
			for t in entity_tasks:
				if t['id'] in tasks:
					# Overwrite the value on the task we already have with
					# the value from the saved task.
					# FIXME: Why arent't we just replacing the task? Maybe that's
					#        just a leftover from when we were using entities,
					#        not dicts. Can't remember
					if key=='artist':
						self._log.nag('Replace username on task')
						t['usernames'] = tasks[t['id']]['usernames']
					else:
						self._log.nag('Replace %s on task' % key)
						t[key] = value
					row = self.daddyGrid.data().find_one('id', e['id'])

					if 'task:'+step in row._cachedAttributes:
						# Delete the previously cached data for this task
						row._cachedAttributes.pop('task:'+step)

					# Delete the task from dict of `tasks`, so that only new ones
					# will remain when we pass `tasks` to `inject_new_tasks()`
					del tasks[t['id']]

	def _afterSaveTask_injectNew(self, tasks, step):
		self._log.nag('_afterSaveTask_injectNew  (%i %s tasks) ' % (len(tasks), step))
		tasks_by_entity = {}
		entities_by_id = dict((x['id'],x) for x in self.daddyGrid.ENTITY_LIST2)
		for t in tasks.values():
			# tasks entries are complete TaskEntity instances,
			# not just the reader data
			# todo: treat same way as tasks fetched by reader
			link_column = t['link_type'].lower()+'_id'
			parent_id = t[link_column]
			tasks_by_entity.setdefault(parent_id, [])
			##tasks_by_entity[parent_id].append({'task': t,
			##                                   'entity': entities_by_id[parent_id]})
			tasks_by_entity[parent_id].append(t)

		for parent_id, tasks in tasks_by_entity.items():
			parent = entities_by_id[parent_id]
			if parent:
				#if '_tasks' in parent:
				parent_tasks = dict((t['id'],t) for t in parent.get('_tasks',[]))
				for t in tasks:
					row = self.daddyGrid.data().find_one('id', parent['id'])
					assert id(row._rowSourceData) == id(entities_by_id[parent_id])
					if 'task:'+step in row._cachedAttributes:
						row._cachedAttributes.pop('task:'+step)
					parent['_tasks'].append(t)

	def updateRows(self, updatedEntities, highlight=False,
	               caller='', destroyCache=True, blockSignals=False):
		"""
		Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored. Only columns
		specified in each ``updatedEntities`` entry ar modified - the rest
		are left untouched.

		[{'entity_type': 'Shot', 'id': 28272, 'title': u'titties'},
		 {'entity_type': 'Shot', 'id': 28277, 'title': u'titties'}]
		 """
		# Called by GridLoader.injectAssets_callback
		#           PageGrid.onDataChanged
		#           save_refactor.GRID_onDataChanged
		if caller not in ('GridLoader.injectAssets_callback',
		                  'PageGrid.onDataChanged',
		                  'save_refactor.GRID_onDataChanged'):
			qshot.RAISE_HELL('updateRows')

		self._log.debug('updateRows (%i entities), caller: %s' % (len(updatedEntities), caller))
		sourceData = self.daddyGrid.sourceData()

		for entry in updatedEntities:
			currentData = [e for e in sourceData if e['id']==entry['id']][0]

			for key, value in entry.items():
				# Handle injecting assets/tasks. Copied from injectColumn2017 - not in use yet
				if key=='tasks':
					qshot.RAISE_HELL('Copied this from injectColumn2017 - not in use yet')
					if qshot.QGRID_ENTITY: # breakpoint 2018-05-14
						rowdata.set_relationship_attr(key, inject_data, use_list=False)
					else:
						rowdata[qshot.RELX+key] = inject_data
				elif key=='assets':
					qshot.RAISE_HELL('Copied this from injectColumn2017 - not in use yet')
					# Cheap hack. We used to have separate html colors for this
					# but that has to wait
					inject_data = '#'.join([x['code'] for x in inject_data])
					if qshot.QGRID_ENTITY:
						rowdata.set_relationship_attr(key, inject_data, use_list=False)
					else:
						rowdata[qshot.RELX+key] = inject_data
				elif key not in ('id', 'entity_type'):
					currentData[key] = value

			# Find grid rows with ids matching those we want to update
			gridRows = self.daddyGrid.data().find('id', currentData['id'])
			if not gridRows:
				# Handle missing rows. Copied from injectColumn2017 - not in use yet
				# The row we're supposed to inject can't be found.
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				#
				# FixMe: Guess this should be done above when getting currentData,
				# but need to test that currentData doesn't contain entities that
				# are no longer displayed in the grid
				self._log.warn(u"Nothing to inject for '{key}' on {entity_type} {id}/{code}"
				               .format(key=key, **rowdata))
				continue

			for row in gridRows:
				for k, v in entry.items():
					if destroyCache:
						row._cachedAttributes.clear()
					elif k in row._cachedAttributes:
						row._cachedAttributes.pop(k)

		if not highlight and not blockSignals:
			self.daddyGrid.MODEL.layoutChanged.emit()
		# Temporarily deprecated updateOthers functionality - Look for any
		# other cells that may have changed and update those


	def injectColumn2017(self, key, new_data, caller, highlight=NotImplemented):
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
		self._log.notice('injectColumn2017 (%s on %i entities)' % (key, len(new_data)))
		DATA = {}
		loaded_rows = dict((x['id'],x) for x in self.daddyGrid.ENTITY_LIST2)
		if isinstance(new_data, list):
			new_data = dict((x['id'],x) for x in new_data)

		for row in self.daddyGrid.DATA.rows:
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
			if isinstance(inject_data, dict):
				raise TypeError('new_data')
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
				C.grSave_saveTask # debugging
				rowdata[key] = inject_data


	def destroyCache(self, column, ids):#, load_id=None, highlight=False):
		"""
		Destroy the cached value for given column. This is useful for columns
		whose displayed value are a combination of other columns (for example
		version summary). When the values change in the source columns, the
		,display value for the summary column needs to be recalculated. Deleting
		the cache forces it to be re-evaluated.
		"""
		for row in self.daddyGrid.DATA.rows:
			if row['id'] in ids and row._cachedAttributes:
				# If any of the columns being injected are already stored as
				# cached attributes (on task columns, for example), remove them
				# so that they are set again with the new data
				row._cachedAttributes.pop(column, None)

	def _emit_layoutChanged(self):
		self.daddyGrid._log.debug('')
		self.daddyGrid.model().layoutChanged.emit()

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}
