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


##	def __INJECT_NEW_PROJECT_LALALA(self, new):
##		"""Egts all row data"""
##		self.__log.debug('__INJCT_NEW_PROJECT_LALALA; %i rows' % len(new))
##		if not isinstance(new, (list,tuple)):
##			raise TypeError('39238: Expected list')
##		self._afterLoad(new, inject=True,
##		                     caller='Grid.__INJCT_NEW_PROJECT_LALALA')
##		self._emit_layoutChanged()
##
##		rows = self.view().getRows()
##		new_rows = []
##
##		for row_index in rows:
##			item = row_index.internalPointer()
##			#print "   item.get('id')['value']", item.get('id')['value'], item
##			if isinstance(item.get('id')['value'], basestring):
##				print 'Warning: id is string'
##			if int(item.get('id')['value']) == int(new[0]['id']):
##				new_rows.append(row_index)
##		try:
##			self.view2().scrollTo(new_rows[0], QtGui.QAbstractItemView.EnsureVisible)
##		except Exception as err:
##			print err
##		self.view2().selectRows(new_rows)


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


	def inject2(self, changed, load_id=None):
		"""load_progressively inject thumbnail - ONLY INJECTS THUMBNAIL

		[[25776, 'thumbnail', u"{'filmstrip_sizes': '320',  ..."],
		 [25905, 'thumbnail', u"{'filmstrip_sizes': '320', ..."],

		"""
		self.__log.debug('inject2; %i rows' % len(changed))
		if changed and changed[0][1] not in ('thumbnail',):
			changed # breakpoint

		grids = [self]
		detailsTabGrid = None
		if hasattr(self._pageGui, 'tab_details') \
		   and hasattr(self._pageGui.tab_details, 'GRID'):
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			grids.append(self._pageGui.tab_details.GRID)
			detailsTabGrid = grids[-1]

		for grid in grids:
			entities_by_id = dict((int(e['id']),e) for e in grid.ENTITY_LIST2)
			if CONFIG.FASTGRID:
				rows_by_id = dict((row.rowGetCellValue('id'), row) for row in grid.data())
			else:
				rows_by_id     = dict((int(e['id']['value']),e) for e in grid.data())

			log_inject = True
			for ID, key, value in changed:
				if not isinstance(ID, (int, long)):
					ID = ID['id']
				if ID not in entities_by_id:
					# this PROBABLY failed because grid has loaded new data,
					# so this call is obsolete
					print 'Grid.inject2: obsolete data'
					return
				row_sourceData = entities_by_id[ID]
				# thumbnail temp hack here
				if key=='thumbnail':
					row_sourceData['_thumbnail'] = value
				else:
					row_sourceData[key] = value

				row  = rows_by_id[int(ID)]
				cell = row.rowGetCell(key)
				if cell:
					if cell._columnConfig.code=='PLACEHOLDER':
						row.rowSetStillLazyValueHack(ID, key, value)
					else:
						if cell.cellInject is None:
							print cell, 'cellInject is None'
						else:
							cell.cellInject(value, self.model(), False, log_inject)
							log_inject = False

		if detailsTabGrid:
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			detailsTabGrid.setThumbnail(None)

		self.CONTROLLER.signal_injectedColumn.emit('thumbnail', {})


	# TODO: Shouldnt need to eager load task cells when new tasks have been created
	def inject_task(self, saved_tasks, step, key, value):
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
		self.__log.debug('inject_task; %s %s %s (%s)' % (step, key, value, len(saved_tasks)))
		if any([isinstance(t, dict) for t in saved_tasks]):
			raise TypeError('Expected TaskEntity')

		if self.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		# Make dict TaskEnity's, keyed by id
		saved_tasks = dict((t['id'], t) for t in saved_tasks)

		# ----------------------------------------------------------------------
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
							cell = row.rowGetCell('task:'+step)

							if cell.__class__.__name__ == 'PlaceHolderCell': # fastgrid
								raise TypeError('PlaceHolderCell')

							# Inject the updated task into grid, and highlight if
							# more than one is being updated
							cell.cellInject(t, self.model(),
								            highlight=len(saved_tasks)>1,
								            log_inject=log_inject)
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
						parent_tasks[t['id']] = t
						parent['_tasks'] = parent_tasks
						#else:
						parent['_tasks'] = tasks
						row = self.data().find_one('id', parent['id'])
						cell = row.rowGetCell('task:'+step, eager=True)
						cell.cellInject(t, self.model(),
							            highlight=len(saved_tasks)>1,
							            log_inject=log_inject)
						log_inject = False
##						#parent_tasks = dict((t['id'],t) for t in parent['_tasks'])
##						#pare

##			for t in saved_tasks.values():
##				primary_key = t['link_type'].lower()+'_id'
##				entity = [e for e in self.ENTITY_LIST2 if e['id'] == t[primary_key]]
##				if entity:
##					entity[0]['tasks'].append(t)
##					row = self.data().find_one('id', entity[0]['id'])
##
##					# Get cells eagerly - which shouldnt be necessary, but
##					# too much hassle otherwise
##					cell = row.rowGetCell('task:'+step, eager=True)
##					cell.cellInject(t, self.model(), highlight=highlight,
##					                log_inject=log_inject)
##					log_inject = False

		update_existing_tasks()
		inject_new_tasks()

		# hakke hack - also update date column - don't remember why
		if key.startswith('str'):
			self.inject_update_records('datetime'+key[-1], saved_tasks)


	def inject_update_records(self, colname, records, update_others=True, highlight=False):
		'''Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		Used by right click solan shot menus
		'''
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

		"""
##		if colname == 'tagstr':
##			txt = [x[colname] for x in records]
##			text = u', '.join(txt)
##			self.show_info_pXopup(text, closable=True)"""


	def _inject_versiondata(self, row, version, log_inject=False):
		if log_inject:
			self.__log.debug('_inject_versiondata')
		#try:
		if version:
			for k, cell in row.items():
				if k.startswith('Version>'):
					k = k.split('>')[1]
					cell.cellInject(version[k], None, None, log_inject)

		"""
##	def get_shackalalcka(self, id):
##		rows_by_id     = dict((int(ent['id']['value']), ent) for ent in self.data())
##		if id not in data.keys():
##			return None, None, None, None
##			value = data.get(ent['id'], [])
##			#ent[key]= data.get(ent['id'], [])
##			row     = rows_by_id[ent['id']]
##			cell    = row.rowGet(key)
		"""


	def inject_column_2019(self, key, data, load_id=None, highlight=False):
		import entity_page_SCRATCH as scratch
		reload(scratch)
		scratch.inject_column_2019(self, key, data, load_id=None, highlight=False)

	def inject_column(self, key, data, load_id=None, highlight=False):
		'''Applies updated data on cells in one specific column, for example
		task or version columns in shotlist.

		Used all the time by:

		  * Shot.version_latest
		  * Task.version_latest
		  * Shot.assets
		  * Note open/close
		  * ScheduleBoard

		``key`` is code of column to be updated. ``data`` is dict ordered by entity id,
		with values to inject.
		For example: ``key = 'shot_count';  data = {5087: 4, 5089: 0, 5106: 10}``

		key = 'version_latest'
		data = {25773L: <VersionEntity q001.0_s001.0_comp_v002 (odd/46021)>,
                25774L: <VersionEntity q001.0_s002.0_comp_v002 (odd/46024)>,
				25776L: <VersionEntity q001.0_s004.0_comp_v003 (odd/46279)>,
				25905L: <VersionEntity q001.0_s001.5_comp_v001 (odd/45953)>,
				26293L: <VersionEntity q001.0_s005.0_comp_v001 (odd/47069)>}
		'''
		self.__log.debug('inject_column %s: %i rows' % (key, len(data)))
##		if key not in ('version_latest', 'tasks', 'assets', 'shot_count', 'location')\
##		   and not key.startswith('q'):
##			raise Exception('kaboohm')
		rows_by_id = dict((row.rowGetCellValue('id'), row) for row in self.data())

		log_inject = True
		for ent in self.ENTITY_LIST2:
			CODE, id =  ent['code'], ent['id']
			if qshot.QGRID_ENTITY:
				assert not isinstance(ent, dict)
			else:
				assert isinstance(ent, dict)

			if id not in data.keys():
##				warnings.warn(u"Nothing to inject for '%s' on %s %s/%s"
##			                  % (key, ent['entity_type'], ent['id'], ent['code']))
				continue

			if id not in rows_by_id:
				# The entity we're supposed to inject into no longer exists
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				# breakpoint 2016-04-22
				continue

			# The column data that we're injecting - for example a list of assets if injecting into Shot.assets
			inject_data = data.get(id, [])

			# The QGrid row we'll be injecting into
			row   = rows_by_id[id]
			assert isinstance(row, qgrid_data.Row)

			# The row's cell. This has to be eager loaded for now - which sucks.
			# We use the rowGetCellEager() method, in order to make it easier to find all usess easier
			cell  = row.rowGetCell(key, eager=False,
			                       caller="inject_column('%s')" % key,
			                       _thisShouldntHaveToBeEager=True)

			"""
			Delete cell's values, which will force QGrid to run setData again

			2016-09-17 - Okay, so inject the new values into corresponding entities.
			Most of the time with asset, version and task loading, this is all we
			need, since the cell's setData method will be called until the data has
			been injected, at which point the cell's value attributes will be set
			"""
			if cell and cell not in ('deferred_load', 'deferred_asset')\
			   and cell.__class__.__name__ != 'PlaceHolder':
				#print 'CLEAR CELL', str(cell).split(' ')[-1][:-1], cell.value
				for k in ('value','value_display','value_sort','value_edit'):
					cell.__dict__.pop(k, None)
				for k in cell.__dict__.keys():
					if k.startswith('value_'):
						raise Exception(k)
			# ent is from self.ENTITY_LIST2. This should be the same as row._rowSourceData, so just checkin'
			sourcedata = row._rowSourceData
			assert sourcedata['id'] == ent['id']
			assert sourcedata is ent
			assert ent['id'] in data

			if key=='tasks':
				for task in inject_data:
					if qshot.QGRID_ENTITY:
						ent.set_relationship_attr(key, inject_data, use_list=False)
					else:
						ent[key] = inject_data
				continue
			elif key=='assets':
				# only inject into entity, not cell
				# Need inject into cell, not really
				if qshot.QGRID_ENTITY:
					ent.set_relationship_attr(key, inject_data, use_list=False)
				else:
					ent[key] = inject_data
				continue

			else:
				if key != 'tasks':
					#sourcedata = row._rowSourceData
					#assert sourcedata['id'] == ent.id
					#assert sourcedata is ent
					#print 'Placeholder cell for %s on %s' % (key,ent)
					# just inject into source entity
					if ent['id'] in data:
						# stupid relation temp hac - this is done in a very difficult way in
						# order to debug shit properly
						if cell:
							cell.value = data[id]
						ent[key] = data[id]
					continue


			if CONFIG.VIEW_GROUPING and key=='version_latest' \
			   and ent['entity_type'] != 'Take':
				# grouping trouble #4934
				version = data.get(id, [])
				cell.cellInject(value, self.model(), highlight, log_inject)
				if CONFIG.VERSIONS_IN_SHOTLIST:
					self._inject_versiondata(row, version, log_inject=log_inject)
			elif ent['entity_type'] == 'Take':
				# THIS IS BROKEN - or is it?
				cell.inject_take_shitbang(data.get(ID, []), log_inject=log_inject)

			# Normally logging only the first call to inject methods
			log_inject = False

		""" 2.6.6
				if key=='tasks':
				# inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				row['tasks'] = value
				for task in row['tasks']:
					taskcell = row.get('task:'+task['step'])
					if taskcell:
						if log_inject:
							self.__debug('inject task')
						taskcell.set_data(task)
			else:
				cell.cellInject(value, self.model(), highlight, log_inject)
		"""
		self._emit_layoutChanged()
		self.CONTROLLER.signal_injectedColumn.emit(key, data)

	def _emit_layoutChanged(self):
		self.__debug('')
		self.CONTROLLER.model().layoutChanged.emit()


	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}