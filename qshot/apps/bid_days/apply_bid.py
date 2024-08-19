from __future__ import division, annotations
import os, sys, time

# --------------------------------------------------
if __name__=='__main__':
	x = os.path.dirname(os.path.abspath(__file__))
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	sys.path.insert(1, os.path.dirname(x))

import qshot.constants
from qshot.sql.model import Sequence, Shot
import qshot.apps.bid_days.sequence_bid_days as seqbid

if 'dev' in __file__ and qshot.__version__.startswith('3'):
	from qshot import api2 as api
	from qshot import wing
	wing()
else:
	from qshot import api


if qshot.TYPE_CHECKING:
	from typing import Union, Optional as opt
	import qshot.api.typehint_helpers as tp


def set_sec_per_day(
	    seq: tp.ResolvableSequence,
	    step: str,
	    total_bid: opt[float] = None,
	    deduct_value: opt[bool] = None,
	    apply = True,
	    verbosity = 0
	):
	"""
	Adjusts the `sec_per_day` for each shot to ensure that the sum of bid
	days for all shots aligns with the target total bid days. After applying a
	default `sec_per_day` value to each shot, it runs `update_bid_days` in order to update
	the sequence bid as well.
	"""
	seq: Sequence = api.resolve_one('Sequence', seq)
	prefix = '[Apply %s shot bids]:  ' % seq.code # log statement prefix
	shots: list[Shot] = [s for s in seq.shots if not s.status=='omit']
	fps: float = seq.project.fps or qshot.constants.FPS_DEFAULT

	total_frames: int = sum(shot.cut_duration for shot in shots if shot.cut_duration)
	seq.cut_duration = total_frames
	total_seconds: float = total_frames / fps
	target_seconds_per_day = total_seconds / total_bid

	if verbosity:
		"""
		print(prefix + 'Resolved %s (%s)' % (seq, seq.project))
		print(prefix + '%i shots - total duration: %i seconds' % (len(shots), total_seconds))
		print(prefix + 'Target bid: %s' % total_bid)
		print(prefix + 'Setting default sec_per_day to %s on all shots' % target_seconds_per_day)
		"""
		print(f'{prefix} Resolved {seq} ({seq.project})')
		print(f'{prefix} {len(shots)} shots - total duration: {total_seconds} seconds')
		print(f'{prefix} Target bid: {total_bid}')
		print(f'{prefix} Setting default sec_per_day to {target_seconds_per_day} on all shots')

	new_bids = []
	new_total = 0
	for shot in shots:
		sec_per_day_column = 'sec_per_day' if step == 'anim' else 'sec_per_day_layout'

		new_bids.append({
			'shot': shot,
			'column': sec_per_day_column,
			'new_value': target_seconds_per_day,
			'old_value': getattr(shot, sec_per_day_column)
		})
		new_total += new_bids[-1]['new_value']
	_print_table(new_bids, step, fps)

	if apply:
		# Apply the new sec_per_day value tt each shot in sequence
		for entry in new_bids:
			setattr(entry['shot'], entry['column'], entry['new_value'])
		Shot.commit()

		print(f'{prefix}Finished updating bids on shots - setting new bid values on sequence and tasks')

		# This last part is kind'a redundant and we could have just updated things
		# directly, but it's nice to ensure that all parts are working as expected
		seqbid.update_bid_days(
			project = seq.project,
			sequences = [seq],
			step = step,
			update_sequence_length = False
		)
	return new_bids

def transfer_bid_days(step, seq1, seq2, bid_days_to_transfer):
	"""
	Transfers bid days from one sequence to another by adjusting the `sec_per_day`
	values. Decreases the total bid days of the first sequence by the specified amount
	and increases the total bid days of the second sequence by the same amount.

	Parameters:
	- seq1: The first sequence from which bid days are deducted.
	- seq2: The second sequence to which bid days are added.
	- bid_days_to_transfer (float): The amount of bid days to transfer from seq1 to seq2.
	- step (str): The production step (e.g., 'layout', 'anim') to adjust the `sec_per_day`.

	Both sequences are assumed to have their shots loaded and total current bid days calculated.
	"""
	seq1 = api.resolve_one('Sequence', seq1, joinedload=['tasks']) # type: Sequence
	seq2 = api.resolve_one('Sequence', seq2, joinedload=['tasks']) # type: Sequence

	seq1_task = [t for t in seq1.tasks if t.step=='step']
	seq2_task = [t for t in seq2.tasks if t.step=='step']
	if not seq1_task or not seq2_task:
		raise ValueError("Could not find task for specified step in one or both sequences.")

	seq1_bid = seq1_task[0].bid_days
	seq2_bid = seq2_task[0].bid_days

	set_sec_per_day(seq1, step, seq1_bid - bid_days_to_transfer, apply=True)
	set_sec_per_day(seq2, step, seq2_bid + bid_days_to_transfer, apply=True)

def _print_table(new_bids, step, fps):
	from qshot.lib.prettytable import PrettyTable

	table_columns = ['shot', 'step', 'frames', 'seconds', 'old sec/day', 'new sec/day']
	TABLE = PrettyTable(table_columns)
	for entry in new_bids:
		TABLE.add_row([
			entry['shot'].code, # shot
			step, # step
			entry['shot'].cut_duration, # length
			round(entry['shot'].cut_duration / fps, 2), # seconds
			round(entry['old_value'] or 0, 2), # old sec/day
			round(entry['new_value'], 2) # new sec/day
		])
	print(TABLE)
	return TABLE

if __name__=='__main__':
	# -step layout -sequence 4849 -value 20 -testdb
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-step', type=str, required=True)
	parser.add_argument('-sequence', type=int, required=True)
	parser.add_argument('-value', type=float, required=True)
	parser.add_argument('-testdb', action='store_true')
	parser.add_argument('-api2', action='store_true')
	parser.add_argument('-keep_open', action='store_true')
	args = parser.parse_known_args()[0]

	# DO IT
	set_sec_per_day(args.sequence, args.step, args.value, apply=True, verbosity=1)


	if args.keep_open:
		input('\nDone. Please reload the sequence list in Qshot\nYou can close this window now\n')

	"""
	def _make_testdata(step='anim'):
		project = Project(code='prj-%s' % time.time())
		sequence = Sequence(code='seq', project=project)

		shot_values = {'sequence': sequence, 'project': project}

		shot1 = Shot(code='s1', cut_in=0,   cut_out=99 , **shot_values)
		shot2 = Shot(code='s2', cut_in=100, cut_out=199, **shot_values)
		shot3 = Shot(code='s3', cut_in=200, cut_out=399, **shot_values)
		shot4 = Shot(code='s4', cut_in=400, cut_out=449, **shot_values)
		shot5 = Shot(code='s5', cut_in=450, cut_out=499, **shot_values)
		shots = [shot1, shot2, shot3, shot4, shot5]
		return project, sequence, shots

	TOTAL_BID = 5.89
	STEP = 'anim'
	project, sequence, shots = _make_testdata(STEP)
	set_sec_per_day(sequence, STEP, TOTAL_BID, apply=True)
	"""
