from __future__ import print_function, division
from qshot.qsix import unicode, long
import time
import datetime as dt

import qshot
from qshot import api, constants as c
##import qshot.config as CONFIG
##import qshot.sql.model as m
##import qshot.sql.helpers as sqh
##import qshot.config.tasks as config_tasks
from qshot import loggers
PRTIME= loggers.print_timing

##_NO_VALUE = qshot._NO_VALUE
##import qshot.config.dbconfig as dconf

HRS_PER_DAY = 7.5 # dbconfig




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


	if delete_none_asset_entries and t['link_type']!='Asset': # FUCK ME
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