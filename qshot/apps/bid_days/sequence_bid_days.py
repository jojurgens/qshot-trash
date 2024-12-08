"""
Calculates bid days for layout or anim tasks

* Determines the bid for each shot based on its length and `sec_per_day` attribute.
* Sums the bid days for all shots in a sequence to determine the total bid days for the sequence.
* Updates the bid days - as well as `worked` and `remain` on sequence tasks, then
  copies the values to the corresponding shot tasks.
"""
# pyright: reportRedeclaration=false
# pyright: reportAttributeAccessIssue=false

from __future__ import annotations, division

import sys, time, os
import warnings
from random import randint

##try:
##	import colorama
##	from colorama import Fore
##	colorama.init(autoreset=True)
##	RED, CYAN, YELLOW, RESET = Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX, Fore.LIGHTYELLOW_EX, Fore.RESET
##except ImportError:
##	RED = CYAN = YELLOW = RESET = ''
RED = CYAN = YELLOW = RESET = ''

# --------------------------------------------------
if __name__=='__main__':
	x = os.path.dirname(os.path.abspath(__file__))
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	sys.path.insert(1, os.path.dirname(x))
# --------------------------------------------------

import qshot
from qshot.lib.prettytable import PrettyTable
from qshot import loggers
from qshot.lib.helpers import plural
from qshot.sql.model import Project, Sequence, Shot, Task

API2 = False
if 'dev' in __file__ and qshot.__version__.startswith('3'):
	from qshot import api2 as api
	from qshot.api2 import db
	API2 = True
else:
	from qshot import api
	from qshot.api import db

if qshot.TYPE_CHECKING:
	from typing import Union, Optional as opt
	import qshot.api.typehint_helpers as tp

LOG = loggers.getLogger('qshot.bid_days')
LAYOUT_SEC_PER_DAY = {
	'default': 30,
	'bukkene': 40
}

# Just set to some obviously wrong values so maybe people realise sec_per_day needs to be edited
LAYOUT_SEC_PER_DAY = 1
ANIM_SEC_PER_DAY = 1

ROUND = 2
ROUND_TRESHOLD = 0.001
PRINT_TABLE = True


def update_bid_days(
	    project: tp.ResolvableProject,
		step = 'anim',
	    sequences: opt[list[tp.ResolvableSequence]] = None,
	    update_sequence_length = False,
	    echo = True,
	    commit = True,
	    get_calculations = False,
		dry_run = False
	):
	"""
    Updates bid days on sequence tasks and propagates these updates to tasks on shots.

    Args:
        project (ResolvableProject):
            Resolvable project object, which can be a string, int, dict,
            or database record.
        step (str):
            Task step to update bid days for. Defaults to 'anim'.
        sequences (list[ResolvableSequence], optional):
            List of resolvable sequence objects for which bid days need to
            be updated. If not provided, updates all sequences in the project
            that are not omitted and not of type 'extra' or 'test'.
        update_sequence_length (bool):
            If True, sets the combined length of all non-omitted shots as
            the length of the sequence. Defaults to False.
        echo (bool):
            If True, prints progress during the bid day updates. Defaults to True.
        commit (bool):
            If True, commits the changes to the database. Defaults to True.
        get_calculations (bool):
            If True, returns the bid day calculations instead of updating them.
            Defaults to False.
        dry_run (bool):
            If True, simulates the updates without making any changes.
            Defaults to False.

    Returns:
        None or dict:
            If `get_calculations` is True, returns a dictionary of calculated
            bid days. Otherwise, returns None.
	"""
	tm = time.time()
	assert isinstance(step, str)
	project: Project = api.resolve_one('Project', project)
	if not get_calculations:
		print("update_bid_days on project '%s'" % project.code)

	if sequences:
		sequences: list[Sequence] = api.resolve_entities(
			'Sequence', sequences, project=project
		)
	else:
		sequences: list[Sequence] = Sequence.find(
			Sequence.project_id == project.id,
			Sequence.status != 'omt',
			Sequence.sequence_type.notin_(['extra', 'test']),
			joinedload=['shots'],
		)
	shot_ids = []
	for seq in sequences: # seq = sequences[0]
		shot_ids.extend([s.id for s in seq.shots])
	"""
	if dry_run and '-testdb' in sys.argv:
		for seq in sequences:
			shots: list[Shot] = seq.shots
			for s in shots:
				s.cut_in += randint(-5, 5)
				s.cut_out += randint(-5, 5)
	"""
	# print stuff
	if not get_calculations:
		seq_count = len(sequences)
		shot_count = len(shot_ids)
		print(CYAN + (
			f"Found {plural(seq_count, 'sequence')}"
			f" with {plural(shot_count, 'shot')}"
			f" in {time.time()-tm:.3f} sec"
		))
		del seq_count, shot_count#, s, ss

	if update_sequence_length:
		# Update sequence length
		if not get_calculations:
			print('Setting the combined length of all shots as length of sequence')
		seq_length_changes = set_sequence_length(project.code, sequences)

	changes = []
	sequence_bids: list[SeqBidDays] = []
	for seq in sequences:
		# Calculate new bid values for each sequence
		seq_bid = SeqBidDays(seq, step, echo, get_calculations)
		sequence_bids.append(seq_bid)
		changes.extend(seq_bid.changes)

	if get_calculations:
		return sequence_bids

	if changes:
		LOG.info('set_layout_anim_bid...\n\t%s' % '\n\t'.join(sorted(changes)))
		if commit:
			msg = 'Updating %i sequence tasks' % len(changes)
			print('\n'+msg); LOG.info(msg)
			project.commit()
		else:
			print(f'\nFound changes on {len(changes)} sequence tasks')
			print('COMMIT is False, so no changes saved')
	else:
		print('\nFound no changes on sequence tasks, but checking shots in any case')

	# Finally, copy the bid days from seqs to shots
	projectcode = project.code # transaction poo poo
	if len(sequences) < 10:
		for seq in sequences:
			copy_seq_to_shot(project.code, seqname=seq.code, commit=commit)
	else:
		copy_seq_to_shot(project.code, commit=commit)

	tm = time.time()-tm
	msg = f'Finished update_bid_days on {projectcode} in {tm:.1f} sec'
	LOG.debug(msg)
	print(msg)
	return changes

class SeqBidDays(object):
	def __init__(
		    self,
			sequence: Sequence,
			step: str,
			print_table = True,
			get_calculations = False,
			dry_run = False,
			run = True
		):
		self.changes = []
		self.sequence = sequence
		self.step = step
		assert isinstance(step, str), TypeError
		self._print_table = print_table
		self._get_calculations = get_calculations
		self._dry_run = dry_run
		self._prefix = YELLOW + ('%s %s:' % (sequence.code, step)) + RESET
		self.fps = self._get_fps()

		self.changes = []
		self.seq_bid_days = None

		foo = self.get_all_the_stuff()
		self.seq_task:       Task       = foo['seq_task']
		self.seq_shots:      list[Shot] = foo['seq_shots']
		self.shot_tasks:     list[Task] = foo['shot_tasks']
		self.skip_omitted:   list[Shot] = foo['skip_omitted']
		self.skip_nolength:  list[Shot] = foo['skip_nolength']
		self.seq_bid_days: float = 0

		if run:
			self.main()

	def main(self):

		# Calculate bid days for each shot.
		#`seq_bid_days` the sum of this for all shots in the sequence.
		self.seq_bid_days = self.get_bid_days()

		if self.seq_bid_days==0:
			# Abort if no bid days on shots (usually happens if all shots are omitted,
			# have no length or no bid days value)
			print(
				f'{self._prefix} Sec per Day has not been set for {self.step}'
				f' on {self.sequence.code} - skipping...'
			)
			return

		if self._dry_run or self._print_table or self._get_calculations:
			text = self.make_meganice_table()
			if self._print_table:
				print(text)
			if self._get_calculations:
				return text

		self.do_rest_of_the_stuff()

	def get_all_the_stuff(self):
		seq_shots = []
		skip_omitted = []
		skip_nolength = []
		for s in self.sequence.shots:
			if s.cut_duration in (None, 0):
				skip_nolength.append(s.code)
			elif s.status=='omit':
				skip_omitted.append(s.code)
			else:
				seq_shots.append(s)

		# Find the anim task on the self.sequence, or create it
		seq_steptask = Task.find(
			Task.sequence_id==self.sequence.id,
			Task.step==self.step
		)
		if seq_steptask:
			seq_task = seq_steptask[0]
		else:
			seq_task = api._create_task(self.sequence, 'anim', commit=False)

		shots_tasklist: list[Task] = Task.find(
			Task.step==self.step,
			Task.shot_id.in_([s.id for s in seq_shots])
		)
		shot_tasks = {t.shot_id: t for t in shots_tasklist}
		return {
			'seq_task': seq_task,
			'seq_shots': seq_shots,
			'shot_tasks': shot_tasks,
			'skip_omitted': skip_omitted,
			'skip_nolength': skip_nolength,
		}

	def _get_fps(self):
		"""Get the fps from the project, or use the default if not set.
		 Note that we only support one frame rate per project."""
		# FixMe: Change fps to float? Have never needed it, but you never know
		if self.sequence.project.fps:
			fps: int = self.sequence.project.fps
		else:
			print(self._prefix + (
				f'FPS not set on project {self.sequence.project.code}.'
				f' Using default ({qshot.constants.FPS_DEFAULT})'
			))
			fps:int = qshot.constants.FPS_DEFAULT
		return fps

	def get_bid_days(self):
		# type: () -> float
		"""
		Calculates the bid days for each shot individual shots by dividing the length
		in seconds by the shot's `sec_per_day` attribute (or a default value if not set).
		The bid days for the sequence is the sum of the bid days for all shots in the sequence.
		"""
		if self.step=='anim':
			if not all([s.sec_per_day for s in self.seq_shots]):
				return 0
			shot_bid_days = [
				(s.cut_duration / self.fps) / s.sec_per_day
				for s in self.seq_shots
			]
		else:
			if not all([s.sec_per_day_layout for s in self.seq_shots]):
				return 0
			shot_bid_days = [
				(s.cut_duration / self.fps) / (s.sec_per_day_layout or 0)
				for s in self.seq_shots
			]

		# The combined value gives us the bid day value that we'll set on the self.sequence
		return sum(shot_bid_days)

	def _sec_per_day(self, shot):
		if self.step=='layout':
			return shot.sec_per_day_layout
		else:
			return shot.sec_per_day

	def make_meganice_table(self):#, task, skip_nolength, skip_omitted, fps, self.seq_bid_days):
		"""Constructs a text-based table with shot details and bid day calculations."""
		table_columns = ['name', 'step', 'length', 'seconds', 'sec/day', 'calculation', 'result'] # , 'current', 'same', 'diff'
		TABLE = PrettyTable(table_columns)
		for c in table_columns:
			TABLE.align[c] = 'r'
		#sec_per_day = self._sec_per_day
		for s in self.seq_shots:
			sec_per_day = self._sec_per_day(s)
			anim_shottask = self.shot_tasks.get(s.id)
			adjust = anim_shottask.days_adjust if anim_shottask else 0
			result = (s.cut_duration / self.fps) / sec_per_day
			booger = {
				'name': s.code,
				'step': self.step,
				'length': s.cut_duration,
				'seconds': round(s.cut_duration / self.fps, 3),
				'sec/day': sec_per_day,
				'adjust': adjust,
				'calculation': (
					'({length} / {fps}) / {sec_per_day}'.format(
						length = s.cut_duration,
						fps = self.fps,
						sec_per_day = sec_per_day,
					)
				),
				'result': '{:.3f}'.format(result),
			}
			TABLE.add_row([booger[c] for c in table_columns])

		row = [
			'', # name
			'', # step
			f'{sum([s.cut_duration for s in self.seq_shots])} fr',  # length
			f'{sum([s.cut_duration / self.fps for s in self.seq_shots]):.3f} sec',  # seconds
			'',  # sec/day
			#'',  # adjust
			'(frames/fps)/sec per day', # calculation
			f'{self.seq_bid_days:.3f} days'
		]
		TABLE.add_row(row)

		text = [
			'',
			f'{self.step.upper()} Bid Days ({self.sequence.projectname}/{self.sequence.code}):',
			str(TABLE)
		]
		if self.skip_nolength:
			text.append('Skipped shots with no length: ' % ', '.join(self.skip_nolength))
		if self.skip_omitted:
			text.append('Skipped shots with status Omit: ' % ', '.join(self.skip_omitted))

		if round(self.seq_bid_days, 2) != round(self.seq_task.bid_days or 0, 2):
			text.append(
				f'Bid on {self.seq_task.code} needs to be changed'
				f' from {self.seq_task.bid_days or 0:.2f} to {self.seq_bid_days:.2f} days'
			)
		else:
			#text.append(
			#	f'No change to bid days on {self.seq_task.code}'
			#	f' - current value: ({self.seq_task.bid_days or 0:.2f} sec/day)'
			#)
			text.append('No changes')

		return '\n'.join(text)

	def do_rest_of_the_stuff(self):
		#if not self.seq_task.bid_days or round(bid_days, 4) != round(self.seq_task.bid_days, 4):
		if not very_equal(self.seq_task.bid_days, self.seq_bid_days):
			msg = (
				f'Anim: Change bid days on sequence/{self.seq_task.code}'
				f' from {self.seq_task.bid_days or 0:.4f} to {self.seq_bid_days:.4f}'
			)
			print(self._prefix + ' ' + msg)
			self.changes.append(msg)
			LOG.info(msg)
			_set_value(self.seq_task, 'bid_days', self.seq_bid_days)

		days_adjust = set([t.days_adjust or 0 for t in self.shot_tasks.values()])
		if days_adjust:
			if len(days_adjust) > 1:
				print(self._prefix + ' Foind more than one days_adjust value. Using the highest one')
				days_adjust = max(days_adjust)
				#raise SomeException(f'Multiple days_adjust values on {self.sequence}')
			else:
				days_adjust = list(days_adjust)[0]

			if not very_equal(self.seq_task.days_adjust, days_adjust):
				msg  = (
					f'Anim: Change days_adjust on sequence/{self.seq_task.code}'
					f' from {self.seq_task.days_adjust or 0:.2f} to {days_adjust:.2f}'
				)
				print(self._prefix + ' ' + msg)
				self.changes.append(msg)
				_set_value(self.seq_task, 'days_adjust', days_adjust)

		elif self.seq_task.bid_days is None:
			self.changes.append('Set bid_days to 0 on sequence/%s' % self.seq_task)
			LOG.nag(self.changes[-1])
			_set_value(self.seq_task, 'bid_days', 0)


def copy_seq_to_shot(projectname:str, seqname:str=None, commit=True):
	""""
	Copies sequence bid day values back to corresponding shot tasks. For example,
	the bid_days, worked and remain values on a sequence anim task is copied to all
	the anim tasks belonging to shots that are children of the sequence in question.
	"""

	LOG.nag('copy_seq_to_shot() - Copy seq values to shots...')
	if not commit:
		warnings.warn('commit is False, so no changes will be applied')

	# Fetch all sequences in the project
	if seqname:
		seqs = api._fnd('Sequence', code=seqname, projectname=projectname)
	else:
		seqs = api._fnd('Sequence', projectname=projectname)

	if not seqs.execute(): # wing len
		LOG.warn('API: Found no sequences')
		return

	# Fetch all shots and tasks related to the sequences, filtering tasks by step 'layout' or 'anim'
	# ToDO: Should we create missing shot tasks here?
	shots = seqs.shots
	seqs.tasks
	shot_tasks = shots.tasks ## absurdly heavy query unless seqname is passed - fix this!
	anim_layout_tasks = [t for t in shot_tasks if t.step in ('layout', 'anim')]

	UPDATES = []
	for shottask in anim_layout_tasks:
		# For each shot task, find the corresponding task in the parent sequence
		# with the same step
		if qshot.__version__.startswith('3') and not API2:
			seqtasks = [
				x for x in shottask._shot._sequence._tasks
				if x.step == shottask.step and x.master_task is not False
			]
		else:
			seqtasks = [
				x for x in shottask.shot.sequence.tasks
				if x.step == shottask.step and x.master_task is not False
			]

		if len(seqtasks)==1: # [t.code for t in seqtasks]
			# When, bid_days, worked or remaining have different value on the seq_task
			# and the shottask, copy that value from seq_task  to shottask
			shotchange = {}
			for k in ('bid_days', 'worked', 'remaining'):
				if shottask[k] in ('', None, 0) and seqtasks[0][k]in ('', None, 0):
					continue
				if compare_float(seqtasks[0][k], shottask[k]):
					# Do it!
					shotchange[k] = seqtasks[0][k]
					LOG.nag(
						f'Change {k} on {shottask.code}'
						f' from {shottask[k]} to {seqtasks[0][k]}'
					)

			if shotchange:
				shotchange.update({
					'entity_type': 'Task',
					'__code': shottask.code,
					'id': shottask.id,
					'_metadata': seqtasks[0]._metadata
					})
				UPDATES.append(shotchange)
		elif seqtasks:
			LOG.warn(
				f'API: Found {len(seqtasks)} sequence tasks for'
				f' {shottask.shot.sequence.code}/{shottask.step}.'
				f' Expected one. Skipping, sorry...'
			)

	if not UPDATES:
		LOG.debug('No changes to shot tasks')
	elif commit and UPDATES:
		LOG.info(f'Update {len(UPDATES)} shots')
		if API2:
			result = db.batch_update(UPDATES, recycle=False)
		else:
			result = db.batch_update2(UPDATES, recycle=False)
		LOG.debug('Updated shots')
		return result
	return UPDATES

def _set_value(entity, column, value):
	entity[column] = value

def compare_float(a, b, rounding=ROUND):
	if a is None or b is None or round(a, rounding) != round(b, rounding):
		return True

def very_equal(first, second, treshold=0.001):
	diff = (first or 0) - (second or 0)
	return diff > (treshold * -1) and diff < treshold


def set_sequence_length(
        projectname=None,
        seqs=None,
        commit=True,
        precommit=False,
        dry_run=False,
        randomize=False,
        **kwargs
	):
	"""Set the combined length of all shots as length of sequence - as well as shot_count and seconds"""

	changes = []
	if not seqs:
		seqs: Sequence = Sequence.find(
		    Sequence.projectname==projectname,
		    joinedload=['shots'],
		    precommit=precommit
		)

	for seq in seqs:
		if randomize:
			seq_length = randint(24, 5000)
		else:
			shots = [
				s for s in seq.shots
				if s.cut_duration and not s.retired and s.status!='omt'
			]
			seq_length = sum([s.cut_duration for s in shots])

		if randomize:
			shot_count = randint(1, 100)
		else:
			shots2 = [
				s for s in seq.shots
				if s.cut_duration and not s.retired and s.status!='omt'
			]
			shot_count = len(shots2)

		if seq_length != seq.cut_duration:
			msg = (
				f"{seq.projectname}: {seq.code}:"
				f" Change length of sequence from {seq.cut_duration} to {seq_length}"
			)
			print(msg)
			changes.append([seq, 'cut_duration', seq_length])

		if shot_count != seq.shot_count:
			msg = (
				f"{seq.projectname}: {seq.code}:"
				f" Change shotcount on sequence from {seq.shot_count} to {shot_count}"
			)
			print(msg)
			changes.append([seq, 'shot_count', shot_count])

		seconds = seq_length // (seq.project.fps or qshot.constants.FPS_DEFAULT)
		if str(seconds) != str(seq.seconds):
			msg = f"{seq.projectname}: {seq.code}: Change seconds from {seq.seconds} to {seconds}"
			changes.append([seq, 'seconds', seconds])

	if changes and not dry_run:
		for seq, attr, value in changes:
			setattr(seq, attr, value)
		LOG.debug('Commit changes to sequence lengths')
		if commit:
			Sequence.commit()
	else:
		LOG.debug('No changes to sequence lengths')
	return changes

if __name__=='__main__':
	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse('database,logging')
	parser.add_argument('-steps', type=str.lower, default='layout,anim')
	parser.add_argument('-project', type=str.lower)
	parser.add_argument('-sequences', type=str.lower, default='')
	parser.add_argument('-update_sequence_length', action='store_true')
	parser.add_argument('-dry_run', action='store_true')
	parser.add_argument('-keep_open', action='store_true')
	parser.add_argument('-get_calculations', action='store_true',
						help='Show what changes will be made without making them')

	args = parser.parse_args()

	def do_it(project):
		steps = [x.strip() for x in args.steps.split(',')]
		for step in steps:
			update_bid_days(
				project = project,
				sequences = [x.strip() for x in args.sequences.split(',')] if args.sequences else None,
				step = step,
				update_sequence_length = args.update_sequence_length,
				dry_run = args.dry_run,
				get_calculations = args.get_calculations
			)
	if not args.project:
		raise Exception('-project arg missing')
	elif args.project=='all':
		from qshot.sql.helpers import recycle_session
		while 1:
			for project in ('sabeltann2', 'fullgass'):
				recycle_session()
				do_it(project)
			time.sleep(300)
	else:
			do_it(args.project)

	if args.keep_open:
		input('\nDone. You can close this window now\n')

# -project all   -steps layout   -update_sequence_length