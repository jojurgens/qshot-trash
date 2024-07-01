# -*- coding: utf-8-*-
# MERGE MESS

from __future__ import print_function, division
import time
print(__file__)
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import os,sys,imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
if qshot._PY3:
	raise RuntimeError('Py2 only')
import qshot.api as api
from qshot.config.tasks import STATUSES, STATUS_WAITING, STATUS_WORKING, STATUS_FINAL, STATUS_NOT_FINAL
import qshot.sql.model as m
import qshot.lib.prettytable as pretty
import qshot.sql.helpers as sqh

def find_tasks(projectname, seqname=None):
	seqs = api._fnd('Sequence', projectname=projectname)

	shots = seqs.shots
	tasks = shots.tasks

	TASKS = {}
	all_tasks = []
	for q in seqs:
		TASKS[q.code] = {}
		for s in q.shots:
			if s.status=='omt':
				continue

			for t in s.tasks:
				all_tasks.append(t)

				TASKS[q.code].setdefault(
				    t.step, {
				        'status':[],
				        'users':[],
				        'due':[],
				        'start':[],
				        '_seq': q,
				        '_bid_days': t.bid_days,
				        '_bid_days_all': [],
				        '_tasks': [],
				        '_shot': s
				    }
				)

				status = STATUSES.get(t.status, STATUSES.get('wtg'))
				length = s.cut_duration or 0
				TASKS[q.code][t.step]['status'].append((status, length))
				TASKS[q.code][t.step]['users'].append(t.usernames)
				TASKS[q.code][t.step]['due'].append(t.due_date)
				TASKS[q.code][t.step]['start'].append(t.start_date)
				TASKS[q.code][t.step]['_bid_days_all'].append(t.bid_days)
				TASKS[q.code][t.step]['_tasks'].append(t)
	return TASKS


CHANGES = {}
CHANGES2 = {}
CHANGE_SEQSTATUS = {}
DRY_RUN = False
ROUND = 5

def _set_value(entity, column, value, dry_run=DRY_RUN):
	if not dry_run:
		if hasattr(entity, 'setattr'):
			entity.setattr(column, value)
		else:
			entity[column] = value

def do_the_shit(TASKS, projectname, commit=False, dry_run=DRY_RUN):
	if dry_run:
		print('Running with dry_run=True. No changes will be saved')
	if not TASKS:
		print('Warning: No tasks')
		return

	_ptable = pretty.PrettyTable(["Task code", "Column", "Old", "New"]) # Make a pretty table for printing, We'll add data to it as we loop through all the tasks
	_debug_data = []
	changed_seq_status = False

	for seqname in sorted(TASKS.keys()):
		seqtasks_all = TASKS[seqname]
		if not seqtasks_all:
			continue

		all_shot_statuses = []
		seq = list(seqtasks_all.values())[0]['_seq']

		for step_code in sorted(seqtasks_all.keys()):
			if step_code in ('fx', 'xsheet', 'edit', 'slap', 'colkey'): # dbconfig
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
			seqBALLZ = SeqStatus(
				seq, seq_stepdata, step_code, _debug_data, all_shot_statuses, dry_run, _ptable
			)
			if seqBALLZ.changes:
				seqBALLZ.changes
		changed_seq_status = set_seq_status(seq, all_shot_statuses, dry_run)

	changed_seq_status = True
	do_rest_of_tha_thang(CHANGES, projectname, _ptable, commit, dry_run, changed_seq_status)


# This used to be a single gigantic function. Refactoring to a class.
# Code is a bit strange in places, to facilitate easy diffing with the
# original version until we\re completely dpone
class SeqStatus(object):
	def __init__(self, seq, seq_stepdata, step_code, _debug_data,
				 all_shot_statuses, dry_run, _ptable, lazy=False):
		#self._seq = seq,
		self._seq_stepdata = seq_stepdata
		self._step_code = step_code
		self._debug_data =_debug_data
		self._all_shot_statuses = all_shot_statuses
		#self._dry_run = dry_run
		self._ptable = _ptable

		self.changes = {}
		self.metadata_changes = None

		if not lazy:
			self.VALUES = self._get_values(seq, seq_stepdata, step_code, _debug_data, all_shot_statuses)

			self.seqtask = self.get_seqtask(seq, seq_stepdata, step_code, _debug_data)
			if not self.seqtask:
				self.changes = {}
				return
			self.changes = self.get_changes(self.seqtask, self.VALUES, CHANGES, dry_run, _debug_data)


		#def do_the_ding_dong(seq, seq_stepdata, step_code, _debug_data, all_shot_statuses, dry_run, _ptable):

	def _get_values(self, seq, seq_stepdata, step_code, _debug_data, all_shot_statuses):
		if 1:
			VALUES = {
				# all users that have worked on any step-tasks in seq
				'usernames': _get_usernames(seq_stepdata),
				'bid_days':  seq_stepdata['_bid_days'],
				'_seqname': seq.code,
				'_step': seq.code,
			}
			if step_code=='editorial':
				VALUES['usernames'] = ''

			# `all_shot_statuses` contains list of all statuses, for all steps,
			# on shottasks in seq. This is used to add up the final seq status at the end
			all_shot_statuses.extend([x[0].code for x in seq_stepdata['status']])

			# this is where the main magic happens:
			status_count, status_sorted, lowest_status = get_seqtask_data(seq_stepdata)
			_debug_data.append({
				'lowest_shot_status': lowest_status,
				'seqname':            seq_stepdata['_seq'].code,
				'step':               step_code,
				'shot_statuses':     [x[0].code for x in seq_stepdata['status']]
			})

			start_date, due_date = start_due_shit(seq_stepdata, status_count)
			VALUES.update({
				'start_date': start_date['first'],
				'due_date':   due_date['first'],
				'status':     lowest_status,
				'_metadata':  status_sorted # Task._metadata
				})
			return VALUES

	def get_seqtask(self, seq, seq_stepdata, step_code, _debug_data):
		if 1:
			# Get corresponding task on sequence. This assumes that all seqs have tasks
			seqtask = [x for x in seq_stepdata['_seq'].tasks if x.step==step_code]
			if seqtask:
				seqtask = seqtask[0]
			else:
				# No task exists on seq for this step yet, so create it, as long as shots
				#  belonging to seq have corresponding tasks
				# FIXME: Shouldnt all_shot_statuses be only for current step?
				if seq_stepdata['_tasks'] and not DRY_RUN:
					seqtask = api._create_task(seq, step_code, commit=True)
					print('CREATE TASK %s %s' % (seq.code, step_code))
				else:
					seqtask = None
			_debug_data[-1]['seq_task'] = seqtask
			return seqtask

	def get_changes(self, seqtask, VALUES, CHANGES, dry_run, _debug_data):
		changes = {}
		if 1:
			changelist_entry = {}
			for k, new_value in VALUES.items():
				if k in ('_seqname', '_step'):
					continue
				old_value = getattr(seqtask, k)

				if k == 'bid_days':
					old_value = round(old_value or 0, ROUND)
					new_value = round(new_value or 0, ROUND)
					diff = old_value - new_value
					if diff > -0.001 and diff < 0.001:
						# ignore tiny rounding differences
						continue

				if k=='_metadata':
					if old_value:
						old_value = sqh.json_decode(old_value)
						old_value = sorted(old_value)
					if new_value:
						new_value = sorted(new_value)

				if (old_value, new_value) == (0.0, None):
					continue

				if old_value != new_value: # print('%s\n%s' % (old_value, new_value))
					if k in ['status', 'usernames', 'bid_days']:
						self._ptable.add_row([seqtask.code, k, old_value, new_value])

					_set_value(seqtask, k, new_value, dry_run)
					changelist_entry[k] = (old_value, new_value)

			#if (changelist_entry and list(changelist_entry.keys()) != ['_metadata']):
			if changelist_entry:
				changekey = (seqtask.code, int(seqtask.id))
				CHANGES[changekey] = {
					'entity_type': 'Task', 'id': seqtask.id, '__code': seqtask.code
				}
				for k, v in changelist_entry.items():
					CHANGES[changekey][k] = v[1]

			_debug_data[-1]['changes'] = {
				k: v for k, v in changelist_entry.items() if k != '_metadata'
			}
			return changelist_entry

def set_seq_status(seq, all_shot_statuses, dry_run):
	if 1:
		# Auto set status on the seqs themself
		# This should be split out to a separate script
		seq_tags = seq.tagstr.split('#')
		if 'final' in seq_tags:
			# Force setting status to final, to make life easier
			# for Arntzen, though I'm sure he's forgotten
			seq_status = 'fin'
		else:
			seq_status = get_sequence_status(all_shot_statuses, seq.projectname)
			#if seq_status in ('omt', 'hld', 'paused'):
			#	# set breakpoint here if you wanna debug
			#	seq_status2 = get_sequence_status(all_shot_statuses, seq.projectname)

		"""
		seq_tags = seq.tagstr.split('#')
		if 'final' in seq_tags: # Force setting status to fin, to make life easier for Arntzen, though I'm sure he's forghotten
			seq_status = 'fin'
		elif all([st=='omt' for st in all_shot_statuses]):
			if (len(seq.shots)==1
			     and seq.shots[0].code.endswith('s000.0')):
				# probably a placeholder shot used while setting up initial sequences
				seq_status = 'wtg'
			else:
				# FixMe: A lot of seqs may contain one placeholder shot and then
				# the rest of the shots have no task, so the seq is ot really omitted
				# So they may actually not be omitted
				[xTASKS[seqname][step_code]
				seq_status = 'omt'
		else:
			seq_status = get_sequence_status(all_shot_statuses, seq.projectname)
		"""

		if seq.status != 'omt' and seq.status != seq_status:
			print('set seq status - %s: %s > %s' % (seq.code, seq.status, seq_status))
			_set_value(seq, 'status', seq_status, dry_run)
			return True


def do_rest_of_tha_thang(CHANGES, projectname, _ptable, commit, dry_run, changed_seq_status):
	if CHANGES:
		print('\nCHANGES (%s):' % projectname)
		print(_ptable)

		print('\nCHANGE SUMMARY (%s):' % projectname)
		table2 = pretty.PrettyTable(["Seq", "Step", "User", "Status", "Bid"])
		for taskname in sorted(CHANGES):
			entry = CHANGES[taskname]
			if any([
				entry.get(k) is not None
				for k in ('bid_days', 'usernames', 'status')
				]):
				table2.add_row([
					entry['__code'].split('_')[0],
					'_'.join(entry['__code'].split('_')[1:]),
					entry.get('usernames') or '',
					entry.get('status') or '',
					entry.get('bid_days') or '',
				])
		print(table2)
	else:
		print("NO CHANGES on project '%s'" % projectname)

	if (CHANGES or changed_seq_status) and commit and not dry_run:
		api.batch_update2(list(CHANGES.values()), recycle=False)

	if changed_seq_status and not dry_run:
		qshot.api.TaskEntity.commit()

	changes = CHANGES
	return locals()



def _all(require, statuses):
	return all([x in require for x in statuses])
def _any(require, statuses):
	return any([x in require for x in statuses])

def get_sequence_status(all_shot_statuses, projectname=''):
	# Todo: Deal with all statuses being Omit or ONE other thing - sabel q006.0 - ['omt', 'omt', 'omt', 'wtg', 'omt', 'wtg', 'wtg', 'wtg', 'wtg']
	all_shot_statuses = list(set([st for st in all_shot_statuses if st!='purge']))

	#seq = list(seqtasks_all.values())[0]['_seq']
	_WAITING, _WORKING, _FINAL, _NOT_FINAL = \
	    STATUS_WAITING, STATUS_WORKING, STATUS_FINAL, STATUS_NOT_FINAL
	WISHLIST = _FINAL + ['wish']

	if _all(_FINAL, all_shot_statuses):#([x in _FINAL for x in all_shot_statuses]):
		result = 'fin'

	elif _all(['apr', 'omt'], all_shot_statuses):
		result = 'apr'

	elif 'apr' in all_shot_statuses and _all(['fin', 'apr', 'omt', 'wtg', 'rdy', 'hld'], all_shot_statuses):
		result = 'paused'

	elif _all(WISHLIST, all_shot_statuses):#all([x in WISHLIST for x in all_shot_statuses]):
		result = 'wish'

	elif _all(_WAITING, all_shot_statuses):#all([x in _WAITING for x in all_shot_statuses]):
		if 'rdy' in all_shot_statuses:
			result = 'rdy'
		elif 'wtg' in all_shot_statuses:
			result = 'wtg'
		else:
			result = 'omt'

	elif _any(['rev'], all_shot_statuses):
		result = 'rev'

	elif _any(_WORKING, all_shot_statuses):#([x in _WORKING for x in all_shot_statuses]):
		#if _all(['apr', 'omt', 'hld'], all_shot_statuses):
		#	result = 'hld'
		result = 'ip'

	elif _all(_FINAL, all_shot_statuses):#all([x in _FINAL for x in all_shot_statuses]):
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
##	    ['paused', ('apr', 'hld')],
##	    ['fin',    ('omt','fin')],
##	    ['wish',   ('omt','fin','wish')],
##	    ['paused', ('rdy', 'omt','fin','wish')],
##	    ['hld',    ('rdy', 'hld')],
##	    ['hld',    ('fin', 'hld')],
##	    ['hld',    ('wish', 'hld')],
##	    ['rev',    ('rev', 'hld')],
##	    ['rev',    ('rev', 'rdy')],
##	    ['rev',    ('rev', 'ip')],
##	    ['rev',    ('rev', 'wish','ip')],
##	    ['ip',     ('ip', 'omt','fin','wish')],
##	    ['ip',     ('ip', 'omt','fin','wish')]]:
##		result = get_sequence_status(statuses)
##		assert result == expect

def start_due_shit(step, status_count):
	# deadline is the FIRST deadline on any shot/step in seq
	# not sure why this returns tuples of first and last entry for each
	due = sorted([x for x in step['due'] if x])
	if not due:
		due = {'first': None, 'last': None}
	else:
		due = {'first':due[0], 'last':due[-1]}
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
			time_worked = (frames // seq_stepdata['_seq'].cut_duration) * 100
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
	elif all_statuses in (['fin', 'rdy', 'wtg'],
	                      ['fin', 'omt', 'rdy', 'wtg'],
	                      ['fin', 'wtg'],
	                      ['fin', 'omt', 'wtg'],
	                      ['fin','rdy'],
	                      ['fin','omt','rdy']):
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
	for x in [x for x in seq_stepdata['users'] if x]:
		usernames.extend(x.split(','))
	usernames2 = []
	for usr in usernames:
		usr = usr.strip()
		if usr=='None':
			continue
		usernames2.append(usr)
	usernames2 = ', '.join(sorted(set(usernames2)))
	return usernames2


def get_current_seq_step(seq):
	if seq['status'] in ('omt', '', None):
		return ''

	sts = dict((t['step'],t['status']) for t in seq[qshot.RELX+'tasks'])

	no_status = (None, -1, 'fin', 'omt', 'hld', 'rdy', 'wtg')

	steps = 'comp render light sim anim block layout cleanup shoot previz'.split(' ')
	for step in steps:
		if sts.get(step) not in no_status:
			return step
	return ''

def run(projectname, seqname=None):
	import qshot.sql.events
	from qshot import LoggedInUser
	LoggedInUser.set_user('qshot')
	qshot.sql.events.NO_EVENTS2 = True

	tm = time.time()

	TASKS = find_tasks(projectname, seqname)
	do_the_shit(TASKS, projectname, commit=True)

	seqs = api.find('Sequence', projectname=projectname)
	if not seqs:
		return
	seqs.tasks
	for seq in seqs:
		step = get_current_seq_step(seq)
		if step != seq.current_step:
			print('Set current_step on %s: %s' % (seq.code, step))
			seq.setattr('current_step', step)
	seq.commit()

	m.commit()
	print('Ran in %s sec' % round(time.time()-tm, 3))



if __name__=='__main__':
	if len(sys.argv)>1:
		run(sys.argv)
	else:
		run('bukkene')
		run('spermageddon')
		run('pusling')
		run('kardemommeby')
		run('heltsuper')

