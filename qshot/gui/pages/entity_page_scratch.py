##def sync_selection(self, view, indexes):
##	#codes = [index.get('code') for index in indes]
##	ids = []
##	codes = [item.get('code').value for item in view.getSelectedItems()]
##	for x in self.page.ENTITY_LIST2:
##		if x['code'] in codes:
##			ids.append(x['id'])
##	self.page.GRID.view().blockSignals(1)
##	self.page.GRID.select_rows_by_id(ids)
##	self.page.GRID.view().blockSignals(0)


if 1:
	def inject_task(self, saved_tasks, step, key, value):
		task_records = []
		if self.page_type=='Task':
			if key=='artist':
				key = 'usernames'
			inject_update_records(self, key, saved_tasks)
		else:
			updated = []
			saved_tasks = dict((t['id'], t) for t in saved_tasks)
			highlight = len(saved_tasks)>1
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
						cell.inject(t, self.model(), highlight=highlight)
						del(saved_tasks[t['id']])

			# look for any new tasks
			displayed_tasks = [t['id'] for t in e['tasks']]
			for t in saved_tasks.values():
				#if t['link_type']=='Shot':
				primary_key = t['link_type'].lower()+'_id'
				entity = [e for e in self.ENTITY_LIST2 if e['id'] == t[primary_key]]
				if entity:
					entity[0]['tasks'].append(t)
					row = self.data().find_one('id', entity[0]['id'])
					cell = row['task:'+step]
					cell.inject(t, self.model())

# QEventDispatcherWin32::registerTimer: Failed to create a timer (The current process has used all of its system allowance of handles for Window Manager objects.)



	def inject_update_records(self, colname, records, update_others=True):
		'''Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.'''
		# TODO: Move to Controller

		#self.__debug('inject data; %s %s' % (id, value))
		sourceData = self.CONTROLLER.sourceData()
		if self.ENTITY_LIST2 and self.ENTITY_LIST2 is not sourceData:
			fuck_this = self.ENTITY_LIST2, sourceData
			print 'WARNING 8751: Controller data mismatch'

		for record in records:
			entity = [e for e in sourceData if e['id']==record['id']][0]
			row = self.data().find_one('id', record['id'])

			# first inject the actual cell that was changed
			entity[colname] = record[colname]
			cell = row.get(colname) # cell data
			cell.inject(record[colname], self.model(), highlight=False)

			if update_others:
				# Look for any other cells that may have changed and update those.
				# Note that we're only highlighting the cell that was explictely
				# altered; not those that may be updated automatically.
				# That may be lame, not sure
				for c in self.columns().getColumnNames():
					if c in entity and c in record\
					   and entity[c] != record[c]:
						cell = row.get(c) # cell data
						if cell._columnConfig.datatype in ('thumbnail','filmstrip'):
							continue
						cell.inject(record[c], self.model(), False)
						entity[c] = record[c]

		#value = changed_records[0][colname]
		#entity[colname] = value
		#cell['value'] = c['value_sort'] = c['value_edit'] = value
		#c['value_display'] = (unicode(value), '')[value is None]


##	def _after_data_changed(self, colname, value, changed_records):
##		'''Called by _on_data_edited, set_task_value,
##		set_task_comment_status, set_task_artist - after an edit has been
##		saved to the database'''

##		for record in changed_records:
##			inject_update_records(self, colname, changed_records)

##		if colname in ('cut_in', 'cut_out'):
##			duration = changed_records[0]['cut_duration']
##			inject('cut_duration', id, duration)
##			inject('seconds', id, h.sec2str(float(duration)/24, decimals=1, shortname=True))
##
##			row = self.data().find_one('id', id)
##			#shotdata['seconds'] = h.sec2str(float(shotdata['cut_duration']) / 24, shortname=True, decimals=1)
##
##			#if changed_records[0].cut_out < changed_records[0].cut_in:
##			wrong = changed_records[0].cut_out < changed_records[0].cut_in\
##				or changed_records[0].cut_duration < 0
##
##			for k in ('cut_in', 'cut_out', 'cut_duration'):
##				cell = self.data().find_one('id', id).get(k)
##				if wrong and cell['value'] is not None:
##					self.data().SET_COLOR_2('text', k, row, -1, Color2('red'))
##				else:
##					self.data().SET_COLOR_2('text', k, row, -1, None)

##		self._emit_layoutChanged()