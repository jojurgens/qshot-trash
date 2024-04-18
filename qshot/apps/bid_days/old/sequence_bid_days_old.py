"""
Revision: 5141b75ac7dcca609b4d55db997b0753d90dd320
Date: 2023.11.03 15:01:23
3.12.4b
"""
from __future__ import print_function, division

import sys, time, warnings

try:
	import colorama
	from colorama import Fore
	colorama.init(autoreset=True)
	RED, CYAN, YELLOW, RESET = Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX, Fore.LIGHTYELLOW_EX, Fore.RESET
except ImportError:
	RED = CYAN = YELLOW = RESET = ''

# -----------------------------------------------------------------------------
if __name__=='__main__':
	# set sys.path
	import os,sys,imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# -----------------------------------------------------------------------------

import qshot
from qshot import loggers
LOG = loggers.getLogger('qshot.bid_days')
import qshot.sql.model as m
from qshot import api
from qshot.api import db

LAYOUT_SEC_PER_DAY = {
	'default': 30,
	'bukkene': 40
}
ANIM_SEC_PER_DAY = 4.5 # heltsuper
ROUND = 2

def update_bid_days(project, sequences=None, update_seq_lengths=True,
					echo=False, commit=True, get_calculations=False
					):
	"""Sets bid days on sequences. This is then copied to shots by copy_seq_to_shot(). Not sure about layout"""
	tm = tm_total = time.time()

	project = api.resolve('Project', project)
	LOG.info("update_bid_days on %s" % project.code)
	if echo: print("update_bid_days on %s" % project.code)

	if sequences:
		seqs = api.resolve('Sequence', sequences, project=project)
	else:
		seqs = m.Sequence.find(
			m.Sequence.project_id==project.id,
			m.Sequence.status!='omt',
			m.Sequence.sequence_type.notin_(['extra','test']),
			joinedload=['shots']
		)
	shot_ids = []
	for i, seq in enumerate(seqs):
		shot_ids.extend([s.id for s in seq.shots])

	LOG.debug('SQL: Found %i sequences with %i shots in %s sec' \
	      % (len(seqs), len(shot_ids), round(time.time()-tm, 3)))
	if update_seq_lengths:
		api.sequence.set_length(project.code, seqs, CYAN=CYAN, RESET=RESET)

	changes = []
	anim_bids, layout_bids = [], []
	for i, seq in enumerate(seqs):
		anim_bids.append(
			set_seq_bid(i, seq, changes, echo, get_calculations)
		)
	for i, seq in enumerate(seqs):
		layout_bid = set_layout_bid(i, seq, changes)

	if get_calculations:
		return '\n\n\n\n'.join(anim_bids)

	do_final_piff_paff(project, changes, commit, tm)

from qshot.lib.prettytable import PrettyTable

def set_seq_bid(i, seq, changes, echo=False, get_calculations=False):
	# All shots on sequence, excluding omitted ones and those that have no length
	seqshots = []
	skip_omitted = []
	skip_nolength = []

	for s in seq.shots:
		if s.cut_duration in (None, 0):
			skip_nolength.append(s.code)
		elif s.status=='omy':
			skip_omitted.append(s.code)
		else:
			seqshots.append(s)

	# Find the anim task on the seq, or create it
	seq_animtasks = m.Task.find(
		m.Task.sequence_id==seq.id,
		m.Task.step=='anim'
	)
	anim_shottasks = {
		t.shot_id: t
		for t in m.Task.find(
			m.Task.step=='anim',
			m.Task.shot_id.in_([s.id for s in seqshots])
		)
	}
	days_adjust = set([t.days_adjust or 0 for t in anim_shottasks.values()])

	##LOG.nag('Find tasks on seq %i of %i: %s - %s sec'
	## % (i+1, len(seqs), seq.code, round(time.time()-ttm, 3)))

	if seq_animtasks:
		task = seq_animtasks[0]
	else:
		task = api._create_task(seq, 'anim', commit=False)

	# Get fps - note that we only support one frame rate per movie
	if seq.project.fps:
		fps = seq.project.fps
	else:
		print('FPS not set on project %s. Using default (%i)'
			  % (seq.project.code, qshot.constants.FPS_DEFAULT))
		fps = qshot.constants.FPS_DEFAULT


	# Calculate length of (shots / fps) / sec per day
	# Sec per day is set by line producer or supe on each shot in Qshot
	shot_bid_days = [
		(s.cut_duration / fps) / (s.sec_per_day or ANIM_SEC_PER_DAY)
		for s in seqshots
	]
	# The combined value gives us the bid day value that we'll set on the seq
	seq_bid_days = sum(shot_bid_days)

	if echo or get_calculations:
		table_columns = ['name', 'length', 'seconds', 'sec/day', 'adjust', 'calculation', 'result'] # , 'current', 'same', 'diff'
		TABLE = PrettyTable(table_columns)
		for c in table_columns:
			TABLE.align[c] = 'r'

		for s in seqshots:
			anim_shottask = anim_shottasks.get(s.id)
			adjust = anim_shottask.days_adjust if anim_shottask else 0
			result = (s.cut_duration / fps) / (s.sec_per_day or ANIM_SEC_PER_DAY)
			booger = {
				'name':        s.code,
				'length':      s.cut_duration,
				'seconds':     round(s.cut_duration / fps, 3),
				'sec/day':     s.sec_per_day or ANIM_SEC_PER_DAY,
				'adjust':      adjust,
				'calculation': (
					'({cut} / {fps}) / {sec_per_day}'.format(
						cut = s.cut_duration,
						fps = fps,
						sec_per_day = (s.sec_per_day or ANIM_SEC_PER_DAY),
					)
				),
				'result': '{:.3f}'.format(result),
			}
			#print(
			#	'{name}: length: {length} - \t'
			#	'length/fps: {seconds}- \t'
			#	'length/fps/sec_perday ({calculation}\t = {result}'.format(**booger)
			#)
			TABLE.add_row([booger[c] for c in table_columns])

		TABLE.add_row([
			'',
			'{} fr'.format(sum([s.cut_duration for s in seqshots])), # length
			'{:.3f} sec'.format(
				sum([s.cut_duration / fps for s in seqshots])
				), # length / fps
			'',
			'',
			'',
			'{:.3f} days'.format(seq_bid_days)

		])
		text = [
			'ANIM Bid Days (%s/%s):' % (seq.projectname, seq.code) ,
			str(TABLE)
		]
		if skip_nolength:
			text.append('Skipped shots with no length: ' % ', '.join(skip_nolength))
		if skip_omitted:
			text.append('Skipped shots with status Omit: ' % ', '.join(skip_omitted))

		if round(seq_bid_days, 3) != round(task.bid_days or 0, 3):
			text.append('Bid days on %s need to be changed from %s to %s' % (
				task.code, task.bid_days, seq_bid_days
			))
		else:
			text.append('No change to bid days on %s (%s)' % (task.code, task.bid_days))
		if echo:
			print('\n'.join(text))
		if get_calculations:
			return '\n'.join(text)

	#if task.bid_days is not None and round(bid_days, 4) != round(task.bid_days, 4):

	#if not task.bid_days or round(bid_days, 4) != round(task.bid_days, 4):
	if not very_equal(task.bid_days, seq_bid_days):
		msg = (
			'Anim: Change bid days on sequence/{task_code}'
			' from {initial_bid_days:.4f} to {final_bid_days:.4f}'
			.format(
				task_code        = task.code,
				initial_bid_days = (task.bid_days or 0),
				final_bid_days   = seq_bid_days
		))
		print(CYAN + msg)
		changes.append(msg)
		LOG.info(msg)
		_set_value(task, 'bid_days', seq_bid_days)

	if days_adjust:
		if len(days_adjust) > 1:
			days_adjust = max(days_adjust)
			#try:
			#	raise ArithmeticError('Multiple days_adjust values on seq %s' % seq)
			#except:
			#	qshot.report_exception()
		else:
			days_adjust = list(days_adjust)[0]


		if not very_equal(task.days_adjust, days_adjust):
			msg = (
				'Anim: Change days_adjust on sequence/{task_code}'
				' from {initial_adjust:.2f} to {final_adjust:.2f}'
			.format(
				task_code        = task.code,
				initial_adjust = (task.days_adjust or 0),
				final_adjust   = days_adjust
			))
			print(CYAN + msg)
			changes.append(msg)
			LOG.info(msg)
			_set_value(task, 'days_adjust', days_adjust)


	elif task.bid_days is None:
		changes.append('Set bid_days to 0 on sequence/%s' % task)
		LOG.nag(changes[-1])
		_set_value(task, 'bid_days', 0)

"""
Anim: Change days_adjust on sequence/q025.0_anim from 0  to -0.27
Anim: Change days_adjust on sequence/q025.5_anim from 0  to -1.62
Anim: Change days_adjust on sequence/q058.0_anim from 0  to -3.00
Anim: Change days_adjust on sequence/q060.5_anim from 0  to -1.00
Anim: Change days_adjust on sequence/q061.0_anim from 0  to -2.23
Anim: Change days_adjust on sequence/q061.5_anim from 0  to -4.13
Anim: Change days_adjust on sequence/q066.0_anim from 0  to -6.48
Anim: Change days_adjust on sequence/q067.0_anim from 0  to -2.42
Anim: Change days_adjust on sequence/q068.0_anim from 0  to -3.79
Anim: Change days_adjust on sequence/q069.0_anim from 0  to -0.47
Anim: Change days_adjust on sequence/q071.0_anim from 0  to -1.51
Anim: Change days_adjust on sequence/q072.0_anim from 0  to -3.97
Anim: Change days_adjust on sequence/q073.0_anim from 0  to -1.84
Anim: Change days_adjust on sequence/q075.0_anim from 0  to -2.53
Anim: Change days_adjust on sequence/q076.0_anim from 0  to -2.45
Anim: Change days_adjust on sequence/q077.0_anim from 0  to -0.38
Anim: Change days_adjust on sequence/q078.0_anim from 0  to -2.73
Anim: Change days_adjust on sequence/q079.0_anim from 0  to -0.98
Anim: Change days_adjust on sequence/q080.0_anim from 0  to -0.62
Anim: Change days_adjust on sequence/q081.0_anim from 0  to -0.49
Anim: Change days_adjust on sequence/q083.0_anim from 0  to -7.17
Anim: Change days_adjust on sequence/q084.0_anim from 0  to -1.12
Anim: Change days_adjust on sequence/q085.0_anim from 0  to -2.86
Anim: Change days_adjust on sequence/q085.1_anim from 0  to -1.87
Anim: Change days_adjust on sequence/q086.0_anim from 0  to -3.19
Anim: Change days_adjust on sequence/q086.1_anim from 0  to -0.93
Anim: Change days_adjust on sequence/q088.0_anim from 0  to -2.09
Anim: Change days_adjust on sequence/q088.1_anim from 0  to -1.90
Anim: Change days_adjust on sequence/q089.0_anim from 0  to -4.24
Anim: Change days_adjust on sequence/q090.0_anim from 0  to -1.90
Anim: Change days_adjust on sequence/q091.0_anim from 0  to -0.99
Anim: Change days_adjust on sequence/q093.0_anim from 0  to -4.17
Anim: Change days_adjust on sequence/q094.0_anim from 0  to -3.26
Anim: Change days_adjust on sequence/q095.0_anim from 0  to -7.27
"""

def set_layout_bid(i, seq, changes):
	# Just auto-set layout bid days - unless default is -1, which means we won't
	# use bid days on a project (Knerten5, for example)
	# FixMe: Merge this with the above
	if 1:
		seq_layouttask = m.Task.find(m.Task.sequence_id==seq.id,
									  m.Task.step=='layout', precommit=False)
		if seq_layouttask:
			task = seq_layouttask[0]
		else:
			task = api._create_task(seq, 'layout', commit=False)

		fps = task.project.fps or qshot.constants.FPS_DEFAULT
		layout_sec_per_day = LAYOUT_SEC_PER_DAY.get(task.project.code, LAYOUT_SEC_PER_DAY['default'])
		bid_days = seq.cut_duration / fps / layout_sec_per_day

		if not very_equal(task.bid_days, bid_days):
			msg = (
				'Layout: Change bid_days on sequence/{task_code}'
				' from {initial_bid_days:.2f} to {final_bid_days:.2f}s'
				' - {duration}/{fps}/{sec_per_day} (length/fps/sec_per_day)'
				).format(
					task_code=task.code,
					initial_bid_days=(task.bid_days or 0),
					final_bid_days=bid_days,
					duration=seq.cut_duration,
					fps=24, sec_per_day=layout_sec_per_day
				)
			print(CYAN + msg)
			changes.append(msg)
			LOG.info(msg)
			_set_value(task, 'bid_days', bid_days)

def do_final_piff_paff(project, changes, commit, tm):
	# This belongs to update_bid_days(), but keeping it herte to preserve diffing and blame
	if changes:
		LOG.info('set_layout_anim_bid...\n\t%s' % '\n\t'.join(sorted(changes)))
		if commit:
			msg='Updating %i sequence tasks' % len(changes);
			print('\n'+msg); LOG.info(msg)
			m.commit()
		else:
			print('\nFound changes on %i sequence tasks' % len(changes))
			print('COMMIT is False, so no changes saved')
	else:
		LOG.debug('Found no changes on sequence tasks, but checking shots in any case')
		print('\nFound no changes on sequence tasks, but checking shots in any case')

	# Finally, copy the bid days from seqs to shots
	projectname = project.code
	copy_seq_to_shot(project.code, commit=commit)

	msg = 'Finished update_bid_days on {} in {:.1f} sec '.format(projectname, time.time()-tm)
	LOG.debug(msg)
	print(msg)

def copy_seq_to_shot(projectname, commit=True):
	LOG.nag('copy_seq_to_shot() - Copy seq values to shots...')
	if not commit:
		warnings.warn('commit is False, so no changes will be applied')

	seqs = api._fnd('Sequence', projectname=projectname)#, precommit=False)

	if not seqs:
		LOG.warn('API: Found no sequences')
		return

	shots = seqs.shots
	seq_tasks = seqs.tasks # prefetch
	shot_tasks = shots.tasks
	anim_layout_tasks = [t for t in shot_tasks if t.step in ('layout', 'anim')]

	def compare_float(a, b, rounding=ROUND):
		if a is None or b is None or round(a, rounding) != round(b, rounding):
			return True

	UPDATES = []
	for shottask in anim_layout_tasks: # shottask = shot_task[0]
		# find task on parent seq with same step as current shot task
		seqtasks = [x for x in shottask._shot._sequence._tasks
		            if x.step==shottask.step and x.master_task is not False]

		if len(seqtasks)==1:
			shotchange = {}
			for k in ('bid_days', 'worked', 'remaining'):
				if shottask[k] in ('', None, 0) and seqtasks[0][k]in ('', None, 0):
					continue
				if compare_float(seqtasks[0][k], shottask[k]):
					# value on seq task is different from shot task.
					# Copy value from seq to shot
					shotchange[k] = seqtasks[0][k]
					LOG.nag('Change %s on %s from %s to %s' % (k, shottask.code, shottask[k], seqtasks[0][k]))

			if shotchange:
				shotchange.update({
					'entity_type': 'Task',
					'__code': shottask.code,
					'id':        shottask.id,
					'_metadata':  seqtasks[0]._metadata
					}) # Task._metadata
				UPDATES.append(shotchange)

	if not UPDATES:
		LOG.debug('No changes to shot tasks')
	elif commit and UPDATES:
		LOG.info('Update %i shots' % len(UPDATES))
		result = db.batch_update2(UPDATES, commit_for_real=True)
		LOG.debug('Updated shots')
		return result
	return UPDATES

def _set_value(entity, column, value):
	entity[column] = value

def very_equal(first, second, treshold=0.001):
	diff = (first or 0) - (second or 0)
	return diff > (treshold * -1) and diff < treshold


if __name__=='__main__':
	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str.lower)
	parser.add_argument('-seqs', type=str.lower, default='')
	args = parser.parse_args()

	if not args.project:
		raise Exception('-project arg missing')

	update_bid_days(
		project=args.project,
		sequences = [x.strip() for x in args.seqs.split(',')] if args.seqs else None
	)