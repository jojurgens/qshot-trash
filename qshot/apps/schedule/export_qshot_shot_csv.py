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

import datetime
from qshot.config_tasks import STEPS3, STATUSES, get_steps3
import qshot.lib.helpers as h
from qconfig.naming import shotnum
from qshot.api._base import resolve_user
from qshot.sql.model import Shot, User
from qshot.api.find import find as FIND

IGNORE_STEPS = ['edit'] # set to [] if not ignoring anything
"""
this no good right now
UPDATED_AFTER = datetime.datetime(2014,9,23, 0, 0, 0)
## uncomment the next line if you DONt want to limit by date
#UPDATED_AFTER = None
"""

##def get_steps(entity_type):
##	STEPS = {}
##	if entity_type == 'Asset':
##		step_codes = ('design', 'model', 'proxy', 'texture', 'shading',
##		              'shapes', 'rig', 'sim', 'setdress')
##	else:
##		step_codes = ('layout', 'block', 'anim', 'sim', 'light', 'render', 'fx', 'vfx', 'comp')
##	for _i, _step in enumerate(step_codes):
##		STEPS[_step] = '%02d-%s' % (_i, _step)
##	return STEPS
STEPS = dict((st.code,st) for st in get_steps3('Shot', 'odd'))

def bid_days_anim(shots):
	for shot in shots:
		frames = shot.cut_duration
		for task in shot.tasks:
			if task.step == 'anim':
				frames_per_day = float(4 * 24) # seconds * frames
				if not shot.cut_duration:
					raise ValueError("Shot length has not been set on %s. Please set the values in the 'Cut in' and Cut out' fields, and make sure the 'Frames' field is set" % shot)
				bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
				print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))

			if task.step == 'anim':
				frames_per_day = float(4 * 24) # seconds * frames
				bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
				print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))
				shot._BID_DAYS_ANIM = bid_days
"""
LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for aa faa tallet i dager
 eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13

COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
 eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6
"""
def bid_days_light_comp():
	for s in shots:
		shots_by_seq.setdefault(s.seqname, [])
		shots_by_seq[s.seqname].append(s)
	for seqname, shots in shots_by_seq.items():
		light_tasks = []
		comp_tasks = []
		for s in shots:
			for t in s.tasks:
				if t.step == 'light':
					s._BID_DAYS_LIGHT = (len(shots) * 1.6) / 7
				elif t.step=='comp':
					s._BID_DAYS_COMP = (len(shots) * 1.2) / 7


def qshot_2_ms(projectname):
	##steps = ['layout','block','anim','light']
	##Stepss = map(Step, steps)
	##print sorted(Stepss)
	users = FIND('User')
	shots = FIND('Shot', project=projectname)
	shots.fetch_sequences()
	shots.fetch_tasks()
	#users = User.find()
##	shots = Shot.find(Shot.projectname=='odd',
##		              #Shot.seqname=='q002.5',
##		              joinedload=['tasks','sequence'])

	"""
	seq_step_users_shots:
	Put everything in dict keyed by ('seq', 'step', 'username') -
	   {(u'q002.0', u'anim'): {u'Morten': [Shot(code='q002.0_s001.0', id=25732),
	                                       Shot(code='q002.0_s002.0', id=25734),...]}}
	"""                                       
	seq_step_users_shots = {}
	all_shotnums = {}
	for s in shots:
		all_shotnums.setdefault(s.seqname, [])
		all_shotnums[s.seqname].append(shotnum(s))
		for t in s.tasks:
			key =  (s.seqname, t.step)
			seq_step_users_shots.setdefault(key, {})
			seq_step_users_shots[key].setdefault(t.usernames, [])
			seq_step_users_shots[key][t.usernames].append(s)
	seq_step_users_shots = sorted(seq_step_users_shots.keys())

	# Set bid_days on each anim task
	bid_days_anim(shots)
	## fill gaps
	##seq_step = {}
	##for (seqname, step, usernames), shots in seq_step_users_shots.items():
	##	seq_step.setdefault((seqname, step), [])
	##	seq_step[(seqname, step)].append(shots)


	seq_steps_sorted = {}
	for key in sorted(seq_step_users_shots.keys()):
		lines = []
		(seqname, step) = key
		if step not in STEPS:
			print 'Unknown step:',step
			continue
		step_pretty = STEPS[step]
		if step in IGNORE_STEPS:
			continue
		if len(seq_step_users_shots[key])==1:
			# single entry for this seq
			user = seq_step_users_shots[key].keys()[0]
			if user:
				username = resolve_user(user, users).name
			else:
				username = ''
			shots = seq_step_users_shots[key][user]

			summed_status, all_statuses, remaining = _get_summed_status(shots, step)
			#bid_days = _get_summed_bid_days(shots, step)
			if summed_status=='rdy':
				summed_status, all_statuses = _get_summed_status(shots, step)
			seconds = shots[0].sequence.seconds
			lines.append('5003s-{seqname}_{step}\t{username}\t{remaining}\t{seqname}\t{seconds}\t{step_pretty}\t{summed_status}\t{all_statuses}'.format(**locals()))
		else:
			# separate entries per assigned user
			for usernames, shots in seq_step_users_shots[key].items():
				# each seq/step may have multiple artists working on the shots
				# get separate entries for each artist - eg
				#    5003s-q001.0(1-5)_anim > Frank Thomas
				#    5003s-q001.0(6-10)_anim > Ollie Johnston
				#
				# Some shots may have been retired, so we need to deal with that:
				# If shot 3 is gone, we dont want the text to be 1-2,4-5
				shotnums = map(shotnum, shots)
				full_range = range(shotnums[0], shotnums[-1]+1)

				if len(shotnums) != len(full_range):
					# inject any missing shot numbers in the current range
					for num in full_range:
						if num not in shotnums and num not in all_shotnums[seqname]:
							shotnums.append(num)

				shot_ranges = h.range_str(shotnums).replace(' ','')
				if usernames:
					username = resolve_user(usernames, users).name
				else:
					username = ''
				summed_status, all_statuses, remaining = _get_summed_status(shots, step)

				# sum bid days
				#bid_days = _get_summed_bid_days(shots, step)

				seconds = shots[0].sequence.seconds#'%s-%s' % (STEPS[step].weight, step)
				lines.append('5003s-{seqname}({shot_ranges})_{step}\t{username}\t{remaining}\t{seqname}\t{seconds}\t{step_pretty}\t{summed_status}\t{all_statuses}'.format(**locals()))
				#print line

		# put this into YET another dict, in order to sort by step
		seq_steps_sorted.setdefault(seqname, {})
		if not STEPS3['Shot'].get(step):
			print 'Skip', step
			continue
		seq_steps_sorted[seqname].setdefault(STEPS3['Shot'][step], {})
		if len(seq_step_users_shots[key])==1:
			seq_steps_sorted[seqname][STEPS3['Shot'][step]][seqname] = '\n'.join(lines)
		else:
			seq_steps_sorted[seqname][STEPS3['Shot'][step]][shotnums[0]] = '\n'.join(lines)

	lines = ['Name\tResource_Names\tRemaining\tSequence\tSeconds\tStep\tStatus\tAll_Statuses']
	for seqname in sorted(seq_steps_sorted.keys()):
		for step in sorted(seq_steps_sorted[seqname], key=lambda x: x.weight):
			for num in sorted(seq_steps_sorted[seqname][step]):
				line = seq_steps_sorted[seqname][step][num]
				print line
				lines.append(line)

	return lines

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
		return '%02d-%s' % (STATUSES.get(summed_status).weight, summed_status), all_statuses, remaining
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
		return '%02d-%s' % (STATUSES[summed_status].weight, summed_status), all_statuses
	else:
		return '', all_statuses


if __name__=='__main__':
	qshot_2_ms('odd')
	raw_input('Done')