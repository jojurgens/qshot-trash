from __future__ import print_function, division
from qshot.qsix import unicode, long
import time
import datetime as dt

import qshot
from qshot import loggers
from qshot import api, constants as c
import qshot.config as CONFIG
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.config.tasks as config_tasks
from . import taskwork as twread
from qshot.qsix import map2
PRTIME= loggers.print_timing

_NO_VALUE = qshot._NO_VALUE
import qshot.config.dbconfig as dconf

HRS_PER_DAY = 7.5 # dbconfig
_NO_TASKWORKS = {
	'remain1_days': 0,
	'remain1_hours': 0.0,
	'remain2_days': 0.0,
	'remain2_hours': 0,
	'remain_total_days': 0.0,
	'timelogs': [],
	'worked1_days': 0,
	'worked1_hours': 0.0,
	'worked2_days': 0.0,
	'worked2_hours': 0,
	'worked_total_days': 0.0
}
_TASKWORKS_MAX_TASKCOUNT = 1500

qshot._SPAGHETTI = 'Merge find_tasks and _fetch_linked_tasks'
def find_tasks(filters, limit=None, query_name='', use_seq_id=True):
	"""
	When fetching tasks as individual rows in the Task page, we use find_tasks()
	When fetching tasks for the task summary columns in the Asset, Seq and Shot pages,
	  we use fetch_linked_tasks()

	``use_seq_id`` is for an evil fucking bugfix
	"""
	if isinstance(filters, list):
		filters = {'conditions': {'conditions': filters, 'operator': 'all'}}
	else:
		filters = {
			'conditions': filters['conditions'],
			'dates':       filters.get('dates'),
			'text_search': filters.get('text_search')
		}

	tasks = api._gui_find('Task',
	                      caller='reader.find_tasks',
	                      query_name=query_name,
	                      **filters)
	if tasks:
		for t in tasks:
			if '_note_count' in t and 'note_count' not in t:
				t['note_count'] = sqh.json_decode(t['_note_count'], force_json=True)
			else:
				t['note_count'] = None
			t.update(_NO_TASKWORKS)

	if len(tasks) < _TASKWORKS_MAX_TASKCOUNT:
		tasks_by_linktype = {}
		for t in tasks:
			ltyp = t['link_type']
			tasks_by_linktype.setdefault(ltyp, [])
			tasks_by_linktype[ltyp].append(t)

		if tasks_by_linktype:
			for ltyp, tasks_of_type in tasks_by_linktype.items():
				if ltyp in ('stupid_tasknote_hack',):
					taskworks = {}
				else:
					taskworks, seqs_shots = twread.get_taskworks(ltyp, tasks_of_type, use_seq_id)
			if taskworks:
				if all([isinstance(k, (int, long)) for k in taskworks.keys()])\
				   and all([isinstance(k, (int, long)) for k in taskworks.keys()]):
					print('TaskWorks error on shot tasks')
					t.update(_NO_TASKWORKS)
				else:
					for id, yw in taskworks.items():
						#hours = [x['hours'] for x in yw if x['hours']]
						#print(id, sum(hours)/7.5, hours, )

						for t in tasks_of_type:
							taskworks_for_this_task = taskworks.get(t['id'], [])
							merged = twread._merge_qore_triptex_hours(t, taskworks_for_this_task,
																	  delete_none_asset_entries=use_seq_id)
							t.update(merged)
			else:
				t.update(_NO_TASKWORKS)

	return tasks

# unittest 78393
# Called by _TaskMixin.fetch_tasks
qshot._SPAGHETTI = 'Merge find_tasks and _fetch_linked_tasks'
COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR = 0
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

	# caller is expecting list of tasks to inject on each selected entity, so we
	# need to make sure that it returns something for every entity - even if nothing found
	tasks_by_entity = dict((x['id'], []) for x in entity_list)
	empty_return = {'tasks_by_entity': tasks_by_entity}

	if not entity_list:
		return empty_return

	if entity_list\
	   and (isinstance(entity_list[0], dict)\
	        or 'Entity' in unicode(entity_list[0])):
		ids = [int(x['id']) for x in entity_list]
	elif isinstance(entity_list[0], (int, long)):
		ids = map2(int, entity_list)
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
	             ids = ','.join(map2(str, ids)))
	query = query.replace('\n \n','\n')


	tm = time.time()
	tasks = api.execute_query(query, query_name = 'q::reader._fetch_linked_tasks #348239')
	if prnt:
		print('* Linked tasks query', round(time.time()-tm, 3))

	# Add some extra data to tasks - mostly stuff we won't bother to fetch from
	# the database since it's faster to add it manually
	# Fix 2022-08: Separate TaskWork stuff from bo0ring gui reader stuff

	if tasks:
		taskworks, shots_seqs = twread.get_taskworks(link_type, tasks)
		#id = [t['id'] for t in tasks if t['step']=='model']
		#tw = [tw['hours'] for tw in taskworks[304545]]
		#sum(tw) / 7.5
	entity_list = dict((x['id'],x) for x in entity_list)
	for t in tasks:
		parent_entity = entity_list[t[link_id_column]]
		if '_note_count' in t:
			note_count = sqh.json_decode(t['_note_count'], force_json=True)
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
		    link_type.lower()+'name': parent_entity['code'], # shotname, seqname, assetname etc
		})





		if COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR:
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

				merge_hours = twread._merge_qore_triptex_hours(t, task_timelogs,
														delete_none_asset_entries=False)
				t.update(merge_hours)
			else:
				# This is an older project with Tripletex tasks only
				# Add columns excpected by TaskSummary delegate
				whored, remaining = t['worked'] or 0, t['remaining'] or 0
				assert c.TASK_WORKED == 'worked_total_days'
				assert c.TASK_REMAIN == 'remain_total_days'
				ugly_merge_placeholder = {
					'timelogs':     [],
					'worked1_hours':      whored * 7.5,
					'worked2_hours':      whored * 7.5,
					'worked1_days':       whored,
					'worked2_days':       whored,
					#'worked_total_hours': whored * 7.5, # deprecated
					c.TASK_WORKED:        whored,
					#'remain_total_hours': remaining * 7.5, # deprecated
					c.TASK_REMAIN:        remaining
				}
				t.update(ugly_merge_placeholder)

		tasks_by_entity[parent_entity['id']].append(t)

		if inject:
			parent_entity['tasks'] = tasks_by_entity.get(parent_entity['id'], [])




	# And then the QClock/TaskWork ugliness...
	# DOING IT SECOND TIME WHILE TESTING - we\ll remove the above and only use
	# twread.inject_taskwork_dataI() once we're certain it's working
	twread.inject_taskwork_data(link_type, tasks, taskworks=None, shots_seqs=None,
								COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR=COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR)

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

def _fetch_more_taskdata(task_id):
	# called by task_summary.task_summary() > task_tooltip
	query = ('SELECT code, _metadata FROM `Task` WHERE id = %i ' % task_id)
	return api.execute_query(query)[0]

# 3.8
"""
def _extract_taskwork_metadata(row, inject=True):
	import json
	data = {'asset_id': None, 'asset_type': None, 'task_status': None}
	if row['_metadata']:
		metadata = json.loads(row['_metadata']) # TaskWork._metadata
		for k in data.keys():
			data[k] = metadata.pop(k, None) # TaskWork._metadata
		if inject:
			row['metadata'] = metadata # TaskWork._metadata
			row.update(data)
	return data
"""

def __count_notes(task_ids): # not in use
	api.execute_query('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')

