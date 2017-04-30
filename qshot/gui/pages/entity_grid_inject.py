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

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		"""
		[({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'code', u'CODE'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'agency', u'AGENCY'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'client', u'PRODUCT'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'name', u'NAME')]
		"""
		self.__log.debug('INJECT_PROJECT_CHANGES_LALALA; %i rows' % len(changed))
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		rows_by_id     = dict((int(e.rowGetCellValue('id')),e) for e in self.data())

		for ID, key, value in changed:
			data = entities_by_id[ID['id']]
			data[key] = value
			if key=='path_thumbnail':
				key = 'thumbnail'
			row  = rows_by_id[int(ID['id'])]
			cell = row.rowGet(key)
			if cell:
				cell.cellInject(value, self.model(), False, False)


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
		self.LOADER._afterLoad(rows, inject=True, caller='Grid.insertGridRows',
		                       emit_selection_changed=True, highlight=highlight,
		                       selectRows=selectRows)

		if scrollTo:
			self.scrollToById(ids[0])

		self._emit_layoutChanged()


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

		if self.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		# Make dict TaskEnity's, keyed by id
		saved_tasks = dict((t['id'], t) for t in saved_tasks)

		# ----------------------------------------------------------------------
		import datetime as dt
		def update_existing_tasks():
			log_inject = True
			for e in self.CONTROLLER.sourceData():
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
							row = self.data().find_one('id', e['id'])
							if 'task:'+step in row._cachedAttributes: # id(row.rowGetCell('task:'+step))
								old_entry_debug = row._cachedAttributes.pop('task:'+step)



							# deprecating cell
							cell = row.rowGetCell('task:'+step)
							cell.cellInject
							# temp debug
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
##								cell.cellInject(t, self.model(),
##									            highlight=len(saved_tasks)>1,
##									            log_inject=log_inject)
							del(saved_tasks[t['id']])
							log_inject = False

		# ----------------------------------------------------------------------

		def inject_new_tasks():
			log_inject = True

			tasks_by_entity = {}
			entities_by_id = dict((x['id'],x) for x in self.ENTITY_LIST2)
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
						row = self.data().find_one('id', parent['id'])
						assert id(row._rowSourceData) == id(entities_by_id[parent_id])
						if 'task:'+step in row._cachedAttributes: # id(row.rowGetCell('task:'+step))
							row._cachedAttributes.pop('task:'+step)
##						cell = row.rowGetCell('task:'+step, eager=True)
##						cell.cellInject(t, self.model(),
##							            highlight=len(saved_tasks)>1,
##							            log_inject=log_inject)
##						log_inject = False
####						#parent_tasks = dict((t['id'],t) for t in parent['_tasks'])
####						#pare
##
####			for t in saved_tasks.values():
####				primary_key = t['link_type'].lower()+'_id'
####				entity = [e for e in self.ENTITY_LIST2 if e['id'] == t[primary_key]]
####				if entity:
####					entity[0]['tasks'].append(t)
####					row = self.data().find_one('id', entity[0]['id'])
####
####					# Get cells eagerly - which shouldnt be necessary, but
####					# too much hassle otherwise
####					cell = row.rowGetCell('task:'+step, eager=True)
####					cell.cellInject(t, self.model(), highlight=highlight,
####					                log_inject=log_inject)
####					log_inject = False

		update_existing_tasks()
		inject_new_tasks()

		# hakke hack - also update date column - don't remember why
		if key.startswith('str'):
			self.inject_update_records('datetime'+key[-1], saved_tasks)


	def __inject_update_records(self, colname, records, update_others=True, highlight=False):
		"""
		Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		Used by
		  save_multiple_sep2014
		  right click solan shot menus
		  inject_task
		  Grid._after_data_changed (which is called by _on_data_edited, set_task_value,
		                            set_task_comment_status, set_task_artist)
		"""
		# TODO: Merge entity_grid._onDataChanged / entity_grid.inject_update_records
		# TODO: Move to Controller
		self.__log.debug('inject_update_records: %s %s' % (colname, len(records)))
		sourceData = self.CONTROLLER.sourceData()
		if self.ENTITY_LIST2 and self.ENTITY_LIST2 is not sourceData:
			_debug = self.ENTITY_LIST2, sourceData
			qshot.PRINT('WARNING 8751: Controller data mismatch', dev=True)
			self.__log.warn('8751: Controller data mismatch')

		log_inject = True
		for record in records:
			if isinstance(sourceData, list):
				entity = [e for e in sourceData if e['id']==record['id']][0]
			else:
				# 2.4 refactor - sourceData is QueryResult
				entity = [e for e in sourceData._raw if e['id']==record['id']][0]

			# find row with matching id. In pivotGrid, this may actually be multiple rows
			rows = self.data().find('id', record['id'])
			for row in rows:
				# Inject the actual cell that was changed
				entity[colname] = record[colname]
				cell = row.rowGet(colname)
				if cell:
					cell.cellInject(record[colname], self.model(),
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

					for c in self.columns().getColumnNames():
						if c in entity and c in record\
						   and entity[c] != record[c]:
							cell = row.rowGet(c)
							if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
								continue
							cell.cellInject(record[c], self.model(), highlight, log_inject)
							entity[c] = record[c]

		if not highlight: # 2.6.5
			self.model().layoutChanged.emit()


	def updateChangedColumn(self, updatedEntities, highlight=False):
		"""
		Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		[{'entity_type': 'Shot', 'id': 28272, 'title': u'titties'},
		 {'entity_type': 'Shot', 'id': 28277, 'title': u'titties'}]
		 """
		#self.__log.debug('inject_update_records: %s %s' % (colname, len(entities)))
		sourceData = self.CONTROLLER.sourceData()
		if self.ENTITY_LIST2 is not sourceData:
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
			gridRows = self.data().find('id', entity['id'])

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
##					for c in self.columns().getColumnNames():
##						if c in entity and c in record\
##						   and entity[c] != record[c]:
##							cell = row.rowGet(c)
##							if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
##								continue
##							cell.cellInject(record[c], self.model(), highlight, log_inject)
##							entity[c] = record[c]


		if not highlight: # 2.6.5
			self.model().layoutChanged.emit()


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
			cwd0oieuidiejcf
		if caller == 'GridLoader._loadProgressively':
			caller
		elif caller == 'GridLoader._loadProgressively__versions>thumbnail':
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
		else:
			raise qshot.FUCK_THIS_SHIT('injectColumn2017')

		DATA = {}

		loaded_rows = dict((x['id'],x) for x in self.ENTITY_LIST2)

		for row in self.CONTROLLER.DATA.rows:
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
		##if hasattr(self._pageGui, 'tab_details') \
		##   and hasattr(self._pageGui.tab_details, 'GRID'):
		##	# goddamn cheap bugfix for loading thumbnails in secondary grid
		##	grids.append(self._pageGui.tab_details.GRID)
		##	detailsTabGrid = grids[-1]
		##...
		### goddamn cheap bugfix for loading thumbnails in secondary grid
		##detailsTabGrid.setThumbnail(None)


	def _emit_layoutChanged(self):
		self.__debug('')
		self.CONTROLLER.model().layoutChanged.emit()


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
		existing_rows = dict((int(ent['id']['value']), ent) for ent in self.data())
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
