raise Exception('merge mess')
import time
import datetime as dt
import qshot.api
qshot.api.RETURN_TYPE = 2
from qshot.api import find
import qshot.api.db as db
import qshot.api.entitylist as entitylist
import qshot.api.shot as api_shot
from qshot.config_tasks import STATUSES, WAITING, STATUS_WORKING, STATUS_FINAL, STATUS_NOT_FINAL
from qshot.sql.model import Sequence, Shot, Activity

"""
SELECT COUNT(Task.code), CODE FROM Task WHERE projectname='knutsen' AND sequence_id IS NOT NULL GROUP BY CODE
"""
def find_tasks(projectname, *args, **kwargs):
	"""Construct a  dict with all seqs/shottasks. Like this: ::

	   {u'q002.5': {u'anim': {'_bid_days': 34.299999999999997,
                              '_duration': 0.0,
							  '_seq': Sequence(code='q002.5', id=1677),
							  '_shot': Shot(code='q002.5_s002.0', id=17454),
							  '_tasks': [Task(code='q002.5_s002.0_anim', id=25619),
										 Task(code='q002.5_s005.0_anim', id=25622),
										 ...],
							  'due': [datetime.datetime(2014, 10, 10, 13, 0),
									  datetime.datetime(2014, 10, 10, 13, 0),
									  ...],
							  'start': [datetime.datetime(2014, 10, 10, 13, 0),
										datetime.datetime(2014, 10, 10, 13, 0),
										...],
							  'status': [({'entity_type': 'Status', 'code'='fin', 'id': 16}, 245L), # status/length
										 ({'entity_type': 'Status', 'code'='fin', 'id': 16}, 81L),
										...],
							  'users': [u'Yaprak',
										u'Frode'
										...]},

	"""
	total = time.time()
	seqs = find('Sequence', projectname=projectname, *args, **kwargs)
	isinstance(seqs, entitylist.SequenceList)
	# get sequences on tasks
	tm_seqtasks = time.time()
	seq_tasks = seqs.fetch_tasks(
	    AND_THEN_SOME_MORE_COLUMNS='duration,due_date,start_date,_metadata')
	tm_seqtasks = round(time.time()-tm_seqtasks, 3)

	# get shots liked to sequences, then tasks on those shots
	shots = seqs.fetch_shots()
	tm_shottasks = time.time()
	shot_tasks = shots.fetch_tasks(
	    AND_THEN_SOME_MORE_COLUMNS='duration,due_date,start_date,_metadata')
	tm_shottasks = round(time.time()-tm_shottasks, 3)
	try:
		print """
seqs:       %s sec
seq tasks:  %s sec
shots:      %s sec
shot tasks: %s sec
total:      %s sec""" % (seqs._timing['execute total'],
	                     tm_seqtasks,
	                     shots._timing['execute total'],
	                     tm_shottasks,
	                     round(time.time()-total, 3))
	except:
		pass

	# old style
	"""
	# Get all seqs with seqtasks and shots; then get all shots
	# Not sure why we need such a giant query
	query_seq = Sequence.query(joinedload=['shots', 'tasks'],
	                           precommit=False)\
	                           .filter(Sequence.projectname==projectname)
	query_shot = Shot.query(joinedload=['sequence', 'tasks'], precommit=False)\
	                       .filter(Shot.projectname==projectname)
	##	if seqname:
	##		query_seq  = query_seq.filter(Sequence.code==seqname)
	##		query_shot = query_shot.filter(Shot.seqname==seqname)

	seqs_OLD = query_seq.all()
	shots_OLD = query_shot.all()

	seqs_OLD = dict((x.id,x) for x in seqs_OLD)
	for seq in seqs:
		seq_old = seqs_OLD[seq.id]
		seq_old_shots = sorted([x.id for x in seq_old.shots])
		seq_new_shots = sorted([x.id for x in seq.shots])
		assert len(seq_old_shots) == len(seq_new_shots)
	"""

	TASKS = {}
	for q in seqs:
		TASKS[q.code] = {}
		for s in q.shots:
			for t in s.tasks:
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
				if t.status not in ('fin','omt'):
					t
				status = STATUSES.get(t.status, STATUSES['wtg'])
				length = s.cut_duration or 0
				TASKS[q.code][t.step]['status'].append((status, length))
				TASKS[q.code][t.step]['users'].append(t.usernames)
				TASKS[q.code][t.step]['due'].append(t.due_date)
				TASKS[q.code][t.step]['start'].append(t.start_date)
				TASKS[q.code][t.step]['_tasks'].append(t)
	return TASKS


CHANGES = {}
def do_the_shit(TASKS, commit=False):
	import qshot.lib.prettytable as pretty
	table = pretty.PrettyTable(["Task code", "Column", "Same", "Old", "New"])

	UPDATES = []
	UPDATES_SEQ_STATUS = []

	for q in sorted(TASKS.keys()):
		seqtasks_all = TASKS[q]
		wish = False
		comp_statuses = []
		for status, whatev in seqtasks_all.get('comp', {}).get('status'):
			comp_statuses.append(status.code)
		WISH = 'wish' in comp_statuses
		all_shot_statuses = []
##		debug_shit = []
		seq = seqtasks_all.values()[0]['_seq']
		projectname = seq.projectname
		for step_code in sorted(seqtasks_all.keys()):
			#if projectname=='solan2' and step_code not in ('shoot','clean','cleanup','comp'):
			#	continue
			if step_code in ('fx','editorial','xsheet','edit'):
				# should look up some central config
				continue
			stepdata = seqtasks_all[step_code]
			all_shot_statuses.extend([st[0].code for st in stepdata['status']])

			# sort statuses within stepdata entry by status weight
			status_count, status_sorted, lowest_step = get_seqtask_data(stepdata)
##			debug_shit.append((lowest_step, stepdata['_seq'].code, step_code,
##			                   [st[0].code for st in stepdata['status']]))
			due, start = start_due_shit(stepdata, status_count)

			# Get corresponding task on sequence. This assumes that all seqs have tasks
			seqtask = [t for t in stepdata['_seq'].tasks if t.step==step_code]
			if seqtask:
				seqtask = seqtask[0]
			else:
				continue
			usernames = _get_usernames(stepdata)

			values = {}
			def set_value_if_changed(seqtask, key, new_value, values):
				if seqtask[key] != new_value:
					values[key] = new_value

			# Fill values IF we're to make any changes. If nothing has changed, values
			set_value_if_changed(seqtask, 'usernames',  usernames, values)
			set_value_if_changed(seqtask, 'start_date', start[0], values)
			set_value_if_changed(seqtask, 'due_date',   due[0], values)
			set_value_if_changed(seqtask, 'status',     lowest_step, values)
			set_value_if_changed(seqtask, 'bid_days',   stepdata['_bid_days'], values)
			set_value_if_changed(seqtask, 'duration',   stepdata['_duration'], values)
			set_value_if_changed(seqtask, '_metadata',  str(status_sorted), values)
			if values:
				# If values of columns we're interested in - status, usernames,
				# start/due, date, etc have changed, add to list f updates.
				# Also add to Activity entry, and table (for debug printing)

##				changelist_entry = {}
##				for k, new_value in values.items():
##					old_value = getattr(seqtask, k)
##					if k in ['status', 'usernames']:
##						table.add_row([seqtask.code, k, old_value==new_value, old_value, new_value])
##					if old_value != new_value:
##						setattr(seqtask, k, new_value)
##						changelist_entry[k] = (old_value, new_value)
##
##				if changelist_entry:
##					CHANGES[(seqtask.code, int(seqtask.id))] = changelist_entry

				values.update(dict(
				    entity_type = 'Task',
				    id         = seqtask.id,
				    __code     = seqtask.code
				))
				UPDATES.append(values)

		seq_status = get_sequence_status(all_shot_statuses, projectname)
		if seq_status != seq.status:
			UPDATES_SEQ_STATUS.append({'id':     seq.id,
			                           'entity_type': 'Sequence',
			                           '__code': seq.code,
			                           'status': seq_status})

	if UPDATES:
		db.batch_update('Task', UPDATES)
	if UPDATES_SEQ_STATUS:
		db.batch_update('Sequence', UPDATES_SEQ_STATUS)
##	print(table)

##	if commit:
##		Sequence.commit()



def ALL(require, statuses):
	return all([x in require for x in statuses])
def ANY(require, statuses):
	return any([x in require for x in statuses])

def get_sequence_status(all_shot_statuses, projectname=''):
	all_shot_statuses = list(set(all_shot_statuses))
	#seq = seqtasks_all.values()[0]['_seq']
	_WAITING, _WORKING, _FINAL,_NOT_FINAL = WAITING[:], STATUS_WORKING[:], STATUS_FINAL[:], STATUS_NOT_FINAL[:]
	if projectname=='solan2':
		_WORKING = ['ip', 'rev','tchk','tfix', 'rev']
		_FINAL = ['apr','fin','omt']
		_NOT_FINAL = _WORKING + _FINAL + ['rev']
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
	due = sorted([x for x in step['due'] if x])
	if not due:
		due = None, None
	elif len(due)==1:
		due = (due[0],due[0])
	else:
		if due[0] != due[-1]:
			due # debug
		due = (due[0],due[-1])

	# start is the FIRST start date on any shot/step in seq
	start = sorted([x for x in step['start'] if x])
	if not start:
		start = None, None
	elif len(start)==1:
		start = (start[0],start[0])
	else:
		if start[0] != start[-1]:
			start # debug
		start = (start[0],start[-1])
	return due, start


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

def get_seqtask_data(stepdata):
	#	count the number of statuses for given stepdata on sequence
	# {STEP: [ocurrence_count, frame_count]}
	# {{'entity_type': 'Status', 'code'='wtg', 'id': 0}: [6, 201L]}
	status_count = {}
	for status, frames in stepdata['status']:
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
		if stepdata['_seq'].cut_duration:
			frames = float(st[2])
			st.append((frames / stepdata['_seq'].cut_duration) * 100)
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

	# The LOWEST status on any shot/stepdata decides what the seq/stepdata status is
	# Note: This assumes that all tasks have status set. If some tasks don't
	# have status, this may result in the sequence task being set to 'Not Ready'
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
		# Statuses: All statuses on tasks with given stepdata on shots in sequence.
		# this excludes Omit and Final; we only set those if ALL tasks have that
		statuses = sorted([st[0] for st in status_sorted if st[0] not in ('omt','fin')])
		if len(statuses)==1:
			# All statuses are the same, so use that, no matter what it is
			lowest_step = statuses[0]
		elif 'rev' in statuses:
			# Whenever any shot in sequence is awaiting approval,
			# the entire seq/stepdata counts as To Approval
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

def _get_usernames(stepdata):
	usernames = []

	# solan hack - put the cinematograpohers at the end of shoot task users
	morten, janne = False, False
	usernamess = []
	for x in [x for x in stepdata['users'] if x]:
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


def run(projectname, *args, **kwargs):
	import time
	tm = time.time()
	TASKS = find_tasks(projectname, *args, **kwargs)

	do_the_shit(TASKS, commit=False)
	if CHANGES:
		seqcount = set([x[0].split('_')[0] for x in CHANGES])
		activity = Activity(code = 'update_sequence_tasks_'+dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'),
		                    name = 'Auto update %s sequence tasks' % projectname,
		                    project_id = 408,
		                    projectname = projectname,
		                    text = ('Auto updated %i tasks on %i sequences.' % (len(CHANGES),len(seqcount))),
		                    data = CHANGES)
		activity.add_to_session()

	Sequence.commit()
	print 'FUCKING DONE DAMNIT', round(time.time()-tm, 3)
	print __file__


if __name__=='__main__':
	import sys
	run(sys.argv[1])
	#run('odd')



