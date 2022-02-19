from __future__ import print_function, division
import time
import datetime as dt

import qshot
from qshot import api, constants as c
import qshot.config as CONFIG
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.config.tasks as config_tasks
from qshot import loggers
PRTIME= loggers.print_timing

_NO_VALUE = qshot._NO_VALUE
import qshot.config.dbconfig as dconf

HRS_PER_DAY = 7.5 # dbconfig


# diff anchors -------------------------------------------------------------
if 1:
	def GET_FUCKSHIT(entity_type, project, filters,
	                 step = '',
	                 limit = None,
	                 caller = '',
	                 query_name = ''):
		caller += 'reader.GET_FUCKSHIT > '
		return result

def get_fmhours_normalized(filters):
	pass

def get_dbconfig(filters):
	query = 'SELECT * FROM Config WHERE retired=0'
	"""
	predicates = []
	if filters and filters.get('text'):
		if filters['column']:
			predicates.append("%s LIKE '%%%s%%'" % (filters['column'], filters['text']))
		else:
			for k in ('projectname','category','code','description','value'):
				predicates.append("%s LIKE '%%%s%%'" % (k, filters['text']))
			#query += ' OR '.join(predicates)
	if predicates:
		query += ' AND ' +  ' OR '.join(predicates)

	data = api.execute_query(query)
	for d in data:
		d['entity_type'] = 'Config'
	"""
	return data


def get_seqnames(project, task_status='',
                 order_by='code', show_omit=False):
	pass # diff anchor

if __name__=='__main__':
	get_seqnames({'id': 1003})

# end of diff anchors -------------------------------------------------------

# unittest 78393
# Called by _TaskMixin.fetch_tasks


qshot._SPAGHETTI = 'Merge find_tasks and _fetch_linked_tasks'
def find_tasks(filters, limit=None, query_name=''):
	"""
	When fetching tasks as individual rows in the Task page, we use find_tasks()
	When fetching tasks for the task summary columns in the Asset, Seq and Shot pages,
	  we use fetch_linked_tasks()
	"""
	if isinstance(filters, list):
		filters = {'conditions': {'conditions': filters, 'operator': 'all'}}
	else:
		filters = {'conditions': filters['conditions'],
			       'dates':       filters.get('dates'),
			       'text_search': filters.get('text_search')}

	tasks = api._gui_find('Task',
	                      caller='reader.find_tasks',
	                      query_name=query_name,
	                      **filters)
	# limit query
	##	if limit and taskquery.count > limit:
	##		taskquery.count.limit(limit)
	##		taskquery.count._queryset.query.count()
	tm = time.time()

	if tasks:
		tasks_by_linktype = {}
		for t in tasks:
			if '_note_count' in t:
				t['note_count'] = (eval(t['_note_count'])
				                   if t['_note_count'] else None)
			else:
				t['note_count'] = None

			ltyp = t['link_type']
			tasks_by_linktype.setdefault(ltyp, [])
			tasks_by_linktype[ltyp].append(t)

		for ltyp, tasks_of_type in tasks_by_linktype.items():
			if ltyp in ('stupid_tasknote_hack', 'Shot'):
				taskworks = {}
			else:
				taskworks, _ = _get_taskworks(ltyp, tasks_of_type)

				if False and link_type in ('Sequence', 'Asset'): # diff anchor
					taskwork_query = ('SELECT id, hours, comment, username, date, task_id'
									  ' FROM TaskWork WHERE task_id IN (%s)'
									  % ', '.join([ str(t['id']) for t in tasks]))
					taskworklist = api.execute_query(taskwork_query, query_name='q::reader._fetch_linked_tasks #32627')
					taskworks = {}
					for tw in taskworklist:
						taskworks.setdefault(tw['task_id'], [])
						taskworks[tw['task_id']].append(tw)
					return taskworks, None
				elif False:
					shots_seqs, taskworks = _get_seqshot_taskworks(tasks)
					return (taskworks, shots_seqs)

			for t in tasks_of_type:
				taskworks_for_this_task = taskworks.get(t['id'], [])
				merged = _merge_qore_triptex_hours(t, taskworks_for_this_task)
				t.update(merged)

	return tasks

# unittest 78393
# Called by _TaskMixin.fetch_tasks
qshot._SPAGHETTI = 'Merge find_tasks and _fetch_linked_tasks'
def fetch_linked_tasks(link_type,
					   entity_list,
					   step = None,
					   status = None,
					   user = None,
					   inject = False,
					   columns = None,
					   caller = '',
					   prnt = False,
					   _return_locals = False):
	# used by EntityGrid._load_progressively()
	tm = time.time()

	# caller is expecting list of tasks to inject on each selected entity, so we need to make sure that it returns something for every entity - even if nothing found
	tasks_by_entity = dict((x['id'], []) for x in entity_list)
	empty_return = {'tasks_by_entity': tasks_by_entity}

	if not entity_list:
		return empty_return
	if caller not in ('_TaskMixin.fetch_tasks','PageGrid._loadTasks',
	                  'Gid._loadProgressively',
	                  'conform.load_edl._load_tasks',
	                  '_loadProgressively (instaLoadTasks)'):
		caller # breakpoint 2015-04-27

	if entity_list\
	   and (isinstance(entity_list[0], dict)\
	        or 'Entity' in unicode(entity_list[0])):
		ids = [int(x['id']) for x in entity_list]
	elif isinstance(entity_list[0], (int, long)):
		ids = map(int, entity_list)
	else:
		raise TypeError('entity_list must be dict, EntityList, list of entities or ids')

	if inject:
		for e in entity_list:
			e['tasks'] = []
	if not ids:
		return empty_return
	del empty_return

	link_id_column = '%s_id' % link_type.lower()

	if columns=='all':
		columns = '*'
	elif isinstance(columns, (list,tuple)) and columns:
		columns = ','.join(columns)
	elif not columns:
		columns = ('id, code, step, status, usernames, %s, status_changed,'
		           ' status_changed_by, _note_count, projectname,'
		           ' bid_days, days_adjust, %s, %s'
		           % (link_id_column, c.TASK_OLDREMAIN, c.TASK_OLDWORKED))
		if link_type=='Shot':
			columns += ', sequence_id'

	if step is not None:
		if isinstance(step, (list,tuple)):
			step = 'AND step in (%s)' % ("'" + "', '".join(step) + "'")
		else:
			step = "AND step = '%s'" % step
	else:
		step = ''

	if status is not None:
		if isinstance(status, (list,tuple)):
			status = 'AND status in (%s)' % ("'" + "', '".join(status) + "'")
		else:
			status = "AND status = '%s'" % status
	else:
		status = ''

	query = ('SELECT {columns} '
	         '\n FROM `Task`'
	         '\n WHERE retired = 0'
	         '\n {step}'
	         '\n {status}'
	         '\n AND {link_id_column} IN ({ids}) ORDER BY code').format(
	             columns = columns,
	             step = step,
	             status = status,
	             link_id_column = link_id_column,
	             ids = ','.join(map(str, ids)))
	query = query.replace('\n \n','\n')
	tm = time.time()
	tasks = api.execute_query(query, query_name = 'q::reader._fetch_linked_tasks #348239')
	if prnt:
		print('* Linked tasks query', round(time.time()-tm, 3))

	if tasks:
		taskworks, shots_seqs = _get_taskworks(link_type, tasks)
		if False and link_type in ('Sequence', 'Asset'): # diff anchor
			taskwork_query = ('SELECT id, hours, comment, username, date, task_id'
							  ' FROM TaskWork WHERE task_id IN (%s)'
							  % ', '.join([ str(t['id']) for t in tasks]))
			taskworklist = api.execute_query(taskwork_query,
											 query_name='q::reader._fetch_linked_tasks #32627')
			taskworks = {}
			for tw in taskworklist:
				taskworks.setdefault(tw['task_id'], [])
				taskworks[tw['task_id']].append(tw)
			return taskworks, None
		elif False:
			shots_seqs, taskworks = _get_seqshot_taskworks(tasks)
			return (taskworks, shots_seqs)

	entity_list = dict((x['id'],x) for x in entity_list)
	for t in tasks:
		parent_entity = entity_list[t[link_id_column]]
		if '_note_count' in t:
			note_count = (eval(t['_note_count'])
			              if t['_note_count'] else None)
		else:
			note_count = None

		t.update({
		    'entity_type': 'Task',
		    'hello':       '393012',
		    'note_count':   note_count,
		    'projectname':  parent_entity['projectname'],
		    'project':      parent_entity['project'],
		    'link_type':    link_type,
		    'entity':       parent_entity,
		    #'link_id':      parent_entity['id'],
		    link_type.lower()+'name': parent_entity['code'], # shotname, seqname, assetname etc
		    #'------891st34---'+link_type.lower(): parent_entity # shot, sequence, asset, etc
		})
		if taskworks:
			if t['link_type'] in ('Asset', 'Sequence'):
				task_timelogs = taskworks.get(t['id'], [])
			else:
				# The timelogs are linked to sequence tasks, while here we're dealing
				# with tasks linked to shots. We need to find all corresponding shot
				# tasks for shots in each sequence
				sequence_id = shots_seqs[t['shot_id']] # dict saved above of shots/seqs
				key = (sequence_id, t['step'])
				task_timelogs = taskworks.get(key, [])

			merge_hours = _merge_qore_triptex_hours(t, task_timelogs)
			t.update(merge_hours)
		else:
			# 2020-02
			# This is an older task with Tripletex days only
			# Add columns excpected by TaskSummary delegate
			whored, remaining = t['worked'] or 0, t['remaining'] or 0
			ugly_merge_placeholder = {
			    'timelogs':     [],
			    'worked1_hours':      whored * 7.5,
			    'worked2_hours':      whored * 7.5,
			    'worked1_days':       whored,
			    'worked2_days':       whored,
			    'worked_total_hours': whored * 7.5,
			    'worked_total_days':  whored,
			    'remain_total_hours': remaining * 7.5,
			    'remain_total_days':  remaining
			}
			t.update(ugly_merge_placeholder)

		#tasks_by_entity.setdefault(parent_entity['id'], [])
		tasks_by_entity[parent_entity['id']].append(t)

		if inject:
			parent_entity['tasks'] = tasks_by_entity.get(parent_entity['id'], [])

	for id in entity_list.keys():
		if id not in tasks_by_entity:
			tasks_by_entity[id] = []

	result = {'data':     tasks,
	          'tasks_by_entity': tasks_by_entity,
	          'columns':  columns,
	          'querystr': query,
	          'timing':   time.time()-tm,
	          'date':     dt.datetime.now(),
	          'count':    len(tasks),
	          'hello':    '093kspuja'

		}
	return result

def _get_taskworks(link_type, tasks):
	if not tasks:
		return {}, None
	if link_type in ('Sequence', 'Asset'):
		taskwork_query = ('SELECT id, hours, comment, username, date, task_id'
		                  ' FROM TaskWork WHERE task_id IN (%s)'
		                  % ', '.join([ str(t['id']) for t in tasks]))
		taskworklist = api.execute_query(taskwork_query, query_name='q::reader._fetch_linked_tasks #32627')
		taskworks = {}
		for tw in taskworklist:
			taskworks.setdefault(tw['task_id'], [])
			taskworks[tw['task_id']].append(tw)
		return taskworks, None
	else:
		shots_seqs, taskworks = _get_seqshot_taskworks(tasks)
		return (taskworks, shots_seqs)

def _get_seqshot_taskworks(tasks):
	# taskworks are linked to seqs, so we need an extra query here, damnit
	steps = list(set(t['step'] for t in tasks))
	shot_ids = list(set(t['shot_id'] for t in tasks))

	# I'm too busy and lazy to do this with a join query at the moment
	# so first get the seqs that these shots
	seq_shot_query = ('SELECT sequence_id, id FROM Shot WHERE id IN (%s)'
					  % ', '.join(map(str, shot_ids)))
	seqs_shots = api.execute_query(seq_shot_query)
	seq_ids = list(set([str(s['sequence_id']) for s in seqs_shots]))
	shots_seqs = {s['id']: s['sequence_id'] for s in seqs_shots}

	# Then get the seq tasks, since timelogs are connected to the seq tasks,
	# not the shot tasks that we are dealing with here
	#taskwork_query = ("SELECT id, hours, comment, username, date, task_id"
	#				  " FROM TaskWork WHERE sequence_id IN (%s) AND step IN ('%s')"
	#				  %  (", ".join(seq_ids), "', '".join(steps)))
	seqtask_query = ("SELECT id FROM task"
					 " WHERE sequence_id IN (%s) AND step IN ('%s')"
					  %  (", ".join(seq_ids), "', '".join(steps)))
	seqtasks = api.execute_query(seqtask_query,
								 query_name = 'q::reader._fetch_linked_tasks #32628')
	if not seqtasks:
		return [], {}

	taskwork_query = ("SELECT tw.id, tw.hours, tw.comment, tw.username, tw.date,"
					  " tw.task_id, tw.groupname, tw.step, tw.code, t.sequence_id"
					  " FROM TaskWork AS tw, Task AS t"
					  " WHERE tw.task_id=t.id AND task_id IN (%s)"
					  %  ', '.join([str(t['id']) for t in seqtasks]))
	seq_timelogs = api.execute_query(taskwork_query,
									 query_name = 'q::reader._fetch_linked_tasks #32627')

	taskworks = {}
	for tl in seq_timelogs:
		key = (tl['sequence_id'], tl['step'])
		taskworks.setdefault(key, [])
		taskworks[key].append(tl)
	return shots_seqs, taskworks




def _merge_qore_triptex_hours_on_linked_tasks(t, task_timelogs):
	"""
	This code is a bucket of evil, due to the change from Tripletex to Qore
	for logging hours in 2021. We need to display data from Tripletex on
	older projects, from Triplete AND Qore on Kardemommeby, and then from
	Qore only on newer projects.
	"""
	worked1 = (t['worked'] or 0) * HRS_PER_DAY
	if 1:#task_timelogs:
		worked2 = sum([(tw['hours'] or 0) for tw in task_timelogs])
		remain2_days = (t['bid_days'] or 0) + (t['days_adjust'] or 0) - ((worked1 + worked2) / 7.5)
		values = {
			'timelogs':     task_timelogs,
			'worked1_hours': worked1,
			'worked2_hours': worked2,
			'worked1_days': worked1 / HRS_PER_DAY,
			'worked2_days': worked2 / HRS_PER_DAY,
			'worked_total_hours': worked1 + worked2,
			'worked_total_days': (worked1 + worked2) / HRS_PER_DAY5,
			'remain_total_hours': remain2_days * HRS_PER_DAY,
			'remain_total_days': remain2_days}
	##else:
	##	worked2 = worked1
	##	remain2_days = (t['remaining'] or 0)# / 7.5
	##	values = {
	##		'timelogs':     task_timelogs,
	##		'worked1_hours': worked1,
	##		'worked2_hours': worked2,
	##		'worked1_days': worked1 / 7.5,
	##		'worked2_days': worked2 / 7.5,
	##		'worked_total_hours': worked1 + worked2,
	##		'worked_total_days': (worked1 + worked2) / 7.5,
	##		'remain_total_hours': remain2_days * 7.5,
	##		'remain_total_days': remain2_days}
	return values
#_merge_taskwork_data = _merge_qore_triptex_hours_on_linked_tasks

def _merge_taskwork_data(t, task_timelogs):
	# dev version, master version above is newer (I think)
	qshot.RAISE_HELL('_merge_taskwork_data')
	worked1 = (t['worked'] or 0) * HRS_PER_DAY
	if 1:#task_timelogs:
		worked2 = sum([(tw['hours'] or 0) for tw in task_timelogs])
		remain2_days = (t['bid_days'] or 0) + (t['days_adjust'] or 0) - ((worked1 + worked2) / HRS_PER_DAY)
		values = {
			'timelogs':     task_timelogs,
			'worked1_hours': worked1,
			'worked2_hours': worked2,
			'worked1_days': worked1 / HRS_PER_DAY,
			'worked2_days': worked2 / HRS_PER_DAY,
			'worked_total_hours': worked1 + worked2,
			'worked_total_days': (worked1 + worked2) / HRS_PER_DAY,
			'remain_total_hours': remain2_days * HRS_PER_DAY,
			'remain_total_days': remain2_days}
	##else:
	##	worked2 = worked1
	##	remain2_days = (t['remaining'] or 0)# / HRS_PER_DAY
	##	values = {
	##		'timelogs':     task_timelogs,
	##		'worked1_hours': worked1,
	##		'worked2_hours': worked2,
	##		'worked1_days': worked1 / HRS_PER_DAY,
	##		'worked2_days': worked2 / HRS_PER_DAY,
	##		'worked_total_hours': worked1 + worked2,
	##		'worked_total_days': (worked1 + worked2) / HRS_PER_DAY,
	##		'remain_total_hours': remain2_days * HRS_PER_DAY,
	##		'remain_total_days': remain2_days}
	return values

def _merge_qore_triptex_hours(t, task_timelogs):
	"""Custom solution osed by export_tasks.py"""
	total_bid = t['bid_days'] or 0 + (t['days_adjust'] or 0)

	# old tripletex `worked` is given in days FOR FUCKS SAKE
	worked1_days = (t[c.TASK_OLDWORKED] or 0)
	worked1_hours = worked1_days * HRS_PER_DAY # we need hours here for debug
	remain1_days = total_bid - worked1_days # Just kill me now
	remain1_hours = remain1_days / HRS_PER_DAY # Alas, this fucktard column is in days as well

	if task_timelogs:
		# While with the funcky new Arntzen system, we have hours - since we
		# track hours, not days in Qore. Just too bad that idiot Jurgens
		# decided to track work by days back on Knutsen 1
		worked2_hours = sum([tw['hours'] or 0 for tw in task_timelogs ])
		remain2_hours = (total_bid * HRS_PER_DAY) - worked2_hours
	else:
		worked2_hours = remain2_hours = 0

	worked2_days = worked2_hours / HRS_PER_DAY
	remain2_days = remain2_hours / HRS_PER_DAY

	worked_total_days = worked1_days + worked2_days
	remain_total_days = total_bid - worked_total_days

	loc = locals().copy()
	values = {k: loc[k] for k in loc
	          if k.startswith('worked') or k.startswith('remain')}
	if t['link_type']!='Asset':
		for k in values:
			values[k] = 0
	values['timelogs'] = task_timelogs
	#values['timelogs'] = 'task_timelogs'
	return values

def _fetch_more_taskdata(task_id):
	# called by task_summary.task_summary() > task_tooltip
	query = ('SELECT code, _metadata FROM `Task` WHERE id = %i ' % task_id)
	return api.execute_query(query)[0]

def _extract_taskwork_metadata(row, inject=True):
	## qshot.RAISE_HELL('hey yous') used by qclock
	import json
	data = {'asset_id': None, 'asset_type': None, 'task_status': None}
	if row['_metadata']:
		metadata = json.loads(row['_metadata'])
		for k in data.keys():
			data[k] = metadata.pop(k, None)
		if inject:
			row['metadata'] = metadata
			row.update(data)
	return data

def __count_notes(task_ids): # not in use
	api.execute_query('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')

