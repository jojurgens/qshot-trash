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
		if not taskdata:
			continue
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


def setApproval(parentMenu, slectedRows, key, value):
	import qshot.api.db as db
	strColumns = {'Rasmus': 1, 'Liliana':2, 'Anim Supe': 3, 'Pedri': 4}
	#entities = [('Task', e.sourcedata['id']) for e in entities]
	data_by_entity = {}
	tasks = []
	update_statuses = []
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
		update_statuses.append({'id': task['id'],
		                        'source_row_id': rowdata['id'],
		                        'approved_by': rowdata['approved_by'],
		                        'entity_type':'Task',
		                        'key': parentMenu.columnConfig.code,
		                        'value': value})
	tasks = db.batch_update('Task', data_by_entity.values())
	parentMenu.signal_command.emit('updateStatusColumn',
	                               {'update_statuses': update_statuses})