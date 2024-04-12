""" Each shot within a sequence can have a specific sec_per_day attribute
set, which defines how many seconds of work can be completed in one day
for that particular shot. This might vary depending on the complexity or
type of the shot. If this attribute isn't set, a default value (like
ANIM_SEC_PER_DAY) is used. This default is pre-defined based on standard
expectations for a particular type of work (e.g., animation).

Step-by-Step Calculation of Bid Days for Shots:

Determine Cut Duration:

Each shot has a cut_duration which is the length of the shot in frames. To
convert this into seconds, it is divided by the frame rate (fps).

Calculate Individual Shot Bid Days:

For each shot, the total seconds (from the step above) is divided by the
shot’s sec_per_day. This gives the number of days it is estimated to
complete the shot. If sec_per_day is not specified for a shot, the default
rate is used.

Aggregating Shot Bid Days for Sequences:
Sum Up Bid Days:

Once each shot's bid days are calculated, these are summed to determine
the total bid days for the entire sequence. This aggregate sum represents
the total time estimated to complete all the shots within that sequence.

Example:
Suppose a sequence consists of three shots. Each shot has a different cut_duration and possibly different sec_per_day settings. By applying the formula (cut_duration / fps) / sec_per_day, you calculate the bid days for each shot. Summing these individual bid days gives the total bid days required for the sequence.

This approach ensures that the unique characteristics of each shot are considered in the overall project timeline, allowing for more precise and tailored project management. It helps in setting realistic deadlines and efficiently allocating resources across different tasks within a project.
"""
from __future__ import print_function, division

import time, warnings
from random import randint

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
	import os, sys, imp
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
PRINT_TABLE = True

def update_bid_days(project, sequences=None, update_seq_lengths=True,
					echo=PRINT_TABLE, commit=True, get_calculations=False,
					dry_run=False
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

	if dry_run:
		for seq in seqs:
			for s in seq.shots:
				s.cut_in += randint(-5, 5)
				s.cut_out += randint(-5, 5)

	LOG.debug('SQL: Found %i sequences with %i shots in %s sec' \
	      % (len(seqs), len(shot_ids), round(time.time()-tm, 3)))
	if update_seq_lengths:
		api.sequence.set_length(project.code, seqs, CYAN=CYAN, RESET=RESET)

	changes = []
	anim_bids, layout_bids = [], []
	for i, seq in enumerate(seqs):
		anim_bids.append(
			set_seq_bid(i, seq, changes, echo, get_calculations, dry_run)
		)
	#for i, seq in enumerate(seqs):
	#	layout_bid = set_layout_bid(i, seq, changes)

	if get_calculations:
		return '\n\n\n\n'.join(anim_bids)

	do_final_piff_paff(project, changes, commit, tm)

from qshot.lib.prettytable import PrettyTable

def set_seq_bid(i, seq, changes, echo=False, get_calculations=False, dry_run=False):
	# All shots on sequence, excluding omitted ones and those that have no length



	def get_all_the_stuff(seq):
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
		if seq_animtasks:
			seqtask = seq_animtasks[0]
		else:
			seqtask = api._create_task(seq, 'anim', commit=False)

		anim_shottasks = {
			t.shot_id: t
			for t in m.Task.find(
				m.Task.step=='anim',
				m.Task.shot_id.in_([s.id for s in seqshots])
			)
		}
		return seqtask, anim_shottasks, seqshots, skip_omitted, skip_nolength
	seqtask, anim_shottasks, seqshots, skip_omitted, skip_nolength = get_all_the_stuff(seq)


	##LOG.nag('Find tasks on seq %i of %i: %s - %s sec'
	## % (i+1, len(seqs), seq.code, round(time.time()-ttm, 3)))


	fps = get_fps(seq)
	seq_bid_days = get_bid_days(seqshots, fps)

	if dry_run or PRINT_TABLE or get_calculations:
		text = make_meganice_table(seqtask, seqshots, skip_nolength, skip_omitted, anim_shottasks, fps, seq_bid_days, seq)
		if PRINT_TABLE:
			print(text)
		if get_calculations:
			return text

	do_rest_of_the_stuff(seqtask, seq_bid_days, changes, anim_shottasks)

if True:
	def get_fps(seq):
		"""Get the fps from the project, or use the default if not set.
		 Note that we only support one frame rate per project."""
		# FixMe: Change fps to float? Have never needed it, but you never know
		if seq.project.fps:
			fps = seq.project.fps
		else:
			print('FPS not set on project %s. Using default (%i)'
				  % (seq.project.code, qshot.constants.FPS_DEFAULT))
			fps = qshot.constants.FPS_DEFAULT
		return fps

	def get_bid_days(seqshots, fps):
		"""
		Calculates the bid days for each shot individuual shots by dividing the length
		in seconds by the shot's `sec_per_day` attribute (or a default value if not set).
		The bid days for the sequence is the sum of the bid days for all shots in the sequence.
		"""
		shot_bid_days = [
			(s.cut_duration / fps) / (s.sec_per_day or ANIM_SEC_PER_DAY)
			for s in seqshots
		]
		# The combined value gives us the bid day value that we'll set on the seq
		seq_bid_days = sum(shot_bid_days)
		return seq_bid_days

	def make_meganice_table(task, seqshots, skip_nolength, skip_omitted, anim_shottasks, fps, seq_bid_days, seq):
		"""Constructs a text-based table with shot details and bid day calculations."""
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
			'', '', '',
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

		return '\n'.join(text)



	#if task.bid_days is not None and round(bid_days, 4) != round(task.bid_days, 4):

	#def set_seq_values(task, seq_bid_days, changes, anim_shottasks):

def do_rest_of_the_stuff(seqtask, seq_bid_days, changes, anim_shottasks):
	#if not seqtask.bid_days or round(bid_days, 4) != round(seqtask.bid_days, 4):
	if not very_equal(seqtask.bid_days, seq_bid_days):
		msg = (
			'Anim: Change bid days on sequence/{task_code}'
			' from {initial_bid_days:.4f} to {final_bid_days:.4f}'
			.format(
				task_code        = seqtask.code,
				initial_bid_days = (seqtask.bid_days or 0),
				final_bid_days   = seq_bid_days
		))
		print(CYAN + msg)
		changes.append(msg)
		LOG.info(msg)
		_set_value(seqtask, 'bid_days', seq_bid_days)

	days_adjust = set([t.days_adjust or 0 for t in anim_shottasks.values()])
	if days_adjust:
		if len(days_adjust) > 1:
			days_adjust = max(days_adjust)
			#try:
			#	raise ArithmeticError('Multiple days_adjust values on seq %s' % seq)
			#except:
			#	qshot.report_exception()
		else:
			days_adjust = list(days_adjust)[0]

		if not very_equal(seqtask.days_adjust, days_adjust):
			msg = (
				'Anim: Change days_adjust on sequence/{task_code}'
				' from {initial_adjust:.2f} to {final_adjust:.2f}'
			.format(
				task_code        = seqtask.code,
				initial_adjust = (seqtask.days_adjust or 0),
				final_adjust   = days_adjust
			))
			print(CYAN + msg)
			changes.append(msg)
			LOG.info(msg)
			_set_value(seqtask, 'days_adjust', days_adjust)


	elif seqtask.bid_days is None:
		changes.append('Set bid_days to 0 on sequence/%s' % seqtask)
		LOG.nag(changes[-1])
		_set_value(seqtask, 'bid_days', 0)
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
"""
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
	""""
	Copies sequence bid day values back to corresponding shot tasks. For example,
	the bid_days, worked and remain values on a sequence anim task is copied to all
	the anim tasks belonging to shots that are children of the sequence in question.
	"""
	"""
	The function `copy_seq_to_shot` plays a critical role in synchronizing updated sequence bid days back to individual shots and their tasks within a project. This is crucial for ensuring that the granular components of a project (the shots) reflect the broader planning and adjustments made at the sequence level. Here's how this process works, streamlined into an understandable workflow:

	### Copying Sequence Values to Shot Tasks in Media Production

	1. *Retrieve all sequences belonging to given project.

	2. Fetch all shots and tasks related to these sequences, filtering by given step.

	3. For the relevant task on each shot,  identifies the corresponding task in the
	   parent sequence that matches the same step (either 'layout' or 'anim').

	4. When values of `bid_days`, `worked`, `remaining`) differ between the
	shot task and the sequence task. If these values differ, indicating that
	the sequence task has been updated and those changes need to be reflected
	in the shot task, the function prepares to update the shot task with
	these new values from the sequence task.

	4. **Updating Shot Tasks**: - Changes are prepared in a structured format
	(a dictionary here referred to as `shotchange`) which includes the new
	values and metadata required to update the task in the database. - If any
	changes are detected and prepared, they are added to an updates list
	(`UPDATES`).


	* Fetches all sequences in the project
	* If no sequences are found, it logs a warning and returns.
	* Fetches all shots and tasks related to the sequences, filtering tasks by step
	  'layout' or 'anim'.
	* For each task, it finds the corresponding task in the parent sequence with the same step.
	* When certain values (bid_days, worked, remaining) are different between the sequence task
	  and the shot task, it prepares to update the shot task with the sequence task's values.
	* If there are any changes to be made, it updates the shot task with the new values
	  and adds it to the UPDATES list.
	* If there are any updates and commit is True, it commits the updates to the database
	"""
	LOG.nag('copy_seq_to_shot() - Copy seq values to shots...')
	if not commit:
		warnings.warn('commit is False, so no changes will be applied')

	seqs = api._fnd('Sequence', projectname=projectname)#, precommit=False)

	if not seqs:
		LOG.warn('API: Found no sequences')
		return

	shots = seqs.shots
	seq_tasks = seqs.tasks # prefetch
	shot_tasks = shots.tasks # absurdly heavy query - fix this!
	anim_layout_tasks = [t for t in shot_tasks if t.step in ('layout', 'anim')]

	def compare_float(a, b, rounding=ROUND):
		if a is None or b is None or round(a, rounding) != round(b, rounding):
			return True

	UPDATES = []
	for shottask in anim_layout_tasks: ## shottask = shot_task[0]
		# Find task on parent seq with same step as current shot task
		seqtasks = [x for x in shottask._shot._sequence._tasks
		            if x.step==shottask.step and x.master_task is not False]

		if len(seqtasks)==1:
			shotchange = {}
			for k in ('bid_days', 'worked', 'remaining'):
				if shottask[k] in ('', None, 0) and seqtasks[0][k]in ('', None, 0):
					continue
				if compare_float(seqtasks[0][k], shottask[k]):
					# Value on seq task is different from shot task.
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


def set_length(
	    projectname=None,
	    seqs=None,
	    commit=True,
	    precommit=False,
	    dry_run=False,
	    randomize=False,
	    **kwargs,
	):  # fixme: Move this to maintenance?
	"""Set the combined length of all shots as lengh of sequence"""
	# Sane as qshot.api.sequence.set_length(), but cleaned up and Python 3

	# FixMe: Make this a maintenance script
	# ToDo: Use api
	# ToDo: Should shot count include 0 length shots
	YELLOW, CYAN, RESET = [kwargs.get(x, '') for x in ('YELLOW', 'CYAN', 'RESET')] # colored output

	changes = []
	if not seqs:
		seqs = m.Sequence.find(
			m.Sequence.projectname==projectname,
			joinedload=['shots'],
			precommit=precommit
		)

	for seq in seqs:
		if randomize:
			seq_length = randint(24, 5000)
		else:
			shots = [s for s in seq.shots
					 if s.cut_duration and not s.retired and s.status!='omt']
			seq_length = sum([s.cut_duration for s in shots])

		if randomize:
			shot_count = randint(1, 100)
		else:
			# When counting shots, we include shots with 0 length
			# [(s.cut_duration, s.retired, s.status) for s in seq.shots]
			shots2 = [s for s in seq.shots
					  if s.cut_duration and not s.retired and s.status!='omt']
			shot_count = len(shots2)

		if seq_length != seq.cut_duration:
			msg = ((seq.projectname+ ': ' + YELLOW + '%s: '%seq.code) + CYAN +
				   ('Change length from %s to %s'
					% (seq.cut_duration, seq_length)) + RESET)
			print(msg)
			changes.append([seq, 'cut_duration', seq_length])

		if shot_count != seq.shot_count:
			msg = (seq.projectname+ ': ' + YELLOW + ('%s: '%seq.code) + CYAN +
				   ('Change shotcount from %s to %s'
					% (seq.shot_count, shot_count)) + RESET)
			print(msg)
			changes.append([seq, 'shot_count', shot_count])

		seconds = seq_length // (seq.project.fps or qshot.constants.FPS_DEFAULT)
		if str(seconds) != str(seq.seconds): # it's varchar in database. whatthe flying fuck
			msg = (seq.projectname+ ': ' + YELLOW + ('%s: '%seq.code) + CYAN +
				   ('Change seconds from %s to %s'
					% (seq.seconds, seconds)) + RESET)
			print(msg)
			changes.append([seq, 'seconds', seconds])

	if changes and not dry_run:
		for seq, attr, value in changes:
			setattr(seq, attr, value)
		_log.debug('Commit changes to sequence lengths')
		if commit:
			m.Sequence.commit()
	else:
		_log.debug('No changes to sequence lengths')
	return changes

if __name__=='__main__':
	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str.lower)
	parser.add_argument('-seqs', type=str.lower, default='')
	parser.add_argument('-dry_run', action='store_true')
	args = parser.parse_args()

	if not args.project:
		raise Exception('-project arg missing')

	update_bid_days(
		project=args.project,
		sequences = [x.strip() for x in args.seqs.split(',')] if args.seqs else None,
		dry_run=args.dry_run
	)