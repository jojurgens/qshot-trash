import time
import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.loggers import get_logname, register_logger
import qshot.config as CONFIG


class GridInject(object):
	__debug = register_logger(get_logname(__file__)+'.GridInject').debug

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		self.__debug('INJECT_PROJECT_CHANGES_LALALA; %i rows' % len(changed))
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())

		for ID, key, value in changed:
			data = entities_by_id[ID['id']]
			data[key] = value
			if key=='path_thumbnail':
				key = 'thumbnail'
			row  = rows_by_id[int(ID['id'])]
			cell = row.get(key)
			if cell:
				cell.cellInject(value, self.model(), False, False)


	def INJECT_NEW_PROJECT_LALALA(self, new):
		self.__debug('INJECT_NEW_PROJECT_LALALA; %i rows' % len(new))
		if not isinstance(new, (list,tuple)):
			raise TypeError('39238: Expected list')
		self._afterLoad(new, inject=True,
		                     caller='Grid.INJECT_NEW_PROJECT_LALALA')
		self._emit_layoutChanged()

		rows = self.view().getRows()
		new_rows = []

		for row_index in rows:
			item = row_index.internalPointer()
			#print "   item.get('id')['value']", item.get('id')['value'], item
			if isinstance(item.get('id')['value'], basestring):
				print 'Warning: id is string'
			if int(item.get('id')['value']) == int(new[0]['id']):
				new_rows.append(row_index)
		try:
			self.view2().scrollTo(new_rows[0], QtGui.QAbstractItemView.EnsureVisible)
		except Exception as err:
			print err
		self.view2().selectRows(new_rows)


	def inject2(self, changed, load_id=None):
		'''load_progressively inject thumbnail - ONLY INJECTS THUMBNAIL'''
		self.__debug('inject2; %i rows' % len(changed))
		if changed and changed[0][1] not in ('thumbnail',):
			changed # breakpoint

		grids = [self]
		if hasattr(self.DADDY, 'tab_details') \
		   and hasattr(self.DADDY.tab_details, 'GRID'):
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			grids.append(self.DADDY.tab_details.GRID)

		for grid in grids:
			entities_by_id = dict((int(e['id']),e) for e in grid.ENTITY_LIST2)
			rows_by_id     = dict((int(e['id']['value']),e) for e in grid.data())
			log_inject = True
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
				cell = row.get(key)
				if cell:
					cell.cellInject(value, self.model(), False, log_inject)
				log_inject = False

		if hasattr(self.DADDY, 'tab_details') \
		   and hasattr(self.DADDY.tab_details, 'GRID'):
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			self.DADDY.tab_details.setThumbnail(None, secretArgument=938398383)

		self.CONTROLLER.signal_injectedColumn.emit('thumbnail', {})


	def inject_task(self, saved_tasks, step, key, value):
		self.__debug('inject_task; %s %s %s (%s)' % (step, key, value, len(saved_tasks)))
		if step and not isinstance(step, basestring):
			step = str(step)
		task_records = []
		if self.page_type=='Task':
			if key=='artist':
				key = 'usernames'
			self.inject_update_records(key, saved_tasks)
		else:
			updated = []
			saved_tasks = dict((t['id'], t) for t in saved_tasks)
			highlight = len(saved_tasks)>1
			log_inject = True
			for e in self.CONTROLLER.sourceData():
				# if updating more than one row, color highlight the cells
				for t in e['tasks']:
					if t['id'] in saved_tasks:
						#task_records.append([e['id'], t])
						if key=='artist':
							t['usernames'] = saved_tasks[t['id']]['usernames']
						else:
							t[key] = value

						row = self.data().find_one('id', e['id'])
						cell = row['task:'+step]

						# inject the updated task into grid, and highlight if
						# more than one is being updated
						cell.cellInject(t, self.model(), highlight=highlight,
						                log_inject=log_inject)
						del(saved_tasks[t['id']])
						log_inject = False

			# look for any new tasks
			log_inject = True
			displayed_tasks = [t['id'] for t in e['tasks']]
			for t in saved_tasks.values():
##				if t['link_type']=='Shot':
				primary_key = t['link_type'].lower()+'_id'
				entity = [e for e in self.ENTITY_LIST2 if e['id'] == t[primary_key]]
				if entity:
					entity[0]['tasks'].append(t)
					row = self.data().find_one('id', entity[0]['id'])
					cell = row['task:'+step]
					cell.cellInject(t, self.model(), highlight=highlight,
					                log_inject=log_inject)


	def inject_update_records(self, colname, records, update_others=True, highlight=False):
		'''Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		Used by
		  save_multiple_sep2014
		  right click solan shot menus
		  inject_task
		  Grid._after_data_changed (which is called by _on_data_edited, set_task_value,
		                            set_task_comment_status, set_task_artist)
		'''
		# TODO: Move to Controller
		self.__debug('inject_update_records: %s %s' % (colname, len(records)))
		sourceData = self.CONTROLLER.sourceData()
		if self.ENTITY_LIST2 and self.ENTITY_LIST2 is not sourceData:
			_debug = self.ENTITY_LIST2, sourceData
			print 'WARNING 8751: Controller data mismatch'
			
		if not sourceData:
			# ImageViewer is probably showing a previously loaded item
			return
		
		log_inject = True
		for record in records:
			entity = [e for e in sourceData if e['id']==record['id']][0]
			row = self.data().find_one('id', record['id']) # WHAT THE FUCK - NOOOOOO

			# Inject the actual cell that was changed
			entity[colname] = record[colname]
			cell = row.get(colname) # cell data
			if cell:
				cell.cellInject(record[colname], self.model(), highlight, log_inject)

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
						cell = row.get(c) # cell data
						if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
							continue
						cell.cellInject(record[c], self.model(), highlight, log_inject)
						entity[c] = record[c]
			log_inject = False

		if not highlight:
			self.model().layoutChanged.emit()


##		if colname == 'tagstr':
##			txt = [x[colname] for x in records]
##			text = u', '.join(txt)
##			self.show_info_popup(text, closable=True)

	def _inject_versiondata(self, row, version, log_inject=False):
		#import qshot.scratch
		#reload(qshot.scratch)
		#qshot.scratch._inject_versiondata(self, row, version)
		if log_inject:
			self.__debug('_inject_versiondata')
		#try:
		if version:
			for k, cell in row.items():
				if k.startswith('Version>'):
					k = k.split('>')[1]
					cell.cellInject(version[k], None, None, log_inject)

##	def get_shackalalcka(self, id):
##		rows_by_id     = dict((int(ent['id']['value']), ent) for ent in self.data())
##		if id not in data.keys():
##			return None, None, None, None
##			value = data.get(ent['id'], [])
##			#ent[key]= data.get(ent['id'], [])
##			row     = rows_by_id[ent['id']]
##			cell    = row.get(key)


	def inject_column(self, key, data, load_id=None, highlight=False, ignore_errors=False):
		'''Applies updated data on specific columns, for example task and version
		columns in shotlist.

		Used all the time by
		  * Shot.version_latest
		  * Task.version_latest
		  * Shot.assets
		  * Note open/close
		  * ScheduleBoard

		``key`` is code of column to be updated. ``data`` is dict ordered by entity id,
		with values yto inject.
		For example::

		   >>> key
		   'shot_count'
		   >>> data
		   {5087: 4, 5089: 0, 5106: 10}
		'''
		self.__debug('inject_column %s: %i rows' % (key, len(data)))
		if key not in ('version_latest','tasks', 'assets', 'shot_count', 'location', 'closed'):
			key # breakpoint
		rows_by_id     = dict((int(ent['id']['value']), ent) for ent in self.data())

		log_inject = True
		for ent in self.ENTITY_LIST2:
			ID = ent['id']
			if ID not in data.keys():
				continue
			value = data.get(ID, [])
			row     = rows_by_id[ID]
			cell    = row.get(key)
			if not cell and key!='tasks':
				# notebranch
				if not ignore_errors:
					raise Exception('No cell found for column %s' % key)
				continue
			ent[key]= data.get(ID)

			if row.values()[0]._rowSourceData is not ent:
				warnings.warn('data mismatch 3930') # breakpoint 2015-08-21

			if load_id and load_id != self.LOAD_ID:
				warnings.warn('load_id mismatch 3930')

			if CONFIG.VIEW_GROUPING and key=='version_latest' and ent['entity_type'] != 'Take':
				# grouping trouble #4934
				version = data.get(ID, [])
				cell.cellInject(value, self.model(), highlight, log_inject)
				if CONFIG.VERSIONS_IN_SHOTLIST:
					self._inject_versiondata(row, version, log_inject=log_inject)
			elif ent['entity_type'] == 'Take':
				# THIS IS BROKEN - or is it?
				cell.inject_take_shitbang(data.get(ID, []), log_inject=log_inject)
# should we just disable this? it cocks up assets
##			else:
##				__current_value = row.get(key)
##				value = data.get(ID, [])
##				row[key] = value

			if key=='tasks':
				# inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				row['tasks'] = value
				for task in row['tasks']:
					step = task['step']
					for name in ['task:'+step, 'task:%s.status_changed'%step,
					             'task:%s.status_changed_by'%step]:
						taskcell = row.get(name)
						if taskcell:
							if log_inject:
								self.__debug('inject task')
							taskcell.set_data(task)
			else:
				cell.cellInject(value, self.model(), highlight, log_inject)

			# Normally logging only the first call to inject methods
			log_inject = False

		self._emit_layoutChanged()
		self.CONTROLLER.signal_injectedColumn.emit(key, data)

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
			self.inject_column(k, values, ignore_errors=True)
