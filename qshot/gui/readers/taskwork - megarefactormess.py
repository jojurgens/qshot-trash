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

def inject_taskwork_data(link_type, tasks, taskworks=None, shots_seqs=None,
                         COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR=False, inject=True):
	if not MEGA_REFACTOR or (tasks and tasks[0]['projectname'] in OLD_TRIPLETEX_PROJECTS):
		return taskwork_legacy.inject_taskwork_data(**locals())
	"""
	main_task_keys = ['id', 'code', 'step', 'status', 'usernames', 'projectname', 'project_id', 'bid_days', 'days_adjust', 'remaining', 'worked', 'sequence_id',]
	main_task_keys = ['id',  'step', 'status', 'usernames',  'bid_days', 'days_adjust', 'remaining', 'worked']
	for t in tasks:
		print({k: t[k] for k in main_task_keys})
	# RESULT (abbreviated):
	{'id': 338182, 'step': 'anim', 'status': 'fin', 'usernames': 'Elisabeth.j', 'bid_days': 16.4444, 'days_adjust': None, 'remaining': 16.4444, 'worked': None}
	{'id': 372206, 'step': 'animcache', 'status': 'view', 'usernames': '', 'bid_days': None, 'days_adjust': None, 'remaining': None, 'worked': None}
	{'id': 372198, 'step': 'block', 'status': 'apr', 'usernames': '', 'bid_days': None, 'days_adjust': None, 'remaining': None, 'worked': None}
	{'id': 374595, 'step': 'cfx', 'status': 'wtg', 'usernames': '', 'bid_days': 0.142857, 'days_adjust': None, 'remaining': 0.142857, 'worked': None}
	{'id': 368855, 'step': 'comp', 'status': 'wtg', 'usernames': '', 'bid_days': 0.25, 'days_adjust': None, 'remaining': 0.25, 'worked': None}
	{'id': 376332, 'step': 'crowd', 'status': 'omt', 'usernames': '', 'bid_days': 0.0, 'days_adjust': None, 'remaining': 0.0, 'worked': None}
	{'id': 358545, 'step': 'editorial', 'status': 'apr', 'usernames': 'Fullgass-editorial', 'bid_days': None, 'days_adjust': None, 'remaining': None, 'worked': None}
	{'id': 358554, 'step': 'layout', 'status': 'apr', 'usernames': 'William K.', 'bid_days': 0.804167, 'days_adjust': None, 'remaining': 0.804167, 'worked': None}
	{'id': 367643, 'step': 'light', 'status': 'wtg', 'usernames': '', 'bid_days': 0.25, 'days_adjust': None, 'remaining': 0.25, 'worked': None}
	{'id': 373290, 'step': 'shottd', 'status': 'wtg', 'usernames': '', 'bid_days': 0.04, 'days_adjust': None, 'remaining': 0.04, 'worked': None}
	{'id': 372210, 'step': 'slaprender', 'status': 'view', 'usernames': '', 'bid_days': None, 'days_adjust': None, 'remaining': None, 'worked': None}
	{'id': 366190, 'step': 'vfx', 'status': 'omt', 'usernames': '', 'bid_days': None, 'days_adjust': None, 'remaining': None, 'worked': None}
	"""
	#main_task_keys = ['id',  'step', 'status', 'usernames',  'bid_days', 'days_adjust', 'remaining', 'worked']
	#for t in tasks:
	#	print({k: t.get(k) for k in main_task_keys})
	if not tasks:
		return
	if taskworks is None:
		taskworks, shots_seqs = get_taskworks(link_type, tasks)
	"""
	taskworks look like this
	{(5057, 'anim'): [
	    'date': datetime.date(2023, 12, 15), 'groupname': 'Elisabeth.j/sabeltann2/seq-anim', 'hours': 4.0, 'id': 154135, 'sequence_id': 5057,  'step': 'anim', 'task_id': 338179},
        'date': datetime.date(2023, 12, 18), 'groupname': 'Elisabeth.j/sabeltann2/seq-anim', 'hours': 6.5, 'id': 154455, 'sequence_id': 5057,  'step': 'anim', 'task_id': 338179}
		and tons more...],
    (5057, 'comp'): [...],
    (5057, 'layout'): [...],
    (5057, 'light'): [...],
    (5057, 'vfx'): [
	    {'asset_id': None, 'code': 'q001.0', 'comment': None, 'date': datetime.date(2024, 4, 5), 'groupname': 'Henrik.Dyrkorn/sabeltann2/seq-vfx', 'hours': 5.0, 'id': 167699, 'sequence_id': 5057, 'shot_id': None, 'step': 'vfx', 'task_id': 338313, 'username': 'Henrik.Dyrkorn'},
		{'asset_id': None, 'code': 'q001.0', 'comment': None, 'date': datetime.date(2024, 4, 4), 'groupname': 'Henrik.Dyrkorn/sabeltann2/seq-vfx', 'hours': 6.0, 'id': 167701, 'sequence_id': 5057, 'shot_id': None, 'step': 'vfx', 'task_id': 338313, 'username': 'Henrik.Dyrkorn'}}

	shots_seqs is dict  mapping shot ids to seq ids - {58959: 5057}
	"""
	result = {}
	for t in tasks:
		"""		if COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR:
			taskwork_keys = [
			    'remain1_days', 'remain1_hours', 'remain2_days', 'remain2_hours',
			    'remain_total_days', 'timelogs', 'worked1_days', 'worked1_hours',
			    'worked2_days', 'worked2_hours', 'worked_total_days'
			]
			orig_data = {k: t.pop(k) for k in taskwork_keys if k in t}
		"""

		if taskworks:
			if t['link_type'] in ('Asset', 'Sequence'):
				task_timelogs = taskworks.get(t['id'], [])
			else:
				"""
				# The timelogs are linked to sequence tasks, while here we're dealing
				# with tasks linked to shots. We need to find all corresponding shot
				# tasks for shots in each sequence
				# 3.10.1 - oh i dont know...
				## if t['shot_id'] not in shots_seqs:
				## 	print('inject_taskwork_data: Missing shot id %i (task %s)' % (t['shot_id'], t['code']))
				## 	continue # (t['entity']['sequence_id'], t['step']) in shots_seqs
				#sequence_id = shots_seqs[t['shot_id']] # dict saved above of shots/seqs
				sequence_id = t['entity']['sequence_id'] # did this change in qshot 3.10?
				"""
				#sequence_id = t['entity']['sequence_id'] # did this change in qshot 3.10?
				sequence_id = shots_seqs[t['shot_id']] # dict saved above of shots/seqs
				key = (sequence_id, t['step'])
				task_timelogs = taskworks.get(key, [])

			merge_hours = _merge_qore_triptex_hours(
				t, task_timelogs, delete_none_asset_entries=False
			)
			"""if COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR:
				if orig_data != merge_hours:
					qshot.RAISE_HELL('taskwork refactor fail, oh no')
					return"""

			if isinstance(t, dict):
				t.update(merge_hours)
			else:
				t._update_data(merge_hours)

			t['_goddamn_qore_tripletex_qclock_pain'] = merge_hours
			t['_goddamn_qore_tripletex_qclock_pain']['tripletex_placeholder'] = False

			result[t['id']] = {
			    'task': qshot._entity_hash(t),
			    'taskwork_data': merge_hours,
			    'placeholder': False
			}
		# old tripletex poop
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
				#'remain_total_hours': remaining * 7.5,# deprecated
				c.TASK_REMAIN:        remaining
			}
			if COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR:
				wrongnesses = []
				for k, v in ugly_merge_placeholder.items():
					if orig_data[k] != v:
						wrongnesses.append('* /*- / */ WRONK %s: %s: %s/%s' % (t['code'], k, orig_data[k], v))
						print(wrongnesses[-1])
					if wrongnesses:
						qshot.RAISE_HELL(str(wrongnesses))
						return

			if isinstance(t, dict):
				t.update(ugly_merge_placeholder)
			else:
				t._update_data(ugly_merge_placeholder)
			t['_goddamn_qore_tripletex_qclock_pain'] = ugly_merge_placeholder
			t['_goddamn_qore_tripletex_qclock_pain']['tripletex_placeholder'] = True

			result[t['id']] = {
			    'task': qshot._entity_hash(t),
			    'taskwork_data': ugly_merge_placeholder,
			    'placeholder': True
			}
	return result

def get_taskworks(link_type, tasks, use_seq_id=True):
	"""Fetches taskwork entries for a list of tasks and links them to the tasks

	For seqs/shots, the taskworks are actually linked to the sequence tasks
	For example this taskwork:
		{
			'date': datetime.date(2023, 12, 15),
			'groupname': 'Elisabeth.j/sabeltann2/seq-anim',
			'hours': 4.0,
			'id': 154135,
			'sequence_id': 5057,
			'task_id': 338179,
			'username': 'Elisabeth.j',
		}

	Will be linked to a task like this

	{
		'id': 338182,
		'step': 'anim',
		'status': 'fin',
		'usernames': 'Elisabeth.j',
		'bid_days': 16.4444,
		'days_adjust': None,
		'remaining': 16.4444,
		'worked': None,
	}

	But for gui display, we need to inject these taskworks into every shot task.
	When loading taskworks for
    """
	if not MEGA_REFACTOR or (tasks and tasks[0]['projectname'] in OLD_TRIPLETEX_PROJECTS):
		return taskwork_legacy.get_taskworks(**locals())

	if not tasks:
		return {}, None
	if link_type in ('Sequence', 'Asset', 'Qore'): # 3.10.1 - added Qore
		taskwork_query = (
		    'SELECT id, hours, comment, username, date, task_id'
		    ' FROM TaskWork WHERE task_id IN (%s)'
		    % ', '.join([ str(t['id']) for t in tasks])
		)
		taskworklist = api.execute_query(taskwork_query, query_name='q::reader._fetch_linked_tasks #32627')
		taskworks = {}
		for tw in taskworklist:
			taskworks.setdefault(tw['task_id'], [])
			taskworks[tw['task_id']].append(tw)
		return taskworks, None

	elif link_type=='Shot':
		"""
		taskworks, shots_seqs = get_seqshot_taskworks(tasks, use_seq_id)
		return (taskworks, shots_seqs)
	else:
		raise ValueError("Unknown task type: '%s'" % link_type)

	## pre 3.10.1
	#	if link_type!='Shot':
	#		link_type
	#	taskworks, shots_seqs = get_seqshot_taskworks(tasks, use_seq_id)
	#	return (taskworks, shots_seqs)

def get_seqshot_taskworks(tasks, use_seq_id=True):
		# This is insanely confusing, but it works and I'm too scared to refactor it.
		# Shot tasks in Qshot don't have any actual taskWorks - they are all
		# connected to the sequences. But we still want to display the taskworks
		# for that seq on all shot tasks. So we need to do multiple queries to
		# hook up the seq taskworks to the corresponding shot tasks.
	"""

	if MEGA_REFACTOR:
		# Reduce size of task dicts, for more readable error logs
		tasks = tasks[:]
		for i, tsk in enumerate(tasks):
			# id:int, shot_id:int, sewquence_id:int, code:str, step:str, projetname:str, project_id:int, shot_id:int
			tasks[i] = {
				k: tsk[k] for k in (
					'id', 'shot_id', 'code', 'step', 'projectname', 'project_id', 'shot_id')
			}


	# Gather steps used by the tasks, and the shots they link to
	steps = list(set(t['step'] for t in tasks))
	shot_ids = list(set(t['shot_id'] for t in tasks if t['shot_id']))

	if not shot_ids:
		return [], {}

	# I'm too busy and lazy to do this with a join query at the moment
	# so first get the seqs that these shots belomg to
	# Tasks are linked to shots through Task.shot_id.
	seq_shot_query = (
	    'SELECT sequence_id, id FROM Shot WHERE id IN (%s)'
	    % ', '.join(map(str, shot_ids))
	)
	seqs_shots = api.execute_query(seq_shot_query)

	# list of seq ids on the shots we just found
	seq_ids = list(set(
	    [str(s['sequence_id']) for s in seqs_shots if s['sequence_id']]
	))
	# dict of {shot_id: seq_id}
	shots_seqs = {
	    int(s['id']): int(s['sequence_id'] or 0) for s in seqs_shots
	}

	# Then get the seq tasks, since taskworks are connected to the seq tasks,
	# not the shot tasks that we are dealing with here
	# eg {'id': 157067, 'hours': 4.0, 'comment': None, 'username': 'David.b', 'date': datetime.date(2024, 1, 12), 'task_id': 341887, 'groupname': 'David.b/sabeltann2/seq-anim', 'step': 'anim', 'code': 'q042.0', 'sequence_id': 5088, 'asset_id': None, 'shot_id': None}
	seqtask_query = (
	    "SELECT id FROM task"
	    " WHERE sequence_id IN (%s) AND step IN ('%s')"
	    %  (", ".join(seq_ids), "', '".join(steps))
	)
	seqtasks = api.execute_query(seqtask_query, query_name = 'q::reader._fetch_linked_tasks #32628')
	if not seqtasks:
		return [], {}

	# And THEN get the taskworks linked to the seq_tasks
	taskwork_query = '\n\t'.join([
		"SELECT tw.id, tw.hours, tw.comment, tw.username, tw.date,",
		"tw.task_id, tw.groupname, tw.step, tw.code, t.sequence_id, t.asset_id, t.shot_id",
		"FROM TaskWork AS tw, Task AS t",
		" WHERE tw.task_id=t.id AND task_id IN (%s)",
	]) % ', '.join([str(t['id']) for t in seqtasks])
	seq_taskworks = api.execute_query(
	    taskwork_query, query_name = 'q::reader._fetch_linked_tasks #32627'
	)

	if qshot.DEBUGMODE:
		cgpt_query = funky_single_query(tasks, api)
		assert len(cgpt_query) == len(seq_taskworks)
		assert len(sorted([x['id'] for x in cgpt_query])) == len(sorted([x['id'] for x in seq_taskworks]))

	taskworks = {}

	# Organize taskworks in dict by sequence id
	for tl in seq_taskworks:
		key = (tl['sequence_id'], tl['step'])
		taskworks.setdefault(key, [])
		taskworks[key].append(tl)

	if not use_seq_id:
		qshot.RAISE_HELL('use_seq_id is False')
		# This is evil
		taskworks_by_seq_id = {}
		for task in tasks:
			task_id = task['id']
			shot_id = task['shot_id']
			seq_id = shots_seqs[shot_id]
			taskworks_on_current_seq_and_step = taskworks.get((seq_id, task['step']))
			if taskworks_on_current_seq_and_step:
				taskworks_by_seq_id[task_id] = taskworks_on_current_seq_and_step
		return taskworks_by_seq_id, None
	return taskworks, shots_seqs


def funky_single_query(tasks, api):
	"""
	Fetch taskworks linked to sequence tasks that are connected to the sequences
	of the shots associated with the given tasks, using a single SQL query.

	Returns taskworks and a dict mapping shot ids (extracted fron task.shot_id)
	  to sequence id - {shot.id: shot.sequence_id}
	"""
	# Extract unique steps and shot IDs from the provided tasks
	steps = list({t['step'] for t in tasks})
	shot_ids = [t['shot_id'] for t in tasks if t.get('shot_id')]

	if not shot_ids:
		return [], {}

	# Prepare SQL query parameters
	steps_str = "', '".join(steps)
	shot_ids_str = ', '.join(map(str, shot_ids))

	# Single SQL query to fetch all required taskworks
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
	print(query)

	# Execute the query and return the results
	seq_taskworks = api.execute_query(query)
	return seq_taskworks


def _merge_qore_triptex_hours(t, task_timelogs, delete_none_asset_entries=True):
	if not MEGA_REFACTOR or t['projectname'] in OLD_TRIPLETEX_PROJECTS:
		return taskwork_legacy._merge_qore_triptex_hours(**locals())
	# ..................................................................................
	total_bid = (t['bid_days'] or 0) + (t['days_adjust'] or 0)

	# old tripletex `worked` is given in days FOR FUCKS SAKE
	worked1_days = (t[c.TASK_OLDWORKED] or 0) # c.TASK_OLDWORKED = 'worked
	worked1_hours = worked1_days * HRS_PER_DAY # we need hours here for debug, usually it's 7.5

	remain1_days = total_bid - worked1_days # Just kill me now
	remain1_hours = remain1_days / HRS_PER_DAY # Alas, this fucktard column is in days as well


	if task_timelogs:
		# Qore tracks hours, not days - whereas that idiot Jurgens decided to
		# track work by days when he implemented tasks back on Knutsen 1
		worked2_hours = sum([tw['hours'] or 0 for tw in task_timelogs ])

		if t['link_type']=='Qore':
			remain2_hours = 0
		else:
			remain2_hours = (total_bid * HRS_PER_DAY) - worked2_hours

	else:
		worked2_hours = remain2_hours = 0

	worked2_days = worked2_hours / HRS_PER_DAY
	remain2_days = remain2_hours / HRS_PER_DAY

	worked_total_days = worked1_days + worked2_days
	remain_total_days = total_bid - worked_total_days

	if DEPRECATE_TRIPLETEX and not old_project:
		# Just making sure this stupid old worked column is dead
		assert worked1_days == 0


	loc = locals().copy()
	values = {k: loc[k] for k in loc
	          if k.startswith('worked') or k.startswith('remain')}

	# WHat the FUCK is this for?
	if delete_none_asset_entries and t['link_type'] not in ('Asset', 'Qore'): # FUCK ME
		for k in values:
			values[k] = 0
	values['timelogs'] = task_timelogs

	"""
	locals() abbreviated
	locals()
{'delete_none_asset_entries': False,
 'old_project': False,
 'remain1_days': 16.4444,
 'remain1_hours': 2.1925866666666667,
 'remain2_days': 3.0177333333333367,
 'remain2_hours': 22.633000000000024,
 'remain_total_days': 3.017733333333336,
 't': {'bid_days': 16.4444,
       'code': 'q001.0_s001.0_anim',
       'days_adjust': None,
 'task_timelogs': [
             {'id': 154135, 'hours': 4.0,  'date': datetime.date(2023, 12, 15), 'task_id': 338179,  'step': 'anim', 'code': 'q001.0', 'sequence_id': 5057, 'asset_id': None, 'shot_id': None},
			 etc
			 ],
'total_bid': 16.4444,
 'values': {'remain1_days': 16.4444,
            'remain1_hours': 2.1925866666666667,
            'remain2_days': 3.0177333333333367,
            'remain2_hours': 22.633000000000024,
            'remain_total_days': 3.017733333333336,
            'timelogs': `SAME AS task_timelogs ABOVE`,
            'worked1_days': 0,
            'worked1_hours': 0.0,
            'worked2_days': 13.426666666666666,
            'worked2_hours': 100.69999999999999,
            'worked_total_days': 13.426666666666666},
 'worked1_days': 0,
 'worked1_hours': 0.0,
 'worked2_days': 13.426666666666666,
 'worked2_hours': 100.69999999999999,
 'worked_total_days': 13.426666666666666}
	"""
	return values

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
