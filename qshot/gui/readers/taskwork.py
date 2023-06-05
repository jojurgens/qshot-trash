from __future__ import print_function, division
from qshot.qsix import map2
import datetime as dt

import qshot
from qshot import api, constants as c
from qshot import loggers
PRTIME= loggers.print_timing

HRS_PER_DAY = 7.5 # dbconfig


def inject_taskwork_data(link_type, tasks, taskworks=None, shots_seqs=None,
                         COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR=False, inject=True):
	if not tasks:
		return
	if taskworks is None:
		taskworks, shots_seqs = get_taskworks(link_type, tasks)
	result = {}
	for t in tasks:
		if COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR:
			taskwork_keys = ['remain1_days', 'remain1_hours', 'remain2_days', 'remain2_hours',
		                     'remain_total_days', 'timelogs', 'worked1_days', 'worked1_hours',
		                     'worked2_days', 'worked2_hours', 'worked_total_days']

			orig_data = {k: t.pop(k) for k in taskwork_keys if k in t}
		if taskworks:

			if t['link_type'] in ('Asset', 'Sequence'):
				task_timelogs = taskworks.get(t['id'], [])
			else:
				# The timelogs are linked to sequence tasks, while here we're dealing
				# with tasks linked to shots. We need to find all corresponding shot
				# tasks for shots in each sequence
				# 3.10.1 - oh i dont know...
				"""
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

			merge_hours = _merge_qore_triptex_hours(t, task_timelogs,
				                                    delete_none_asset_entries=False)
			if COMPLETELY_FORGOT_TO_FINISH_THIS_REFACTOR:
				if orig_data != merge_hours:
					qshot.RAISE_HELL('taskwork refactor fail, oh no')
					return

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
						# KARDEMOMME WRONKNESSES (probably Tripletex something, i dont give a fuck)
						# z-test_model: worked2_days: 0.0/1.5
						# z-test_model: worked2_hours: 0/11.25
						# tommy_shapes: worked2_days: 0.0/1.63
						# tommy_shapes: worked2_hours: 0/12.225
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
	if not tasks:
		return {}, None
	if link_type in ('Sequence', 'Asset', 'Qore'): # 3.10.1 - added Qore
		taskwork_query = ('SELECT id, hours, comment, username, date, task_id'
		                  ' FROM TaskWork WHERE task_id IN (%s)'
		                  % ', '.join([ str(t['id']) for t in tasks]))
		taskworklist = api.execute_query(taskwork_query, query_name='q::reader._fetch_linked_tasks #32627')
		taskworks = {}
		for tw in taskworklist:
			taskworks.setdefault(tw['task_id'], [])
			taskworks[tw['task_id']].append(tw)
		return taskworks, None

	elif link_type=='Shot':
		# 3.10.1
		taskworks, shots_seqs = get_seqshot_taskworks(tasks, use_seq_id)
		return (taskworks, shots_seqs)
	else:
		raise ValueError("Unknown task type: '%s'" % link_type)

	## pre 3.10.1
	#else:
	#	if link_type!='Shot':
	#		link_type
	#	taskworks, shots_seqs = get_seqshot_taskworks(tasks, use_seq_id)
	#	return (taskworks, shots_seqs)

def get_seqshot_taskworks(tasks, use_seq_id=True):
	# This is isnanely confusing, but it works and I'm too scared to refactor
	# it Shot tasks in Qshot don't have any actual taskWorks - they are all
	# connected to the sequences. But we still want to display the taskworks
	# for that seq on all shot tasks. So we need to do multiple queries to
	# hook up the seq taskworks to the corresponding shot tasks.

	steps = list(set(t['step'] for t in tasks))
	"""
	shot_ids = list(set(t['shot_id'] for t in tasks if t['shot_id']))
	if not shot_ids:
		return {}, {}
	"""

	shot_ids = list(set(t['shot_id'] for t in tasks))

	# I'm too busy and lazy to do this with a join query at the moment
	# so first get the seqs that these shots
	seq_shot_query = ('SELECT sequence_id, id FROM Shot WHERE id IN (%s)'
					  % ', '.join(map2(str, shot_ids)))
	seqs_shots = api.execute_query(seq_shot_query)
	seq_ids = list(set([str(s['sequence_id']) for s in seqs_shots]))
	shots_seqs = {int(s['id']): int(s['sequence_id'] or 0) for s in seqs_shots}

	# Then get the seq tasks, since taskworks are connected to the seq tasks,
	# not the shot tasks that we are dealing with here
	seqtask_query = ("SELECT id FROM task"
					 " WHERE sequence_id IN (%s) AND step IN ('%s')"
					  %  (", ".join(seq_ids), "', '".join(steps)))
	seqtasks = api.execute_query(seqtask_query,
								 query_name = 'q::reader._fetch_linked_tasks #32628')
	if not seqtasks:
		return [], {}

	taskwork_query = (
	    '\n\t'.join((
	        "SELECT tw.id, tw.hours, tw.comment, tw.username, tw.date,",
	        "tw.task_id, tw.groupname, tw.step, tw.code, t.sequence_id, t.asset_id, t.shot_id",
	        "FROM TaskWork AS tw, Task AS t",
	        " WHERE tw.task_id=t.id AND task_id IN (%s)"#,"AND t.step='anim'"
	    )) %  ', '.join([str(t['id']) for t in seqtasks]))
	seq_taskworks = api.execute_query(taskwork_query,
									 query_name = 'q::reader._fetch_linked_tasks #32627')

	taskworks = {}

	for tl in seq_taskworks:
		key = (tl['sequence_id'], tl['step'])
		taskworks.setdefault(key, [])
		taskworks[key].append(tl)

	if not use_seq_id:
		# This is evil
		taskworks_by_seq_id = {}
		for task in tasks:
			task_id = task['id']
			shot_id = task['shot_id']
			seq_id = shots_seqs[shot_id]
			taskworks_on_current_seq_and_step = taskworks.get((seq_id, task['step']))
			if taskworks_on_current_seq_and_step:
				#taskworks_by_seq_id.setdefault(task_id, [])
				#taskworks_by_seq_id[task_id].append(taskworks_on_current_seq_and_step)
				taskworks_by_seq_id[task_id] = taskworks_on_current_seq_and_step
			#matching_taskwork = taskworks[(seq_id, task['step'])]
			#taskworks_by_task_id.setdefault(task['id'], [])
			#taskworks_by_task_id[task_id].append()
		return taskworks_by_seq_id, None
	return taskworks, shots_seqs


##def _merge_qore_triptex_hours_on_linked_tasks(t, task_timelogs,
##											  qore_can_go_fuck_itself=False):
##	'''
##	This code is a bucket of evil, due to the change from Tripletex to Qore
##	for logging hours in 2021. We need to display data from Tripletex on
##	older projects, from Tripletex AND Qore on Kardemommeby, and then from
##	Qore only on newer projects.
##	'''
##	if not qore_can_go_fuck_itself:
##		qshot.RAISE_HELL('oh yes it can')
##	worked1 = (t['worked'] or 0) * HRS_PER_DAY
##	if 1:#task_timelogs:
##		worked2 = sum([(tw['hours'] or 0) for tw in task_timelogs])
##		remain2_days = (t['bid_days'] or 0) + (t['days_adjust'] or 0) - ((worked1 + worked2) / 7.5)
##		values = {
##			'timelogs':     task_timelogs,
##			'worked1_hours': worked1,
##			'worked2_hours': worked2,
##			'worked1_days': worked1 / HRS_PER_DAY,
##			'worked2_days': worked2 / HRS_PER_DAY,
##			'worked_total_hours': worked1 + worked2,
##			'worked_total_days': (worked1 + worked2) / HRS_PER_DAY,
##			'remain_total_hours': remain2_days * HRS_PER_DAY,
##			'remain_total_days': remain2_days}
##	return values

def _merge_qore_triptex_hours(t, task_timelogs, delete_none_asset_entries=True):
	total_bid = (t['bid_days'] or 0) + (t['days_adjust'] or 0)

	# old tripletex `worked` is given in days FOR FUCKS SAKE
	worked1_days = (t[c.TASK_OLDWORKED] or 0)
	worked1_hours = worked1_days * HRS_PER_DAY # we need hours here for debug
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

	loc = locals().copy()
	values = {k: loc[k] for k in loc
	          if k.startswith('worked') or k.startswith('remain')}

	# WHat the FUCK is this for?
	if delete_none_asset_entries and t['link_type'] not in ('Asset', 'Qore'): # FUCK ME
		for k in values:
			values[k] = 0
	##else:
	##	debugCrap = _merge_qore_triptex_hours_on_linked_tasks(t, task_timelogs,
	##														  qore_can_go_fuck_itself=True)
	##	pissPunk = values.copy()
	##	for dear, god in [('remain_total_days',  'remain_total_days'),
	##					  ('remain_total_hours', 'remain2_hours'),
	##					  ('worked1_hours', 'worked1_hours'),
	##					  ('worked1_days', 'worked1_days'),
	##					  ('worked2_hours', 'worked2_hours'),
	##					  ('worked2_days', 'worked2_days'),
	##					  ('worked_total_days', 'worked_total_days'),
    ##
	##					  ]:
	##		old, new = round(debugCrap.get(dear), 5), round(pissPunk.get(god), 5)
	##		if old != new:
	##			qshot.RAISE_HELL('mismatch on %s/%s: %s/%s' % (dear, god, old, new))
    ##
	##	#if len(debugCrap) != 2:
	##	#		qshot.RAISE_HELL('GO TO HELL')
	##	#if len(pissPunk) != 3:
	##	#		qshot.RAISE_HELL('DIE, MOTAFUCKA')
    ##    #
	values['timelogs'] = task_timelogs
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
