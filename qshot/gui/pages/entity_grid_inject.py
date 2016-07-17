# -*- coding: utf-8-*-

import time
import qshot
import qshot.api.entitylist as entitylist
from qshot.qt import QtGui, QtCore, Qt
from qshot.loggers import get_logname, register_logger
import qshot.config as CONFIG


class GridInject(object):
	__debug = register_logger(get_logname(__file__)+'.GridInject').debug

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		"""
		[({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'code', u'CODE'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'agency', u'AGENCY'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'client', u'PRODUCT'),
		 ({'code': u'elias', 'id': 1001L, 'type': 'Project'}, 'name', u'NAME')]
		"""
		self.__debug('INJECT_PROJECT_CHANGES_LALALA; %i rows' % len(changed))
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())

		for ID, key, value in changed:
			data = entities_by_id[ID['id']]
			data[key] = value
			if key=='path_thumbnail':
				key = 'thumbnail'
			row  = rows_by_id[int(ID['id'])]
			cell = row.rowGet(key)
			if cell:
				cell.inject(value, self.model())


##	def __INJECT_NEW_PROJECT_LALALA(self, new):
##		"""Egts all row data"""
##		self.__debug('__INJCT_NEW_PROJECT_LALALA; %i rows' % len(new))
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


	def insertGridRows(self, rows, scrollTo=True, highlight=None, selectRows=True):#, selectRows=False, highlight=0):
		# This really belongs to Controller, but various issues with grid having to
		# have loaded first and so on
		# Only used by ConfigPage, ProjectPage at this point
		self.__debug('')

		#import copy
		#rows = copy.deepcopy(rows) # seriously? NO, NIGGAH

		if not isinstance(rows, (list,tuple)):
			raise TypeError('39238: Expected list')

		if not all([type(x) is type(rows[0]) for x in rows]):
			raise TypeError('Elements of rows have different types')

		if any([isinstance(x, dict) for x in rows]):
			# hmmm... not sure at all here we should cast to Entity, bit do it here for now
			rows = [entitylist.dict_to_entity(x['entity_type'], x)
			        for x in rows]

		self._afterLoad(rows, inject=True, caller='Grid.insertGridRows',
		                emit_selection_changed=True, highlight=highlight,
		                selectRows=selectRows, scrollTo=scrollTo)
		self._emit_layoutChanged()

##		if scrollTo:
##			# todo: try to do this on first AND last row
##			# todo: Have a Controller.ensureVisible() method
##			self.view2().scrollTo(new_rows[0], QtGui.QAbstractItemView.EnsureVisible)

##		new_row_ids = [x['id'] for x in rows]
##		new_row_indexes = []
##		view = self.view2()
##		for modelIndex in view.getIndexes():
##			item = modelIndex.internalPointer()
##			#print "   item.get('id')['value']", item.get('id')['value'], item
##			if isinstance(item.get('id').get('value'), basestring):
##				print 'Warning: id is string'
##			itemId = item.get('id')
##			print item.get('id').get('value')
##			if item.get('id').get('value') in new_row_ids:
##				new_row_indexes.append(modelIndex)
##
##		if new_row_indexes:
##			view.selectRows(new_row_indexes)
##			view.scrollTo(new_row_indexes[0], QtGui.QAbstractItemView.EnsureVisible)


	def inject2(self, changed, load_id=None):
		"""load_progressively inject thumbnail - ONLY INJECTS THUMBNAIL

		[[25776, 'thumbnail', u"{'filmstrip_sizes': '320',  ..."],
		 [25905, 'thumbnail', u"{'filmstrip_sizes': '320', ..."],

		"""
		self.__debug('inject2; %i rows' % len(changed))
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

			for ID, key, value in changed:
				if not isinstance(ID, (int, long)):
					ID = ID['id']
				if ID not in entities_by_id:
					# this PROBABLY failed because grid has loaded new data, so this call is obsolete
					print 'Grid.inject2: obsolete data'
					return
				row_sourceData = entities_by_id[ID]
				# thumbnail temp hack here
				if key=='thumbnail':
					row_sourceData['_thumbnail'] = value
				else:
					row_sourceData[key] = value
				row  = rows_by_id[int(ID)]
				cell = row.rowGet(key)
				if cell:
					cell.inject(value, self.model())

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
		self.__debug('inject_task; %s %s %s (%s)' % (step, key, value, len(saved_tasks)))
		if any([isinstance(t, dict) for t in saved_tasks]):
			raise TypeError('Expected TaskEntity')

		if self.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		# Make dict TaskEnity's, keyed by id
		saved_tasks = dict((t['id'], t) for t in saved_tasks)

		# Inject values into existing tasks
		for e in self.CONTROLLER.sourceData():
			entity_tasks = e['tasks']

			if entity_tasks=='deferred_load':
				print "entity.tasks=='deferred_load'" # breakpoint 2016-06-15
				entity_tasks = e['_tasks']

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

					# Inject the updated task into grid cells for tasks that already exist
					# What if they're lazy (PlaceHolderCell)
					cell.inject(t, self.model(), highlight=False)

					if len(saved_tasks)>1:
						# If updating more than one row, color highlight the cells
						cell.highlightCell(self.model(), duration=0.5, blockSignals=True)
					del(saved_tasks[t['id']], t, row, cell, )

			# look for any new tasks
			displayed_tasks = [t['id'] for t in e['tasks']]

			for t in saved_tasks.values():
				primary_key = t['link_type'].lower()+'_id'
				entity = [e for e in self.ENTITY_LIST2 if e['id'] == t[primary_key]]

				if entity:
					entity[0]['tasks'].append(t)
					row = self.data().find_one('id', entity[0]['id'])

					# Get cells eagerly - which shouldnt be necessary, but
					# too much hassle otherwise
					cell = row.rowGetCell('task:'+step, eager=True)
					cell.inject(t, self.model())

		# hakke hack - also update date column - don't remember why
		if key.startswith('str'):
			#date = 'datetime'+key[-1]
			#hakke_date_hack.append(t[date]
			self.inject_update_records('datetime'+key[-1], saved_tasks)


	def inject_update_records(self, colname, records, update_others=True, highlight=False):
		'''Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		Used by right click solan shot menus
		'''
		# TODO: Move to Controller
		self.__debug('inject_update_records: %s %s' % (colname, len(records)))
		sourceData = self.CONTROLLER.sourceData()
		if self.ENTITY_LIST2 and self.ENTITY_LIST2 is not sourceData:
			_debug = self.ENTITY_LIST2, sourceData
			print 'WARNING 8751: Controller data mismatch'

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
					cell.inject(record[colname], self.model(), highlight=highlight)

				if update_others:
					# Look for any other cells that may have changed and update those.
					# This may happen if the record has changed in the database since
					# it was loaded in current grid, or with auto calculated fields (eg
					# cut_in/out>cut_length)
					# Note that we're only highlighting the cell that was explictely
					# altered; not those that may be updated automatically.
					for c in self.columns().getColumnNames():
						if c in entity and c in record\
						   and entity[c] != record[c]:
							cell = row.rowGet(c)
							if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
								continue
							cell.inject(record[c], self.model(), False)
							entity[c] = record[c]

##		if colname == 'tagstr':
##			txt = [x[colname] for x in records]
##			text = u', '.join(txt)
##			self.show_info_pXopup(text, closable=True)

	def _inject_versiondata(self, row, version):
		self.__debug('_inject_versiondata')
		try:
			if version:
				for k, cell in row.items():
					if k.startswith('Version>'):
						k = k.split('>')[1]
						cell.inject(version[k])
		except:
			pass

##	def get_shackalalcka(self, id):
##		rows_by_id     = dict((int(ent['id']['value']), ent) for ent in self.data())
##		if id not in data.keys():
##			return None, None, None, None
##			value = data.get(ent['id'], [])
##			#ent[key]= data.get(ent['id'], [])
##			row     = rows_by_id[ent['id']]
##			cell    = row.rowGet(key)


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
		self.__debug('inject_column %s: %i rows' % (key, len(data)))
		if key not in ('version_latest',
		               'tasks',
		               'assets',
		               'shot_count',
		               'location'):
			key # breakpoint

		rows_by_id = dict((row.rowGetCellValue('id'), row) for row in self.data())

		for ent in self.ENTITY_LIST2:
			ID = ent['id']
			if ID not in data.keys():
				print "Can't inject",ID
				continue
			if ID not in rows_by_id:
				# The entity we're supposed to inject into no longer exists
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				ID # breakpoint 2016-04-22
				continue

			value = data.get(ID, [])
			row     = rows_by_id[ID]
			if key=='tasks':
				cell = None
			else:
				cell = row.rowGetCell(key, None)

			if not cell and key != 'tasks':
				# If cell is None, we'll just assume that the row for given entity
				# has been removed - deal w later
				# Dont check for this in task summary columns, because the `tasks`
				# entry itself ha no column in the grtid
				try:
					print 'No cell for',ent
				except UnicodeEncodeError:
					pass
				continue

			# todo 2015-12-05 - how to know if we're setting a relationship column,
			# or just boring text/number/bool
			if not qshot.QGRID_ENTITY: # @ent_or_dict
				# Using plain dicts, not Entity - havent quite decided yet
				assert isinstance(ent, dict)
				ent[key]= data.get(ID)
			else:
				assert not isinstance(ent, dict)
				if key == 'tasks':
					ent.set_relationship_attr(key, data.get(ID), use_list=False)
				elif key == 'assets':
					ent.set_relationship_attr(key, data.get(ID),
						                      use_list=False, inject_hack_shit=True)
				else:
					ent[key]= data.get(ID)

			if CONFIG.VIEW_GROUPING and key=='version_latest' \
			   and ent['entity_type'] != 'Take':
				# grouping trouble #4934
				version = data.get(ID, [])
				cell.inject(version)
				if CONFIG.VERSIONS_IN_SHOTLIST:
					self._inject_versiondata(row, version)
			elif ent['entity_type'] == 'Take':
				# THIS IS BROKEN - or is it?
				cell.inject_take_shitbang(data.get(ID, []))
			# should we just disable this? doesnt work with assets
			##else:
			##	__current_value = row.rowGet(key)
			##	value = data.get(ID, [])
			##	row[key] = value

			if key=='tasks':
				# inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				row['titfuckers'] = value
				for task in row['titfuckers']:
					# Cant't be sure grid columns are defined for all tasks that
					# exist in db - so do nothing of no corresponding cell found
					taskcell = row.rowGet('task:'+task['step'], None)
					if taskcell:
						taskcell.setCellData(task)
			else:
				# If cell is None, we'll just assume that the row for given entity
				# has been removed - deal w later
				#print 'No cell for',ent
				cell.inject(value, self.model(), highlight)

		self._emit_layoutChanged()
		self.CONTROLLER.signal_injectedColumn.emit(key, data)


	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}


##	def inject_column_BETA_BITCH(self, key, data, load_id=None):
##		'''Applies updated data on specific columns, for example task and version
##		columns in shotlist.
##
##		Used all the time by:
##
##		  * Shot.version_latest
##		  * Task.version_latest
##		  tasks
##		'''
##		if key not in ('version_latest','tasks'):
##			key # breakpoint
##		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
##		#id = entities_by_id.keys()[0]
##		#assert entities_by_id[id]
##		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())
##		#print len(entities_by_id), len(rows_by_id), len(self.ENTITY_LIST2)
##		for e in self.ENTITY_LIST2:
##			e[key] = data.get(e['id'], [])
##			row = rows_by_id[e['id']]
##			cell = rows_by_id[e['id']].get(key)
##
##			row_values = [v for v in row.values() if v and not isinstance(v, basestring)]
##			if not row.values()[0] or isinstance(row.values()[0], basestring):
##				# todo 2.4 - why is row.values()[0] suddenly None on Asset page
##				print 'Asset 2.4 fuck'
##			if row_values[0]._rowSourceData is not e:
##				print 'data mismatch 3930'
##
##			if load_id and load_id != self.LOAD_ID:
##				print 'load_id mismatch 3930'
##
##			if CONFIG.VIEW_GROUPING and key=='version_latest' and e['entity_type'] != 'Take':
##				# grouping trouble #4934
##				version = data.get(e['id'], [])
##				cell.inject(version)
##				if CONFIG.VERSIONS_IN_SHOTLIST:
##					self._inject_versiondata(row, version)
##			elif e['entity_type'] == 'Take':
##				# THIS IS BROKEN - or is it?
##				cell.inject_take_shitbang(data.get(e['id'], []))
##			else:
##				__current_value = row.rowGet(key)
##				value = data.get(e['id'], [])
##				row[key] = value
##
##			if key=='tasks':
##				# inject the task values into each task cell. The display_value
##				# will only be set when requested by a delegate, but we need to
##				# set the value, in order for the sorting and grouping to work
##				for task in row['tasks']:
##					taskcell = row.rowGet('task:'+task['step'])
##					if taskcell:
##						taskcell.setCellData(task)
##
##			data = {}
##			print '.CONTROLLER.signal_injectedColumn 2015-02-06'
##		self.CONTROLLER.signal_injectedColumn.emit(key, data)