from __future__ import print_function, division
from qshot.qsix import map2
import datetime as dt

import qshot
from qshot import api, constants as c
from qshot import loggers
from . import taskwork_legacy

HRS_PER_DAY = 7.5 # dbconfig
MEGA_REFACTOR = True # qshot.DEBUGMODE
DEPRECATE_TRIPLETEX = MEGA_REFACTOR
OLD_TRIPLETEX_PROJECTS = (
		'knutsen', 'knutsen2', 'kutoppen', 'kutoppen2', 'big_buck_bunny', 'reven', 'elias',
		'sabeltann', 'kardemommeby', 'odd', 'aukrust_cg_assets', 'idun_mindre_sukker',
		'knerten5', 'traktorbanen', 'delete989898', 'qshot_test_project', 'heltsuper'
	)
OLD_POOPER = False
def inject_taskwork_data(
	    link_type, # type: str
	    tasks, # type: list[dict]
		taskworks=None,  # type: list[dict]
	    shots_seqs=None, # type: list[dict]
	):
	"""
    Fetches taskwork entries (timelogs) assoviated with given list of tasks and and injects
	the merged taskwork data back into the tasks.


    - **`link_type`** *(str)*:
         The type of entity the tasks are linked to. Can be `'Asset'`, `'Sequence'`, `'Shot'`, or `'Qore'`.
    - **`tasks`** *(list of dicts)*:
         A list of task dicts containing task information such as task id, step, status, bid days, etc.
    - **`taskworks`** *(dict, optional)*:
         Pre-fetched taskwork entries. If `None`, taskworks will be fetched fron the database.
    - **`shots_seqs`** *(dict, optional)*:
         A mapping of shot ids to sequence ids. If `None`, the function creates this mapping internally.

    Returns a dict where each key is a task id, and the value is a dict containing:
      - **`'task'`**: The updated task dict with merged taskwork data.
      - **`'taskwork_data'`**: The merged taskwork data for the task.
      - **`'placeholder'`**: A boolean indicating whether the taskwork data is a placeholder (always `False` in this implementation).

    **Example Usage:** ::


       # Example tasks (essential keys only)
       task = {
           'id': 338182,
           'step': 'anim',
           'status': 'fin',
           'usernames': 'Elisabeth.j',
           'bid_days': 16.4444,
           'days_adjust': None,
           'remaining': 16.4444,
           'shot_id': 58959,
		   etc...
       }

       # Example timelogs (taskwork entries)
       task_timelogs = [
           {'id': 154135, 'hours': 4.0, 'date': date(2023, 12, 15), 'task_id': 338182},
           {'id': 154455, 'hours': 6.5, 'date': date(2023, 12, 18), 'task_id': 338182},
       ]

       # Example task after merging in taskwork data
       resulting_task = {
           'id': 338182,
           etc...

           'worked2_hours': 10.5,      # Merged worked hours from timelogs
           'remain2_hours': 112.833,   # Remaining hours after accounting for worked hours
           'worked_total_days': 1.4,   # Worked hours in days format
           'remain_total_days': 15.04, # Remaining bid days
           'timelogs': task_timelogs   # Injected task timelogs
       }
	"""
	if not MEGA_REFACTOR or (tasks and tasks[0]['projectname'] in OLD_TRIPLETEX_PROJECTS):
		return taskwork_legacy.inject_taskwork_data(**locals())
	shots_seqs_passed = shots_seqs
	if not tasks:
		return
	if taskworks is None:
		taskworks, shots_seqs = get_taskworks(link_type, tasks)
		if OLD_POOPER:
			if shots_seqs_passed:
				assert shots_seqs == shots_seqs_passed
			elif link_type=='Shot':
				shots_seqs_passed
		else:
			shots_seqs = shots_seqs_passed

	result = {}
	for t in tasks:
		if taskworks:
			if t['link_type'] in ('Asset', 'Sequence'):
				task_timelogs = taskworks.get(t['id'], [])
			else:
				"""
				When loading taskworks for shots, we need to keep in mind that we
				dont't have actual taskworks on shot tasks (not at this point,
				anyway). We only log hours on a sequence basis, so the taskworks are
				linked to the sequence tasks

				For example, let's say we are injecting into a list of tasks that
				include tasks for some shots that belong to seq 776. The matching
				taskworks will have `sequence_id` 776, but the tasks we're injecting
				into only have the `shot_id`, NOT the `sequence_id`.

				To resolve this, we have the `shots_seqs` dict map shot_id >
				sequence_id for all shots covered in the list of tasks we were given.
				We then match sequence taskworks to shot tasks based on that.
				"""
				sequence_id = shots_seqs[t['shot_id']] # dict saved above of shots/seqs
				key = (sequence_id, t['step'])
				task_timelogs = taskworks.get(key, [])

			merge_hours = sum_hours(t, task_timelogs)
			"""
			if COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR:
				if orig_data != merge_hours:
					qshot.RAISE_HELL('taskwork refactor fail, oh no')
					return
			"""

			if isinstance(t, dict):
				t.update(merge_hours)
			else:
				t._update_data(merge_hours)

			result[t['id']] = {
			    'task': qshot._entity_hash(t),
			    'taskwork_data': merge_hours,
			    'placeholder': False
			}
	return result

def get_taskworks(link_type, tasks, use_seq_id=True, shots_seqs_passed=None):
	"""
	Fetches taskwork entries (timelogs) associated with a list of tasks
	and organizes them in a dict for easy access and linkage and returns...

	For `'Asset'`, `'Sequence'`, or `'Qore'` link types, taskworks are
	fetched directly based on task ids.

	For `'Shot'` link types, taskworks are linked to the sequence tasks.
	The function fetches sequence ids associated with the shots and then fetches taskworks
	linked to those sequence tasks. and returns a dict asx'pkajspdoijha[dc0ihadsmapping of shot ids to sequence ids

	- **`taskworks`** *(dict)*:
	     A dict where the key is either a task id or a tuple `(sequence_id, step)`,
	     depending on the link type, and the value is a list of taskwork entries (timelogs).
	- **`shots_seqs`** *(dict or None)*:
	     A mapping of shot ids to sequence ids if applicable; otherwise, `None`.
    """
	# FixMe: How things are returned from here is still a mess, but let everything
	# else settle cleaning up
	if not tasks:
		return {}, None

	if not MEGA_REFACTOR or (tasks and tasks[0]['projectname'] in OLD_TRIPLETEX_PROJECTS):
		return taskwork_legacy.get_taskworks(**locals())
	shots_seqs = None
	# Reduce size of task dicts, for more readable error logs
	tasks = tasks[:]
	for i, tsk in enumerate(tasks):
		tsk2 = {}
		for k in ('id', 'sequence_id', 'asset_id', 'code', 'step', 'projectname', 'project_id', 'shot_id'):
			if k in tsk:
				tsk2[k] = tsk[k]
			tasks[i] = tsk2
	# ..................................................................................


	if not MEGA_REFACTOR or (tasks and tasks[0]['projectname'] in OLD_TRIPLETEX_PROJECTS):
		return taskwork_legacy.get_taskworks(**locals())
	shots_seqs = None
	# Reduce size of task dicts, for more readable error logs
	tasks = tasks[:]
	for i, tsk in enumerate(tasks):
		tsk2 = {}
		for k in ('id', 'sequence_id', 'asset_id', 'code', 'step', 'projectname', 'project_id', 'shot_id'):
			if k in tsk:
				tsk2[k] = tsk[k]
			tasks[i] = tsk2
	# ..................................................................................

	if link_type in ('Sequence', 'Asset', 'Qore'): # 3.10.1 - added Qore
		taskwork_query = (
		    'SELECT id, hours, comment, username, date, task_id'
		    ' FROM TaskWork WHERE task_id IN (%s)'
		    % ', '.join([str(t['id']) for t in tasks])
		)
		taskworklist = api.execute_query(taskwork_query, query_name='q::reader._fetch_linked_tasks #32627')
		taskworks = {}
		for tw in taskworklist:
			taskworks.setdefault(tw['task_id'], [])
			taskworks[tw['task_id']].append(tw)
		return taskworks, None

	# ..................................................................................

	# Fetch shot taskworks - much more complicated than the above...

	# Gather steps used by the tasks, and the shots they link to
	steps = list(set(t['step'] for t in tasks))
	shot_ids = list(set(t['shot_id'] for t in tasks if t['shot_id']))

	if not shot_ids:
		return [], {}

	seq_taskworks = _taskworks_query(tasks, api)

##	if use_seq_id:
	taskworks = {}
	# Organize taskworks into dict by sequence id
	for tl in seq_taskworks:
		key = (tl['sequence_id'], tl['step'])
		taskworks.setdefault(key, [])
		taskworks[key].append(tl)

	if use_seq_id:
		return taskworks, shots_seqs
	else:
		# I seriously don't remember, but `use_seq_id` is False when
		# loading shot tasks in tasklist, like when called from `LinkedTasksTab.loadPanel`.
		# Won't risk cleaning that up until the dust has settled from the rest of this refactor
		if not shots_seqs:
			shots_seqs = shots_seqs_passed
		taskworks_by_seq_id = {}
		for task in tasks:
			task_id = task['id']
			shot_id = task['shot_id']
			seq_id = shots_seqs[shot_id]
			taskworks_on_current_seq_and_step = taskworks.get((seq_id, task['step']))
			if taskworks_on_current_seq_and_step:
				taskworks_by_seq_id[task_id] = taskworks_on_current_seq_and_step
		return taskworks_by_seq_id, None

def _taskworks_query(tasks, api):
	"""
	Fetch taskworks linked to sequence tasks that are connected to the sequences
	of the shots associated with the given tasks, using a single SQL query.

	Returns taskworks and a dict mapping shot ids (extracted fron task.shot_id)
	  to sequence id - {shot.id: shot.sequence_id}
	"""
	steps = list({t['step'] for t in tasks})
	shot_ids = [t['shot_id'] for t in tasks if t.get('shot_id')]

	if not shot_ids:
		return [], {}

	steps_str = "', '".join(steps)
	shot_ids_str = ', '.join(map(str, shot_ids))

	query = """
		SELECT
			tw.id, tw.hours, tw.comment, tw.username, tw.date,
			tw.task_id, tw.groupname, tw.step, tw.code,
			t.sequence_id, t.asset_id, t.shot_id
		FROM TaskWork AS tw
		JOIN Task AS t ON tw.task_id = t.id
		WHERE t.step IN ('{steps_str}')
		  AND t.sequence_id IN (
			  SELECT DISTINCT sequence_id
			  FROM Shot
			  WHERE id IN ({shot_ids_str})
		  )
	""".format(**locals())

	seq_taskworks = api.execute_query(query)
	return seq_taskworks


def sum_hours(t, task_timelogs, **swallow):
	total_bid = (t['bid_days'] or 0) + (t['days_adjust'] or 0)
	total_worked_hours = sum([tw['hours'] or 0 for tw in task_timelogs ])
	total_worked_days = total_worked_hours / HRS_PER_DAY
	total_remain_days = total_bid - total_worked_days

	return {
		'worked_total_days': total_worked_days,
		'remain_total_days': total_remain_days,
		'timelogs': task_timelogs
	}

def _extract_taskwork_metadata(row, inject=True):
	data = {}

	try:
		import json
		data = {'asset_id': None, 'asset_type': None, 'task_status': None}
		if row['_metadata']:
			metadata = json.loads(row['_metadata'])
			for k in data.keys():
				data[k] = metadata.pop(k, None)
			if inject:
				row['metadata'] = metadata
				row.update(data)
		if row['date']:
			row['year'] = row['date'].year
			row['month'] = row['date'].month
			row['week'] = row['date'].isocalendar()[1]
		else:
			row['year'] = 1940
			row['month'] = 13
			row['week'] = 53
	except:
		qshot.report_exception()

	return data
