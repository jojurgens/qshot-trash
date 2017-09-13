from __future__ import division

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import time, datetime
import qshot.config_tasks as config_tasks
import qshot.lib.helpers as h
import qconfig.naming as qname
from qshot.sql.model import Shot, User
tm = time.time()
import qshot.api.all as api
print 'Import api:', round(time.time()-tm, 3)
from qshot.api._base import resolve_user
import qshot.api as api
from qshot.api import db

IGNORE_STEPS = ['edit'] # set to [] if not ignoring anything

# ------------------------------------------------------------------------------
# Scheduling settings for Odd
TOTAL_HOURS = {
    'anim': 900
}
TOTAL_FRAMES = 14576
# ------------------------------------------------------------------------------


STEPS = dict((st.code,st) for st in config_tasks.get_steps3('Shot', 'odd'))


# ANIM CALCULATION:

def calculate_task_average(step, shots, print_=False):
	"""Calculates amount of work - in hours - that can be spent on each task of step.
	Returns dict containing:

	* **frames_omitted** Frames belonging to tasks with status *omit*.
	                     These are not counted when calculating the frame average.
	* **hours_per_frame** Time that can be spent on each frame.
	* **task_frames** Number of frames belonging to tasks with dany status but *omit*.
	* **total_frames** Total Number of frames in movie

	For example: ::

	  {'frames_omitted': 107L,
	  'hours_per_frame': 0.062201948994401825,
	  'match': True,
	  'task_frames': 14469L,
	  'total_frames': 14576}
	"""
	hour_per_frame = TOTAL_HOURS[step] / TOTAL_FRAMES

	not_started = {}
	in_progress = {}
	finished = {}
	omitted = {}

	for shot in shots:
		task = shot.get_task_by_step(step)
		if not task:
			print 'NO TASK ON', shot
		elif not task.status or task.status in config_tasks.STATUS_WAITING:
			not_started[shot.code] = [shot.cut_duration, task.worked]
		elif task.status in config_tasks.STATUS_WORKING:
			in_progress[shot.code] = [shot.cut_duration, task.worked]
		elif task.status == 'fin':
			finished[shot.code] = [shot.cut_duration, task.worked]
		elif task.status == 'omt':
			omitted[shot.code] = [shot.cut_duration, task.worked]
		else:
			raise Exception('Unknown status: %s'%task.status)

	not_started = {'data': not_started, 'tasks': len(not_started), 'frames': sum([x[0] for x in not_started.values()])}
	in_progress = {'data': in_progress, 'tasks': len(in_progress), 'frames': sum([x[0] for x in in_progress.values()])}
	omitted     = {'data': omitted,     'tasks': len(omitted),    'frames': sum([x[0] for x in omitted.values()])}
	finished    = {'data': finished,    'tasks': len(finished),    'frames': sum([x[0] for x in finished.values()])}

	total = {
	    'total_frames':  TOTAL_FRAMES,
	    'task_frames':   sum([not_started['frames'], in_progress['frames'], finished['frames']]),
	    'frames_omitted': omitted['frames']
	}
	total['match'] = total['total_frames'] == (total['task_frames'] + total['frames_omitted'])
	total['hours_per_frame'] = TOTAL_HOURS[step] / total['task_frames']

	print """
total frames:   {total_frames}
task frames:    {task_frames}
omitted:        {frames_omitted}
hours per frame:{hours_per_frame}\n""".format(**total)


	not_started['hours'] = not_started['frames'] * total['hours_per_frame']
	in_progress['hours'] = in_progress['frames'] * total['hours_per_frame']
	finished['hours']    = finished['frames']    * total['hours_per_frame']
	omitted['hours']     = omitted['frames']     * total['hours_per_frame']

	print 'Not Started: {tasks:>3} tasks ({frames:>5} fr): {hours:.1f} hr'.format(**not_started)
	print 'In Progress: {tasks:>3} tasks ({frames:>5} fr): {hours:.1f} hr'.format(**in_progress)
	print 'Finished:    {tasks:>3} tasks ({frames:>5} fr): {hours:.1f} hr'.format(**finished)
	print 'Omitted :    {tasks:>3} tasks ({frames:>5} fr): {hours:.1f} hr'.format(**omitted)

	return total
		#isinstance(task, api.Task)
##		if task:
##			finished[shot.code] = [shot.cut_duration, task.wo
##			                       total_hours_worked_on_finished_tasks = \
##	    sum([shot.task(step) for shot in shots
##	         if shot.task(step)
##	         and shot.task(step).status=='fin'])
##
##	# get
##	total_frames_finished = \
##	    sum([shot.cut_duration for shot in shots
##	         if (shot.task(step)
##	             and shot.task(step).status=='fin')])
##
##	remaining_hours = total_hours - total_hours_worked_on_finished_tasks
##	remaining_frames = total_frames - total_frames_finished
##	frame_average = remaining_hours / remaining_frames
##
##	return frame_average


def set_bid_days(projectname, steps=None):
	shots = api.find('Shot', project=projectname)
##	             columns=['code','id','seqname','projectname','project_id','cut_duration'])
	tasks = shots.fetch_tasks()

	# caculate available work hours per frame available to unfinished tasks
	average = calculate_task_average('anim', shots)

	# UPDATE PER SHOT
	"""
	updates = []
	for shot in shots:
		for task in shot.tasks:
			if task.step == 'anim':
				bid_days = round((shot.cut_duration * average['hours_per_frame']) / 7.5, 1)
				if bid_days != task.bid_days:
					print task.code, shot.cut_duration,'fr', bid_days, 'days'
					updates.append({
						'entity_type': 'Task',
						'id': task.id,
						'__code': task.code,
						'bid_days': bid_days})
	db.batch_update('Task', updates)
	"""

	# UPDATE PER SEQ/USER
	users = api.find('User')
	seqs  = shots.fetch_sequences()

	"""
	all_shotnums / seq_step_users_shots
	Put everything in dict keyed by ('seq', 'step', 'username') - eg:
	    {(u'q002.0', u'anim'): {u'Morten': [Shot(code='q002.0_s001.0', id=25732),
										    Shot(code='q002.0_s002.0', id=25734),...]}}
	"""
	all_shotnums, seq_step_users_shots = order_seq_step_users_shots(shots, steps)

	# set bid days on shots
	UPDATES = []
	validate = {
	    'print': [],
	    'check_total_hours': 0,
	    'check_total_frames': 0}

	for (seq, step) in sorted(seq_step_users_shots.keys()):
		users_shots = seq_step_users_shots[(seq, step)]
		for username, shots_tasks in users_shots.items():
			total_frames = sum([s.cut_duration for s,t in shots_tasks])
			hours = average['hours_per_frame'] * total_frames
			validate['check_total_hours'] += hours
			validate['check_total_frames'] += total_frames
			days = hours / 7.5
			for shot, task in shots_tasks:
				validate['print'].append(('seq: {shot.seqname} - {total_frames} frames - '
				                          '{days:.1f} days').format(**locals()))
				UPDATES.append({
				    'entity_type': 'Task',
				    'id': task.id,
				    '__code': task.code,
				    'bid_days': days})

	validate['print'] = sorted(set(validate['print']))
	print '\n'.join(validate['print'])
	print 'total frames', validate['check_total_frames']
	print 'total hours', validate['check_total_hours']

	db.batch_update2(UPDATES)
	return

##	all_shotnums
##
##	TASKS = m.Tas
##
####	 fill gaps
####	seq_step = {}
####	for (seqname, step, usernames), shots in seq_step_users_shots.items():
####		seq_step.setdefault((seqname, step), [])
####		seq_step[(seqname, step)].append(shots)
##
##
##	seq_steps_sorted = {}
##	for key in sorted(seq_step_users_shots.keys()):
##		lines = []
##		(seqname, step) = key                                                   # (u'q001.0', u'anim')
##		if step not in STEPS:
##			print 'Unknown step:',step
##			continue
##		step_pretty = STEPS[step]
##		if step in IGNORE_STEPS:
##			continue
##		if len(seq_step_users_shots[key])==1:
##			# single entry for this seq
##			user = seq_step_users_shots[key].keys()[0]                          # 'Yaprak'
##			if user:
##				# Use cache for this
##				username = resolve_user(user, users).name                       # 'Yaprak Morali'
##			else:
##				username = ''
##			shots = seq_step_users_shots[key][user]
##
##			# summed_status - the status that will be displayed in gui
##			# all_statuses - all statuses on tasks of given step
##			# remaining work days available
##			summed_status, all_statuses, remaining = \
##			    _get_summed_status(shots, step)                                 # summed_status: '07-ip', all_statuses: 'wtg wtg wtg wtg omt wtg', remaining: ''
##			print ("seq/step/user: {seqname}/{step}/{user} - summed_status:"
##			       "'{summed_status}', all_statuses:'{all_statuses}', "
##			       "remaining:'{remaining}'").format(**locals())
##
##			#bid_days = _get_summed_bid_days(shots, step)
##			if summed_status=='rdy':
##				summed_status, all_statuses = _get_summed_status(shots, step)
##			seconds = shots[0].sequence.seconds
##			lines.append(('5003s-{seqname}_{step}\t{username}\t{remaining}'
##			              '\t{seqname}\t{seconds}\t{step_pretty}'
##			              '\t{summed_status}\t{all_statuses}').format(**locals()))
##		else:
##			# separate entries per assigned user
##			for usernames, shots in seq_step_users_shots[key].items():
##				# each seq/step may have multiple artists working on the shots
##				# get separate entries for each artist - eg
##				#    5003s-q001.0(1-5)_anim > Frank Thomas
##				#    5003s-q001.0(6-10)_anim > Ollie Johnston
##				#
##				# Some shots may have been retired, so we need to deal with that:
##				# If shot 3 is gone, we dont want the text to be 1-2,4-5
##				shotnums = map(qname.shotnum, shots)
##				full_range = range(shotnums[0], shotnums[-1]+1)
##
##				if len(shotnums) != len(full_range):
##					# inject any missing shot numbers in the current range
##					for num in full_range:
##						if num not in shotnums and num not in all_shotnums[seqname]:
##							shotnums.append(num)
##
##				shot_ranges = h.range_str(shotnums).replace(' ','')
##				if usernames:
##					username = resolve_user(usernames, users).name
##				else:
##					username = ''
##				summed_status, all_statuses, remaining = _get_summed_status(shots, step)
##
##				# sum bid days
##				#bid_days = _get_summed_bid_days(shots, step)
##
##				seconds = shots[0].sequence.seconds#'%s-%s' % (STEPS[step].weight, step)
##				lines.append(('5003s-{seqname}({shot_ranges})_{step}\t{username}'
##				              '\t{remaining}\t{seqname}\t{seconds}\t{step_pretty}'
##				              '\t{summed_status}\t{all_statuses}').format(**locals()))
##
##		# put this into YET another dict, in order to sort by step
##		seq_steps_sorted.setdefault(seqname, {})
##		if not config_tasks.STEPS3['Shot'].get(step):
##			print 'Skip', step
##			continue
##		seq_steps_sorted[seqname].setdefault(config_tasks.STEPS3['Shot'][step], {})
##		if len(seq_step_users_shots[key])==1:
##			seq_steps_sorted[seqname][config_tasks.STEPS3['Shot'][step]][seqname] = '\n'.join(lines)
##		else:
##			seq_steps_sorted[seqname][config_tasks.STEPS3['Shot'][step]][shotnums[0]] = '\n'.join(lines)
##
##
##	lines = ['Name\tResource_Names\tRemaining\tSequence\tSeconds\tStep\tStatus\tAll_Statuses']
##	for seqname in sorted(seq_steps_sorted.keys()):
##		for step in sorted(seq_steps_sorted[seqname], key=lambda x: x.weight):
##			for num in sorted(seq_steps_sorted[seqname][step]):
##				line = seq_steps_sorted[seqname][step][num]
##				print line
##				lines.append(line)
##
##	return lines




def order_seq_step_users_shots(shots, steps):
	"""
	Put everything in dict keyed by ('seq', 'step', 'username')
	::

	   {(u'q002.0', u'anim'): {u'Morten': [Shot(code='q002.0_s001.0', id=25732),
										   Shot(code='q002.0_s002.0', id=25734),...]}}
	"""
	seq_step_users_shots = {}
	all_shotnums = {}
	for s in shots:
		all_shotnums.setdefault(s.seqname, [])
		all_shotnums[s.seqname].append(qname.shotnum(s.code))
		for t in s.tasks:
			if not steps or t.step in steps:
				key =  (s.seqname, t.step)                                  # ('q001.0', 'anim')
				seq_step_users_shots.setdefault(key, {})                    # {('q001.0', 'anim'): {}}
				seq_step_users_shots[key].setdefault(t.usernames, [])       # {('q001.0', 'anim'): {'Yaprak': []}}
				seq_step_users_shots[key][t.usernames].append((s,t))        # {(u'q001.0', u'anim'): {u'Yaprak': [(<ShotEntity q001.0_s001.0 (odd/25773)>,
																			#								       <TaskEntity q001.0_s001.0_anim (odd/53964)>)]}}
	#seq_step_users_shots = sorted(seq_step_users_shots.keys())
	return all_shotnums, seq_step_users_shots



def write(lines):
	from qshot import Path
	import socket
	csv = Path(r'S:\pipeline\resources\msproject\csv\qshot_shot.csv')
##	            % (os.getenv('USER', os.getenv('USERNAME')),
##	               socket.gethostname().lower()))
	csv.append_date(now=True)
	csv.write('\n'.join(lines))
	csv.parent.startfile()


def _get_summed_status(shots, step):
	# summed_status - the status that will be displayed in gui
	# all_statuses - al statuses on tasks of given step
	# remaining work days available
	step_tasks = []
	remaining = []
	all_statuses = ''
	for s in shots:
		step_task = [t for t in s.tasks if t.step==step]
		if step_task:
			step_tasks.append(step_task[0].status)
			remaining.append(step_task[0].remaining)
	summed_status = list(set(step_tasks))
	remaining = list(set(remaining))
	if remaining and remaining[0]:
		remaining = str(round(remaining[0], 1))
	else:
		remaining = ''
	if not summed_status:
		summed_status = 'n/a'
	elif len(summed_status)==1:
		summed_status = summed_status[0]
	else:
		summed_status = 'ip'
		all_statuses = ' '.join(step_tasks)
	if summed_status:
		if summed_status == 'n/a':
			return '', all_statuses, remaining
		return '%02d-%s' % (config_tasks.STATUSES.get(summed_status).weight, summed_status), all_statuses, remaining
	else:
		return '', all_statuses, remaining



def _get_summed_bid_days(shots, step):
	step_tasks = []
	all_statuses = ''
	for s in shots:
		step_task = [t for t in s.tasks if t.step==step]
		if step_task:
			step_tasks.append(step_task[0].status)
	summed_status = list(set(step_tasks))
	if not summed_status:
		summed_status = 'n/a'
	elif len(summed_status)==1:
		summed_status = summed_status[0]
	else:
		summed_status = 'ip'
		all_statuses = ' '.join(step_tasks)
	if summed_status:
		return '%02d-%s' % (config_tasks.STATUSES[summed_status].weight, summed_status), all_statuses
	else:
		return '', all_statuses

# This is what we used on Knutsen:
##def ___bid_days_anim(shots):
##	for shot in shots:
##		frames = shot.cut_duration
##		for task in shot.tasks:
##			if task.step == 'anim':
##				frames_per_day = float(4 * 24) # seconds * frames
##				if not shot.cut_duration:
##					raise ValueError("Shot length has not been set on %s. Please set the values in the 'Cut in' and Cut out' fields, and make sure the 'Frames' field is set" % shot)
##				bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
##				print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))
##
##			if task.step == 'anim':
##				frames_per_day = float(4 * 24) # seconds * frames
##				bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
##				print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))
##				shot._BID_DAYS_ANIM = bid_days
##"""
##LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for aa faa tallet i dager
## eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13
##
##COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
## eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6
##"""
##def ___bid_days_light_comp():
##	"""This is what we used on Knutsen"""
##	for s in shots:
##		shots_by_seq.setdefault(s.seqname, [])
##		shots_by_seq[s.seqname].append(s)
##	for seqname, shots in shots_by_seq.items():
##		light_tasks = []
##		comp_tasks = []
##		for s in shots:
##			for t in s.tasks:
##				if t.step == 'light':
##					s._BID_DAYS_LIGHT = (len(shots) * 1.6) / 7
##				elif t.step=='comp':
##					s._BID_DAYS_COMP = (len(shots) * 1.2) / 7


if __name__=='__main__':
	lines = set_bid_days('odd', ['anim'])

	print '-'*100
	print '\n'.join(lines)

