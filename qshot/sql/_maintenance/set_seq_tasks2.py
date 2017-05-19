# -*- coding: utf-8-*-
import time
import datetime as dt
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

"""
q1  appproval
q7 approval
q9 approval
q15 approval

"""
import qshot.api as api
import qshot.api.task as api_task
import qshot.api.shot as api_shot
from qshot.sql.helpers import print_query
from qshot.config_tasks import STATUSES, STATUS_WAITING, STATUS_WORKING, STATUS_FINAL, STATUS_NOT_FINAL
import qshot.sql.model as m
#from qshot.sql.model import Sequence, Shot, Activity, Task
import qshot.lib.prettytable as pretty

"""
SELECT COUNT(Task.code), CODE FROM Task WHERE projectname='knutsen' AND sequence_id IS NOT NULL GROUP BY CODE
"""

"""
def fix_retired_tasks(entities):
	fuckdirty = False
	for x in entities:
		#tasks.extend(s.tasks)
		for t in x.tasks:
			if t.retired:
				if t._metadata:
					metadata = eval(t._metadata)
				else:
					metadata = {}
				metadata.update({'retire_error': {'link_type': t.link_type,
				                                  'project':   t.project_id,
				                                  'asset':     t.asset_id,
				                                  'sequence':  t.sequence_id,
				                                  'shot':      t.shot_id,
				                                  'notes':     [x.id for x in t.notes]}})
				print t
				print metadata
				print
				t.project = None
				t.shot = None
				t.asset = None
				t.sequence = None
				if t.notes:
					t.notes = []
					print 'task has notes:', [x.id for x in t.notes]
				fuckdirty = True
	return fuckdirty
"""



##	ttasks = {}
##	for t in tasks:
##		if t.code in ttasks:
##			print(u'Duplicate code: '+t.code)
##		ttasks[t.code] = t
##	ttasks = {}
##	for t in tasks:
##		key = (t.shot_id, t.asset_id, t.step)
##		if key in ttasks:
##			print(u'Duplicate code: %s' % key)
##		ttasks[key] = t


def find_tasks(projectname, seqname=None):
	def __PRINT(x):
		print x
	TM = tm = time.time()
	seqs = api.find('Sequence', projectname=projectname)

##	__PRINT('\nseqs timing: execute: {execute[time_total]:.3f}, init entities: {init entities:.3f}'.format(**seqs._timing))
##	__PRINT('     total: %s sec, %i seqs' % (round(time.time()-tm, 3), len(seqs)))

##	tm = time.time()
	shots = seqs.shots

##	shots._timing['pikk'] = shots._timing['execute']['time_total'] + shots._timing['init entities']
##	__PRINT('\nshots timing: execute: {execute[time_total]:.3f}, init entities: {init entities:.3f} - pikk: {pikk}'.format(**shots._timing))
##	__PRINT('      total: %s sec' % round(time.time()-tm, 3))

##	tm = time.time()
	tasks = shots.tasks
##	tasks._timing['pikk'] = tasks._timing['execute']['time_total'] + tasks._timing['init entities']
##	PRINT('\ntasks timing: execute: {execute[time_total]:.3f}, init entities: {init entities:.3f} - pikk: {pikk}'.format(**shots._timing))
##	__PRINT('fetch tasks: %s sec' % round(time.time()-tm, 3))
##	__PRINT('API QUERY total: %s sec' % round(time.time()-TM, 3))

	TASKS = {}
	all_tasks = []
	for q in seqs:
		TASKS[q.code] = {}
		for s in q.shots:
			for t in s.tasks:
				all_tasks.append(t)
				TASKS[q.code].setdefault(t.step, {'status':[],
					                              'users':[],
					                              'due':[],
					                              'start':[],
					                              '_seq': q,
					                              '_bid_days': t.bid_days,
					                              '_duration': t.duration,
				                                  '_tasks': [],
				                                  '_shot': s
					                              })

				#status = t.status and STATUSES[t.status] or 'xxx'
				status = STATUSES.get(t.status, STATUSES.get('wtg'))
				length = s.cut_duration or 0
				TASKS[q.code][t.step]['status'].append((status, length))
				TASKS[q.code][t.step]['users'].append(t.usernames)
				TASKS[q.code][t.step]['due'].append(t.due_date)
				TASKS[q.code][t.step]['start'].append(t.start_date)
				TASKS[q.code][t.step]['_tasks'].append(t)
	# all_tasks = sorted(all_tasks,key=lambda x: x.step)
	return TASKS


CHANGES = {}
CHANGE_SEQSTATUS = {}
def do_the_shit(TASKS, commit=False, dry_run=False):
	if not TASKS:
		print 'Warning: No tasks'
		return
	_ptable = pretty.PrettyTable(["Task code", "Column", "Same", "Old", "New"])
	_debug_data = []

	for seqname in sorted(TASKS.keys()):
		seqtasks_all = TASKS[seqname]
		if not seqtasks_all:
			print 'No tasks on sequence', seqname
			continue
##		wish = False
# 2015-11-27
##		comp_statuses = []
##		if 	seqtasks_all.get('comp'):
##			for status, whatev in seqtasks_all['comp'].get('status'):
##				if (status, whatev) != (None,None):
##					comp_statuses.append(status.code)
##		WISH = 'wish' in comp_statuses
		all_shot_statuses = []
		seq = seqtasks_all.values()[0]['_seq']

		for step_code in sorted(seqtasks_all.keys()):
			if step_code in ('fx','editorial','xsheet','edit'): # dbconfig
				continue

			"""
			 ``find_tasks`` gives us a dict of sequences, with ``seq_stepdata`` entries
			for each step. Here we extract the relevant info from each of those entries.
			For example, ``seq_stepdata`` may look like this:

			  {'_bid_days': 8.47392,
			   '_duration': None,
			   '_seq': Sequence(code='q001.0', id=2650),
			   '_shot': Shot(code='q001.0_s001.0', id=25773),
			   '_tasks': [Task(code='q001.0_s001.0_anim', id=53964),
						  Task(code='q001.0_s002.0_anim', id=53965),
						  ...],
			   'due': [None, None, None, None, None, None],
			   'start': [None, None, None, None, None, None],
			   'step': 'anim',
			   'status': [({'entity_type': 'Status', 'code'='fin', 'id': 18}, 314L),
						  ({'entity_type': 'Status', 'code'='omt', 'id': 19}, 562L)
						  ...],
			   'users': [u'Yaprak', u'Yaprak']}
			"""
			seq_stepdata = seqtasks_all[step_code]

			VALUES = {
			     # all users that have worked on any step-tasks in seq
			     'usernames': _get_usernames(seq_stepdata),
			     # bid_days and duration are the same for every shot
			     # (assuming that scheduling is seq based)
			     'bid_days':  seq_stepdata['_bid_days'],
			     'duration':  seq_stepdata['_duration'],
			}

			# `all_shot_statuses` contains list of all statuses, for all steps,
			# on shottasks in seq. This is used to add up the final seq status at the end
			all_shot_statuses.extend([x[0].code for x in seq_stepdata['status']])

			# this is where the main magic happens:
			status_count, status_sorted, lowest_step = get_seqtask_data(seq_stepdata)
			_debug_data.append({'lowest_shot_status': lowest_step,
			                    'seqname': seq_stepdata['_seq'].code,
			                    'step': step_code,
			                    'shot_statuses': [x[0].code for x in seq_stepdata['status']]})

			start_date, due_date = start_due_shit(seq_stepdata, status_count)
			VALUES.update({
			    'start_date': start_date['first'],
			    'due_date':   due_date['first'],
			    'status':     lowest_step,
			    '_metadata':  unicode(status_sorted)})

			del(lowest_step, status_sorted, status_count, start_date, due_date)

			# Get corresponding task on sequence. This assumes that all seqs have tasks
			seqtask = [x for x in seq_stepdata['_seq'].tasks if x.step==step_code]
			if seqtask:
				seqtask = seqtask[0]
				_debug_data[-1]['seq_task'] = seqtask
			else:
				_debug_data[-1]['seq_task'] = None
				_debug_data[-1]['changes'] = {}
				print 'NO TASK FOR', seqname, step_code
				continue
			del(step_code, seq_stepdata)

			changelist_entry = {}
			for k, new_value in VALUES.items():
				old_value = getattr(seqtask, k)
				if k in ['status', 'usernames']\
				   and old_value!=new_value:
					_ptable.add_row([seqtask.code, k, old_value==new_value, old_value, new_value])
				if old_value != new_value:
					if not dry_run:
						setattr(seqtask, k, new_value)
					changelist_entry[k] = (old_value, new_value)
				del(k,old_value,new_value)

			if changelist_entry and changelist_entry.keys() != ['_metadata']:
				CHANGES[(seqtask.code, int(seqtask.id))] = {'entity_type':'Task',
				                                            'id': seqtask.id,
				                                            '__code': seqtask.code}
				for k, v in changelist_entry.items():
					CHANGES[(seqtask.code, int(seqtask.id))][k] = v[1]

				#CHANGES[(seqtask.code, int(seqtask.id))].update(changelist_entry)
				#CHANGES
			_debug_data[-1]['changes'] = dict((k,v) for k,v in changelist_entry.items()
			                                  if k!='_metadata')

			del(x, VALUES, changelist_entry, seqtask)
		del(seqname, seqtasks_all)

		SET_SEQ_STATUS = get_sequence_status(all_shot_statuses, seq.projectname)
		if not dry_run and seq.status!=SET_SEQ_STATUS:
			seq.setattr('status', SET_SEQ_STATUS)
			CHANGE_SEQSTATUS[(seq.code, int(seq.id))] = SET_SEQ_STATUS

	if CHANGES:
		print(_ptable)

	if CHANGES and commit and not dry_run:
		api.batch_update2(CHANGES.values())

	if CHANGE_SEQSTATUS and commit and not dry_run:
		seq.commit()

	changes = CHANGES
	return locals()



def ALL(require, statuses):
	return all([x in require for x in statuses])
def ANY(require, statuses):
	return any([x in require for x in statuses])

def get_sequence_status(all_shot_statuses, projectname=''):
	all_shot_statuses = list(set(all_shot_statuses))
	#seq = seqtasks_all.values()[0]['_seq']
	_WAITING, _WORKING, _FINAL,_NOT_FINAL = \
	    STATUS_WAITING, STATUS_WORKING, STATUS_FINAL, STATUS_NOT_FINAL
##	if projectname=='solan2':
##		_WORKING = ['ip', 'rev','tchk','tfix', 'rev']
##		_FINAL = ['apr','fin','omt']
##		_NOT_FINAL = _WORKING + _FINAL + ['rev']
	WISHLIST = _FINAL + ['wish']

	if ALL(_FINAL, all_shot_statuses):#([x in _FINAL for x in all_shot_statuses]):
		result = 'fin'

	elif ALL(WISHLIST, all_shot_statuses):#all([x in WISHLIST for x in all_shot_statuses]):
		result = 'wish'

	elif ALL(_WAITING, all_shot_statuses):#all([x in _WAITING for x in all_shot_statuses]):
		if 'rdy' in all_shot_statuses:
			result = 'rdy'
		elif 'wtg' in all_shot_statuses:
			result = 'wtg'
		else:
			result = 'omt'

	elif ANY(['rev'], all_shot_statuses):
		result = 'rev'

	elif ANY(_WORKING, all_shot_statuses):#([x in _WORKING for x in all_shot_statuses]):
		result = 'ip'

	elif ALL(_FINAL, all_shot_statuses):#all([x in _FINAL for x in all_shot_statuses]):
		if 'apr' in all_shot_statuses:
			result = 'apr'
		else:
			result = 'fin'
	else:
		if 'hld' in all_shot_statuses:
			result = 'hld'
		else:
			result = 'paused'
	return result

##if __name__=='__main__':
##	KABOOHM = {}
##	for expect, statuses in [
##	    ['fin',    ('omt','fin')],
##	    ['wish',   ('omt','fin','wish')],
##	    ['paused', ('rdy', 'omt','fin','wish')],
##	    ['hld',   ('rdy', 'hld')],
##	    ['hld',   ('fin', 'hld')],
##	    ['hld',   ('wish', 'hld')],
##	    ['hld',   ('apr', 'hld')],
##	    ['rev',   ('rev', 'hld')],
##	    ['rev',   ('rev', 'rdy')],
##	    ['rev',   ('rev', 'ip')],
##	    ['rev',   ('rev', 'wish','ip')],
##	    ['ip',     ('ip', 'omt','fin','wish')],
##	    ['ip',     ('ip', 'omt','fin','wish')]]:
##		result = get_sequence_status(statuses)
##		KABOOHM[statuses] = [expect==result, expect, result]

def start_due_shit(step, status_count):
	# deadline is the FIRST deadline on any shot/step in seq
	# not sure why this returns tuples of first and last entry for each
	due = sorted([x for x in step['due'] if x])
	if not due:
		due = {'first': None,'last': None}
	else:
		due = {'first':due[0],'last':due[-1]}
##	elif len(due)==1:
##		due = {'first':due[0],'last':due[0]}
##	else:
##		if due[0] != due[-1]:
##			due # breakpoint 2016-07-05
##		due = {'first':due[0],'last':due[-1]}

	# start is the FIRST start date on any shot/step in seq
	start = sorted([x for x in step['start'] if x])
	if not start:
		start = {'first':None,'last':None}
	else:
		start = {'first':start[0],'last':start[-1]}
##	elif len(start)==1:
##		start = {'first':start[0],'last':start[0]}
##	else:
##		if start[0] != start[-1]:
##			start # breakpoint 2016-07-05
##		start = (start[0],start[-1])
	return start, due


def get_seqtask_data(seq_stepdata):
	#	count the number of statuses for given seq_stepdata on sequence
	# {STEP: [ocurrence_count, frame_count]}
	# {{'entity_type': 'Status', 'code'='wtg', 'id': 0}: [6, 201L]}
	status_count = {}
	for status, frames in seq_stepdata['status']:
		status_count.setdefault(status, [0,0])
		status_count[status][0] += 1 # count
		status_count[status][1] += frames # total framecount per status

	status_sorted = []
	for st in sorted(status_count.keys()):
		status_sorted.append((st, status_count[st][0], status_count[st][1]))
	status_sorted.reverse()
	status_sorted = [[st.code, x,y] for st,x,y in status_sorted]

	# calculate percentage of frames for each status
	frames = None
	for st in status_sorted:
		if seq_stepdata['_seq'].cut_duration:
			frames = float(st[2])
			time_worked = (frames / seq_stepdata['_seq'].cut_duration) * 100
			st.append(round(time_worked, 3))
		else:
			st.append('?')
	del(frames)

##		lowest_step = status_sorted[0][0]
##		if lowest_step=='wtg' and len(status_sorted)>1:
##			if status_sorted[1][0] == 'rdy' and len(status_sorted)>2:
##				lowest_step = status_sorted[2][0]
##			else:
##				lowest_step = status_sorted[1][0]
##		elif lowest_step=='rdy' and len(status_sorted)>1:
##			lowest_step = status_sorted[2][0]

	# The LOWEST status on any shot/seq_stepdata decides what the seq/seq_stepdata status is
	# Note: This assumes that all tasks have status set. If some tasks don't
	# have status, this may result in the sequence task being set to Not Ready
	lowest_step = ''
	all_statuses = sorted(set([st[0] for st in status_sorted]))
	if all_statuses in (['wish'],['omt','wish'],['fin','omt','wish']):
		# If all shots are Final or Omited, use Final
		lowest_step = 'wish'
	elif all_statuses == ['fin','omt']:
		# If all shots are Final or Omited, use Final
		lowest_step = 'fin'
	elif all_statuses in (['fin', 'rdy', 'wtg'],['fin', 'omt', 'rdy', 'wtg'],
	                      ['fin', 'wtg'], ['fin', 'omt', 'wtg'],
	                      ['fin','rdy'], ['fin','omt','rdy']):
		# If all shots are Final or Omited, use Final
		lowest_step = 'ip'
	elif all([st[0] == 'omt' for st in status_sorted]):
		# All statuses are Omit
		lowest_step = 'omt'
	elif all([st[0] == 'fin' for st in status_sorted]):
		# All statuses are Final
		lowest_step = 'fin'
	else:
		# Statuses: All statuses on tasks with given seq_stepdata on shots in sequence.
		# this excludes Omit and Final; we only set those if ALL tasks have that
		statuses = sorted([st[0] for st in status_sorted if st[0] not in ('omt','fin')])
		if len(statuses)==1:
			# All statuses are the same, so use that, no matter what it is
			lowest_step = statuses[0]
		elif 'rev' in statuses:
			# Whenever any shot in sequence is awaiting approval,
			# the entire seq/seq_stepdata counts as To Approval
			lowest_step = 'rev'
		elif statuses == ['tchk','tfix']:
			lowest_step = 'tfix'
		elif statuses==['rdy','wtg']:
			# All statuses are Ready OR Not Ready; set it to Ready
			lowest_step = 'rdy'
		else:
			# In all other cases, just set it to In Progress
			lowest_step = 'ip'

	##	elif sorted(statuses)==['apr','fin', 'rev']:
	##		# All statuses are To Approval or Approved OR wtg; set it to rdy
	##		# Todo: What about TechCheck/TechFix?
	##		lowest_step = 'rev'

	##			for stat in status_sorted:
	##				if not lowest_step and st[0] not in ('wtg','rdy','omt'):
	##					lowest_step = st[0]
	##			if not lowest_step:
	##				lowest_step = status_sorted[0][0]
	return status_count, status_sorted, lowest_step

def _get_usernames(seq_stepdata):
	usernames = []

	# solan hack - put the cinematographers at the end of shoot task users
	morten, janne = False, False
	usernamess = []
	for x in [x for x in seq_stepdata['users'] if x]:
		usernamess.extend(x.split(','))
	usernames = []
	for usr in usernamess:
		usr = usr.strip()
		if usr=='None':
			continue
		if usr.lower()=='morten.s':
			morten = True
		elif usr.lower()=='janne':
			janne = True
		else:
			usernames.append(usr)
	usernames = ', '.join(sorted(set(usernames)))
	if morten and janne:
		usernames += ' - Morten, Janne'
	elif morten:
		usernames += ' - Morten'
	elif janne:
		usernames += ' - Janne'
	return usernames


def run(projectname, seqname=None):
	import time
	tm = time.time()

	TASKS = find_tasks(projectname, seqname)
	do_the_shit(TASKS, commit=True)
##	if CHANGES:
##		seqcount = set([x[0].split('_')[0] for x in CHANGES])
##		activity = m.Activity(code = 'update_sequence_tasks_'+dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'),
##		                    name = 'Auto update %s sequence tasks' % projectname,
##		                    project_id = 408,
##		                    projectname = projectname,
##		                    text = ('Auto updated %i tasks on %i sequences.' % (len(CHANGES),len(seqcount))),
##		                    data = CHANGES)
##		activity.add_to_session()

	m.commit()
	print 'Ran in %s sec' % round(time.time()-tm, 3)


##def check_status(statuses, status_is, status_is_not):
####	if isinstance(what, basestring):
####		what = [what]
####	if statuses == what:
####		return what
####	if status_is and status_is_not:
####		if all([x in status_is for x in statuses])\
####			and all([x not in status_is_not for x in statuses])
####		return True
##	if status_is\
##	     and all([x in status_is for x in statuses]):
##		return True
##	else:
##		return all([x not in status_is_not for x in statuses])

##def status_is(values, statuses, check_against):
##	if isinstance(values, basestring):
##		values = [values]
##	return all([x in check_against for x in values)


##	elif what in statuses \
##	   and all([x not in is_not for x in statuses]):
##		return what
##		return 'hld'
##		#and all([x in ['fin','omt','wish','hld','hld','hld'] for x in all_statuses]):
##		# If all shots are Final or Omited, use Final
##		if 'hld' in statuses:
##			lowest_step = 'hld'
##		elif 'wish' in statuses:
##			lowest_step = 'wish'
##		else:
##			lowest_step = 'fin'

if __name__=='__main__':
	#import sys
	#run('knerten4')
	#run('elias')
	run('solan3')


"""
NO TASK FOR Animatic 1 layout
NO TASK FOR Animatic 1 stbrd_1
No tasks on sequence q006.0
NO TASK FOR q013.0 edit_1
NO TASK FOR q014.8 edit_1
NO TASK FOR q028.0 layout
NO TASK FOR q029.5 layout
NO TASK FOR q033.0 layout
NO TASK FOR q042.5 layout
No tasks on sequence q701.0
No tasks on sequence q903.0
+---------------+-----------+-------+------+---------+
|   Task code   |   Column  |  Same | Old  |   New   |
+---------------+-----------+-------+------+---------+
| q027.0_layout |   status  | False | rdy  |   rev   |
| q029.0_layout |   status  | False | wtg  |    ip   |
| q029.0_layout | usernames | False | Will | William |
| q070.0_layout |   status  | False | rdy  |   apr   |
+---------------+-----------+-------+------+---------+
"""