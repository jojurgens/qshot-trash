import qshot.api.find as api_find

def read():
	tasks = api_find.find('Task', projectname='hakkebakke')
	tasks = tasks.execute()

	tasks_by_asset = dict((t['asset_id'],{}) for t in tasks)
	buiff = []
	for t in tasks:
		if ':' in t['step']:
			tasks_by_asset[t['asset_id']][t['step']] = t
		else:
			buiff.append((t['step'],t))

	data = []
	for asset_id, taskdata in tasks_by_asset.items():
		collated_task = taskdata.values()[0]
		ras, lil, anim, ped = (collated_task.copy(),collated_task.copy(),
				               collated_task.copy(),collated_task.copy())
		ras['mapping'], lil['mapping'], anim['mapping'], ped['mapping'] = {},{},{},{}
		data.extend([ras, lil, anim, ped])

		for step, t in taskdata.items():
			for num, name, task in ((1,'Rasmus', ras), (2,'Liliana', lil),
						            (3,'Anim Supe', anim),  (4,'Pedri', ped)):
				entry = {'approved_by': name,
				         'id':      t['id'],
				         'status':  t['str%i' % num],
				         'comment': t['text%i' % num],
				         'date':    t['datetime%i' % num],
				         'mapping': {'status':  'str%i' % num,
				                     'date':    'datetime%i '% num,
				                     'comment': 'text%i' % num}}
				task[step+'-status'] = entry
				task['approved_by'] = name
				task['pivotGridMappingHackBang'] = name

##				task['approved_by']             = name
##				task[step+'-status']            = t['str%i'%num]
##				task[step+'-approval_date']     = t['datetime%i'%num]
##				task[step+'-approval_comment']  = t['text%i'%num]
##				task['pivotGridMappingHackBang'] = True
##				task['mapping'][step]  = {step: 'str%i'%num,
##								          step+'-approval_date': 'datetime%i'%num,
##								          step+'-approval_comment': 'text%i'%num}
	return data


def saveMultiFuckerHackBang(parentMenu, slectedRows, key, value):
	import qshot.api.db as db
	strColumns = {'Rasmus': 1, 'Liliana':2, 'Anim Supe': 3, 'Pedri': 4}
	#entities = [('Task', e.sourcedata['id']) for e in entities]
	data_by_entity = {}
	tasks = []
	update_rows = []
	for rowdata in slectedRows:
		# Since this is a pivot grid, the selected rows do not correspond to the
		# actual tasks we are saving
		task = rowdata[key]
		data_by_entity.setdefault(task['id'], {'id': task['id'],
		                                       '__source_row_id': rowdata['id'],
		                                       '__approver': rowdata['approved_by'],
		                                       'entity_type':'Task'})
		pivotColumn = strColumns[rowdata['approved_by']]
		data_by_entity[task['id']]['str%i'%pivotColumn] = value
		#update_rows.append((task['id'], task['id']
	tasks = db.batch_update('Task', data_by_entity.values())
	tasks = tasks['records']

	grid = parentMenu.parent().CONTROLLER.parent().daddy.GRID
	sourcedata  = parentMenu.parent().CONTROLLER.sourceData()
	updates = []
	for entry in data_by_entity.values():
		# Find row for each asset. We should expect one row for each approval user,
		# if they all have tasks.
		source_row_id = entry['__source_row_id']
		rows = grid.data().find('id', source_row_id)
		cell    = [cell for cell in rows if cell['approved_by'].value==entry['__approver']]
		rowdata = [e for e in sourcedata if e['id']==source_row_id]
		updates.append(entry)
	updates

	task_all_rows = rows = grid.data().find('id', record['id'])
	# damnit, I already did this somehwre, but forgot where
	loadedlist = grid.sourceData
	#step = key
	#grid.inject_task(tasks, step, 'status', tasks)

##	updates = []
##	for id, entry in data_by_entity.items():
##		entry['id'] = id
##		updates.append(entry)
##	data_by_entity
####	parentMenu.signal_command.emit('save_multiple_sep2014',
####		                           {'entities':entities,
####		                            'key':'str%i' % pivotColumn,
####		                            'value':value})