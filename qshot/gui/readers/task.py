from __future__ import print_function, division
from qshot.qsix import unicode, long
import time
import datetime as dt

import qshot
from qshot import loggers
from qshot import api, constants as c
import qshot.sql.helpers as sqh
from . import taskwork as twread
from qshot.qsix import map2

HRS_PER_DAY = 7.5  # dbconfig
_NO_TASKWORKS = {
    'remain_total_days': 0.0,
    'timelogs': [],
    'worked_total_days': 0.0,
}
_TASKWORKS_MAX_TASKCOUNT = 15000 # dbconfig

qshot._SPAGHETTI = 'Merge find_tasks and _fetch_linked_tasks'


def find_tasks(filters, limit=None, query_name='', use_seq_id=True, shots_seqs_passed=None, api2=False):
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
			'conditions':  filters['conditions'],
			'dates':       filters.get('dates'),
			'text_search': filters.get('text_search')
		}

	tasks = api._gui_find(
		'Task',
		caller='reader.find_tasks',
		query_name=query_name,
		api2=api2,
		**filters
	)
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

		# Fetch taskworks, one linktype at a time (Asset, Seq etc)
		for link_type in tasks_by_linktype.keys():
			if ltyp in ('stupid_tasknote_hack',):
				taskworks = {}
			else:
				taskworks, seqs_shots = twread.get_taskworks(
					ltyp, tasks_by_linktype[link_type], use_seq_id, shots_seqs_passed
				)
			if taskworks:
				for t in tasks_by_linktype[link_type]:
					taskworks_for_this_task = taskworks.get(t['id'], [])
					merged_hours = twread.sum_hours(
						t, taskworks_for_this_task,
						delete_none_asset_entries=use_seq_id
					)
					t.update(merged_hours)
			else:
				t.update(_NO_TASKWORKS)

	return tasks

# unittest 78393
# Called by _TaskMixin.fetch_tasks
qshot._SPAGHETTI = 'Merge find_tasks and _fetch_linked_tasks'
COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR = 0

def fetch_linked_tasks(
	    link_type, # type: str
	    entity_list, # type: list[dict]
	    step = None, # type: str | list[str]
	    status = None, # type: str | list[str]
	    user = None, # NOT USED
	    inject = False,
	    columns = None, # type: str | list[str]
	    caller = '',
	    prnt = False,
	    _return_locals = False
	):
	# type: (...) -> dict
	#if _return_locals:
	#	qshot.RAISE_HELL('_return_locals')
	tm = time.time()

	# caller is expecting list of tasks to inject on each selected entity, so we
	# need to make sure that it returns something for every entity - even if nothing found
	tasks_by_entity = dict((x['id'], []) for x in entity_list)
	empty_return = {'tasks_by_entity': tasks_by_entity}

	if not entity_list:
		return empty_return

	if entity_list and (
		isinstance(entity_list[0], dict)
		or 'Entity' in unicode(entity_list[0])
	):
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
		columns = (
			'id, code, step, status, usernames, %s, status_changed,'
			' status_changed_by, _note_count, projectname, project_id,'
			' bid_days, days_adjust, %s, %s'
			% (link_id_column, c.TASK_OLDREMAIN, c.TASK_OLDWORKED)
		)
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

	query = (
		'SELECT {columns} '
		'\n FROM `Task`'
		'\n WHERE retired = 0'
		'\n {step}'
		'\n {status}'
		'\n AND {link_id_column} IN ({ids}) ORDER BY code').format(
			columns = columns,
			step = step,
			status = status,
			link_id_column = link_id_column,
			ids = ','.join(map2(str, ids))
	)
	query = query.replace('\n \n','\n')
	"""
	query = (
	    select(columns)
	    .where(
	        and_(
	            Task.c.retired == 0,
	            Task.c.step.in_(step) if isinstance(step, (list, tuple)) else Task.c.step == step,
	            Task.c.status.in_(status) if isinstance(status, (list, tuple)) else Task.c.status == status,
	            Task.c[link_id_column].in_(ids)
	        )
	    )
	.order_by(Task.c.code)

	api.find(
		'Task', [
			['step', 'is', step],
			['status', 'is', status],
			[link_id_column, 'is', ids],
		],
		columns=[x.strip() for x in columns.split(',')]
	).print_query()
	"""

	tm = time.time()
	tasks = api.execute_query(query, query_name = 'q::reader._fetch_linked_tasks #348239')
	if prnt:
		print('* Linked tasks query', round(time.time()-tm, 3))

	# Add some extra data to tasks - mostly stuff we won't bother to fetch from
	# the database since it's faster to add it manually
	# Fix 2022-08: Separate TaskWork stuff from bo0ring gui reader stuff

##	if tasks:
##		taskworks, shots_seqs = twread.get_taskworks(link_type, tasks)
##		#id = [t['id'] for t in tasks if t['step']=='model']
##		#tw = [tw['hours'] for tw in taskworks[304545]]
##		#sum(tw) / 7.5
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

		tasks_by_entity[parent_entity['id']].append(t)

		if inject:
			parent_entity['tasks'] = tasks_by_entity.get(parent_entity['id'], [])

	# And then the QClock/TaskWork ugliness...
	# DOING IT SECOND TIME WHILE TESTING - we\ll remove the above and only use
	# twread.inject_taskwork_dataI() once we're certain it's
	if link_type=='Shot':
		# taskwork reader needs to know seq/shot ids, so pass them from here to avoid extra query
		shots_seqs = {s['id']: s['sequence_id'] for s in entity_list.values()}
	else:
		shots_seqs = None
	twread.inject_taskwork_data(
		link_type, tasks, shots_seqs=shots_seqs,
	)

	for id in entity_list.keys():
		if id not in tasks_by_entity:
			tasks_by_entity[id] = []

	result = {
		'data':     tasks,
		'columns':  columns,
		'querystr': query,
		'timing':   time.time()-tm,
		'date':     dt.datetime.now(),
		'count':    len(tasks),
		'hello':    '093kspuja',
		'tasks_by_entity': tasks_by_entity
	}
	return result

def _fetch_more_taskdata(task_id):
	# called by task_summary.task_summary() > task_tooltip
	query = 'SELECT code, _metadata FROM `Task` WHERE id = %i ' % task_id
	return api.execute_query(query)[0]
